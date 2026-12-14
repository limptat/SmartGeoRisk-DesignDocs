# Smart GeoRisk Design Docs

The Smart GeoRisk design system for developers in any frontend framework: design tokens, components and guidelines. Tailwind first, with a plain-CSS option.

## Put it online

The site is static: upload everything except `build/` to any web host (Netlify, Vercel, Cloudflare Pages, GitHub Pages, S3 or your own server). `index.html` is the home page. It needs no server code, database or build step on the host.

Visitors use the sun and moon buttons to see every token and component in light and dark mode, and click any colour, variable or code block to copy it.

## What's here

```
designDocs/
├─ index.html               the site: tokens, components, guidelines and code to copy
├─ sgr-design-kit.zip     the Smart GeoRisk Design Kit: every file a developer needs, in one download
├─ guidelines.md            the written guidelines as plain text
├─ llms.txt                 for Claude and other AI tools: what Smart GeoRisk is and where everything is
├─ llms-full.txt            for Claude and other AI tools: everything on the site in one plain-text file
├─ tailwind/
│  └─ styles.css            WITH TAILWIND v4: tokens, light mode and every component class, ready for any framework
├─ css/
│  ├─ sgr.css             WITHOUT TAILWIND: the same stylesheet compiled to plain CSS, one file to link
│  └─ tokens.css            WITHOUT TAILWIND: the tokens only, as CSS variables
├─ js/
│  └─ color-mode.js         dark and light mode: load it in <head>, before the stylesheet
├─ tokens/
│  ├─ sgr-colors.ts       colours for canvas, D3 and WebGL code (maps and charts)
│  ├─ tokens.json           every token with its usage note
│  └─ tokens.dtcg.json      W3C design-token format (Tokens Studio for Figma)
├─ fonts/                   Archivo and JetBrains Mono, variable woff2 (SIL Open Font License)
├─ img/                     logos and app icons (SVG and PNG), favicon and background images
└─ build/                   for maintainers: the scripts that make everything above (see build/README.md). Leave it out of the upload.
```

## For developers

The Smart GeoRisk Design Kit works in Angular, Gatsby, Laravel, Next.js, Nuxt, Qwik, React, SolidJS, Svelte, Vue or plain HTML. Start with **Download the Smart GeoRisk Design Kit** on the site.

Building with Claude? Give it the address of the site's `llms.txt`. In a project, put the kit's `CLAUDE.md` and `llms-full.txt` in the root, so Claude Code follows Smart GeoRisk on every task.

- **With Tailwind v4 (recommended):** use the kit's `tailwind/styles.css` as your main CSS file, as it is, and put its `fonts/` and `img/` in your static folder (`public/` in most frameworks). Tailwind finds your class names on its own.
- **Without Tailwind:** put the kit's `css/`, `fonts/` and `img/` side by side in your static folder and link `css/sgr.css`. The component classes work as they are.
- **Colour mode:** load `js/color-mode.js` in the `<head>`, before the stylesheet. It sets `data-color-mode="dark"` (default) or `"light"` on `<html>` and runs every mode switch.

Every component page has its code for HTML, React, Next.js, Gatsby, Vue, Nuxt, Angular, Svelte, SolidJS, Qwik and Laravel (pick one in the menu on any code example), its Tailwind source and its plain CSS.

## Keeping it in step

Everything outside `build/` is generated, last on 14 December 2026. To change it, edit the source and rebuild with `python3 build/build.py` (see `build/README.md`), then upload the site again. Don't edit the generated files by hand.
