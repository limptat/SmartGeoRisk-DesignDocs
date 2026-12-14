# Building SmartGeoRisk Design Docs

Everything in `designDocs/` outside this folder is generated from the platform, which sits next to it (`SmartGeoRisk/platform/`). The process is the same as AIROV Design Docs. Rule: **whenever the platform changes, rebuild designDocs and update the local folder, both git repos and the platform and designDocs artifacts.**

## Rebuild

```bash
pip install markdown pygments          # once (and Node with npm, for the compiled CSS and logo PNGs)
python3 designDocs/build/build.py     # platform is found next to designDocs
```

## Setting it up

The build scripts get ported from `AIROV-DesignDocs/build/` once the platform has `src/styles.css` with its tokens and its logos in `assets/img/`. The brand-specific parts are written for SmartGeoRisk at that point:

| Step | Reads | Writes |
| --- | --- | --- |
| `build_tokens.py` | `platform/src/styles.css` + its own tables (usage notes, type, spacing, radius, shadow, size) | `source/tokens.json`, `source/developers.md` |
| `build_components.py` | its own component markup and guidelines, taken from the platform's pages | `source/components/<Name>/README.md` and `preview.html` |
| `build_css.py` | `platform/src/styles.css`, `platform/package.json` | `css/smartgeorisk.css`, `source/components/preview.css` |
| `build_logos.py` | `platform/assets/img` | one-colour wordmarks, app icons, favicon and PNGs in `img/` |
| `build_docs.py` | `source/`, `docs.css`, `docs.js`, `folder_readme.md`, the platform's styles, colour-mode script, fonts and images | `index.html`, `guidelines.md`, `llms.txt`, `llms-full.txt`, `README.md`, `tailwind/`, `css/tokens.css`, `js/`, `tokens/`, `fonts/`, `img/`, `smartgeorisk-design-kit.zip` |

`source/README.md` holds the written guidelines: brand, colour rules, type, states, logo and icons.
