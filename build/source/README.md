Smart GeoRisk is ASH's offshore geohazard and marine operations platform, the *Decide* product in the ASH portfolio. AI extracts knowledge from survey and geotechnical reports, ranks geohazard risk and supports vessel and anchor planning, with a full audit trail. It is built for the GIS analyst, the geohazards specialist, the marine captain or engineer, and the operations manager. Tagline: **Decide on solid ground**. The visual direction is *Seabed Risk Intelligence*: a slate survey chart, bathymetric contours and hex-ranked risk, with the ASH blues for plans and signal. Personality: evidence-led, precise, calm, decisive, industrial. The product is dark by default, with a light mode for bright rooms and printed maps. Write the name in full: **Smart GeoRisk**. Never shorten it, and don't add “AI”. Smart GeoRisk is an ASH product and shares its component classes and token roles with AIROV.

Developers: the **For developers** section has every token as copy-ready Tailwind, CSS, TypeScript and DTCG JSON.

## Colour

- Dark mode is the default and the brand's home. Light mode swaps the same tokens under `data-color-mode="light"` on `<html>`; never write a separate light colour into a component.
- Token names describe a **role**, not a hue: `color-ice` is the text colour (near-white in dark mode, slate navy in light), `color-abyss` is the page (slate in dark, a cool paper white in light).
- Grounds, from back to front: `color-abyss` page → `color-trench` panels and dialogs → `color-hull` menus, toasts and raised controls.
- Text is `color-ice`. Secondary text is `color-ice` at reduced opacity: 70% for supporting lines, 60–65% for paragraphs, 50–55% for metadata. In light mode, use 72% or more for anything under 24px so it stays at least 4.5:1.
- Hairlines and tints are `color-ice` at low opacity, never a grey: 7% panel borders, 8–10% control borders, 14% field borders; 3–6% fills on quiet buttons, 10% when pressed.
- One primary action per view, in `color-sea` with a white label.
- `color-electric` is for focus, selection, signal and plans drawn on the map (the anchor pattern). `color-aqua` means approved or healthy. `color-warn` means waiting or caution. `color-alert` means error or destructive.
- **Geohazard risk has its own scale**: `color-risk-low`, `color-risk-medium`, `color-risk-high` and `color-risk-critical`. Use it for risk and nothing else, and never use `color-alert` for risk: an error is not a hazard. Risk always comes with its word (*Low*, *Medium*, *High*, *Critical*); colour is never the only signal.
- On maps, risk cells fill with their colour at 12% (low), 18% (medium), 26% (high) and 42% (critical), with a stronger outline, so higher risk reads first.
- Status pills put the status colour on a 10% tint of itself with a 30% border (`.pill-live`, `.pill-warn`, `.pill-alert`); risk pills do the same with a square dot (`.pill-risk-*`, `.risk-dot`).
- `color-signature` (ASH Signature Blue) carries the brand in large moments, such as the depth behind the login map. It is too dark for text in dark mode.
- Live dots in light mode are `#00A08E`, a brighter teal than text-safe `color-aqua`: they are marks, not text (3.27:1 on white).

## Type

- Two families, the same as AIROV: **Archivo** (`--font-sans`) for everything, **JetBrains Mono** (`--font-mono`) for machine values: IDs, keys, survey references (*SBP line 14*), report sections (*GI report §4.2*), coordinates and measurements. Both are variable fonts in `fonts/`.
- Archivo's width axis echoes the wide Smart GeoRisk wordmark: set `type-display` at `font-stretch: 125%`, `type-page-title` and `type-brand-title` at 112%. Everything else stays at 100%.
- Weights: 400 for reading, 500 for labels and navigation, 600 for buttons and headings.
- Headlines tighten slightly (`-0.01em`; `-0.025em` for `type-display`) and use line height 1.25 or less.
- UI text is 14px (`type-body`); labels and pills 13px; metadata 12px. Paragraphs of explanation take line height 1.625.
- Mono values are never truncated silently: wrap keys with `break-all` or truncate with a copy button next to them.

## Space, size and shape

