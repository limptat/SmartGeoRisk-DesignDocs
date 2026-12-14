"""Writes project/tokens.json and project/developers.md for the Smart GeoRisk design system.

Colour values are read from platform/src/styles.css every run; usage notes, type, spacing, radius,
shadow and size come from the tables below (edit them here). Writes build/source/tokens.json and developers.md.
"""
import json, pathlib, re, sys

import datetime
HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE / "source"
PLATFORM = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent / "platform"
TODAY = datetime.date.today().isoformat()

# ── Colour ── (name, dark, light, usage)  — order as in src/styles.css
COLORS = [
    ("color-signature", "#00338f", "#00338f",
     "ASH Signature Blue, shared with AIROV: large brand moments, such as the depth behind the login seabed relief, and in light mode large mono readouts on `color-trench` (11.2:1). Never text in dark mode (1.7:1 on `color-trench`)."),
    ("color-sea", "#026be3", "#026be3",
     "Sea Blue, the Smart GeoRisk wordmark. Fills of primary buttons (white label, 4.98:1), avatars, selected seats and the pressed mode switch in light mode; the current-page underline of `.nav-link` and `.tab` in light mode; the slider fill. Not text in dark mode (3.7:1)."),
    ("color-electric", "#00ccff", "#0079a8",
     "Electric Cyan. Focus outline on every control, selection, the current-page underline in dark mode, signal text, and plans drawn on the map (the anchor pattern, the scan line). As text it reads on `color-trench` and `color-hull` in both modes (4.88:1 light); on `color-abyss` in light mode it is 4.46:1, so use it there only at 24px or larger."),
    ("color-aqua", "#45d6c5", "#00857a",
     "Aqua Teal: approved and healthy. `.pill-live`, the switched-on `.toggle`, the approved tick on a finding. Text reads on `color-trench` and `color-hull` in both modes (4.53:1 light). In light mode it misses 4.5:1 on `color-abyss` (4.14) and on its own 10% pill tint (3.97): the ASH value shared with AIROV, kept and flagged."),
    ("color-ice", "#eef2f6", "#0e1726",
     "Near-white in dark mode, slate navy in light: the text and icon colour on `color-abyss`, `color-trench` and `color-hull` (≥15:1 in both modes). At low opacity it draws every hairline (7–15%) and tint (3–10%). Secondary text is this at 55–80%."),
    ("color-abyss", "#070b12", "#f2f5f8",
     "Page background: slate, a little more neutral than AIROV's, so the risk colours lead (a cool paper white in light mode). Also the text colour on light fills: tooltips (on `color-ice`) and the switched-on toggle."),
    ("color-trench", "#0d131d", "#ffffff",
     "Panels, dialogs and cards (`.panel`, `.dialog`), the entry panel on the login page and the findings on the map."),
    ("color-hull", "#151d2a", "#ffffff",
     "Raised layers: menus, toasts, raised controls."),
    ("color-chocolate", "#100a07", "#100a07",
     "Dark chocolate, the same in both modes: a warm near-black ground for large brand moments, such as the login brand panel behind the seabed relief (dark mode only; in light mode the panel stays on `color-abyss`). On it, dark-mode text reads strongly: `color-ice` 17.5:1, Electric Cyan 10.4:1, `color-mist` 7.0:1. Sea Blue is for fills, not text (3.9:1). Not an app surface: pages, panels and controls stay on `color-abyss`, `color-trench` and `color-hull`."),
    ("color-warn", "#f5b544", "#875400",
     "Waiting states and warnings (`.pill-warn`, Caps Lock is on). Text reads on every surface and on its own pill tint in both modes (≥5.5:1)."),
    ("color-alert", "#ff7a85", "#c8323f",
     "Errors and destructive actions (`.btn-danger`, `.pill-alert`, invalid fields, the wrong-password message). Text reads on every surface and its own tint in both modes (≥4.54:1)."),
    ("color-mist", "#8e9bae", "#5b6779",
     "Neutral metadata and seabed features on the map (pockmarks). Text reads on every surface in both modes (≥5.0:1)."),
    ("color-shade", "#000000", "rgba(14, 23, 38, 0.4)",
     "Drop-shadow colour, used through the `shadow-*` tokens. Light mode: slate navy at 40%."),
    ("color-risk-low", "#46d39a", "#0b7a54",
     "Geohazard risk, low: `.pill-risk-low`, map cells (12% fill) and legends. Text reads on every surface and on its own pill tint in both modes (≥4.6:1)."),
    ("color-risk-medium", "#f2c94c", "#8a6300",
     "Geohazard risk, medium: `.pill-risk-medium`, map cells (18% fill) and legends. Text reads on every surface and its own tint in both modes (≥4.75:1)."),
    ("color-risk-high", "#ff9142", "#b14c09",
     "Geohazard risk, high: `.pill-risk-high`, map cells (26% fill), a conflicting anchor and its mooring line. Text reads on every surface and its own tint in both modes (≥4.6:1)."),
    ("color-risk-critical", "#ff5a6e", "#c8283e",
     "Geohazard risk, critical: `.pill-risk-critical`, map cells (42% fill) and the finding's ring. Text reads on every surface and its own tint in both modes (≥4.69:1). Not an error colour: errors are `color-alert`."),
]


