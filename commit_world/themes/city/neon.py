"""Neon: a floating city with a cutaway maglev line beneath the street grid."""

import random
from dataclasses import dataclass
from html import escape

from ...engine import mix, tag
from .common import AW, box, extent, line, lots, poly, scale, streets


@dataclass(frozen=True)
class Palette:
    roof: str
    wall: str
    side: str
    deck: str
    steel: str
    dark: str
    accent: tuple


DAY = Palette(
    "#fffcf3",
    "#abc9de",
    "#537697",
    "#839cba",
    "#385978",
    "#172e4a",
    ("#21e2f3", "#ff673c", "#ffe06a", "#af9aff"),
)
NIGHT = Palette(
    "#97defc",
    "#436196",
    "#1e2556",
    "#292e56",
    "#252651",
    "#080d29",
    ("#41fbff", "#ff4692", "#ffc666", "#ae8aff"),
)


def project(x, y, z=0):
    """Week and weekday offsets in city units. Heights are in pixels."""
    return 14 * x - 11 * y, 5 * x + 9 * y - z


def block(x, y, z, width, depth, height, colors):
    return box(x, x + width, y, y + depth, z, z + height, colors, q=project)


def use(name, x, y):
    return f'<use xlink:href="#{name}" x="{x:.1f}" y="{y:.1f}"/>'


def moving(body, animation, attrs=""):
    """SMIL ignores animation-play-state. Offer a still pose for reduced motion."""
    return (
        f'<g class="motion"{attrs}>{animation}{body}</g>'
        f'<g class="still" display="none"{attrs}>{body}</g>'
    )


def light(x, y, color, radius, pulse=False):
    glow = f'<circle r="{radius}" fill="url(#glow{color[1:]})"/>'
    if pulse:
        glow = moving(
            glow,
            '<animate attributeName="opacity" values=".3;1;.3" ' 'dur="2.6s" repeatCount="indefinite"/>',
        )
    return f'<g transform="translate({x:.1f} {y:.1f})">{glow}' f'<circle r="1.2" fill="{color}"/></g>'


