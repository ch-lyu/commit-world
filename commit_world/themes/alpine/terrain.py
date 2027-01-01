"""Oblique projection of a calendar onto four rocky terraces above a lake."""
from datetime import date
from random import Random

from ...data import leveler
from ...engine import mix, ramp
from .svg import circle, group, loop, motion, path, use

# Week, weekday and ravine widths in projected space.
DX, DY, ROW, GAP = 18, 2.1, 16, 29
LAND = ("#f1f9f7", "#effaff", "#cee4bd", "#a9d95f", "#a2d94d", "#72c651", "#61be50",
        "#8fcd46", "#c8ce38", "#f3b640", "#e79338", "#f3f0cf", "#f1f9f7")


def season(day, south):
    month = date.fromisoformat(day).month
    return ((month-1 + 6*south) % 12 + (int(day[-2:])-1) / 31) / 12


def tree_kind(t, rng):
    if t < .14 or t > .9:
        return "snow"
    if .18 < t < .31 and rng.random() < .62:
        return "blossom"
    if .68 < t < .89 and rng.random() < .88:
        return rng.choice(["gold", "maple"])
    return rng.choice(["spruce", "fir", "lime", "fir"])


def cliff(rng, night, height, grass):
    colors = ("#273451", "#21304d", "#1a2342", "#141c37") if night else (
        "#bc7e56", "#946051", "#684952", "#433848")
    lip, stone, shade, dark = colors
    h = height
    a, b, c = rng.randint(3, 17), rng.randint(8, 19), rng.randint(2, 15)
    kink = rng.randint(19, 51)
    wall = path(f"M-18 {h}l18 -5 21 4 32 8 -56 1Z", "#092542", .32)
    wall += path(f"M0 0L19 2V{h}L{b} {h+4} 0 {h}Z", stone)
    wall += path(f"M0 0L{a} {kink} {b} {h+4} 0 {h}Z", rng.choice((lip, stone, shade)))
    wall += path(f"M{c} 0L19 2 19 {h} {b} {h+4} {a} {kink}Z", rng.choice((stone, shade, dark)))
    wall += path(f"M1 {kink}L{b} {h-8} {b} {h+4} 1 {h}Z", shade, .65)
    wall += path(f"M0 3L18 5V19L12 15 {a} 20 0 12Z", dark, .7)
    wall += path(f"M0 0L19 2V8L{a} 6 {c} 11 0 7Z", mix(grass, dark, .42))
    wall += path(f"M-9 {h+4}l14 -2 19 3 -8 2Z", "#95fbf6", .53)
    if rng.random() < .45:
        wall += group(path("M-10 0L-5 -10 4 -14 11 -4 14 0 2 3Z", dark)
                      + path("M-10 0L-5 -10 4 -14 0 -5Z", lip)
                      + path("M-10 0L0 -5 2 3Z", stone), a, h)
    return wall


def falls(x, y, night):
    water, light = ("#287fb3", "#90faff") if night else ("#37cdda", "#fffadf")
    stream = [path("M0 0H29L-62 112H-91Z", water),
              path("M3 0L-86 112H-82L6 0ZM25 0L-66 112H-73Z", light, .65)]
    for i in range(7):
        stream.append(path(f"M{-13*i} {16*i}l5 -3 11 1 -3 3Z", light, .65))
    curtain = [path("M-91 112H-62L-58 198H-96Z", water),
               path("M-90 112H-76L-85 196H-93ZM-68 112H-63L-60 194Z", light, .45)]
    for i in range(6):
        drop = path(f"M{-90+i*5} 112h2l1 31h-3Z", light)
        curtain.append("<g>"+motion("0 0;0 54", 1.2, -i*.5)+loop("opacity", "0;1;0", 1.2, -i*.5)+drop+"</g>")
    foam = "".join(circle(-103+i*8, 195-(i%3)*2, 7+i%3, light, .8) for i in range(7))
    curtain.append("<g>"+motion("0 0;2 -3;0 0", 2)+foam+"</g>")
    curtain.append(path("M-120 200l25 -3 51 3 -22 3Z", light, .72))
    return group("".join(stream+curtain), x, y)


