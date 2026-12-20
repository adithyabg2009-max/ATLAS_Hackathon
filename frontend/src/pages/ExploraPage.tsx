import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  Cpu,
  Database,
  ExternalLink,
  HelpCircle,
  Lightbulb,
  Send,
  ShieldAlert,
  Telescope,
  XCircle,
} from 'lucide-react';
import { api } from '../api/client';
import type {
  ChartSpec,
  HealthResponse,
  InvestigationResponse,
  PipelineStep,
  SuggestedInvestigation,
} from '../types/api';
import { DataBadge } from '../components/DataBadge';
import { ErrorState, LoadingState } from '../components/LoadingState';
import { PlotlyChart } from '../components/PlotlyChart';

/** Harmonize neon backend default colors into the refined Observatory palette. */
function refineSeriesColor(raw?: string | null, fallback = '#6EB8B0'): string {
  if (!raw) return fallback;
  const map: Record<string, string> = {
    '#22d3ee': '#6EB8B0',
    '#38bdf8': '#6FA3CE',
    '#60a5fa': '#6EA0D6',
    '#fb7185': '#DF7A62',
    '#f43f5e': '#DF7A62',
    '#f97316': '#D99E4E',
    '#f59e0b': '#D99E4E',
    '#facc15': '#E2AC55',
    '#2dd4bf': '#76B09A',
    '#a78bfa': '#A49AD0',
    '#34d399': '#88B884',
    '#10b981': '#88B884',
  };
  return map[raw.toLowerCase()] ?? raw;
}

function buildPlotlyFromSpec(spec: ChartSpec) {
  const isDual = spec.chart_kind === 'dual_line' && Boolean(spec.y2_title);
  const traces = spec.traces.map((t, idx) => {
    const color = refineSeriesColor(t.color, idx === 0 ? '#6EB8B0' : '#DF7A62');
    if (t.type === 'bar') {
      return {
        name: t.name,
        type: 'bar',
        x: t.x,
        y: t.y,
        marker: { color, opacity: 0.88 },
        hovertemplate: `%{x}<br>${t.name}: <b>%{y}</b><extra></extra>`,
      };
    }
    return {
      name: t.name,
      type: 'scatter',
      mode: t.mode ?? 'lines',
      connectgaps: false,
      x: t.x,
      y: t.y,
      yaxis: t.yaxis ?? 'y',
      line: {
        color,
        width: t.dash === 'dash' ? 2 : 2.2,
        dash: t.dash === 'dash' ? 'dash' : 'solid',
      },
      marker: {
        color,
        size: t.mode === 'markers' ? 6.5 : 4,
      },
      fill: t.fill ?? undefined,
      fillcolor: t.fill ? 'rgba(110, 184, 176, 0.14)' : undefined,
      hovertemplate: `%{x}<br>${t.name}: <b>%{y}</b><extra></extra>`,
    };
  });

  const layout: Record<string, unknown> = {
    margin: { t: 54, r: isDual ? 72 : 28, b: 56, l: 68 },
    hovermode: spec.chart_kind === 'scatter' ? 'closest' : 'x unified',
    xaxis: { title: { text: spec.x_title } },
    yaxis: { title: { text: spec.y_title } },
  };
  if (isDual && spec.y2_title) {
    layout.yaxis2 = {
      title: { text: spec.y2_title, font: { color: '#DF9B89', size: 12 } },
      tickfont: { color: '#DF9B89', size: 11, family: '"JetBrains Mono", monospace' },
      overlaying: 'y',
      side: 'right',
      showgrid: false,
    };
  }
  return { traces, layout };
}

