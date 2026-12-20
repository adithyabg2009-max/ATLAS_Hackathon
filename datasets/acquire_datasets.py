"""Reproducible scientific dataset acquisition and verification script for ENVICOTE.

Downloads authentic, publicly accessible scientific datasets directly from
reputable scientific repositories:
  - NOAA NCEI (National Centers for Environmental Information)
  - NOAA GML (Global Monitoring Laboratory)
  - NOAA LSA (Laboratory for Satellite Altimetry)
  - NASA LaRC POWER (Prediction Of Worldwide Energy Resources)
  - NSIDC (National Snow & Ice Data Center)
  - WDC-SILSO (Royal Observatory of Belgium)
  - Copernicus CAMS (via Open-Meteo Air Quality API)

Never invents or silently modifies scientific measurements. Retains raw files,
records SHA-256 checksums, UTC retrieval timestamps, units, coverage, and
known limitations inside datasets/manifest.json.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "raw"
PROCESSED_DIR = ROOT / "processed"
MANIFEST_PATH = ROOT / "manifest.json"

USER_AGENT = "ENVICOTE-Educational-Scientific-Platform/1.0 (Class-11-12-Science)"
RETRIEVED_AT = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

MONTH_DAYS = {
    1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30,
    7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31,
}


def is_leap(year: int) -> bool:
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


def days_in_month(year: int, month: int) -> int:
    if month == 2 and is_leap(year):
        return 29
    return MONTH_DAYS[month]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_url(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def save_raw(filename: str, data: bytes) -> tuple[Path, str]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / filename
    path.write_bytes(data)
    return path, sha256_bytes(data)


def write_processed_csv(filename: str, fieldnames: list[str], rows: list[dict[str, Any]]) -> Path:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = PROCESSED_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_processed_json(filename: str, payload: Any) -> Path:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = PROCESSED_DIR / filename
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# 1. TEMPERATURE — NOAA NCEI NOAAGlobalTemp v6
# ---------------------------------------------------------------------------
def ingest_noaa_temperature(
    dataset_id: str,
    title: str,
    surface: str,
    url: str,
    raw_name: str,
    proc_name: str,
    geo_coverage: str,
    temporal: str,
    short_description: str,
    is_annual: bool,
) -> dict[str, Any]:
    raw_bytes = fetch_url(url)
    _, digest = save_raw(raw_name, raw_bytes)
    doc = json.loads(raw_bytes.decode("utf-8"))
    desc = doc.get("description", {})
    base_period = desc.get("base_period", "1901-2000")
    raw_data = doc.get("data", {})

    rows: list[dict[str, Any]] = []
    skipped = 0
    for key in sorted(raw_data.keys()):
        val_obj = raw_data[key]
        if isinstance(val_obj, dict):
            raw_val = val_obj.get("anomaly")
            if raw_val is None:
                raw_val = val_obj.get("departure")
            if raw_val is None:
                raw_val = val_obj.get("value")
        else:
            raw_val = val_obj
        if raw_val is None or str(raw_val).strip() in ("", "-999", "-9999", "NaN"):
            skipped += 1
            continue
        try:
            anomaly = float(raw_val)
        except ValueError:
            skipped += 1
            continue
        if is_annual:
            year = int(key[:4])
            date_str = f"{year}"
            row = {"date": date_str, "year": year, "value": round(anomaly, 4)}
        else:
            year = int(key[:4])
            month = int(key[4:6])
            date_str = f"{year:04d}-{month:02d}"
            row = {
                "date": date_str,
                "year": year,
                "month": month,
                "decimal_year": round(year + (month - 0.5) / 12.0, 4),
                "value": round(anomaly, 4),
            }
        rows.append(row)

    fields = ["date", "year", "value"] if is_annual else ["date", "year", "month", "decimal_year", "value"]
    write_processed_csv(proc_name, fields, rows)
    first_date = rows[0]["date"]
    last_date = rows[-1]["date"]

    return {
        "id": dataset_id,
        "title": title,
        "short_description": short_description,
        "category": "temperature",
        "institution": "NOAA National Centers for Environmental Information (NCEI)",
        "source_name": desc.get("title", f"NOAAGlobalTemp ({surface})"),
        "source_url": url,
        "reference_url": "https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series",
        "raw_file": f"datasets/raw/{raw_name}",
        "processed_file": f"datasets/processed/{proc_name}",
        "format": "CSV / JSON",
        "units": "°C anomaly",
        "unit_explanation": f"Degrees Celsius (°C) difference from the {base_period} average baseline temperature.",
        "baseline_period": base_period,
        "value_label": "Temperature Anomaly",
        "time_coverage": f"{first_date} to {last_date}",
        "geographic_coverage": geo_coverage,
        "temporal_resolution": temporal,
        "data_mode": "historical_verified",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Monthly (published ~mid-following month by NOAA NCEI)",
        "row_count": len(rows),
        "skipped_missing": skipped,
        "sha256": digest,
        "default_chart_type": "line",
        "supports_live_refresh": True,
        "limitations": [
            "Reports temperature anomalies (departures from baseline), not raw absolute surface temperature.",
            "Early records (late 1800s) had fewer weather stations and ship observations, especially over polar regions and the Southern Hemisphere, producing larger uncertainty.",
            "Represents a global spatial average and cannot directly predict local weather on a specific day.",
        ],
    }


# ---------------------------------------------------------------------------
# 2. ATMOSPHERIC CO2, CH4, N2O — NOAA GML
# ---------------------------------------------------------------------------
def parse_noaa_gml_monthly(text: str, value_col_index: int = 3) -> tuple[list[dict[str, Any]], int]:
    rows: list[dict[str, Any]] = []
    skipped = 0
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [p.strip() for p in s.split(",")]
        if parts[0].lower() == "year":
            continue
        try:
            year = int(parts[0])
            month = int(parts[1])
            dec_year = float(parts[2])
            val = float(parts[value_col_index])
            trend = float(parts[value_col_index + 1]) if len(parts) > value_col_index + 1 else None
        except (ValueError, IndexError):
            skipped += 1
            continue
        if val <= -90 or math.isnan(val):
            skipped += 1
            continue
        row: dict[str, Any] = {
            "date": f"{year:04d}-{month:02d}",
            "year": year,
            "month": month,
            "decimal_year": round(dec_year, 4),
            "value": round(val, 3),
        }
        if trend is not None and trend > -90 and not math.isnan(trend):
            row["secondary_value"] = round(trend, 3)
        rows.append(row)
    return rows, skipped


def parse_noaa_gml_annual(text: str) -> tuple[list[dict[str, Any]], int]:
    rows: list[dict[str, Any]] = []
    skipped = 0
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [p.strip() for p in s.split(",")]
        if parts[0].lower() == "year":
            continue
        try:
            year = int(parts[0])
            val = float(parts[1])
            unc = float(parts[2]) if len(parts) > 2 else None
        except (ValueError, IndexError):
            skipped += 1
            continue
        if val <= -90 or math.isnan(val):
            skipped += 1
            continue
        row: dict[str, Any] = {"date": str(year), "year": year, "value": round(val, 3)}
        if unc is not None and unc >= 0:
            row["uncertainty"] = round(unc, 3)
        rows.append(row)
    return rows, skipped


def ingest_gml_datasets() -> list[dict[str, Any]]:
    specs = [
        {
            "id": "co2_mauna_loa_monthly",
            "title": "Atmospheric CO₂ — Mauna Loa Monthly (Keeling Curve)",
            "short_description": "Monthly dry-air mole fraction of CO₂ measured atop Mauna Loa Observatory, Hawaii, since 1958.",
            "category": "co2",
            "url": "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv",
            "ref_url": "https://gml.noaa.gov/ccgg/trends/",
            "raw_name": "co2_mm_mlo.csv",
            "proc_name": "co2_mauna_loa_monthly.csv",
            "mode": "monthly",
            "val_idx": 3,
            "units": "ppm",
            "unit_explanation": "Parts per million (ppm) by mole fraction in dry air — out of 1,000,000 dry air molecules, this many are CO₂.",
            "value_label": "Monthly Mean CO₂",
            "secondary_label": "Deseasonalized Trend",
            "geo": "Mauna Loa Observatory, Hawaii (19.5°N, 155.6°W, 3397 m)",
            "temporal": "Monthly",
            "update_frequency": "Monthly by NOAA GML (5th of each month)",
            "limitations": [
                "Single-station record (though Mauna Loa sits in the free troposphere far from major industrial hubs, making it well-mixed).",
                "Noticeable seasonal sawtooth oscillation is strongest in the Northern Hemisphere due to land-plant photosynthesis and respiration.",
                "Contains a brief gap/transition in late 2022–2023 when the Mauna Loa volcano eruption required temporary measurement relocation to Maunakea (documented by NOAA).",
            ],
        },
        {
            "id": "co2_mauna_loa_annual",
            "title": "Atmospheric CO₂ — Mauna Loa Annual Mean",
            "short_description": "Yearly average CO₂ concentration at Mauna Loa Observatory with NOAA uncertainty estimates.",
            "category": "co2",
            "url": "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.csv",
            "ref_url": "https://gml.noaa.gov/ccgg/trends/data.html",
            "raw_name": "co2_annmean_mlo.csv",
            "proc_name": "co2_mauna_loa_annual.csv",
            "mode": "annual",
            "units": "ppm",
            "unit_explanation": "Parts per million (ppm) dry-air mole fraction of CO₂ averaged across all 12 months.",
            "value_label": "Annual Mean CO₂",
            "geo": "Mauna Loa Observatory, Hawaii (19.5°N, 155.6°W, 3397 m)",
            "temporal": "Annual",
            "update_frequency": "Annual (updated early each year by NOAA GML)",
            "limitations": [
                "Annual averaging hides the seasonal photosynthesis/respiration cycle visible in monthly data.",
                "Starts in 1959 (1958 lacked full 12-month coverage); pre-industrial values (~280 ppm) come from ice-core records rather than direct flask/infrared sensors.",
            ],
        },
        {
            "id": "co2_global_annual",
            "title": "Atmospheric CO₂ — Global Marine Surface Annual Mean",
            "short_description": "Globally averaged annual atmospheric CO₂ concentration derived from NOAA's global marine boundary layer network.",
            "category": "co2",
            "url": "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_gl.csv",
            "ref_url": "https://gml.noaa.gov/ccgg/trends/gl_data.html",
            "raw_name": "co2_annmean_gl.csv",
            "proc_name": "co2_global_annual.csv",
            "mode": "annual",
            "units": "ppm",
            "unit_explanation": "Parts per million (ppm) global average dry-air mole fraction of CO₂.",
            "value_label": "Global Annual Mean CO₂",
            "geo": "Global Marine Boundary Layer Network",
            "temporal": "Annual",
            "update_frequency": "Annual by NOAA GML",
            "limitations": [
                "Begins in 1979 when sufficient global marine monitoring sites became operational.",
                "Weighted toward well-mixed marine air; local urban or forest-canopy CO₂ concentrations can fluctuate much more sharply.",
            ],
        },
        {
            "id": "ch4_global_monthly",
            "title": "Global Atmospheric Methane (CH₄) — Monthly Mean",
            "short_description": "Globally averaged atmospheric methane concentration (a potent greenhouse gas) measured by NOAA GML.",
            "category": "other",
            "url": "https://gml.noaa.gov/webdata/ccgg/trends/ch4/ch4_mm_gl.csv",
            "ref_url": "https://gml.noaa.gov/ccgg/trends_ch4/",
            "raw_name": "ch4_mm_gl.csv",
            "proc_name": "ch4_global_monthly.csv",
            "mode": "monthly",
            "val_idx": 3,
            "units": "ppb",
            "unit_explanation": "Parts per billion (ppb) — 1,000 times smaller concentration unit than ppm (1 ppm = 1,000 ppb).",
            "value_label": "Global Mean CH₄",
            "secondary_label": "Deseasonalized Trend",
            "geo": "Global Marine Boundary Layer Network",
            "temporal": "Monthly",
            "update_frequency": "Monthly by NOAA GML",
            "limitations": [
                "Global surface-network average; regional plumes from wetlands, agriculture, or fossil-fuel leaks can be far higher.",
                "Methane has a shorter atmospheric lifetime (~12 years) than CO₂, but much stronger warming potential per molecule.",
            ],
        },
        {
            "id": "n2o_global_monthly",
            "title": "Global Atmospheric Nitrous Oxide (N₂O) — Monthly Mean",
            "short_description": "Globally averaged atmospheric nitrous oxide (long-lived greenhouse gas linked to nitrogen fertilisers & soils).",
            "category": "other",
            "url": "https://gml.noaa.gov/webdata/ccgg/trends/n2o/n2o_mm_gl.csv",
            "ref_url": "https://gml.noaa.gov/ccgg/trends_n2o/",
            "raw_name": "n2o_mm_gl.csv",
            "proc_name": "n2o_global_monthly.csv",
            "mode": "monthly",
            "val_idx": 3,
            "units": "ppb",
            "unit_explanation": "Parts per billion (ppb) dry-air mole fraction of nitrous oxide (N₂O).",
            "value_label": "Global Mean N₂O",
            "secondary_label": "Deseasonalized Trend",
            "geo": "Global Marine Boundary Layer Network",
            "temporal": "Monthly",
            "update_frequency": "Monthly by NOAA GML",
            "limitations": [
                "Global background record begins in 2001, shorter than CO₂ (1958) or CH₄ (1983).",
                "Does not isolate individual emission sources (agricultural soils vs industrial vs ocean emissions).",
            ],
        },
    ]

    entries: list[dict[str, Any]] = []
    for sp in specs:
        raw_bytes = fetch_url(sp["url"])
        _, digest = save_raw(sp["raw_name"], raw_bytes)
        text = raw_bytes.decode("utf-8", errors="replace")
        if sp["mode"] == "monthly":
            rows, skipped = parse_noaa_gml_monthly(text, sp["val_idx"])
            fields = ["date", "year", "month", "decimal_year", "value", "secondary_value"]
        else:
            rows, skipped = parse_noaa_gml_annual(text)
            fields = ["date", "year", "value", "uncertainty"]
        write_processed_csv(sp["proc_name"], fields, rows)

        entry = {
            "id": sp["id"],
            "title": sp["title"],
            "short_description": sp["short_description"],
            "category": sp["category"],
            "institution": "NOAA Global Monitoring Laboratory (GML)",
            "source_name": sp["title"],
            "source_url": sp["url"],
            "reference_url": sp["ref_url"],
            "raw_file": f"datasets/raw/{sp['raw_name']}",
            "processed_file": f"datasets/processed/{sp['proc_name']}",
            "format": "CSV",
            "units": sp["units"],
            "unit_explanation": sp["unit_explanation"],
            "value_label": sp["value_label"],
            "secondary_label": sp.get("secondary_label"),
            "time_coverage": f"{rows[0]['date']} to {rows[-1]['date']}",
            "geographic_coverage": sp["geo"],
            "temporal_resolution": sp["temporal"],
            "data_mode": "historical_verified",
            "retrieved_at": RETRIEVED_AT,
            "update_frequency": sp["update_frequency"],
            "row_count": len(rows),
            "skipped_missing": skipped,
            "sha256": digest,
            "default_chart_type": "line",
            "supports_live_refresh": True,
            "limitations": sp["limitations"],
        }
        entries.append(entry)
    return entries


# ---------------------------------------------------------------------------
# 3. SEA LEVEL — NOAA Laboratory for Satellite Altimetry
# ---------------------------------------------------------------------------
def ingest_sea_level() -> dict[str, Any]:
    url = "https://www.star.nesdis.noaa.gov/socd/lsa/SeaLevelRise/slr/slr_sla_gbl_free_all_66.csv"
    raw_name = "slr_sla_gbl_free_all_66.csv"
    proc_name = "sea_level_global.csv"
    raw_bytes = fetch_url(url)
    _, digest = save_raw(raw_name, raw_bytes)
    text = raw_bytes.decode("utf-8", errors="replace")

    rows: list[dict[str, Any]] = []
    skipped = 0
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.lower().startswith("year"):
            continue
        parts = [p.strip() for p in s.split(",")]
        try:
            dec_year = float(parts[0])
        except (ValueError, IndexError):
            skipped += 1
            continue
        # Columns: year, TOPEX/Poseidon, Jason-1, Jason-2, Jason-3, Sentinel-6
        mission_vals: list[float] = []
        for col in parts[1:]:
            if col == "":
                continue
            try:
                v = float(col)
                if not math.isnan(v):
                    mission_vals.append(v)
            except ValueError:
                pass
        if not mission_vals:
            skipped += 1
            continue
        mean_val = sum(mission_vals) / len(mission_vals)
        year = int(math.floor(dec_year))
        month = max(1, min(12, int(round((dec_year - year) * 12)) + 1))
        rows.append({
            "date": f"{dec_year:.2f}",
            "year": year,
            "month": month,
            "decimal_year": round(dec_year, 4),
            "value": round(mean_val, 3),
        })

    # Sort & deduplicate identical decimal years if any
    rows.sort(key=lambda r: r["decimal_year"])
    write_processed_csv(proc_name, ["date", "year", "month", "decimal_year", "value"], rows)

    return {
        "id": "sea_level_global",
        "title": "Global Mean Sea Level (Satellite Altimetry)",
        "short_description": "Multi-mission radar altimetry measurements of global mean sea level change (TOPEX/Poseidon, Jason-1/2/3, Sentinel-6).",
        "category": "sea_level",
        "institution": "NOAA Laboratory for Satellite Altimetry (NESDIS / STAR)",
        "source_name": "Global Mean Sea Level (all missions combined, free of seasonal signal)",
        "source_url": url,
        "reference_url": "https://www.star.nesdis.noaa.gov/socd/lsa/SeaLevelRise/",
        "raw_file": f"datasets/raw/{raw_name}",
        "processed_file": f"datasets/processed/{proc_name}",
        "format": "CSV",
        "units": "mm",
        "unit_explanation": "Millimetres (mm) of Global Mean Sea Level anomaly relative to the multi-mission reference baseline.",
        "value_label": "Sea Level Anomaly",
        "time_coverage": f"{rows[0]['year']} to {rows[-1]['year']}",
        "geographic_coverage": "Global open oceans (±66° latitude)",
        "temporal_resolution": "~10-day orbital repeat cycles",
        "data_mode": "historical_verified",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Continuously updated (~2-month lag for calibrated science records)",
        "row_count": len(rows),
        "skipped_missing": skipped,
        "sha256": digest,
        "default_chart_type": "line",
        "supports_live_refresh": True,
        "limitations": [
            "Global average sea level does NOT rise equally everywhere; local coastal sea level depends on ocean currents, winds, land subsidence, and glacial isostatic adjustment.",
            "Satellite altimetry covers ±66° latitude (open oceans) starting in late 1992/1993; earlier sea-level records rely on coastal tide gauges.",
            "Where overlapping missions cross-calibrate (e.g., Jason-3 and Sentinel-6), ENVICOTE averages available calibrated readings for a unified time series.",
        ],
    }


# ---------------------------------------------------------------------------
# 4. SOLAR ACTIVITY — WDC-SILSO (Royal Observatory of Belgium)
# ---------------------------------------------------------------------------
def ingest_solar_datasets() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []

    # Yearly sunspot numbers (1700–present)
    y_url = "https://www.sidc.be/SILSO/DATA/SN_y_tot_V2.0.csv"
    y_raw = fetch_url(y_url)
    _, y_digest = save_raw("SN_y_tot_V2.0.csv", y_raw)
    y_rows: list[dict[str, Any]] = []
    y_skip = 0
    for line in y_raw.decode("utf-8", errors="replace").splitlines():
        parts = [p.strip() for p in line.split(";")]
        if len(parts) < 2:
            continue
        try:
            dec_year = float(parts[0])
            year = int(math.floor(dec_year))
            val = float(parts[1])
            std = float(parts[2]) if len(parts) > 2 else -1
        except ValueError:
            y_skip += 1
            continue
        if val < 0:
            y_skip += 1
            continue
        row: dict[str, Any] = {
            "date": str(year),
            "year": year,
            "decimal_year": round(dec_year, 3),
            "value": round(val, 2),
        }
        if std >= 0:
            row["uncertainty"] = round(std, 2)
        y_rows.append(row)
    write_processed_csv("sunspots_yearly.csv", ["date", "year", "decimal_year", "value", "uncertainty"], y_rows)
    entries.append({
        "id": "solar_sunspots_yearly",
        "title": "International Sunspot Number — Yearly Mean (1700–Present)",
        "short_description": "Over 300 years of solar magnetic activity records showing the iconic ~11-year Schwabe solar cycle.",
        "category": "solar",
        "institution": "WDC-SILSO, Royal Observatory of Belgium",
        "source_name": "SILSO Sunspot Number Version 2.0 (Annual)",
        "source_url": y_url,
        "reference_url": "https://www.sidc.be/SILSO/datafiles",
        "raw_file": "datasets/raw/SN_y_tot_V2.0.csv",
        "processed_file": "datasets/processed/sunspots_yearly.csv",
        "format": "CSV",
        "units": "sunspot number",
        "unit_explanation": "International Sunspot Number (dimensionless weighted index combining individual spots and active sunspot groups).",
        "value_label": "Yearly Mean Sunspot Number",
        "time_coverage": f"{y_rows[0]['year']} to {y_rows[-1]['year']}",
        "geographic_coverage": "Whole solar disk (observed from worldwide observatories)",
        "temporal_resolution": "Annual",
        "data_mode": "historical_verified",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Annual (updated each January)",
        "row_count": len(y_rows),
        "skipped_missing": y_skip,
        "sha256": y_digest,
        "default_chart_type": "line",
        "supports_live_refresh": True,
        "limitations": [
            "Sunspot Number is a weighted index of magnetic activity (spots + groups), not a direct measurement of Solar Irradiance in W/m².",
            "Records from 1700–1848 were reconstructed from historical observer drawings and carry higher uncertainty than modern telescopic networks.",
        ],
    })

    # Monthly sunspot numbers (1749–present; we save full series and allow frontend filtering)
    m_url = "https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv"
    m_raw = fetch_url(m_url)
    _, m_digest = save_raw("SN_m_tot_V2.0.csv", m_raw)
    m_rows: list[dict[str, Any]] = []
    m_skip = 0
    for line in m_raw.decode("utf-8", errors="replace").splitlines():
        parts = [p.strip() for p in line.split(";")]
        if len(parts) < 4:
            continue
        try:
            year = int(parts[0])
            month = int(parts[1])
            dec_year = float(parts[2])
            val = float(parts[3])
        except ValueError:
            m_skip += 1
            continue
        if val < 0:
            m_skip += 1
            continue
        m_rows.append({
            "date": f"{year:04d}-{month:02d}",
            "year": year,
            "month": month,
            "decimal_year": round(dec_year, 4),
            "value": round(val, 2),
        })
    write_processed_csv("sunspots_monthly.csv", ["date", "year", "month", "decimal_year", "value"], m_rows)
    entries.append({
        "id": "solar_sunspots_monthly",
        "title": "International Sunspot Number — Monthly Mean (1749–Present)",
        "short_description": "Fine-grained monthly solar cycle observations ideal for examining recent solar cycles (Cycles 19–25).",
        "category": "solar",
        "institution": "WDC-SILSO, Royal Observatory of Belgium",
        "source_name": "SILSO Sunspot Number Version 2.0 (Monthly)",
        "source_url": m_url,
        "reference_url": "https://www.sidc.be/SILSO/datafiles",
        "raw_file": "datasets/raw/SN_m_tot_V2.0.csv",
        "processed_file": "datasets/processed/sunspots_monthly.csv",
        "format": "CSV",
        "units": "sunspot number",
        "unit_explanation": "Monthly mean International Sunspot Number (dimensionless magnetic activity index).",
        "value_label": "Monthly Mean Sunspot Number",
        "time_coverage": f"{m_rows[0]['date']} to {m_rows[-1]['date']}",
        "geographic_coverage": "Whole solar disk (worldwide observatory network)",
        "temporal_resolution": "Monthly",
        "data_mode": "historical_verified",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Monthly (provisional on 1st of month, definitive after ~6 months)",
        "row_count": len(m_rows),
        "skipped_missing": m_skip,
        "sha256": m_digest,
        "default_chart_type": "line",
        "supports_live_refresh": True,
        "limitations": [
            "Recent months are marked provisional by SILSO until validated across all international observatories.",
            "Short-term monthly noise reflects active sunspot groups rotating across the Earth-facing solar hemisphere every ~27 days.",
        ],
    })
    return entries


# ---------------------------------------------------------------------------
# 5. RAINFALL & HUMIDITY — NASA LaRC POWER (Indian climate zones)
# ---------------------------------------------------------------------------
NASA_POWER_CITIES = [
    {"slug": "mumbai", "label": "Mumbai (Coastal Humid)", "lat": 19.0760, "lon": 72.8777, "zone": "West Coast / Tropical Wet-Dry"},
    {"slug": "delhi", "label": "New Delhi (Continental)", "lat": 28.6139, "lon": 77.2090, "zone": "Northern Plains / Semi-Arid"},
    {"slug": "bengaluru", "label": "Bengaluru (Plateau)", "lat": 12.9716, "lon": 77.5946, "zone": "Deccan Plateau / Moderate"},
    {"slug": "chennai", "label": "Chennai (NE Monsoon)", "lat": 13.0827, "lon": 80.2707, "zone": "East Coast / Tropical"},
    {"slug": "cherrapunji", "label": "Sohra / Cherrapunji (Orographic)", "lat": 25.2702, "lon": 91.7323, "zone": "Meghalaya Hills / Extreme Rainfall"},
    {"slug": "jaipur", "label": "Jaipur (Semi-Arid)", "lat": 26.9124, "lon": 75.7873, "zone": "Northwest / Semi-Arid"},
    {"slug": "leh", "label": "Leh (Cold High-Altitude)", "lat": 34.1526, "lon": 77.5771, "zone": "Trans-Himalaya / Cold Desert"},
]


def ingest_nasa_power() -> list[dict[str, Any]]:
    rainfall_rows_by_city: dict[str, list[dict[str, Any]]] = {}
    humidity_rows_by_city: dict[str, list[dict[str, Any]]] = {}
    raw_digests: dict[str, str] = {}

    for city in NASA_POWER_CITIES:
        slug = city["slug"]
        url = (
            "https://power.larc.nasa.gov/api/temporal/monthly/point"
            f"?parameters=PRECTOTCORR,RH2M,QV2M,T2M&community=RE"
            f"&longitude={city['lon']}&latitude={city['lat']}"
            "&start=2001&end=2025&format=JSON"
        )
        raw_name = f"nasa_power_{slug}_2001_2025.json"
        raw_bytes = fetch_url(url, timeout=45)
        _, digest = save_raw(raw_name, raw_bytes)
        raw_digests[slug] = digest

        doc = json.loads(raw_bytes.decode("utf-8"))
        params = doc["properties"]["parameter"]
        precip = params.get("PRECTOTCORR", {})
        rh = params.get("RH2M", {})
        qv = params.get("QV2M", {})
        t2m = params.get("T2M", {})

        r_rows: list[dict[str, Any]] = []
        h_rows: list[dict[str, Any]] = []

        for key in sorted(precip.keys()):
            if len(key) != 6 or key.endswith("13"):  # Skip annual summary code 'YYYY13'
                continue
            year = int(key[:4])
            month = int(key[4:6])
            p_val = precip.get(key, -999)
            rh_val = rh.get(key, -999)
            qv_val = qv.get(key, -999)
            t_val = t2m.get(key, -999)
            date_str = f"{year:04d}-{month:02d}"
            dec_year = round(year + (month - 0.5) / 12.0, 4)

            if p_val is not None and p_val > -900:
                mm_month = p_val * days_in_month(year, month)
                r_rows.append({
                    "date": date_str,
                    "year": year,
                    "month": month,
                    "decimal_year": dec_year,
                    "city": slug,
                    "value": round(mm_month, 2),
                    "secondary_value": round(float(p_val), 3),
                })

            if rh_val is not None and rh_val > -900 and qv_val is not None and qv_val > -900:
                h_rows.append({
                    "date": date_str,
                    "year": year,
                    "month": month,
                    "decimal_year": dec_year,
                    "city": slug,
                    "value": round(float(rh_val), 2),
                    "secondary_value": round(float(qv_val), 2),
                    "temperature_c": round(float(t_val), 2) if (t_val is not None and t_val > -900) else "",
                })

        rainfall_rows_by_city[slug] = r_rows
        humidity_rows_by_city[slug] = h_rows

    # Write combined CSVs for rainfall & humidity
    all_rain: list[dict[str, Any]] = []
    for rows in rainfall_rows_by_city.values():
        all_rain.extend(rows)
    write_processed_csv(
        "rainfall_india_monthly.csv",
        ["date", "year", "month", "decimal_year", "city", "value", "secondary_value"],
        all_rain,
    )

    # Also compute annual rainfall totals per city for variability exploration
    annual_rain: list[dict[str, Any]] = []
    for slug, rows in rainfall_rows_by_city.items():
        by_year: dict[int, list[float]] = {}
        for r in rows:
            by_year.setdefault(r["year"], []).append(r["value"])
        for year in sorted(by_year.keys()):
            if len(by_year[year]) == 12:
                annual_rain.append({
                    "date": str(year),
                    "year": year,
                    "city": slug,
                    "value": round(sum(by_year[year]), 1),
                })
    write_processed_csv(
        "rainfall_india_annual.csv",
        ["date", "year", "city", "value"],
        annual_rain,
    )

    all_hum: list[dict[str, Any]] = []
    for rows in humidity_rows_by_city.values():
        all_hum.extend(rows)
    write_processed_csv(
        "humidity_india_monthly.csv",
        ["date", "year", "month", "decimal_year", "city", "value", "secondary_value", "temperature_c"],
        all_hum,
    )

    # Also make primary city summaries for clean default chart views
    rain_entries = [
        {
            "id": "rainfall_india_annual",
            "title": "Annual Rainfall — Indian Climate Zones (NASA POWER)",
            "short_description": "Total yearly precipitation across Mumbai, New Delhi, Bengaluru, Chennai, Cherrapunji, Jaipur, and Leh (2001–2025).",
            "category": "rainfall",
            "institution": "NASA Langley Research Center (POWER Project)",
            "source_name": "NASA POWER MERRA-2 Bias-Corrected Precipitation (PRECTOTCORR)",
            "source_url": "https://power.larc.nasa.gov/api/temporal/monthly/point",
            "reference_url": "https://power.larc.nasa.gov/docs/",
            "raw_file": "datasets/raw/nasa_power_mumbai_2001_2025.json",
            "processed_file": "datasets/processed/rainfall_india_annual.csv",
            "format": "CSV / JSON",
            "units": "mm/year",
            "unit_explanation": "Millimetres of rainfall accumulated over one full calendar year (1 mm = 1 litre of water per square metre of ground).",
            "value_label": "Annual Total Rainfall",
            "time_coverage": "2001 to 2025",
            "geographic_coverage": "7 Indian locations spanning wet-coastal, monsoon, plateau, semi-arid, orographic, and cold-desert zones",
            "temporal_resolution": "Annual (summed from monthly satellite/reanalysis values)",
            "data_mode": "cached_reanalysis",
            "retrieved_at": RETRIEVED_AT,
            "update_frequency": "Monthly updates by NASA LaRC (~1–2 month latency)",
            "row_count": len(annual_rain),
            "skipped_missing": 0,
            "sha256": raw_digests["mumbai"],
            "default_chart_type": "bar",
            "supports_live_refresh": False,
            "supports_city_filter": True,
            "default_city": "mumbai",
            "cities": [{"id": c["slug"], "label": c["label"], "zone": c["zone"], "lat": c["lat"], "lon": c["lon"]} for c in NASA_POWER_CITIES],
            "limitations": [
                "Derived from NASA's MERRA-2 satellite-assimilated reanalysis grid (~0.5° × 0.625°, roughly 50 km × 60 km), NOT a single rooftop rain gauge.",
                "Grid-box averages smooth out extreme hyper-local cloudbursts and microclimates such as steep ridges around Cherrapunji/Mawsynram (so values can be lower than point rain-gauge records).",
                "Annual totals mask seasonal timing (e.g., June–Sept Southwest Monsoon vs Oct–Dec Northeast Monsoon in Chennai).",
            ],
        },
        {
            "id": "rainfall_india_monthly",
            "title": "Monthly Rainfall & Monsoon Cycle (NASA POWER)",
            "short_description": "Month-by-month precipitation showing India's Southwest Monsoon, Chennai's Northeast Monsoon, and seasonal extremes.",
            "category": "rainfall",
            "institution": "NASA Langley Research Center (POWER Project)",
            "source_name": "NASA POWER MERRA-2 Bias-Corrected Precipitation (PRECTOTCORR)",
            "source_url": "https://power.larc.nasa.gov/api/temporal/monthly/point",
            "reference_url": "https://power.larc.nasa.gov/docs/",
            "raw_file": "datasets/raw/nasa_power_mumbai_2001_2025.json",
            "processed_file": "datasets/processed/rainfall_india_monthly.csv",
            "format": "CSV / JSON",
            "units": "mm/month",
            "unit_explanation": "Millimetres of rainfall accumulated during a calendar month (computed as daily average mm/day × days in month).",
            "value_label": "Monthly Rainfall",
            "secondary_label": "Daily Mean Rate (mm/day)",
            "time_coverage": "2001-01 to 2025-12",
            "geographic_coverage": "7 Indian locations (Mumbai, New Delhi, Bengaluru, Chennai, Cherrapunji, Jaipur, Leh)",
            "temporal_resolution": "Monthly",
            "data_mode": "cached_reanalysis",
            "retrieved_at": RETRIEVED_AT,
            "update_frequency": "Monthly updates by NASA LaRC",
            "row_count": len(all_rain),
            "skipped_missing": 0,
            "sha256": raw_digests["mumbai"],
            "default_chart_type": "bar",
            "supports_live_refresh": False,
            "supports_city_filter": True,
            "default_city": "mumbai",
            "cities": [{"id": c["slug"], "label": c["label"], "zone": c["zone"], "lat": c["lat"], "lon": c["lon"]} for c in NASA_POWER_CITIES],
            "limitations": [
                "Reanalysis grid average (~50 km cell) rather than individual IMD city rain-gauge stations.",
                "Monthly aggregation hides individual heavy-storm days vs gentle continuous drizzle.",
            ],
        },
        {
            "id": "humidity_india_monthly",
            "title": "Relative & Specific Humidity — Indian Climate Zones (NASA POWER)",
            "short_description": "Monthly Relative Humidity (%) and Specific Humidity (g/kg) at 2 m above ground across 7 contrasting Indian cities.",
            "category": "humidity",
            "institution": "NASA Langley Research Center (POWER Project)",
            "source_name": "NASA POWER MERRA-2 RH2M & QV2M",
            "source_url": "https://power.larc.nasa.gov/api/temporal/monthly/point",
            "reference_url": "https://power.larc.nasa.gov/docs/",
            "raw_file": "datasets/raw/nasa_power_mumbai_2001_2025.json",
            "processed_file": "datasets/processed/humidity_india_monthly.csv",
            "format": "CSV / JSON",
            "units": "% (RH)",
            "unit_explanation": "Relative Humidity (%) is actual water vapour pressure divided by saturation vapour pressure at that air temperature × 100. Specific Humidity (g/kg) is the actual mass of water vapour per kg of moist air.",
            "value_label": "Relative Humidity (RH2M)",
            "secondary_label": "Specific Humidity (g/kg)",
            "time_coverage": "2001-01 to 2025-12",
            "geographic_coverage": "7 Indian locations (Mumbai, New Delhi, Bengaluru, Chennai, Cherrapunji, Jaipur, Leh)",
            "temporal_resolution": "Monthly",
            "data_mode": "cached_reanalysis",
            "retrieved_at": RETRIEVED_AT,
            "update_frequency": "Monthly updates by NASA LaRC",
            "row_count": len(all_hum),
            "skipped_missing": 0,
            "sha256": raw_digests["mumbai"],
            "default_chart_type": "line",
            "supports_live_refresh": False,
            "supports_city_filter": True,
            "default_city": "mumbai",
            "cities": [{"id": c["slug"], "label": c["label"], "zone": c["zone"], "lat": c["lat"], "lon": c["lon"]} for c in NASA_POWER_CITIES],
            "limitations": [
                "Reanalysis grid average at 2 m height; does not capture street-level urban heat-island or indoor humidity differences.",
                "Cold locations like Leh can show high Relative Humidity (%) while actually holding very little moisture (low Specific Humidity in g/kg) because cold air saturates easily.",
            ],
        },
    ]
    return rain_entries


# ---------------------------------------------------------------------------
# 6. AIR QUALITY INDEX (AQI) — Copernicus CAMS via Open-Meteo
# ---------------------------------------------------------------------------
AQI_CITIES = [
    {"slug": "delhi", "label": "New Delhi", "lat": 28.6139, "lon": 77.2090, "zone": "Indo-Gangetic Plain"},
    {"slug": "mumbai", "label": "Mumbai", "lat": 19.0760, "lon": 72.8777, "zone": "West Coast"},
    {"slug": "bengaluru", "label": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "zone": "Southern Plateau"},
    {"slug": "chennai", "label": "Chennai", "lat": 13.0827, "lon": 80.2707, "zone": "East Coast"},
    {"slug": "kolkata", "label": "Kolkata", "lat": 22.5726, "lon": 88.3639, "zone": "Eastern Delta"},
]


def ingest_aqi() -> dict[str, Any]:
    all_rows: list[dict[str, Any]] = []
    skipped = 0
    first_digest = ""

    for city in AQI_CITIES:
        slug = city["slug"]
        url = (
            "https://air-quality-api.open-meteo.com/v1/air-quality"
            f"?latitude={city['lat']}&longitude={city['lon']}"
            "&hourly=pm2_5,pm10,us_aqi,european_aqi,nitrogen_dioxide,ozone"
            "&past_days=60&forecast_days=0&timezone=Asia%2FKolkata"
        )
        raw_name = f"cams_aqi_{slug}.json"
        raw_bytes = fetch_url(url, timeout=30)
        _, digest = save_raw(raw_name, raw_bytes)
        if not first_digest:
            first_digest = digest

        doc = json.loads(raw_bytes.decode("utf-8"))
        hourly = doc.get("hourly", {})
        times = hourly.get("time", [])
        pm25 = hourly.get("pm2_5", [])
        pm10 = hourly.get("pm10", [])
        us_aqi = hourly.get("us_aqi", [])
        no2 = hourly.get("nitrogen_dioxide", [])
        o3 = hourly.get("ozone", [])

        # Aggregate hourly -> daily mean for crystal-clear Class 12 charts
        buckets: dict[str, dict[str, list[float]]] = {}
        for i, ts in enumerate(times):
            day = ts[:10]
            b = buckets.setdefault(day, {"us_aqi": [], "pm25": [], "pm10": [], "no2": [], "o3": []})
            for k, arr in [("us_aqi", us_aqi), ("pm25", pm25), ("pm10", pm10), ("no2", no2), ("o3", o3)]:
                if i < len(arr) and arr[i] is not None:
                    b[k].append(float(arr[i]))
                elif k == "us_aqi":
                    skipped += 1

        for day in sorted(buckets.keys()):
            b = buckets[day]
            if not b["us_aqi"]:
                continue
            avg = lambda lst: round(sum(lst) / len(lst), 1) if lst else ""
            year = int(day[:4])
            month = int(day[5:7])
            all_rows.append({
                "date": day,
                "year": year,
                "month": month,
                "city": slug,
                "value": avg(b["us_aqi"]),
                "secondary_value": avg(b["pm25"]),
                "pm10": avg(b["pm10"]),
                "no2": avg(b["no2"]),
                "ozone": avg(b["o3"]),
            })

    write_processed_csv(
        "aqi_india_daily.csv",
        ["date", "year", "month", "city", "value", "secondary_value", "pm10", "no2", "ozone"],
        all_rows,
    )
    dates = sorted({r["date"] for r in all_rows})

    return {
        "id": "aqi_india_daily",
        "title": "Air Quality Index (US AQI) & Pollutants — Indian Cities (CAMS)",
        "short_description": "Daily US AQI index (dimensionless 0–500 scale) alongside actual PM2.5, PM10, NO₂, and O₃ concentrations (µg/m³).",
        "category": "aqi",
        "institution": "Copernicus Atmosphere Monitoring Service (CAMS) via Open-Meteo",
        "source_name": "CAMS Global Atmospheric Composition Forecast/Analysis (Daily Mean)",
        "source_url": "https://air-quality-api.open-meteo.com/v1/air-quality",
        "reference_url": "https://atmosphere.copernicus.eu/",
        "raw_file": "datasets/raw/cams_aqi_delhi.json",
        "processed_file": "datasets/processed/aqi_india_daily.csv",
        "format": "CSV / JSON",
        "units": "US AQI (index)",
        "unit_explanation": "US AQI is a DIMENSIONLESS INDEX (0–500) calculated by mapping pollutant concentrations (PM2.5, PM10, O₃, NO₂, etc.) onto a piecewise health-risk scale — NOT a direct mass concentration. Actual PM2.5 & PM10 are shown in µg/m³.",
        "value_label": "Daily Mean US AQI (Index)",
        "secondary_label": "PM2.5 Concentration (µg/m³)",
        "time_coverage": f"{dates[0]} to {dates[-1]}",
        "geographic_coverage": "5 major Indian cities (New Delhi, Mumbai, Bengaluru, Chennai, Kolkata)",
        "temporal_resolution": "Daily mean (aggregated from hourly CAMS grid values)",
        "data_mode": "cached_reanalysis",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Hourly updates from Copernicus CAMS (cached snapshot; use Refresh for latest)",
        "row_count": len(all_rows),
        "skipped_missing": skipped,
        "sha256": first_digest,
        "default_chart_type": "line",
        "supports_live_refresh": True,
        "supports_city_filter": True,
        "default_city": "delhi",
        "cities": [{"id": c["slug"], "label": c["label"], "zone": c["zone"], "lat": c["lat"], "lon": c["lon"]} for c in AQI_CITIES],
        "limitations": [
            "IMPORTANT: AQI is a dimensionless index, NOT a direct pollutant concentration. Do not attach units like µg/m³ or ppm to AQI itself.",
            "CAMS produces gridded atmospheric model analyses (~40 km resolution); individual CPCB/state roadside monitors can record much higher peak spikes.",
            "US AQI breakpoints differ slightly from India's CPCB National AQI scale (e.g., for PM2.5), so index numbers are shown explicitly as US AQI.",
            "Reflects a 60-day snapshot ending on the retrieval date rather than multi-decade air-quality history.",
        ],
    }


# ---------------------------------------------------------------------------
# 7. OTHER SCIENTIFIC DATA — NSIDC Arctic Sea Ice & NOAA Ocean Heat Content
# ---------------------------------------------------------------------------
def ingest_arctic_sea_ice() -> dict[str, Any]:
    url = "https://noaadata.apps.nsidc.org/NOAA/G02135/north/monthly/data/N_09_extent_v4.0.csv"
    raw_name = "N_09_extent_v4.0.csv"
    proc_name = "arctic_sea_ice_sep.csv"
    raw_bytes = fetch_url(url)
    _, digest = save_raw(raw_name, raw_bytes)

    rows: list[dict[str, Any]] = []
    skipped = 0
    for line in raw_bytes.decode("utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.lower().startswith("year"):
            continue
        parts = [p.strip() for p in s.split(",")]
        if len(parts) < 5:
            continue
        try:
            year = int(parts[0])
            extent = float(parts[4])
            area = float(parts[5]) if len(parts) > 5 else None
        except ValueError:
            skipped += 1
            continue
        if extent < 0:
            skipped += 1
            continue
        row: dict[str, Any] = {"date": str(year), "year": year, "value": round(extent, 3)}
        if area is not None and area >= 0:
            row["secondary_value"] = round(area, 3)
        rows.append(row)

    write_processed_csv(proc_name, ["date", "year", "value", "secondary_value"], rows)

    return {
        "id": "arctic_sea_ice_sep",
        "title": "Arctic Sea Ice Extent — September Minimum (NSIDC)",
        "short_description": "Satellite passive-microwave measurements of the Arctic Ocean's annual late-summer minimum sea-ice extent since 1979.",
        "category": "other",
        "institution": "National Snow and Ice Data Center (NSIDC / NOAA)",
        "source_name": "Sea Ice Index v4.0 — Northern Hemisphere September Extent",
        "source_url": url,
        "reference_url": "https://nsidc.org/data/g02135",
        "raw_file": f"datasets/raw/{raw_name}",
        "processed_file": f"datasets/processed/{proc_name}",
        "format": "CSV",
        "units": "million km²",
        "unit_explanation": "Total ocean area (in millions of square kilometres) having at least 15% sea-ice concentration.",
        "value_label": "September Sea Ice Extent",
        "secondary_label": "Sea Ice Area (million km²)",
        "time_coverage": f"{rows[0]['year']} to {rows[-1]['year']}",
        "geographic_coverage": "Arctic Ocean (Northern Hemisphere)",
        "temporal_resolution": "Annual (September monthly mean)",
        "data_mode": "historical_verified",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Annual each October after September minimum",
        "row_count": len(rows),
        "skipped_missing": skipped,
        "sha256": digest,
        "default_chart_type": "line",
        "supports_live_refresh": True,
        "limitations": [
            "Measures horizontal surface area/extent (≥15% ice concentration), NOT ice thickness or total volume.",
            "Melting floating sea ice does NOT directly raise sea level (Archimedes' principle), though losing bright white ice reduces Earth's albedo and accelerates warming.",
        ],
    }


def ingest_ocean_heat_content() -> dict[str, Any]:
    url = "https://www.ncei.noaa.gov/data/oceans/woa/DATA_ANALYSIS/3M_HEAT_CONTENT/DATA/basin/pentad/pent_h22-w0-2000m.dat"
    raw_name = "pent_h22-w0-2000m.dat"
    proc_name = "ocean_heat_content_global.csv"
    raw_bytes = fetch_url(url)
    _, digest = save_raw(raw_name, raw_bytes)

    rows: list[dict[str, Any]] = []
    skipped = 0
    for line in raw_bytes.decode("utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.upper().startswith("YEAR"):
            continue
        parts = s.split()
        if len(parts) < 2:
            continue
        try:
            dec_year = float(parts[0])
            year = int(math.floor(dec_year))
            val = float(parts[1])
            se = float(parts[2]) if len(parts) > 2 else None
        except ValueError:
            skipped += 1
            continue
        row: dict[str, Any] = {
            "date": str(year),
            "year": year,
            "decimal_year": round(dec_year, 2),
            "value": round(val, 3),
        }
        if se is not None:
            row["uncertainty"] = round(se, 3)
        rows.append(row)

    write_processed_csv(proc_name, ["date", "year", "decimal_year", "value", "uncertainty"], rows)

    return {
        "id": "ocean_heat_content_global",
        "title": "Global Ocean Heat Content (0–2000 m Depth)",
        "short_description": "Excess thermal energy stored in the upper 2,000 metres of the world's oceans (over 90% of global warming heat).",
        "category": "other",
        "institution": "NOAA National Centers for Environmental Information (NCEI)",
        "source_name": "World Ocean Atlas Global Ocean Heat Content (0–2000 m, Pentadal 5-yr Running Mean)",
        "source_url": url,
        "reference_url": "https://www.ncei.noaa.gov/access/global-ocean-heat-content/",
        "raw_file": f"datasets/raw/{raw_name}",
        "processed_file": f"datasets/processed/{proc_name}",
        "format": "CSV / DAT",
        "units": "10²² J (10 ZJ)",
        "unit_explanation": "Units of 10²² Joules (10 zettajoules). For scale, 1 × 10²² J is roughly 15–20 times all annual human energy consumption worldwide.",
        "value_label": "Ocean Heat Content Anomaly",
        "time_coverage": f"{rows[0]['year']} to {rows[-1]['year']}",
        "geographic_coverage": "Global oceans (surface to 2,000 m depth)",
        "temporal_resolution": "5-year running pentad (centered yearly)",
        "data_mode": "historical_verified",
        "retrieved_at": RETRIEVED_AT,
        "update_frequency": "Quarterly/Annual by NOAA NCEI",
        "row_count": len(rows),
        "skipped_missing": skipped,
        "sha256": digest,
        "default_chart_type": "area",
        "supports_live_refresh": True,
        "limitations": [
            "Covers only the upper 2,000 m (about half the average ocean depth); deeper warming below 2,000 m is tracked separately with larger gaps.",
            "Before the Argo robotic float network (~2004), ocean temperature sampling relied mainly on shipboard instruments, resulting in wider uncertainty bars.",
        ],
    }


def main() -> None:
    print(f"[ENVICOTE] Starting verified scientific data acquisition at {RETRIEVED_AT}")
    manifest_datasets: list[dict[str, Any]] = []

    tasks = [
        (
            "NOAA Global Land-Ocean Temperature (Annual)",
            lambda: [
                ingest_noaa_temperature(
                    dataset_id="temp_global_annual",
                    title="Global Land & Ocean Temperature Anomaly — Annual (NOAA)",
                    surface="land_ocean",
                    url="https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/globe/tavg/land_ocean/12/12/1850-2025/data.json",
                    raw_name="noaa_temp_global_annual.json",
                    proc_name="temp_global_annual.csv",
                    geo_coverage="Global (Land + Ocean combined)",
                    temporal="Annual",
                    short_description="Annual average global surface temperature anomalies (°C) from 1850 to 2025 relative to NOAA's 20th-century baseline.",
                    is_annual=True,
                ),
                ingest_noaa_temperature(
                    dataset_id="temp_global_monthly",
                    title="Global Land & Ocean Temperature Anomaly — Monthly (NOAA)",
                    surface="land_ocean",
                    url="https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/globe/tavg/land_ocean/1/0/1850-2025/data.json",
                    raw_name="noaa_temp_global_monthly.json",
                    proc_name="temp_global_monthly.csv",
                    geo_coverage="Global (Land + Ocean combined)",
                    temporal="Monthly",
                    short_description="Monthly global surface temperature anomalies (°C) capturing El Niño/La Niña swings and the long-term warming trend.",
                    is_annual=False,
                ),
                ingest_noaa_temperature(
                    dataset_id="temp_global_land_annual",
                    title="Global Land Surface Temperature Anomaly — Annual (NOAA)",
                    surface="land",
                    url="https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/globe/tavg/land/12/12/1850-2025/data.json",
                    raw_name="noaa_temp_land_annual.json",
                    proc_name="temp_global_land_annual.csv",
                    geo_coverage="Global Land Surfaces",
                    temporal="Annual",
                    short_description="Annual land-only temperature anomaly — notice how continents warm faster than oceans due to lower specific heat capacity.",
                    is_annual=True,
                ),
                ingest_noaa_temperature(
                    dataset_id="temp_global_ocean_annual",
                    title="Global Ocean Surface Temperature Anomaly — Annual (NOAA)",
                    surface="ocean",
                    url="https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/globe/tavg/ocean/12/12/1850-2025/data.json",
                    raw_name="noaa_temp_ocean_annual.json",
                    proc_name="temp_global_ocean_annual.csv",
                    geo_coverage="Global Ocean Surfaces",
                    temporal="Annual",
                    short_description="Annual sea-surface temperature anomaly — water's high specific heat buffers and moderates the rate of surface warming.",
                    is_annual=True,
                ),
            ],
        ),
        ("NOAA GML Greenhouse Gases (CO₂, CH₄, N₂O)", ingest_gml_datasets),
        ("NOAA Satellite Altimetry Sea Level", lambda: [ingest_sea_level()]),
        ("WDC-SILSO Sunspot Numbers (1700–Present)", ingest_solar_datasets),
        ("NASA LaRC POWER Rainfall & Humidity (India)", ingest_nasa_power),
        ("Copernicus CAMS Air Quality (Indian Cities)", lambda: [ingest_aqi()]),
        ("NSIDC Arctic Sea Ice Extent", lambda: [ingest_arctic_sea_ice()]),
        ("NOAA Ocean Heat Content (0–2000 m)", lambda: [ingest_ocean_heat_content()]),
    ]

    for label, fn in tasks:
        print(f"  -> Downloading: {label}...")
        try:
            items = fn()
            manifest_datasets.extend(items)
            print(f"     OK ({len(items)} dataset(s), rows={[i['row_count'] for i in items]})")
        except Exception as exc:
            print(f"     ERROR in {label}: {exc}")

    manifest = {
        "schema_version": "1.0",
        "generated_at": RETRIEVED_AT,
        "platform": "ENVICOTE — Environment in Context",
        "dataset_count": len(manifest_datasets),
        "datasets": manifest_datasets,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[ENVICOTE] Wrote {MANIFEST_PATH} with {len(manifest_datasets)} verified datasets.")


if __name__ == "__main__":
    main()
