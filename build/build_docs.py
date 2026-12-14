"""Smart GeoRisk design tokens — docs-style site (top bar, sidebar, one page per topic, On this page, search).
Run through build.py. Reads build/source and ../platform; writes the designDocs folder in place."""
import base64, html, json, pathlib, re, shutil, sys
import markdown
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

import datetime
HERE = pathlib.Path(__file__).resolve().parent
DS = HERE / "source"
PLATFORM = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent / "platform"
SRC = PLATFORM / "assets" / "img"
FONTS = PLATFORM / "assets" / "fonts"
OUT = HERE.parent
_d = datetime.date.today()
TODAY_SHORT = f"{_d.day} {_d.strftime('%b %Y')}"
TODAY_LONG = f"{_d.day} {_d.strftime('%B %Y')}"
for d in ("tokens", "tailwind", "css", "fonts", "img"): (OUT / d).mkdir(parents=True, exist_ok=True)

T = json.loads((DS / "tokens.json").read_text())
T["color"]["note"] = T["color"]["note"].replace("theme in src/styles.css", "theme in `tailwind/styles.css`")   # the file developers get, not the prototype's
esc = html.escape
def md(text): return markdown.markdown(text, extensions=["tables", "fenced_code"]).replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
def md_inline(text):
    h = md(text).strip()
    return h[3:-4] if h.startswith("<p>") and h.endswith("</p>") and h.count("<p>") == 1 else h
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# ── contrast ────────────────────────────────────────────────────────────────
def rgb(v, over=(1, 1, 1)):
    v = v.strip()
    if v.startswith("#"):
        h = v[1:]; h = "".join(c * 2 for c in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    n = [float(x) for x in re.findall(r"[\d.]+", v)]; a = n[3] if len(n) > 3 else 1
    return tuple(c / 255 * a + o * (1 - a) for c, o in zip(n[:3], over))
def lum(c):
    f = lambda x: x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def ratio(a, b):
    la, lb = lum(a), lum(b); return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
def ink_for(v):
    c = rgb(v); return "#020a1c" if ratio(c, rgb("#020a1c")) >= ratio(c, (1, 1, 1)) else "#ffffff"
COL = {t["name"]: t for t in T["color"]["tokens"]}
def cval(n, m): v = COL[n]["value"]; return v[m] if isinstance(v, dict) else v
def hexu(v): return v.upper() if v.startswith("#") else v

# ── files for developers (same as before) ───────────────────────────────────
dev_md = (DS / "developers.md").read_text()
blocks = re.findall(r"```(\w+)\n(.*?)```", dev_md, re.S)
css_blocks = [b for lang, b in blocks if lang == "css"]
TAILWIND, PLAIN = css_blocks[0], css_blocks[1]
TS = next(b for lang, b in blocks if lang == "ts")
DTCG = next(b for lang, b in blocks if lang == "json")
CLASSREF = re.search(r"## Which class uses which token\n\n(.*?)\n\n## ", dev_md, re.S).group(1)

(OUT / "tokens/tokens.json").write_text((DS / "tokens.json").read_text())
STYLES = (PLATFORM / "src" / "styles.css").read_text()

# ded ships a framework-neutral copy of platform's stylesheet: same tokens and classes, but its own header,
# Tailwind's automatic source detection instead of platform's @source paths, and font and image URLs
# that point at the app's static folder (/fonts/, /img/). Every change below is checked; a miss is printed.
DED_HEADER = """/* ──────────────────────────────────────────────────────────────────────────
   Smart GeoRisk — design tokens and shared components (Tailwind CSS v4)

   Use this file as your app's main CSS file, in any framework: React,
   Next.js, Gatsby, Vue, Nuxt, Angular, Svelte, SolidJS, Qwik, Laravel, or
   plain HTML with the Tailwind CLI.
   Put fonts/ and img/ in your static folder (public/ in most frameworks):
   the font and image URLs below point there.

   Colour modes: dark (default) and light. Set data-color-mode="dark" | "light"
   on <html>; the colour tokens below are swapped under that attribute, so
   every bg-*, text-*, border-* utility follows the mode without extra classes.
   Put data-color-mode="dark" on an element to keep it dark in light mode
   (a dark basemap, say).
   Use the light: variant for the rare one-off tweak (e.g. light:bg-sea/10).
   ────────────────────────────────────────────────────────────────────────── */"""
DED_IMPORT = """@import "tailwindcss";

/* Tailwind finds the class names in your project on its own. To add a folder
   it skips, such as a component package in node_modules: @source "../path"; */"""
def for_ded(css):
    out = css
    def sub(pattern, repl, what, flags=0):
        nonlocal out
        new, n = re.subn(pattern, repl, out, flags=flags)
        if n: out = new
        else: print(f"NOTE  tailwind/styles.css: {what} not found in platform's styles.css, left as it is")
    sub(r"\A/\* ─+.*?─+ \*/", lambda m: DED_HEADER, "the header comment", re.S)
    sub(r'@import "tailwindcss" source\(none\);\s*(?:@source [^;]+;\s*)+', lambda m: DED_IMPORT + "\n\n", "the @import and @source lines")
    sub(r'/\* Fonts are self-hosted[^*]*\*/', "/* Fonts are self-hosted. The URLs assume fonts/ is in your static folder; change them if it isn't. */", "the font comment")
    sub(r'url\("\.\./fonts/', 'url("/fonts/', "font URLs")
    if 'url("../img/' in out: sub(r'url\("\.\./img/', 'url("/img/', "image URLs")   # Smart GeoRisk's stylesheet has no images yet
    sub(r" Wired up by theme\.js\.", "", "the theme.js note")
    sub(r"app\.js handles keys and closing", "your code handles keys and closing", "the app.js note")
    return out
STYLES = for_ded(STYLES)

# ded's mode script is platform's assets/js/theme.js itself, with a framework-neutral header.
MODE_JS_SRC = (PLATFORM / "assets" / "js" / "theme.js").read_text()
def js_for_ded(js):
    out = js
    def sub(pattern, repl, what, flags=0):
        nonlocal out
        new, n = re.subn(pattern, repl, out, flags=flags)
        if n: out = new
        else: print(f"NOTE  js/color-mode.js: {what} not found in platform's theme.js, left as it is")
    sub(r"the colour tokens in\n\s*src/styles\.css follow that attribute", "the Smart GeoRisk stylesheet's colour\n   tokens follow that attribute", "the stylesheet path")
    sub(r"\n   Angular mapping\n.*?(?=\n   ─)", lambda m: (
        "\n   In any framework: SmartGeoRisk.colorMode.set('light' | 'dark'), .toggle() and .get().\n"
        "   SmartGeoRisk.colorMode.subscribe(fn) calls fn(mode) on every change, e.g. to redraw\n"
        "   canvas, D3 or WebGL drawings; it returns a function that unsubscribes."), "the Angular mapping", re.S)
    return out
MODE_JS = js_for_ded(MODE_JS_SRC)
(OUT / "js").mkdir(exist_ok=True)
(OUT / "js/color-mode.js").write_text(MODE_JS)
(OUT / "tailwind").mkdir(exist_ok=True)
(OUT / "tailwind/styles.css").write_text(STYLES)
(OUT / "css/tokens.css").write_text("/* Smart GeoRisk tokens as CSS variables only, for projects without Tailwind that want the colours, fonts and\n   sizes but not the component classes. Dark is the default; light applies under data-color-mode=\"light\". */\n\n" + PLAIN)
PLAIN_CSS = (OUT / "css/sgr.css").read_text() if (OUT / "css/sgr.css").exists() else ""   # made by build_css.py
(OUT / "tokens/sgr-colors.ts").write_text("// Smart GeoRisk colours for canvas, D3 and WebGL code, which can't read CSS variables.\n\n" + TS)
(OUT / "tokens/tokens.dtcg.json").write_text(DTCG)
# The live previews are drawn by platform's own CSS (preview.css, compiled by build_css.py), plus
# bundle.css: a small base reset and the preview layout. Neither is a deliverable.
preview_css = (DS / "components/bundle.css").read_text()
site_comp_css = (DS / "components/preview.css").read_text()
site_comp_css = re.sub(r"@font-face\s*\{[^}]*\}\s*", "", site_comp_css)   # the page loads its own fonts
site_comp_css = site_comp_css.replace('url("../img/', 'url("img/')
for f in ("archivo-variable.woff2", "jetbrains-mono-variable.woff2"): shutil.copy(FONTS / f, OUT / "fonts" / f)
LOGOS = ["sgr-logo.svg", "sgr-logo-reversed.svg", "sgr-symbol.svg", "sgr-symbol-reversed.svg"]
FROM_LOGOS = ["favicon.svg"]   # made by build_logos.py from platform's file (transparent), so not copied here
IMAGERY = []   # no background images yet: the login seabed relief is inline SVG in platform/login.html
for f in LOGOS + IMAGERY: shutil.copy(SRC / f, OUT / "img" / f)
for f in sorted(x.name for x in SRC.iterdir() if x.is_file() and x.name not in LOGOS + IMAGERY + FROM_LOGOS and not x.name.startswith(".")):
    print(f"NOTE  platform/assets/img/{f} is new: add it to LOGOS or IMAGERY in build_docs.py (and a note in source/assets) to publish it")   # same flat folder as platform, so the stylesheets' ../img/ paths work
(OUT / "README.md").write_text((HERE / "folder_readme.md").read_text().replace("{DATE}", TODAY_LONG))
def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
# The page loads its fonts and logos as files, so a browser caches them across visits.
FONT_FACES = ('@font-face{font-family:"Archivo";src:url("fonts/archivo-variable.woff2") format("woff2");font-weight:100 900;font-stretch:62% 125%;font-display:swap}\n'
              '@font-face{font-family:"JetBrains Mono";src:url("fonts/jetbrains-mono-variable.woff2") format("woff2");font-weight:100 800;font-display:swap}\n')
def svg_uri(f): return f"img/{f}"

# ── small parts ─────────────────────────────────────────────────────────────
def icon(body, sw="2"):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'
I_COPY = icon('<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>')
I_SUN = icon('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>')
I_MOON = icon('<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>')
I_SEARCH = icon('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>')
I_MENU = icon('<path d="M4 7h16M4 12h16M4 17h16"/>')
I_CLOSE = icon('<path d="M18 6 6 18M6 6l12 12"/>')
I_FILE = icon('<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>')
I_OPEN = icon('<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>')
I_DOWNLOAD = icon('<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>')
I_LEFT = icon('<path d="m15 18-6-6 6-6"/>')
I_RIGHT = icon('<path d="m9 18 6-6-6-6"/>')
I_HASH = icon('<path d="M4 9h16M4 15h16M10 3 8 21M16 3l-2 18"/>')

def copy_btn(text, label):
    return (f'<button type="button" class="btn btn-ghost btn-sm btn-icon" data-copy="{esc(text)}" '
            f'aria-label="{esc(label)}" data-tip="{esc(label)}">{I_COPY}</button>')

FMT = HtmlFormatter(nowrap=True)
LEX = {"html": ["html"], "css": ["css"], "ts": ["typescript"], "json": ["json"], "bash": ["bash"], "text": ["text"],
       "js": ["javascript"], "jsx": ["jsx", "html"], "tsx": ["tsx", "jsx", "html"], "vue": ["vue", "html"], "svelte": ["html"], "blade": ["html"]}
def lexer(lang):
    for name in LEX.get(lang, ["text"]):
        try: return get_lexer_by_name(name)
        except Exception: pass
    return get_lexer_by_name("text")
def hl(code, lang):
    return highlight(code.rstrip("\n"), lexer(lang), FMT).rstrip("\n")

_win = [0]
# Frameworks for the code picker. Every example with markup has one version for each, chosen from the menu in
# its code window; the choice applies across the site and is remembered (docs.js).
FRAMEWORKS_PICK = sorted([("html", "HTML"), ("react", "React"), ("next", "Next.js"), ("gatsby", "Gatsby"), ("vue", "Vue"), ("nuxt", "Nuxt"),
                          ("angular", "Angular"), ("svelte", "Svelte"), ("solid", "SolidJS"), ("qwik", "Qwik"), ("laravel", "Laravel")],
                         key=lambda f: f[1].lower())   # alphabetical in the menu; HTML stays the default

def code_window(tabs, label=None, variants=None, variants_label="Markup"):
    """tabs: list of (label, lang, code). variants: {framework key: (lang, code)} for a first tab whose code
    follows the framework picker. A dark code window with tabs and a copy button."""
    _win[0] += 1; w = _win[0]
    if variants: tabs = [(variants_label, None, None)] + list(tabs)
    if len(tabs) == 1 and label is None: label = tabs[0][0]
    head = ""
    if len(tabs) > 1:
        head = '<div class="cw-tabs" role="tablist" aria-label="Code">' + "".join(
            f'<button type="button" role="tab" class="tab" id="cw{w}-t{i}" aria-controls="cw{w}-p{i}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{esc(t[0])}</button>'
            for i, t in enumerate(tabs)) + "</div>"
    else:
        head = f'<span class="cw-label">{esc(label)}</span>'
    def body(i, lang, code):
        if i == 0 and variants:
            return "".join(f'<div class="cw-variant" data-fw="{k}"{"" if k == "html" else " hidden"}><pre tabindex="0"><code class="hl">{hl(variants[k][1], variants[k][0])}</code></pre></div>'
                           for k, _ in FRAMEWORKS_PICK)
        return f'<pre tabindex="0"><code class="hl">{hl(code, lang)}</code></pre>'
    panes = "".join(
        f'<div class="cw-pane" role="{"tabpanel" if len(tabs) > 1 else "region"}" id="cw{w}-p{i}" '
        f'{"aria-labelledby" if len(tabs) > 1 else "aria-label"}="{f"cw{w}-t{i}" if len(tabs) > 1 else esc(label) + " code"}"{"" if i == 0 else " hidden"}>'
        + body(i, lang, code) + '</div>'
        for i, (_, lang, code) in enumerate(tabs))
    picker = ""
    if variants:
        picker = (f'<select class="cw-fw" data-fw-select data-pane="cw{w}-p0" aria-label="Framework">'
                  + "".join(f'<option value="{k}">{esc(n)}</option>' for k, n in FRAMEWORKS_PICK) + '</select>')
    return (f'<div class="code-window" data-color-mode="dark"><div class="cw-head">{head}<div class="cw-actions">{picker}'
            f'<button type="button" class="btn btn-ghost btn-sm btn-icon cw-copy" aria-label="Copy code" data-tip="Copy code">{I_COPY}</button></div></div>{panes}</div>')

# HTML → JSX, for the React tab on component pages. The component examples are plain HTML (Vue, Svelte,
# Angular and Astro templates take them as they are); React needs a few attribute names changed.
JSX_ATTR = {"class": "className", "for": "htmlFor", "tabindex": "tabIndex", "autocomplete": "autoComplete",
            "autofocus": "autoFocus", "readonly": "readOnly", "maxlength": "maxLength", "colspan": "colSpan",
            "rowspan": "rowSpan", "stroke-width": "strokeWidth", "stroke-linecap": "strokeLinecap",
            "stroke-linejoin": "strokeLinejoin", "fill-rule": "fillRule", "clip-rule": "clipRule"}
VOID = {"input", "img", "br", "hr", "meta", "link", "source", "col", "area", "wbr"}
TAG_RE = re.compile(r"<!--(.*?)-->|<(/?)([a-zA-Z][\w-]*)((?:\"[^\"]*\"|'[^']*'|[^'\">])*?)(/?)>", re.S)
ATTR_RE = re.compile(r"""(\s+)([^\s=/>"']+)((?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>"']+))?)""")
QWIK_ATTR = {k: v for k, v in JSX_ATTR.items() if k not in ("class", "for")}
JSX_NUMBER = {"tabIndex", "maxLength", "colSpan", "rowSpan"}   # numbers in JSX: tabIndex={-1}
def html_to_jsx(h, react=True, attr_map=None):
    out, pos, depth, roots = [], 0, 0, 0
    for m in TAG_RE.finditer(h):
        text = h[pos:m.start()]
        if depth == 0 and text.strip(): roots += 1
        out.append(text); pos = m.end()
        if m.group(1) is not None:
            if depth == 0: roots += 1
            out.append("{/* " + m.group(1).strip() + " */}"); continue
        close, tag, attrs, selfclose = m.group(2), m.group(3), m.group(4), m.group(5)
        if close:
            depth -= 1; out.append(m.group(0)); continue
        if depth == 0: roots += 1
        amap = attr_map if attr_map is not None else (JSX_ATTR if react else {})
        def rename(a):
            name = amap.get(a.group(2).lower(), a.group(2)); val = a.group(3)
            num = re.fullmatch(r'\s*=\s*"(-?\d+)"', val)
            if name in JSX_NUMBER and num: val = "={" + num.group(1) + "}"
            return a.group(1) + name + val
        if amap: attrs = ATTR_RE.sub(rename, attrs)   # names only, never values (bar numbers)
        if tag.lower() in VOID or selfclose:
            out.append(f"<{tag}{attrs.rstrip()} />")
        else:
            depth += 1; out.append(f"<{tag}{attrs}>")
    out.append(h[pos:])
    jsx = "".join(out).strip("\n")
    if roots > 1:
        jsx = "<>\n" + "\n".join(("  " + l) if l.strip() else "" for l in jsx.split("\n")) + "\n</>"
    return jsx + "\n"

def _indent(t, n):
    return "\n".join((" " * n + l) if l.strip() else "" for l in t.strip("\n").split("\n"))
def kebab(n): return re.sub(r"(?<!^)(?=[A-Z])", "-", n).lower()
def fw_variants(n, h):
    """One version of an example's markup per framework. n: component name (Toggle, NavLink…), h: its HTML."""
    cls, kb = n + "Example", kebab(n) + "-example"
    jsx = _indent(html_to_jsx(h), 4)
    return {
        "html": ("html", h),
        "react": ("jsx", f"export function {cls}() {{\n  return (\n{jsx}\n  );\n}}\n"),
        "next": ("tsx", f"// app/components/{cls}.tsx\nexport default function {cls}() {{\n  return (\n{jsx}\n  );\n}}\n"),
        "gatsby": ("jsx", f"// src/components/{kb}.jsx\nexport default function {cls}() {{\n  return (\n{jsx}\n  );\n}}\n"),
        "vue": ("vue", html_to_vue(h)),
        "nuxt": ("vue", f"<!-- components/{cls}.vue -->\n" + html_to_vue(h)),
        "angular": ("ts", "import { Component } from '@angular/core';\n\n@Component({\n" f"  selector: 'app-{kb}',\n  template: `\n{_indent(h, 4)}\n  `,\n}})\nexport class {cls} {{}}\n"),
        "svelte": ("svelte", f"<!-- {cls}.svelte -->\n{h}"),
        "solid": ("jsx", f"export function {cls}() {{\n  return (\n{_indent(html_to_jsx(h, react=False), 4)}\n  );\n}}\n"),
        "qwik": ("tsx", "import { component$ } from '@builder.io/qwik';\n\n" f"export const {cls} = component$(() => {{\n  return (\n{_indent(html_to_jsx(h, attr_map=QWIK_ATTR), 4)}\n  );\n}});\n"),
        "laravel": ("blade", f"{{{{-- resources/views/components/{kb}.blade.php: use it as <x-{kb} /> --}}}}\n{h}"),
    }

def html_to_vue(h):
    """The Vue tab: the same HTML as a single-file component's template (Vue takes it as it is)."""
    body = h.strip("\n")
    return "<template>\n" + "\n".join(("  " + l) if l.strip() else "" for l in body.split("\n")) + "\n</template>\n"

def wrap_md_code(h):
    """markdown fenced code → code windows."""
    def rep(m):
        lang = (m.group(1) or "text"); code = html.unescape(m.group(2))
        return code_window([({"css": "CSS", "html": "HTML", "ts": "TypeScript", "json": "JSON"}.get(lang, lang.upper()), lang, code)])
    return re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', rep, h, flags=re.S)

def table(head, rows, cls="", wrap=True):
    th = "".join(f'<th scope="col">{h}</th>' for h in head)
    body = "".join("<tr>" + "".join(c if c.startswith("<th") else f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    t = f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'
    return f'<div class="table-wrap">{t}</div>' if wrap else t

# ── component CSS extraction (for the CSS tab) ──────────────────────────────
def css_blocks_of(css):
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0: break
        sel = css[i:j]; depth, k = 1, j + 1
        while depth and k < n:
            depth += {"{": 1, "}": -1}.get(css[k], 0); k += 1
        out.append((sel.strip(), css[i:k].strip())); i = k
    return out

def tw_rules(css):
    """Every rule in @layer components (and loose top-level rules) of platform/src/styles.css,
    with the comment lines directly above it, as (selector, start, end, text)."""
    out = []
    def line_start(pos): return css.rfind("\n", 0, pos) + 1
    def with_comments(pos):
        b = line_start(pos)
        while b > 0:
            prev_end = b - 1
            prev_start = line_start(prev_end)
            line = css[prev_start:prev_end].strip()
            if not line.endswith("*/"): break
            c = css.rfind("/*", 0, prev_end)
            cs = line_start(c)
            if css[cs:c].strip(): break
            b = cs
        return b
    def walk(lo, hi):
        i = lo
        while i < hi:
            if css.startswith("/*", i): i = css.index("*/", i) + 2; continue
            if css[i].isspace(): i += 1; continue
            j = css.find("{", i); k = css.find(";", i)
            if j < 0 or j >= hi: break
            if 0 <= k < j: i = k + 1; continue
            sel = css[i:j].strip(); depth, e = 1, j + 1
            while depth: depth += {"{": 1, "}": -1}.get(css[e], 0); e += 1
            if sel.startswith("@layer components"): walk(j + 1, e - 1)
            elif not sel.startswith("@"):
                b = with_comments(i)
                out.append((sel, b, e, css[b:e]))
            i = e
    walk(0, len(css))
    return out
def _dedent(block):
    ind = min((len(l) - len(l.lstrip()) for l in block.splitlines() if l.strip()), default=0)
    return "\n".join(l[ind:] for l in block.splitlines())
TW_RULES = tw_rules(STYLES)
def plain_for(keys):
    """The compiled rules for these classes from css/sgr.css (no comments there)."""
    if not PLAIN_CSS: return ""
    pats = [re.compile(re.escape(k) + r"(?![\w-])") for k in keys]
    return "\n".join(_dedent(t) for sel, b, e, t in tw_rules(PLAIN_CSS) if any(p.search(sel) for p in pats))
def tw_for(keys):
    pats = [re.compile(re.escape(k) + r"(?![\w-])") for k in keys]
    picked = [(b, e, t) for sel, b, e, t in TW_RULES if any(p.search(sel) for p in pats)]
    text, last = "", None
    for b, e, t in picked:   # keep the source's own spacing between neighbouring rules
        if last is not None:
            gap = STYLES[last:b]
            text += "\n" if (not gap.strip() and gap.count("\n") <= 1) else "\n\n"
        text += _dedent(t); last = e
    return text


# ── page model ──────────────────────────────────────────────────────────────
PAGES = []   # dict(id, group, title, intro, sections=[(id, title, html, subs)])
SEARCH = []  # dict(t, s, h, k)
def page(pid, group, title, intro, sections, nav_title=None, extra="", eyebrow=None, top="", hide_title=False):
    PAGES.append(dict(id=pid, group=group, title=title, nav=nav_title or title, intro=intro, sections=sections, extra=extra, eyebrow=eyebrow or group, top=top, hide_title=hide_title))
    SEARCH.append(dict(t=title, s=group, h=pid, k=""))
    for sid, st, _, subs in sections:
        if st: SEARCH.append(dict(t=st, s=f"{group} › {title}", h=sid, k=""))

def sec(pid, title, body, subs=None):
    return (f"{pid}-{slug(title) or 'intro'}", title, body, subs or [])

readme = (DS / "README.md").read_text()
rest = readme[readme.index("## "):]
LEAD = "Smart GeoRisk is ASH's offshore geohazard and marine operations platform: AI extracts knowledge from survey and geotechnical reports, ranks geohazard risk and supports vessel and anchor planning, with a full audit trail."
FACTS = [("Name", "Smart GeoRisk"), ("Tagline", "Decide on solid ground"),
         ("Look", "Seabed Risk Intelligence: the seabed as a survey-grade terrain wireframe in perspective, with short Electric Cyan lights that stop and blink as they read it, and the ASH blues for plans and signal"),
         ("Personality", "Evidence-led, precise, calm, decisive, industrial"),
         ("Modes", "Dark by default, with a light mode for bright rooms and printed maps")]
FACTS_HTML = '<dl class="facts">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in FACTS) + "</dl>"
(OUT / "guidelines.md").write_text("# Smart GeoRisk guidelines\n\n" + LEAD + "\n\n" + "\n".join(f"- **{k}:** {v}" for k, v in FACTS) + "\n\n" + rest)
GUIDE = {m.group(1).strip(): m.group(2) for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", rest, re.S | re.M)}

# Overview. The cover is the login page's seabed relief, read from platform on every build (the same terrain,
# still: without the login's moving lights), framed on its crest: viewBox from y 210, sliced to the card's width.
_login = PLATFORM / "login.html"
_relief = re.search(r'<svg class="relief[^"]*"[^>]*>(.*?)</svg>', _login.read_text(), re.S) if _login.exists() else None
if _relief:
    _inner = re.sub(r"\n\s*", "", re.sub(r"<!--.*?-->|<path class=\"glint\"[^>]*/>", "", _relief.group(1), flags=re.S))
    cover_svg = f'<svg class="cover-relief" viewBox="0 210 1000 560" preserveAspectRatio="xMidYMin slice" aria-hidden="true" focusable="false">{_inner}</svg>'
    HERO = ("hero-art hero-relief", '<div class="hero-glow"></div><div class="hero-scrim"></div>')
else:
    print("NOTE  platform/login.html has no seabed relief (svg.relief): the cover falls back to source/components/Cover")
    cover = (DS / "components/Cover/preview.html").read_text()
    cover_svg = re.sub(r"<!--.*?-->", "", re.search(r"<svg.*?</svg>", cover, re.S).group(0), flags=re.S).replace('width="480" height="288"', 'aria-hidden="true"')
    HERO = ("hero-art stripes", "")
CARDS = [("colour", "Foundations", "Colour, type, spacing, size and radius, dark and light mode, and shadows."),
         ("c-button", "Components", "Buttons, icons, states and every other component, live, with code for every framework in the menu, its Tailwind source and plain CSS."),
         ("claude", "Build with Claude", "Give Claude these docs, then ask for the Smart GeoRisk page you need."),
         ("token-files", "Reference", "Every file in the Smart GeoRisk Design Kit, and which tokens each component class uses.")]
cards = "".join(f'<a class="card-link" href="#{h}"><span class="card-title">{t}</span><span class="card-text">{d}</span><span class="card-go">{I_RIGHT}</span></a>' for h, t, d in CARDS)
FILES = [("tailwind/styles.css", "With Tailwind v4: tokens, light mode and every component class, your main CSS file"),
         ("css/sgr.css", "Without Tailwind: the same, compiled to plain CSS (one file to link)"),
         ("css/tokens.css", "Without Tailwind: the tokens only, as CSS variables"),
         ("js/color-mode.js", "Dark and light mode: first paint, mode switches, saved choice"),
         ("tokens/sgr-colors.ts", "Colours for canvas, D3 and WebGL, in any framework"),
         ("tokens/tokens.json", "Every token with its usage note"), ("tokens/tokens.dtcg.json", "W3C design-token JSON (Tokens Studio for Figma)"),
         ("fonts/", "Archivo and JetBrains Mono, variable woff2 (SIL OFL)"),
         ("img/", "Logos and app icons (SVG and PNG), favicon and background images"), ("guidelines.md", "These guidelines as plain text"),
         ("llms.txt", "For Claude and other AI tools: what Smart GeoRisk is and where everything is"),
         ("llms-full.txt", "Everything on this site in one plain-text file, for Claude and other AI tools"),
         ("CLAUDE.md", "Smart GeoRisk's rules for Claude Code: put it in your project root")]
KIT_ONLY = {"CLAUDE.md"}   # written into the kit zip only: a CLAUDE.md at the site's root would steer Claude Code working on these docs
KIT = "sgr-design-kit.zip"
def file_actions(p):
    name = p.rsplit("/", 1)[-1]
    return ('<div class="file-actions">'
            f'<a class="btn btn-ghost btn-sm btn-icon" href="{p}" download="{esc(name)}" data-download aria-label="Download {esc(p)}" data-tip="Download">{I_DOWNLOAD}</a>'
            f'<a class="btn btn-ghost btn-sm btn-icon" href="{p}" target="_blank" rel="noopener" aria-label="Open {esc(p)}" data-tip="Open">{I_OPEN}</a></div>')
def file_row(p, d):
    if p.endswith("/") or p in KIT_ONLY:
        return [f'<span class="file-link">{I_FILE}<code>{p}</code></span>', esc(d) + " (in the kit)", ""]
    return [f'<a class="file-link" href="{p}" target="_blank" rel="noopener">{I_FILE}<code>{p}</code></a>', esc(d), file_actions(p)]
files_rows = [file_row(p, d) for p, d in FILES]
FILES_HEAD = ["File", "What it is", '<span class="sr-only">Download or open</span>']
def kit_button(cls="btn btn-primary"):
    return f'<a class="{cls}" href="{KIT}" download="{KIT}" data-download data-kit>{I_DOWNLOAD}<span>Download the Smart GeoRisk Design Kit</span></a>'
KIT_NOTE = "<code>sgr-design-kit.zip</code>: every file below in one download"
page("overview", "Getting started", "Smart GeoRisk", LEAD, [
    sec("overview", "", f'<div class="cards">{cards}</div>'),
    sec("overview", "What's included", f'<p>Every file is generated from the same data, so they always agree. Download them all in one go as the Smart GeoRisk Design Kit, or one at a time below. Click a value, a variable or a code block anywhere on this site to copy it.</p><p class="kit-row">{kit_button()}<span class="kit-note">{KIT_NOTE}</span></p>{table(FILES_HEAD, files_rows, "files")}'),
    sec("overview", "Set up", '<ol class="setup">'
        '<li><strong>Download the Smart GeoRisk Design Kit</strong> above and unzip it.</li>'
        '<li><strong>With Tailwind CSS v4</strong>, use <code>tailwind/styles.css</code> as your main CSS file: it already imports Tailwind. '
        'To set up Tailwind itself, follow <a href="https://tailwindcss.com/docs/installation" target="_blank" rel="noopener">Tailwind\'s install guide</a> for your framework. '
        '<strong>Without Tailwind</strong>, link <code>css/sgr.css</code> instead.</li>'
        '<li><strong>Put <code>fonts/</code> and <code>img/</code></strong> in your static folder (<code>public/</code> in most frameworks).</li>'
        '<li><strong>Load <code>js/color-mode.js</code></strong> in the <code>&lt;head&gt;</code>, before the stylesheet, so the page never flashes the wrong mode. '
        'See <a href="#colour-mode">Dark and light mode</a>.</li></ol>'
        '<p>Building with Claude? <a href="#claude">Build with Claude</a> shows how to give it these docs and ask for a new page.</p>'),
], nav_title="Overview", extra=FACTS_HTML, eyebrow="Overview", hide_title=True,
     top=f'<div class="doc-top"><div class="{HERO[0]}">{cover_svg}{HERO[1]}<div class="hero-words"><p class="hero-name">Smart<br>GeoRisk</p><p class="hero-tag">Decide on solid ground</p></div></div></div>')

# Dark and light mode
FORCED = '<div class="panel p-5">\n  <!-- Follows the page: light or dark -->\n  <div data-color-mode="dark" class="rounded-xl bg-abyss p-4 text-ice">\n    <!-- Always dark, e.g. a dark basemap -->\n  </div>\n</div>'
forced_preview = ('<div class="ds-stage"><div class="panel" style="padding:20px"><p class="panel-title" style="margin:0 0 4px">Study map</p>'
                  '<p class="mode-note">This panel follows the page.</p><div data-color-mode="dark" class="forced-demo"><span class="pill pill-risk-critical"><span class="risk-dot"></span>Critical</span>'
                  '<span class="mode-note">This map area stays dark in both modes.</span></div></div></div>')
page("colour-mode", "Foundations", "Dark and light mode", "Dark is the default and the brand's home. Light mode swaps the same tokens, so components never need a light version of their own.", [
    sec("colour-mode", "How it works", "<ul><li>An attribute on <code>&lt;html&gt;</code> sets the mode: <code>data-color-mode=\"dark\"</code> (default) or <code>\"light\"</code>.</li><li>The colour tokens are redefined under that attribute, so every <code>bg-*</code>, <code>text-*</code> and <code>border-*</code> follows on its own.</li><li>The choice is saved in <code>localStorage</code> under <code>sgr.colorMode</code> and kept in step across open tabs. Switching is instant: no transitions while the mode changes.</li><li>Token names describe a role, not a hue: in light mode <code>color-ice</code> is the dark navy text and <code>color-abyss</code> the Ice White page.</li></ul>"),
    sec("colour-mode", "Keeping an area dark", "<p>Put <code>data-color-mode=\"dark\"</code> on any element to keep it dark inside a light page. A dark basemap can, so its colours stay true. Switch modes to see it.</p>"
        f'<figure class="example"><div class="ex-preview stripes">{forced_preview}</div>{code_window([("HTML", "html", FORCED)])}</figure>'),
    sec("colour-mode", "One-off light tweaks", "<p>With Tailwind, the stylesheet adds a <code>light:</code> variant for the rare change that only light mode needs. It skips anything inside a forced-dark area. Without Tailwind, write the same as a <code>[data-color-mode=\"light\"]</code> selector.</p>" + code_window([("HTML", "html", '<div class="bg-sea/10 light:bg-sea/[0.07]">…</div>')])),
    sec("colour-mode", "Switching modes", "<p><code>js/color-mode.js</code> is the same script Smart GeoRisk uses, in plain JavaScript, so it works in any framework. Load it in the <code>&lt;head&gt;</code>, before the stylesheet. It sets the mode before the first paint, wires up every <a href=\"#c-modeswitch\">Mode switch</a> on the page (buttons with <code>data-set-mode</code>), saves the choice, keeps open tabs in step, turns transitions off while the mode changes, and updates the <code>theme-color</code> meta.</p>"
        + code_window([("index.html", "html", '<script src="/js/color-mode.js"></script>\n<link rel="stylesheet" href="/styles.css">')])
        + "<p>From your own code, use <code>SmartGeoRisk.colorMode</code>: <code>set('light')</code>, <code>toggle()</code>, <code>get()</code>, and <code>subscribe(fn)</code> to redraw canvas drawings when the mode changes.</p>"
        + code_window([("color-mode.js", "js", MODE_JS)])),
])

# Colour
def tw_color(n):
    s = n.replace("color-", ""); return f"bg-{s} text-{s} border-{s}" if s != "shade" else "shadow-shade/50"
def swatch(n):
    t = COL[n]; d, l = cval(n, "dark"), cval(n, "light")
    chips = "".join(f'<button type="button" class="chip" style="background:{v};color:{ink_for(v)}" data-copy="{esc(hexu(v))}" aria-label="Copy {m.lower()} value {esc(hexu(v))}"><span>{m}</span><code>{esc(hexu(v))}</code></button>' for m, v in (("Dark", d), ("Light", l)))
    SEARCH.append(dict(t=f"--{n}", s=f"Colour · dark {hexu(d)} · light {hexu(l)}", h=f"tok-{n}", k=t["usage"][:80]))
    return (f'<article class="swatch" id="tok-{n}"><div class="chips">{chips}</div><div class="swatch-body">'
            f'<div class="token-row"><code class="token">--{n}</code>{copy_btn(f"var(--{n})", f"Copy var(--{n})")}</div>'
            f'<p class="tw"><code>{tw_color(n)}</code></p><p class="usage">{md_inline(t["usage"])}</p></div></article>')
GROUPS_C = [("Brand", ["color-signature", "color-sea", "color-electric", "color-aqua", "color-ice"]), ("Surfaces", ["color-abyss", "color-trench", "color-hull", "color-chocolate"]),
            ("Status and data", ["color-warn", "color-alert", "color-mist", "color-shade"])]
TEXT = ["color-ice", "color-mist", "color-electric", "color-aqua", "color-warn", "color-alert"]; GROUNDS = ["color-abyss", "color-trench", "color-hull"]
def grade(r): return ("AA", "pass") if r >= 4.5 else (("Large text", "large") if r >= 3 else ("Fails", "fail"))
crow = []
for n in TEXT:
    cells = [f'<th scope="row"><code>{n[6:]}</code></th>']
    for m in ("dark", "light"):
        for g in GROUNDS:
            r = ratio(rgb(cval(n, m)), rgb(cval(g, m))); lab, c = grade(r)
            cells.append(f'<span class="ratio">{r:.2f}</span> <span class="grade grade-{c}">{lab}</span>')
    crow.append(cells)
gh = [f"Dark · {g[6:]}" for g in GROUNDS] + [f"Light · {g[6:]}" for g in GROUNDS]
page("colour", "Foundations", "Colour", md_inline(T["color"]["note"]), [
    *[sec("colour", g, f'<div class="swatches">{"".join(swatch(n) for n in names)}</div>') for g, names in GROUPS_C],
    sec("colour", "Text contrast", f'<p>Each text colour on each ground, in both modes (WCAG 2). <strong>AA</strong> is fine for any text; <strong>Large text</strong> only at 24px, or 19px bold, and up.</p>{table(["Text"] + gh, crow, "contrast")}'),
    sec("colour", "Using colour", md(GUIDE["Colour"])),
    sec("colour", "In code", code_window([("Tailwind", "html", '<section class="rounded-2xl border border-ice/[0.07] bg-trench p-5">\n  <h2 class="text-base font-semibold text-ice">Block 4C pipeline route</h2>\n  <p class="mt-1 text-sm text-ice/65">Last run 14:02 · 42 findings</p>\n</section>'),
                                           ("Without Tailwind", "css", ".study {\n  background: var(--color-trench);\n  border: 1px solid color-mix(in oklab, var(--color-ice) 7%, transparent);\n  border-radius: var(--radius-2xl);\n  color: var(--color-ice);\n}\n.study p { color: color-mix(in oklab, var(--color-ice) 65%, transparent); }")])),
])

# Typography
TW_TYPE = {"type-display": "text-[clamp(2.2275rem,4.6656vw,4.05rem)] font-semibold leading-[0.97] tracking-[-0.025em] [font-stretch:125%]",
           "type-page-title": "text-[2rem] leading-tight font-semibold tracking-[-0.01em] [font-stretch:112%]",
           "type-brand-title": "text-[1.8rem] leading-tight font-semibold tracking-[-0.01em] [font-stretch:112%]",
           "type-title-xl": "text-xl font-semibold", "type-title-lg": "text-lg font-semibold", "type-title": "text-base font-semibold",
           "type-lead": "text-lg leading-relaxed sm:text-xl", "type-body-lg": "text-base leading-relaxed", "type-body": "text-sm",
           "type-button": "text-sm font-semibold", "type-label": "text-[13px] font-medium", "type-caption": "text-xs",
           "type-badge": "text-xs font-bold tracking-wide", "type-micro": "text-[11px] font-medium",
           "type-mono": "font-mono text-[13px]", "type-mono-data": "font-mono text-lg", "type-mono-overlay": "font-mono text-[11px] sm:text-xs"}
STRETCH = {"type-display": "125%", "type-page-title": "112%", "type-brand-title": "112%"}
fams = ""
for key, stack in T["type"]["families"].items():
    face = "Archivo" if key == "sans" else "JetBrains Mono"
    use = "Everything you read: headings, UI, paragraphs. Variable: weights 100–900, widths 62–125%." if key == "sans" else "Machine values: IDs, keys, survey references, coordinates, measurements, counters. Variable: weights 100–800."
    fams += (f'<article class="family"><p class="family-aa" style="font-family:var(--font-{key})">Aa</p><div><p class="family-name">{face}</p><p class="usage">{use}</p>'
             f'<div class="token-row"><code class="token">--font-{key}</code>{copy_btn(f"var(--font-{key})", f"Copy var(--font-{key})")}</div><p class="tw"><code>font-{key}</code></p></div></article>')
type_secs = [sec("typography", "Font families", f'<div class="families">{fams}</div>')]
for g in T["type"]["groups"]:
    rows = ""
    for s in g["styles"]:
        fam = s.get("family", g["family"]); lh = s["lineHeight"]; ls = s.get("letterSpacing", "normal")
        css = f'font-family: var(--font-{fam}); font-size: {s["fontSize"]}; line-height: {lh}; font-weight: {s["fontWeight"]};' + (f" letter-spacing: {ls};" if ls != "normal" else "") + (f" font-stretch: {STRETCH[s['name']]};" if s["name"] in STRETCH else "")
        meta = f'{s["fontSize"]} / {lh} · {s["fontWeight"]}' + (f" · {ls}" if ls != "normal" else "") + (f' · width {STRETCH[s["name"]]}' if s["name"] in STRETCH else "")
        SEARCH.append(dict(t=s["name"], s=f"Typography · {meta}", h=f"type-{s['name']}", k=s["sample"]))
        rows += (f'<div class="type-row" id="type-{s["name"]}"><p class="type-sample" style="{css}">{esc(s["sample"])}</p><div class="type-meta">'
                 f'<div class="token-row"><code class="token">{s["name"]}</code>{copy_btn(css, "Copy CSS")}</div><p class="spec">{esc(meta)}</p>'
                 f'<p class="tw"><code>{esc(TW_TYPE[s["name"]])}</code>{copy_btn(TW_TYPE[s["name"]], "Copy Tailwind classes")}</p><p class="usage">{md_inline(s["usage"])}</p></div></div>')
    type_secs.append(sec("typography", g["name"], f'<div class="type-list">{rows}</div>'))
type_secs.append(sec("typography", "Using type", md(GUIDE["Type"])))
def ext(url, text): return f'<a href="{url}" target="_blank" rel="noopener">{text}</a>'
# Open-source credits: one list each, used on Typography and Icons and in llms-full.txt
FONT_SOURCES = [("Archivo", "Omnibus-Type (Héctor Gatti)", "SIL Open Font License 1.1", "https://github.com/Omnibus-Type/Archivo"),
                ("JetBrains Mono", "JetBrains (Philipp Nurullin, Konstantin Bulenkov)", "SIL Open Font License 1.1", "https://github.com/JetBrains/JetBrainsMono")]
ICON_SOURCES = [("Lucide", "Lucide Icons and Contributors", "ISC License", "https://lucide.dev/license"),
                ("Feather: a few Lucide icons, including the close (x) icon", "Cole Bemis", "MIT License", "https://lucide.dev/license")]
def credit_rows(rows):
    out = []
    for name, by, lic, url in rows:
        head, _, rest = name.partition(": ")
        out.append([f"<strong>{esc(head)}</strong>" + (f": {esc(rest)}" if rest else ""), esc(by), esc(lic), ext(url, url.split("://", 1)[1])])
    return out
FONT_CREDITS = table(["Font", "Made by", "Licence", "Source"], credit_rows(FONT_SOURCES), "credits")
type_secs.append(sec("typography", "Open source", "<p>Both typefaces are open source, free for commercial and personal use. The licence travels with the font files: "
    "keep it with them when you share the fonts.</p>" + FONT_CREDITS
    + "<p>Licence text: " + ext("https://openfontlicense.org", "openfontlicense.org") + ".</p>"))
page("typography", "Foundations", "Typography", "Archivo for everything you read, JetBrains Mono for machine values.", type_secs)

# Scales
def scale_rows(fam, tw, viz):
    rows = []
    for t in T[fam]["tokens"]:
        SEARCH.append(dict(t=f'--{t["name"]}', s=f'{fam.title()} · {t["value"]}', h=fam, k=t["usage"][:60]))
        rows.append([f'<th scope="row"><div class="token-row"><code class="token">--{t["name"]}</code>{copy_btn("var(--" + t["name"] + ")", "Copy var(--" + t["name"] + ")")}</div></th>',
                     f'<code class="nowrap">{t["value"]}</code>', viz(t), f'<code class="nowrap">{esc(tw(t))}</code>', f'<span class="usage">{md_inline(t["usage"])}</span>'])
    return table(["Token", "Value", "Preview", "Tailwind", "Use"], rows, "scale")
SIZE_TW = {"24px": "h-6", "28px": "h-7", "32px": "h-8", "40px": "h-10", "48px": "h-12", "64px": "h-16"}
space_g = GUIDE["Space, size and shape"]
page("spacing", "Foundations", "Spacing", md_inline(T["spacing"]["note"]), [
    sec("spacing", "Scale", scale_rows("spacing", lambda t: f'p-{t["name"][6:].replace("_", ".")}', lambda t: f'<span class="bar" style="width:{t["value"]}"></span>')),
    sec("spacing", "Using space", md(space_g)),
])
page("size", "Foundations", "Size", md_inline(T["size"]["note"]) + " Controls that sit in a row share a height.", [
    sec("size", "Scale", scale_rows("size", lambda t: SIZE_TW[t["value"]], lambda t: f'<span class="sizebox" style="height:{t["value"]}"></span>')),
    sec("size", "In use", f'<figure class="example"><div class="ex-preview stripes"><div class="ds-stage ds-row"><span class="pill pill-live"><span class="live-dot"></span>Running</span><button type="button" class="btn btn-secondary btn-sm">Fit</button><input class="field" style="width:200px" placeholder="Search studies" aria-label="Search studies"><button type="button" class="btn btn-primary">Approve finding</button><button type="button" class="btn btn-primary btn-lg">Run assessment</button></div></div>'
        + code_window([("HTML", "html", '<span class="pill pill-live">…</span>          <!-- 28px -->\n<button class="btn btn-secondary btn-sm">Fit</button>   <!-- 32px -->\n<input class="field">                              <!-- 40px -->\n<button class="btn btn-primary">Approve finding</button>   <!-- 40px -->\n<button class="btn btn-primary btn-lg">Run assessment</button>   <!-- 48px -->')]) + "</figure>"),
])
page("radius", "Foundations", "Radius", md_inline(T["radius"]["note"]) + " Corners grow with the size of the surface.", [
    sec("radius", "Scale", scale_rows("radius", lambda t: "rounded-" + t["name"][7:], lambda t: f'<span class="radbox" style="border-radius:{t["value"]}"></span>')),
])
shadow_cards = "".join(
    f'<article class="shadow-card" id="tok-{t["name"]}"><div class="shadow-demo" style="box-shadow:var(--{t["name"]})"></div><div class="token-row"><code class="token">--{t["name"]}</code>{copy_btn("var(--" + t["name"] + ")", "Copy var(--" + t["name"] + ")")}</div>'
    f'<p class="usage">{md_inline(t["usage"])}</p><p class="spec"><span>Dark</span> <code>{esc(t["value"]["dark"])}</code></p><p class="spec"><span>Light</span> <code>{esc(t["value"]["light"])}</code></p></article>'
    for t in T["shadow"]["tokens"])
for t in T["shadow"]["tokens"]: SEARCH.append(dict(t=f'--{t["name"]}', s="Shadow", h=f'tok-{t["name"]}', k=t["usage"][:60]))
page("shadow", "Foundations", "Shadow", md_inline(T["shadow"]["note"]) + " Switch modes to compare.", [
    sec("shadow", "Shadows", f'<div class="shadows">{shadow_cards}</div>'),
    sec("shadow", "Surfaces and elevation", md(GUIDE["Surfaces and elevation"])),
])

# Components
ORDER = ["Button", "Tooltip", "Toast", "Panel", "Tab", "NavLink", "Field", "Pill", "Dialog", "ModeSwitch", "ProfileDropdown", "Toggle", "ValueBox", "Switch", "Progress", "Range"]
LABEL = {"ModeSwitch": "Mode switch", "ValueBox": "Value box", "NavLink": "Nav link", "ProfileDropdown": "Profile dropdown"}
KEYS = {"Switch": [".switch", ".group-label"], "Progress": [".progress"], "Range": [".range"], "Button": [".btn"], "Toggle": [".toggle", ".toggle-knob", ".toggle-on", ".toggle-off"], "ModeSwitch": [".mode-switch"], "Field": [".field", ".field-label", ".field-hint", ".field-error"],
        "ValueBox": [".value-box"], "Pill": [".pill", ".pill-live", ".live-dot", "sgr-beacon", ".pill-risk-low", ".pill-risk-medium", ".pill-risk-high", ".pill-risk-critical", ".risk-dot"], "Toast": [".toast"], "NavLink": [".nav-link"], "Tab": [".tab"],
        "ProfileDropdown": [".user-chip", ".menu", ".menu-item", ".avatar"], "Panel": [".panel", ".panel-title", ".eyebrow-stat"], "Dialog": [".dialog"], "Tooltip": ["[data-tip]"]}
TWKEYS = {"Switch": [".switch", ".group-label"], "Progress": [".progress"], "Range": [".range"], "Button": [".btn", ".btn-sm", ".btn-lg", ".btn-icon", ".btn-primary", ".btn-secondary", ".btn-ghost", ".btn-danger"],
          "Toggle": [".toggle", ".toggle-knob", ".toggle-on", ".toggle-off"], "ModeSwitch": [".mode-switch", ".mode-switch-compact"],
          "Field": [".field", ".field-label"], "ValueBox": [".value-box"], "Pill": [".pill", ".pill-live", ".pill-idle", ".pill-warn", ".pill-alert", ".live-dot", ".pill-risk-low", ".pill-risk-medium", ".pill-risk-high", ".pill-risk-critical", ".risk-dot"],
          "NavLink": [".nav-link"], "Tab": [".tab"], "ProfileDropdown": [".user-chip", ".chevron", ".menu", ".menu-item"],
          "Panel": [".panel", ".panel-title", ".eyebrow-stat"], "Dialog": [".dialog"], "Tooltip": ["[data-tip]"]}
HINT = {"Switch": "Click a row to turn its layer on or off.", "Progress": "Each tone shows a different state.", "Range": "Drag the thumb, or use the arrow keys.", "Button": "Hover, press and tab through the buttons.", "Toggle": "Click a switch to turn it on or off.", "ModeSwitch": "Click the sun or the moon: it switches this whole page.",
        "Field": "Click into a field to see its focus ring.", "ValueBox": "Hover the icon buttons to see their tooltips.", "Pill": "The live dot pulses unless reduced motion is on.",
        "NavLink": "Hover a link, or click one to make it current.", "Tab": "Click a tab to select it.", "ProfileDropdown": "Click the button to close and open the menu.", "Tooltip": "Both tooltips are shown open here.",
        "Dialog": "Shown in place here; in the app it opens over a dimmed page."}
for n in ORDER:
    rd = (DS / "components" / n / "README.md").read_text(); pv = (DS / "components" / n / "preview.html").read_text()
    body = re.search(r"<body>\n?(.*?)(<script>|</body>)", pv, re.S).group(1).strip()
    summary, rest_ = rd.split("\n", 2)[2].strip().split("\n\n", 1)
    mk = re.search(r"## Markup\n\n```html\n(.*?)```", rest_, re.S)
    rest_ = re.sub(r"## Markup\n\n```html\n.*?```\n*", "", rest_, flags=re.S)
    pid = "c-" + n.lower(); title = LABEL.get(n, n)
    tw = tw_for(TWKEYS.get(n, []))
    for k in TWKEYS.get(n, []):
        if not tw_for([k]): print(f"NOTE  {n}: platform's stylesheet has no {k} any more; update TWKEYS and the component in build_components.py")
    # Every class in the preview must exist in platform's stylesheet (or be a preview-layout helper)
    for c in sorted({c for cl in re.findall(r'class="([^"]*)"', pv) for c in cl.split()}):
        if c.startswith("ds-") or n == "Cover": continue
        if not re.search(r"\." + re.escape(re.sub(r"([^\w-])", r"\\\1", c)) + r"(?![\w-])", site_comp_css):
            print(f"NOTE  {n} preview: .{c} is not in platform's stylesheet (renamed or removed?)")
    plain = plain_for(TWKEYS.get(n, []))
    tabs = ([("Tailwind", "css", tw)] if tw else []) + ([("Without Tailwind", "css", plain)] if plain else [])
    hint = f'<p class="ex-hint">{HINT[n]}</p>' if n in HINT else ""
    secs = [sec(pid, "Example", f'{hint}<figure class="example"><div class="ex-preview stripes">{body}</div>{code_window(tabs, variants=fw_variants(n, mk.group(1)) if mk else None)}</figure>')]
    for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", rest_, re.S | re.M):
        secs.append(sec(pid, m.group(1).strip(), wrap_md_code(md(m.group(2)))))
    tail = re.split(r"^## ", rest_, maxsplit=1, flags=re.M)[0].strip()
    if tail: secs[0] = (secs[0][0], secs[0][1], secs[0][2] + md(tail), [])
    page(pid, "Components", title, md_inline(summary), secs)

# Guidelines
logo_notes = {l.split("`")[1]: l.split(":", 1)[1].strip() for l in (DS / "assets/Logos/README.md").read_text().splitlines() if l.startswith("- `")}
# Logo files: every one as SVG and PNG (build_logos.py makes the variants and the PNGs from platform's logos)
LOGO_GROUPS = [
    ("Wordmark", [("sgr-logo", "Colour", "ground-white", "logo"), ("sgr-logo-reversed", "Reversed", "ground-signature", "logo"),
                  ("sgr-logo-black", "Black", "ground-grey", "logo"), ("sgr-logo-white", "White", "ground-black", "logo")]),
    ("App icon and avatar", [("sgr-icon", "Colour", "ground-white", "app-icon"), ("sgr-icon-reversed", "Reversed", "ground-signature", "app-icon"),
                             ("sgr-icon-black", "Black", "ground-grey", "app-icon"), ("sgr-icon-white", "White", "ground-black", "app-icon")]),
    ("Symbol and favicon", [("sgr-symbol", "Colour", "ground-white", "symbol"), ("sgr-symbol-reversed", "Reversed", "ground-abyss", "symbol"),
                            ("favicon", "Favicon", "ground-white", "app-icon")]),
]
def logo_tile(base, title, ground, kind):
    svg, png = f"img/{base}.svg", f"img/{base}.png"
    has_png = (OUT / png).exists()
    note = logo_notes.get(base + ".svg", "")
    dl = lambda href, fmt: (f'<a class="btn btn-ghost btn-sm fmt" href="{href}" download="{esc(href.split("/")[-1])}" data-download '
                            f'aria-label="Download {esc(base)}.{fmt.lower()}" data-tip="Download {fmt}">{I_DOWNLOAD}<span>{fmt}</span></a>')
    return (f'<article class="asset"><div class="asset-art {ground} {kind}"><img src="{svg}" alt="Smart GeoRisk {esc(title.lower())}"></div>'
            f'<div class="asset-meta"><span class="asset-name">{esc(title)}</span><div class="asset-actions">'
            + dl(svg, "SVG") + (dl(png, "PNG") if has_png else "")
            + f'<a class="btn btn-ghost btn-sm btn-icon" href="{svg}" target="_blank" rel="noopener" aria-label="Open {esc(base)}.svg" data-tip="Open">{I_OPEN}</a>'
            f'</div></div><p class="usage"><code>{esc(base)}</code> · {md_inline(note[:1].upper() + note[1:])}</p></article>')
logo_secs = [sec("logo", name, f'<div class="assets{" two" if len(tiles) == 4 else ""}">' + "".join(logo_tile(*t) for t in tiles) + '</div>') for name, tiles in LOGO_GROUPS]
page("states", "Components", "States", "Hover, focus, current, disabled, invalid and on: the same signals everywhere.", [
    sec("states", "Rules", md(GUIDE["States"])),
    sec("states", "Try them", '<p class="ex-hint">Tab through with the keyboard to see the focus outline.</p><figure class="example"><div class="ex-preview stripes"><div class="ds-stage ds-row"><button type="button" class="btn btn-primary">Approve finding</button><button type="button" class="btn btn-secondary">Keep study</button><button type="button" class="btn btn-primary" disabled>Publish</button><input class="field" style="width:200px" aria-invalid="true" aria-label="Operator name" placeholder="Operator name"><button type="button" role="switch" aria-checked="true" aria-label="Face detection" class="toggle"><span aria-hidden="true" class="toggle-knob"></span><span class="toggle-off" aria-hidden="true">Off</span><span class="toggle-on" aria-hidden="true">On</span></button></div></div></figure>'),
])
page("logo", "Getting started", "Logo", "The logo, the app icon and the symbol, for every ground. Each file comes as SVG and PNG.", [sec("logo", "Rules", md(GUIDE["Logo"]))] + logo_secs)
ICON_EX = '<button type="button" class="btn btn-ghost btn-sm btn-icon" aria-label="Copy study ID" data-tip="Copy study ID">\n  <svg class="size-4" viewBox="0 0 24 24" fill="none" stroke="currentColor"\n       stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">\n    <rect width="14" height="14" x="8" y="8" rx="2" ry="2"/>\n    <path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>\n  </svg>\n</button>'
page("icons", "Components", "Icons", "Line icons on a 24px grid, drawn inline so they take the text colour.", [sec("icons", "Rules", md(GUIDE["Iconography"])), sec("icons", "Example", code_window([("HTML", "html", ICON_EX)])),
    sec("icons", "Open source", "<p>Smart GeoRisk's icons come from " + ext("https://lucide.dev", "Lucide") + ", an open-source icon set, drawn inline as SVG. "
        "Need a new icon? Take it from Lucide, so it matches the rest.</p>"
        + table(["Icons", "Made by", "Licence", "Source"], credit_rows(ICON_SOURCES), "credits")
        + "<p>Both licences allow free commercial use. Their one condition: keep the copyright and licence notice with copies of the icons.</p>")])

# The rules for Claude, shown on Build with Claude and written into the kit as CLAUDE.md (llms-full.txt starts with them too)
MAIN_CLASSES = {"ProfileDropdown": [".user-chip", ".menu"]}   # components with more than one main class
COMP_CLASSES = ", ".join(f"`{k}`" for n in ORDER for k in MAIN_CLASSES.get(n, KEYS[n][:1]))
AI_RULES = f"""- Build screens from Smart GeoRisk's component classes: {COMP_CLASSES}. Use the markup each component gives, add its variant class where it has them (for example `btn-primary`), and don't restyle the classes or rebuild them from utilities.
- Take every colour from the Smart GeoRisk tokens: as Tailwind utilities (`bg-abyss`, `bg-trench`, `text-ice/70`, `border-ice/10`, `bg-sea`) or as CSS variables (`var(--color-trench)`). Never use Tailwind's default palette (`blue-500`, `gray-800`) or a hex value of your own.
- Spacing, sizes and corners use Tailwind's standard scale on a 4px grid, as the tokens list. Controls are 40px tall (`h-10`), 32px in dense toolbars, 48px only for the one main action of an empty state.
- Archivo (`font-sans`) for everything you read; JetBrains Mono (`font-mono`) for machine values: IDs, keys, survey references, coordinates, measurements, counters.
- Dark mode is the default. Light mode swaps the same tokens under `data-color-mode="light"` on `<html>`, so never write a separate light colour into a component. Load `js/color-mode.js` in the `<head>`, before the stylesheet. Put `data-color-mode="dark"` on an area that must stay dark, such as video.
- State lives in attributes, and the styles follow them: `aria-checked` on switches, `aria-selected` on tabs, `aria-current="page"` on nav links, `aria-pressed` on toggle buttons, `aria-invalid` on fields, and `disabled`. Bind your framework's state to these attributes.
- One primary button (`btn-primary`) per view. `btn-danger` is only for stop and delete, behind a confirmation dialog.
- Geohazard risk always uses the risk scale (`pill-risk-low` … `pill-risk-critical`, `text-risk-*`), with its word: never `color-alert` for risk, and never colour alone.
- Icon-only buttons need an `aria-label` and a `data-tip` tooltip with the same words. Keep the visible focus outline on everything interactive.
- Icons come from Lucide (lucide.dev, ISC License): inline SVG line icons on a 24px grid, 2px stroke, `stroke="currentColor"`. Take any new icon from Lucide, so it matches.
- Write the product name in full, as two words: Smart GeoRisk. Never shorten it, and don't add “AI”."""
CLAUDE_MD = f"""# Smart GeoRisk

This project's screens use the Smart GeoRisk Design Kit. {LEAD} Follow these rules for every change to the UI.

## Rules

{AI_RULES}

## Reference

Before building or changing a screen, read `llms-full.txt` from the Smart GeoRisk Design Kit (keep it next to this file). It has every component's markup and rules, every token and the design guidelines.

## Files from the kit

- `tailwind/styles.css`: the main CSS file with Tailwind CSS v4: tokens, light mode and every component class. Without Tailwind: `css/sgr.css`.
- `js/color-mode.js`: dark and light mode. `SmartGeoRisk.colorMode.set('light')`, `.toggle()`, `.get()`, `.subscribe(fn)`.
- `tokens/sgr-colors.ts`: colours for canvas, D3 and WebGL, which can't read CSS variables.
- `fonts/` and `img/`: in the static folder. Pick the logo file for the ground: `sgr-logo.svg` on light grounds, `sgr-logo-reversed.svg` on dark grounds and in dark mode.
"""

# Getting started › Build with Claude: give Claude these docs, then ask for a page
LLMS_URL = "https://your-docs-address/llms.txt"   # docs.js swaps in this site's own address once it's online
PROMPT_CHAT = f"""Read {LLMS_URL} and follow the Smart GeoRisk Design Kit.

Build a new Studies page for Smart GeoRisk in React with Tailwind CSS v4.
It lists the studies in a project: name, field, owner, last run, findings by risk and status.
Status is a pill: running, awaiting review, approved or failed. Clicking a row opens the study.
One primary action: New study.
It must work in dark and light mode, and from 360px wide."""
PROMPT_CODE = """Add a Studies page at src/pages/Studies.tsx, following CLAUDE.md.

It lists the studies in a project: name, field, owner, last run, findings by risk and status.
Status is a pill: running, awaiting review, approved or failed. Clicking a row opens the study.
One primary action: New study. Add it to the main navigation first."""
def with_llms_url(html):   # mark the address in rendered code so docs.js can fill in the real one
    return html.replace(LLMS_URL, f'<span data-llms-url>{LLMS_URL}</span>')
page("claude", "Getting started", "Build with Claude", "Claude can build Smart GeoRisk pages that follow these docs. Give it the Smart GeoRisk Design Kit's rules, then ask for the page you need.", [
    sec("claude", "Give Claude the docs", "<p>Every rule, token and component on this site is also in plain text that Claude reads in one go. Pick the way you work:</p>"
        "<ul><li><strong>In a Claude chat</strong>: paste the address of these docs' <code>llms.txt</code>, <code data-llms-url>" + LLMS_URL + "</code>, or attach <code>llms-full.txt</code> from the kit. "
        "In a Claude Project, add <code>llms-full.txt</code> to the Project's files, so every chat in it follows Smart GeoRisk.</li>"
        "<li><strong>In Claude Code</strong>, in your app's code: put the kit's <code>CLAUDE.md</code> and <code>llms-full.txt</code> in the project root. Claude Code reads <code>CLAUDE.md</code> at the start of every session, "
        "so it follows Smart GeoRisk on every task. Already have a <code>CLAUDE.md</code>? Add these rules to it.</li></ul>"
        + table(FILES_HEAD, [file_row("llms.txt", "The index: what Smart GeoRisk is and where everything is"), file_row("llms-full.txt", "Everything on this site in one plain-text file, rules first"),
                             file_row("CLAUDE.md", "The rules for Claude Code, below")], "files")
        + code_window([("CLAUDE.md", "markdown", CLAUDE_MD)])),
    sec("claude", "Create a new page", "<p>Tell Claude what the page is for, not how to style it: the docs already cover the look. A good request says:</p>"
        "<ol class=\"setup\"><li><strong>What the page is for</strong> and who uses it: “a list of a project's studies for geohazards specialists”.</li>"
        "<li><strong>What's on it</strong>: the data, and what each action does. Name the one primary action.</li>"
        "<li><strong>Where it goes</strong>: your framework, and the file or route.</li>"
        "<li><strong>What it must handle</strong>: dark and light mode, small screens, an empty state, loading and errors.</li></ol>"
        + with_llms_url(code_window([("In a chat", "text", PROMPT_CHAT), ("In Claude Code", "text", PROMPT_CODE)]))
        + "<p>Claude picks the components and tokens from the docs: here a <code>.panel</code> with the list, <code>.pill-live</code> and the other status pills, and one <code>.btn-primary</code>. "
        "Ask for changes the same way, in words: “make the status filter a row of tabs”.</p>"),
    sec("claude", "Check what Claude made", "<ul>"
        "<li>Only Smart GeoRisk's component classes and tokens: no new hex colours, no Tailwind default palette (<code>blue-500</code>), no other fonts.</li>"
        "<li>Any new icon comes from Lucide, drawn like the others: 24px grid, 2px stroke.</li>"
        "<li>One primary button. Anything that stops or deletes asks first, with <code>.btn-danger</code>.</li>"
        "<li>Switch to light mode: everything still reads, and nothing stays dark that shouldn't.</li>"
        "<li>Tab through the page: every control shows the focus outline, and icon-only buttons have a label and a tooltip.</li>"
        "<li>Narrow the window to 360px: nothing overflows.</li>"
        "<li>The name is Smart GeoRisk: two words, written in full.</li></ul>"
        "<p>If something is off, tell Claude which rule it missed: “the Delete button needs a confirmation dialog, as the Button rules say”.</p>"),
    sec("claude", "Keep Claude in step", "<p>The address of <code>llms.txt</code> always gives the current Smart GeoRisk. If you copied <code>CLAUDE.md</code> and <code>llms-full.txt</code> into a project, "
        "download the kit again when Smart GeoRisk changes and replace both.</p>"),
])
PAGES.insert(1, PAGES.pop())   # right after Overview

# Reference
page("token-files", "Reference", "Files", "Every file a developer needs, also in the Smart GeoRisk Design Kit. Both stylesheets are made from the same source every time, so they always match.", [
    sec("token-files", "", f'<p class="kit-row">{kit_button()}<span class="kit-note">{KIT_NOTE}</span></p>'),
    sec("token-files", "With Tailwind: styles.css", "<p><code>tailwind/styles.css</code>: tokens, light mode and component classes for Tailwind v4. Use it as your main CSS file.</p>" + code_window([("styles.css", "css", STYLES)])),
    sec("token-files", "Without Tailwind: sgr.css", f'<p><code>css/sgr.css</code>: the same stylesheet compiled by Tailwind into plain CSS, so it needs nothing else. Link it once. Each component page shows its part under <strong>Without Tailwind</strong>.</p><p class="kit-row"><a class="btn btn-secondary btn-sm" href="css/sgr.css" download="sgr.css" data-download>{I_DOWNLOAD}<span>Download sgr.css</span></a><a class="btn btn-ghost btn-sm" href="css/sgr.css" target="_blank" rel="noopener">{I_OPEN}<span>Open</span></a></p>'),
    sec("token-files", "Mode script: color-mode.js", "<p><code>js/color-mode.js</code>: dark and light mode, the same script Smart GeoRisk uses. See <a href=\"#colour-mode\">Dark and light mode</a>.</p>"),
    sec("token-files", "Tokens only: tokens.css", "<p><code>css/tokens.css</code>: just the CSS variables, dark and light, for a project that wants the colours and sizes but not the components.</p>" + code_window([("tokens.css", "css", PLAIN)])),
    sec("token-files", "TypeScript", "<p><code>tokens/sgr-colors.ts</code>, for canvas, D3 and WebGL code in any framework.</p>" + code_window([("sgr-colors.ts", "ts", TS)])),
    sec("token-files", "Design-token JSON", "<p><code>tokens/tokens.dtcg.json</code>, the W3C format. Tokens Studio can bring it into Figma if the team ever wants the same values there.</p>" + code_window([("tokens.dtcg.json", "json", DTCG)])),
])
# Every other class in platform's stylesheet, with platform's own comment, so nothing in styles.css goes undocumented.
DOC_CLASSES = {k[1:] for v in TWKEYS.values() for k in v if k.startswith(".")}
UTILITY = re.compile(r"^(text|bg|border|ring|shadow|font|size|w|h|p[xytrbl]?|m[xytrbl]?)-")
OTHER_NOTES = {"scroll-thin": "Thin, quiet scrollbar for lists and panels that scroll."}   # for classes platform leaves uncommented
other, note, order, seen, last = {}, "", [], set(), None
for sel, b, e, text in TW_RULES:
    cm = re.match(r"\s*/\*(.*?)\*/", text, re.S)
    if cm: note = re.sub(r"\s+", " ", cm.group(1)).strip()
    elif last is not None and ("\n\n" in STYLES[last:b] or "@keyframes" in STYLES[last:b]): note = ""   # a blank line or a keyframes block ends a comment's reach
    last = e
    cls = [c for c in dict.fromkeys(re.findall(r"\.([a-zA-Z][\w-]*)", sel)) if c not in DOC_CLASSES and c not in seen and not UTILITY.match(c)]
    if not cls: continue
    seen.update(cls)
    key = note or OTHER_NOTES.get(cls[0], "")
    if not key: print(f"NOTE  .{cls[0]} has no comment in platform's stylesheet; add one there, or a line to OTHER_NOTES in build_docs.py"); key = "—"
    if key not in other: other[key] = []; order.append(key)
    other[key] += cls
listed = {c for v in other.values() for c in v}
in_components = set()
_comp = re.search(r"@layer components \{(.*?)\n\}", STYLES, re.S)
if _comp:
    _body = re.sub(r'url\([^)]*\)|"[^"]*"', "", re.sub(r"/\*.*?\*/", "", _comp.group(1), flags=re.S))   # no comments, URLs or strings
    in_components = {c for c in re.findall(r"(?<![\w-])\.([a-zA-Z][\w-]*)", _body) if not UTILITY.match(c)}
# Classes reviewed and documented under Other classes. A new one in platform's components layer gets a NOTE,
# so the maintainer can decide whether it needs a component page of its own.
KNOWN_OTHER = {"logo-for-dark", "logo-for-light", "scroll-thin"}
for c in sorted(in_components - DOC_CLASSES - KNOWN_OTHER):
    print(f"NOTE  platform has a new component class .{c}: it is listed under Class reference › Other classes; does it need a component page?")
other_rows = [[" ".join(f"<code>.{esc(c)}</code>" for c in other[k]), md_inline(esc(k))] for k in order]
page("class-reference", "Reference", "Class reference", "Which tokens each component class uses, and every other class in the stylesheet. Each component class works live on its component page.", [
    sec("class-reference", "Classes", md(CLASSREF)),
    sec("class-reference", "Other classes", "<p>The rest of the classes in <code>tailwind/styles.css</code> and <code>css/sgr.css</code>, with what Smart GeoRisk uses them for: the login page's seabed relief and small helpers. This list is read from the stylesheet on every update.</p>"
        + table(["Classes", "What they're for"], other_rows)),
])

# ── navigation, TOC, prev/next ──────────────────────────────────────────────
# Sidebar order. The groups keep their order; inside each, pages go by how much they are used: by how often Smart GeoRisk's
# screens use each component and token (counted in the prototype), with Colour ahead of Spacing because spacing is
# Tailwind's standard scale while the colours are Smart GeoRisk's own. A page not listed here goes last in its group, with a NOTE.
GROUP_ORDER = ["Getting started", "Foundations", "Components", "Reference"]
NAV_ORDER = ["overview", "logo", "claude",
             "colour", "typography", "spacing", "size", "radius", "colour-mode", "shadow",
             "c-button", "icons", "states", "c-tooltip", "c-toast", "c-panel", "c-tab", "c-navlink", "c-field", "c-pill",
             "c-dialog", "c-modeswitch", "c-profiledropdown", "c-toggle", "c-valuebox", "c-switch", "c-progress", "c-range",
             "token-files", "class-reference"]
for q in PAGES:
    if q["id"] not in NAV_ORDER: print(f"NOTE  page {q['id']} has no place in NAV_ORDER (build_docs.py): it goes last in {q['group']}")
PAGES.sort(key=lambda q: (GROUP_ORDER.index(q["group"]), NAV_ORDER.index(q["id"]) if q["id"] in NAV_ORDER else len(NAV_ORDER)))
GROUPS = []
for p in PAGES:
    if not GROUPS or GROUPS[-1][0] != p["group"]: GROUPS.append((p["group"], []))
    GROUPS[-1][1].append(p)
side = "".join(f'<div class="nav-group"><p class="nav-head">{esc(g)}</p><ul>' + "".join(f'<li><a href="#{p["id"]}" data-nav="{p["id"]}">{esc(p["nav"])}</a></li>' for p in ps) + "</ul></div>" for g, ps in GROUPS)
SR = ' class="sr-only"'
pages_html = ""
for i, p in enumerate(PAGES):
    toc = "".join(f'<li><a href="#{sid}" data-toc="{sid}">{esc(st)}</a></li>' for sid, st, _, _ in p["sections"] if st)
    body = "".join((f'<section class="doc-sec" aria-labelledby="{sid}-h"><h2 id="{sid}"><a class="anchor" href="#{sid}" aria-label="Link to {esc(st)}">{I_HASH}</a><span id="{sid}-h">{esc(st)}</span></h2>{h}</section>'
                    if st else f'<section class="doc-sec no-head" id="{sid}">{h}</section>') for sid, st, h, _ in p["sections"])
    prev_, next_ = (PAGES[i - 1] if i else None), (PAGES[i + 1] if i + 1 < len(PAGES) else None)
    pn = '<nav class="pager" aria-label="Previous and next page">'
    pn += f'<a class="pager-link prev" href="#{prev_["id"]}"><span class="pager-label">{I_LEFT}Previous</span><span class="pager-title">{esc(prev_["nav"])}</span></a>' if prev_ else "<span></span>"
    pn += f'<a class="pager-link next" href="#{next_["id"]}"><span class="pager-label">Next{I_RIGHT}</span><span class="pager-title">{esc(next_["nav"])}</span></a>' if next_ else "<span></span>"
    pn += "</nav>"
    pages_html += (f'<article class="doc" id="{p["id"]}" data-page data-group="{esc(p["group"])}" data-title="{esc(p["nav"])}" aria-labelledby="{p["id"]}-title" hidden>'
                   f'<div class="doc-main">{p["top"]}<header class="doc-head"><p class="eyebrow">{esc(p["eyebrow"])}</p><h1 id="{p["id"]}-title"{SR if p["hide_title"] else ""}>{esc(p["title"])}</h1><p class="doc-intro">{p["intro"]}</p>{p["extra"]}</header>'
                   f'{body}{pn}</div><aside class="toc" aria-label="On this page"><p class="toc-head">On this page</p><ul>{toc}</ul></aside></article>')

SITE_CSS = (HERE / "docs.css").read_text()
SITE_JS = (HERE / "docs.js").read_text()
tokens_css = PLAIN   # the page's own tokens (dark + light), not a deliverable
# ── For Claude and other AI tools: llms.txt, llms-full.txt and the kit's CLAUDE.md ──
# Made from the same sources as the pages, so they change whenever Smart GeoRisk does. No date in them: same sources, same files.
def demote(text, by):
    return re.sub(r"^(#{1,4}) ", lambda m: "#" * (len(m.group(1)) + by) + " ", text, flags=re.M)
def cell(t): return str(t).replace("|", "\\|").replace("\n", " ")
def md_table(head, rows):
    return "| " + " | ".join(head) + " |\n|" + " --- |" * len(head) + "\n" + "".join("| " + " | ".join(cell(c) for c in r) + " |\n" for r in rows)
SUMMARY = "Design tokens, components and guidelines for building Smart GeoRisk screens. " + LEAD
SETUP_MD = """1. Download the Smart GeoRisk Design Kit (`sgr-design-kit.zip`) and unzip it.
2. With Tailwind CSS v4, use `tailwind/styles.css` as the main CSS file: it already imports Tailwind. Without Tailwind, link `css/sgr.css` instead.
3. Put `fonts/` and `img/` in the static folder (`public/` in most frameworks).
4. Load `js/color-mode.js` in the `<head>`, before the stylesheet, so the page never flashes the wrong mode."""
guide_body = (OUT / "guidelines.md").read_text().split("\n## ", 1)[1]
colour_rows = [[f'`--{n}`', hexu(cval(n, "dark")), hexu(cval(n, "light")), f"`{tw_color(n)}`", COL[n]["usage"]] for _, names in GROUPS_C for n in names]
type_rows = [[f'`{st["name"]}`', f'{st["fontSize"]} / {st["lineHeight"]} / {st["fontWeight"]}' + (f' / {st["letterSpacing"]}' if st.get("letterSpacing", "normal") != "normal" else "")
              + (f' / width {STRETCH[st["name"]]}' if st["name"] in STRETCH else ""), f'`{TW_TYPE[st["name"]]}`', st["usage"]] for g in T["type"]["groups"] for st in g["styles"]]
SCALE_TW = {"spacing": lambda t: f'p-{t["name"][6:].replace("_", ".")}', "size": lambda t: SIZE_TW[t["value"]], "radius": lambda t: "rounded-" + t["name"][7:]}
scales = "".join('### ' + k.title() + '\n\n' + T[k]['note'] + '\n\n'
                 + md_table(["Token", "Value", "Tailwind", "Use"], [[f'`--{t["name"]}`', t["value"], f"`{SCALE_TW[k](t)}`", t["usage"]] for t in T[k]["tokens"]]) + "\n"
                 for k in ("spacing", "size", "radius"))
shadows = md_table(["Token", "Dark", "Light", "Use"], [[f'`--{t["name"]}`', f'`{t["value"]["dark"]}`', f'`{t["value"]["light"]}`', t["usage"]] for t in T["shadow"]["tokens"]])
comps = ""
for n in ORDER:
    rd = (DS / "components" / n / "README.md").read_text().split("\n", 1)[1].strip()
    comps += f"### {LABEL.get(n, n)}\n\n{demote(rd, 2)}\n\n"
others = "".join(f'- {", ".join("`." + c + "`" for c in other[k])}: {k}\n' for k in order if k != "—")
MODE_MD = """- `data-color-mode="dark"` (the default) or `"light"` on `<html>` sets the mode. The colour tokens are redefined under it, so every `bg-*`, `text-*` and `border-*` follows on its own.
- `js/color-mode.js` sets the mode before the first paint, saves the choice in `localStorage` under `sgr.colorMode` and keeps open tabs in step. From your own code: `SmartGeoRisk.colorMode.set('light')`, `.toggle()`, `.get()`, and `.subscribe(fn)` to redraw canvas drawings when the mode changes.
- `data-color-mode="dark"` on any element keeps that area dark inside a light page (a dark basemap, say).
- With Tailwind, the `light:` variant is for the rare change only light mode needs; it skips anything inside a forced-dark area.
- Canvas, D3 and WebGL drawings can't read CSS variables: import the palette from `tokens/sgr-colors.ts` and redraw when the mode changes."""
FACTS_MD = "\n".join(f"- **{k}:** {v}" for k, v in FACTS)
GUIDE_MD = demote("## " + guide_body, 1).strip().replace("Use the files on this page;", "Use the files in `img/`;")
COLOUR_NOTE, SHADOW_NOTE = T["color"]["note"], T["shadow"]["note"]
FONT_SANS, FONT_MONO = T["type"]["families"]["sans"], T["type"]["families"]["mono"]
COLOUR_TABLE = md_table(["Token", "Dark", "Light", "Tailwind", "Use"], colour_rows)
TYPE_TABLE = md_table(["Style", "Size / line height / weight", "Tailwind", "Use"], type_rows)
CREDITS_MD = ("Fonts: both free for commercial and personal use; keep the licence with the font files when you share them.\n\n"
              + md_table(["Font", "Made by", "Licence", "Source"], [list(r) for r in FONT_SOURCES])
              + "\nIcons: take any new icon from Lucide. Both licences allow free commercial use; keep the copyright and licence notice with copies of the icons.\n\n"
              + md_table(["Icons", "Made by", "Licence", "Source"], [list(r) for r in ICON_SOURCES]))
FILES_MD = "".join(f"- `{pth}`: {d}\n" for pth, d in FILES if pth not in ("llms.txt", "llms-full.txt"))   # the kit has neither llms.txt nor a copy of this file listed
LLMS_FULL = f"""# Smart GeoRisk Design Kit: full reference

> {SUMMARY}

This file is for Claude and other AI coding tools: everything in Smart GeoRisk Design Docs as plain text. Follow the rules first; the rest is the reference.

## Rules for building Smart GeoRisk screens

{AI_RULES}

## Set up

{SETUP_MD}

## Brand

{FACTS_MD}

## Guidelines

{GUIDE_MD}

## Tokens

### Colour

{COLOUR_NOTE}

{COLOUR_TABLE}
### Typography

`--font-sans`: {FONT_SANS} (Tailwind `font-sans`). `--font-mono`: {FONT_MONO} (Tailwind `font-mono`).

{TYPE_TABLE}
{scales}### Shadow

{SHADOW_NOTE}

{shadows}
## Components

Every component's classes are in `tailwind/styles.css` (with Tailwind) and `css/sgr.css` (without).

{comps}## Class reference

### Which class uses which token

{CLASSREF}

### Other classes

{others}
## Dark and light mode

{MODE_MD}

## Open source

{CREDITS_MD}
## Files in the Smart GeoRisk Design Kit

{FILES_MD}"""
(OUT / "llms-full.txt").write_text(LLMS_FULL)
LLMS = f"""# Smart GeoRisk Design Kit

> {SUMMARY}

Build Smart GeoRisk screens with the component classes and tokens in `tailwind/styles.css` (Tailwind CSS v4) or `css/sgr.css` (plain CSS). Never invent colours, fonts or sizes: use the tokens. Dark mode is the default; light mode is the same tokens under `data-color-mode="light"`. Icons come from Lucide (ISC License); the fonts are Archivo and JetBrains Mono (SIL Open Font License 1.1).

## Docs

- [Full reference](llms-full.txt): rules for building Smart GeoRisk screens, the guidelines, every token, every component's markup and rules, and the class reference, in one file. Read this first.
- [Guidelines](guidelines.md): the design guidelines only.

## Files

- [tailwind/styles.css](tailwind/styles.css): with Tailwind CSS v4, the main CSS file: tokens, light mode and every component class.
- [css/sgr.css](css/sgr.css): without Tailwind, the same compiled to plain CSS.
- [css/tokens.css](css/tokens.css): the tokens only, as CSS variables.
- [js/color-mode.js](js/color-mode.js): dark and light mode.
- [tokens/tokens.json](tokens/tokens.json): every token with its usage note.
- [tokens/sgr-colors.ts](tokens/sgr-colors.ts): colours for canvas, D3 and WebGL.
- [sgr-design-kit.zip](sgr-design-kit.zip): the Smart GeoRisk Design Kit: all of the above, the fonts, the logos, and a CLAUDE.md for Claude Code.

## Optional

- [Smart GeoRisk Design Docs](index.html): the same, for people, with live examples and code for every framework.
"""
(OUT / "llms.txt").write_text(LLMS)

# ── The download kit: everything a developer needs, in one zip ─────────────
import zipfile
KIT_README = """# Smart GeoRisk Design Kit

Everything a developer needs to build Smart GeoRisk screens in Angular, Gatsby, Laravel, Next.js, Nuxt, Qwik, React, SolidJS, Svelte, Vue or plain HTML.

- `tailwind/styles.css`: with Tailwind CSS v4, use it as your main CSS file.
- `css/sgr.css`: without Tailwind, link this one file instead.
- `css/tokens.css`: the tokens only, as CSS variables.
- `js/color-mode.js`: dark and light mode. Load it in the `<head>`, before the stylesheet.
- `tokens/`: colours for canvas, D3 and WebGL code (TypeScript), and every token as JSON.
- `fonts/` and `img/`: put both in your app's static folder (`public/` in most frameworks).
- `guidelines.md`: the design guidelines as plain text.
- `CLAUDE.md` and `llms-full.txt`: for Claude Code. Put both in your project root, so Claude follows Smart GeoRisk on every task. Already have a `CLAUDE.md`? Add this one's rules to it.

Every component, with code to copy for your framework, is in Smart GeoRisk Design Docs.
"""
KIT_FILES = ["tailwind/styles.css", "css/sgr.css", "css/tokens.css", "js/color-mode.js", "tokens/sgr-colors.ts", "tokens/tokens.json",
             "tokens/tokens.dtcg.json", "guidelines.md", "llms-full.txt"] + sorted(f"fonts/{f.name}" for f in (OUT / "fonts").iterdir() if f.is_file()) \
            + sorted(f"img/{f.name}" for f in (OUT / "img").iterdir() if f.is_file())
KIT_TEXTS = {"README.md": KIT_README, "CLAUDE.md": CLAUDE_MD}   # written straight into the kit, not served on their own
KIT_JSON = json.dumps({"name": KIT, "root": "sgr-design-kit/", "texts": KIT_TEXTS, "files": KIT_FILES}, ensure_ascii=False).replace("<", "\\u003c")
search_json = json.dumps(SEARCH, ensure_ascii=False).replace("</", "<\\/")

doc = f'''<!DOCTYPE html>
<html lang="en" data-color-mode="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>designDocs</title>
<meta name="claude:search" content="Smart GeoRisk Design Docs: the brand's design tokens and guidelines, laid out like a framework documentation site, for developers using Tailwind or plain CSS in any frontend framework, with a top bar, a left sidebar of pages and an On this page list. People browse colour, type, spacing, size, radius and shadow tokens in dark and light mode, try live components, and copy CSS, Tailwind, TypeScript and JSON code. Also called a design system, style guide or token reference.">
<meta name="theme-color" content="#020A1C">
<meta name="description" content="Smart GeoRisk Design Docs: the Smart GeoRisk Design Kit's design tokens, components and guidelines, for any frontend framework, with Tailwind CSS v4 or plain CSS.">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/archivo-variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/jetbrains-mono-variable.woff2" as="font" type="font/woff2" crossorigin>
<script>
  (function () {{
    var m = null;
    try {{ m = localStorage.getItem('sgr.colorMode'); }} catch (e) {{}}
    document.documentElement.dataset.colorMode = m === 'light' ? 'light' : 'dark';
  }})();
</script>
<style>
{FONT_FACES}
{tokens_css}
{site_comp_css}
{preview_css}
{SITE_CSS}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <div class="topbar-inner">
    <button type="button" class="btn btn-ghost btn-sm btn-icon menu-btn" aria-label="Open navigation" aria-expanded="false" aria-controls="sidebar">{I_MENU}</button>
    <a class="brand" href="#overview" aria-label="Smart GeoRisk Design Docs, overview">
      <img class="logo-for-dark" src="{svg_uri("sgr-logo-reversed.svg")}" alt="">
      <img class="logo-for-light" src="{svg_uri("sgr-logo.svg")}" alt="">
      <span class="brand-name">Design Docs</span>
    </a>
    <span class="version">v1.0</span>
    <button type="button" class="search-btn" data-open-search aria-label="Search">{I_SEARCH}<span class="search-label">Quick search…</span><kbd class="kbd">⌘K</kbd></button>
    <div class="mode-switch" role="group" aria-label="Colour mode">
      <button type="button" data-set-mode="light" aria-pressed="false" aria-label="Light mode" data-tip="Light mode">{I_SUN}</button>
      <button type="button" data-set-mode="dark" aria-pressed="true" aria-label="Dark mode" data-tip="Dark mode">{I_MOON}</button>
    </div>
  </div>
  <div class="crumbs" aria-label="Breadcrumb"><span data-crumb-group></span>{I_RIGHT}<span data-crumb-page></span></div>
</header>
<div class="layout">
  <aside class="sidebar" id="sidebar" aria-label="Pages">
    <div class="sidebar-head"><span>Pages</span><button type="button" class="btn btn-ghost btn-sm btn-icon" data-close-nav aria-label="Close navigation">{I_CLOSE}</button></div>
    <nav>{side}</nav>
  </aside>
  <div class="scrim" data-close-nav hidden></div>
  <main id="main" tabindex="-1">
    {pages_html}
    <footer class="foot"><img class="logo-for-dark" src="{svg_uri("sgr-symbol-reversed.svg")}" alt=""><img class="logo-for-light" src="{svg_uri("sgr-symbol.svg")}" alt="">
      <span>Smart GeoRisk Design Docs v1.0 · Latest update: {TODAY_SHORT}</span></footer>
  </main>
</div>
<div class="search-layer" data-search hidden>
  <div class="search-panel" role="dialog" aria-modal="true" aria-label="Search">
    <div class="search-field">{I_SEARCH}<input type="text" placeholder="Search pages, tokens and components" aria-label="Search" autocomplete="off" spellcheck="false" data-search-input role="combobox" aria-expanded="true" aria-controls="search-results"><kbd class="kbd">Esc</kbd></div>
    <ul id="search-results" role="listbox" class="search-results" data-search-results></ul>
    <p class="search-empty" data-search-empty hidden>No results. Try a token name like <code>sea</code> or a component like <code>toggle</code>.</p>
  </div>
</div>
<div class="toast-outlet" role="status" aria-live="polite"></div>
<script type="application/json" id="search-data">{search_json}</script>
<script type="application/json" id="kit-data">{KIT_JSON}</script>
<script>
{SITE_JS}
</script>
</body>
</html>
'''
(OUT / "index.html").write_text(doc)
# ── Write the kit zip (definitions are above the page template) ──
def _kit_entry(z, name, data):
    info = zipfile.ZipInfo("sgr-design-kit/" + name, date_time=(2026, 1, 1, 0, 0, 0))   # fixed date: same files, same zip
    info.compress_type = zipfile.ZIP_DEFLATED; info.external_attr = 0o644 << 16
    z.writestr(info, data)
with zipfile.ZipFile(OUT / KIT, "w") as z:
    for name, text in KIT_TEXTS.items(): _kit_entry(z, name, text)
    for f in KIT_FILES:
        if (OUT / f).exists(): _kit_entry(z, f, (OUT / f).read_bytes())
        else: print(f"NOTE  {KIT}: {f} is missing, left out")

print("index.html", round(len(doc) / 1024), "KB ·", len(PAGES), "pages ·", len(SEARCH), "search entries ·", sum(1 for x in OUT.rglob("*") if x.is_file()), "files")
