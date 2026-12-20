import React from 'react';
import {
  Calendar,
  Database,
  Download,
  ExternalLink,
  Globe2,
  RefreshCw,
  ShieldCheck,
} from 'lucide-react';
import type { DatasetSummary } from '../types/api';
import { DataBadge } from './DataBadge';
import { api } from '../api/client';

interface ProvenanceCardProps {
  dataset: DatasetSummary;
  activeCity?: string | null;
  onRefresh?: () => void;
  refreshing?: boolean;
}

export const ProvenanceCard: React.FC<ProvenanceCardProps> = ({
  dataset,
  activeCity,
  onRefresh,
  refreshing = false,
}) => {
  const retrievedDate = new Date(dataset.retrieved_at).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
    timeZone: 'UTC',
  });

  return (
    <section className="editorial-paper rounded-2xl p-6 sm:p-7" aria-label="Dataset provenance and attribution">
      <div className="flex flex-col justify-between gap-4 border-b border-[#E2E3DC] pb-5 lg:flex-row lg:items-start">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <span className="editorial-kicker inline-flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5" />
              Source Attribution &amp; Provenance
            </span>
            <DataBadge mode={dataset.data_mode} tone="light" />
          </div>
          <h3 className="mt-2 font-serif text-xl font-semibold text-[#071426] sm:text-2xl">
            {dataset.institution}
          </h3>
          <p className="mt-0.5 text-sm text-[#4A5866]">{dataset.source_name}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <a
            href={api.downloadUrl(dataset.id, 'csv', activeCity ?? undefined)}
            className="inline-flex min-h-[40px] items-center gap-1.5 rounded-full border border-[#D4D6CD] bg-white px-4 py-1.5 text-xs font-semibold text-[#15222E] transition hover:border-[#174C3C] hover:text-[#174C3C]"
          >
            <Download className="h-3.5 w-3.5" />
            Export CSV
          </a>
          <a
            href={api.downloadUrl(dataset.id, 'json', activeCity ?? undefined)}
            target="_blank"
            rel="noreferrer"
            className="inline-flex min-h-[40px] items-center gap-1.5 rounded-full border border-[#D4D6CD] bg-white px-4 py-1.5 text-xs font-semibold text-[#15222E] transition hover:border-[#174C3C] hover:text-[#174C3C]"
          >
            <Download className="h-3.5 w-3.5" />
            Export JSON
          </a>
          {dataset.supports_live_refresh && onRefresh && (
            <button
              type="button"
              onClick={onRefresh}
              disabled={refreshing}
              className="inline-flex min-h-[40px] items-center gap-1.5 rounded-full bg-[#174C3C] px-4 py-1.5 text-xs font-semibold text-[#F7F5EF] transition hover:bg-[#10382C] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin' : ''}`} />
              {refreshing ? 'Refreshing…' : 'Refresh Live'}
            </button>
          )}
        </div>
      </div>

      <dl className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <dt className="flex items-center gap-1.5 font-mono text-[10.5px] uppercase tracking-[0.14em] text-[#5B6A79]">
            <Calendar className="h-3.5 w-3.5 text-[#6D8F68]" />
            Date Coverage
          </dt>
          <dd className="mt-1.5 font-mono text-xs font-medium text-[#071426] tabular-nums">
            {dataset.time_coverage}
          </dd>
        </div>
        <div>
          <dt className="flex items-center gap-1.5 font-mono text-[10.5px] uppercase tracking-[0.14em] text-[#5B6A79]">
            <Globe2 className="h-3.5 w-3.5 text-[#6D8F68]" />
            Geographic Scope
          </dt>
          <dd className="mt-1.5 text-xs font-medium text-[#15222E]">
            {dataset.geographic_coverage}
          </dd>
        </div>
        <div>
          <dt className="flex items-center gap-1.5 font-mono text-[10.5px] uppercase tracking-[0.14em] text-[#5B6A79]">
            <Database className="h-3.5 w-3.5 text-[#6D8F68]" />
            Resolution &amp; Records
          </dt>
          <dd className="mt-1.5 text-xs font-medium text-[#15222E]">
            {dataset.temporal_resolution} ·{' '}
            <span className="font-mono text-[#174C3C] tabular-nums">
              {dataset.row_count.toLocaleString()}
            </span>{' '}
            rows
          </dd>
        </div>
        <div>
          <dt className="font-mono text-[10.5px] uppercase tracking-[0.14em] text-[#5B6A79]">
            Retrieved (UTC)
          </dt>
          <dd className="mt-1.5 font-mono text-xs font-medium text-[#15222E] tabular-nums">
            {retrievedDate}
          </dd>
        </div>
      </dl>

      <div className="mt-5 grid gap-3 border-t border-[#E2E3DC] pt-4 text-xs sm:grid-cols-2">
        <div>
          <span className="font-semibold text-[#15222E]">Update cadence:</span>{' '}
          <span className="text-[#4A5866]">{dataset.update_frequency}</span>
        </div>
        <div className="truncate">
          <span className="font-semibold text-[#15222E]">Raw SHA-256:</span>{' '}
          <span className="font-mono text-[#5B6A79]" title={dataset.sha256}>
            {dataset.sha256.slice(0, 22)}…
          </span>
        </div>
      </div>

      {dataset.limitations.length > 0 && (
        <div className="mt-4 border-t border-[#E2E3DC] pt-4">
          <div className="font-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[#82511B]">
            Documented Methodological Limitations
          </div>
          <ul className="mt-2 space-y-1.5 text-xs leading-relaxed text-[#4A5866]">
            {dataset.limitations.map((lim, i) => (
              <li key={i} className="flex items-start gap-2">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[#B97A32]" />
                <span>{lim}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-5 flex flex-wrap gap-3 text-xs">
        <a
          href={dataset.reference_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex min-h-[38px] items-center gap-1.5 rounded-full border border-[#174C3C]/25 bg-[#E9F0EC] px-4 py-1.5 font-semibold text-[#174C3C] transition hover:bg-[#174C3C] hover:text-[#F7F5EF]"
        >
          Official Documentation
          <ExternalLink className="h-3 w-3" />
        </a>
        <a
          href={dataset.source_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex min-h-[38px] items-center gap-1.5 rounded-full border border-[#D4D6CD] bg-white px-4 py-1.5 font-semibold text-[#3C4B59] transition hover:border-[#15222E] hover:text-[#071426]"
        >
          Direct Repository Endpoint
          <ExternalLink className="h-3 w-3" />
        </a>
      </div>
    </section>
  );
};
