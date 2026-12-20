import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Database, Layers, Search, Telescope, X } from 'lucide-react';
import { api } from '../api/client';
import type { SearchResultItem } from '../types/api';

interface SearchBarProps {
  placeholder?: string;
  autoFocus?: boolean;
  size?: 'lg' | 'md';
  tone?: 'light' | 'dark';
}

export const SearchBar: React.FC<SearchBarProps> = ({
  placeholder = 'Search datasets, units, or scientific topics…',
  autoFocus = false,
  size = 'lg',
  tone = 'light',
}) => {
  const isDark = tone === 'dark';
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  useEffect(() => {
    if (!open && !query.trim()) return;
    const handle = window.setTimeout(async () => {
      setLoading(true);
      setError(null);
      try {
        const res = await api.search(query.trim());
        setResults(res.results);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Search unavailable');
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 180);
    return () => window.clearTimeout(handle);
  }, [query, open]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) {
      navigate('/explorer');
      return;
    }
    if (
      results.length > 0 &&
      results[0].type !== 'investigation' &&
      trimmed.split(/\s+/).length <= 2
    ) {
      setOpen(false);
      navigate(results[0].target_route);
    } else {
      setOpen(false);
      navigate(`/explora?q=${encodeURIComponent(trimmed)}`);
    }
  };

  const handleSelect = (item: SearchResultItem) => {
    setOpen(false);
    setQuery('');
    navigate(item.target_route);
  };

  const renderIcon = (type: SearchResultItem['type']) => {
    if (type === 'category')
      return <Layers className={`h-4 w-4 ${isDark ? 'text-[#9BC0CE]' : 'text-[#174C3C]'}`} />;
    if (type === 'dataset')
      return <Database className={`h-4 w-4 ${isDark ? 'text-[#88B884]' : 'text-[#24537A]'}`} />;
    return <Telescope className={`h-4 w-4 ${isDark ? 'text-[#E2AC55]' : 'text-[#965F21]'}`} />;
  };

  return (
    <div ref={wrapperRef} className="relative w-full">
      <form onSubmit={handleSubmit} role="search">
        <div
          className={`flex items-center gap-2 rounded-full border transition ${
            isDark
              ? 'border-[#2E5475] bg-[#0B1D34] focus-within:border-[#9BC0CE]'
              : 'border-[#CFD2C7] bg-white shadow-editorial focus-within:border-[#174C3C]'
          } ${size === 'lg' ? 'py-1.5 pl-5 pr-1.5' : 'py-1 pl-4 pr-1'}`}
        >
          <Search
            className={`${size === 'lg' ? 'h-[18px] w-[18px]' : 'h-4 w-4'} shrink-0 ${
              isDark ? 'text-[#9BC0CE]' : 'text-[#5B6A79]'
            }`}
          />
          <input
            type="text"
            value={query}
            autoFocus={autoFocus}
            onFocus={() => setOpen(true)}
            onChange={(e) => {
              setQuery(e.target.value);
              setOpen(true);
            }}
            placeholder={placeholder}
            aria-label="Search scientific topics and datasets"
            className={`w-full min-h-[38px] bg-transparent focus:outline-none ${
              isDark
                ? 'text-[#F7F5EF] placeholder-[#8FA5BA]'
                : 'text-[#15222E] placeholder-[#6B7987]'
            } ${size === 'lg' ? 'text-sm sm:text-[15px]' : 'text-sm'}`}
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery('')}
              aria-label="Clear search"
              className={`rounded-full p-1.5 transition ${
                isDark
                  ? 'text-[#9FB3C6] hover:bg-[#173756] hover:text-white'
                  : 'text-[#5B6A79] hover:bg-[#F0EFE9] hover:text-[#071426]'
              }`}
            >
              <X className="h-4 w-4" />
            </button>
          )}
          <button
            type="submit"
            className={`inline-flex min-h-[40px] shrink-0 items-center gap-1.5 rounded-full px-5 py-2 text-xs font-semibold transition sm:text-sm ${
              isDark
                ? 'bg-[#F7F5EF] text-[#071426] hover:bg-white'
                : 'bg-[#174C3C] text-[#F7F5EF] hover:bg-[#10382C]'
            }`}
          >
            Search
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </form>

      {open && (
        <div
          className={`absolute left-0 right-0 top-[calc(100%+8px)] z-40 max-h-96 overflow-y-auto rounded-2xl border p-2 shadow-2xl ${
            isDark
              ? 'border-[#254666] bg-[#0B1D34] text-[#F1F5F9]'
              : 'border-[#D8D9D0] bg-white text-[#15222E]'
          }`}
        >
          {loading && (
            <div className={`px-4 py-3 font-mono text-xs ${isDark ? 'text-[#9FB3C6]' : 'text-[#5B6A79]'}`}>
              Searching verified catalog…
            </div>
          )}
          {!loading && error && (
            <div className="px-4 py-3 text-xs text-[#C75E47]">Search error: {error}</div>
          )}
          {!loading && !error && results.length === 0 && (
            <div className={`px-4 py-4 text-sm ${isDark ? 'text-[#CBD5E1]' : 'text-[#4A5866]'}`}>
              No direct catalog match for &ldquo;{query}&rdquo;. Press Enter to investigate with{' '}
              <span className={`font-semibold ${isDark ? 'text-[#F7F5EF]' : 'text-[#174C3C]'}`}>
                EXPLORA
              </span>
              .
            </div>
          )}
          {!loading &&
            !error &&
            results.map((item) => (
              <button
                key={`${item.type}-${item.id}`}
                type="button"
                onClick={() => handleSelect(item)}
                className={`flex w-full items-start gap-3 rounded-xl px-3.5 py-2.5 text-left transition ${
                  isDark ? 'hover:bg-[#102A43]' : 'hover:bg-[#F3F4EE]'
                }`}
              >
                <span
                  className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border ${
                    isDark
                      ? 'border-[#254666] bg-[#102A43]'
                      : 'border-[#E2E3DC] bg-[#F7F5EF]'
                  }`}
                >
                  {renderIcon(item.type)}
                </span>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="truncate text-sm font-semibold">{item.title}</span>
                    {item.units && (
                      <span
                        className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] ${
                          isDark
                            ? 'bg-[#173756] text-[#9BC0CE]'
                            : 'bg-[#E9F0EC] text-[#174C3C]'
                        }`}
                      >
                        {item.units}
                      </span>
                    )}
                  </div>
                  <p className={`truncate text-xs ${isDark ? 'text-[#9FB3C6]' : 'text-[#5B6A79]'}`}>
                    {item.subtitle}
                  </p>
                </div>
                <span
                  className={`mt-1 shrink-0 font-mono text-[10px] uppercase tracking-[0.12em] ${
                    isDark ? 'text-[#7D99B3]' : 'text-[#6B7987]'
                  }`}
                >
                  {item.type}
                </span>
              </button>
            ))}

          {!loading && query.trim().length > 2 && (
            <button
              type="button"
              onClick={() => {
                setOpen(false);
                navigate(`/explora?q=${encodeURIComponent(query.trim())}`);
              }}
              className={`mt-1 flex min-h-[42px] w-full items-center justify-between rounded-xl px-4 py-2.5 text-left text-xs font-semibold transition ${
                isDark
                  ? 'bg-[#173756] text-[#F7F5EF] hover:bg-[#1F4970]'
                  : 'bg-[#071426] text-[#F7F5EF] hover:bg-[#102A43]'
              }`}
            >
              <span className="flex items-center gap-2">
                <Telescope className="h-4 w-4" />
                Investigate &ldquo;{query.trim()}&rdquo; in EXPLORA
              </span>
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      )}
    </div>
  );
};
