"""Lightweight, self-contained animation in the orthographic Blender camera.

All distances below are in calendar cells, including underwater depth. The far
and near shipping lanes are outside the data grid so traffic cannot hit a lot.
"""

import base64
import math
from random import Random


def pair(x, y):
    return f"{x:.3f} {y:.3f}"


class Projection:
    def __init__(self, camera):
        self.origin = camera["origin"]
        self.x, self.y, self.z = camera["axes"]
        self.front = camera["front"]
        self.n = camera["weeks"]
        self.depth = camera["depth"]

    def offset(self, x, y=0, z=0):
        return tuple(x * a + y * b + z * c for a, b, c in zip(self.x, self.y, self.z))

    def point(self, x, y, z=0):
        dx, dy = self.offset(x, y, z)
        return pair(self.origin[0] + dx, self.origin[1] + dy)

    def matrix(self, base, u, v):
        return f"matrix({pair(*u)} {pair(*v)} {self.point(*base)})"


def move(values, duration, phase=0):
    return (
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{values}" begin="{-phase:.2f}s" dur="{duration:g}s" repeatCount="indefinite"/>'
    )


def fade(values, duration, phase=0):
    return (
        f'<animate attributeName="opacity" values="{values}" begin="{-phase:.2f}s" '
        f'dur="{duration:g}s" repeatCount="indefinite"/>'
    )


def waves(view, night):
    rng = Random(411)
    # Light glints run parallel to the quay. Leave space for the two ferries.
    out = []
    for _ in range(view.n):
        x = rng.uniform(-view.n / 2 + 0.3, view.n / 2 - 0.48)
        y = rng.uniform(view.front + 0.15, -3.64)
        end = pair(*view.offset(rng.uniform(0.11, 0.45)))
        out.append(
            f'<path d="M{view.point(x,y)}l{end}"><animate attributeName="opacity" '
            f'values="0;0;{rng.uniform(.42,.92):.2f};0;0" dur="{rng.uniform(2,5):.1f}s" '
            f'begin="-{rng.uniform(0,6):.2f}s" repeatCount="indefinite"/></path>'
        )
    color = "#90dced" if night else "#e9fff7"
    return (
        f'<g stroke="{color}" stroke-linecap="round" stroke-width="{view.x[0]*.045:.2f}">'
        + "".join(out)
        + "</g>"
    )