# ── Sync colour values with platform/src/styles.css ─────────────────────────
def _norm(v):
    v = v.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3})", v)
    if m: v = "#" + "".join(c * 2 for c in m.group(1))
    m = re.fullmatch(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)\s*(?:[/,]\s*([\d.]+))?\s*\)", v)
    if m:
        r, g, b, a = m.groups()
        return f"rgba({r}, {g}, {b}, {a})" if a else f"rgb({r}, {g}, {b})"
    return v.lower()
def _vars(block):
    return {k: _norm(v) for k, v in re.findall(r"(--color-[\w-]+)\s*:\s*([^;]+);", block)}
_css = (PLATFORM / "src/styles.css").read_text()
_dark_block = re.search(r"@theme static\s*\{(.*?)\n\}", _css, re.S)
_light_block = re.search(r'\[data-color-mode="light"\]\s*\{(.*?)\}', _css, re.S)
if not _dark_block or not _light_block: sys.exit("Could not find the colour blocks in platform/src/styles.css")
_dark, _light = _vars(_dark_block.group(1)), _vars(_light_block.group(1))
_known = {n for n, *_ in COLORS}
for _n in sorted(set(k[2:] for k in _dark) - _known):
    print(f"NOTE: {_n} is in platform/src/styles.css but has no row in COLORS: add one with a usage note.")
_synced = []
for _i, (_n, _d, _l, _u) in enumerate(COLORS):
    if "--" + _n not in _dark:
        print(f"NOTE: {_n} is not in platform/src/styles.css any more; kept as it was."); continue
    _nd = _dark["--" + _n]; _nl = _light.get("--" + _n, _nd)
    if (_nd, _nl) != (_d, _l): print(f"UPDATED {_n}: dark {_d} -> {_nd}, light {_l} -> {_nl}. Check its usage note (contrast figures).")
    _synced.append((_n, _nd, _nl, _u))
COLORS = _synced

FONTS = [
    {"family": "Archivo", "file": "fonts/archivo-variable.woff2", "weight": "100 900", "style": "normal"},
    {"family": "JetBrains Mono", "file": "fonts/jetbrains-mono-variable.woff2", "weight": "100 800", "style": "normal"},
]
FAMILIES = {
    "sans": "\"Archivo\", ui-sans-serif, system-ui, sans-serif",
    "mono": "\"JetBrains Mono\", ui-monospace, SFMono-Regular, Menlo, monospace",
}

