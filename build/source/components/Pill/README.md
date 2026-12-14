# Pill

A status label: one or two words on a 10% tint of the status colour, with a 30% border. `.live-dot` adds a pulsing dot.

## When to use

- **`pill-live`** (`color-aqua`): running, approved, healthy. Add a `.live-dot` while something is running.
- **`pill-idle`**: nothing happening yet ("Not run yet").
- **`pill-warn`** (`color-warn`): waiting or needs attention ("Awaiting review").
- **`pill-alert`** (`color-alert`): failed ("Ingest failed").
- **Risk pills** (`pill-risk-low`, `pill-risk-medium`, `pill-risk-high`, `pill-risk-critical`): a geohazard's ranked risk, with a square `.risk-dot`. The square sets risk apart from the round status dot. Use them wherever a finding, a map cell or a study shows its risk, and in map legends.

## In the product

- **Findings** on the login risk map, and in every findings list: the risk pill beside the finding's name (*Shallow gas* · Critical), compact (`h-6 gap-1.5 px-2 text-xs`).
- **Run status** in the app header, after the nav (proposed): `pill-live` with a live dot and the count (*2 running*), or `pill-idle` *No runs in progress*.
- **Operating limits** in marine operations, compact (`h-6 px-2.5 text-xs`): *Within limits* (`pill-live`), *Near limit* (`pill-warn`) or *Over limit* (`pill-alert`) against the vessel's limits. Its `title` lists the limits.

## Markup

```html
<span class="pill pill-live"><span class="live-dot"></span>Running</span>
<span class="pill pill-warn">Awaiting review</span>

<!-- Geohazard risk -->
<span class="pill pill-risk-critical"><span class="risk-dot"></span>Critical</span>

<!-- Compact, on a card -->
<span class="pill pill-risk-high h-6 gap-1.5 px-2 text-xs"><span class="risk-dot"></span>High</span>
<span class="pill pill-alert h-6 px-2.5 text-xs" title="Operating limits: waves 2.5 m, wind 30 kn, current 2 kn">Over limit</span>
```

## Rules

- A pill always has words; colour is never the only signal.
- The live dot pulses a beacon ring every 2.4s; with reduced motion it stays still.
- In light mode the dot inside `pill-live` is `#00A08E`, brighter than the text (it is a mark, not text).

Contrast: in light mode `pill-live` text on its own tint is 3.97:1, under 4.5:1. That is the source value, kept and flagged; the other pills pass in both modes.
