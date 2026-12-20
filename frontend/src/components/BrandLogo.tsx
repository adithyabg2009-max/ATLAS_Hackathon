import React from 'react';

interface BrandLogoProps {
  compact?: boolean;
  tone?: 'dark' | 'light';
}

export const BrandLogo: React.FC<BrandLogoProps> = ({ compact = false, tone = 'dark' }) => {
  const isLight = tone === 'light';
  const ringStroke = isLight ? '#9BC0CE' : '#174C3C';
  const orbitStroke = isLight ? '#F7F5EF' : '#6D8F68';
  const fillBg = isLight ? '#102A43' : '#071426';
  const dotFill = isLight ? '#D89B4E' : '#F7F5EF';
  const titleColor = isLight ? 'text-[#F7F5EF]' : 'text-[#071426]';
  const subColor = isLight ? 'text-[#9BC0CE]' : 'text-[#4D6B49]';

  return (
    <div className="flex items-center gap-3 select-none">
      <svg
        width={compact ? 30 : 36}
        height={compact ? 30 : 36}
        viewBox="0 0 36 36"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="shrink-0"
        aria-hidden="true"
      >
        <rect x="2" y="2" width="32" height="32" rx="8" fill={fillBg} />
        <circle cx="18" cy="18" r="8.2" stroke={ringStroke} strokeWidth="1.3" />
        <path
          d="M18 9.8C15.4 12.2 14.3 15 14.3 18C14.3 21 15.4 23.8 18 26.2"
          stroke={ringStroke}
          strokeWidth="1"
          strokeOpacity="0.65"
        />
        <path
          d="M18 9.8C20.6 12.2 21.7 15 21.7 18C21.7 21 20.6 23.8 18 26.2"
          stroke={ringStroke}
          strokeWidth="1"
          strokeOpacity="0.65"
        />
        <line x1="10" y1="18" x2="26" y2="18" stroke={ringStroke} strokeWidth="0.9" strokeOpacity="0.55" />
        <ellipse
          cx="18"
          cy="18"
          rx="12.6"
          ry="4.2"
          transform="rotate(-24 18 18)"
          stroke={orbitStroke}
          strokeWidth="1.35"
        />
        <circle cx="28.3" cy="13.4" r="2.1" fill={dotFill} />
      </svg>
      <div className="leading-none">
        <div className={`font-serif text-[20px] font-semibold tracking-[0.04em] ${titleColor}`}>
          ENVICOTE
        </div>
        {!compact && (
          <div className={`mt-1 font-mono text-[9.5px] font-medium uppercase tracking-[0.16em] ${subColor}`}>
            Environment in Context
          </div>
        )}
      </div>
    </div>
  );
};
