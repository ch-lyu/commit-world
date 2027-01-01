"""Render the non-Blender gallery from one data file: docs/gallery/<theme>.svg + .png for day, and
<theme>-night.svg + .png for Alpine and the city themes. PNGs are 2x captures from headless Chrome or Chromium.

Usage:
  python3 -m commit_world <user> --save-data me.json --themes metropolis --out /tmp/x   # once, to get data
  python3 scripts/gallery.py me.json [--out docs/gallery] [--force-day] [--no-png]

Existing day images are only replaced when they come out identical or with --force-day, so a newer calendar
doesn't silently change the gallery; night images are always written.
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from commit_world import data  # noqa: E402
from commit_world.themes import NIGHT_THEMES, THEMES  # noqa: E402

CHROMES = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
           "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]


def find_chrome():
    for c in [os.environ.get("CHROME")] + CHROMES:
        if c and (os.path.isfile(c) or shutil.which(c)):
            return shutil.which(c) or c
    sys.exit("gallery: PNG capture needs Chrome or Chromium. Install it, set CHROME=/path/to/chrome, or pass --no-png.")


def capture(chrome, svg, png, background):
    """Screenshot svg at 2x with its animations paused at 20 s, when every building has risen."""
    _, _, width, height = ET.parse(svg).getroot().get("viewBox").split()
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp, "page.html")
        page.write_text(f'<!doctype html><style>body{{margin:0;background:{background}}}object{{display:block}}</style>'
                        f'<object data="{pathlib.Path(svg).resolve().as_uri()}" width="{width}" height="{height}"></object>'
                        '<script>addEventListener("load",()=>{const s=document.querySelector("object").contentDocument'
                        '.documentElement;s.pauseAnimations();s.setCurrentTime(20)})</script>')
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--force-device-scale-factor=2", f"--window-size={width},{height}", "--virtual-time-budget=6000",
                        f"--screenshot={pathlib.Path(png).resolve()}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)


def main(argv=None):
    p = argparse.ArgumentParser(description="Render the README gallery (day for every theme, night for Alpine and the cities).")
    p.add_argument("data", help="a data file saved with --save-data")
    p.add_argument("--out", default=str(pathlib.Path(__file__).resolve().parent.parent / "docs" / "gallery"))
    p.add_argument("--force-day", action="store_true", help="replace day images even when they differ")
    p.add_argument("--no-png", action="store_true", help="only write the SVGs")
    a = p.parse_args(argv)
    weeks, info = data.load(a.data)
    chrome = None if a.no_png else find_chrome()
    os.makedirs(a.out, exist_ok=True)
    for theme, render in THEMES.items():
        jobs = [("day", theme, "#ffffff")] + ([("night", f"{theme}-night", "#0d1117")] if theme in NIGHT_THEMES else [])
        for mode, name, background in jobs:
            svg = render(weeks, info, mode=mode) if mode == "night" else render(weeks, info)
            path = os.path.join(a.out, f"{name}.svg")
            old = pathlib.Path(path).read_text(encoding="utf-8") if os.path.exists(path) else None
            if mode == "day" and old is not None and old != svg and not a.force_day:
                print(f"{name}: differs from the existing gallery image, kept it (use --force-day to replace)")
                continue
            status = "unchanged" if old == svg else "written"
            with open(path, "w", encoding="utf-8") as f:
                f.write(svg)
            if chrome and (status == "written" or not os.path.exists(path[:-4] + ".png")):
                capture(chrome, path, path[:-4] + ".png", background)
            print(f"{name}: {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
