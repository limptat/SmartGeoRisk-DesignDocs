# ValueBox

A read-only machine value in mono type, with ghost icon buttons to copy or reveal it.

## When to use

Study IDs, API keys, survey line names, coordinates: anything the user copies into another tool, such as ArcGIS. Never for editable input (use **Field**).

## Markup

```html
<span class="field-label" id="key-label">API key</span>
<div class="value-box mt-1.5">
  <span class="min-w-0 flex-1 break-all" aria-labelledby="key-label">…</span>
  <button type="button" class="btn btn-ghost btn-sm btn-icon" aria-pressed="false"
          aria-label="Show API key" data-tip="Show key">…eye icon…</button>
  <button type="button" class="btn btn-ghost btn-sm btn-icon"
          aria-label="Copy API key" data-tip="Copy API key">…copy icon…</button>
</div>
```

## The consumer provides

A label, the value, and the buttons. Secrets (API keys) are hidden by default with a Show button (`aria-pressed`). Long keys wrap with `break-all`; addresses truncate. After a copy, the icon turns into a `color-aqua` tick for 1.6s and the label and tooltip say "Copied".
