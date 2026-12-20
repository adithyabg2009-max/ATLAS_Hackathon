import React, { useEffect, useRef } from 'react';
import Plotly from 'plotly.js-dist-min';

export interface PlotlyChartProps {
  data: Record<string, unknown>[];
  layout?: Record<string, unknown>;
  height?: number;
  className?: string;
  theme?: 'observatory' | 'editorial';
}

const OBSERVATORY_BASE_LAYOUT: Record<string, unknown> = {
  paper_bgcolor: 'rgba(0,0,0,0)',
  plot_bgcolor: '#0A1C32',
  font: {
    family: '"Plus Jakarta Sans", system-ui, sans-serif',
    color: '#C8D6E3',
    size: 12,
  },
  margin: { t: 54, r: 30, b: 56, l: 68 },
  hovermode: 'x unified',
  hoverlabel: {
    bgcolor: '#102A43',
    bordercolor: '#5680A3',
    font: { color: '#F7F5EF', family: '"JetBrains Mono", monospace', size: 11.5 },
  },
  legend: {
    orientation: 'h',
    y: 1.15,
    x: 0,
    font: { color: '#C8D6E3', size: 11.5, family: '"Plus Jakarta Sans", sans-serif' },
    bgcolor: 'rgba(0,0,0,0)',
  },
  xaxis: {
    gridcolor: 'rgba(155, 192, 206, 0.12)',
    zerolinecolor: 'rgba(155, 192, 206, 0.3)',
    linecolor: 'rgba(155, 192, 206, 0.25)',
    tickfont: { color: '#9FB3C6', size: 11, family: '"JetBrains Mono", monospace' },
    titlefont: { color: '#E2EBF2', size: 12, family: '"Plus Jakarta Sans", sans-serif' },
    automargin: true,
  },
  yaxis: {
    gridcolor: 'rgba(155, 192, 206, 0.12)',
    zerolinecolor: 'rgba(155, 192, 206, 0.36)',
    linecolor: 'rgba(155, 192, 206, 0.25)',
    tickfont: { color: '#9FB3C6', size: 11, family: '"JetBrains Mono", monospace' },
    titlefont: { color: '#E2EBF2', size: 12, family: '"Plus Jakarta Sans", sans-serif' },
    automargin: true,
  },
};

const EDITORIAL_BASE_LAYOUT: Record<string, unknown> = {
  paper_bgcolor: 'rgba(0,0,0,0)',
  plot_bgcolor: '#FCFBF7',
  font: {
    family: '"Plus Jakarta Sans", system-ui, sans-serif',
    color: '#3C4B59',
    size: 12,
  },
  margin: { t: 44, r: 24, b: 50, l: 64 },
  hovermode: 'x unified',
  hoverlabel: {
    bgcolor: '#071426',
    bordercolor: '#174C3C',
    font: { color: '#F7F5EF', family: '"JetBrains Mono", monospace', size: 11.5 },
  },
  legend: {
    orientation: 'h',
    y: 1.15,
    x: 0,
    font: { color: '#3C4B59', size: 11.5 },
    bgcolor: 'rgba(0,0,0,0)',
  },
  xaxis: {
    gridcolor: 'rgba(21, 34, 46, 0.08)',
    zerolinecolor: 'rgba(21, 34, 46, 0.25)',
    linecolor: '#CBD0C5',
    tickfont: { color: '#5B6A79', size: 11, family: '"JetBrains Mono", monospace' },
    titlefont: { color: '#15222E', size: 12 },
    automargin: true,
  },
  yaxis: {
    gridcolor: 'rgba(21, 34, 46, 0.08)',
    zerolinecolor: 'rgba(21, 34, 46, 0.25)',
    linecolor: '#CBD0C5',
    tickfont: { color: '#5B6A79', size: 11, family: '"JetBrains Mono", monospace' },
    titlefont: { color: '#15222E', size: 12 },
    automargin: true,
  },
};

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  data,
  layout = {},
  height = 410,
  className = '',
  theme = 'observatory',
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const base = theme === 'editorial' ? EDITORIAL_BASE_LAYOUT : OBSERVATORY_BASE_LAYOUT;

    // Explicitly avoid silently interpolating across missing values (connectgaps: false)
    const normalizedData = data.map((trace) =>
      trace.type === 'scatter' || !trace.type
        ? { connectgaps: false, ...trace }
        : trace
    );

    const mergedLayout: Record<string, unknown> = {
      ...base,
      height,
      ...layout,
      xaxis: {
        ...(base.xaxis as Record<string, unknown>),
        ...((layout.xaxis as Record<string, unknown>) ?? {}),
      },
      yaxis: {
        ...(base.yaxis as Record<string, unknown>),
        ...((layout.yaxis as Record<string, unknown>) ?? {}),
      },
      margin: {
        ...(base.margin as Record<string, unknown>),
        ...((layout.margin as Record<string, unknown>) ?? {}),
      },
      legend: {
        ...(base.legend as Record<string, unknown>),
        ...((layout.legend as Record<string, unknown>) ?? {}),
      },
    };

    const config = {
      responsive: true,
      displaylogo: false,
      modeBarButtonsToRemove: ['lasso2d', 'select2d', 'toggleSpikelines'],
      toImageButtonOptions: {
        format: 'png',
        filename: 'envicote-scientific-chart',
        scale: 2,
      },
    };

    Plotly.react(el, normalizedData, mergedLayout, config);

    const handleResize = () => {
      if (containerRef.current) Plotly.Plots.resize(containerRef.current);
    };
    window.addEventListener('resize', handleResize);
    return () => {
      window.removeEventListener('resize', handleResize);
    };
  }, [data, layout, height, theme]);

  useEffect(() => {
    return () => {
      if (containerRef.current) {
        Plotly.purge(containerRef.current);
      }
    };
  }, []);

  return (
    <div
      ref={containerRef}
      className={`w-full ${theme === 'editorial' ? 'plotly-light' : ''} ${className}`}
      style={{ minHeight: height }}
    />
  );
};
