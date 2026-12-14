# NavLink

The main navigation in the app header: full-height links, the current page in full-strength text with a 2px underline on the header's bottom edge.

## When to use

Only for the top-level product areas: Studies, Geohazards, Marine ops and Reports (proposed until the app pages are designed). Use the short labels at every width. For switching views inside a page, use **Tab**.

## Markup

```html
<header class="sticky top-0 z-40 flex h-16 items-center gap-3 border-b border-ice/[0.07] bg-abyss/85 px-4 backdrop-blur-md sm:gap-6 lg:px-6">
  <!-- logo -->
  <nav aria-label="Main" class="flex gap-1 self-stretch">
    <a href="/studies" class="nav-link">Studies</a>
    <a href="/geohazards" class="nav-link" aria-current="page">Geohazards</a>
    <a href="/marine-ops" class="nav-link">Marine ops</a>
  </nav>
</header>
```

## The consumer provides

The header (64px, `size-header`), and `aria-current="page"` on the current link. Most routers can set it for you: React Router `NavLink` and Vue Router `RouterLink` add it on their own, and Angular's `routerLinkActive` does with `ariaCurrentWhenActive="page"`. In SvelteKit, Astro or plain HTML, set it from the current URL.

## Look

16px medium, `color-ice` at 60% (light 72%). Hover: full text and a 20% underline. Current: full text, underline `color-electric` (dark) or `color-sea` (light). Focus outline sits inside the link.
