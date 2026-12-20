import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Compass,
  ShieldCheck,
  Telescope,
} from 'lucide-react';
import { api } from '../api/client';
import { getCategoryVisual } from '../data/categories';
import type { CategorySummary, DatasetDetailResponse, HealthResponse } from '../types/api';
import { CategoryCard } from '../components/CategoryCard';
import { MiniSparkline, ScientificMotif } from '../components/ScientificMotif';

const HIGHLIGHT_SPECS = [
  {
    datasetId: 'temp_global_annual',
    categoryId: 'temperature',
    label: 'Global Surface Temperature Anomaly',
    signed: true,
    decimals: 2,
    zeroBaseline: true,
    shortUnit: '°C anomaly',
    shortSource: 'NOAA NCEI',
  },
  {
    datasetId: 'co2_mauna_loa_annual',
    categoryId: 'co2',
    label: 'Mauna Loa Atmospheric CO₂',
    signed: false,
    decimals: 2,
    zeroBaseline: false,
    shortUnit: 'ppm',
    shortSource: 'NOAA GML',
  },
  {
    datasetId: 'sea_level_global',
    categoryId: 'sea_level',
    label: 'Global Mean Sea Level Change',
    signed: true,
    decimals: 1,
    zeroBaseline: true,
    shortUnit: 'mm',
    shortSource: 'NOAA LSA Altimetry',
  },
  {
    datasetId: 'solar_sunspots_yearly',
    categoryId: 'solar',
    label: 'Annual International Sunspot Number',
    signed: false,
    decimals: 1,
    zeroBaseline: true,
    shortUnit: 'sunspot index',
    shortSource: 'WDC-SILSO',
  },
] as const;

const EXPLORA_STAGES = [
  { num: '01', label: 'Question' },
  { num: '02', label: 'Identify Topic' },
  { num: '03', label: 'Find Dataset' },
  { num: '04', label: 'Validate Data' },
  { num: '05', label: 'Visualize' },
  { num: '06', label: 'Explain' },
  { num: '07', label: 'Investigate Further' },
];

const CURATED_QUESTIONS = [
  "Is Earth's temperature increasing?",
  'Is there a relationship between temperature and CO2?',
  'Can solar activity explain recent global warming?',
];

/** Downsample evenly for compact sparklines without altering real values or dropping ends. */
function sampleSeries(values: number[], maxPoints = 90): number[] {
  if (values.length <= maxPoints) return values;
  const step = (values.length - 1) / (maxPoints - 1);
  return Array.from({ length: maxPoints }, (_, i) => values[Math.round(i * step)]);
}