def materials(p):
    out = [
        '<filter id="blur" x="-25%" y="-25%" width="150%" height="150%">'
        '<feGaussianBlur stdDeviation="8"/></filter>'
    ]
    for i, color in enumerate(p.accent):
        top = mix(p.wall, color, 0.46 if p == NIGHT else 0.23)
        out.append(
            f'<linearGradient id="glass{i}" x2="0" y2="1">'
            f'<stop stop-color="{top}"/><stop offset=".58" stop-color="{p.side}"/>'
            f'<stop offset="1" stop-color="{p.dark}"/></linearGradient>'
            f'<radialGradient id="glow{color[1:]}"><stop stop-color="{color}"/>'
            f'<stop offset=".35" stop-color="{color}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        )
    return "".join(out)


def railway(p, length):
    """One projected side elevation, clipped behind the outer framework."""
    ice, red, amber, _ = p.accent
    out = [
        f'<clipPath id="rail"><rect width="{length}" height="21"/></clipPath>',
        f'<rect width="{length}" height="21" fill="{p.dark}"/>',
        f'<path d="M0 6H{length}M0 15H{length}" stroke="{p.side}" stroke-width="4"/>',
        f'<path d="M0 7H{length}M0 17H{length}" stroke="{ice}" opacity=".65"/>',
        '<g clip-path="url(#rail)">',
    ]
    # The two trains are half a cycle apart, so at least one is normally visible.
    width = min(180, length * 0.68)
    for start in (0.13, 0.63):
        route = length + width
        drive = (
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="{-width:.1f} 0" to="{length} 0" begin="{-start*14:.2f}s" '
            'dur="14s" repeatCount="indefinite"/>'
        )
        train = (
            f'<g transform="scale({width/180:.4f} 1)">'
            f'<path d="M0 15V4H166L180 12V15Z" fill="{p.roof}"/>'
            f'<path d="M0 12H179V14H0Z" fill="{red}"/>'
            f'<path d="M0 6H168L174 11H0Z" fill="{p.dark}"/>'
            f'<path d="M2 8.5H159" stroke="{amber}" stroke-width="3" stroke-dasharray="5 2"/>'
            f'<path d="M40 9H151" stroke="{p.steel}" stroke-width="12" stroke-dasharray="2 39"/>'
            f"{light(178, 12, ice, 13)}</g>"
        )
        out.append(moving(train, drive, f' transform="translate({start * route - width:.1f} 0)"'))
    out.append("</g>")
    for x in range(5, int(length) - 4, 63):
        out.append(
            f'<path d="M{x} 0h9l-5 21h-9Z" fill="{p.steel}"/>'
            f'<path d="M{x} 0l-5 21" stroke="{p.wall}" stroke-width="1.5"/>'
        )
    return "".join(out)


def platform(p, width, depth):
    """Recessed service core, exposed train tunnel, and interlocking edge panels."""
    ice, red, amber, _ = p.accent
    out = [
        poly(
            [project(x, y, -75) for x, y in ((0, 0), (width, 0), (width, depth), (0, depth))],
            p.dark,
            ' opacity=".23" filter="url(#blur)"',
        )
    ]
    # Tier offsets pull the lowest part of the city inwards on all four sides.
    tiers = [
        (0.81, -63, 18, p.steel, p.dark),
        (0.51, -52, 7, ice, p.wall),
        (0.39, -49, 22, p.side, p.steel),
        (0.14, -31, 26, p.dark, p.dark),
        (0, -14, 14, p.wall, p.side),
    ]
    for inset, z, h, left, right in tiers:
        out.append(block(inset, inset, z, width - 2 * inset, depth - 2 * inset, h, (p.deck, left, right)))
    # Front and end walls have different foreshortening.
    length = round(width * 14, 2)
    for far in (False, True):
        x, y = project(width if far else 0, 0 if far else depth)
        shear = 9 / 11 if far else 5 / 14
        span = depth * 11 if far else length
        out.append(f'<g transform="matrix({-1 if far else 1} {shear:.5f} 0 1 {x:.1f} {y:.1f})">')
        for i in range(0, int(span) - 22, 23):
            out.append(
                f'<path d="M{i} 2h22l-3 9H{i}Z" fill="{p.side if far else p.steel}"/>'
                f'<path d="M{i+2} 8h12" stroke="{ice if i%3 else amber}" stroke-width="2"/>'
            )
        if not far:
            out.append(f'<g transform="translate(0 13)">{railway(p, length)}</g>')
        else:
            for i in range(6, int(span) - 12, 16):
                out.append(
                    f'<path d="M{i} 15h12v19h-12Z" fill="{p.steel}"/>'
                    f'<path d="M{i+5} 16v15" stroke="{red}" stroke-width="3"/>'
                )
        for i in range(8, int(span) - 40, 37):
            out.append(
                f'<path d="M{i} 34h35l-3 11h-6l-4 12H{i+3}Z" fill="{p.dark}"/>'
                f'<path d="M{i+1} 34h31l-4 8h-6l-4 11H{i+6}Z" fill="{p.steel}"/>'
                f'<path d="M{i+7} 45h11" stroke="{p.wall}" stroke-width="7" stroke-dasharray="1 2"/>'
                f'<path d="M{i+22} 37h7" stroke="{amber if i%3 else red}" stroke-width="2"/>'
            )
        out.append("</g>")
    out.append(line(project(0, depth), project(width, depth), p.roof, 1.5))
    out.append(line(project(width, depth), project(width, 0), ice, 1.8))
    return "".join(out)


def avenue(p, n, width, depth):
    ice, red, amber, _ = p.accent
    out = []
    a = 4.5
    # Broad boulevard and perpendicular service streets.
    for x0, _ in streets(n):
        x = x0 + 0.75
        out.append(line(project(x, 0.25), project(x, depth - 0.25), p.dark, 6.8))
        out.append(
            line(project(x, 0.25), project(x, depth - 0.25), p.wall, 0.85, ' stroke-dasharray="3 4"')
        )
    out.append(
        poly([project(x, y) for x, y in ((0, a), (width, a), (width, a + AW), (0, a + AW))], p.dark)
    )
    for y, color in [(a, ice), (a + AW, red)]:
        out.append(line(project(0, y), project(width, y), color, 0.95))
    for y, color, speed in ((a + 0.18, amber, 14), (a + 0.53, ice, 11)):
        x0, x1 = (0.5, width - 0.5) if y < a + 0.3 else (width - 0.5, 0.5)
        num = max(1, n // 6)
        vx, vy = project(x1 - x0, 0)
        for k in range(num):
            frac = (k + 0.5) / num
            x, t = project(x0 + (x1 - x0) * frac, y)
            path = f"M0 0L{vx*(1-frac):.1f} {vy*(1-frac):.1f}M{-vx*frac:.1f} {-vy*frac:.1f}L0 0"
            drive = (
                f'<animateMotion dur="{speed}s" path="{path}" calcMode="paced" repeatCount="indefinite"/>'
            )
            car = f'<path d="M-2 -1L3 1" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            out.append(moving(car, drive, f' transform="translate({x:.1f} {t:.1f})"'))
    return "".join(out)


def shuttle(p):
    """Air taxi holding position above the back edge, with two pulsing jet nozzles."""
    ice, red, amber, _ = p.accent
    hover = (
        '<animateTransform attributeName="transform" type="translate" values="0 0;10 -5;0 0" '
        'calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1" '
        'dur="5.6s" repeatCount="indefinite"/>'
    )
    hull = "".join(
        [
            f'<path d="M-7 -12l19 -9 16 6 -16 13z" fill="{p.side}"/>',
            f'<path d="M8 -20l6 -4 18 7v5l-6 4 -18 -7z" fill="{p.steel}"/>',
            f'<path d="M8 -20l6 -4 18 7 -6 4z" fill="{p.wall}"/>',
            f'<path d="M12 -16l12 4" stroke="{amber}" stroke-width="1.5"/>',
            f'<path d="M-26 -7l-9 -19 7 2 20 17" fill="{p.wall}"/>',
            f'<path d="M-26 -7l-7 -14 4 1 12 16" fill="{red}"/>',
            f'<path d="M-32 -3l11 -10 22 1 28 13 9 10 -12 7 -27 -3 -31 -11z" fill="{p.steel}"/>',
            f'<path d="M-32 -3l11 -10 22 1 28 13 9 8 -15 3 -21 -2z" fill="{p.roof}" stroke="{p.wall}"/>',
            f'<path d="M-8 -6l8 -4 14 2 12 8 -12 3z" fill="{p.side}"/>',
            f'<path d="M-8 -6l15 1 7 8 -20 -6zM9 -5l6 7 10 -3 -10 -6z" fill="{p.dark}"/>',
            f'<path d="M-2 3l23 9 16 -2" fill="none" stroke="{red}" stroke-width="2"/>',
            f'<path d="M5 6l-8 13 -21 -8 9 -9z" fill="{p.wall}"/>',
            f'<path d="M-25 7l7 -4 20 8v8l-8 4 -19 -7z" fill="{p.steel}"/>',
            f'<path d="M-25 7l7 -4 20 8 -7 4z" fill="{p.roof}"/>',
            f'<path d="M-21 13l14 5" stroke="{amber}" stroke-width="2"/>',
            f'<path d="M-47 -6l15 5M-44 5l19 6" stroke="{ice}" stroke-width="2" opacity=".6" stroke-dasharray="4 6"/>',
            light(-31, 0, ice, 16, True),
            light(-24, 12, ice, 15, True),
            light(35, 12, amber, 6),
        ]
    )
    return f'<g transform="translate(757 91)">{moving(hull,hover)}</g>'


def courtyard(p, style):
    """Unoccupied lots are power cells and service bays, all below street signs."""
    out = block(0.03, 0.03, 0, 0.94, 0.94, 1.5, (p.side, p.steel, p.dark))
    if style == 0:
        out += block(0.15, 0.14, 1.5, 0.71, 0.68, 2, (p.deck, p.steel, p.dark))
        for k in range(3):
            out += line(
                project(0.22, 0.23 + k * 0.22, 3.5), project(0.78, 0.23 + k * 0.22, 3.5), p.steel, 1.7
            )
    elif style == 1:
        out += block(0.11, 0.09, 1.5, 0.45, 0.72, 4, (p.wall, p.deck, p.steel))
        out += block(0.61, 0.2, 1.5, 0.25, 0.57, 2, (p.deck, p.steel, p.dark))
        out += line(project(0.2, 0.68, 5.5), project(0.45, 0.68, 5.5), p.accent[2], 1.6)
    elif style == 2:
        out += '<ellipse cx="1.5" cy="5" rx="5" ry="3" fill="none" stroke="' + p.accent[0] + '"/>'
        out += line((0, 5), (3, 5), p.roof, 1)
    return out


def tower(p, level, style):
    """A small family of modular buildings, cached as symbols and reused across dates."""
    rng = random.Random(level * 31 + style)
    index = (level + style) % 4
    color = p.accent[index]
    warm = p.accent[2]
    glass = f"url(#glass{index})"
    dark = p.dark
    height = 14 + level * 10
    out = [block(0.015, 0.015, 0, 0.97, 0.97, 5, (p.roof, p.wall, p.steel))]
    # Storefront, then several different silhouettes above it.
    out.append(block(0.07, 0.07, 5, 0.86, 0.86, 3, (p.side, color, p.side)))
    out.append(block(0.02, 0.02, 8, 0.96, 0.96, 2, (p.roof, p.wall, p.steel)))
    start = 10
    stops = {
        0: [height - 7, height],
        1: [height * 0.65, height],
        2: [height],
        3: [height - 6, height],
    }[style]
    for i, end in enumerate(stops):
        inset = (0.08 + 0.13 * i) if style != 2 else 0.12
        if style == 3 and i == 1:
            inset = 0.035
        size = 1 - 2 * inset
        out.append(block(inset, inset, start, size, size, end - start, (p.wall, glass, p.steel)))
        # The two elevations are drawn in local coordinates; this keeps their
        # windows parallel to their own facade even on a moving platform.
        for side in (False, True):
            x, y = project(1 - inset if side else inset, inset if side else 1 - inset, end)
            skew = 9 / 11 if side else 5 / 14
            span = size * (11 if side else 14)
            out.append(f'<g transform="matrix({-1 if side else 1} {skew:.4f} 0 1 {x:.1f} {y:.1f})">')
            if style == 2:
                for k in range(1, 4):
                    out.append(
                        f'<path d="M{k*span/4:.1f} 0v{end-start:.1f}" stroke="{p.wall}" stroke-width=".7"/>'
                    )
            for floor in range(2, int(end - start) - 2, 4):
                if p == NIGHT:
                    pane = rng.choice(
                        [p.wall, p.side, dark, warm, color, p.roof]
                        if not side
                        else [p.side, dark, dark, p.wall, warm, color]
                    )
                else:
                    pane = rng.choice([p.steel, p.deck, p.dark, p.side, p.dark])
                dash = ' stroke-dasharray="2 1"' if style in (1, 3) else ""
                out.append(
                    f'<path d="M.7 {floor}h{span-1.4:.1f}" stroke="{pane}" stroke-width="1.7"{dash}/>'
                )
            if not side and style in (0, 2):
                out.append(f'<path d="M.5 0v{end-start:.1f}" stroke="{color}" stroke-width="1.6"/>')
            if side and style == 1 and i == 0:
                out.append(f'<path d="M2 0v{end-start:.1f}" stroke="{color}" stroke-width="3"/>')
            out.append("</g>")
        out.append(
            block(
                inset - 0.025,
                inset - 0.025,
                end - 0.8,
                size + 0.05,
                size + 0.05,
                1.2,
                (p.roof, color, p.wall),
            )
        )
        start = end
    if style in (0, 1):
        out.append(block(0.33, 0.33, height + 0.4, 0.34, 0.34, 3.6, (p.wall, p.side, p.steel)))
        h = height + 12
        out.append(line(project(0.5, 0.5, height + 4), project(0.5, 0.5, h), p.wall, 1.2))
        out.append(light(*project(0.5, 0.5, h), p.accent[1], 6, True))
    elif style == 3:
        out.append(block(0.18, 0.18, height + 0.4, 0.64, 0.64, 1.3, (dark, p.steel, p.side)))
        out.append(line(project(0.22, 0.22, height + 1.7), project(0.78, 0.22, height + 1.7), color, 1.4))
    else:
        out.append(block(0.27, 0.18, height + 0.4, 0.48, 0.64, 4, (p.roof, p.wall, p.steel)))
        out.append(line(project(0.28, 0.83, height + 4.4), project(0.72, 0.83, height + 4.4), color, 1.5))
    return "".join(out)


def needle(p):
    """Tallest day. Stacked observation decks orbit a narrow communications mast."""
    ice, red, _, _ = p.accent
    base = tower(p, 6, 2)
    out = [base, block(0.31, 0.31, 72, 0.38, 0.38, 56, (p.roof, p.wall, p.side))]
    out.append(line(project(0.35, 0.68, 80), project(0.35, 0.68, 128), red, 2))
    for z, size in ((78, 1.12), (90, 0.74), (112, 1.36), (119, 1.1), (127, 0.52)):
        out.append(block(0.5 - size / 2, 0.5 - size / 2, z, size, size, 4, (p.roof, p.wall, p.dark)))
        out.append(block(0.5 - size / 2, 0.5 - size / 2, z + 1, size, size, 2, (p.side, red, ice)))
    for radius in (18, 23):
        ring = (
            f'<ellipse cx="1.5" cy="-109" rx="{radius}" ry="{radius*.51:.1f}" stroke="{ice}" '
            'fill="none" stroke-width="1.4" stroke-dasharray="13 8 3 4"/>'
        )
        out.append(
            moving(
                ring,
                '<animate attributeName="stroke-dashoffset" from="0" to="-28" dur="2s" repeatCount="indefinite"/>',
            )
        )
    out.append(line((1.5, -122), (1.5, -148), p.wall, 2))
    out.append(light(1.5, -148, red, 12, True))
    return "".join(out)


def render(weeks, info, hemisphere="north", mode="day"):
    p = NIGHT if mode == "night" else DAY
    n = len(weeks)
    width, depth = (v + 1 for v in extent(n))
    level, maximum = scale(weeks)
    cells = list(lots(weeks))
    best = max(cells, key=lambda t: t[2], default=None)
    dates = {(i, d): stamp for i, week in enumerate(weeks) for d, _, stamp in week}
    symbols = {}
    ground, shadows, city = [], [], []
    highest = 0
    for cell in sorted(cells, key=lambda c: 5 * c[3] + 9 * c[4]):
        i, d, count, u, v = cell
        stamp = escape(dates[i, d])
        rng = random.Random(stamp)
        x, y = project(u + 0.5, v + 0.5)
        if count:
            if cell == best:
                key, h = "needle", 150
                symbols[key] = needle(p)
            else:
                tier = level(count) + int(5 * (count / maximum) ** 0.55)
                style = rng.randrange(4)
                key, h = f"b{tier}-{style}", 26 + 10 * tier
                if key not in symbols:
                    symbols[key] = tower(p, tier, style)
            highest = min(highest, y - h)
            # Cast shadows to the right, clipped by the edge of the platform.
            shadows.append(f'<path d="M{x-9:.1f} {y+10:.1f}l11 -9 9 3 {h*.23:.1f} 10 -11 9Z"/>')
            layer = city
        else:
            style = rng.choice((0, 1, 1, 2, 3, 3, 3, 3))
            key = f"d{style}"
            if key not in symbols:
                symbols[key] = courtyard(p, style)
            layer = ground
        detail = f"<g><title>{stamp} · {count:,}</title>{use(key,x,y)}</g>"
        layer.append(tag(detail, "day", date=stamp, count=count))

    deck = [project(x, y) for x, y in ((0, 0), (width, 0), (width, depth), (0, depth))]
    defs = (
        materials(p)
        + f'<clipPath id="deck">{poly(deck,p.dark)}</clipPath>'
        + "".join(f'<g id="{key}">{s}</g>' for key, s in symbols.items())
    )
    height = project(width, depth, -80)[1]
    span = width * 14 + depth * 11
    zoom = min(1.7, 980 / span, 521 / (height - highest))
    tx = 525 - (width * 14 - depth * 11) * zoom / 2
    ty = 280 - (height + highest) * zoom / 2
    return "".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'viewBox="0 0 1050 560" role="img" aria-labelledby="title desc">',
            "<style>@media (prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}}</style>",
            f'<title id="title">Neon · {info["total"]:,} GitHub contributions</title>',
            '<desc id="desc">Each lot represents a day. A transmission tower marks the busiest day. '
            "Maglev trains run below street level.</desc>",
            f"<defs>{defs}</defs>",
            shuttle(p) if n >= 40 else "",
            f'<g transform="translate({tx:.1f} {ty:.1f}) scale({zoom:.5f})">',
            platform(p, width, depth),
            avenue(p, n, width, depth),
            "".join(ground),
            f'<g fill="{p.dark}" opacity=".37" clip-path="url(#deck)">',
            "".join(shadows),
            "</g>",
            "".join(city),
            "</g></svg>",
        ]
    )
