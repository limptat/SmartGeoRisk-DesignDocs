# For developers

Everything on this page is ready to copy. The values match `platform/src/styles.css`; rebuild with `build/build.py` when platform changes.

## What to take

| You need | Take |
| --- | --- |
| Every token as data (for scripts, Style Dictionary, a Figma plugin) | `project/tokens.json`, or the DTCG block below |
| CSS variables for a Tailwind v4 app (the Smart GeoRisk stack) | The `@theme` block below → your `src/styles.css` |
| CSS variables without Tailwind | The plain CSS block below, or `project/tokens.css` (the page builds it; it uses `data-theme` instead of `data-color-mode`) |
| Colours in canvas, D3 or WebGL code (maps and charts) | The TypeScript block below |
| Component styles without Tailwind | `project/components/bundle.css` (plain CSS, light mode included) |
| Fonts | `project/fonts/archivo-variable.woff2`, `project/fonts/jetbrains-mono-variable.woff2` (both SIL Open Font License) |
| Logos | The **Assets** page → Logos |

Colour mode is an attribute on `<html>`: `data-color-mode="dark"` (default) or `"light"`. Put `data-color-mode="dark"` on any element to keep it dark inside a light page (a map that must stay dark can do this).

## Tailwind v4 (`src/styles.css`)

Paste after `@import "tailwindcss";`. This gives you `bg-sea`, `text-ice/70`, `border-electric`, `rounded-2xl` and so on. Tailwind's default spacing and radius scales already match the Smart GeoRisk ones, so only colours and fonts are declared. Shadows stay Tailwind utilities tinted with `shade`, e.g. `shadow-2xl shadow-shade/50`.

```css
@custom-variant light (&:where([data-color-mode="light"], [data-color-mode="light"] *):not(:where([data-color-mode="dark"], [data-color-mode="dark"] *)));

@font-face {
  font-family: "Archivo";
  src: url("/fonts/archivo-variable.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 62% 125%;
  font-display: swap;
}
@font-face {
  font-family: "JetBrains Mono";
  src: url("/fonts/jetbrains-mono-variable.woff2") format("woff2");
  font-weight: 100 800;
  font-display: swap;
}

/* Dark-mode values. "static" keeps every variable in the CSS, so scripts can read them. */
@theme static {
  --color-signature: #00338F;     /* Signature Blue */
  --color-sea: #026BE3;           /* Sea Blue: primary actions */
  --color-electric: #00CCFF;      /* Electric Cyan: focus, selection */
  --color-aqua: #45D6C5;          /* Aqua Teal: approved, healthy */
  --color-ice: #EEF2F6;           /* text; hairlines and tints at low opacity */
  --color-abyss: #070B12;         /* page background */
  --color-trench: #0D131D;        /* panels, dialogs */
  --color-hull: #151D2A;          /* menus, toasts, raised controls */
  --color-chocolate: #100A07;     /* dark chocolate: warm brand ground */
  --color-warn: #F5B544;          /* waiting, warnings */
  --color-alert: #FF7A85;         /* errors, destructive actions */
  --color-mist: #8E9BAE;          /* neutral metadata */
  --color-shade: #000000;         /* shadow colour */
  --color-risk-low: #46D39A;      /* geohazard risk: low */
  --color-risk-medium: #F2C94C;   /* geohazard risk: medium */
  --color-risk-high: #FF9142;     /* geohazard risk: high */
  --color-risk-critical: #FF5A6E; /* geohazard risk: critical */
}

@theme {
  --font-sans: "Archivo", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}

@layer base {
  html { color-scheme: dark; }
  [data-color-mode="light"] {
    color-scheme: light;
    --color-electric: #0079A8;
    --color-aqua: #00857A;
    --color-ice: #0E1726;
    --color-abyss: #F2F5F8;
    --color-trench: #FFFFFF;
    --color-hull: #FFFFFF;
    --color-warn: #875400;
    --color-alert: #C8323F;
    --color-mist: #5B6779;
    --color-shade: rgba(14, 23, 38, 0.4);
    --color-risk-low: #0B7A54;
    --color-risk-medium: #8A6300;
    --color-risk-high: #B14C09;
    --color-risk-critical: #C8283E;
  }
  [data-color-mode="dark"] {
    color-scheme: dark;
    --color-electric: #00CCFF;
    --color-aqua: #45D6C5;
    --color-ice: #EEF2F6;
    --color-abyss: #070B12;
    --color-trench: #0D131D;
    --color-hull: #151D2A;
    --color-warn: #F5B544;
    --color-alert: #FF7A85;
    --color-mist: #8E9BAE;
    --color-shade: #000000;
    --color-risk-low: #46D39A;
    --color-risk-medium: #F2C94C;
    --color-risk-high: #FF9142;
    --color-risk-critical: #FF5A6E;
    color: var(--color-ice);
  }
  body { @apply bg-abyss font-sans text-ice antialiased; }
}
```

## Plain CSS variables (no Tailwind)

