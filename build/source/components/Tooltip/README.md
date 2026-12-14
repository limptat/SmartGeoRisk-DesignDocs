# Tooltip

A short label that appears under an icon-only control on hover and keyboard focus, written in `data-tip`.

## When to use

Every icon-only button gets one, with the same words as its `aria-label`. Also for a one-line explanation of a compact control ("Auto-rank: rank the risk again after each change"). Never for information the user must read to finish a task.

## Markup

```html
<button type="button" class="btn btn-ghost btn-sm btn-icon"
        aria-label="Copy study ID" data-tip="Copy study ID">…</button>

<!-- Centred under a wide control -->
<button … data-tip="Fit the map to the study area" data-tip-center>Fit</button>
<!-- Opens upwards, for controls near the bottom edge -->
<button … data-tip="Clear log" data-tip-up>…</button>
```

## Look

`color-abyss` text on `color-ice` (light on dark, dark on light), 12px medium, `radius-md`, `shadow-tip`. It opens below the control, aligned to its right edge, 6px away. A disabled control shows no tooltip.
