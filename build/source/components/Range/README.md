# Range

A slider for a value on a scale, such as the opacity of the risk layer on the study map. A 6px track filled in `color-sea` up to the thumb, and a 16px Sea Blue thumb with a white ring.

## Markup

```html
<label class="flex items-center gap-3 text-xs text-ice/60">
  <span class="shrink-0">Opacity</span>
  <input type="range" class="range" min="10" max="100" step="5" value="70"
         style="--value: 66.7%" aria-label="Risk layer opacity" />
  <span class="w-9 shrink-0 text-right font-mono text-ice/70">70%</span>
</label>
```

## The consumer provides

`--value`, the filled share of the track, kept in step on `input`: `(value − min) / (max − min) × 100%`. Show the current value as text beside the slider, in mono. The native input gives keyboard support (arrow keys, Home, End).
