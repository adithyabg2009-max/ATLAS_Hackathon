"""FastAPI application entrypoint for ENVICOTE."""
from __future__ import annotations

import json
import math
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from .analytics import compute_monthly_climatology, compute_series_stats
from .config import CORS_ORIGINS, get_active_ai_provider
from .data_store import store
from .education import CATEGORY_DEFINITIONS, build_education_guide
from .explora_engine import SUGGESTED_INVESTIGATIONS, run_investigation
from .models import (
    CategorySummary,
    DatasetDetailResponse,
    DatasetPoint,
    DatasetSummary,
    HealthResponse,
    InvestigationRequest,
    InvestigationResponse,
    RefreshResponse,
    SearchResponse,
    SearchResultItem,
)

app = FastAPI(
    title="ENVICOTE API",
    description="Environment in Context — Verified Scientific Data & EXPLORA Investigation Backend",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _safe_float(v: Any) -> Optional[float]:
    if v is None:
        return None
    try:
        fv = float(v)
        return None if (math.isnan(fv) or math.isinf(fv)) else fv
    except (ValueError, TypeError):
        return None


@app.get("/api/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    provider_id, provider_label = get_active_ai_provider()
    return HealthResponse(
        status="ok",
        dataset_count=len(store.list_metadata()),
        ai_provider=provider_id,
        ai_provider_label=provider_label,
        manifest_generated_at=store.manifest_generated_at,
    )


@app.get("/api/categories", response_model=list[CategorySummary])
def list_categories() -> list[CategorySummary]:
    results: list[CategorySummary] = []
    for cat_def in CATEGORY_DEFINITIONS:
        items = store.list_metadata(category=cat_def["id"])
        institutions = sorted({i["institution"] for i in items})
        primary = items[0] if items else None
        results.append(
            CategorySummary(
                id=cat_def["id"],
                title=cat_def["title"],
                short_title=cat_def["short_title"],
                tagline=cat_def["tagline"],
                description=cat_def["description"],
                primary_units=cat_def["primary_units"],
                dataset_count=len(items),
                primary_dataset_id=primary["id"] if primary else None,
                latest_coverage=primary["time_coverage"] if primary else "",
                institutions=institutions,
                datasets=[DatasetSummary(**i) for i in items],
            )
        )
    return results


@app.get("/api/datasets", response_model=list[DatasetSummary])
def list_datasets(category: Optional[str] = Query(default=None)) -> list[DatasetSummary]:
    items = store.list_metadata(category=category)
    return [DatasetSummary(**i) for i in items]


@app.get("/api/datasets/{dataset_id}", response_model=DatasetDetailResponse)
def get_dataset_detail(
    dataset_id: str,
    city: Optional[str] = Query(default=None),
    year_start: Optional[int] = Query(default=None),
    year_end: Optional[int] = Query(default=None),
) -> DatasetDetailResponse:
    meta = store.get_metadata(dataset_id)
    if not meta:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")

    active_city = (city or meta.get("default_city")) if meta.get("supports_city_filter") else None
    try:
        avail_range = store.get_available_year_range(dataset_id, city=active_city)
        df = store.get_dataframe(dataset_id, city=active_city, year_start=year_start, year_end=year_end)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    if df.empty:
        raise HTTPException(status_code=404, detail="No observations found for the selected time range and filters.")

    computed = compute_series_stats(df)
    stats = computed["stats"]
    edu = build_education_guide(meta, stats)
    climatology = compute_monthly_climatology(df)

    # Convert dataframe rows to clean typed points
    known_cols = {"date", "year", "month", "decimal_year", "value", "secondary_value", "uncertainty", "city"}
    extra_cols = [c for c in df.columns if c not in known_cols]
    points: list[DatasetPoint] = []
    for row in df.to_dict(orient="records"):
        extras = {c: _safe_float(row.get(c)) for c in extra_cols if _safe_float(row.get(c)) is not None}
        points.append(
            DatasetPoint(
                date=str(row["date"]),
                year=int(row["year"]),
                month=int(row["month"]) if row.get("month") is not None and str(row.get("month")) != "<NA>" else None,
                decimal_year=_safe_float(row.get("decimal_year")),
                value=float(row["value"]),
                secondary_value=_safe_float(row.get("secondary_value")),
                uncertainty=_safe_float(row.get("uncertainty")),
                city=str(row["city"]) if row.get("city") is not None else None,
                extras=extras,
            )
        )

    unit_short = meta["units"].split("(")[0].strip()
    highlights = [
        {"label": "Latest Reading", "value": f"{stats['end_value']:.2f} {unit_short}", "detail": stats["end_date"]},
        {"label": "Period Mean", "value": f"{stats['mean_value']:.2f} {unit_short}", "detail": f"{stats['sample_size']:,} observations"},
        {
            "label": "Peak Value",
            "value": f"{stats['max_value']:.2f} {unit_short}",
            "detail": f"Recorded {stats['max_date']}",
        },
        {
            "label": "Linear Trend" if stats["slope_per_decade"] is not None else "Min Value",
            "value": (
                f"{stats['slope_per_decade']:+.3f} /dec"
                if stats["slope_per_decade"] is not None
                else f"{stats['min_value']:.2f} {unit_short}"
            ),
            "detail": (
                f"R² = {stats['r_squared']:.3f}"
                if stats["slope_per_decade"] is not None and stats["r_squared"] is not None
                else f"Recorded {stats['min_date']}"
            ),
        },
    ]

    selected_range = [int(df["year"].min()), int(df["year"].max())]
    return DatasetDetailResponse(
        metadata=DatasetSummary(**meta),
        active_city=active_city,
        available_year_range=avail_range,
        selected_year_range=selected_range,
        points=points,
        stats=stats,
        highlights=highlights,
        education=edu,
        monthly_climatology=climatology or None,
        trendline=computed["trendline"],
    )


@app.get("/api/datasets/{dataset_id}/download")
def download_dataset(
    dataset_id: str,
    fmt: str = Query(default="csv", alias="format", pattern="^(csv|json)$"),
    city: Optional[str] = Query(default=None),
):
    meta = store.get_metadata(dataset_id)
    if not meta:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")

    if fmt == "csv" and not city:
        path = store.get_processed_path(dataset_id)
        return FileResponse(path, media_type="text/csv", filename=f"{dataset_id}.csv")

    df = store.get_dataframe(dataset_id, city=city)
    if fmt == "csv":
        from fastapi.responses import Response
        return Response(
            content=df.to_csv(index=False),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{dataset_id}_{city}.csv"'},
        )
    records = json.loads(df.to_json(orient="records"))
    return JSONResponse(content={"metadata": meta, "records": records})


@app.post("/api/datasets/{dataset_id}/refresh", response_model=RefreshResponse)
def refresh_dataset(dataset_id: str) -> RefreshResponse:
    try:
        result = store.refresh_dataset(dataset_id)
        return RefreshResponse(**result)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Upstream scientific repository refresh failed: {exc}") from exc


@app.get("/api/search", response_model=SearchResponse)
def search_platform(q: str = Query(default="", min_length=0, max_length=120)) -> SearchResponse:
    query = q.strip().lower()
    results: list[SearchResultItem] = []

    for cat in CATEGORY_DEFINITIONS:
        hay = f"{cat['title']} {cat['short_title']} {cat['tagline']} {cat['description']} {cat['primary_units']}".lower()
        if not query or query in hay:
            results.append(
                SearchResultItem(
                    type="category",
                    id=cat["id"],
                    title=cat["title"],
                    subtitle=cat["tagline"],
                    target_route=f"/explorer/{cat['id']}",
                    category=cat["id"],
                    units=cat["primary_units"],
                )
            )

    for ds in store.list_metadata():
        hay = f"{ds['title']} {ds['short_description']} {ds['institution']} {ds['category']} {ds['units']}".lower()
        if query and query in hay:
            results.append(
                SearchResultItem(
                    type="dataset",
                    id=ds["id"],
                    title=ds["title"],
                    subtitle=f"{ds['institution']} · {ds['time_coverage']}",
                    target_route=f"/explorer/{ds['category']}?dataset={ds['id']}",
                    category=ds["category"],
                    units=ds["units"],
                )
            )

    for inv in SUGGESTED_INVESTIGATIONS:
        hay = f"{inv['title']} {inv['category']} {inv['description']}".lower()
        if query and query in hay:
            results.append(
                SearchResultItem(
                    type="investigation",
                    id=inv["title"],
                    title=inv["title"],
                    subtitle=f"EXPLORA Investigation · {inv['category']}",
                    target_route=f"/explora?q={inv['title'].replace(' ', '+')}",
                )
            )

    return SearchResponse(query=q, results=results[:14])


@app.get("/api/explora/suggestions")
def explora_suggestions() -> list[dict[str, str]]:
    return SUGGESTED_INVESTIGATIONS


@app.post("/api/explora/investigate", response_model=InvestigationResponse)
def explora_investigate(payload: InvestigationRequest) -> InvestigationResponse:
    result = run_investigation(
        question=payload.question.strip(),
        follow_up_context=payload.follow_up_context,
        previous_topic=payload.previous_topic,
        preferred_city=payload.city,
    )
    return InvestigationResponse(**result)
