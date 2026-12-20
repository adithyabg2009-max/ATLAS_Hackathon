import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  ArrowLeft,
  BarChart2,
  CalendarRange,
  LineChart,
  MapPin,
  Ruler,
  ScatterChart,
  Telescope,
} from 'lucide-react';
import { api } from '../api/client';
import { CATEGORY_ORDER, getCategoryVisual } from '../data/categories';
import type { CategorySummary, DatasetDetailResponse } from '../types/api';
import { DataBadge } from '../components/DataBadge';
import { EducationPanel } from '../components/EducationPanel';
import { EmptyState, ErrorState, LoadingState } from '../components/LoadingState';
import { PlotlyChart } from '../components/PlotlyChart';
import { ProvenanceCard } from '../components/ProvenanceCard';

type ChartMode = 'line' | 'bar' | 'scatter' | 'area';

export const CategoryPage: React.FC = () => {
  const { categoryId = 'temperature' } = useParams<{ categoryId: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const vis = getCategoryVisual(categoryId);
  const Icon = vis.icon;

  const [categoryInfo, setCategoryInfo] = useState<CategorySummary | null>(null);
  const [selectedDatasetId, setSelectedDatasetId] = useState<string>('');
  const [selectedCity, setSelectedCity] = useState<string>('');
  const [yearStart, setYearStart] = useState<number | undefined>(undefined);
  const [yearEnd, setYearEnd] = useState<number | undefined>(undefined);
  const [chartMode, setChartMode] = useState<ChartMode>('line');
  const [showTrendline, setShowTrendline] = useState(true);
  const [showSecondary, setShowSecondary] = useState(true);

  const [detail, setDetail] = useState<DatasetDetailResponse | null>(null);
  const [loadingCat, setLoadingCat] = useState(true);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [toast, setToast] = useState<{ kind: 'ok' | 'err'; text: string } | null>(null);

  useEffect(() => {
    let active = true;
    setLoadingCat(true);
    setError(null);
    setDetail(null);
    setYearStart(undefined);
    setYearEnd(undefined);
    setSelectedCity('');

    api
      .categories()
      .then((cats) => {
        if (!active) return;
        const found = cats.find((c) => c.id === categoryId) ?? null;
        if (!found) {
          setError(`Unknown scientific category: "${categoryId}".`);
          setCategoryInfo(null);
          return;
        }
        setCategoryInfo(found);
        const qpDs = searchParams.get('dataset');
        const matched = found.datasets.find((d) => d.id === qpDs) ?? found.datasets[0];
        if (matched) {
          setSelectedDatasetId(matched.id);
          setSelectedCity(matched.default_city ?? '');
          const defChart = matched.default_chart_type as ChartMode;
          setChartMode(['line', 'bar', 'scatter', 'area'].includes(defChart) ? defChart : 'line');
        }
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load category');
      })
      .finally(() => {
        if (active) setLoadingCat(false);
      });

    return () => {
      active = false;
    };
  }, [categoryId]);

  const fetchDetail = useCallback(() => {
    if (!selectedDatasetId) return;
    setLoadingDetail(true);
    setError(null);
    api
      .datasetDetail(selectedDatasetId, {
        city: selectedCity || undefined,
        yearStart,
        yearEnd,
      })
      .then((res) => {
        setDetail(res);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : 'Failed to load dataset observations');
      })
      .finally(() => setLoadingDetail(false));
  }, [selectedDatasetId, selectedCity, yearStart, yearEnd]);

  useEffect(() => {
    if (selectedDatasetId) {
      fetchDetail();
    }
  }, [fetchDetail, selectedDatasetId]);

  const handleDatasetChange = (dsId: string) => {
    setSelectedDatasetId(dsId);
    setYearStart(undefined);
    setYearEnd(undefined);
    const meta = categoryInfo?.datasets.find((d) => d.id === dsId);
    setSelectedCity(meta?.default_city ?? '');
    if (meta?.default_chart_type) {
      const def = meta.default_chart_type as ChartMode;
      setChartMode(['line', 'bar', 'scatter', 'area'].includes(def) ? def : 'line');
    }
    setSearchParams({ dataset: dsId }, { replace: true });
  };

  const handleRefresh = async () => {
    if (!detail) return;
    setRefreshing(true);
    setToast(null);
    try {
      const res = await api.refreshDataset(detail.metadata.id);
      setToast({ kind: 'ok', text: res.message });
      fetchDetail();
    } catch (err) {
      setToast({
        kind: 'err',
        text: err instanceof Error ? err.message : 'Live refresh failed',
      });
    } finally {
      setRefreshing(false);
    }
  };

  const applyTimePreset = (yearsBack: number | null) => {
    if (!detail) return;
    const [minY, maxY] = detail.available_year_range;
    if (yearsBack === null) {
      setYearStart(undefined);
      setYearEnd(undefined);
    } else {
      setYearStart(Math.max(minY, maxY - yearsBack + 1));
      setYearEnd(maxY);
    }
  };

  const hasSecondary = useMemo(
    () =>
      Boolean(
        detail?.points.some((p) => p.secondary_value != null) && detail?.metadata.secondary_label
      ),
    [detail]
  );

  // Build primary observatory Plotly traces & layout
  const { plotData, plotLayout } = useMemo(() => {
    if (!detail) return { plotData: [], plotLayout: {} };
    const { metadata, points, trendline } = detail;
    const xVals = points.map((p) => (p.date.includes('-') && p.date.length >= 7 ? p.date : p.year));
    const yVals = points.map((p) => p.value);
    const isDualAxis =
      hasSecondary &&
      showSecondary &&
      (metadata.category === 'aqi' || metadata.category === 'humidity');

    const traces: Record<string, unknown>[] = [];
    if (chartMode === 'bar') {
      traces.push({
        name: `${metadata.value_label} (${metadata.units})`,
        type: 'bar',
        x: xVals,
        y: yVals,
        marker: {
          color:
            metadata.category === 'temperature'
              ? yVals.map((v) => (v >= 0 ? '#DF7A62' : '#6EA0D6'))
              : vis.chartColor,
          opacity: 0.9,
        },
        hovertemplate: `%{x}<br><b>%{y:.2f}</b> ${metadata.units}<extra></extra>`,
      });
    } else {
      traces.push({
        name: `${metadata.value_label} (${metadata.units})`,
        type: 'scatter',
        mode:
          chartMode === 'scatter'
            ? 'markers'
            : points.length > 220
            ? 'lines'
            : 'lines+markers',
        connectgaps: false,
        x: xVals,
        y: yVals,
        line: { color: vis.chartColor, width: points.length > 400 ? 1.5 : 2.2 },
        marker: {
          color: vis.chartColor,
          size: chartMode === 'scatter' ? 6 : 4,
          opacity: chartMode === 'scatter' ? 0.88 : 0.92,
        },
        fill: chartMode === 'area' ? 'tozeroy' : undefined,
        fillcolor: chartMode === 'area' ? vis.areaFill : undefined,
        hovertemplate: `%{x}<br><b>%{y:.2f}</b> ${metadata.units}<extra></extra>`,
      });
    }

    if (hasSecondary && showSecondary && metadata.secondary_label) {
      traces.push({
        name: metadata.secondary_label,
        type: 'scatter',
        mode: 'lines',
        connectgaps: false,
        x: xVals,
        y: points.map((p) => p.secondary_value),
        yaxis: isDualAxis ? 'y2' : 'y',
        line: {
          color: isDualAxis ? '#9BC0CE' : '#D89B4E',
          width: 1.9,
          dash: isDualAxis ? 'solid' : 'dot',
        },
        hovertemplate: `%{x}<br>${metadata.secondary_label}: <b>%{y:.2f}</b><extra></extra>`,
      });
    }

    if (showTrendline && trendline && trendline.length === points.length && chartMode !== 'bar') {
      const slopeLabel =
        detail.stats.slope_per_decade != null
          ? `${detail.stats.slope_per_decade >= 0 ? '+' : ''}${detail.stats.slope_per_decade.toFixed(3)}/dec`
          : 'OLS Fit';
      traces.push({
        name: `Linear Trend (${slopeLabel})`,
        type: 'scatter',
        mode: 'lines',
        x: xVals,
        y: trendline.map((t) => t.y),
        line: { color: vis.trendColor, width: 1.9, dash: 'dash' },
        hovertemplate: `%{x}<br>Linear fit: <b>%{y:.2f}</b><extra></extra>`,
      });
    }

    const layout: Record<string, unknown> = {
      margin: { t: 50, r: isDualAxis ? 70 : 28, b: 56, l: 68 },
      xaxis: {
        title: {
          text: metadata.temporal_resolution.toLowerCase().includes('daily') ? 'Date' : 'Observation Period',
        },
      },
      yaxis: {
        title: { text: `${metadata.value_label} (${metadata.units})` },
      },
    };
    if (isDualAxis && metadata.secondary_label) {
      layout.yaxis2 = {
        title: { text: metadata.secondary_label, font: { color: '#9BC0CE', size: 12 } },
        tickfont: { color: '#9BC0CE', size: 11, family: '"JetBrains Mono", monospace' },
        overlaying: 'y',
        side: 'right',
        showgrid: false,
      };
    }
    return { plotData: traces, plotLayout: layout };
  }, [detail, chartMode, showTrendline, showSecondary, hasSecondary, vis]);

  // Editorial warm-paper climatology chart for monthly series
  const climatologyChart = useMemo(() => {
    if (!detail?.monthly_climatology || detail.monthly_climatology.length < 6) return null;
    const rows = detail.monthly_climatology;
    return {
      data: [
        {
          name: `Monthly Mean (${detail.metadata.units})`,
          type: 'bar',
          x: rows.map((r) => r.label),
          y: rows.map((r) => r.mean),
          marker: { color: '#174C3C', opacity: 0.88 },
          hovertemplate: `%{x}<br>Mean: <b>%{y:.2f}</b> ${detail.metadata.units}<extra></extra>`,
        },
      ],
      layout: {
        height: 290,
        margin: { t: 32, r: 24, b: 46, l: 64 },
        xaxis: { title: { text: 'Calendar Month (Jan–Dec)' } },
        yaxis: { title: { text: `Average (${detail.metadata.units})` } },
      },
    };
  }, [detail]);

  const exploraLinkQuestion = useMemo(() => {
    const map: Record<string, string> = {
      temperature: "Is Earth's temperature increasing?",
      co2: 'How has atmospheric CO2 changed?',
      aqi: 'What is happening to air quality in Delhi vs Bengaluru?',
      rainfall: 'Does rainfall vary between different years?',
      humidity: 'How does humidity differ between coastal and inland cities?',
      sea_level: 'How is sea level changing?',
      solar: 'How does solar activity change over time?',
      other: 'How is Arctic sea ice changing?',
    };
    return map[categoryId] ?? "Is Earth's temperature increasing?";
  }, [categoryId]);

  if (loadingCat) {
    return (
      <div className="mx-auto max-w-editorial px-4 py-14 sm:px-6 lg:px-8">
        <LoadingState message={`Preparing ${vis.title} research workspace…`} />
      </div>
    );
  }

  if (!categoryInfo) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 lg:px-8">
        <ErrorState title="Category Not Found" message={error ?? 'Category does not exist.'} />
        <div className="mt-6 text-center">
          <Link to="/explorer" className="btn-outline-editorial">
            <ArrowLeft className="h-4 w-4" />
            Return to Data Explorer
          </Link>
        </div>
      </div>
    );
  }

  const activeMeta =
    detail?.metadata ?? categoryInfo.datasets.find((d) => d.id === selectedDatasetId);

  return (
    <div className="bg-[#F7F5EF]">
      <div className="mx-auto max-w-editorial px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
        {/* Breadcrumb + Quick Category Switcher (Jakob's & Fitts's Laws) */}
        <div className="flex flex-col gap-3 border-b border-[#E2E3DC] pb-4 md:flex-row md:items-center md:justify-between">
          <Link
            to="/explorer"
            className="inline-flex min-h-[36px] items-center gap-1.5 text-xs font-semibold text-[#4A5866] transition hover:text-[#174C3C]"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            All Measurements
          </Link>
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 md:pb-0">
            {CATEGORY_ORDER.map((id) => {
              const cv = getCategoryVisual(id);
              const isActive = id === categoryId;
              return (
                <Link
                  key={id}
                  to={`/explorer/${id}`}
                  className={`shrink-0 rounded-full px-3 py-1.5 text-xs font-medium transition ${
                    isActive
                      ? 'bg-[#174C3C] text-[#F7F5EF]'
                      : 'border border-transparent bg-transparent text-[#4A5866] hover:border-[#D4D6CD] hover:bg-white hover:text-[#071426]'
                  }`}
                >
                  {cv.shortTitle}
                </Link>
              );
            })}
          </div>
        </div>

        {/* 1. Measurement Header & Simple Explanation */}
        <header className="mt-7 flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
          <div className="max-w-3xl">
            <div className="flex flex-wrap items-center gap-2.5">
              <span
                className={`inline-flex h-10 w-10 items-center justify-center rounded-xl border ${vis.iconTintClass}`}
              >
                <Icon className="h-5 w-5" />
              </span>
              <span className="rounded-full border border-[#D4D6CD] bg-white px-3 py-1 font-mono text-[11px] font-medium text-[#15222E]">
                {activeMeta?.units ?? categoryInfo.primary_units}
              </span>
              {activeMeta && <DataBadge mode={activeMeta.data_mode} tone="light" />}
            </div>

            <h1 className="mt-4 font-serif text-4xl font-medium text-[#071426] sm:text-5xl">
              {categoryInfo.title}
            </h1>
            <p className="mt-3 text-[15.5px] leading-[1.7] text-[#3C4B59]">
              {categoryInfo.description}
            </p>
          </div>

          <Link
            to={`/explora?q=${encodeURIComponent(exploraLinkQuestion)}`}
            className="inline-flex min-h-[44px] shrink-0 items-center gap-2 rounded-full bg-[#071426] px-6 py-2.5 text-sm font-semibold text-[#F7F5EF] transition hover:bg-[#102A43]"
          >
            <Telescope className="h-4 w-4 text-[#9BC0CE]" />
            Investigate in EXPLORA
          </Link>
        </header>

        {/* Prominent AQI Unit Clarification */}
        {categoryId === 'aqi' && (
          <div className="mt-6 flex items-start gap-3 rounded-xl border-l-4 border-[#B97A32] bg-[#F8EFE2] p-4 text-sm text-[#5C3A12]">
            <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-[#965F21]" />
            <div>
              <span className="font-semibold">Scientific Unit Clarification:</span> Air Quality
              Index (AQI) is a <strong>dimensionless health-risk index (0–500)</strong>, not a direct
              pollutant concentration. Underlying pollutant measurements such as PM2.5 and PM10 are
              displayed separately in <strong>µg/m³</strong> (micrograms per cubic metre).
            </div>
          </div>
        )}

        {/* Toast notification for Live Refresh */}
        {toast && (
          <div
            className={`mt-5 rounded-xl border px-4 py-3 text-sm ${
              toast.kind === 'ok'
                ? 'border-[#174C3C]/30 bg-[#E9F0EC] text-[#174C3C]'
                : 'border-[#C75E47]/35 bg-[#FBF2F0] text-[#8F3E2D]'
            }`}
          >
            {toast.text}
          </div>
        )}

        {/* Structured Control Toolbar (Hick's & Fitts's Laws) */}
        <section
          className="editorial-card mt-8 rounded-2xl p-5 sm:p-6"
          aria-label="Dataset and visualization controls"
        >
          <div className="grid gap-5 lg:grid-cols-12 lg:items-end">
            <div className={activeMeta?.supports_city_filter ? 'lg:col-span-5' : 'lg:col-span-6'}>
              <label
                htmlFor="dataset-select"
                className="block font-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[#5B6A79]"
              >
                Dataset ({categoryInfo.datasets.length})
              </label>
              <select
                id="dataset-select"
                value={selectedDatasetId}
                onChange={(e) => handleDatasetChange(e.target.value)}
                className="mt-2 min-h-[44px] w-full rounded-xl border border-[#CFD2C7] bg-[#FCFBF7] px-3.5 py-2 text-sm font-medium text-[#15222E] focus:border-[#174C3C] focus:outline-none"
              >
                {categoryInfo.datasets.map((ds) => (
                  <option key={ds.id} value={ds.id}>
                    {ds.title}
                  </option>
                ))}
              </select>
            </div>

            {activeMeta?.supports_city_filter && activeMeta.cities.length > 0 && (
              <div className="lg:col-span-3">
                <label
                  htmlFor="city-select"
                  className="flex items-center gap-1.5 font-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[#5B6A79]"
                >
                  <MapPin className="h-3.5 w-3.5 text-[#174C3C]" />
                  Location
                </label>
                <select
                  id="city-select"
                  value={selectedCity}
                  onChange={(e) => setSelectedCity(e.target.value)}
                  className="mt-2 min-h-[44px] w-full rounded-xl border border-[#CFD2C7] bg-[#FCFBF7] px-3.5 py-2 text-sm font-medium text-[#15222E] focus:border-[#174C3C] focus:outline-none"
                >
                  {activeMeta.cities.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.label}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className={activeMeta?.supports_city_filter ? 'lg:col-span-4' : 'lg:col-span-6'}>
              <div className="font-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[#5B6A79]">
                Plot Mode &amp; Overlays
              </div>
              <div className="mt-2 flex flex-wrap items-center gap-2">
                <div className="inline-flex rounded-full border border-[#D4D6CD] bg-[#F7F5EF] p-1">
                  {(
                    [
                      ['line', 'Line', LineChart],
                      ['bar', 'Bar', BarChart2],
                      ['scatter', 'Scatter', ScatterChart],
                      ['area', 'Area', Activity],
                    ] as const
                  ).map(([mode, label, ModeIcon]) => (
                    <button
                      key={mode}
                      type="button"
                      onClick={() => setChartMode(mode)}
                      className={`inline-flex min-h-[34px] items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold transition ${
                        chartMode === mode
                          ? 'bg-[#071426] text-[#F7F5EF]'
                          : 'text-[#4A5866] hover:text-[#071426]'
                      }`}
                    >
                      <ModeIcon className="h-3.5 w-3.5" />
                      {label}
                    </button>
                  ))}
                </div>

                <button
                  type="button"
                  onClick={() => setShowTrendline((v) => !v)}
                  className={`min-h-[38px] rounded-full border px-3.5 py-1 text-xs font-semibold transition ${
                    showTrendline
                      ? 'border-[#B97A32] bg-[#F8EFE2] text-[#7D4F19]'
                      : 'border-[#D4D6CD] bg-white text-[#4A5866] hover:border-[#15222E]'
                  }`}
                >
                  Trendline
                </button>

                {hasSecondary && (
                  <button
                    type="button"
                    onClick={() => setShowSecondary((v) => !v)}
                    className={`min-h-[38px] rounded-full border px-3.5 py-1 text-xs font-semibold transition ${
                      showSecondary
                        ? 'border-[#102A43] bg-[#EAF0F5] text-[#102A43]'
                        : 'border-[#D4D6CD] bg-white text-[#4A5866] hover:border-[#15222E]'
                    }`}
                  >
                    {activeMeta?.category === 'aqi'
                      ? 'PM2.5 (µg/m³)'
                      : activeMeta?.category === 'humidity'
                      ? 'Specific (g/kg)'
                      : 'Deseasonalized'}
                  </button>
                )}
              </div>
            </div>
          </div>

          {detail && detail.available_year_range[1] - detail.available_year_range[0] >= 5 && (
            <div className="mt-5 flex flex-wrap items-center justify-between gap-4 border-t border-[#E7E8E3] pt-4">
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span className="inline-flex items-center gap-1.5 font-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[#5B6A79]">
                  <CalendarRange className="h-3.5 w-3.5 text-[#174C3C]" />
                  Period:
                </span>
                {[
                  { label: 'All Data', back: null },
                  { label: 'Last 50 yr', back: 50 },
                  { label: 'Last 30 yr', back: 30 },
                  { label: 'Last 15 yr', back: 15 },
                ]
                  .filter(
                    (p) =>
                      p.back === null ||
                      detail.available_year_range[1] - detail.available_year_range[0] >= p.back
                  )
                  .map((p) => {
                    const activePreset =
                      (p.back === null && yearStart === undefined) ||
                      (p.back !== null &&
                        yearStart ===
                          Math.max(
                            detail.available_year_range[0],
                            detail.available_year_range[1] - p.back + 1
                          ));
                    return (
                      <button
                        key={p.label}
                        type="button"
                        onClick={() => applyTimePreset(p.back)}
                        className={`min-h-[34px] rounded-full border px-3 py-1 text-xs font-semibold transition ${
                          activePreset
                            ? 'border-[#174C3C] bg-[#174C3C] text-[#F7F5EF]'
                            : 'border-[#D4D6CD] bg-[#FCFBF7] text-[#3C4B59] hover:border-[#174C3C]'
                        }`}
                      >
                        {p.label}
                      </button>
                    );
                  })}
              </div>

              <div className="flex items-center gap-2 text-xs text-[#4A5866]">
                <input
                  type="number"
                  aria-label="Start year"
                  min={detail.available_year_range[0]}
                  max={yearEnd ?? detail.available_year_range[1]}
                  value={yearStart ?? detail.available_year_range[0]}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    if (!Number.isNaN(v) && v >= detail.available_year_range[0]) setYearStart(v);
                  }}
                  className="w-20 rounded-lg border border-[#CFD2C7] bg-[#FCFBF7] px-2.5 py-1.5 font-mono text-xs text-[#071426] tabular-nums focus:border-[#174C3C] focus:outline-none"
                />
                <span>to</span>
                <input
                  type="number"
                  aria-label="End year"
                  min={yearStart ?? detail.available_year_range[0]}
                  max={detail.available_year_range[1]}
                  value={yearEnd ?? detail.available_year_range[1]}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    if (!Number.isNaN(v) && v <= detail.available_year_range[1]) setYearEnd(v);
                  }}
                  className="w-20 rounded-lg border border-[#CFD2C7] bg-[#FCFBF7] px-2.5 py-1.5 font-mono text-xs text-[#071426] tabular-nums focus:border-[#174C3C] focus:outline-none"
                />
              </div>
            </div>
          )}
        </section>

        {/* Main Research Body */}
        <div className="mt-7 space-y-7">
          {loadingDetail && <LoadingState message="Processing verified scientific observations…" />}
          {!loadingDetail && error && <ErrorState message={error} onRetry={fetchDetail} />}
          {!loadingDetail && !error && detail && detail.points.length === 0 && (
            <EmptyState
              title="No Observations in Selected Range"
              message="Try widening the year filter to inspect verified scientific readings."
              action={
                <button
                  type="button"
                  onClick={() => applyTimePreset(null)}
                  className="btn-forest"
                >
                  Reset Time Range
                </button>
              }
            />
          )}

          {!loadingDetail && !error && detail && detail.points.length > 0 && (
            <>
              {/* 4 Focused Computed Statistics (Miller's Law) */}
              <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
                {detail.highlights.map((h) => (
                  <div
                    key={h.label}
                    className="editorial-card rounded-2xl p-5"
                  >
                    <div className="font-mono text-[10px] font-medium uppercase tracking-[0.14em] text-[#5B6A79]">
                      {h.label}
                    </div>
                    <div className="mt-2 font-mono text-xl font-semibold text-[#071426] tabular-nums sm:text-2xl">
                      {h.value}
                    </div>
                    {h.detail && (
                      <div className="mt-1 text-xs font-medium text-[#174C3C]">{h.detail}</div>
                    )}
                  </div>
                ))}
              </div>

              {/* 3. Interactive Primary Visualization — Midnight Navy Observatory Instrument Panel */}
              <section
                className="observatory-panel overflow-hidden rounded-2xl p-5 sm:p-7"
                aria-label="Primary interactive scientific chart"
              >
                <div className="mb-4 flex flex-col justify-between gap-3 border-b border-[#1B3854] pb-4 sm:flex-row sm:items-end">
                  <div>
                    <div className="observatory-kicker">
                      Interactive Observation · {detail.selected_year_range[0]}–{detail.selected_year_range[1]}
                    </div>
                    <h2 className="mt-1.5 font-serif text-xl font-medium text-[#F7F5EF] sm:text-2xl">
                      {detail.metadata.title}
                    </h2>
                  </div>
                  <div className="flex flex-wrap items-center gap-3 font-mono text-[10.5px] text-[#9BC0CE]">
                    <span>{detail.metadata.units}</span>
                    <span className="opacity-40">|</span>
                    <span>Drag to zoom · Double-click to reset</span>
                  </div>
                </div>

                <PlotlyChart
                  data={plotData}
                  layout={plotLayout}
                  height={440}
                  theme="observatory"
                />

                {/* 4. Units & Methodology Footnote Band */}
                <div className="mt-4 grid gap-3 border-t border-[#1B3854] pt-4 text-xs sm:grid-cols-12">
                  <div className="flex items-start gap-2.5 sm:col-span-8">
                    <Ruler className="mt-0.5 h-4 w-4 shrink-0 text-[#D89B4E]" />
                    <p className="leading-relaxed text-[#C2D1DF]">
                      <strong className="text-[#F7F5EF]">Units &amp; Methodology:</strong>{' '}
                      {detail.metadata.unit_explanation}
                      {detail.metadata.baseline_period && (
                        <>
                          {' '}
                          Reference baseline period:{' '}
                          <span className="font-mono text-[#F7F5EF]">
                            {detail.metadata.baseline_period}
                          </span>
                          .
                        </>
                      )}{' '}
                      Missing upstream records ({detail.metadata.skipped_missing}) are never drawn
                      as zero values or silently bridged.
                    </p>
                  </div>
                  <div className="flex items-start sm:col-span-4 sm:justify-end">
                    <span className="font-mono text-[10.5px] text-[#8FA5BA]">
                      Source: {detail.metadata.institution}
                    </span>
                  </div>
                </div>
              </section>

              {/* Secondary Seasonal Climatology Chart — Warm Paper Editorial */}
              {climatologyChart && (
                <section className="editorial-paper rounded-2xl p-6 sm:p-7">
                  <div className="mb-3 flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
                    <div>
                      <div className="editorial-kicker">Seasonal Distribution</div>
                      <h2 className="mt-1 font-serif text-xl font-semibold text-[#071426] sm:text-2xl">
                        Monthly Climatology (Jan–Dec Average)
                      </h2>
                      <p className="mt-1 text-sm text-[#4A5866]">
                        Aggregates all verified observations inside the selected window by calendar
                        month to reveal repeating monsoon, humidity, or photosynthesis cycles.
                      </p>
                    </div>
                  </div>
                  <PlotlyChart
                    data={climatologyChart.data}
                    layout={climatologyChart.layout}
                    height={290}
                    theme="editorial"
                  />
                </section>
              )}

              {/* 8. Student-Friendly Scientific Interpretation (7-Part Guide + Glossary + NCERT) */}
              <EducationPanel guide={detail.education} categoryTitle={categoryInfo.title} />

              {/* 5, 6, 7. Date Coverage, Attribution, Downloads, Refresh & Limitations */}
              <ProvenanceCard
                dataset={detail.metadata}
                activeCity={detail.active_city}
                onRefresh={handleRefresh}
                refreshing={refreshing}
              />
            </>
          )}
        </div>
      </div>
    </div>
  );
};
