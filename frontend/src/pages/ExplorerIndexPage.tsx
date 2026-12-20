import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Filter, Telescope } from 'lucide-react';
import { api } from '../api/client';
import { CATEGORY_ORDER } from '../data/categories';
import type { CategorySummary } from '../types/api';
import { CategoryCard } from '../components/CategoryCard';
import { ErrorState, LoadingState } from '../components/LoadingState';
import { SearchBar } from '../components/SearchBar';

export const ExplorerIndexPage: React.FC = () => {
  const [categories, setCategories] = useState<CategorySummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filterText, setFilterText] = useState('');

  const load = () => {
    setLoading(true);
    setError(null);
    api
      .categories()
      .then((res) => setCategories(res))
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load categories'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const ordered = CATEGORY_ORDER.map((id) => categories.find((c) => c.id === id)).filter(
    (c): c is CategorySummary => Boolean(c)
  );
  const filtered = ordered.filter((c) => {
    if (!filterText.trim()) return true;
    const q = filterText.toLowerCase();
    return (
      c.title.toLowerCase().includes(q) ||
      c.tagline.toLowerCase().includes(q) ||
      c.description.toLowerCase().includes(q) ||
      c.primary_units.toLowerCase().includes(q) ||
      c.institutions.some((i) => i.toLowerCase().includes(q))
    );
  });

  const totalDatasets = categories.reduce((acc, c) => acc + c.dataset_count, 0);
  const isFiltered = Boolean(filterText.trim());

  const getVariant = (id: string, idx: number): 'featured' | 'image' | 'diagram' => {
    if (!isFiltered && idx === 0 && id === 'temperature') return 'featured';
    if (id === 'humidity' || id === 'solar' || id === 'other') return 'diagram';
    return 'image';
  };

  return (
    <div className="bg-[#F7F5EF]">
      <div className="mx-auto max-w-editorial px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
        {/* Editorial Header */}
        <div className="flex flex-col justify-between gap-8 border-b border-[#E2E3DC] pb-10 lg:flex-row lg:items-end">
          <div className="max-w-2xl">
            <div className="editorial-kicker">ENVICOTE · Scientific Research Archive</div>
            <h1 className="mt-2 font-serif text-4xl font-medium text-[#071426] sm:text-5xl">
              Data Explorer
            </h1>
            <p className="mt-3 text-[15px] leading-relaxed text-[#4A5866] sm:text-base">
              Browse {categories.length || 8} environmental and solar categories backed by{' '}
              {totalDatasets || 18} verified public datasets. Every record includes interactive
              visualizations, measurement units, date filters, limitations, and student-friendly
              interpretation.
            </p>
          </div>

          <div className="w-full max-w-md">
            <SearchBar size="md" placeholder="Search any dataset, unit, or question…" />
          </div>
        </div>

        {/* Clean Filter Bar */}
        <div className="mt-7 flex flex-wrap items-center justify-between gap-4">
          <div className="relative w-full max-w-sm">
            <Filter className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[#5B6A79]" />
            <input
              type="text"
              value={filterText}
              onChange={(e) => setFilterText(e.target.value)}
              placeholder="Filter categories (e.g. NASA, ppm, monsoon)…"
              aria-label="Filter scientific categories"
              className="min-h-[42px] w-full rounded-full border border-[#D4D6CD] bg-white py-2 pl-10 pr-4 text-sm text-[#15222E] placeholder-[#6B7987] focus:border-[#174C3C] focus:outline-none"
            />
          </div>

          <Link
            to="/sources"
            className="inline-flex min-h-[40px] items-center gap-1.5 font-mono text-[11px] font-medium uppercase tracking-[0.12em] text-[#174C3C] hover:underline"
          >
            Raw repository URLs &amp; SHA-256 registry
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>

        {/* Catalog Grid */}
        <div className="mt-9">
          {loading && <LoadingState message="Loading scientific categories and dataset counts…" />}
          {!loading && error && <ErrorState message={error} onRetry={load} />}
          {!loading && !error && filtered.length > 0 && (
            <div className={`grid gap-6 ${isFiltered ? 'sm:grid-cols-2 lg:grid-cols-3' : 'lg:grid-cols-12'}`}>
              {filtered.map((cat, idx) => {
                let colSpan = '';
                if (!isFiltered) {
                  if (idx === 0) colSpan = 'lg:col-span-7';
                  else if (idx === 1) colSpan = 'lg:col-span-5';
                  else colSpan = 'lg:col-span-4';
                }
                return (
                  <CategoryCard
                    key={cat.id}
                    categoryId={cat.id}
                    category={cat}
                    variant={getVariant(cat.id, idx)}
                    className={colSpan}
                  />
                );
              })}
            </div>
          )}

          {!loading && !error && filtered.length === 0 && (
            <div className="editorial-card mt-4 rounded-2xl p-10 text-center text-sm text-[#4A5866]">
              No categories matched &ldquo;{filterText}&rdquo;.{' '}
              <button
                type="button"
                onClick={() => setFilterText('')}
                className="font-semibold text-[#174C3C] underline hover:text-[#10382C]"
              >
                Clear filter
              </button>
            </div>
          )}
        </div>

        {/* Observatory Bridge Band */}
        <div className="observatory-panel mt-16 overflow-hidden rounded-2xl p-7 sm:p-10">
          <div className="flex flex-col items-start justify-between gap-6 md:flex-row md:items-center">
            <div className="max-w-xl">
              <div className="observatory-kicker inline-flex items-center gap-2">
                <Telescope className="h-3.5 w-3.5 text-[#D89B4E]" />
                Cross-Dataset Investigation
              </div>
              <h2 className="mt-2 font-serif text-2xl font-medium text-[#F7F5EF] sm:text-3xl">
                Want to compare variables or test a scientific claim?
              </h2>
              <p className="mt-2 text-sm leading-relaxed text-[#B8CAD9]">
                Ask EXPLORA to align CO₂ with temperature, test the solar hypothesis, or compare
                monsoon rainfall and air quality across Indian cities.
              </p>
            </div>
            <Link to="/explora" className="btn-ivory shrink-0">
              Open EXPLORA
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
