import React from 'react';
import { CheckCircle2, Database, RefreshCw } from 'lucide-react';
import type { DataMode } from '../types/api';

interface DataBadgeProps {
  mode: DataMode;
  tone?: 'light' | 'dark';
  className?: string;
}

export const DataBadge: React.FC<DataBadgeProps> = ({
  mode,
  tone = 'light',
  className = '',
}) => {
  if (mode === 'live_refreshed') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10.5px] font-medium ${
          tone === 'dark'
            ? 'border-[#88B884]/40 bg-[#88B884]/14 text-[#CDE4CA]'
            : 'border-[#174C3C]/25 bg-[#E9F0EC] text-[#174C3C]'
        } ${className}`}
        title="Explicitly refreshed from the official upstream scientific repository during this session."
      >
        <RefreshCw className="h-3 w-3" />
        Live Refreshed
      </span>
    );
  }
  if (mode === 'cached_reanalysis') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10.5px] font-medium ${
          tone === 'dark'
            ? 'border-[#D99E4E]/40 bg-[#D99E4E]/14 text-[#F2D3A4]'
            : 'border-[#B97A32]/30 bg-[#F8EFE2] text-[#7D4F19]'
        } ${className}`}
        title="Pre-downloaded gridded atmospheric reanalysis/analysis snapshot from an official agency."
      >
        <Database className="h-3 w-3" />
        Cached Reanalysis
      </span>
    );
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10.5px] font-medium ${
        tone === 'dark'
          ? 'border-[#9BC0CE]/35 bg-[#102A43] text-[#CFE2EA]'
          : 'border-[#102A43]/20 bg-[#EDF2F6] text-[#102A43]'
      } ${className}`}
      title="Pre-downloaded historical observational record verified with SHA-256 checksum."
    >
      <CheckCircle2 className="h-3 w-3" />
      Historical Verified
    </span>
  );
};