def aquarium(view, night):
    """Cutaway behind the near face, bounded independently of camera angle."""
    rng = Random(9)
    depth_axis = (-view.z[0], -view.z[1])
    front = view.matrix((-view.n / 2, view.front, 0), view.x, depth_axis)
    n = view.n
    out = [
        f'<g transform="{front}"><clipPath id="reef"><rect x=".01" y=".04" width="{n-.02}" '
        f'height="{view.depth-.12}"/></clipPath><g clip-path="url(#reef)">'
    ]
    # Loose, offset caustic bands, changing with the direction of the swell.
    for i in range(0, n, 3):
        x = rng.uniform(i - 1, i + 1)
        out.append(
            f'<g opacity="{.08 if night else .14}">'
            + move("0 0;.58 0;0 0", rng.randint(6, 10), i)
            + f'<path d="M{x:.2f} 0h.11l-1 2.5h-.3ZM{x+.2:.2f} 0h.63l-.5 2.5h-1.2Z" fill="url(#ray)"/></g>'
        )
    for i in range(max(1, n // 8)):
        direction = 1 if i % 2 == 0 else -1
        travel = n + 7
        start = -3.5 if direction == 1 else n + 3.5
        seconds = travel / rng.uniform(0.85, 1.4)
        phase = seconds * (i + 0.52) / max(1, n // 8)
        color = (
            ("#72cfce" if night else "#075165") if direction > 0 else ("#ffcb77" if night else "#ffe09b")
        )
        school = []
        for j in range(5):
            x = -0.46 * j
            y = (-1) ** j * (0.12 + j * 0.035)
            s = rng.uniform(0.63, 1.15)
            school.append(
                f'<g transform="translate({pair(x,y)}) scale({s:.2f})"><g>'
                + move("0 0;.08 -.095;0 0;-.07 .06;0 0", 3 + i % 3, j * 0.37)
                + '<use xlink:href="#fish"/></g></g>'
            )
        out.append(
            "<g>"
            + move(f"{start} 0;{start+direction*travel} 0", seconds, phase)
            + f'<g transform="translate(0 {1.02+i%3*.31}) scale({direction} 1)" fill="{color}" '
            'opacity=".82">' + "".join(school) + "</g></g>"
        )
    for i in range(2, n, 6):
        for j in range(3):
            seconds = rng.uniform(3, 5)
            out.append(
                f'<g transform="translate({i+j*.13} 2.25)"><g>'
                + move("0 0;.09 -.65;-.05 -1.3;.1 -2", seconds, i + 0.5 * j)
                + fade("0;.62;.22;0", seconds, i + 0.5 * j)
                + f'<circle r="{rng.uniform(.025,.06):.3f}" stroke="#d4ffff" stroke-width=".018" fill="none"/></g></g>'
            )
    return "".join(out) + "</g></g>"


def ferry(view, direction, row, duration, phase, night):
    """Project the hull, cabin, wheelhouse and wake from the same basis as the port."""

    def p(x, y, z=0):
        return pair(*view.offset(direction * x, y, z))

    def poly(points, color, alpha=1):
        d = "M" + "L".join(p(*xyz) for xyz in points) + "Z"
        return f'<path d="{d}" fill="{color}" opacity="{alpha:g}"/>'

    def block(x, y, z, w, d, h, front, end, top):
        a, b, c = x + w, y + d, z + h
        ex = a if direction > 0 else x
        return (
            poly([(x, y, z), (a, y, z), (a, y, c), (x, y, c)], front)
            + poly([(ex, y, z), (ex, b, z), (ex, b, c), (ex, y, c)], end)
            + poly([(x, y, c), (a, y, c), (a, b, c), (x, b, c)], top)
        )

    trim = "#f45128" if direction > 0 else "#e6a142"
    white = "#bddeef" if night else "#fff7e5"
    glass = "#ffdc81" if night else "#1f454a"
    hull = [(-1, -0.28), (0.69, -0.28), (1.25, 0), (0.69, 0.28), (-1, 0.28)]
    body = [poly([(x + 0.1, y - 0.04, 0) for x, y in hull], "#0a3545", 0.52)]
    for a, b in zip(hull, hull[1:] + hull[:1]):
        body.append(
            poly(
                [
                    (a[0] * 0.9, a[1] * 0.81, 0.01),
                    (b[0] * 0.9, b[1] * 0.81, 0.01),
                    (*b, 0.31),
                    (*a, 0.31),
                ],
                trim if a[1] < 0 else "#9d3823",
            )
        )
    body.append(poly([(*q, 0.31) for q in hull], white))
    body.append(block(-0.85, -0.235, 0.31, 1.42, 0.47, 0.39, white, "#9cbac1", white))
    for j in range(6):
        x = -0.79 + j * 0.222
        body.append(
            poly(
                [(x, -0.24, 0.4), (x + 0.149, -0.24, 0.4), (x + 0.149, -0.24, 0.61), (x, -0.24, 0.61)],
                glass,
            )
        )
    body.append(block(-0.92, -0.29, 0.7, 1.58, 0.58, 0.087, "#5d777c", "#395359", white))
    body.append(block(0.02, -0.196, 0.78, 0.49, 0.39, 0.235, glass, glass, white))
    body.append(block(-0.04, -0.24, 1, 0.6, 0.48, 0.09, white, "#8eaab2", white))
    body.append(block(-0.66, -0.11, 0.78, 0.22, 0.22, 0.37, trim, "#ab3820", "#173746"))
    body.append(block(-0.66, -0.11, 1.09, 0.22, 0.22, 0.09, "#214054", "#123047", "#173746"))
    if night:
        body.append(f'<circle cx="0" cy="0" r="{view.x[0]:.2f}" fill="url(#lamp)" opacity=".54"/>')
    wake = []
    for side in (-1, 1):
        for j in range(5):
            x = -1 - j * 0.32
            y = side * (0.21 + j * 0.043)
            wake.append(
                f'<path d="M{p(x,y)}l{p(-.42,side*.057)}" stroke="#c9ffff" '
                f'stroke-width="{view.x[0]*.075:.2f}" opacity="{.62-j*.11:.2f}"/>'
            )
    start, end = direction * (-view.n / 2 + 2.75), direction * (view.n / 2 - 1.3)
    return (
        '<g data-kind="ferry">'
        + move(f"{view.point(start,row)};{view.point(end,row)}", duration, phase)
        + f'<animate attributeName="opacity" keyTimes="0;.055;.94;1" values="0;1;1;0" '
        f'dur="{duration}s" begin="-{phase}s" repeatCount="indefinite"/>'
        + "<g>"
        + fade(".48;.9;.48", 1.2)
        + "".join(wake)
        + "</g><g>"
        + move(f"0 0;{p(0,0,.048)};0 0", 2.1)
        + "".join(body)
        + "</g></g>"
    )


def beacon(view, weeks, night):
    count, i, d = max(((c, -i, -d) for i, w in enumerate(weeks) for d, c, _ in w), default=(0, 0, 0))
    if not count:
        return ""
    x, y = -i - (len(weeks) - 1) / 2, 3 + d
    origin = view.point(x, y, 4.42)
    s = view.x[0]
    # A rotating horizontal beam projects to an ellipse in this view.
    cones = []
    if night:
        for j in range(33):
            a = j * math.tau / 32
            ends = [
                pair(*view.offset(5.6 * math.cos(b), 5.6 * math.sin(b))) for b in (a - 0.11, a + 0.11)
            ]
            cones.append("M0 0L" + " ".join(ends) + "Z")
    beam = (
        (
            f'<path fill="#ffdd82" opacity=".14" d="{cones[0]}"><animate attributeName="d" '
            f'dur="8s" values="{";".join(cones)}" repeatCount="indefinite"/></path>'
        )
        if cones
        else ""
    )
    return (
        f'<g transform="translate({origin})">{beam}<g>'
        + fade(".1;.14;.12;1;.18;.15;.13;.1;.1", 4)
        + f'<circle r="{s*1.52:.3f}" fill="url(#lamp)"/><circle r="{s*.21:.3f}" fill="#fffce7"/></g></g>'
    )


def render(weeks, camera, webp, night=False):
    view = Projection(camera)
    w, h = camera["size"]
    data = base64.b64encode(webp).decode("ascii")
    total = sum(c for week in weeks for _, c, _ in week)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title">',
        f'<title id="title">Harbor · {total:,} GitHub contributions</title>',
        "<style>@media (prefers-reduced-motion:reduce){.motion{display:none}}</style>",
        '<defs><linearGradient id="ray" x2="0" y2="1"><stop stop-color="#baffef"/>'
        '<stop offset="1" stop-color="#baffef" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="lamp"><stop stop-color="#fff7b3"/><stop offset=".3" stop-color="#ffb02c" '
        'stop-opacity=".57"/><stop offset="1" stop-color="#ffb02c" stop-opacity="0"/></radialGradient>'
        '<path id="fish" d="M.26 0Q.095 -.15 -.12 -.02L-.23 -.103Q-.2 0 -.23 .103L-.12 .02Q.095 .15 .26 0Z"/>'
        "</defs>",
        f'<image width="{w}" height="{h}" xlink:href="data:image/webp;base64,{data}"/>',
        '<g class="motion">',
        aquarium(view, night),
        waves(view, night),
    ]
    if view.n >= 8:
        parts += [
            ferry(view, 1, view.front + 1.43, 22, 5, night),
            ferry(view, -1, view.front + 0.5, 27, 6, night),
        ]
    parts += [beacon(view, weeks, night), "</g></svg>"]
    return "".join(parts)
