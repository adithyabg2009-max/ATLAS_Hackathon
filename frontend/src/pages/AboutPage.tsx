import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Cpu,
  Database,
  GraduationCap,
  Layers,
  ShieldCheck,
  Telescope,
} from 'lucide-react';

export const AboutPage: React.FC = () => (
  <div className="bg-[#F7F5EF]">
    <div className="mx-auto max-w-editorial px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
      <header className="max-w-3xl border-b border-[#E2E3DC] pb-10">
        <div className="editorial-kicker">About ENVICOTE</div>
        <h1 className="mt-2 font-serif text-4xl font-medium text-[#071426] sm:text-5xl lg:text-[3.5rem] lg:leading-[1.08]">
          Environment in Context
        </h1>
        <p className="mt-4 text-base leading-[1.75] text-[#3C4B59] sm:text-lg">
          ENVICOTE is an educational scientific observatory built primarily for Indian Class 11 and
          Class 12 science students. Its purpose is to turn reputable public Earth-science records
          from NASA, NOAA, Copernicus, WDC-SILSO, and NSIDC into interactive research experiences
          that teach <strong className="font-semibold text-[#071426]">how to read evidence</strong>{' '}
          — not just memorize answers.
        </p>
      </header>

      {/* Blended Dual Experience Cards */}
      <section className="mt-10 grid gap-6 md:grid-cols-2">
        <div className="editorial-card flex flex-col justify-between rounded-2xl p-7 sm:p-8">
          <div>
            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-[#174C3C]/20 bg-[#E9F0EC] text-[#174C3C]">
              <Layers className="h-5 w-5" />
            </div>
            <div className="editorial-kicker mt-5">01 · Editorial Archive</div>
            <h2 className="mt-1.5 font-serif text-3xl font-medium text-[#071426]">
              Data Explorer
            </h2>
            <p className="mt-3 text-[15px] leading-relaxed text-[#4A5866]">
              A structured research interface spanning eight categories. Inspect real observations,
              switch cities and time ranges, toggle chart styles and trendlines, export CSV/JSON
              copies, and read a 7-part Class 12 learning guide tied directly to the computed data.
            </p>
          </div>
          <Link
            to="/explorer"
            className="mt-6 inline-flex min-h-[40px] items-center gap-1.5 text-sm font-semibold text-[#174C3C] hover:text-[#10382C]"
          >
            Visit Data Explorer
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="observatory-panel flex flex-col justify-between rounded-2xl p-7 sm:p-8">
          <div>
            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-[#2C5173] bg-[#102A43] text-[#D89B4E]">
              <Telescope className="h-5 w-5" />
            </div>
            <div className="observatory-kicker mt-5">02 · Scientific Observatory</div>
            <h2 className="mt-1.5 font-serif text-3xl font-medium text-[#F7F5EF]">EXPLORA</h2>
            <p className="mt-3 text-[15px] leading-relaxed text-[#C2D1DF]">
              An evidence-grounded investigation workbench. Ask questions like &ldquo;Is there a
              relationship between temperature and CO₂?&rdquo; or &ldquo;Can solar activity explain
              recent warming?&rdquo; EXPLORA aligns real datasets, computes statistics, plots
              evidence, and separates facts from hypotheses.
            </p>
          </div>
          <Link
            to="/explora"
            className="mt-6 inline-flex min-h-[40px] items-center gap-1.5 text-sm font-semibold text-[#F7F5EF] hover:text-[#9BC0CE]"
          >
            Enter EXPLORA
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      {/* Core Principles */}
      <section className="mt-12 grid gap-6 md:grid-cols-3">
        {[
          {
            icon: ShieldCheck,
            title: 'Scientific Integrity',
            body: 'Every observation is sourced directly from official public archives with SHA-256 checksums, retrieval timestamps, explicit units, and documented limitations. Missing data is never fabricated or masked as zero.',
          },
          {
            icon: GraduationCap,
            title: 'Class 12 Pedagogy',
            body: 'Connects environmental measurements directly to NCERT Physics, Chemistry, Biology, and Geography: specific heat capacity, IR molecular vibrations, ppm vs ppb, vapour pressure, thermal expansion, and Archimedes’ principle.',
          },
          {
            icon: Cpu,
            title: 'Transparent Computation',
            body: 'Optional Gemini or OpenAI phrasing runs strictly on the FastAPI backend with zero browser-exposed keys. By default, EXPLORA uses a deterministic statistical explainer grounded solely in computed dataset values.',
          },
        ].map(({ icon: Icon, title, body }) => (
          <div key={title} className="border-t border-[#15222E]/20 pt-5">
            <Icon className="h-5 w-5 text-[#174C3C]" />
            <h3 className="mt-3 font-serif text-xl font-semibold text-[#071426]">{title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#4A5866]">{body}</p>
          </div>
        ))}
      </section>

      {/* Architecture & Limitations */}
      <section className="mt-12 grid gap-6 md:grid-cols-2">
        <div className="editorial-paper rounded-2xl p-7">
          <div className="editorial-kicker flex items-center gap-2">
            <Database className="h-3.5 w-3.5" />
            Platform Architecture
          </div>
          <ul className="mt-5 space-y-3 text-sm leading-relaxed text-[#3C4B59]">
            <li>
              <strong className="font-semibold text-[#071426]">Frontend:</strong> React 18,
              TypeScript, Tailwind CSS, Plotly.js scientific charts, React Router
            </li>
            <li>
              <strong className="font-semibold text-[#071426]">Backend:</strong> Python 3.12,
              FastAPI, Uvicorn, Pydantic v2, HTTPX
            </li>
            <li>
              <strong className="font-semibold text-[#071426]">Analytics:</strong> Pandas &amp;
              NumPy (OLS linear regression, Pearson r/R², solar cycle peaks, variability, monthly
              climatology)
            </li>
            <li>
              <strong className="font-semibold text-[#071426]">Data Formats:</strong> Unmodified
              original raw downloads plus normalized CSV/JSON export endpoints
            </li>
          </ul>
        </div>

        <div className="rounded-2xl border-l-4 border-[#B97A32] bg-[#FAF4EB] p-7">
          <div className="font-mono text-[10.5px] font-semibold uppercase tracking-[0.16em] text-[#82511B]">
            Methodological Boundaries
          </div>
          <h3 className="mt-2 font-serif text-2xl font-medium text-[#3B260E]">Known Limitations</h3>
          <ul className="mt-4 space-y-2.5 text-sm leading-relaxed text-[#52391C]">
            <li className="flex items-start gap-2.5">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#B97A32]" />
              <span>
                NASA POWER rainfall/humidity and Copernicus CAMS air-quality records are gridded
                atmospheric reanalyses (~40–50 km cells), not single rooftop weather stations.
              </span>
            </li>
            <li className="flex items-start gap-2.5">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#B97A32]" />
              <span>
                US AQI breakpoints differ slightly from India&rsquo;s CPCB National AQI scale; AQI
                is shown strictly as a dimensionless index alongside PM2.5 in µg/m³.
              </span>
            </li>
            <li className="flex items-start gap-2.5">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#B97A32]" />
              <span>
                Statistical correlations inside EXPLORA demonstrate co-movement, not proof of
                causation without physical mechanisms and confounding checks.
              </span>
            </li>
            <li className="flex items-start gap-2.5">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#B97A32]" />
              <span>
                Questions outside the 18 verified datasets return an honest missing-data notice
                rather than fabricated numbers.
              </span>
            </li>
          </ul>
        </div>
      </section>
    </div>
  </div>
);
