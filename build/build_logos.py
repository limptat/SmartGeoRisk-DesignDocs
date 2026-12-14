"""Make every logo file the Logo page offers, from platform's own logo SVGs, as SVG and PNG.

From platform/assets/img (sgr-logo.svg, sgr-logo-reversed.svg, sgr-symbol.svg, sgr-symbol-reversed.svg):
- wordmark in one colour: black and white
- app icon / avatar: the symbol alone, centred on a transparent square, in the same four colourways as the
  wordmark (colour, reversed, black, white). No circle or rounded square: the app store, the OS or the
  avatar slot applies its own shape.
- favicon: platform's favicon, which is already the symbol on a transparent square
- a PNG of every logo file (wordmarks 1648px wide, symbols 1024px wide, icons 1024 x 1024), all transparent

Writes designDocs/img/. PNGs are rendered with resvg (Node; npm installs it in a temporary folder). If Node
or npm is missing, the existing PNGs are kept, and a NOTE says when one no longer matches its SVG.
"""
import hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
PLATFORM = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent / "platform"
SRC = PLATFORM / "assets" / "img"
OUT = HERE.parent / "img"
MANIFEST = HERE / "source" / "assets" / "Logos" / "png-sources.json"   # which SVG each PNG was made from
OUT.mkdir(exist_ok=True)

MONO_BLACK = "#181818"    # one-colour logo on light grounds
MONO_WHITE = "#FFFFFF"    # one-colour logo on dark grounds

def clean(svg):
    """The platform file without metadata, so derived files stay small."""
    svg = re.sub(r"<metadata>.*?</metadata>\s*", "", svg, flags=re.S)
    return re.sub(r'\s+xmlns:c2pa="[^"]*"', "", svg)

def mono(svg, colour):
    """The logo in one colour. The colour logo is drawn as separate shapes that meet edge to edge; in one colour,
    browsers and resvg would show a faint line along every join, so the shapes become one path. Shapes with their
    own fill-rule (letters with holes, like the O and R) stay apart: they don't touch the others."""
    svg = re.sub(r'fill="#[0-9A-Fa-f]{3,8}"', f'fill="{colour}"', svg)
    shape = re.compile(r'(\s*)<path d="([^"]+)" fill="' + re.escape(colour) + r'"\s*/>')
    found = shape.findall(svg)
    if len(found) < 2: return svg
    one = '<path d="' + " ".join(d for _, d in found) + f'" fill="{colour}"/>'
    first = [True]
    def put(m):                                  # the joined path where the first shape was, the others removed
        if not first[0]: return ""
        first[0] = False
        return m.group(1) + one
    return shape.sub(put, svg)

def inner(svg):
    """The drawing inside an <svg> element, and its viewBox."""
    vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1).strip()
    return body, vb

def icon(symbol_svg):
    """The symbol centred on a transparent 512 x 512 square, 56% of the height (it is taller than wide), so a circle or rounded mask never cuts it."""
    body, (_, _, w, h) = inner(symbol_svg)
    s = 512 * 0.56 / max(w, h)
    x, y = (512 - w * s) / 2, (512 - h * s) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512" fill="none">'
            f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.4f})">{body}</g></svg>\n')

def no_tile(svg):
    """ded's favicon is the symbol on a transparent ground. Smart GeoRisk's platform favicon already is; a tile, if one is ever added, comes off."""
    out, n = re.subn(r"<rect\b[^>]*/>", "", svg, count=1)
    return out

logo = clean((SRC / "sgr-logo.svg").read_text())
symbol = clean((SRC / "sgr-symbol.svg").read_text())
symbol_rev = clean((SRC / "sgr-symbol-reversed.svg").read_text())

MADE = {
    "sgr-logo-black.svg": mono(logo, MONO_BLACK),
    "sgr-logo-white.svg": mono(logo, MONO_WHITE),
    "sgr-icon.svg": icon(symbol),
    "sgr-icon-reversed.svg": icon(symbol_rev),
    "sgr-icon-black.svg": icon(mono(symbol, MONO_BLACK)),
    "sgr-icon-white.svg": icon(mono(symbol, MONO_WHITE)),
    "favicon.svg": no_tile(clean((SRC / "favicon.svg").read_text())),
}
for name, svg in MADE.items():
    (OUT / name).write_text(svg)

# Files this script made before and no longer does: the icons used to sit in circles and rounded squares.
RETIRED = []
for base in RETIRED:
    for f in (OUT / f"{base}.svg", OUT / f"{base}.png"):
        if f.exists():
            try: f.unlink(); print(f"logos: removed img/{f.name} (replaced by the transparent icons)")
            except OSError: print(f"NOTE  img/{f.name} is no longer used: delete it")

# PNG of every logo file: (svg, png, width in px)
PNG = [("sgr-logo.svg", 1648), ("sgr-logo-reversed.svg", 1648), ("sgr-logo-black.svg", 1648), ("sgr-logo-white.svg", 1648),
       ("sgr-symbol.svg", 1024), ("sgr-symbol-reversed.svg", 1024),
       ("sgr-icon.svg", 1024), ("sgr-icon-reversed.svg", 1024), ("sgr-icon-black.svg", 1024), ("sgr-icon-white.svg", 1024), ("favicon.svg", 512)]
def svg_text(name):
    return MADE[name] if name in MADE else clean((SRC / name).read_text())
def digest(name, width):
    return hashlib.sha256((svg_text(name) + str(width)).encode()).hexdigest()[:16]

manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
todo = [(n, w) for n, w in PNG if manifest.get(n) != digest(n, w) or not (OUT / n.replace(".svg", ".png")).exists()]
if not todo:
    print(f"logos: {len(MADE)} variants, PNGs up to date"); sys.exit(0)

npm = shutil.which("npm"); node = shutil.which("node")
if not (npm and node):
    for n, _ in todo: print(f"NOTE  img/{n.replace('.svg', '.png')} doesn't match its SVG any more: install Node to render it")
    sys.exit(0)
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    (tmp / "package.json").write_text(json.dumps({"private": True}))
    r = subprocess.run([npm, "install", "--silent", "--no-audit", "--no-fund", "@resvg/resvg-js@2"], cwd=tmp, capture_output=True, text=True)
    if r.returncode != 0:
        print("WARNING: could not install resvg; kept the existing PNGs.\n" + r.stderr[-400:]); sys.exit(0)
    jobs = []
    for n, w in todo:
        (tmp / n).write_text(svg_text(n))
        jobs.append({"svg": str(tmp / n), "png": str(OUT / n.replace(".svg", ".png")), "width": w})
    (tmp / "jobs.json").write_text(json.dumps(jobs))
    (tmp / "render.js").write_text(
        "const fs = require('fs'); const { Resvg } = require('@resvg/resvg-js');\n"
        "for (const j of JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))) {\n"
        "  const png = new Resvg(fs.readFileSync(j.svg, 'utf8'), { fitTo: { mode: 'width', value: j.width } }).render().asPng();\n"
        "  fs.writeFileSync(j.png, png);\n}\n")
    r = subprocess.run([node, "render.js", "jobs.json"], cwd=tmp, capture_output=True, text=True)
    if r.returncode != 0:
        print("WARNING: resvg failed; kept the existing PNGs.\n" + r.stderr[-400:]); sys.exit(0)
for n, w in todo: manifest[n] = digest(n, w)
MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
print(f"logos: {len(MADE)} variants, rendered {len(todo)} PNG{'s' if len(todo) != 1 else ''}")