- Everything sits on a 4px grid (the `space-*` tokens are Tailwind's steps).
- Controls share fixed heights: `size-control` 40px for buttons, fields, value boxes and tabs; `size-control-sm` 32px in dense toolbars; `size-control-lg` 48px for the one main action of a form or an empty state, and the login fields. The app header is `size-header`, 64px.
- Panels pad `space-5`; dialogs `space-6`. Pages use a `space-4` gutter on phones and `space-6` from 1024px.
- Corners grow with the size of the surface: `radius-md` small controls and tooltips, `radius-lg` buttons and fields, `radius-xl` menus, toasts and findings on the map, `radius-2xl` panels and dialogs, `radius-full` pills, toggles, avatars and dots. The risk dot is the one small square (2px corners).
- The layout works from 360px wide. Map views are built for large screens.

## Surfaces and elevation

- In dark mode, depth comes from the three grounds and hairlines, not shadows. Panels have a 7% `color-ice` border and no shadow.
- Only floating layers cast shadows: `shadow-tip`, `shadow-menu`, `shadow-toast`, `shadow-dialog`. In light mode panels get the faint `shadow-panel`.
- Findings and legends on a map are floating layers: `color-trench` at 85% with a backdrop blur, a 10% border and `shadow-xl`.
- Dialogs dim the page with `color-abyss` at 72% and a 4px blur (light mode: slate navy at 32%).
- Toasts and the sticky header are slightly translucent (`color-hull` at 95%, `color-abyss` at 85%) with a backdrop blur.

## States

- **Focus**: every interactive element shows a solid 2px `color-electric` outline with a 2px offset on keyboard focus (`:focus-visible`). Fields show focus with a `color-electric` border and a 4px ring at 15%.
- **Hover**: raise the fill or text one step (`color-ice` 6% → 10% fill; 60% → 100% text). Primary buttons go to `#0A78F2` on hover and `#0560C9` when pressed.
- **Current / selected**: full-strength text plus a 2px underline, `color-electric` in dark mode and `color-sea` in light (`.nav-link`, `.tab`). A selected card (a demo seat) gets a `color-electric` border and a Sea Blue tint.
- **Disabled**: 50% opacity and a not-allowed cursor. A disabled button shows no tooltip.
- **Invalid**: `color-alert` border and ring, with the message in words below the field. A wrong password shows one message above the form and clears the password.
- **On / off**: `.toggle` turns `color-aqua` with the knob on the right.
- **AI proposes, people approve**: an AI result waiting for review says so in words, in `color-electric` (*Suggested: shift 60 m north*); an approved one gets a `color-aqua` tick and who approved it (*Approved by geohazards specialist*).

## Logo

- Use the files on this page; never redraw or recolour them yourself. On white and light grounds use the colour logo `sgr-logo` (the symbol in Electric Cyan and Sea Blue, the wordmark in Sea Blue); on Signature Blue and dark grounds the reversed one, `sgr-logo-reversed` (the symbol in near-white and Electric Cyan, the wordmark in Electric Cyan).
- Use the one-colour logos only where colour isn't possible: `sgr-logo-black` on light grounds, `sgr-logo-white` on dark grounds and photos.
- For app icons, profile pictures and avatars, use the `sgr-icon` files: the symbol alone on a transparent square, in colour, reversed, black or white. Don't add a circle or rounded corners; the app store, the OS or the avatar slot applies its own shape.
- Every file comes as SVG (for screens and code) and PNG (for documents, slides and places that don't take SVG).
- The logo stacks *Smart* over *GeoRisk*, so it is compact: 64px tall on the login page (48px on phones). Where the full logo won't fit, show the symbol alone (`sgr-symbol-reversed.svg` dark, `sgr-symbol.svg` light).
- Swap logos with the mode by placing both and toggling with `.logo-for-dark` / `.logo-for-light`.
- `favicon.svg` is the symbol on a transparent square, for browser tabs.

## Iconography

- Line icons on a 24px grid, 2px stroke, round caps and joins, no fill, drawn inline as SVG with `stroke="currentColor"` so they take the text colour. They come from Lucide (lucide.dev, ISC License): take any new icon from Lucide, so it matches.
- Default size 16px (`size-4`) beside 13–14px text, 18–20px in large buttons. A confirmation tick uses a 2.5px stroke.
- A solid glyph only where a shape must read at a glance: the play triangle in "Run assessment".
- Icon-only buttons always have an `aria-label` and a tooltip with the same words (`data-tip`).
- The four seats have their own icons: layers (GIS analyst), triangle-alert (geohazards specialist), anchor (marine captain / engineer) and gauge (operations manager).
