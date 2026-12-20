import React from 'react';

/**
 * Minimal, museum-grade scientific vector illustrations used alongside
 * photography so cards stay visually distinct without generic icon boxes.
 */
export const ScientificMotif: React.FC<{
  kind: 'humidity' | 'solar' | 'other';
  className?: string;
}> = ({ kind, className = '' }) => {
  if (kind === 'solar') {
    return (
      <svg
        viewBox="0 0 360 220"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className={`h-full w-full ${className}`}
        aria-hidden="true"
      >
        <rect width="360" height="220" fill="#071426" />
        {/* Faint heliographic measurement grid */}
        <g stroke="#294865" strokeWidth="0.6" opacity="0.65">
          <line x1="0" y1="55" x2="360" y2="55" />
          <line x1="0" y1="110" x2="360" y2="110" />
          <line x1="0" y1="165" x2="360" y2="165" />
          <line x1="90" y1="0" x2="90" y2="220" />
          <line x1="180" y1="0" x2="180" y2="220" />
          <line x1="270" y1="0" x2="270" y2="220" />
        </g>
        {/* Outer corona measurement rings */}
        <circle cx="180" cy="110" r="88" stroke="#9BC0CE" strokeWidth="0.7" strokeDasharray="3 5" opacity="0.55" />
        <circle cx="180" cy="110" r="70" stroke="#D89B4E" strokeWidth="0.8" opacity="0.4" />
        {/* Photosphere disk */}
        <defs>
          <radialGradient id="solar-disk" cx="46%" cy="44%" r="54%">
            <stop offset="0%" stopColor="#F2CE84" />
            <stop offset="55%" stopColor="#D6943F" />
            <stop offset="88%" stopColor="#9C571E" />
            <stop offset="100%" stopColor="#5D2E0F" />
          </radialGradient>
        </defs>
        <circle cx="180" cy="110" r="56" fill="url(#solar-disk)" />
        {/* Subtle heliographic latitude & longitude lines */}
        <ellipse cx="180" cy="110" rx="56" ry="15" stroke="#071426" strokeWidth="0.7" strokeOpacity="0.28" />
        <ellipse cx="180" cy="110" rx="52" ry="34" stroke="#071426" strokeWidth="0.6" strokeOpacity="0.22" />
        <ellipse cx="180" cy="110" rx="22" ry="56" stroke="#071426" strokeWidth="0.6" strokeOpacity="0.2" />
        <line x1="124" y1="110" x2="236" y2="110" stroke="#071426" strokeWidth="0.7" strokeOpacity="0.32" />
        {/* Active sunspot latitudes (~15-25° N/S) */}
        <circle cx="164" cy="96" r="2.6" fill="#2A1407" />
        <circle cx="169" cy="97.5" r="1.4" fill="#3B1D0A" />
        <circle cx="198" cy="123" r="3.1" fill="#2A1407" />
        <circle cx="204" cy="120.5" r="1.5" fill="#3B1D0A" />
        <circle cx="192" cy="94" r="1.6" fill="#3B1D0A" />
        {/* Technical corner ticks */}
        <g stroke="#9BC0CE" strokeWidth="1" opacity="0.55">
          <path d="M18 26 V18 H26" />
          <path d="M334 18 H342 V26" />
          <path d="M18 194 V202 H26" />
          <path d="M334 202 H342 V194" />
        </g>
        <text x="20" y="200" fill="#9BC0CE" fontSize="8.5" fontFamily="JetBrains Mono, monospace" opacity="0.75">
          CYCLE ~11 YR · SILSO v2.0
        </text>
        <text x="262" y="26" fill="#D89B4E" fontSize="8.5" fontFamily="JetBrains Mono, monospace" opacity="0.85">
          1700–PRESENT
        </text>
      </svg>
    );
  }

  if (kind === 'humidity') {
    return (
      <svg
        viewBox="0 0 360 220"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className={`h-full w-full ${className}`}
        aria-hidden="true"
      >
        <rect width="360" height="220" fill="#EFF3ED" />
        {/* Atmospheric isobaric contour curves evoking moisture / vapour pressure */}
        <g stroke="#6D8F68" strokeWidth="1.15" opacity="0.65">
          <path d="M-20 175 C 60 130, 120 165, 200 120 C 265 82, 315 95, 380 58" />
          <path d="M-20 192 C 65 148, 128 182, 208 136 C 272 100, 322 112, 380 76" opacity="0.85" />
          <path d="M-20 156 C 55 112, 114 146, 192 102 C 258 66, 308 78, 380 42" opacity="0.55" />
          <path d="M-20 138 C 50 96, 108 128, 184 86 C 250 48, 300 62, 380 26" opacity="0.38" />
          <path d="M-20 210 C 70 166, 136 198, 216 154 C 280 118, 328 128, 380 94" opacity="0.45" />
        </g>
        {/* Subtle botanical green wash below the dew curve */}
        <path
          d="M0 180 C 75 138, 135 170, 210 126 C 275 88, 320 100, 360 72 L360 220 L0 220 Z"
          fill="#174C3C"
          fillOpacity="0.06"
        />
        {/* Clausius-Clapeyron style reference axis */}
        <g stroke="#174C3C" strokeWidth="0.9" opacity="0.35">
          <line x1="28" y1="34" x2="28" y2="188" />
          <line x1="28" y1="188" x2="332" y2="188" />
          <line x1="24" y1="74" x2="32" y2="74" />
          <line x1="24" y1="112" x2="32" y2="112" />
          <line x1="24" y1="150" x2="32" y2="150" />
        </g>
        <circle cx="208" cy="116" r="4" fill="#174C3C" />
        <circle cx="208" cy="116" r="10" stroke="#174C3C" strokeWidth="0.8" strokeOpacity="0.35" />
        <text x="38" y="42" fill="#174C3C" fontSize="8.5" fontFamily="JetBrains Mono, monospace" opacity="0.72">
          RH2M (%) vs QV2M (g/kg)
        </text>
        <text x="234" y="198" fill="#4D6B49" fontSize="8" fontFamily="JetBrains Mono, monospace" opacity="0.78">
          SATURATION CURVE
        </text>
      </svg>
    );
  }

  return (
    <svg
      viewBox="0 0 360 220"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={`h-full w-full ${className}`}
      aria-hidden="true"
    >
      <rect width="360" height="220" fill="#102A43" />
      <g stroke="#3E6180" strokeWidth="0.6" opacity="0.7">
        <circle cx="180" cy="110" r="88" strokeDasharray="3 4" />
        <circle cx="180" cy="110" r="64" />
        <circle cx="180" cy="110" r="40" />
        <circle cx="180" cy="110" r="16" />
        <line x1="76" y1="110" x2="284" y2="110" />
        <line x1="180" y1="12" x2="180" y2="208" />
        <line x1="108" y1="38" x2="252" y2="182" />
        <line x1="252" y1="38" x2="108" y2="182" />
      </g>
      <path
        d="M150 92 C158 78, 178 72, 198 78 C216 84, 224 102, 214 120 C206 134, 190 144, 170 140 C150 136, 140 110, 150 92 Z"
        fill="#E9F0EC"
        fillOpacity="0.16"
        stroke="#9BC0CE"
        strokeWidth="1.2"
      />
      <circle cx="180" cy="110" r="3" fill="#F7F5EF" />
      <text x="18" y="24" fill="#9BC0CE" fontSize="8.5" fontFamily="JetBrains Mono, monospace" opacity="0.8">
        90°N POLAR PROJECTION
      </text>
      <text x="200" y="202" fill="#9BC0CE" fontSize="8" fontFamily="JetBrains Mono, monospace" opacity="0.7">
        CH₄ · N₂O · ICE · OHC
      </text>
    </svg>
  );
};