function renderSimpleBold(text: string) {
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
  return parts.map((p, idx) => {
    if (p.startsWith('**') && p.endsWith('**')) {
      return (
        <strong key={idx} className="font-semibold text-[#F7F5EF]">
          {p.slice(2, -2)}
        </strong>
      );
    }
    if (p.startsWith('*') && p.endsWith('*')) {
      return (
        <em key={idx} className="italic text-[#CFE2EA]">
          {p.slice(1, -1)}
        </em>
      );
    }
    if (p.startsWith('`') && p.endsWith('`')) {
      return (
        <code
          key={idx}
          className="rounded bg-[#173756] px-1.5 py-0.5 font-mono text-[12px] text-[#E6EFF5]"
        >
          {p.slice(1, -1)}
        </code>
      );
    }
    return <React.Fragment key={idx}>{p}</React.Fragment>;
  });
}

/**
 * Miller's Law: Map the backend's detailed pipeline onto the 7 clear human investigation stages.
 */
function mapToSevenStages(steps: PipelineStep[]) {
  const pick = (nums: number[]): 'complete' | 'limited' | 'skipped' => {
    const matching = steps.filter((s) => nums.includes(s.step));
    if (matching.length === 0) return 'skipped';
    if (matching.every((s) => s.status === 'complete')) return 'complete';
    if (matching.some((s) => s.status === 'limited')) return 'limited';
    if (matching.some((s) => s.status === 'complete')) return 'complete';
    return 'skipped';
  };
  return [
    { num: '01', label: 'Question', status: pick([1]) },
    { num: '02', label: 'Identify Topic', status: pick([2, 3]) },
    { num: '03', label: 'Find Dataset', status: pick([4]) },
    { num: '04', label: 'Validate Data', status: pick([5]) },
    { num: '05', label: 'Visualize', status: pick([6]) },
    { num: '06', label: 'Explain', status: pick([7, 8]) },
    { num: '07', label: 'Investigate Further', status: pick([9, 10]) },
  ];
}

const STARTER_CHIPS = [
  "Is Earth's temperature increasing?",
  'Is there a relationship between temperature and CO2?',
  'Can solar activity explain recent global warming?',
  'What is happening to air quality in Delhi vs Bengaluru?',
];

