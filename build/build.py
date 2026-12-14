"""Rebuild Smart GeoRisk Design Docs from the platform prototype.

    python3 designDocs/build/build.py              # platform is the folder next to designDocs
    python3 designDocs/build/build.py /path/to/platform

Needs Python 3.10+ with markdown and pygments (pip install markdown pygments),
and Node with npm for the compiled CSS and the logo PNGs.
"""
import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
PLATFORM = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent / "platform"
if not (PLATFORM / "src" / "styles.css").exists():
    sys.exit(f"No platform/src/styles.css at {PLATFORM}. Pass the platform folder: build.py /path/to/platform")

for step in ("build_tokens.py", "build_components.py", "build_css.py", "build_logos.py", "build_docs.py"):
    print(f"── {step}")
    args = [sys.executable, str(HERE / step)] + ([str(PLATFORM)] if step != "build_components.py" else [])
    subprocess.run(args, check=True)
print("Done. Open designDocs/index.html to check, then publish the changed files.")