def st(name, size, lh, weight, sample, usage, ls=None, family=None):
    s = {"name": name, "fontSize": size, "lineHeight": lh, "fontWeight": weight}
    if ls: s["letterSpacing"] = ls
    if family: s["family"] = family
    s["sample"] = sample
    s["usage"] = usage
    return s

TYPE_GROUPS = [
    {"name": "Display", "family": "sans", "styles": [
        st("type-display", "4.05rem", 0.97, 600, "Decide on solid ground",
           "Login hero headline only, at font-stretch 125%, in two lines. Fluid in the app: clamp(2.2275rem, 4.6656vw, 4.05rem); 4.05rem is its largest size.", ls="-0.025em"),
        st("type-page-title", "2rem", 1.25, 600, "No studies yet",
           "The one headline of a page or empty state, at font-stretch 112%.", ls="-0.01em"),
        st("type-brand-title", "1.8rem", 1.25, 600, "Smart GeoRisk",
           "Product name under the logo on the login panel, at font-stretch 112%.", ls="-0.01em"),
    ]},
    {"name": "Headings", "family": "sans", "styles": [
        st("type-title-xl", "20px", "28px", 600, "Study map", "Heading of a main work area (proposed: the study map)."),
        st("type-title-lg", "18px", "28px", 600, "Delete this study?", "Dialog titles, state headings, finding names on cards."),
        st("type-title", "16px", "24px", 600, "Run the assessment", "`.panel-title`: panel and step headings."),
    ]},
    {"name": "Text", "family": "sans", "styles": [
        st("type-lead", "18px", 1.625, 400, "Offshore geohazard risk in one GIS-native platform.",
           "Intro on the login panel, 20px from 640px wide; `color-ice` at 70%."),
        st("type-body-lg", "16px", 1.625, 400, "Offshore geohazard risk · Marine operations planning",
           "Paragraph under a page title, `color-ice` at 65%."),
        st("type-body", "14px", "20px", 400, "AI ranks each geohazard and links it to its evidence.",
           "Default UI text: fields, list rows, menu items (500), toasts. Explanatory paragraphs in panels and dialogs use line height 1.625."),
        st("type-button", "14px", "20px", 600, "Run assessment", "`.btn` labels; `.btn-sm` is 13px, `.btn-lg` 16px."),
        st("type-label", "13px", 1.5, 500, "Study name", "`.field-label`, `.pill` text, `.btn-sm` labels."),
        st("type-caption", "12px", "16px", 400, "Approved by geohazards specialist",
           "Stat labels (`.eyebrow-stat`), definition labels in the account menu, tooltip text (500)."),
        st("type-micro", "11px", 1.5, 500, "Auto", "Toggle labels (`.toggle`)."),
    ]},
    {"name": "Mono", "family": "mono", "styles": [
        st("type-mono", "13px", 1.5, 400, "SmartGeoRisk-B4C-2026-0412",
           "Read-only values in `.value-box`: study IDs, API keys, survey line names."),
        st("type-mono-data", "18px", "28px", 400, "12",
           "Large counters and readouts (findings, approved, survey area): `color-electric` in dark mode, `color-signature` in light."),
        st("type-mono-overlay", "11px", 1.5, 400, "SBP line 14 · GI report §4.2",
           "Evidence references and measurements on the map and on findings: survey lines, report sections, scale bars."),
    ]},
]

SPACING = [
    ("space-0_5", "2px", "Inset of the mode switch and the account button (`p-0.5`)."),
    ("space-1", "4px", "Value-box inset; gap between nav links."),
    ("space-1_5", "6px", "Icon–label gap in `.btn-sm` and `.tab`; gap from a field label to its field; tooltip offset."),
    ("space-2", "8px", "Icon–label gap in buttons and pills; gap between header controls on phones."),
    ("space-2_5", "10px", "Menu-item padding and icon gap; toggle label padding."),
    ("space-3", "12px", "Side padding of fields, `.btn-sm` and nav links; gap between cards and between dialog buttons."),
    ("space-4", "16px", "Side padding of `.btn` and toasts; page gutter on phones; gap between form rows."),
    ("space-5", "20px", "Panel padding (`.panel p-5`)."),
    ("space-6", "24px", "Dialog padding; `.btn-lg` side padding; page gutter from 1024px; gap above dialog buttons."),
    ("space-8", "32px", "Gap between large page blocks."),
    ("space-10", "40px", "Gap between page sections."),
    ("space-12", "48px", "Gap from a page intro to its content (`mt-12`)."),
    ("space-14", "56px", "Top and bottom padding of a page section on phones (`py-14`)."),
    ("space-24", "96px", "Top and bottom padding of a page section from 1024px (`lg:py-24`)."),
]

