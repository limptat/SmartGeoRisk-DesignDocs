// Smart GeoRisk colours for canvas, D3 and WebGL code, which can't read CSS variables.

export type ColorMode = 'dark' | 'light';

export const SMARTGEORISK_COLORS = {
  dark: {
    signature: '#00338F',
    sea: '#026BE3',
    electric: '#00CCFF',
    aqua: '#45D6C5',
    ice: '#EEF2F6',
    abyss: '#070B12',
    trench: '#0D131D',
    hull: '#151D2A',
    chocolate: '#100A07',
    warn: '#F5B544',
    alert: '#FF7A85',
    mist: '#8E9BAE',
    shade: '#000000',
    risk-low: '#46D39A',
    risk-medium: '#F2C94C',
    risk-high: '#FF9142',
    risk-critical: '#FF5A6E',
  },
  light: {
    signature: '#00338F',
    sea: '#026BE3',
    electric: '#0079A8',
    aqua: '#00857A',
    ice: '#0E1726',
    abyss: '#F2F5F8',
    trench: '#FFFFFF',
    hull: '#FFFFFF',
    chocolate: '#100A07',
    warn: '#875400',
    alert: '#C8323F',
    mist: '#5B6779',
    shade: 'rgba(14, 23, 38, 0.4)',
    risk-low: '#0B7A54',
    risk-medium: '#8A6300',
    risk-high: '#B14C09',
    risk-critical: '#C8283E',
  },
} as const satisfies Record<ColorMode, Record<string, string>>;

// Live dots in light mode use a brighter teal than text-safe aqua.
export const LIVE_MARK_LIGHT = '#00A08E';

export const colorsFor = (mode: ColorMode) => SMARTGEORISK_COLORS[mode];