/**
 * Crisp inline sparkline rendered directly from real API data points.
 * Distinguishes missing values (null/NaN) by lifting the pen instead of drawing through zero.
 */
export const MiniSparkline: React.FC<{
  values: Array<number | null | undefined>;
  color?: string;
  fillColor?: string;
  height?: number;
  zeroBaseline?: boolean;
}> = ({
  values,
  color = '#6EB8B0',
  fillColor = 'rgba(110, 184, 176, 0.14)',
  height = 56,
  zeroBaseline = false,
}) => {
  const width = 260;
  const padY = 6;
  const finite = values.filter((v): v is number => typeof v === 'number' && Number.isFinite(v));
  if (finite.length < 2) {
    return (
      <div
        className="flex items-center justify-center font-mono text-[10px] text-[#9BC0CE]/60"
        style={{ height }}
      >
        Awaiting verified series
      </div>
    );
  }

  let min = Math.min(...finite);
  let max = Math.max(...finite);
  if (zeroBaseline) {
    min = Math.min(min, 0);
    max = Math.max(max, 0);
  }
  const span = max - min || 1;
  const toX = (i: number) => (values.length > 1 ? (i / (values.length - 1)) * width : 0);
  const toY = (v: number) => padY + (1 - (v - min) / span) * (height - padY * 2);

  // Build segmented paths so missing points never bridge across gaps
  const segments: string[] = [];
  let current: string[] = [];
  values.forEach((v, i) => {
    if (typeof v === 'number' && Number.isFinite(v)) {
      current.push(`${current.length === 0 ? 'M' : 'L'}${toX(i).toFixed(1)},${toY(v).toFixed(1)}`);
    } else if (current.length > 0) {
      segments.push(current.join(' '));
      current = [];
    }
  });
  if (current.length > 0) segments.push(current.join(' '));

  const lastValidIdx = values.reduce<number>(
    (acc, v, i) => (typeof v === 'number' && Number.isFinite(v) ? i : acc),
    -1
  );
  const firstValidIdx = values.findIndex((v) => typeof v === 'number' && Number.isFinite(v));

  const areaPath =
    segments.length === 1 && firstValidIdx >= 0 && lastValidIdx > firstValidIdx
      ? `${segments[0]} L${toX(lastValidIdx).toFixed(1)},${(height - padY).toFixed(1)} L${toX(firstValidIdx).toFixed(1)},${(height - padY).toFixed(1)} Z`
      : null;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="w-full overflow-visible"
      style={{ height }}
      preserveAspectRatio="none"
      aria-hidden="true"
    >
      {zeroBaseline && min < 0 && max > 0 && (
        <line
          x1={0}
          y1={toY(0)}
          x2={width}
          y2={toY(0)}
          stroke="#9BC0CE"
          strokeOpacity="0.35"
          strokeWidth="1"
          strokeDasharray="3 3"
        />
      )}
      {areaPath && <path d={areaPath} fill={fillColor} />}
      {segments.map((d, idx) => (
        <path
          key={idx}
          d={d}
          fill="none"
          stroke={color}
          strokeWidth="1.8"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      ))}
      {lastValidIdx >= 0 && typeof values[lastValidIdx] === 'number' && (
        <circle
          cx={toX(lastValidIdx)}
          cy={toY(values[lastValidIdx] as number)}
          r="3"
          fill="#F7F5EF"
          stroke={color}
          strokeWidth="1.6"
        />
      )}
    </svg>
  );
};
