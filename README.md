# SmartGeoRisk Design Docs

The SmartGeoRisk design system for developers in any frontend framework: design tokens, components and guidelines. It is Tailwind first, with a plain-CSS option, and is set up the same way as AIROV Design Docs.

## Status

Nothing has been generated yet. Everything here is built from the platform (the `SmartGeoRisk` repo) by the scripts in `build/`. The first build runs once the platform has its tokens, fonts and logos.

## What will be here

```
designDocs/
├─ index.html                    the site: tokens, components, guidelines and code to copy
├─ smartgeorisk-design-kit.zip   the SmartGeoRisk Design Kit: every file a developer needs, in one download
├─ guidelines.md                 the written guidelines as plain text
├─ llms.txt                      for Claude and other AI tools: what SmartGeoRisk is and where everything is
├─ llms-full.txt                 for Claude and other AI tools: everything on the site in one plain-text file
├─ tailwind/
│  └─ styles.css                 WITH TAILWIND v4: tokens, light mode and every component class
├─ css/
│  ├─ smartgeorisk.css           WITHOUT TAILWIND: the same stylesheet compiled to plain CSS
│  └─ tokens.css                 WITHOUT TAILWIND: the tokens only, as CSS variables
├─ js/
│  └─ color-mode.js              dark and light mode: load it in <head>, before the stylesheet
├─ tokens/
│  ├─ smartgeorisk-colors.ts     colours for canvas, D3 and WebGL code
│  ├─ tokens.json                every token with its usage note
│  └─ tokens.dtcg.json           W3C design-token format (Tokens Studio for Figma)
├─ fonts/                        the brand fonts, variable woff2
├─ img/                          logos and app icons (SVG and PNG), favicon and background images
└─ build/                        for maintainers: the scripts that make everything above (see build/README.md)
```

## Put it online

The site is static. Upload everything except `build/` to any web host. `index.html` is the home page.
