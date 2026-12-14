# Panel

The basic container: a `color-trench` card with a 7% `color-ice` hairline and `radius-2xl` corners.

## When to use

Group one topic on a page: a step, a settings block, a study's details, a findings list. Panels sit on `color-abyss`. Don't nest panels; inside a panel, separate parts with a 1px `color-ice` 7–8% rule.

## Markup

```html
<section class="panel p-5">
  <h2 class="panel-title">Run the assessment</h2>
  <p class="mt-1 text-sm leading-relaxed text-ice/60">AI ranks each geohazard and links it to its evidence.</p>
</section>

<!-- Stat tiles: a small label (.eyebrow-stat) over a value in the logo colours -->
<dl class="grid grid-cols-2 gap-3 sm:grid-cols-4">
  <div class="panel px-4 py-3">
    <dt class="eyebrow-stat">Findings</dt>
    <dd class="mt-1 font-mono text-lg text-electric light:text-signature">42</dd>
  </div>
</dl>
```

## The consumer provides

Padding (`p-5`, 20px, is standard; `p-4` in tight side panels), a `.panel-title` heading (16px, 600) and the content. Secondary text inside is `color-ice` at 60–65%.

## Modes

Dark: border only, no shadow. Light: a 10% border and the faint `shadow-panel`.
