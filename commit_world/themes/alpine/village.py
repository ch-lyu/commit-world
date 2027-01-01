"""Timber chalets, a clock tower and the trees used on the calendar."""
from .svg import circle, path


def fir(colors, snow=False):
    light, leaf, shadow = colors
    trunk = path("M-1.5 0V-14H1.5V0Z", "#542e35")
    layers = []
    for i, width in enumerate((11, 9, 6)):
        y = -25 - i * 7
        layer = (
            path("M0 0L11 20 4 18 5 21 -4 21 -3 18 -11 20Z", shadow)
            + path("M0 0L-11 20 -3 18 -4 21 1 21Z", leaf)
            + path("M0 1L-11 20 -6 18 -2 12 -4 13Z", light))
        if snow:
            layer += path("M0 -1L8 14 3 12 2 16 -4 13 -8 15Z", "#abcfe3")
            layer += path("M0 -1L-8 15 -4 13 1 15Z", "#fffced")
        layers.append(f'<g transform="translate(0 {y}) scale({width/11:.2f} .91)">{layer}</g>')
    return trunk + "".join(layers)


def maple(colors):
    light, leaf, shadow = colors
    return (path("M-1 0V-11L-8 -20 -1 -14 1 -25 2 -15 7 -18 1 -11V0Z", "#713731")
            + path("M-11 -13L-14 -21 -7 -27 -6 -32 3 -35 9 -30 10 -24 15 -20 13 -14 4 -11 -3 -14Z", shadow)
            + path("M-11 -13L-14 -21 -7 -27 -6 -32 3 -35 9 -30 6 -23 10 -20 3 -14 -2 -17Z", leaf)
            + path("M-14 -21L-7 -27 -6 -32 3 -35 5 -31 -1 -23 -5 -25 -6 -20 -11 -18Z", light)
            + path("M-14 -20l6 -3 -4 7ZM-6 -29l5 2 -6 3ZM4 -30l6 6 -7 2Z", shadow, .4))


def cottage(night, tall=False):
    wood, wall, roof, tiles, white, glass = (
        ("#281e3d", "#405389", "#903451", "#d0545c", "#7c94bc", "#ffcb69") if night else
        ("#753636", "#ffe1aa", "#c83527", "#ff6336", "#fff9df", "#315368"))
    lower = (path("M-13 -18L6 -15V1L-13 -2Z", wood)
             + path("M6 -15L14 -23V-7L6 1Z", "#2c2941" if night else "#994638")
             + path("M-9 -2V-11L-4 -10V-1M0 -9V-5L4 -4V-8Z", glass)
             + path("M8 -11L11 -14V-9L8 -6Z", glass)) if tall else ""
    body = (path("M-13 -17L6 -14V1L-13 -2Z", wall)
            + path("M6 1V-14L10 -28 14 -22V-7Z", wood)
            + path("M-13 -15L6 -12V-9L-13 -12ZM-13 -4L6 -1V1L-13 -2Z", wood)
            + path("M-11 -11V-5L-7 -4V-10ZM-4 -10V-4L0 -3V-9ZM2 -9V-3L5 -2V-8Z", glass)
            + path("M8 -14L10 -16V-11L8 -9ZM11 -17L13 -19V-14L11 -12Z", glass)
            + path("M-16 -16L-8 -32 12 -29 17 -21 14 -19 11 -25 7 -12 -16 -15Z", roof)
            + path("M-16 -16L-8 -32 12 -29 6 -13Z", tiles)
            + path("M-8 -32L12 -29 13 -27 -9 -30ZM-16 -16L6 -13 6 -11 -16 -14Z", white)
            + path("M-5 -25V-35L-1 -34V-26ZM-3 -14L-1 -14V0L-3 0Z", wood)
            + path("M-6 -36L0 -35V-33L-6 -34Z", white))
    light = circle(0, -8, 24, "url(#lamp)", .54) if night else ""
    return lower + f'<g transform="translate(0 {-13 if tall else 0})">{body}{light}</g>'


def tower(night):
    lit, dark, roof, trim = ("#859ed7", "#404b86", "#be4c55", "#ffe295") if night else (
        "#ffefca", "#d08856", "#ea452d", "#fffceb")
    return (
        path("M-10 -49L4 -47V3L-10 1Z", lit) + path("M4 -47L11 -54V-4L4 3Z", dark)
        + path("M-12 -50L5 -48V-45L-12 -47ZM-12 -30L5 -28V-25L-12 -27Z", "#663644")
        + path("M-9 -23H-5V-9H-9ZM-2 -23H2V-9H-2ZM6 -23L9 -26V-12L6 -9Z", "#4e3542")
        + path("M-8 -21H-6V-11H-8ZM-1 -21H1V-11H-1Z", trim)
        + circle(-3, -37, 6.6, "#75363b") + circle(-3, -37, 5.2, trim)
        + path("M-4 -41H-3V-37L0 -36V-35L-4 -36Z", "#542541")
        + path("M-14 -50L1 -84 14 -55 5 -46Z", "#882646") + path("M-14 -50L1 -84 5 -46Z", roof)
        + path("M-14 -50L1 -84 -8 -52 5 -46Z", "#ffad54")
        + path("M0 -81H2V-97H0Z", "#53313e") + path("M1 -97L21 -92 1 -88Z", "#ff4338")
        + circle(1, -84, 2.2, "#ffcd52") + (circle(-3, -34, 34, "url(#lamp)", .62) if night else ""))


def symbols(night):
    pine = ("#72b7b8", "#386988", "#193661") if night else ("#94c658", "#2e8b60", "#14534c")
    spruce = ("#5b97b6", "#23517c", "#132941") if night else ("#55b498", "#1e735e", "#123f49")
    gold = ("#ffb251", "#d25838", "#902d52") if night else ("#ffe353", "#ff9d16", "#e34815")
    rust = ("#eb7472", "#b03758", "#61264a") if night else ("#ffb735", "#f05224", "#b73220")
    blossom = ("#fbd0e4", "#dc84ba", "#844f85") if night else ("#fff6df", "#ffb4bd", "#e97382")
    trees = dict(fir=fir(pine), snow=fir(spruce, True), spruce=fir(spruce),
                 maple=maple(rust), gold=maple(gold), blossom=maple(blossom), lime=maple(pine))
    assets = dict(trees, house=cottage(night), lodge=cottage(night, True), clock=tower(night))
    assets["flowers"] = (path("M0 0l-3 -5 3 2 1 -4 1 5 4 -1Z", "#35855e")
                         + circle(-3, -5, 1.6, "#fffbe2") + circle(3, -4, 1.7, "#ffc133"))
    assets["grass"] = path("M-4 0l-1 -4 3 3 2 -5 1 4 4 -1 -2 3Z", "#254e49", .38)
    assets["rock"] = (path("M-6 -1L-3 -5 3 -6 6 -2 3 1Z", "#668197")
                      + path("M-6 -1L-3 -5 3 -6 0 -1Z", "#deeff2"))
    return '<defs>' + "".join(f'<g id="{key}">{val}</g>' for key, val in assets.items()) + '</defs>'
