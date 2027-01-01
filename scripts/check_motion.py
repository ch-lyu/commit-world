"""Smoke-test rendered SVGs in Chromium as README images.

Dev only: pip install playwright pillow && playwright install chromium
python scripts/check_motion.py docs/gallery/*.svg
python scripts/check_motion.py --reduced-motion png dist/harbor*.svg
"""

import argparse
import base64
import io
import os
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


def image_uri(path):
    data = path.read_bytes()
    if path.suffix == ".svg":
        root = ET.fromstring(data)
        for element in root.iter():
            if element.tag.endswith("}script"):
                raise ValueError(f"{path} contains a script")
            for name, value in element.items():
                if name.rsplit("}", 1)[-1] in ("href", "src") and not value.startswith(("#", "data:")):
                    raise ValueError(f"{path} contains an external reference")
        urls = re.findall(rb"""url\(\s*['"]?([^'")]+)""", data, re.I)
        if b"@import" in data.lower() or any(not url.startswith((b"#", b"data:")) for url in urls):
            raise ValueError(f"{path} references external CSS resources")
    mime = "image/svg+xml" if path.suffix == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def check(page, path, reduced):
    if path.suffix != ".svg":
        raise ValueError(f"expected an SVG file, got {path}")
    night = path.stem.endswith("-night")
    page.emulate_media(color_scheme="dark" if night else "light",
                       reduced_motion="reduce" if reduced else "no-preference")
    source = ""
    if reduced == "png":
        png = image_uri(path.with_suffix(".png"))
        source = f'<source media="(prefers-reduced-motion: reduce)" srcset="{png}">'
    page.set_content('<style>body{margin:0}img{width:100%;display:block}</style>'
                     f'<picture>{source}<img src="{image_uri(path)}"></picture>')
    img = page.locator("img")
    for width in (840, 360):
        page.set_viewport_size({"width": width, "height": 700})
        img.evaluate("img => img.decode()")
        if img.evaluate("img => img.currentSrc.startsWith('data:image/png')") != (reduced == "png"):
            raise ValueError(f"{path} selected the wrong source")
        box = img.bounding_box()
        if not box or box["width"] != width or box["height"] < 1:
            raise ValueError(f"{path} unexpected image bounds {box}")

        def frame():
            return Image.open(io.BytesIO(page.screenshot(clip=box))).convert("RGB")

        first = frame()
        if not any(lo != hi for lo, hi in first.getextrema()):
            raise ValueError(f"{path} rendered a blank image")
        changed = 0
        # Avoid single-pixel noise and retry if the first capture landed in a pause.
        for delay in (420, 730):
            page.wait_for_timeout(delay)
            delta = ImageChops.difference(first, frame()).convert("L")
            changed = max(changed, sum(delta.histogram()[4:]))
            if changed >= 4:
                break
        print(f"{path.name} {width}px reduced={reduced or 'off'} changed={changed}", flush=True)
        if (changed >= 4) != (reduced is None):
            raise ValueError(f"{path} expected {'a still frame' if reduced else 'visible motion'}")


def main():
    parser = argparse.ArgumentParser(description="Compare pixels in successive README image frames.")
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--reduced-motion", choices=("svg", "png"),
                        help="also test reduced motion in the SVG itself or via a sibling PNG in <picture>")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROME") or shutil.which("chromium"))
        page = browser.new_page(offline=True)
        for path in args.files:
            check(page, path, None)
            if args.reduced_motion:
                check(page, path, args.reduced_motion)
        browser.close()


if __name__ == "__main__":
    main()
