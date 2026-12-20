import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowUpRight,
  BookOpen,
  GraduationCap,
  HelpCircle,
  Info,
  Telescope,
} from 'lucide-react';
import type { EducationGuide } from '../types/api';

interface EducationPanelProps {
  guide: EducationGuide;
  categoryTitle: string;
}

const GUIDE_SECTIONS: Array<{
  key: keyof Pick<
    EducationGuide,
    | 'what_is_measured'
    | 'why_it_matters'
    | 'what_units_mean'
    | 'how_to_read_graph'
    | 'observed_patterns'
    | 'supported_conclusions'
    | 'data_limitations'
  >;
  num: string;
  label: string;
}> = [
  { key: 'what_is_measured', num: '01', label: 'What is being measured?' },
  { key: 'why_it_matters', num: '02', label: 'Why is this measurement important?' },
  { key: 'what_units_mean', num: '03', label: 'What do the units mean?' },
  { key: 'how_to_read_graph', num: '04', label: 'How should the graph be interpreted?' },
  { key: 'observed_patterns', num: '05', label: 'What patterns can be observed?' },
  { key: 'supported_conclusions', num: '06', label: 'What scientific conclusions can be supported?' },
  { key: 'data_limitations', num: '07', label: 'What are the limitations of the available data?' },
];

export const EducationPanel: React.FC<EducationPanelProps> = ({ guide, categoryTitle }) => {
  const [tab, setTab] = useState<'guide' | 'glossary'>('guide');

  return (
    <section className="editorial-card rounded-2xl p-6 sm:p-8" aria-label={`Scientific guide for ${categoryTitle}`}>
      <div className="flex flex-col justify-between gap-4 border-b border-[#E2E3DC] pb-5 sm:flex-row sm:items-end">
        <div>
          <div className="editorial-kicker flex items-center gap-2">
            <GraduationCap className="h-3.5 w-3.5" />
            Student Scientific Interpretation · Class 11–12
          </div>
          <h2 className="mt-2 font-serif text-2xl font-semibold text-[#071426] sm:text-3xl">
            Understanding {categoryTitle}
          </h2>
        </div>

        {/* Miller's Law: clean binary tab switcher separating Guide vs Glossary */}
        <div className="inline-flex self-start rounded-full border border-[#E2E3DC] bg-[#F7F5EF] p-1">
          <button
            type="button"
            onClick={() => setTab('guide')}
            className={`min-h-[38px] rounded-full px-4 py-1.5 text-xs font-semibold transition ${
              tab === 'guide'
                ? 'bg-[#174C3C] text-[#F7F5EF]'
                : 'text-[#4A5866] hover:text-[#071426]'
            }`}
          >
            7-Part Guide
          </button>
          <button
            type="button"
            onClick={() => setTab('glossary')}
            className={`min-h-[38px] rounded-full px-4 py-1.5 text-xs font-semibold transition ${
              tab === 'glossary'
                ? 'bg-[#174C3C] text-[#F7F5EF]'
                : 'text-[#4A5866] hover:text-[#071426]'
            }`}
          >
            Glossary ({guide.glossary.length})
          </button>
        </div>
      </div>

      {guide.aqi_notice && (
        <div className="mt-5 flex items-start gap-3 rounded-xl border-l-4 border-[#B97A32] bg-[#F8EFE2] p-4 text-sm text-[#5C3A12]">
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-[#965F21]" />
          <p className="leading-relaxed">{guide.aqi_notice}</p>
        </div>
      )}

      {tab === 'guide' ? (
        <div className="mt-6 grid gap-x-8 gap-y-6 md:grid-cols-2">
          {GUIDE_SECTIONS.map((sec) => {
            const isLimitation = sec.key === 'data_limitations';
            return (
              <article
                key={sec.key}
                className={`${
                  isLimitation
                    ? 'rounded-xl border-l-4 border-[#B97A32] bg-[#FAF4EB] p-5 md:col-span-2'
                    : 'border-b border-[#ECECE6] pb-5'
                }`}
              >
                <div className="flex items-baseline gap-2.5">
                  <span
                    className={`font-mono text-[11px] font-semibold ${
                      isLimitation ? 'text-[#965F21]' : 'text-[#174C3C]'
                    }`}
                  >
                    {sec.num}
                  </span>
                  <h3 className="font-serif text-lg font-semibold text-[#071426]">
                    {sec.label}
                  </h3>
                </div>
                <p className="mt-2 text-[14.5px] leading-relaxed text-[#33414E]">
                  {guide[sec.key]}
                </p>
              </article>
            );
          })}
        </div>
      ) : (
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          {guide.glossary.map((item) => (
            <div
              key={item.term}
              className="rounded-xl border border-[#E2E3DC] bg-[#FCFBF7] p-5"
            >
              <div className="flex items-center gap-2 font-serif text-lg font-semibold text-[#174C3C]">
                <BookOpen className="h-4 w-4 shrink-0 text-[#6D8F68]" />
                {item.term}
              </div>
              <p className="mt-2 text-sm leading-relaxed text-[#3C4B59]">{item.definition}</p>
            </div>
          ))}
        </div>
      )}

      {guide.ncert_connections.length > 0 && (
        <div className="mt-7 rounded-xl border border-[#D4DFD5] bg-[#EFF3ED] p-5">
          <div className="flex items-center gap-2 font-mono text-[11px] font-semibold uppercase tracking-[0.14em] text-[#174C3C]">
            <Info className="h-3.5 w-3.5" />
            NCERT Class 11–12 Syllabus Connections
          </div>
          <ul className="mt-3 grid gap-2 text-sm text-[#2B3D32] sm:grid-cols-2">
            {guide.ncert_connections.map((conn) => (
              <li key={conn} className="flex items-start gap-2.5 leading-relaxed">
                <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#174C3C]" />
                <span>{conn}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {guide.follow_up_questions.length > 0 && (
        <div className="mt-7 border-t border-[#E2E3DC] pt-6">
          <div className="flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-[0.14em] text-[#5B6A79]">
            <HelpCircle className="h-3.5 w-3.5 text-[#174C3C]" />
            Investigate Further in EXPLORA
          </div>
          <div className="mt-3 flex flex-wrap gap-2.5">
            {guide.follow_up_questions.map((q) => (
              <Link
                key={q}
                to={`/explora?q=${encodeURIComponent(q)}`}
                className="inline-flex min-h-[40px] items-center gap-2 rounded-full border border-[#102A43]/20 bg-[#FCFBF7] px-4 py-1.5 text-xs font-semibold text-[#102A43] transition hover:border-[#071426] hover:bg-[#071426] hover:text-[#F7F5EF]"
              >
                <Telescope className="h-3.5 w-3.5" />
                <span>{q}</span>
                <ArrowUpRight className="h-3.5 w-3.5 opacity-60" />
              </Link>
            ))}
          </div>
        </div>
      )}
    </section>
  );
};
