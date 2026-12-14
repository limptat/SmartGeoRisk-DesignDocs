# Tab

Switches between views of one panel: a row of text tabs on a hairline, the selected tab underlined.

## When to use

Views of the same thing: a finding's Evidence, Map and Audit trail. Not for page navigation (use **NavLink**).

## Markup

```html
<div role="tablist" aria-label="Finding" class="flex gap-5 border-b border-ice/[0.07] px-4">
  <button type="button" role="tab" class="tab" aria-selected="false" aria-controls="finding-evidence">Evidence</button>
  <button type="button" role="tab" class="tab" aria-selected="true" aria-controls="finding-audit">
    Audit trail <span class="rounded-full bg-ice/10 px-1.5 font-mono text-[11px]">14</span>
  </button>
</div>
<div id="finding-audit" role="tabpanel">…</div>
```

## The consumer provides

`role="tablist"` with an `aria-label`, `aria-selected` on each tab, the panels, and arrow-key movement between tabs. A count goes in a mono 11px chip after the label.

## Look

14px medium, `color-ice` at 55% (light 68%); hover and selected at full strength. The selected underline is 2px, `color-electric` in dark mode and `color-sea` in light, sitting on the list's bottom hairline.