RADIUS = [
    ("radius-sm", "4px", "Focus outline of the logo link; small inline marks."),
    ("radius-md", "6px", "`.btn-sm`, tooltips, the role chip."),
    ("radius-lg", "8px", "`.btn`, `.field`, `.value-box`, `.menu-item`, `.nav-link`."),
    ("radius-xl", "12px", "`.menu` and toasts."),
    ("radius-2xl", "16px", "`.panel` and `.dialog`."),
    ("radius-full", "9999px", "`.pill`, `.toggle`, `.mode-switch`, avatars, live dots."),
]

SIZE = [
    ("size-toggle", "24px", "Height of `.toggle`."),
    ("size-pill", "28px", "Height of `.pill`; avatars and mode-switch buttons."),
    ("size-control-sm", "32px", "Height of `.btn-sm` (and width of `.btn-sm.btn-icon`)."),
    ("size-control", "40px", "Default height of `.btn`, `.field`, `.value-box` and `.tab`."),
    ("size-control-lg", "48px", "Height of `.btn-lg`: the one main action of an empty state."),
    ("size-header", "64px", "Height of the app header."),
]

def sh(alpha_dark, alpha_light, parts):
    d = ", ".join(p.format(c=f"rgba(0, 0, 0, {alpha_dark})") for p in parts)
    l = ", ".join(p.format(c=f"rgba(11, 30, 63, {alpha_light})") for p in parts)
    return d, l
SM = ["0 1px 3px 0 {c}", "0 1px 2px -1px {c}"]
LG = ["0 10px 15px -3px {c}", "0 4px 6px -4px {c}"]
XL = ["0 20px 25px -5px {c}", "0 8px 10px -6px {c}"]
X2 = ["0 25px 50px -12px {c}"]
tip = sh(0.3, 0.12, LG)
dlg = sh(0.5, 0.2, X2)
toast = sh(0.4, 0.16, X2)
SHADOW = [
    ("shadow-panel", "none", ", ".join(p.format(c="rgba(11, 30, 63, 0.04)") for p in SM),
     "`.panel` in light mode (Tailwind `shadow-sm shadow-shade/10`). Dark mode separates panels with a hairline only."),
    ("shadow-tip", tip[0], tip[1], "Tooltips (`shadow-lg shadow-shade/30`)."),
    ("shadow-menu", X2[0].format(c="rgba(0, 0, 0, 0.4)"), ", ".join(p.format(c="rgba(11, 30, 63, 0.1)") for p in XL),
     "`.menu` (dark `shadow-2xl shadow-shade/40`, light `shadow-xl shadow-shade/25`)."),
    ("shadow-toast", toast[0], toast[1], "Toasts (`shadow-2xl shadow-shade/40`)."),
    ("shadow-dialog", dlg[0], dlg[1], "`.dialog` (`shadow-2xl shadow-shade/50`)."),
]

