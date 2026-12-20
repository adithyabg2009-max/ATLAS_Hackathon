import React from 'react';
import { AlertTriangle, Inbox, Loader2 } from 'lucide-react';

export const LoadingState: React.FC<{
  message?: string;
  compact?: boolean;
  tone?: 'light' | 'dark';
}> = ({
  message = 'Loading verified scientific dataset…',
  compact = false,
  tone = 'light',
}) => {
  const isDark = tone === 'dark';
  return (
    <div
      className={`flex flex-col items-center justify-center rounded-2xl border text-center ${
        isDark
          ? 'border-[#1F3D59] bg-[#0B1D34] text-[#E2E8F0]'
          : 'border-[#E2E3DC] bg-white text-[#15222E]'
      } ${compact ? 'p-8' : 'p-14'}`}
    >
      <div
        className={`mb-4 flex h-12 w-12 items-center justify-center rounded-full border ${
          isDark
            ? 'border-[#2E5475] bg-[#102A43] text-[#9BC0CE]'
            : 'border-[#D7DDD4] bg-[#EFF3ED] text-[#174C3C]'
        }`}
      >
        <Loader2 className="h-5 w-5 animate-spin" />
      </div>
      <p className="font-serif text-lg font-medium">{message}</p>
      <p className={`mt-1 font-mono text-[11px] ${isDark ? 'text-[#8FA5BA]' : 'text-[#5B6A79]'}`}>
        Validating units, coverage period, and source metadata
      </p>
    </div>
  );
};

export const ErrorState: React.FC<{
  title?: string;
  message: string;
  onRetry?: () => void;
  tone?: 'light' | 'dark';
}> = ({ title = 'Unable to load scientific data', message, onRetry, tone = 'light' }) => {
  const isDark = tone === 'dark';
  return (
    <div
      className={`rounded-2xl border p-8 text-center ${
        isDark
          ? 'border-[#C75E47]/45 bg-[#2A1416] text-[#F8DFDA]'
          : 'border-[#C75E47]/30 bg-[#FBF2F0] text-[#5F2318]'
      }`}
    >
      <AlertTriangle
        className={`mx-auto mb-3 h-7 w-7 ${isDark ? 'text-[#E39A88]' : 'text-[#A64834]'}`}
      />
      <h3 className={`font-serif text-xl font-semibold ${isDark ? 'text-white' : 'text-[#3A1610]'}`}>
        {title}
      </h3>
      <p className="mx-auto mt-2 max-w-xl text-sm leading-relaxed opacity-90">{message}</p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className={`mt-5 inline-flex min-h-[42px] items-center rounded-full px-5 py-2 text-sm font-semibold transition ${
            isDark
              ? 'bg-[#F7F5EF] text-[#071426] hover:bg-white'
              : 'bg-[#174C3C] text-[#F7F5EF] hover:bg-[#10382C]'
          }`}
        >
          Retry Request
        </button>
      )}
    </div>
  );
};

export const EmptyState: React.FC<{
  title: string;
  message: string;
  action?: React.ReactNode;
  tone?: 'light' | 'dark';
}> = ({ title, message, action, tone = 'light' }) => {
  const isDark = tone === 'dark';
  return (
    <div
      className={`rounded-2xl border p-10 text-center ${
        isDark
          ? 'border-[#1F3D59] bg-[#0B1D34] text-[#CBD5E1]'
          : 'border-[#E2E3DC] bg-white text-[#4A5866]'
      }`}
    >
      <Inbox className={`mx-auto mb-3 h-7 w-7 ${isDark ? 'text-[#9BC0CE]' : 'text-[#6D8F68]'}`} />
      <h3 className={`font-serif text-xl font-semibold ${isDark ? 'text-white' : 'text-[#071426]'}`}>
        {title}
      </h3>
      <p className="mx-auto mt-2 max-w-lg text-sm leading-relaxed">{message}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
};
