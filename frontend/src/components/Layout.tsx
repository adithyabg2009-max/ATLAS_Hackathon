import React, { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { ExternalLink, ShieldCheck } from 'lucide-react';
import { Navbar } from './Navbar';
import { BrandLogo } from './BrandLogo';

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { pathname } = useLocation();
  const isObservatoryPage = pathname.startsWith('/explora');

  // Scroll to top when switching top-level pages (preserve hash/query behavior)
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'auto' });
  }, [pathname]);

  return (
    <div
      className={`flex min-h-screen flex-col transition-colors duration-300 ${
        isObservatoryPage ? 'bg-[#071426] text-[#F1F5F9]' : 'bg-[#F7F5EF] text-[#15222E]'
      }`}
    >
      <Navbar />
      <main className="flex-1">{children}</main>

      <footer className="border-t border-[#162C44] bg-[#071426] text-[#D7E2EC]">
        <div className="mx-auto max-w-editorial px-4 py-14 sm:px-6 lg:px-8">
          <div className="grid gap-10 md:grid-cols-12">
            <div className="md:col-span-5">
              <BrandLogo tone="light" />
              <p className="mt-4 max-w-sm text-sm leading-relaxed text-[#9FB3C6]">
                Understand Earth. Explore Beyond. An editorial environmental observatory built for
                curious learners and Class 11–12 science students to investigate authentic public
                observations with scientific clarity.
              </p>
              <div className="mt-5 font-mono text-[11px] uppercase tracking-[0.14em] text-[#7D99B3]">
                Environment in Context · Open Scientific Education
              </div>
            </div>

            <div className="md:col-span-3">
              <h4 className="font-mono text-[11px] font-medium uppercase tracking-[0.16em] text-[#9BC0CE]">
                Explore
              </h4>
              <ul className="mt-4 space-y-2.5 text-sm text-[#C8D6E3]">
                <li>
                  <Link to="/" className="transition hover:text-white">
                    Home
                  </Link>
                </li>
                <li>
                  <Link to="/explorer" className="transition hover:text-white">
                    Data Explorer
                  </Link>
                </li>
                <li>
                  <Link to="/explora" className="transition hover:text-white">
                    EXPLORA Observatory
                  </Link>
                </li>
                <li>
                  <Link to="/sources" className="transition hover:text-white">
                    Data Sources &amp; Checksums
                  </Link>
                </li>
                <li>
                  <Link to="/about" className="transition hover:text-white">
                    About &amp; Methodology
                  </Link>
                </li>
              </ul>
            </div>

            <div className="md:col-span-4">
              <h4 className="font-mono text-[11px] font-medium uppercase tracking-[0.16em] text-[#9BC0CE]">
                Primary Scientific Repositories
              </h4>
              <ul className="mt-4 space-y-2 text-sm text-[#C8D6E3]">
                {[
                  ['NOAA NCEI & Global Monitoring Lab', 'https://www.ncei.noaa.gov/'],
                  ['NASA LaRC POWER Project', 'https://power.larc.nasa.gov/'],
                  ['Copernicus Atmosphere (CAMS)', 'https://atmosphere.copernicus.eu/'],
                  ['WDC-SILSO, Royal Observatory of Belgium', 'https://www.sidc.be/SILSO/'],
                  ['NSIDC Sea Ice Index', 'https://nsidc.org/data/g02135'],
                ].map(([name, url]) => (
                  <li key={name}>
                    <a
                      href={url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 transition hover:text-white"
                    >
                      <span>{name}</span>
                      <ExternalLink className="h-3 w-3 opacity-60" />
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="mt-12 flex flex-col items-start justify-between gap-4 border-t border-[#162C44] pt-6 text-xs text-[#8FA5BA] sm:flex-row sm:items-center">
            <div className="inline-flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 shrink-0 text-[#88B884]" />
              <span>
                Zero fabricated measurements. Historical, cached reanalysis, and live-refreshed
                records are explicitly labelled.
              </span>
            </div>
            <span className="font-mono text-[11px] text-[#7D99B3]">
              ENVICOTE · Scientific Editorial &amp; Observatory
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
};
