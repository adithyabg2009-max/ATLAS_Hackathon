import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Database, Download, ExternalLink, RefreshCw, ShieldCheck } from 'lucide-react';
import { api } from '../api/client';
import { getCategoryVisual } from '../data/categories';
import type { DataMode, DatasetSummary } from '../types/api';
import { DataBadge } from '../components/DataBadge';
import { ErrorState, LoadingState } from '../components/LoadingState';

export const DataSourcesPage: React.FC = () => {
  const [datasets, setDatasets] = useState<DatasetSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [modeFilter, setModeFilter] = useState<'all' | DataMode>('all');
  const [refreshingId, setRefreshingId] = useState<string | null>(null);
  const [message, setMessage] = useState<{ kind: 'ok' | 'err'; text: string } | null>(null);

  const load = () => {
    setLoading(true);
    setError(null);
    api
      .datasets()
      .then((res) => setDatasets(res))
      .catch((err) =>
        setError(err instanceof Error ? err.message : 'Unable to load dataset registry')
      )
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleRefresh = async (dsId: string) => {
    setRefreshingId(dsId);
    setMessage(null);
    try {
      const res = await api.refreshDataset(dsId);
      setMessage({ kind: 'ok', text: res.message });
      load();
    } catch (err) {
      setMessage({ kind: 'err', text: err instanceof Error ? err.message : 'Refresh failed' });
    } finally {
      setRefreshingId(null);
    }
  };

  const filtered = datasets.filter((d) => modeFilter === 'all' || d.data_mode === modeFilter);
  const totalRows = datasets.reduce((acc, d) => acc + d.row_count, 0);

  return (
    <div className="bg-[#F7F5EF]">
      <div className="mx-auto max-w-editorial px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
        <header className="border-b border-[#E2E3DC] pb-9">
          <div className="editorial-kicker inline-flex items-center gap-2">
            <ShieldCheck className="h-3.5 w-3.5" />
            Transparency &amp; Provenance Registry
          </div>
          <h1 className="mt-2 font-serif text-4xl font-medium text-[#071426] sm:text-5xl">
            Verified Scientific Data Sources
          </h1>
          <p className="mt-3 max-w-3xl text-[15.5px] leading-[1.7] text-[#4A5866]">
            Every dataset inside ENVICOTE originates from an authentic, publicly accessible
            scientific archive — stored with unmodified raw files, SHA-256 checksums, UTC retrieval
            timestamps, explicit measurement units, and documented methodological limitations.
          </p>

          <div className="mt-7 flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap gap-3">
              <div className="rounded-xl border border-[#E2E3DC] bg-white px-4 py-2.5 text-xs">
                <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#5B6A79]">
                  Datasets
                </span>{' '}
                <span className="ml-2 font-mono text-sm font-semibold text-[#071426] tabular-nums">
                  {datasets.length}
                </span>
              </div>
              <div className="rounded-xl border border-[#E2E3DC] bg-white px-4 py-2.5 text-xs">
                <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#5B6A79]">
                  Observations
                </span>{' '}
                <span className="ml-2 font-mono text-sm font-semibold text-[#174C3C] tabular-nums">
                  {totalRows.toLocaleString()}
                </span>
              </div>
            </div>

            <div className="inline-flex flex-wrap rounded-full border border-[#D4D6CD] bg-white p-1 text-xs">
              {(
                [
                  ['all', 'All'],
                  ['historical_verified', 'Historical Verified'],
                  ['cached_reanalysis', 'Cached Reanalysis'],
                  ['live_refreshed', 'Live Refreshed'],
                ] as const
              ).map(([val, label]) => (
                <button
                  key={val}
                  type="button"
                  onClick={() => setModeFilter(val)}
                  className={`min-h-[34px] rounded-full px-3.5 py-1 font-semibold transition ${
                    modeFilter === val
                      ? 'bg-[#174C3C] text-[#F7F5EF]'
                      : 'text-[#4A5866] hover:text-[#071426]'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>
        </header>

        {message && (
          <div
            className={`mt-6 rounded-xl border px-4 py-3 text-sm ${
              message.kind === 'ok'
                ? 'border-[#174C3C]/30 bg-[#E9F0EC] text-[#174C3C]'
                : 'border-[#C75E47]/35 bg-[#FBF2F0] text-[#8F3E2D]'
            }`}
          >
            {message.text}
          </div>
        )}

        <div className="mt-8">
          {loading && <LoadingState message="Loading dataset provenance manifest…" />}
          {!loading && error && <ErrorState message={error} onRetry={load} />}
          {!loading && !error && filtered.length === 0 && (
            <div className="editorial-card rounded-2xl p-10 text-center text-sm text-[#4A5866]">
              No datasets currently carry status &ldquo;{modeFilter.replace('_', ' ')}&rdquo;. Live
              Refreshed status appears after refreshing a supported repository endpoint.
            </div>
          )}

          {!loading && !error && filtered.length > 0 && (
            <div className="divide-y divide-[#E2E3DC] overflow-hidden rounded-2xl border border-[#E2E3DC] bg-white">
              {filtered.map((ds) => {
                const vis = getCategoryVisual(ds.category);
                const retrieved = new Date(ds.retrieved_at).toLocaleString('en-IN', {
                  dateStyle: 'medium',
                  timeStyle: 'short',
                  timeZone: 'UTC',
                });
                return (
                  <article key={ds.id} className="p-6 transition hover:bg-[#FCFBF7]">
                    <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-start">
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span
                            className={`rounded-full border px-2.5 py-0.5 font-mono text-[10.5px] font-medium ${vis.badgeClass}`}
                          >
                            {vis.shortTitle}
                          </span>
                          <DataBadge mode={ds.data_mode} tone="light" />
                          <span className="rounded-full border border-[#E2E3DC] bg-[#F7F5EF] px-2.5 py-0.5 font-mono text-[10.5px] text-[#15222E]">
                            {ds.units}
                          </span>
                        </div>

                        <h2 className="mt-2.5 font-serif text-xl font-semibold text-[#071426]">
                          {ds.title}
                        </h2>
                        <p className="mt-1 text-sm leading-relaxed text-[#4A5866]">
                          {ds.short_description}
                        </p>

                        <dl className="mt-3.5 flex flex-wrap gap-x-6 gap-y-1.5 text-xs text-[#5B6A79]">
                          <div>
                            <dt className="inline font-semibold text-[#15222E]">Institution:</dt>{' '}
                            <dd className="inline">{ds.institution}</dd>
                          </div>
                          <div>
                            <dt className="inline font-semibold text-[#15222E]">Coverage:</dt>{' '}
                            <dd className="inline font-mono tabular-nums">{ds.time_coverage}</dd>
                          </div>
                          <div>
                            <dt className="inline font-semibold text-[#15222E]">Records:</dt>{' '}
                            <dd className="inline font-mono text-[#174C3C] tabular-nums">
                              {ds.row_count.toLocaleString()}
                            </dd>
                          </div>
                          <div>
                            <dt className="inline font-semibold text-[#15222E]">Retrieved:</dt>{' '}
                            <dd className="inline font-mono">{retrieved} UTC</dd>
                          </div>
                          <div>
                            <dt className="inline font-semibold text-[#15222E]">SHA-256:</dt>{' '}
                            <dd className="inline font-mono" title={ds.sha256}>
                              {ds.sha256.slice(0, 14)}…
                            </dd>
                          </div>
                        </dl>
                      </div>

                      <div className="flex shrink-0 flex-wrap items-center gap-2">
                        <Link
                          to={`/explorer/${ds.category}?dataset=${ds.id}`}
                          className="inline-flex min-h-[38px] items-center gap-1.5 rounded-full bg-[#174C3C] px-4 py-1.5 text-xs font-semibold text-[#F7F5EF] transition hover:bg-[#10382C]"
                        >
                          <Database className="h-3.5 w-3.5" />
                          Explore
                        </Link>
                        <a
                          href={api.downloadUrl(ds.id, 'csv')}
                          className="inline-flex min-h-[38px] items-center gap-1 rounded-full border border-[#D4D6CD] bg-white px-3.5 py-1.5 text-xs font-semibold text-[#15222E] transition hover:border-[#174C3C]"
                        >
                          <Download className="h-3.5 w-3.5" />
                          CSV
                        </a>
                        <a
                          href={ds.reference_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex min-h-[38px] items-center gap-1 rounded-full border border-[#D4D6CD] bg-white px-3.5 py-1.5 text-xs font-semibold text-[#3C4B59] transition hover:border-[#15222E]"
                        >
                          Source
                          <ExternalLink className="h-3 w-3" />
                        </a>
                        {ds.supports_live_refresh && (
                          <button
                            type="button"
                            onClick={() => handleRefresh(ds.id)}
                            disabled={refreshingId === ds.id}
                            className="inline-flex min-h-[38px] items-center gap-1 rounded-full border border-[#6D8F68]/45 bg-[#EFF3ED] px-3.5 py-1.5 text-xs font-semibold text-[#174C3C] transition hover:bg-[#E1EAE0] disabled:opacity-50"
                          >
                            <RefreshCw
                              className={`h-3 w-3 ${refreshingId === ds.id ? 'animate-spin' : ''}`}
                            />
                            Refresh
                          </button>
                        )}
                      </div>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