```css
:root,
[data-color-mode="dark"] {
  --color-signature: #00338F;     /* Signature Blue */
  --color-sea: #026BE3;           /* Sea Blue: primary actions */
  --color-electric: #00CCFF;      /* Electric Cyan: focus, selection */
  --color-aqua: #45D6C5;          /* Aqua Teal: approved, healthy */
  --color-ice: #EEF2F6;           /* text; hairlines and tints at low opacity */
  --color-abyss: #070B12;         /* page background */
  --color-trench: #0D131D;        /* panels, dialogs */
  --color-hull: #151D2A;          /* menus, toasts, raised controls */
  --color-chocolate: #100A07;     /* dark chocolate: warm brand ground */
  --color-warn: #F5B544;          /* waiting, warnings */
  --color-alert: #FF7A85;         /* errors, destructive actions */
  --color-mist: #8E9BAE;          /* neutral metadata */
  --color-shade: #000000;         /* shadow colour */
  --color-risk-low: #46D39A;      /* geohazard risk: low */
  --color-risk-medium: #F2C94C;   /* geohazard risk: medium */
  --color-risk-high: #FF9142;     /* geohazard risk: high */
  --color-risk-critical: #FF5A6E; /* geohazard risk: critical */
  --shadow-panel: none;
  --shadow-tip: 0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -4px rgba(0, 0, 0, 0.3);
  --shadow-menu: 0 25px 50px -12px rgba(0, 0, 0, 0.4);
  --shadow-toast: 0 25px 50px -12px rgba(0, 0, 0, 0.4);
  --shadow-dialog: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

[data-color-mode="light"] {
  --color-electric: #0079A8;
  --color-aqua: #00857A;
  --color-ice: #0E1726;
  --color-abyss: #F2F5F8;
  --color-trench: #FFFFFF;
  --color-hull: #FFFFFF;
  --color-warn: #875400;
  --color-alert: #C8323F;
  --color-mist: #5B6779;
  --color-shade: rgba(14, 23, 38, 0.4);
  --color-risk-low: #0B7A54;
  --color-risk-medium: #8A6300;
  --color-risk-high: #B14C09;
  --color-risk-critical: #C8283E;
  --shadow-panel: 0 1px 3px 0 rgba(11, 30, 63, 0.04), 0 1px 2px -1px rgba(11, 30, 63, 0.04);
  --shadow-tip: 0 10px 15px -3px rgba(11, 30, 63, 0.12), 0 4px 6px -4px rgba(11, 30, 63, 0.12);
  --shadow-menu: 0 20px 25px -5px rgba(11, 30, 63, 0.1), 0 8px 10px -6px rgba(11, 30, 63, 0.1);
  --shadow-toast: 0 25px 50px -12px rgba(11, 30, 63, 0.16);
  --shadow-dialog: 0 25px 50px -12px rgba(11, 30, 63, 0.2);
}

:root {
  --font-sans: "Archivo", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  --radius-sm: 4px;
  --radius-md: 6px;
  --radius-lg: 8px;
  --radius-xl: 12px;
  --radius-2xl: 16px;
  --radius-full: 9999px;
  --size-toggle: 24px;
  --size-pill: 28px;
  --size-control-sm: 32px;
  --size-control: 40px;
  --size-control-lg: 48px;
  --size-header: 64px;
  /* spacing: Tailwind's 4px scale; space-1_5 = gap-1.5 = 6px */
  --space-0_5: 2px;
  --space-1: 4px;
  --space-1_5: 6px;
  --space-2: 8px;
  --space-2_5: 10px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;
  --space-14: 56px;
  --space-24: 96px;
}
```

## TypeScript (canvas, D3, WebGL)

Canvas drawings can't read CSS variables, so maps and charts drawn on a canvas keep their own palette. Use this object and redraw when the mode changes.

```ts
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
```

## Design-token JSON (W3C DTCG)

For Style Dictionary, or Tokens Studio if the team ever wants the same values in Figma. `dark` and `light` are token sets; `global` holds the values shared by both.