export const ExploraPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [input, setInput] = useState('');
  const [followUpInput, setFollowUpInput] = useState('');
  const [suggestions, setSuggestions] = useState<SuggestedInvestigation[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [history, setHistory] = useState<InvestigationResponse[]>([]);
  const [activeIndex, setActiveIndex] = useState<number>(-1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showTechTrace, setShowTechTrace] = useState(false);

  const activeInv = activeIndex >= 0 ? history[activeIndex] : null;

  useEffect(() => {
    api.exploraSuggestions().then(setSuggestions).catch(() => {});
    api.health().then(setHealth).catch(() => {});
  }, []);

  const runQuestion = useCallback(
    async (question: string, isFollowUp = false) => {
      const cleaned = question.trim();
      if (!cleaned) return;
      setLoading(true);
      setError(null);
      try {
        const res = await api.investigate({
          question: cleaned,
          previous_topic: isFollowUp && activeInv?.supported ? activeInv.topic : undefined,
          follow_up_context: isFollowUp && activeInv ? activeInv.summary_answer : undefined,
        });
        setHistory((prev) => {
          const next = [...prev, res];
          setActiveIndex(next.length - 1);
          return next;
        });
        if (!isFollowUp) {
          setInput('');
          setSearchParams({ q: cleaned }, { replace: true });
        } else {
          setFollowUpInput('');
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Investigation request failed');
      } finally {
        setLoading(false);
      }
    },
    [activeInv, setSearchParams]
  );

  useEffect(() => {
    const qParam = searchParams.get('q');
    if (qParam && history.length === 0 && !loading) {
      setInput(qParam);
      runQuestion(qParam, false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const primaryPlot = useMemo(
    () => (activeInv?.chart ? buildPlotlyFromSpec(activeInv.chart) : null),
    [activeInv]
  );
  const secondaryPlot = useMemo(
    () => (activeInv?.secondary_chart ? buildPlotlyFromSpec(activeInv.secondary_chart) : null),
    [activeInv]
  );

  const sevenStages = useMemo(
    () => (activeInv ? mapToSevenStages(activeInv.pipeline) : null),
    [activeInv]
  );

  return (
    <div className="relative overflow-hidden bg-[#071426] text-[#F1F5F9]">
      {/* Subtle celestial coordinate grid & orbital rings */}
      <div className="observatory-grid pointer-events-none absolute inset-0" />
      <svg
        className="pointer-events-none absolute -right-40 -top-28 h-[600px] w-[600px] opacity-20"
        viewBox="0 0 600 600"
        fill="none"
        aria-hidden="true"
      >
        <circle cx="300" cy="300" r="180" stroke="#9BC0CE" strokeWidth="0.7" strokeDasharray="3 6" />
        <circle cx="300" cy="300" r="245" stroke="#5680A3" strokeWidth="0.7" />
        <ellipse
          cx="300"
          cy="300"
          rx="275"
          ry="78"
          transform="rotate(-22 300 300)"
          stroke="#9BC0CE"
          strokeWidth="0.8"
        />
        <circle cx="484" cy="196" r="4" fill="#D89B4E" />
      </svg>

      <div className="relative mx-auto max-w-editorial px-4 py-10 sm:px-6 sm:py-14 lg:px-8">
        {/* Observatory Header & Question Composer */}
        <section className="rounded-3xl border border-[#1E3B57] bg-[#0B1D34]/90 p-6 sm:p-10">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="observatory-kicker inline-flex items-center gap-2">
              <Telescope className="h-3.5 w-3.5 text-[#D89B4E]" />
              EXPLORA · Scientific Investigation Observatory
            </div>
            {health && (
              <div className="inline-flex items-center gap-2 rounded-full border border-[#234768] bg-[#102A43] px-3.5 py-1 font-mono text-[10.5px] text-[#B8CAD9]">
                <Cpu className="h-3.5 w-3.5 text-[#88B884]" />
                <span>{health.ai_provider_label}</span>
              </div>
            )}
          </div>

          <h1 className="mt-5 max-w-3xl font-serif text-4xl font-medium leading-[1.08] text-[#F7F5EF] sm:text-5xl">
            Ask a scientific question.
            <br />
            <span className="italic text-[#B6D1DD]">Follow the evidence.</span>
          </h1>
          <p className="mt-3 max-w-2xl text-[15px] leading-relaxed text-[#B8CAD9] sm:text-base">
            Every question is routed through verified NASA, NOAA, Copernicus, WDC-SILSO, and NSIDC
            datasets, analyzed statistically, plotted interactively, and separated into observed
            facts, interpretations, hypotheses, and limitations.
          </p>

          {/* Prominent Question Input */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              runQuestion(input, false);
            }}
            className="mt-7"
          >
            <div className="flex flex-col gap-2.5 rounded-2xl border border-[#2C5173] bg-[#071426] p-2 transition focus-within:border-[#9BC0CE] sm:flex-row sm:items-center">
              <div className="flex flex-1 items-center gap-3 px-3">
                <Compass className="h-5 w-5 shrink-0 text-[#9BC0CE]" />
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Ask about temperature vs CO₂, monsoons, sea level, solar cycles, or AQI…"
                  aria-label="Enter a scientific question to investigate"
                  className="min-h-[44px] w-full bg-transparent text-sm text-[#F7F5EF] placeholder-[#7D99B3] focus:outline-none sm:text-[15px]"
                />
              </div>
              <button
                type="submit"
                disabled={loading || !input.trim()}
                className="btn-ivory shrink-0 px-6 disabled:opacity-50"
              >
                <Telescope className="h-4 w-4 text-[#174C3C]" />
                {loading ? 'Investigating…' : 'Investigate'}
              </button>
            </div>
          </form>

          {/* Hick's Law: 4 clean quick-start questions */}
          <div className="mt-4 flex flex-wrap gap-2">
            {STARTER_CHIPS.map((q) => (
              <button
                key={q}
                type="button"
                disabled={loading}
                onClick={() => runQuestion(q, false)}
                className="min-h-[36px] rounded-full border border-[#234768] bg-[#102A43]/65 px-3.5 py-1.5 text-xs text-[#D3E0EC] transition hover:border-[#9BC0CE] hover:bg-[#173756] hover:text-white disabled:opacity-50"
              >
                {q}
              </button>
            ))}
          </div>
        </section>

        {/* Session Log Switcher */}
        {history.length > 0 && (
          <div className="mt-6 flex items-center gap-2 overflow-x-auto pb-1">
            <span className="shrink-0 font-mono text-[10.5px] uppercase tracking-[0.14em] text-[#7D99B3]">
              Investigations:
            </span>
            {history.map((inv, idx) => (
              <button
                key={inv.investigation_id}
                type="button"
                onClick={() => setActiveIndex(idx)}
                className={`min-h-[36px] shrink-0 rounded-full border px-3.5 py-1 text-xs font-medium transition ${
                  idx === activeIndex
                    ? 'border-[#F7F5EF] bg-[#F7F5EF] text-[#071426]'
                    : 'border-[#234768] bg-[#0B1D34] text-[#B8CAD9] hover:border-[#9BC0CE] hover:text-white'
                }`}
              >
                {idx + 1}. {inv.question.length > 34 ? `${inv.question.slice(0, 34)}…` : inv.question}
              </button>
            ))}
          </div>
        )}

        {/* Loading & Error */}
        <div className="mt-7">
          {loading && (
            <LoadingState
              tone="dark"
              message="Running scientific investigation: matching verified datasets, validating records, and plotting evidence…"
            />
          )}
          {!loading && error && (
            <ErrorState
              tone="dark"
              title="Investigation Failed"
              message={error}
              onRetry={() => (input.trim() ? runQuestion(input) : undefined)}
            />
          )}
        </div>

        {/* Active Investigation Report */}
        {!loading && !error && activeInv && (
          <div className="mt-7 space-y-7 animate-reveal">
            {/* 7-Stage Investigation Rail */}
            {sevenStages && (
              <section
                className="observatory-card rounded-2xl p-5 sm:p-6"
                aria-label="Investigation stages"
              >
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#1E3B57] pb-4">
                  <div className="observatory-kicker">Investigation Journey</div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span
                      className={`rounded-full border px-3 py-0.5 font-mono text-[10.5px] ${
                        activeInv.is_deterministic_fallback
                          ? 'border-[#D99E4E]/40 bg-[#D99E4E]/12 text-[#F2D3A4]'
                          : 'border-[#88B884]/40 bg-[#88B884]/12 text-[#CDE4CA]'
                      }`}
                    >
                      {activeInv.explanation_engine_label}
                    </span>
                    <button
                      type="button"
                      onClick={() => setShowTechTrace((v) => !v)}
                      className="inline-flex items-center gap-1 rounded-full border border-[#284D6E] bg-[#102A43] px-3 py-0.5 font-mono text-[10.5px] text-[#C8D6E3] hover:border-[#9BC0CE]"
                    >
                      {showTechTrace ? 'Hide' : 'View'} 10-step trace
                      {showTechTrace ? (
                        <ChevronUp className="h-3 w-3" />
                      ) : (
                        <ChevronDown className="h-3 w-3" />
                      )}
                    </button>
                  </div>
                </div>

                <ol className="mt-5 grid grid-cols-2 gap-2.5 sm:grid-cols-4 lg:grid-cols-7">
                  {sevenStages.map((stage) => (
                    <li
                      key={stage.num}
                      className={`rounded-xl border px-3 py-3 text-left ${
                        stage.status === 'complete'
                          ? 'border-[#88B884]/35 bg-[#112A2B]/65'
                          : stage.status === 'limited'
                          ? 'border-[#D99E4E]/40 bg-[#2C2416]/70'
                          : 'border-[#1E3B57] bg-[#071426]/65 opacity-65'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-[10px] text-[#9BC0CE]">{stage.num}</span>
                        {stage.status === 'complete' ? (
                          <CheckCircle2 className="h-3.5 w-3.5 text-[#88B884]" />
                        ) : stage.status === 'limited' ? (
                          <AlertCircle className="h-3.5 w-3.5 text-[#D99E4E]" />
                        ) : (
                          <XCircle className="h-3.5 w-3.5 text-[#7D99B3]" />
                        )}
                      </div>
                      <div className="mt-1.5 text-xs font-semibold text-[#F7F5EF]">
                        {stage.label}
                      </div>
                    </li>
                  ))}
                </ol>

                {/* Collapsible exact backend 10-step audit log */}
                {showTechTrace && (
                  <div className="mt-5 grid gap-2.5 border-t border-[#1E3B57] pt-5 sm:grid-cols-2 lg:grid-cols-5">
                    {activeInv.pipeline.map((st) => (
                      <div
                        key={st.step}
                        className="rounded-xl border border-[#1E3B57] bg-[#071426]/80 p-3 text-xs"
                      >
                        <div className="flex items-center gap-1.5 font-semibold text-[#E6EFF5]">
                          <span className="font-mono text-[10px] text-[#D89B4E]">
                            {String(st.step).padStart(2, '0')}
                          </span>
                          <span className="truncate">{st.title}</span>
                        </div>
                        <p className="mt-1 text-[11px] leading-relaxed text-[#9FB3C6]">
                          {st.summary}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </section>
            )}

            {/* Summary Finding */}
            <section
              className={`rounded-2xl border p-6 sm:p-8 ${
                activeInv.supported
                  ? 'border-[#254666] bg-[#102A43]'
                  : 'border-[#D99E4E]/45 bg-[#261E14]'
              }`}
            >
              <div className="flex flex-wrap items-center gap-3">
                <span className="rounded-full border border-[#F7F5EF]/20 bg-[#071426]/60 px-3 py-0.5 font-mono text-[11px] text-[#E6EFF5]">
                  {activeInv.topic_label}
                </span>
                <span className="text-xs text-[#A9BED1]">
                  Investigating: &ldquo;{activeInv.question}&rdquo;
                </span>
              </div>

              <h2 className="mt-4 font-serif text-2xl font-medium leading-snug text-[#F7F5EF] sm:text-3xl">
                {renderSimpleBold(activeInv.summary_answer)}
              </h2>

              <p className="mt-4 max-w-4xl text-[15px] leading-[1.75] text-[#D3E0EC]">
                {renderSimpleBold(activeInv.student_explanation)}
              </p>

              {activeInv.variables_required.length > 0 && (
                <div className="mt-5 flex flex-wrap items-center gap-2 border-t border-[#F7F5EF]/12 pt-4">
                  <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-[#9BC0CE]">
                    Variables Examined:
                  </span>
                  {activeInv.variables_required.map((v) => (
                    <span
                      key={v}
                      className="rounded-md border border-[#2C5173] bg-[#071426]/70 px-2.5 py-0.5 font-mono text-[11px] text-[#CFE2EA]"
                    >
                      {v}
                    </span>
                  ))}
                </div>
              )}
            </section>

            {/* Key Statistics (4-column chunking) */}
            {activeInv.key_stats.length > 0 && (
              <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
                {activeInv.key_stats.map((stat) => (
                  <div key={stat.label} className="observatory-card rounded-2xl p-5">
                    <div className="font-mono text-[10px] uppercase tracking-[0.14em] text-[#8FA5BA]">
                      {stat.label}
                    </div>
                    <div className="mt-2 font-mono text-xl font-semibold text-[#F7F5EF] tabular-nums sm:text-2xl">
                      {stat.value}
                    </div>
                    {stat.detail && (
                      <div className="mt-1 text-xs text-[#9BC0CE]">{stat.detail}</div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Interactive Evidence Charts */}
            {primaryPlot && activeInv.chart && (
              <div className={`grid gap-6 ${secondaryPlot ? 'xl:grid-cols-2' : 'grid-cols-1'}`}>
                <section className="rounded-2xl border border-[#1E3B57] bg-[#071426] p-5 sm:p-6">
                  <div className="mb-2 flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <h3 className="font-serif text-xl font-medium text-[#F7F5EF]">
                        {activeInv.chart.title}
                      </h3>
                      <p className="mt-0.5 text-xs text-[#9FB3C6]">{activeInv.chart.subtitle}</p>
                    </div>
                    <span className="shrink-0 rounded-full border border-[#284D6E] bg-[#102A43] px-2.5 py-0.5 font-mono text-[10.5px] text-[#CFE2EA]">
                      {activeInv.chart.units}
                    </span>
                  </div>
                  <PlotlyChart
                    data={primaryPlot.traces}
                    layout={primaryPlot.layout}
                    height={390}
                    theme="observatory"
                  />
                  {activeInv.chart.annotation && (
                    <p className="mt-2 text-center font-mono text-[11px] text-[#D89B4E]">
                      {activeInv.chart.annotation}
                    </p>
                  )}
                </section>

                {secondaryPlot && activeInv.secondary_chart && (
                  <section className="rounded-2xl border border-[#1E3B57] bg-[#071426] p-5 sm:p-6">
                    <div className="mb-2 flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <h3 className="font-serif text-xl font-medium text-[#F7F5EF]">
                          {activeInv.secondary_chart.title}
                        </h3>
                        <p className="mt-0.5 text-xs text-[#9FB3C6]">
                          {activeInv.secondary_chart.subtitle}
                        </p>
                      </div>
                      <span className="shrink-0 rounded-full border border-[#284D6E] bg-[#102A43] px-2.5 py-0.5 font-mono text-[10.5px] text-[#CFE2EA]">
                        {activeInv.secondary_chart.units}
                      </span>
                    </div>
                    <PlotlyChart
                      data={secondaryPlot.traces}
                      layout={secondaryPlot.layout}
                      height={390}
                      theme="observatory"
                    />
                  </section>
                )}
              </div>
            )}

            {/* 4-Quadrant Evidence Integrity Classification */}
            <section aria-label="Evidence classification" className="grid gap-4 md:grid-cols-2">
              <div className="rounded-2xl border border-[#88B884]/30 bg-[#0D2124] p-6">
                <div className="flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-[0.14em] text-[#A9D1A5]">
                  <CheckCircle2 className="h-4 w-4" />
                  Observed Facts (From Dataset)
                </div>
                <ul className="mt-3.5 space-y-2.5 text-sm leading-relaxed text-[#DDE7DF]">
                  {activeInv.evidence.observed_facts.map((f, i) => (
                    <li key={i} className="flex items-start gap-2.5">
                      <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#88B884]" />
                      <span>{f}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="rounded-2xl border border-[#6FA3CE]/30 bg-[#0C2137] p-6">
                <div className="flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-[0.14em] text-[#9BC0CE]">
                  <Lightbulb className="h-4 w-4" />
                  Possible Interpretations
                </div>
                {activeInv.evidence.possible_interpretations.length > 0 ? (
                  <ul className="mt-3.5 space-y-2.5 text-sm leading-relaxed text-[#D7E3EC]">
                    {activeInv.evidence.possible_interpretations.map((f, i) => (
                      <li key={i} className="flex items-start gap-2.5">
                        <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#9BC0CE]" />
                        <span>{f}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="mt-3 text-sm text-[#9FB3C6]">
                    No interpretations generated because no verified dataset matched this question.
                  </p>
                )}
              </div>

              <div className="rounded-2xl border border-[#D99E4E]/30 bg-[#1D1B17] p-6">
                <div className="flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-[0.14em] text-[#E6BC7B]">
                  <HelpCircle className="h-4 w-4" />
                  Testable Hypotheses
                </div>
                {activeInv.evidence.hypotheses.length > 0 ? (
                  <ul className="mt-3.5 space-y-2.5 text-sm leading-relaxed text-[#EAE1D2]">
                    {activeInv.evidence.hypotheses.map((f, i) => (
                      <li key={i} className="flex items-start gap-2.5">
                        <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#D99E4E]" />
                        <span>{f}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="mt-3 text-sm text-[#B8A990]">
                    No hypotheses formulated without supporting observational evidence.
                  </p>
                )}
              </div>

              <div className="rounded-2xl border border-[#C75E47]/35 bg-[#22171A] p-6">
                <div className="flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-[0.14em] text-[#E59C8C]">
                  <ShieldAlert className="h-4 w-4" />
                  Cannot Be Established From Available Data
                </div>
                <ul className="mt-3.5 space-y-2.5 text-sm leading-relaxed text-[#EEDCD8]">
                  {activeInv.evidence.cannot_be_established.map((f, i) => (
                    <li key={i} className="flex items-start gap-2.5">
                      <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#DF7A62]" />
                      <span>{f}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </section>

            {/* Key Glossary */}
            {activeInv.glossary.length > 0 && (
              <section className="observatory-card rounded-2xl p-6">
                <div className="observatory-kicker flex items-center gap-2">
                  <BookOpen className="h-3.5 w-3.5" />
                  Key Scientific Terms
                </div>
                <div className="mt-4 grid gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
                  {activeInv.glossary.map((g) => (
                    <div
                      key={g.term}
                      className="rounded-xl border border-[#1E3B57] bg-[#071426]/80 p-4"
                    >
                      <div className="font-serif text-base font-semibold text-[#F7F5EF]">
                        {g.term}
                      </div>
                      <p className="mt-1.5 text-xs leading-relaxed text-[#B8CAD9]">
                        {g.definition}
                      </p>
                    </div>
                  ))}
                </div>
              </section>
            )}

            {/* Verified Datasets Used */}
            {activeInv.datasets_used.length > 0 && (
              <section className="observatory-card rounded-2xl p-6">
                <div className="observatory-kicker flex items-center gap-2 text-[#A9D1A5]">
                  <Database className="h-3.5 w-3.5" />
                  Verified Datasets Grounding This Investigation
                </div>
                <div className="mt-4 grid gap-4 md:grid-cols-2">
                  {activeInv.datasets_used.map((ds) => (
                    <div
                      key={ds.id}
                      className="flex flex-col justify-between rounded-xl border border-[#1E3B57] bg-[#071426]/80 p-5"
                    >
                      <div>
                        <div className="flex flex-wrap items-center gap-2">
                          <DataBadge mode={ds.data_mode} tone="dark" />
                          <span className="font-mono text-[11px] text-[#9BC0CE]">
                            {ds.time_coverage}
                          </span>
                        </div>
                        <div className="mt-2.5 font-serif text-lg font-medium text-[#F7F5EF]">
                          {ds.title}
                        </div>
                        <div className="text-xs text-[#9FB3C6]">{ds.institution}</div>
                      </div>
                      <div className="mt-4 flex flex-wrap gap-2 text-xs">
                        <Link
                          to={`/explorer/${ds.category}?dataset=${ds.id}`}
                          className="inline-flex min-h-[36px] items-center rounded-full border border-[#2C5173] bg-[#102A43] px-3.5 py-1 font-medium text-[#F7F5EF] transition hover:bg-[#173756]"
                        >
                          Open in Data Explorer
                        </Link>
                        <a
                          href={ds.reference_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex min-h-[36px] items-center gap-1 rounded-full border border-[#234768] px-3.5 py-1 text-[#C2D1DF] hover:text-white"
                        >
                          Official Source
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            )}

            {/* Follow-up Composer */}
            <section className="rounded-2xl border border-[#284D6E] bg-[#102A43] p-6 sm:p-7">
              <div className="observatory-kicker">Stage 07 · Investigate Further</div>
              <h3 className="mt-1.5 font-serif text-2xl font-medium text-[#F7F5EF]">
                Ask a Follow-Up Question
              </h3>
              <p className="mt-1 text-sm text-[#B8CAD9]">
                Refine this investigation (e.g., &ldquo;What about since 1980?&rdquo;, &ldquo;What
                about Chennai?&rdquo;, or &ldquo;Compare with Mumbai&rdquo;).
              </p>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  runQuestion(followUpInput, true);
                }}
                className="mt-4 flex flex-col gap-2.5 sm:flex-row"
              >
                <input
                  type="text"
                  value={followUpInput}
                  onChange={(e) => setFollowUpInput(e.target.value)}
                  placeholder="Ask a follow-up grounded in this context…"
                  aria-label="Ask a follow-up scientific question"
                  className="min-h-[44px] flex-1 rounded-full border border-[#2E5475] bg-[#071426] px-5 py-2.5 text-sm text-[#F7F5EF] placeholder-[#7D99B3] focus:border-[#9BC0CE] focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={loading || !followUpInput.trim()}
                  className="btn-ivory shrink-0 px-6 disabled:opacity-50"
                >
                  <Send className="h-4 w-4 text-[#174C3C]" />
                  Follow Up
                </button>
              </form>

              <div className="mt-4 flex flex-wrap gap-2">
                {activeInv.follow_up_questions.map((fq) => (
                  <button
                    key={fq}
                    type="button"
                    onClick={() => runQuestion(fq, true)}
                    className="inline-flex min-h-[36px] items-center gap-1.5 rounded-full border border-[#2C5173] bg-[#071426]/70 px-3.5 py-1.5 text-xs text-[#D3E0EC] transition hover:border-[#9BC0CE] hover:text-white"
                  >
                    <ArrowRight className="h-3 w-3 text-[#D89B4E]" />
                    {fq}
                  </button>
                ))}
              </div>
            </section>
          </div>
        )}

        {/* Guided Investigation Library */}
        <section className="mt-14 border-t border-[#1C3854] pt-10">
          <div className="observatory-kicker">Investigation Library</div>
          <h2 className="mt-1.5 font-serif text-2xl font-medium text-[#F7F5EF] sm:text-3xl">
            {activeInv ? 'Continue with Another Inquiry' : 'Choose an Investigation to Begin'}
          </h2>
          <p className="mt-1.5 max-w-2xl text-sm text-[#A9BED1]">
            Every prompt below runs live statistical analysis directly against ENVICOTE&rsquo;s 18
            verified datasets.
          </p>

          <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {suggestions.map((s) => (
              <button
                key={s.title}
                type="button"
                onClick={() => runQuestion(s.title, false)}
                className="observatory-card-interactive flex flex-col justify-between rounded-2xl p-6 text-left"
              >
                <div>
                  <span className="font-mono text-[10px] font-medium uppercase tracking-[0.14em] text-[#D89B4E]">
                    {s.category}
                  </span>
                  <h3 className="mt-2.5 font-serif text-xl font-medium leading-snug text-[#F7F5EF]">
                    {s.title}
                  </h3>
                  <p className="mt-2 text-xs leading-relaxed text-[#B8CAD9]">{s.description}</p>
                </div>
                <span className="mt-5 inline-flex items-center gap-1.5 text-xs font-semibold text-[#9BC0CE]">
                  Run investigation
                  <ArrowRight className="h-3.5 w-3.5" />
                </span>
              </button>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
};
