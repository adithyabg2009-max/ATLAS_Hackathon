import React, { useState } from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import { Menu, Telescope, X } from 'lucide-react';
import { BrandLogo } from './BrandLogo';

const NAV_LINKS = [
  { label: 'Home', to: '/' },
  { label: 'Data Explorer', to: '/explorer' },
  { label: 'EXPLORA', to: '/explora', accent: true },
  { label: 'About', to: '/about' },
  { label: 'Data Sources', to: '/sources' },
];

export const Navbar: React.FC = () => {
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  const isObservatoryPage = pathname.startsWith('/explora');

  return (
    <header
      className={`sticky top-0 z-50 border-b transition-colors duration-300 backdrop-blur-md ${
        isObservatoryPage
          ? 'border-[#1C3854] bg-[#071426]/92 text-[#F7F5EF]'
          : 'border-[#E2E3DC] bg-[#F7F5EF]/92 text-[#15222E]'
      }`}
    >
      <div className="mx-auto flex max-w-editorial items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <Link
          to="/"
          onClick={() => setOpen(false)}
          className="rounded-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-[#174C3C]"
          aria-label="ENVICOTE Home"
        >
          <BrandLogo tone={isObservatoryPage ? 'light' : 'dark'} />
        </Link>

        {/* Desktop navigation — Hick's Law: 5 crisp, single-line destinations */}
        <nav className="hidden items-center gap-1 md:flex" aria-label="Primary navigation">
          {NAV_LINKS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) => {
                if (item.accent) {
                  if (isObservatoryPage) {
                    return 'ml-3 inline-flex min-h-[40px] items-center gap-2 rounded-full border border-[#F7F5EF]/45 bg-[#102A43] px-4 py-1.5 text-sm font-semibold text-[#F7F5EF] transition hover:bg-[#173756]';
                  }
                  return `ml-3 inline-flex min-h-[40px] items-center gap-2 rounded-full px-4 py-1.5 text-sm font-semibold transition ${
                    isActive
                      ? 'bg-[#071426] text-[#F7F5EF]'
                      : 'bg-[#071426] text-[#F7F5EF] hover:bg-[#102A43]'
                  }`;
                }
                if (isObservatoryPage) {
                  return `inline-flex min-h-[40px] items-center rounded-full px-3.5 py-1.5 text-sm font-medium transition ${
                    isActive
                      ? 'bg-[#102A43] text-[#F7F5EF]'
                      : 'text-[#C2D1DF] hover:bg-[#102A43]/60 hover:text-white'
                  }`;
                }
                return `inline-flex min-h-[40px] items-center rounded-full px-3.5 py-1.5 text-sm font-medium transition ${
                  isActive
                    ? 'bg-[#E9F0EC] text-[#174C3C] font-semibold'
                    : 'text-[#3C4B59] hover:bg-[#ECEBE4] hover:text-[#071426]'
                }`;
              }}
            >
              {item.accent && <Telescope className="h-3.5 w-3.5" />}
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* Mobile menu button — Fitts's Law 44px target */}
        <button
          type="button"
          className={`inline-flex h-11 w-11 items-center justify-center rounded-full border transition md:hidden ${
            isObservatoryPage
              ? 'border-[#254666] bg-[#102A43] text-[#F7F5EF]'
              : 'border-[#D8D9D0] bg-white text-[#15222E]'
          }`}
          onClick={() => setOpen((v) => !v)}
          aria-label={open ? 'Close navigation menu' : 'Open navigation menu'}
          aria-expanded={open}
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile navigation drawer */}
      {open && (
        <nav
          className={`border-t px-4 py-4 md:hidden ${
            isObservatoryPage
              ? 'border-[#1C3854] bg-[#071426]'
              : 'border-[#E2E3DC] bg-[#FCFBF7]'
          }`}
          aria-label="Mobile navigation"
        >
          <div className="flex flex-col gap-1.5">
            {NAV_LINKS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                onClick={() => setOpen(false)}
                className={({ isActive }) => {
                  if (isObservatoryPage) {
                    return `flex min-h-[44px] items-center gap-2.5 rounded-xl px-4 py-2.5 text-sm font-medium transition ${
                      isActive
                        ? 'bg-[#102A43] text-white'
                        : 'text-[#C2D1DF] hover:bg-[#102A43]/60 hover:text-white'
                    }`;
                  }
                  return `flex min-h-[44px] items-center gap-2.5 rounded-xl px-4 py-2.5 text-sm font-medium transition ${
                    isActive
                      ? 'bg-[#E9F0EC] text-[#174C3C] font-semibold'
                      : 'text-[#2D3B48] hover:bg-[#EEEEE7]'
                  }`;
                }}
              >
                {item.accent && <Telescope className="h-4 w-4" />}
                {item.label}
              </NavLink>
            ))}
          </div>
        </nav>
      )}
    </header>
  );
};
