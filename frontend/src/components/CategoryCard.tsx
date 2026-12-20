import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight } from 'lucide-react';
import { getCategoryVisual } from '../data/categories';
import type { CategorySummary } from '../types/api';
import { ScientificMotif } from './ScientificMotif';

interface CategoryCardProps {
  category?: CategorySummary;
  categoryId: string;
  variant?: 'featured' | 'image' | 'compact' | 'diagram';
  className?: string;
}

export const CategoryCard: React.FC<CategoryCardProps> = ({
  category,
  categoryId,
  variant = 'image',
  className = '',
}) => {
  const vis = getCategoryVisual(categoryId);
  const Icon = vis.icon;
  const motifKind: 'humidity' | 'solar' | 'other' | null =
    categoryId === 'humidity' || categoryId === 'solar' || categoryId === 'other'
      ? categoryId
      : null;

  const isSolar = categoryId === 'solar';
  const isOther = categoryId === 'other';
  const isDarkSurface = isSolar || isOther;

  /* 1. Large Featured Editorial Image Card (Homepage hero-level lead category) */
  if (variant === 'featured' && vis.image) {
    return (
      <Link
        to={`/explorer/${categoryId}`}
        className={`group relative flex min-h-[340px] flex-col justify-end overflow-hidden rounded-2xl border border-[#E2E3DC] bg-[#071426] p-7 transition-all duration-300 hover:border-[#6D8F68] hover:shadow-editorialHover focus:outline-none focus-visible:ring-2 focus-visible:ring-[#174C3C] sm:p-8 ${className}`}
      >
        <img
          src={vis.image}
          alt={vis.imageAlt}
          className="absolute inset-0 h-full w-full object-cover transition-transform duration-700 ease-out group-hover:scale-[1.03]"
        />
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(180deg, rgba(7,20,38,0.16) 0%, rgba(7,20,38,0.52) 48%, rgba(7,20,38,0.92) 100%)',
          }}
        />

        <div className="relative flex flex-col justify-between gap-4">
          <div className="flex items-center justify-between gap-3">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-[#F7F5EF]/25 bg-[#071426]/65 px-3 py-1 font-mono text-[10.5px] uppercase tracking-[0.14em] text-[#F7F5EF] backdrop-blur-sm">
              <Icon className="h-3.5 w-3.5 text-[#E8B86D]" />
              {vis.coordinatesLabel}
            </span>
            <span className="font-mono text-[11px] text-[#DCE6EE]">
              {category?.latest_coverage ?? vis.coverageHint}
            </span>
          </div>

          <div>
            <h3 className="font-serif text-3xl font-semibold leading-tight text-[#F7F5EF] sm:text-[2.1rem]">
              {vis.title}
            </h3>
            <p className="mt-2 max-w-xl text-sm leading-relaxed text-[#E3EAF0] sm:text-[15px]">
              {category?.tagline ?? vis.tagline}
            </p>
            <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-[#F7F5EF]/20 pt-4">
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1 font-mono text-[11px] text-[#D7E2EC]">
                <span>{category?.primary_units ?? vis.unitsHint}</span>
                <span className="opacity-45">·</span>
                <span>{vis.sourceHint}</span>
                {category && (
                  <>
                    <span className="opacity-45">·</span>
                    <span>
                      {category.dataset_count} dataset{category.dataset_count === 1 ? '' : 's'}
                    </span>
                  </>
                )}
              </div>
              <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#F7F5EF] transition group-hover:translate-x-0.5">
                Explore records
                <ArrowUpRight className="h-4 w-4 transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
              </span>
            </div>
          </div>
        </div>
      </Link>
    );
  }

  /* 2. Standard Editorial Image Card or Scientific Diagram Card */
  if (variant === 'image' || variant === 'diagram') {
    return (
      <Link
        to={`/explorer/${categoryId}`}
        className={`group flex flex-col overflow-hidden rounded-2xl border transition-all duration-300 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#174C3C] ${
          isDarkSurface
            ? 'border-[#1B3854] bg-[#071426] text-[#F7F5EF] hover:border-[#6EB8B0] hover:shadow-observatory'
            : 'border-[#E2E3DC] bg-white text-[#15222E] hover:border-[#6D8F68] hover:shadow-editorialHover'
        } ${className}`}
      >
        <div className="relative aspect-[16/10] w-full overflow-hidden bg-[#0B1D34]">
          {vis.image ? (
            <img
              src={vis.image}
              alt={vis.imageAlt}
              loading="lazy"
              className="h-full w-full object-cover transition-transform duration-700 ease-out group-hover:scale-[1.04]"
            />
          ) : motifKind ? (
            <ScientificMotif
              kind={motifKind}
              className="transition-transform duration-700 ease-out group-hover:scale-[1.02]"
            />
          ) : null}

          <span
            className={`absolute left-3.5 top-3.5 inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 font-mono text-[10px] font-medium uppercase tracking-[0.12em] backdrop-blur-sm ${
              isDarkSurface
                ? 'border border-[#F7F5EF]/20 bg-[#071426]/80 text-[#E7EEF3]'
                : 'border border-white/40 bg-[#FCFBF7]/92 text-[#15222E]'
            }`}
          >
            {vis.sourceHint}
          </span>
        </div>

        <div className="flex flex-1 flex-col justify-between p-5">
          <div>
            <div className="flex items-start justify-between gap-3">
              <h3
                className={`font-serif text-[22px] font-semibold leading-snug ${
                  isDarkSurface
                    ? 'text-[#F7F5EF]'
                    : 'text-[#071426] group-hover:text-[#174C3C] transition-colors'
                }`}
              >
                {vis.title}
              </h3>
              <span
                className={`mt-0.5 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full border transition ${
                  isDarkSurface
                    ? 'border-[#2B4E6E] bg-[#102A43] text-[#C8D6E3] group-hover:border-[#9BC0CE] group-hover:text-white'
                    : 'border-[#E2E3DC] bg-[#F7F5EF] text-[#174C3C] group-hover:border-[#174C3C] group-hover:bg-[#174C3C] group-hover:text-[#F7F5EF]'
                }`}
              >
                <ArrowUpRight className="h-4 w-4" />
              </span>
            </div>

            <p
              className={`mt-2 text-sm leading-relaxed ${
                isDarkSurface ? 'text-[#B8CAD9]' : 'text-[#4A5866]'
              }`}
            >
              {category?.tagline ?? vis.tagline}
            </p>
          </div>

          <div
            className={`mt-5 flex flex-wrap items-center justify-between gap-2 border-t pt-3.5 font-mono text-[11px] ${
              isDarkSurface
                ? 'border-[#1B3854] text-[#9BC0CE]'
                : 'border-[#E7E8E3] text-[#5B6A79]'
            }`}
          >
            <span className={isDarkSurface ? 'text-[#E2AC55]' : 'text-[#174C3C] font-medium'}>
              {category?.primary_units ?? vis.unitsHint}
            </span>
            <span>
              {category
                ? `${category.dataset_count} dataset${category.dataset_count === 1 ? '' : 's'}`
                : vis.coverageHint}
            </span>
          </div>
        </div>
      </Link>
    );
  }

  /* 3. Clean Typographic Measurement Card (no photo — breaks visual monotony) */
  return (
    <Link
      to={`/explorer/${categoryId}`}
      className={`group flex flex-col justify-between rounded-2xl border p-6 transition-all duration-300 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#174C3C] ${
        isSolar
          ? 'border-[#1B3854] bg-[#071426] text-[#F7F5EF] hover:border-[#E2AC55] hover:shadow-observatory'
          : 'border-[#E2E3DC] bg-[#FCFBF7] text-[#15222E] hover:border-[#174C3C] hover:bg-white hover:shadow-editorialHover'
      } ${className}`}
    >
      <div>
        <div className="flex items-start justify-between gap-3">
          <span
            className={`inline-flex h-10 w-10 items-center justify-center rounded-xl border ${
              isSolar
                ? 'border-[#E2AC55]/30 bg-[#102A43] text-[#E2AC55]'
                : vis.iconTintClass
            }`}
          >
            <Icon className="h-5 w-5" />
          </span>
          <span
            className={`font-mono text-[10px] uppercase tracking-[0.14em] ${
              isSolar ? 'text-[#9BC0CE]' : 'text-[#5B6A79]'
            }`}
          >
            {vis.sourceHint}
          </span>
        </div>

        <h3
          className={`mt-5 font-serif text-2xl font-semibold leading-tight ${
            isSolar ? 'text-[#F7F5EF]' : 'text-[#071426] group-hover:text-[#174C3C] transition-colors'
          }`}
        >
          {vis.title}
        </h3>
        <p
          className={`mt-2 text-sm leading-relaxed ${
            isSolar ? 'text-[#B8CAD9]' : 'text-[#4A5866]'
          }`}
        >
          {category?.tagline ?? vis.tagline}
        </p>
      </div>

      <div
        className={`mt-6 flex items-center justify-between gap-2 border-t pt-4 ${
          isSolar ? 'border-[#1B3854]' : 'border-[#E2E3DC]'
        }`}
      >
        <div className="flex flex-col">
          <span
            className={`font-mono text-[11px] font-medium ${
              isSolar ? 'text-[#E2AC55]' : 'text-[#174C3C]'
            }`}
          >
            {category?.primary_units ?? vis.unitsHint}
          </span>
          <span className={`font-mono text-[10px] ${isSolar ? 'text-[#8FA5BA]' : 'text-[#5B6A79]'}`}>
            {category?.latest_coverage ?? vis.coverageHint}
          </span>
        </div>
        <span
          className={`inline-flex items-center gap-1 text-xs font-semibold transition group-hover:translate-x-0.5 ${
            isSolar ? 'text-[#F7F5EF]' : 'text-[#174C3C]'
          }`}
        >
          Open
          <ArrowUpRight className="h-3.5 w-3.5" />
        </span>
      </div>
    </Link>
  );
};
