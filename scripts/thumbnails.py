"""Capture static WebP thumbnails from local Commit World SVGs.

Developer setup: python -m pip install pillow playwright && playwright install chromium
Usage: python scripts/thumbnails.py docs/gallery/*.svg
"""
import argparse
import io
import os
from pathlib import Path
import shutil

from PIL import Image
from playwright.sync_api import sync_playwright

WIDTH = 960
ROOT = Path(__file__).resolve().parents[1]


def capture(page, source, destination):
    # Advance the SVG timeline past the construction and building entrances.
    page.set_content(
        "<!doctype html><style>body{margin:0}body>svg{display:block;width:100%;height:auto}</style>"
        + source.read_text(encoding="utf-8")
    )
    svg = page.locator("body > svg")
    svg.evaluate("""s => {
        s.pauseAnimations();
        s.setCurrentTime(20);
        for (const a of s.getAnimations({subtree:true})) {
            a.pause();
            a.currentTime = 20000;
        }
    }""")
    # Supersample small rooflines and preserve the rounded corners on both GitHub backgrounds.
    with Image.open(io.BytesIO(svg.screenshot(omit_background=True))) as image:
        size = (WIDTH, round(WIDTH * image.height / image.width))
        image.resize(size, Image.Resampling.LANCZOS).save(destination, quality=90, method=6)


def main():
    parser = argparse.ArgumentParser(description="Capture the README gallery with Chromium.")
    parser.add_argument("svg", type=Path, nargs="+", help="SVGs produced by commit-world")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "thumbs")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        chrome = os.getenv("CHROME") or shutil.which("chromium") or shutil.which("google-chrome")
        browser = playwright.chromium.launch(executable_path=chrome)
        page = browser.new_page(viewport={"width": WIDTH, "height": WIDTH}, device_scale_factor=2,
                                offline=True, java_script_enabled=False)
        for source in args.svg:
            destination = args.out / (source.stem + ".webp")
            capture(page, source, destination)
            print(f"{destination.name}  {destination.stat().st_size:,} bytes")
        browser.close()


if __name__ == "__main__":
    main()