tokens = {
    "name": "Smart GeoRisk",
    "version": 1,
    "meta": {"source": "platform", "paths": {"tokens": ["platform/src/styles.css"], "fonts": ["platform/assets/fonts"], "assets": ["platform/assets/img"]}, "synced": TODAY},
    "color": {
        "note": "Dark is the default mode. Names match the Tailwind v4 theme in src/styles.css, so `--color-sea` here is `bg-sea` there. Names describe a role, so in light mode `color-ice` is the dark text colour and `color-abyss` the light page.",
        "themes": [{"id": "dark", "name": "Dark"}, {"id": "light", "name": "Light"}],
        "tokens": [{"name": n, "value": {"dark": d, "light": l}, "usage": u} for n, d, l, u in COLORS],
    },
    "type": {"fonts": FONTS, "families": FAMILIES, "groups": TYPE_GROUPS},
    "spacing": {"note": "Tailwind's 4px scale (`--spacing: 0.25rem`). A token's number is the Tailwind step, with `_` for the point: `space-1_5` is `gap-1.5`, 6px.",
                "tokens": [{"name": n, "value": v, "usage": u} for n, v, u in SPACING]},
    "radius": {"note": "Tailwind v4's radius scale, same names.", "tokens": [{"name": n, "value": v, "usage": u} for n, v, u in RADIUS]},
    "shadow": {"note": "Only floating layers cast shadows. Shadow colour is `color-shade` at the strength each note gives.",
               "tokens": [{"name": n, "value": {"dark": d, "light": l}, "usage": u} for n, d, l, u in SHADOW]},
    "size": {"note": "Fixed heights of controls and the header.", "tokens": [{"name": n, "value": v, "usage": u} for n, v, u in SIZE]},
}

proj = SOURCE
proj.mkdir(parents=True, exist_ok=True)
(proj / "tokens.json").write_text(json.dumps(tokens, indent=2, ensure_ascii=False) + "\n")

# ── developers.md: copy-ready snippets generated from the same data ──
def up(h):  # keep hex uppercase in code, as in styles.css
    return h.upper() if h.startswith("#") else h
def short(n): return n[len("color-"):]

w = max(len(n) for n, *_ in COLORS)
ROLE = {"color-signature": "Signature Blue", "color-sea": "Sea Blue: primary actions", "color-electric": "Electric Cyan: focus, selection",
        "color-aqua": "Aqua Teal: approved, healthy", "color-ice": "text; hairlines and tints at low opacity", "color-abyss": "page background",
        "color-trench": "panels, dialogs", "color-hull": "menus, toasts, raised controls",
        "color-chocolate": "dark chocolate: warm brand ground", "color-warn": "waiting, warnings",
        "color-alert": "errors, destructive actions", "color-mist": "neutral metadata", "color-shade": "shadow colour",
        "color-risk-low": "geohazard risk: low", "color-risk-medium": "geohazard risk: medium",
        "color-risk-high": "geohazard risk: high", "color-risk-critical": "geohazard risk: critical"}
dark_vars = "\n".join(f"  --{n}: {up(d)};{' ' * (w - len(n))} /* {ROLE[n]} */" for n, d, l, u in COLORS)
light_vars = "\n".join(f"  --{n}: {up(l)};" for n, d, l, u in COLORS if l != d)
dark_restore = "\n".join(f"  --{n}: {up(d)};" for n, d, l, u in COLORS if l != d)
shadow_dark = "\n".join(f"  --{n}: {d};" for n, d, l, u in SHADOW)
shadow_light = "\n".join(f"  --{n}: {l};" for n, d, l, u in SHADOW)
radius_css = "\n".join(f"  --{n}: {v};" for n, v, u in RADIUS)
space_css = "\n".join(f"  --{n}: {v};" for n, v, u in SPACING)
size_css = "\n".join(f"  --{n}: {v};" for n, v, u in SIZE)

ts_dark = ",\n".join(f"    {short(n)}: '{up(d)}'" for n, d, l, u in COLORS)
ts_light = ",\n".join(f"    {short(n)}: '{up(l)}'" for n, d, l, u in COLORS)

def dtcg_colors(idx):
    return {short(c[0]): {"$type": "color", "$value": up(c[idx])} for c in COLORS}
