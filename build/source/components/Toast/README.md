# Toast

A short message that confirms something happened, at the bottom centre of the screen; it leaves by itself after 3.2s.

## When to use

Results of the user's own actions ("Finding approved"), and background events worth a glance. Never for errors that need a decision (use **Dialog**) or that belong to a field (use the field's error).

## Tones

`toast-info` (`color-electric` icon), `toast-success` (`color-aqua` tick), `toast-alert` (`color-alert` icon). The text stays `color-ice`; only the icon carries the tone.

## Markup

```html
<div class="pointer-events-none fixed inset-x-4 bottom-6 z-[100] flex flex-col items-center gap-2" role="status" aria-live="polite">
  <div class="flex max-w-md items-start gap-3 rounded-xl border border-ice/10 bg-hull/95 px-4 py-3 text-sm text-ice shadow-2xl shadow-shade/40 backdrop-blur">
    <svg class="mt-px size-4 shrink-0 text-aqua" …>…</svg><span>Finding approved</span>
  </div>
</div>
```

## The consumer provides

One outlet per page (`role="status"`, `aria-live="polite"`) and a `toast(message, { tone, duration })` call: a small toast helper or service in whatever framework you use. Toasts rise 8px and fade in over 300ms.

Toasts are built from utilities only; there is no component class.
