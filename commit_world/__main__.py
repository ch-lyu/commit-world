"""Command line: python -m commit_world USER [--themes ...] [--hemisphere ...] [--night] [--out DIR]"""
import argparse
import os
import sys

from . import __version__, data, public, studio
from .themes import NIGHT_THEMES, THEMES


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="commit-world",
        description="Render a GitHub contribution calendar as Blender PNGs and animated SVGs.")
    p.add_argument("user", help="GitHub username")
    choices = ["harbor", *THEMES]
    p.add_argument("--themes", default="all",
                   help="comma-separated names. 'all' (default) selects all themes except harbor. Themes: " + ", ".join(choices))
    p.add_argument("--hemisphere", choices=("north", "south"), default="north",
                   help="which half of the year is summer in seasonal themes (default: north)")
    p.add_argument("--blend", action="store_true", help="save editable .blend files with --themes harbor")
    p.add_argument("--night", action="store_true",
                   help="also render a night version for harbor and the following SVG themes ("
                        + ", ".join(NIGHT_THEMES) + "); island themes have no night version and ignore this")
    p.add_argument("--out", default="dist", help="output directory (default: dist)")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--public", action="store_true",
                        help="read the public profile without a token (no language statistics)")
    source.add_argument("--data", metavar="FILE", help="render from a saved data file instead of calling GitHub")
    p.add_argument("--save-data", metavar="FILE", help="also write the data to FILE, for offline renders later")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)

    themes = list(THEMES) if a.themes.strip() == "all" else [t.strip() for t in a.themes.split(",") if t.strip()]
    themes = list(dict.fromkeys(themes))
    if a.blend and "harbor" not in themes:
        return fail("--blend requires --themes harbor")
    unknown = [t for t in themes if t not in choices]
    if unknown or not themes:
        return fail(f"unknown theme {', '.join(unknown) or '(none given)'}; choose from: {', '.join(choices)}")
    try:
        if a.data:
            weeks, info = data.load(a.data)
        elif a.public:
            weeks, info = public.fetch(a.user)
        else:
            token = os.environ.get("GITHUB_TOKEN")
            if not token:
                return fail("set GITHUB_TOKEN to a GitHub token, or pass --public or --data FILE")
            weeks, info = data.fetch(a.user, token, languages=any(t not in ("alpine", "harbor", "neon") for t in themes))
    except data.DataError as e:
        return fail(str(e))
    if a.save_data:
        data.save(a.save_data, weeks, info)

    os.makedirs(a.out, exist_ok=True)
    for theme in themes:
        if theme == "harbor":
            try:
                studio.render(weeks, a.out, night=a.night, blend=a.blend)
            except studio.RenderError as e:
                return fail(str(e))
            continue
        for mode in ("day", "night") if a.night and theme in NIGHT_THEMES else ("day",):
            path = os.path.join(a.out, f"{theme}.svg" if mode == "day" else f"{theme}-night.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(THEMES[theme](weeks, info, a.hemisphere, mode=mode) if mode == "night" else
                        THEMES[theme](weeks, info, a.hemisphere))
            print("wrote", path)
    return 0


def fail(message):
    print(f"commit-world: error: {message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