def lot(d, t, level, record, night, rng):
    _, count, day = d
    color = mix(ramp(LAND, t), rng.choice(["#30477a", "#fff9af"]), rng.uniform(.01, .13))
    if night:
        color = mix(color, "#102458", .65)
    top = path("M0 0L18.6 2.1 5.4 18.7 -13.5 16Z", color)
    top += path("M0 0L18 2 0 1 -13 16Z", "#fffce5", .32)
    shadow = path("M-9 10L5 4 19 11 9 16 -5 14Z", "#08274b", .32)
    if record:
        item = shadow + use("clock", 2, 11)
    elif level:
        if level <= 2:
            kind = tree_kind(t, rng)
            scale = .68 if level == 1 else 1.02
        else:
            kind, scale = ("house", .85) if level == 3 else ("lodge", 1.02)
        item = shadow + use(kind, 2, 12, scale)
        if night and level < 3:
            item += circle(-3, -1, 10, "url(#lamp)", .5) + circle(-3, -1, 1.5, "#ffed8a")
    else:
        detail = rng.random()
        kind = "rock" if t < .15 or t > .89 else ("grass" if detail < .45 else "flowers")
        item = use(kind, 2, 10, rng.choice([.7, .9])) if detail < .66 else ""
    return (f'<g data-kind="day" data-date="{day}" data-count="{count}">'
            f'<title>{day} · {count:,}</title>{top}{item}</g>')


def render(weeks, south, night):
    rng = Random(457)
    rocks = Random(99)
    days = [d for week in weeks for d in week]
    level = leveler([d[1] for d in days])
    best = max(days, key=lambda day: day[1])
    n = len(weeks)
    gaps = sorted({n*i//4 for i in (1, 2, 3)}) if n >= 8 else []
    x0 = (1200 - DX*n - GAP*len(gaps) + 91) / 2
    y0 = 226 + (53-n) * DY/2
    back, rock, water, lots = [], [], [], []
    for w, week in enumerate(weeks):
        x = x0 + w*DX + GAP*sum(w >= i for i in gaps)
        y = y0 + w*DY
        if w in gaps:
            water.append(falls(x-GAP, y, night))
        if w == 0 or w in gaps:
            # Exposed western wall of each island.
            wall = path("M0 0L-91 112V180L0 80Z", "#202545" if night else "#815353")
            wall += path("M0 0L-91 112V140L0 48Z", "#171b37" if night else "#563b43")
            rock.append(group(wall, x, y))
        if w == n-1:
            side = path("M18 2L-73 114V188L18 75Z", "#131b36" if night else "#553d47")
            for i in range(7):
                side += group(path("M18 2L5 18V93L14 72Z", "#293957" if night else "#885754"),
                              -13*i, 16*i)
            rock.append(group(side, x, y))
        # A neutral bank supports the trees behind Sunday and fills partial weeks.
        bank = "#324765" if night else "#91b992"
        back.append(group(path("M-2 1L5 -6 25 -4 16 5Z", bank), x, y))
        for row in sorted(set(range(7)) - {day[0] for day in week}):
            back.append(group(path("M0 0L19 2 5 19 -14 16Z", bank), x-13*row, y+ROW*row))
        if rng.random() < .76:
            kind = tree_kind(season(week[0][2], south), rng)
            back.append(use(kind, x+12, y+3, rng.choice([1, 1.25, 1.6, 1.9])))
        grass = ramp(LAND, season(week[-1][2], south))
        if night:
            grass = mix(grass, "#142658", .61)
        rock.append(group(cliff(rocks, night, rocks.randint(68, 77), grass), x-91, y+112))
        for day in week:
            row, count, stamp = day
            body = lot(day, season(stamp, south), level(count), day == best and count, night, Random(stamp))
            lots.append((row, w, group(body, x-13*row, y+ROW*row)))
    return "".join(back + rock + water + [s for _, _, s in sorted(lots)])
