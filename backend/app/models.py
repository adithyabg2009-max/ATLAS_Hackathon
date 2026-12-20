"""Pydantic API schemas for ENVICOTE."""
from __future__ import annotations

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


DataMode = Literal["historical_verified", "cached_reanalysis", "live_refreshed"]


class CityOption(BaseModel):
    id: str
    label: str
    zone: str
    lat: float
    lon: float


class DatasetSummary(BaseModel):
    id: str
    title: str
    short_description: str
    category: str
    institution: str
    source_name: str
    source_url: str
    reference_url: str
    format: str
    units: str
    unit_explanation: str
    baseline_period: Optional[str] = None
    value_label: str
    secondary_label: Optional[str] = None
    time_coverage: str
    geographic_coverage: str
    temporal_resolution: str
    data_mode: DataMode
    retrieved_at: str
    update_frequency: str
    row_count: int
    skipped_missing: int = 0
    sha256: str
    default_chart_type: str = "line"
    supports_live_refresh: bool = False
    supports_city_filter: bool = False
    default_city: Optional[str] = None
    cities: list[CityOption] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class CategorySummary(BaseModel):
    id: str
    title: str
    short_title: str
    tagline: str
    description: str
    primary_units: str
    dataset_count: int
    primary_dataset_id: Optional[str] = None
    latest_coverage: str = ""
    institutions: list[str] = Field(default_factory=list)
    datasets: list[DatasetSummary] = Field(default_factory=list)


class GlossaryTerm(BaseModel):
    term: str
    definition: str


class EducationGuide(BaseModel):
    what_is_measured: str
    why_it_matters: str
    what_units_mean: str
    how_to_read_graph: str
    observed_patterns: str
    supported_conclusions: str
    data_limitations: str
    ncert_connections: list[str] = Field(default_factory=list)
    glossary: list[GlossaryTerm] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)
    aqi_notice: Optional[str] = None


class ComputedStat(BaseModel):
    label: str
    value: str
    detail: Optional[str] = None


class TrendStats(BaseModel):
    slope_per_year: Optional[float] = None
    slope_per_decade: Optional[float] = None
    r_squared: Optional[float] = None
    intercept: Optional[float] = None
    direction: Optional[str] = None
    change_total: Optional[float] = None
    change_percent: Optional[float] = None
    start_date: str
    end_date: str
    start_value: float
    end_value: float
    mean_value: float
    min_value: float
    min_date: str
    max_value: float
    max_date: str
    std_dev: float
    sample_size: int


class DatasetPoint(BaseModel):
    date: str
    year: int
    month: Optional[int] = None
    decimal_year: Optional[float] = None
    value: float
    secondary_value: Optional[float] = None
    uncertainty: Optional[float] = None
    city: Optional[str] = None
    extras: dict[str, Any] = Field(default_factory=dict)


class DatasetDetailResponse(BaseModel):
    metadata: DatasetSummary
    active_city: Optional[str] = None
    available_year_range: list[int]
    selected_year_range: list[int]
    points: list[DatasetPoint]
    stats: TrendStats
    highlights: list[ComputedStat]
    education: EducationGuide
    monthly_climatology: Optional[list[dict[str, Any]]] = None
    trendline: Optional[list[dict[str, Any]]] = None


class SearchResultItem(BaseModel):
    type: Literal["category", "dataset", "investigation"]
    id: str
    title: str
    subtitle: str
    target_route: str
    category: Optional[str] = None
    units: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]


class PipelineStep(BaseModel):
    step: int
    title: str
    status: Literal["complete", "limited", "skipped"]
    summary: str


class ChartTrace(BaseModel):
    name: str
    type: Literal["scatter", "bar"]
    mode: Optional[str] = None
    x: list[Any]
    y: list[float]
    color: Optional[str] = None
    fill: Optional[str] = None
    dash: Optional[str] = None
    yaxis: Optional[str] = None


class ChartSpec(BaseModel):
    title: str
    subtitle: str
    chart_kind: Literal["line", "bar", "scatter", "dual_line", "area"]
    x_title: str
    y_title: str
    y2_title: Optional[str] = None
    units: str
    traces: list[ChartTrace]
    annotation: Optional[str] = None


class EvidenceSections(BaseModel):
    observed_facts: list[str]
    possible_interpretations: list[str]
    hypotheses: list[str]
    cannot_be_established: list[str]


class InvestigationRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)
    follow_up_context: Optional[str] = None
    previous_topic: Optional[str] = None
    city: Optional[str] = None


class InvestigationResponse(BaseModel):
    investigation_id: str
    question: str
    supported: bool
    topic: str
    topic_label: str
    variables_required: list[str]
    explanation_engine: str
    explanation_engine_label: str
    is_deterministic_fallback: bool
    summary_answer: str
    student_explanation: str
    evidence: EvidenceSections
    pipeline: list[PipelineStep]
    datasets_used: list[DatasetSummary]
    key_stats: list[ComputedStat]
    chart: Optional[ChartSpec] = None
    secondary_chart: Optional[ChartSpec] = None
    missing_data_reason: Optional[str] = None
    follow_up_questions: list[str] = Field(default_factory=list)
    suggested_investigations: list[dict[str, str]] = Field(default_factory=list)
    glossary: list[GlossaryTerm] = Field(default_factory=list)


class RefreshResponse(BaseModel):
    dataset_id: str
    status: str
    data_mode: DataMode
    row_count: int
    time_coverage: str
    retrieved_at: str
    message: str


class HealthResponse(BaseModel):
    status: str
    dataset_count: int
    ai_provider: str
    ai_provider_label: str
    manifest_generated_at: str
