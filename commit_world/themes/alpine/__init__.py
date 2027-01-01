"""Alpine Express, a four-season calendar with a lakeside railway."""
from xml.sax.saxutils import escape

from ...engine import FONT
from . import railway, terrain, valley, village
from .svg import glow


def typography(info, night):
    ink = "#fffcf3" if night else "#102f48"
    sub = "#c5e2f7" if night else "#215576"
    best = f'{info["best"]:,} on {escape(info["best_date"])}' if info["best"] else "—"
    streak = f'{info["streak"]} day' + ("" if info["streak"] == 1 else "s")
    size = min(68, 395 // len(f'{info["total"]:,}'))
    noun = "contribution" if info["total"] == 1 else "contributions"
    return (
        '<style>@media(max-width:640px){#full{display:none}#compact{display:inline}'
        '#noun{font-size:32px}}</style>'
        f'<g transform="translate(45 0)" font-family="{FONT}" fill="{ink}">'
        f'<text y="85" font-size="{size}" font-weight="800" letter-spacing="-3">{info["total"]:,}'
        f'<tspan id="noun" dx="14" font-size="26" font-weight="600" letter-spacing="-.5">{noun}</tspan></text>'
        f'<text id="full" y="124" font-size="17" font-weight="500" fill="{sub}">Longest streak'
        f'<tspan dx="7" fill="{ink}" font-weight="700">{streak}</tspan>'
        f'<tspan dx="20">Best day</tspan><tspan dx="7" fill="{ink}" font-weight="700">{best}</tspan></text>'
        f'<text id="compact" display="none" y="128" font-size="27" font-weight="600">'
        f'Longest streak {info["streak"]}d · Best {info["best"]:,}</text>'
        '</g>')


def render(weeks, info, hemisphere="north", mode="day"):
    if hemisphere not in ("north", "south"):
        raise ValueError("hemisphere must be north or south")
    night = mode == "night"
    return "".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'viewBox="0 0 1200 640" role="img" aria-labelledby="title desc">',
        f'<title id="title">Alpine Express · {info["total"]:,} GitHub contributions</title>',
        '<desc id="desc">Weeks run left to right, Sunday at the back. Active days grow trees, '
        'houses and lodges. A clock tower marks the busiest day.</desc>',
        '<clipPath id="frame"><rect width="1200" height="640" rx="24"/></clipPath>',
        glow("lamp", "#ffac32"), village.symbols(night),
        '<g clip-path="url(#frame)">',
        valley.scenery(night), terrain.render(weeks, hemisphere == "south", night),
        railway.render(night), typography(info, night), '</g></svg>',
    ])