export const HomePage: React.FC = () => {
  const [categories, setCategories] = useState<CategorySummary[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [highlights, setHighlights] = useState<Record<string, DatasetDetailResponse>>({});
  const [loadingHighlights, setLoadingHighlights] = useState(true);
  const [apiOffline, setApiOffline] = useState(false);
  const [exploraQuestion, setExploraQuestion] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;

    Promise.all([api.categories(), api.health()])
      .then(([cats, hlth]) => {
        if (!active) return;
        setCategories(cats);
        setHealth(hlth);
        setApiOffline(false);
      })
      .catch(() => {
        if (active) setApiOffline(true);
      });

    Promise.allSettled(HIGHLIGHT_SPECS.map((s) => api.datasetDetail(s.datasetId)))
      .then((results) => {
        if (!active) return;
        const map: Record<string, DatasetDetailResponse> = {};
        results.forEach((res, idx) => {
          if (res.status === 'fulfilled') {
            map[HIGHLIGHT_SPECS[idx].datasetId] = res.value;
          }
        });
        setHighlights(map);
      })
      .finally(() => {
        if (active) setLoadingHighlights(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const catMap = new Map(categories.map((c) => [c.id, c]));
  const otherCat = catMap.get('other');

  const handleExploraSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = exploraQuestion.trim();
    if (!cleaned) {
      navigate('/explora');
      return;
    }
    navigate(`/explora?q=${encodeURIComponent(cleaned)}`);
  };

  return (
    <div>
      {/* ════════════════════════════════════════════════════════════════
          1. HERO — Modern Observatory Earth Horizon × Editorial Masthead
         ════════════════════════════════════════════════════════════════ */}
      <section className="relative overflow-hidden bg-[#071426] text-[#F7F5EF]">
        <img
          src="/images/hero-earth.jpg"
          alt="Curved limb of planet Earth illuminated against deep midnight space"
          className="absolute inset-0 h-full w-full object-cover object-right opacity-95"
        />
        {/* Clean directional scrim so serif typography reads crisply over the dark left sky */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(95deg, rgba(7,20,38,0.96) 0%, rgba(7,20,38,0.82) 48%, rgba(7,20,38,0.22) 100%)',
          }}
        />
        <div
          className="absolute inset-x-0 bottom-0 h-32"
          style={{
            background: 'linear-gradient(180deg, rgba(7,20,38,0) 0%, rgba(7,20,38,0.88) 100%)',
          }}
        />
        {/* Subtle observatory reticle arcs */}
        <svg
          className="pointer-events-none absolute -right-32 top-1/2 hidden h-[680px] w-[680px] -translate-y-1/2 opacity-20 lg:block"
          viewBox="0 0 600 600"
          fill="none"
          aria-hidden="true"
        >
          <circle cx="300" cy="300" r="248" stroke="#9BC0CE" strokeWidth="0.7" strokeDasharray="3 7" />
          <circle cx="300" cy="300" r="290" stroke="#9BC0CE" strokeWidth="0.5" opacity="0.5" />
          <line x1="20" y1="300" x2="580" y2="300" stroke="#9BC0CE" strokeWidth="0.5" opacity="0.3" />
        </svg>

        <div className="relative mx-auto max-w-editorial px-4 pb-16 pt-20 sm:px-6 sm:pb-24 sm:pt-28 lg:px-8">
          <div className="max-w-2xl animate-reveal">
            <div className="inline-flex items-center gap-2.5 font-mono text-[11px] uppercase tracking-[0.2em] text-[#9BC0CE]">
              <span className="h-px w-8 bg-[#6D8F68]" aria-hidden="true" />
              ENVICOTE · Environment in Context
            </div>

            <h1 className="mt-6 font-serif text-5xl font-medium leading-[1.06] tracking-[-0.025em] text-[#F7F5EF] sm:text-6xl lg:text-[4.35rem]">
              Understand Earth.
              <br />
              <span className="italic text-[#D8E5EB]">Explore Beyond.</span>
            </h1>

            <p className="mt-6 max-w-xl text-base leading-[1.7] text-[#C8D6E3] sm:text-lg">
              Discover the science behind our changing planet through authentic scientific data,
              interactive visualizations and guided exploration.
            </p>

            {/* Hick's Law: exactly two focused primary actions */}
            <div className="mt-10 flex flex-wrap items-center gap-4">
              <Link to="/explorer" className="btn-ivory">
                <BarChart3 className="h-4 w-4 text-[#174C3C]" />
                Explore Scientific Data
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link to="/explora" className="btn-outline-light">
                <Telescope className="h-4 w-4 text-[#9BC0CE]" />
                Start an Investigation
              </Link>
            </div>
          </div>

          {/* Quiet factual colophon strip (Miller's Law: 4 clean chunks) */}
          <div className="mt-16 grid grid-cols-2 gap-6 border-t border-[#F7F5EF]/15 pt-7 sm:mt-20 sm:grid-cols-4">
            {[
              {
                label: 'Verified Datasets',
                value: health ? String(health.dataset_count) : '18',
                note: 'SHA-256 checksummed',
              },
              {
                label: 'Primary Agencies',
                value: 'NOAA · NASA',
                note: 'Copernicus, SILSO, NSIDC',
              },
              {
                label: 'Record Depth',
                value: '1700–2026',
                note: 'Historical & reanalysis',
              },
              {
                label: 'Learning Level',
                value: 'Class 11–12',
                note: 'Evidence-first pedagogy',
              },
            ].map((item) => (
              <div key={item.label}>
                <div className="font-mono text-[10px] uppercase tracking-[0.16em] text-[#8FA5BA]">
                  {item.label}
                </div>
                <div className="mt-1.5 font-serif text-xl font-medium text-[#F7F5EF] sm:text-2xl">
                  {item.value}
                </div>
                <div className="mt-0.5 text-xs text-[#9FB3C6]">{item.note}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ════════════════════════════════════════════════════════════════
          2. EXPLORE SCIENTIFIC MEASUREMENTS — Warm Ivory Editorial Spread
         ════════════════════════════════════════════════════════════════ */}
      <section className="mx-auto max-w-editorial px-4 py-20 sm:px-6 sm:py-24 lg:px-8">
        <div className="flex flex-col items-start justify-between gap-4 border-b border-[#E2E3DC] pb-7 sm:flex-row sm:items-end">
          <div className="max-w-2xl">
            <div className="editorial-kicker">01 · Data Explorer</div>
            <h2 className="mt-2 font-serif text-3xl font-medium text-[#071426] sm:text-[2.6rem] sm:leading-[1.12]">
              Explore Scientific Measurements
            </h2>
            <p className="mt-3 text-[15px] leading-relaxed text-[#4A5866]">
              Seven core Earth and solar observations curated from verified public archives — each
              paired with interactive visualizations, measurement units, and Class 12 context.
            </p>
          </div>
          <Link
            to="/explorer"
            className="inline-flex min-h-[42px] shrink-0 items-center gap-1.5 text-sm font-semibold text-[#174C3C] transition hover:text-[#10382C]"
          >
            Open full catalog
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        {/* Asymmetric editorial grid — deliberate mix of featured photography, image cards, and scientific diagrams */}
        <div className="mt-10 grid gap-6 lg:grid-cols-12">
          {/* Row 1: Temperature (Lead Featured 7 cols) + Atmospheric CO₂ (5 cols) */}
          <CategoryCard
            categoryId="temperature"
            category={catMap.get('temperature')}
            variant="featured"
            className="lg:col-span-7"
          />
          <CategoryCard
            categoryId="co2"
            category={catMap.get('co2')}
            variant="image"
            className="lg:col-span-5"
          />

          {/* Row 2: Air Quality (4 cols) + Rainfall (4 cols) + Humidity Scientific Diagram (4 cols) */}
          <CategoryCard
            categoryId="aqi"
            category={catMap.get('aqi')}
            variant="image"
            className="lg:col-span-4"
          />
          <CategoryCard
            categoryId="rainfall"
            category={catMap.get('rainfall')}
            variant="image"
            className="lg:col-span-4"
          />
          <CategoryCard
            categoryId="humidity"
            category={catMap.get('humidity')}
            variant="diagram"
            className="lg:col-span-4"
          />

          {/* Row 3: Sea Level (6 cols, editorial photo) + Solar Activity (6 cols, observatory diagram) */}
          <CategoryCard
            categoryId="sea_level"
            category={catMap.get('sea_level')}
            variant="image"
            className="lg:col-span-6"
          />
          <CategoryCard
            categoryId="solar"
            category={catMap.get('solar')}
            variant="diagram"
            className="lg:col-span-6"
          />
        </div>

        {/* Compact editorial row preserving the 8th category (CH4, N2O, Arctic Sea Ice, OHC) */}
        <Link
          to="/explorer/other"
          className="group mt-6 flex flex-col items-start justify-between gap-5 overflow-hidden rounded-2xl border border-[#1B3854] bg-[#071426] p-6 text-[#F7F5EF] transition hover:border-[#6EB8B0] sm:flex-row sm:items-center sm:p-7"
        >
          <div className="flex items-center gap-5">
            <div className="hidden h-20 w-32 shrink-0 overflow-hidden rounded-xl border border-[#234768] sm:block">
              <ScientificMotif kind="other" />
            </div>
            <div>
              <div className="observatory-kicker">Extended Archive · 4 Datasets</div>
              <h3 className="mt-1 font-serif text-2xl font-medium text-[#F7F5EF]">
                Methane, Nitrous Oxide, Arctic Sea Ice &amp; Ocean Heat
              </h3>
              <p className="mt-1 text-sm text-[#A9BED1]">
                {otherCat?.tagline ??
                  'Explore additional greenhouse gases (ppb), September polar ice extent, and deep ocean heat content.'}
              </p>
            </div>
          </div>
          <span className="inline-flex min-h-[42px] shrink-0 items-center gap-1.5 rounded-full border border-[#F7F5EF]/25 bg-[#102A43] px-5 py-2 text-sm font-semibold text-[#F7F5EF] transition group-hover:bg-[#173756]">
            Browse archive
            <ArrowUpRight className="h-4 w-4" />
          </span>
        </Link>
      </section>

      {/* ════════════════════════════════════════════════════════════════
          3. SCIENTIFIC HIGHLIGHTS — Live Real Dataset Observations Only
         ════════════════════════════════════════════════════════════════ */}
      <section className="border-y border-[#E2E3DC] bg-[#FCFBF7]">
        <div className="mx-auto max-w-editorial px-4 py-20 sm:px-6 sm:py-24 lg:px-8">
          <div className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-end">
            <div className="max-w-2xl">
              <div className="editorial-kicker">02 · Live From Verified Archives</div>
              <h2 className="mt-2 font-serif text-3xl font-medium text-[#071426] sm:text-[2.5rem] sm:leading-[1.12]">
                Scientific Highlights
              </h2>
              <p className="mt-3 text-[15px] leading-relaxed text-[#4A5866]">
                Every reading, trend, and mini-visualization below is computed directly from
                ENVICOTE&rsquo;s verified backend datasets — never hardcoded or estimated.
              </p>
            </div>
            <Link
              to="/sources"
              className="inline-flex min-h-[40px] items-center gap-1.5 font-mono text-[11px] font-medium uppercase tracking-[0.12em] text-[#174C3C] hover:underline"
            >
              <ShieldCheck className="h-4 w-4" />
              Inspect checksum registry
            </Link>
          </div>

          {apiOffline && Object.keys(highlights).length === 0 ? (
            <div className="mt-9 rounded-2xl border border-[#D8D9D0] bg-white p-7 text-sm text-[#4A5866]">
              Live scientific observations require the ENVICOTE FastAPI backend at{' '}
              <code className="rounded bg-[#F1F2EC] px-1.5 py-0.5 font-mono text-xs text-[#15222E]">
                http://127.0.0.1:8000
              </code>
              . In keeping with our scientific integrity rules, no placeholder readings are shown
              while the backend is offline.{' '}
              <Link to="/sources" className="font-semibold text-[#174C3C] underline">
                View data source documentation →
              </Link>
            </div>
          ) : (
            <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
              {HIGHLIGHT_SPECS.map((spec) => {
                const detail = highlights[spec.datasetId];
                const vis = getCategoryVisual(spec.categoryId);
                const latestVal = detail?.stats.end_value;
                const formatted =
                  latestVal != null
                    ? `${spec.signed && latestVal >= 0 ? '+' : ''}${latestVal.toFixed(spec.decimals)}`
                    : null;
                const sampled = detail
                  ? sampleSeries(detail.points.map((p) => p.value))
                  : [];
                const slopeDec = detail?.stats.slope_per_decade;

                return (
                  <Link
                    key={spec.datasetId}
                    to={`/explorer/${spec.categoryId}?dataset=${spec.datasetId}`}
                    className="editorial-card-interactive group flex flex-col justify-between overflow-hidden rounded-2xl p-4"
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2 px-1 pt-1">
                        <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-[#5B6A79]">
                          {spec.shortSource}
                        </span>
                        <span className="font-mono text-[10px] text-[#174C3C]">
                          {detail ? detail.stats.end_date : loadingHighlights ? 'Loading…' : '—'}
                        </span>
                      </div>

                      <h3 className="mt-2 px-1 font-serif text-lg font-semibold leading-snug text-[#071426] group-hover:text-[#174C3C] transition-colors">
                        {spec.label}
                      </h3>

                      {/* Embedded Midnight-Navy Observatory Sparkline Window */}
                      <div className="mt-4 rounded-xl border border-[#1B3854] bg-[#071426] px-3 py-3">
                        {loadingHighlights && !detail ? (
                          <div className="h-[58px] animate-pulse rounded bg-[#102A43]" />
                        ) : (
                          <MiniSparkline
                            values={sampled}
                            color={vis.chartColor}
                            fillColor={vis.areaFill}
                            height={58}
                            zeroBaseline={spec.zeroBaseline}
                          />
                        )}
                        <div className="mt-2 flex items-center justify-between font-mono text-[9.5px] text-[#8FA5BA]">
                          <span>{detail ? detail.available_year_range[0] : '—'}</span>
                          <span>{detail ? `${detail.stats.sample_size.toLocaleString()} pts` : ''}</span>
                          <span>{detail ? detail.available_year_range[1] : '—'}</span>
                        </div>
                      </div>
                    </div>

                    <div className="mt-4 px-1 pb-1">
                      <div className="flex items-baseline gap-2">
                        <span className="font-mono text-2xl font-semibold tracking-tight text-[#071426] tabular-nums">
                          {formatted ?? '—'}
                        </span>
                        <span className="font-mono text-[11px] text-[#5B6A79]">
                          {spec.shortUnit}
                        </span>
                      </div>
                      <div className="mt-2 flex items-center justify-between border-t border-[#ECECE6] pt-2.5 text-xs">
                        <span className="font-mono text-[10.5px] text-[#5B6A79]">
                          {slopeDec != null
                            ? `${slopeDec >= 0 ? '+' : ''}${slopeDec.toFixed(2)} /decade`
                            : detail
                            ? `Mean ${detail.stats.mean_value.toFixed(1)}`
                            : 'Verified record'}
                        </span>
                        <span className="inline-flex items-center gap-1 font-semibold text-[#174C3C]">
                          Inspect
                          <ArrowUpRight className="h-3.5 w-3.5" />
                        </span>
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </div>
      </section>

      {/* ════════════════════════════════════════════════════════════════
          4. EXPLORA INTRODUCTION — Deep Midnight Observatory Section
         ════════════════════════════════════════════════════════════════ */}
      <section className="relative overflow-hidden bg-[#071426] text-[#F7F5EF]">
        <div className="observatory-grid pointer-events-none absolute inset-0" />
        {/* Delicate orbital planetary geometry */}
        <svg
          className="pointer-events-none absolute -left-24 bottom-[-120px] h-[520px] w-[520px] opacity-25"
          viewBox="0 0 500 500"
          fill="none"
          aria-hidden="true"
        >
          <circle cx="250" cy="250" r="140" stroke="#9BC0CE" strokeWidth="0.7" strokeDasharray="3 6" />
          <circle cx="250" cy="250" r="195" stroke="#5680A3" strokeWidth="0.7" />
          <circle cx="250" cy="250" r="245" stroke="#2D5275" strokeWidth="0.7" />
          <ellipse
            cx="250"
            cy="250"
            rx="235"
            ry="68"
            transform="rotate(-18 250 250)"
            stroke="#9BC0CE"
            strokeWidth="0.9"
          />
          <circle cx="388" cy="148" r="3.5" fill="#D89B4E" />
          <circle cx="112" cy="340" r="2.5" fill="#F7F5EF" />
        </svg>

        <div className="relative mx-auto max-w-editorial px-4 py-20 sm:px-6 sm:py-24 lg:px-8">
          <div className="grid gap-12 lg:grid-cols-12 lg:items-center">
            <div className="lg:col-span-7">
              <div className="observatory-kicker inline-flex items-center gap-2">
                <Telescope className="h-3.5 w-3.5 text-[#D89B4E]" />
                EXPLORA · Guided Scientific Observatory
              </div>

              <h2 className="mt-4 font-serif text-4xl font-medium leading-[1.08] text-[#F7F5EF] sm:text-5xl lg:text-[3.3rem]">
                Curiosity is where
                <br />
                <span className="italic text-[#B6D1DD]">discovery begins.</span>
              </h2>

              <p className="mt-5 max-w-xl text-base leading-[1.7] text-[#C2D1DF] sm:text-lg">
                Ask a scientific question. Explore real datasets. Discover what the evidence
                reveals.
              </p>

              {/* Prominent Observatory Question Composer */}
              <form onSubmit={handleExploraSubmit} className="mt-8 max-w-xl">
                <div className="flex flex-col gap-2 rounded-2xl border border-[#2B4E6E] bg-[#0B1D34] p-2 transition focus-within:border-[#9BC0CE] sm:flex-row sm:items-center">
                  <div className="flex flex-1 items-center gap-2.5 px-3">
                    <Compass className="h-[18px] w-[18px] shrink-0 text-[#9BC0CE]" />
                    <input
                      type="text"
                      value={exploraQuestion}
                      onChange={(e) => setExploraQuestion(e.target.value)}
                      placeholder="Ask a question about climate, CO₂, monsoons, or solar cycles…"
                      aria-label="Ask a scientific question for EXPLORA"
                      className="w-full min-h-[42px] bg-transparent text-sm text-[#F7F5EF] placeholder-[#829AB1] focus:outline-none sm:text-[15px]"
                    />
                  </div>
                  <button type="submit" className="btn-ivory shrink-0 px-5">
                    Enter EXPLORA
                    <ArrowRight className="h-4 w-4" />
                  </button>
                </div>
              </form>

              {/* Curated starter prompts (Hick's Law: 3 focused options) */}
              <div className="mt-5 flex flex-wrap items-center gap-2">
                <span className="mr-1 font-mono text-[10px] uppercase tracking-[0.14em] text-[#7D99B3]">
                  Try:
                </span>
                {CURATED_QUESTIONS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => navigate(`/explora?q=${encodeURIComponent(q)}`)}
                    className="rounded-full border border-[#234768] bg-[#102A43]/70 px-3.5 py-1.5 text-xs text-[#D3E0EC] transition hover:border-[#9BC0CE] hover:bg-[#173756] hover:text-white"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>

            {/* Right Column: Clean 7-Stage Investigation Path */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-[#1E3B57] bg-[#0B1D34]/90 p-6 sm:p-7">
                <div className="flex items-center justify-between border-b border-[#1E3B57] pb-4">
                  <span className="observatory-kicker">Investigation Architecture</span>
                  <span className="font-mono text-[10px] text-[#7D99B3]">7 STAGES</span>
                </div>
                <ol className="mt-5 space-y-3">
                  {EXPLORA_STAGES.map((stage, i) => (
                    <li key={stage.num} className="flex items-center gap-3.5">
                      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-[#2E5475] bg-[#102A43] font-mono text-[10.5px] font-medium text-[#D89B4E]">
                        {stage.num}
                      </span>
                      <span className="text-sm font-medium text-[#E5EDF4]">{stage.label}</span>
                      {i < EXPLORA_STAGES.length - 1 && (
                        <span className="ml-auto font-mono text-[11px] text-[#4C6D8B]">↓</span>
                      )}
                    </li>
                  ))}
                </ol>
                <div className="mt-6 border-t border-[#1E3B57] pt-4 text-xs leading-relaxed text-[#9FB3C6]">
                  Separates <span className="text-[#E5EDF4]">observed facts</span> from{' '}
                  <span className="text-[#E5EDF4]">hypotheses</span> and honestly flags questions
                  outside verified data.
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ════════════════════════════════════════════════════════════════
          5. INSTITUTIONAL TRUST COLOPHON — Warm Ivory
         ════════════════════════════════════════════════════════════════ */}
      <section className="bg-[#F7F5EF]">
        <div className="mx-auto max-w-editorial px-4 py-12 sm:px-6 lg:px-8">
          <div className="flex flex-col items-start justify-between gap-6 border-t border-[#E2E3DC] pt-8 md:flex-row md:items-center">
            <span className="font-mono text-[10.5px] uppercase tracking-[0.18em] text-[#5B6A79]">
              Grounded in Public Science
            </span>
            <div className="flex flex-wrap items-center gap-x-8 gap-y-2.5 font-serif text-lg font-medium text-[#2A3A47]">
              <span>NOAA NCEI</span>
              <span>NOAA GML</span>
              <span>NASA LaRC POWER</span>
              <span>Copernicus CAMS</span>
              <span>WDC-SILSO</span>
              <span>NSIDC</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
