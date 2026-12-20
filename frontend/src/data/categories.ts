import {
  CloudRain,
  Compass,
  Droplets,
  Flame,
  Sun,
  Thermometer,
  Waves,
  Wind,
  type LucideIcon,
} from 'lucide-react';

export interface CategoryVisual {
  id: string;
  title: string;
  shortTitle: string;
  tagline: string;
  unitsHint: string;
  sourceHint: string;
  coverageHint: string;
  coordinatesLabel: string;
  image: string | null;
  imageAlt: string;
  icon: LucideIcon;
  /* Editorial light-surface accent tokens */
  badgeClass: string;
  iconTintClass: string;
  accentHex: string;
  /* Observatory dark-surface chart palette (muted, scientific, zero neon) */
  chartColor: string;
  areaFill: string;
  secondaryChartColor: string;
  trendColor: string;
}

export const CATEGORY_VISUALS: Record<string, CategoryVisual> = {
  temperature: {
    id: 'temperature',
    title: 'Temperature',
    shortTitle: 'Temperature',
    tagline: 'Global land and ocean surface anomalies relative to the 1901–2000 baseline.',
    unitsHint: '°C anomaly',
    sourceHint: 'NOAA NCEI',
    coverageHint: '1850–2025',
    coordinatesLabel: 'GLOBAL · LAND & OCEAN',
    image: '/images/cat-temperature.jpg',
    imageAlt: 'Aerial photograph of warm arid terrain alongside glacial meltwater channels',
    icon: Thermometer,
    badgeClass: 'border-[#C75E47]/25 bg-[#FBF1EE] text-[#8F3E2D]',
    iconTintClass: 'text-[#A64834] bg-[#FBF1EE] border-[#C75E47]/20',
    accentHex: '#A64834',
    chartColor: '#DF7A62',
    areaFill: 'rgba(223, 122, 98, 0.16)',
    secondaryChartColor: '#76A888',
    trendColor: '#E8B86D',
  },
  aqi: {
    id: 'aqi',
    title: 'Air Quality',
    shortTitle: 'Air Quality',
    tagline: 'Dimensionless US AQI health-risk index paired with PM2.5 & PM10 concentrations.',
    unitsHint: 'US AQI | µg/m³',
    sourceHint: 'Copernicus CAMS',
    coverageHint: '60-day rolling · 5 cities',
    coordinatesLabel: 'INDIA · 5 METRO GRIDS',
    image: '/images/cat-aqi.jpg',
    imageAlt: 'Atmospheric morning haze layered over a distant city skyline at sunrise',
    icon: Wind,
    badgeClass: 'border-[#B97A32]/30 bg-[#F8EFE2] text-[#82511B]',
    iconTintClass: 'text-[#965F21] bg-[#F8EFE2] border-[#B97A32]/25',
    accentHex: '#965F21',
    chartColor: '#D99E4E',
    areaFill: 'rgba(217, 158, 78, 0.16)',
    secondaryChartColor: '#9BC0CE',
    trendColor: '#E3C391',
  },
  co2: {
    id: 'co2',
    title: 'Atmospheric CO₂',
    shortTitle: 'Atmospheric CO₂',
    tagline: 'Direct Keeling Curve observations from Mauna Loa and global marine stations.',
    unitsHint: 'ppm',
    sourceHint: 'NOAA GML',
    coverageHint: '1958–2026',
    coordinatesLabel: '19.54°N · 155.58°W',
    image: '/images/cat-co2.jpg',
    imageAlt: 'High-altitude atmospheric monitoring observatory above clouds at dusk',
    icon: Flame,
    badgeClass: 'border-[#174C3C]/25 bg-[#E9F0EC] text-[#174C3C]',
    iconTintClass: 'text-[#174C3C] bg-[#E9F0EC] border-[#174C3C]/20',
    accentHex: '#174C3C',
    chartColor: '#6EB8B0',
    areaFill: 'rgba(110, 184, 176, 0.16)',
    secondaryChartColor: '#DDA448',
    trendColor: '#DF7A62',
  },
  rainfall: {
    id: 'rainfall',
    title: 'Rainfall',
    shortTitle: 'Rainfall',
    tagline: 'India monsoon cycles and 25-year precipitation variability across seven climate zones.',
    unitsHint: 'mm/year | mm/mo',
    sourceHint: 'NASA POWER',
    coverageHint: '2001–2025 · 7 zones',
    coordinatesLabel: 'INDIA · 7 CLIMATE ZONES',
    image: '/images/cat-rainfall.jpg',
    imageAlt: 'Monsoon clouds sweeping across lush forest-green Western Ghats valleys in India',
    icon: CloudRain,
    badgeClass: 'border-[#2B5D84]/25 bg-[#ECF3F8] text-[#1E4666]',
    iconTintClass: 'text-[#24537A] bg-[#ECF3F8] border-[#2B5D84]/20',
    accentHex: '#24537A',
    chartColor: '#6FA3CE',
    areaFill: 'rgba(111, 163, 206, 0.17)',
    secondaryChartColor: '#76A888',
    trendColor: '#D99E4E',
  },
  humidity: {
    id: 'humidity',
    title: 'Humidity',
    shortTitle: 'Humidity',
    tagline: 'Relative humidity (%) contrasted with specific moisture content (g/kg) across India.',
    unitsHint: '% RH | g/kg',
    sourceHint: 'NASA POWER',
    coverageHint: '2001–2025 · 7 zones',
    coordinatesLabel: 'TROPOSPHERE · 2M GRID',
    image: null,
    imageAlt: 'Atmospheric moisture and vapour pressure diagram',
    icon: Droplets,
    badgeClass: 'border-[#6D8F68]/35 bg-[#EFF3ED] text-[#3F5C3B]',
    iconTintClass: 'text-[#4D6B49] bg-[#EFF3ED] border-[#6D8F68]/30',
    accentHex: '#4D6B49',
    chartColor: '#88B884',
    areaFill: 'rgba(136, 184, 132, 0.16)',
    secondaryChartColor: '#9BC0CE',
    trendColor: '#D99E4E',
  },
  sea_level: {
    id: 'sea_level',
    title: 'Sea Level',
    shortTitle: 'Sea Level',
    tagline: 'Multi-mission satellite radar altimetry measuring global ocean height since 1992.',
    unitsHint: 'mm',
    sourceHint: 'NOAA LSA',
    coverageHint: '1992–2025',
    coordinatesLabel: 'ALTIMETRY · 66°N–66°S',
    image: '/images/cat-sea-level.jpg',
    imageAlt: 'Aerial photograph of deep navy ocean swells meeting a rugged shoreline',
    icon: Waves,
    badgeClass: 'border-[#102A43]/25 bg-[#EAF0F5] text-[#102A43]',
    iconTintClass: 'text-[#102A43] bg-[#EAF0F5] border-[#102A43]/20',
    accentHex: '#102A43',
    chartColor: '#6EA0D6',
    areaFill: 'rgba(110, 160, 214, 0.18)',
    secondaryChartColor: '#9BC0CE',
    trendColor: '#E3B064',
  },
  solar: {
    id: 'solar',
    title: 'Solar Activity',
    shortTitle: 'Solar Activity',
    tagline: 'Over three centuries of international sunspot counts capturing the ~11-year Schwabe cycle.',
    unitsHint: 'sunspot index',
    sourceHint: 'WDC-SILSO',
    coverageHint: '1700–2025',
    coordinatesLabel: 'HELIO · PHOTOSPHERE',
    image: null,
    imageAlt: 'Heliospheric solar cycle and sunspot observation illustration',
    icon: Sun,
    badgeClass: 'border-[#B97A32]/30 bg-[#F9F1E4] text-[#7D4F19]',
    iconTintClass: 'text-[#965F21] bg-[#F9F1E4] border-[#B97A32]/25',
    accentHex: '#965F21',
    chartColor: '#E2AC55',
    areaFill: 'rgba(226, 172, 85, 0.18)',
    secondaryChartColor: '#9BC0CE',
    trendColor: '#DF7A62',
  },
  other: {
    id: 'other',
    title: 'Other Scientific Data',
    shortTitle: 'Other Data',
    tagline: 'Extended greenhouse gases (CH₄, N₂O), Arctic September sea ice, and ocean heat content.',
    unitsHint: 'ppb | M km² | 10²² J',
    sourceHint: 'NOAA & NSIDC',
    coverageHint: '1957–2026',
    coordinatesLabel: 'CRYOSPHERE & OCEANS',
    image: null,
    imageAlt: 'Cryosphere, polar sea ice, and trace greenhouse gas observatory illustration',
    icon: Compass,
    badgeClass: 'border-[#5A5380]/25 bg-[#F1EFF6] text-[#453F69]',
    iconTintClass: 'text-[#4E4775] bg-[#F1EFF6] border-[#5A5380]/20',
    accentHex: '#4E4775',
    chartColor: '#A49AD0',
    areaFill: 'rgba(164, 154, 208, 0.16)',
    secondaryChartColor: '#6EB8B0',
    trendColor: '#D99E4E',
  },
};

export const PRIMARY_CATEGORY_ORDER = [
  'temperature',
  'aqi',
  'co2',
  'rainfall',
  'humidity',
  'sea_level',
  'solar',
];

export const CATEGORY_ORDER = [...PRIMARY_CATEGORY_ORDER, 'other'];

export function getCategoryVisual(categoryId: string): CategoryVisual {
  return CATEGORY_VISUALS[categoryId] ?? CATEGORY_VISUALS.other;
}