```json
{
  "dark": {
    "color": {
      "signature": { "$type": "color", "$value": "#00338F" },
      "sea": { "$type": "color", "$value": "#026BE3" },
      "electric": { "$type": "color", "$value": "#00CCFF" },
      "aqua": { "$type": "color", "$value": "#45D6C5" },
      "ice": { "$type": "color", "$value": "#EEF2F6" },
      "abyss": { "$type": "color", "$value": "#070B12" },
      "trench": { "$type": "color", "$value": "#0D131D" },
      "hull": { "$type": "color", "$value": "#151D2A" },
      "chocolate": { "$type": "color", "$value": "#100A07" },
      "warn": { "$type": "color", "$value": "#F5B544" },
      "alert": { "$type": "color", "$value": "#FF7A85" },
      "mist": { "$type": "color", "$value": "#8E9BAE" },
      "shade": { "$type": "color", "$value": "#000000" },
      "risk-low": { "$type": "color", "$value": "#46D39A" },
      "risk-medium": { "$type": "color", "$value": "#F2C94C" },
      "risk-high": { "$type": "color", "$value": "#FF9142" },
      "risk-critical": { "$type": "color", "$value": "#FF5A6E" }
    }
  },
  "light": {
    "color": {
      "signature": { "$type": "color", "$value": "#00338F" },
      "sea": { "$type": "color", "$value": "#026BE3" },
      "electric": { "$type": "color", "$value": "#0079A8" },
      "aqua": { "$type": "color", "$value": "#00857A" },
      "ice": { "$type": "color", "$value": "#0E1726" },
      "abyss": { "$type": "color", "$value": "#F2F5F8" },
      "trench": { "$type": "color", "$value": "#FFFFFF" },
      "hull": { "$type": "color", "$value": "#FFFFFF" },
      "chocolate": { "$type": "color", "$value": "#100A07" },
      "warn": { "$type": "color", "$value": "#875400" },
      "alert": { "$type": "color", "$value": "#C8323F" },
      "mist": { "$type": "color", "$value": "#5B6779" },
      "shade": { "$type": "color", "$value": "rgba(14, 23, 38, 0.4)" },
      "risk-low": { "$type": "color", "$value": "#0B7A54" },
      "risk-medium": { "$type": "color", "$value": "#8A6300" },
      "risk-high": { "$type": "color", "$value": "#B14C09" },
      "risk-critical": { "$type": "color", "$value": "#C8283E" }
    }
  },
  "global": {
    "spacing": {
      "0_5": { "$type": "dimension", "$value": "2px" },
      "1": { "$type": "dimension", "$value": "4px" },
      "1_5": { "$type": "dimension", "$value": "6px" },
      "2": { "$type": "dimension", "$value": "8px" },
      "2_5": { "$type": "dimension", "$value": "10px" },
      "3": { "$type": "dimension", "$value": "12px" },
      "4": { "$type": "dimension", "$value": "16px" },
      "5": { "$type": "dimension", "$value": "20px" },
      "6": { "$type": "dimension", "$value": "24px" },
      "8": { "$type": "dimension", "$value": "32px" },
      "10": { "$type": "dimension", "$value": "40px" },
      "12": { "$type": "dimension", "$value": "48px" },
      "14": { "$type": "dimension", "$value": "56px" },
      "24": { "$type": "dimension", "$value": "96px" }
    },
    "radius": {
      "sm": { "$type": "dimension", "$value": "4px" },
      "md": { "$type": "dimension", "$value": "6px" },
      "lg": { "$type": "dimension", "$value": "8px" },
      "xl": { "$type": "dimension", "$value": "12px" },
      "2xl": { "$type": "dimension", "$value": "16px" },
      "full": { "$type": "dimension", "$value": "9999px" }
    },
    "size": {
      "toggle": { "$type": "dimension", "$value": "24px" },
      "pill": { "$type": "dimension", "$value": "28px" },
      "control-sm": { "$type": "dimension", "$value": "32px" },
      "control": { "$type": "dimension", "$value": "40px" },
      "control-lg": { "$type": "dimension", "$value": "48px" },
      "header": { "$type": "dimension", "$value": "64px" }
    },
    "font": {
      "sans": {
        "$type": "fontFamily",
        "$value": ["Archivo", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      "mono": {
        "$type": "fontFamily",
        "$value": ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"]
      }
    }
  }
}
```

## Which class uses which token

| Class | Uses |
| --- | --- |
| `.btn-primary` | `color-sea` fill, white label; hover `#0A78F2`, pressed `#0560C9` |
| `.btn-secondary` | `color-ice` at 6% fill, 10% border (light: `color-trench` fill, 15% border) |
| `.btn-ghost` | `color-ice` at 70% text (light 80%); 6% fill on hover |
| `.btn-danger` | `color-alert` text, 10% fill, 35% border |
| `.panel` | `color-trench`, `radius-2xl`, `color-ice` 7% border, `shadow-panel` |
| `.field` | `color-abyss` at 70%, `radius-lg`, `size-control`; focus `color-electric` border + 4px ring at 15% |
| `.pill-live` / `-warn` / `-alert` | that colour as text, 10% fill, 30% border |
| `.pill-risk-low` / `-medium` / `-high` / `-critical` | that risk colour as text, 10% fill, 30% border; `.risk-dot` a 2px-rounded square in the same colour |
| `.nav-link`, `.tab` | current item underline `color-electric` (dark) / `color-sea` (light) |
| `.toggle` | on: `color-aqua` fill, `color-abyss` label |
| `.menu`, toast | `color-hull`, `radius-xl`, `shadow-menu` / `shadow-toast` |
| `.dialog` | `color-trench`, `radius-2xl`, `shadow-dialog` |
| Focus (every control) | 2px solid `color-electric` outline, 2px offset |

## Colour mode

In any framework, keep the mode in your state or a small service that writes `data-color-mode` on `<html>` and saves the choice under `sgr.colorMode`. Keep this in the `<head>` of `index.html` so the first paint is already in the right mode:

```html
<script>
  (function () {
    var m = null;
    try { m = localStorage.getItem('sgr.colorMode'); } catch (e) {}
    document.documentElement.dataset.colorMode = m === 'light' ? 'light' : 'dark';
  })();
</script>
```
