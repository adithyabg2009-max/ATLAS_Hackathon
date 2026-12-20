export type DataMode = 'historical_verified' | 'cached_reanalysis' | 'live_refreshed';

export interface CityOption {
  id: string;
  label: string;
  zone: string;
  lat: number;
  lon: number;
}

export interface DatasetSummary {
  id: string;
  title: string;
  short_description: string;
  category: string;
  institution: string;
  source_name: string;
  source_url: string;
  reference_url: string;
  format: string;
  units: string;
  unit_explanation: string;
  baseline_period?: string | null;
  value_label: string;
  secondary_label?: string | null;
  time_coverage: string;
  geographic_coverage: string;
  temporal_resolution: string;
  data_mode: DataMode;
  retrieved_at: string;
  update_frequency: string;
  row_count: number;
  skipped_missing: number;
  sha256: string;
  default_chart_type: string;
  supports_live_refresh: boolean;
  supports_city_filter: boolean;
  default_city?: string | null;
  cities: CityOption[];
  limitations: string[];
}

export interface CategorySummary {
  id: string;
  title: string;
  short_title: string;
  tagline: string;
  description: string;
  primary_units: string;
  dataset_count: number;
  primary_dataset_id?: string | null;
  latest_coverage: string;
  institutions: string[];
  datasets: DatasetSummary[];
}

export interface GlossaryTerm {
  term: string;
  definition: string;
}

export interface EducationGuide {
  what_is_measured: string;
  why_it_matters: string;
  what_units_mean: string;
  how_to_read_graph: string;
  observed_patterns: string;
  supported_conclusions: string;
  data_limitations: string;
  ncert_connections: string[];
  glossary: GlossaryTerm[];
  follow_up_questions: string[];
  aqi_notice?: string | null;
}

export interface ComputedStat {
  label: string;
  value: string;
  detail?: string | null;
}

export interface TrendStats {
  slope_per_year?: number | null;
  slope_per_decade?: number | null;
  r_squared?: number | null;
  intercept?: number | null;
  direction?: string | null;
  change_total?: number | null;
  change_percent?: number | null;
  start_date: string;
  end_date: string;
  start_value: number;
  end_value: number;
  mean_value: number;
  min_value: number;
  min_date: string;
  max_value: number;
  max_date: string;
  std_dev: number;
  sample_size: number;
}

export interface DatasetPoint {
  date: string;
  year: number;
  month?: number | null;
  decimal_year?: number | null;
  value: number;
  secondary_value?: number | null;
  uncertainty?: number | null;
  city?: string | null;
  extras: Record<string, number>;
}

export interface MonthlyClimatologyPoint {
  month: number;
  label: string;
  mean: number;
  min: number;
  max: number;
  count: number;
}

export interface DatasetDetailResponse {
  metadata: DatasetSummary;
  active_city?: string | null;
  available_year_range: [number, number];
  selected_year_range: [number, number];
  points: DatasetPoint[];
  stats: TrendStats;
  highlights: ComputedStat[];
  education: EducationGuide;
  monthly_climatology?: MonthlyClimatologyPoint[] | null;
  trendline?: Array<{ date: string; y: number }> | null;
}

export interface SearchResultItem {
  type: 'category' | 'dataset' | 'investigation';
  id: string;
  title: string;
  subtitle: string;
  target_route: string;
  category?: string | null;
  units?: string | null;
}

export interface SearchResponse {
  query: string;
  results: SearchResultItem[];
}

export interface PipelineStep {
  step: number;
  title: string;
  status: 'complete' | 'limited' | 'skipped';
  summary: string;
}

export interface ChartTrace {
  name: string;
  type: 'scatter' | 'bar';
  mode?: string | null;
  x: Array<string | number>;
  y: number[];
  color?: string | null;
  fill?: string | null;
  dash?: string | null;
  yaxis?: string | null;
}

export interface ChartSpec {
  title: string;
  subtitle: string;
  chart_kind: 'line' | 'bar' | 'scatter' | 'dual_line' | 'area';
  x_title: string;
  y_title: string;
  y2_title?: string | null;
  units: string;
  traces: ChartTrace[];
  annotation?: string | null;
}

export interface EvidenceSections {
  observed_facts: string[];
  possible_interpretations: string[];
  hypotheses: string[];
  cannot_be_established: string[];
}

export interface SuggestedInvestigation {
  title: string;
  category: string;
  description: string;
}

export interface InvestigationResponse {
  investigation_id: string;
  question: string;
  supported: boolean;
  topic: string;
  topic_label: string;
  variables_required: string[];
  explanation_engine: string;
  explanation_engine_label: string;
  is_deterministic_fallback: boolean;
  summary_answer: string;
  student_explanation: string;
  evidence: EvidenceSections;
  pipeline: PipelineStep[];
  datasets_used: DatasetSummary[];
  key_stats: ComputedStat[];
  chart?: ChartSpec | null;
  secondary_chart?: ChartSpec | null;
  missing_data_reason?: string | null;
  follow_up_questions: string[];
  suggested_investigations: SuggestedInvestigation[];
  glossary: GlossaryTerm[];
}

export interface RefreshResponse {
  dataset_id: string;
  status: string;
  data_mode: DataMode;
  row_count: number;
  time_coverage: string;
  retrieved_at: string;
  message: string;
}

export interface HealthResponse {
  status: string;
  dataset_count: number;
  ai_provider: string;
  ai_provider_label: string;
  manifest_generated_at: string;
}