dtcg = {
    "dark": {"color": dtcg_colors(1)},
    "light": {"color": dtcg_colors(2)},
    "global": {
        "spacing": {n.replace("space-", ""): {"$type": "dimension", "$value": v} for n, v, u in SPACING},
        "radius": {n.replace("radius-", ""): {"$type": "dimension", "$value": v} for n, v, u in RADIUS},
        "size": {n.replace("size-", ""): {"$type": "dimension", "$value": v} for n, v, u in SIZE},
        "font": {
            "sans": {"$type": "fontFamily", "$value": ["Archivo", "ui-sans-serif", "system-ui", "sans-serif"]},
            "mono": {"$type": "fontFamily", "$value": ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"]},
        },
    },
}

import re
dtcg_text = re.sub(r'\{\n\s+("\$type": [^\n]+),\n\s+("\$value": [^\n]+)\n\s+\}', r'{ \1, \2 }', json.dumps(dtcg, indent=2))
dtcg_text = re.sub(r'\[\n\s+([^\]]+?)\n\s+\]', lambda m: '[' + ' '.join(x.strip() for x in m.group(1).splitlines()) + ']', dtcg_text)
dev = f"""# For developers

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

@font-face {{
  font-family: "Archivo";
  src: url("/fonts/archivo-variable.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 62% 125%;
  font-display: swap;
}}
@font-face {{
  font-family: "JetBrains Mono";
  src: url("/fonts/jetbrains-mono-variable.woff2") format("woff2");
  font-weight: 100 800;
  font-display: swap;
}}

/* Dark-mode values. "static" keeps every variable in the CSS, so scripts can read them. */
@theme static {{
{dark_vars}
}}

@theme {{
  --font-sans: {FAMILIES['sans']};
  --font-mono: {FAMILIES['mono']};
}}

@layer base {{
  html {{ color-scheme: dark; }}
  [data-color-mode="light"] {{
    color-scheme: light;
{chr(10).join('  ' + l for l in light_vars.splitlines())}
  }}
  [data-color-mode="dark"] {{
    color-scheme: dark;
{chr(10).join('  ' + l for l in dark_restore.splitlines())}
    color: var(--color-ice);
  }}
  body {{ @apply bg-abyss font-sans text-ice antialiased; }}
}}
```

## Plain CSS variables (no Tailwind)

```css
:root,
[data-color-mode="dark"] {{
{dark_vars}
{shadow_dark}
}}

[data-color-mode="light"] {{
{light_vars}
{shadow_light}
}}

:root {{
  --font-sans: {FAMILIES['sans']};
  --font-mono: {FAMILIES['mono']};
{radius_css}
{size_css}
  /* spacing: Tailwind's 4px scale; space-1_5 = gap-1.5 = 6px */
{space_css}
}}
```

## TypeScript (canvas, D3, WebGL)

Canvas drawings can't read CSS variables, so maps and charts drawn on a canvas keep their own palette. Use this object and redraw when the mode changes.

```ts
export type ColorMode = 'dark' | 'light';

export const SMARTGEORISK_COLORS = {{
  dark: {{
{ts_dark},
  }},
  light: {{
{ts_light},
  }},
}} as const satisfies Record<ColorMode, Record<string, string>>;

// Live dots in light mode use a brighter teal than text-safe aqua.
export const LIVE_MARK_LIGHT = '#00A08E';

export const colorsFor = (mode: ColorMode) => SMARTGEORISK_COLORS[mode];
```

## Design-token JSON (W3C DTCG)

For Style Dictionary, or Tokens Studio if the team ever wants the same values in Figma. `dark` and `light` are token sets; `global` holds the values shared by both.

```json
{dtcg_text}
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
  (function () {{
    var m = null;
    try {{ m = localStorage.getItem('sgr.colorMode'); }} catch (e) {{}}
    document.documentElement.dataset.colorMode = m === 'light' ? 'light' : 'dark';
  }})();
</script>
```
"""
(proj / "developers.md").write_text(dev)
print("ok", len(json.dumps(tokens)), len(dev))
