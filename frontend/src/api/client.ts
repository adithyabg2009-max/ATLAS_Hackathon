import type {
  CategorySummary,
  DatasetDetailResponse,
  DatasetSummary,
  HealthResponse,
  InvestigationResponse,
  RefreshResponse,
  SearchResponse,
  SuggestedInvestigation,
} from '../types/api';

const API_BASE = '/api';

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.detail) detail = String(errBody.detail);
    } catch {
      // ignore non-json error bodies
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => fetchJson<HealthResponse>('/health'),

  categories: () => fetchJson<CategorySummary[]>('/categories'),

  datasets: (category?: string) =>
    fetchJson<DatasetSummary[]>(category ? `/datasets?category=${encodeURIComponent(category)}` : '/datasets'),

  datasetDetail: (
    datasetId: string,
    opts?: { city?: string; yearStart?: number; yearEnd?: number }
  ) => {
    const params = new URLSearchParams();
    if (opts?.city) params.set('city', opts.city);
    if (opts?.yearStart != null) params.set('year_start', String(opts.yearStart));
    if (opts?.yearEnd != null) params.set('year_end', String(opts.yearEnd));
    const qs = params.toString();
    return fetchJson<DatasetDetailResponse>(`/datasets/${encodeURIComponent(datasetId)}${qs ? `?${qs}` : ''}`);
  },

  refreshDataset: (datasetId: string) =>
    fetchJson<RefreshResponse>(`/datasets/${encodeURIComponent(datasetId)}/refresh`, { method: 'POST' }),

  downloadUrl: (datasetId: string, format: 'csv' | 'json', city?: string) => {
    const params = new URLSearchParams({ format });
    if (city) params.set('city', city);
    return `${API_BASE}/datasets/${encodeURIComponent(datasetId)}/download?${params.toString()}`;
  },

  search: (query: string) => fetchJson<SearchResponse>(`/search?q=${encodeURIComponent(query)}`),

  exploraSuggestions: () => fetchJson<SuggestedInvestigation[]>('/explora/suggestions'),

  investigate: (payload: {
    question: string;
    follow_up_context?: string;
    previous_topic?: string;
    city?: string;
  }) =>
    fetchJson<InvestigationResponse>('/explora/investigate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
};
