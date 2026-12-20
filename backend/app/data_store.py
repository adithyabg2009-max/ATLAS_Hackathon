"""Verified dataset loader, cache, and live-refresh support for ENVICOTE."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import httpx
import pandas as pd

from .config import BASE_DIR, MANIFEST_PATH, PROCESSED_DIR, RAW_DIR

USER_AGENT = "ENVICOTE-Educational-Scientific-Platform/1.0"


class DataStore:
    """Thread-safe registry for real, manifest-backed scientific datasets."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._manifest: dict[str, Any] = {}
        self._meta_by_id: dict[str, dict[str, Any]] = {}
        self._df_cache: dict[str, pd.DataFrame] = {}
        self.reload()

    def reload(self) -> None:
        with self._lock:
            if not MANIFEST_PATH.exists():
                self._manifest = {"generated_at": "", "datasets": []}
                self._meta_by_id = {}
                self._df_cache = {}
                return
            self._manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            self._meta_by_id = {d["id"]: d for d in self._manifest.get("datasets", [])}
            self._df_cache = {}

    @property
    def manifest_generated_at(self) -> str:
        return self._manifest.get("generated_at", "")

    def list_metadata(self, category: Optional[str] = None) -> list[dict[str, Any]]:
        with self._lock:
            items = list(self._meta_by_id.values())
            if category:
                items = [d for d in items if d["category"] == category]
            return items

    def get_metadata(self, dataset_id: str) -> Optional[dict[str, Any]]:
        with self._lock:
            item = self._meta_by_id.get(dataset_id)
            return dict(item) if item else None

    def get_dataframe(
        self,
        dataset_id: str,
        city: Optional[str] = None,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None,
    ) -> pd.DataFrame:
        with self._lock:
            meta = self._meta_by_id.get(dataset_id)
            if not meta:
                raise KeyError(f"Unknown dataset '{dataset_id}'.")
            if dataset_id not in self._df_cache:
                csv_path = BASE_DIR / meta["processed_file"]
                if not csv_path.exists():
                    raise FileNotFoundError(f"Processed dataset file missing: {csv_path}")
                df = pd.read_csv(csv_path)
                # Ensure numeric columns are typed cleanly
                for col in ("year", "month"):
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
                for col in ("decimal_year", "value", "secondary_value", "uncertainty", "temperature_c", "pm10", "no2", "ozone"):
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors="coerce")
                self._df_cache[dataset_id] = df
            df = self._df_cache[dataset_id].copy()

        # City filter if dataset contains multiple cities
        if meta.get("supports_city_filter") and "city" in df.columns:
            selected_city = (city or meta.get("default_city") or "").strip().lower()
            if selected_city:
                filtered = df[df["city"].str.lower() == selected_city]
                if not filtered.empty:
                    df = filtered
                else:
                    raise ValueError(f"City '{city}' is not available in dataset '{dataset_id}'.")

        if year_start is not None and "year" in df.columns:
            df = df[df["year"] >= year_start]
        if year_end is not None and "year" in df.columns:
            df = df[df["year"] <= year_end]

        return df.dropna(subset=["value"]).reset_index(drop=True)

    def get_available_year_range(self, dataset_id: str, city: Optional[str] = None) -> list[int]:
        df = self.get_dataframe(dataset_id, city=city)
        if df.empty or "year" not in df.columns:
            return [2000, 2025]
        return [int(df["year"].min()), int(df["year"].max())]

    def get_processed_path(self, dataset_id: str) -> Path:
        meta = self.get_metadata(dataset_id)
        if not meta:
            raise KeyError(f"Unknown dataset '{dataset_id}'.")
        return BASE_DIR / meta["processed_file"]

    def _persist_manifest(self) -> None:
        self._manifest["datasets"] = list(self._meta_by_id.values())
        self._manifest["dataset_count"] = len(self._meta_by_id)
        MANIFEST_PATH.write_text(json.dumps(self._manifest, indent=2), encoding="utf-8")

    def refresh_dataset(self, dataset_id: str) -> dict[str, Any]:
        """Explicitly refresh a supported dataset from its official public URL."""
        meta = self.get_metadata(dataset_id)
        if not meta:
            raise KeyError(f"Unknown dataset '{dataset_id}'.")
        if not meta.get("supports_live_refresh"):
            raise ValueError(f"Dataset '{dataset_id}' is a multi-point cached archive and cannot be live-refreshed via a single endpoint.")

        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        headers = {"User-Agent": USER_AGENT}

        with httpx.Client(timeout=30.0, follow_redirects=True, headers=headers) as client:
            if dataset_id == "aqi_india_daily":
                # Refresh all 5 cities from Copernicus CAMS via Open-Meteo
                all_rows: list[dict[str, Any]] = []
                skipped = 0
                first_digest = ""
                for city in meta.get("cities", []):
                    url = (
                        "https://air-quality-api.open-meteo.com/v1/air-quality"
                        f"?latitude={city['lat']}&longitude={city['lon']}"
                        "&hourly=pm2_5,pm10,us_aqi,european_aqi,nitrogen_dioxide,ozone"
                        "&past_days=60&forecast_days=0&timezone=Asia%2FKolkata"
                    )
                    resp = client.get(url)
                    resp.raise_for_status()
                    raw_bytes = resp.content
                    if not first_digest:
                        first_digest = hashlib.sha256(raw_bytes).hexdigest()
                    (RAW_DIR / f"cams_aqi_{city['id']}.json").write_bytes(raw_bytes)
                    doc = resp.json()
                    hourly = doc.get("hourly", {})
                    times = hourly.get("time", [])
                    buckets: dict[str, dict[str, list[float]]] = {}
                    for i, ts in enumerate(times):
                        day = ts[:10]
                        b = buckets.setdefault(day, {"us_aqi": [], "pm25": [], "pm10": [], "no2": [], "o3": []})
                        for k, key_name in [("us_aqi", "us_aqi"), ("pm25", "pm2_5"), ("pm10", "pm10"), ("no2", "nitrogen_dioxide"), ("o3", "ozone")]:
                            arr = hourly.get(key_name, [])
                            if i < len(arr) and arr[i] is not None:
                                b[k].append(float(arr[i]))
                            elif k == "us_aqi":
                                skipped += 1
                    for day in sorted(buckets.keys()):
                        b = buckets[day]
                        if not b["us_aqi"]:
                            continue
                        avg = lambda lst: round(sum(lst) / len(lst), 1) if lst else ""
                        all_rows.append({
                            "date": day,
                            "year": int(day[:4]),
                            "month": int(day[5:7]),
                            "city": city["id"],
                            "value": avg(b["us_aqi"]),
                            "secondary_value": avg(b["pm25"]),
                            "pm10": avg(b["pm10"]),
                            "no2": avg(b["no2"]),
                            "ozone": avg(b["o3"]),
                        })
                proc_path = BASE_DIR / meta["processed_file"]
                with proc_path.open("w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=["date", "year", "month", "city", "value", "secondary_value", "pm10", "no2", "ozone"])
                    w.writeheader()
                    w.writerows(all_rows)
                dates = sorted({r["date"] for r in all_rows})
                new_cov = f"{dates[0]} to {dates[-1]}"
                row_count = len(all_rows)
                digest = first_digest
            else:
                # Re-fetch raw source URL for NOAA / SILSO / NSIDC datasets
                resp = client.get(meta["source_url"])
                resp.raise_for_status()
                raw_bytes = resp.content
                digest = hashlib.sha256(raw_bytes).hexdigest()
                raw_path = BASE_DIR / meta["raw_file"]
                raw_path.write_bytes(raw_bytes)
                # Run lightweight parser based on dataset family
                row_count, new_cov, skipped = self._reparse_single(meta, raw_bytes)

        with self._lock:
            updated = dict(self._meta_by_id[dataset_id])
            updated["data_mode"] = "live_refreshed"
            updated["retrieved_at"] = now_iso
            updated["row_count"] = row_count
            updated["time_coverage"] = new_cov
            updated["skipped_missing"] = skipped
            updated["sha256"] = digest
            self._meta_by_id[dataset_id] = updated
            self._df_cache.pop(dataset_id, None)
            self._persist_manifest()

        return {
            "dataset_id": dataset_id,
            "status": "ok",
            "data_mode": "live_refreshed",
            "row_count": row_count,
            "time_coverage": new_cov,
            "retrieved_at": now_iso,
            "message": f"Successfully refreshed {row_count} verified observations from {meta['institution']}.",
        }

    def _reparse_single(self, meta: dict[str, Any], raw_bytes: bytes) -> tuple[int, str, int]:
        ds_id = meta["id"]
        proc_path = BASE_DIR / meta["processed_file"]
        text = raw_bytes.decode("utf-8", errors="replace")
        rows: list[dict[str, Any]] = []
        skipped = 0
        fields: list[str]

        if ds_id.startswith("temp_global_"):
            doc = json.loads(text)
            is_annual = "monthly" not in ds_id
            fields = ["date", "year", "value"] if is_annual else ["date", "year", "month", "decimal_year", "value"]
            for key in sorted(doc.get("data", {}).keys()):
                obj = doc["data"][key]
                rv = obj.get("departure", obj.get("anomaly", obj.get("value"))) if isinstance(obj, dict) else obj
                if rv is None or str(rv).strip() in ("", "-999", "-9999"):
                    skipped += 1
                    continue
                val = float(rv)
                if is_annual:
                    rows.append({"date": str(int(key[:4])), "year": int(key[:4]), "value": round(val, 4)})
                else:
                    y, m = int(key[:4]), int(key[4:6])
                    rows.append({"date": f"{y:04d}-{m:02d}", "year": y, "month": m, "decimal_year": round(y + (m - 0.5) / 12.0, 4), "value": round(val, 4)})
        elif ds_id in ("co2_mauna_loa_monthly", "ch4_global_monthly", "n2o_global_monthly"):
            fields = ["date", "year", "month", "decimal_year", "value", "secondary_value"]
            for line in text.splitlines():
                s = line.strip()
                if not s or s.startswith("#") or s.lower().startswith("year"):
                    continue
                p = [x.strip() for x in s.split(",")]
                try:
                    y, m, dy, v = int(p[0]), int(p[1]), float(p[2]), float(p[3])
                    t = float(p[4]) if len(p) > 4 else None
                except (ValueError, IndexError):
                    skipped += 1
                    continue
                if v <= -90 or math.isnan(v):
                    skipped += 1
                    continue
                r: dict[str, Any] = {"date": f"{y:04d}-{m:02d}", "year": y, "month": m, "decimal_year": round(dy, 4), "value": round(v, 3)}
                if t is not None and t > -90:
                    r["secondary_value"] = round(t, 3)
                rows.append(r)
        elif ds_id in ("co2_mauna_loa_annual", "co2_global_annual"):
            fields = ["date", "year", "value", "uncertainty"]
            for line in text.splitlines():
                s = line.strip()
                if not s or s.startswith("#") or s.lower().startswith("year"):
                    continue
                p = [x.strip() for x in s.split(",")]
                try:
                    y, v = int(p[0]), float(p[1])
                    u = float(p[2]) if len(p) > 2 else None
                except (ValueError, IndexError):
                    skipped += 1
                    continue
                if v <= -90:
                    skipped += 1
                    continue
                r = {"date": str(y), "year": y, "value": round(v, 3)}
                if u is not None and u >= 0:
                    r["uncertainty"] = round(u, 3)
                rows.append(r)
        elif ds_id == "sea_level_global":
            fields = ["date", "year", "month", "decimal_year", "value"]
            for line in text.splitlines():
                s = line.strip()
                if not s or s.startswith("#") or s.lower().startswith("year"):
                    continue
                p = [x.strip() for x in s.split(",")]
                try:
                    dy = float(p[0])
                except (ValueError, IndexError):
                    skipped += 1
                    continue
                vals = []
                for col in p[1:]:
                    if col:
                        try:
                            fv = float(col)
                            if not math.isnan(fv):
                                vals.append(fv)
                        except ValueError:
                            pass
                if not vals:
                    skipped += 1
                    continue
                y = int(math.floor(dy))
                m = max(1, min(12, int(round((dy - y) * 12)) + 1))
                rows.append({"date": f"{dy:.2f}", "year": y, "month": m, "decimal_year": round(dy, 4), "value": round(sum(vals) / len(vals), 3)})
            rows.sort(key=lambda x: x["decimal_year"])
        elif ds_id == "solar_sunspots_yearly":
            fields = ["date", "year", "decimal_year", "value", "uncertainty"]
            for line in text.splitlines():
                p = [x.strip() for x in line.split(";")]
                if len(p) < 2:
                    continue
                try:
                    dy, v = float(p[0]), float(p[1])
                    std = float(p[2]) if len(p) > 2 else -1
                except ValueError:
                    skipped += 1
                    continue
                if v < 0:
                    skipped += 1
                    continue
                r = {"date": str(int(math.floor(dy))), "year": int(math.floor(dy)), "decimal_year": round(dy, 3), "value": round(v, 2)}
                if std >= 0:
                    r["uncertainty"] = round(std, 2)
                rows.append(r)
        elif ds_id == "solar_sunspots_monthly":
            fields = ["date", "year", "month", "decimal_year", "value"]
            for line in text.splitlines():
                p = [x.strip() for x in line.split(";")]
                if len(p) < 4:
                    continue
                try:
                    y, m, dy, v = int(p[0]), int(p[1]), float(p[2]), float(p[3])
                except ValueError:
                    skipped += 1
                    continue
                if v < 0:
                    skipped += 1
                    continue
                rows.append({"date": f"{y:04d}-{m:02d}", "year": y, "month": m, "decimal_year": round(dy, 4), "value": round(v, 2)})
        elif ds_id == "arctic_sea_ice_sep":
            fields = ["date", "year", "value", "secondary_value"]
            for line in text.splitlines():
                s = line.strip()
                if not s or s.lower().startswith("year"):
                    continue
                p = [x.strip() for x in s.split(",")]
                if len(p) < 5:
                    continue
                try:
                    y, ext = int(p[0]), float(p[4])
                    area = float(p[5]) if len(p) > 5 else None
                except ValueError:
                    skipped += 1
                    continue
                if ext < 0:
                    skipped += 1
                    continue
                r = {"date": str(y), "year": y, "value": round(ext, 3)}
                if area is not None and area >= 0:
                    r["secondary_value"] = round(area, 3)
                rows.append(r)
        elif ds_id == "ocean_heat_content_global":
            fields = ["date", "year", "decimal_year", "value", "uncertainty"]
            for line in text.splitlines():
                s = line.strip()
                if not s or s.upper().startswith("YEAR"):
                    continue
                p = s.split()
                if len(p) < 2:
                    continue
                try:
                    dy, v = float(p[0]), float(p[1])
                    se = float(p[2]) if len(p) > 2 else None
                except ValueError:
                    skipped += 1
                    continue
                r = {"date": str(int(math.floor(dy))), "year": int(math.floor(dy)), "decimal_year": round(dy, 2), "value": round(v, 3)}
                if se is not None:
                    r["uncertainty"] = round(se, 3)
                rows.append(r)
        else:
            raise ValueError(f"Live refresh parser not configured for '{ds_id}'.")

        if not rows:
            raise ValueError(f"No valid observations returned while refreshing '{ds_id}'.")

        with proc_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        cov = f"{rows[0]['date']} to {rows[-1]['date']}"
        return len(rows), cov, skipped


store = DataStore()
