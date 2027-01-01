"""Stone viaduct, moving rolling stock and foreground pines."""
from random import Random

from .svg import circle, group, loop, motion, path, use


def arch(night, rng):
    stone, accent, deep, dark, coping = (
        ("#27375a", "#35486a", "#141e38", "#0a142c", "#607595") if night else
        ("#aa7661", "#ca9370", "#72494b", "#473846", "#ffce8e"))
    out = [path("M-14 0H112V106H88V57A39 39 0 0 0 10 57V106H-14Z", dark),
           path("M0 0H112V106H96V59A40 40 0 0 0 16 59V106H0Z", stone),
           path("M6 106V55A50 50 0 0 1 106 55V106H96V59A40 40 0 0 0 16 59V106Z", accent),
           path("M0 0H112V8H0ZM0 26H17L6 53V103H0Z", deep, .65)]
    for a in range(-90, 91, 15):
        wedge = path("M-5 -50H5L4 -41H-4Z", rng.choice([stone, deep, accent]), .5)
        out.append(f'<g transform="translate(56 57) rotate({a})">{wedge}</g>')
    out.extend([path("M48 9H64L61 24H51Z", coping),
                path("M-5 55H20V59H-5ZM-5 95H20V105H-5Z", dark),
                path("M-5 54H20V56H-5ZM-5 93H20V97H-5Z", coping),
                path("M-5 97H20V106H-5Z", deep),
                path("M-13 106H22L28 121 12 124 21 130 -9 129 1 123 -15 120Z"
                     "M-9 133H22L9 136H-14ZM-12 141H9L1 143Z", dark, .37),
                path("M-24 107l19 -2 36 1 -19 2ZM-9 113h24l-6 2h-20ZM-20 129h24l-7 1h-18Z", "#b4faff", .63)])
    for _ in range(11):
        x, y = rng.randint(-2, 9), rng.randint(19, 88)
        if y < 47:
            x += rng.randint(2, 7)
        out.append(path(f"M{x} {y}h7v3h-7Z", rng.choice([deep, coping]), .38))
    return "".join(out)


def carriage(night):
    glass = "#ffe596" if night else "#355164"
    coach = [
        path("M0 -10H106V-5H0Z", "#232335"),
        path("M3 -33H102V-8H3Z", "#af252c"),
        path("M3 -33H102V-16H3Z", "#812d3d" if night else "#fff5c9"),
        path("M3 -13H102V-12H3Z", "#ffc35c"),
        path("M0 -31L3 -37H98L104 -31Z", "#334058"),
        path("M5 -37L10 -40H96L99 -37Z", "#8599a6"),
        path("M5 -31H10V-8H5ZM95 -31H100V-8H95Z", "#6a2335"),
    ]
    for i in range(7):
        x = 14+11*i
        coach.append(path(f"M{x} -28h8v9h-8Z", glass))
        coach.append(path(f"M{x} -28h4l-3 8h-1Z", "#fffde8", .45))
        if night:
            coach.append(circle(x+4, -23, 12, "url(#lamp)", .48))
    for x in (13, 23, 82, 92):
        coach.extend([circle(x, -5, 5, "#1a2034"), circle(x, -5, 2, "#808090")])
    return "".join(coach)


def engine(night):
    red = "#d63327"
    out = [
        path("M-6 -10H104L111 -2H97L91 -7H-6Z", "#211f32"),
        path("M0 -34H36V-10H0Z", red),
        path("M-4 -34L0 -41H35L39 -34Z", "#252435"),
        path("M0 -41L5 -44H31L35 -41Z", "#758397"),
        path("M5 -30H16V-18H5ZM21 -30H30V-18H21Z", "#ffe69e" if night else "#294651"),
        path("M36 -30H85Q104 -29 99 -11H36Z", "#252e40"),
        path("M37 -30H86L93 -27H37Z", "#687086"),
        path("M80 -27V-40L74 -45V-51H96V-45L90 -40V-27Z", "#272436"),
        path("M73 -51H97V-48H73ZM78 -42H92V-39H78Z", "#d93829"),
        path("M48 -30Q49 -44 59 -37L61 -30ZM65 -30V-35H73V-30Z", "#efa433"),
        path("M44 -30H47V-10H44ZM66 -30H69V-10H66ZM86 -30H89V-10H86Z", "#ffb340"),
        path("M-2 -14H102V-9H-2ZM99 -9L114 -1H102Z", red),
        path("M0 -15H101V-13H0Z", "#ffd05d"),
        circle(97, -21, 6, "#ecaa49"), circle(98, -21, 4, "#fffce6"),
    ]
    for x in (11, 28, 49, 68, 88):
        out.extend([circle(x, -9, 9, "#211f32"), circle(x, -9, 6.5, red), circle(x, -9, 3, "#3c3141")])
    out.append("<g>"+motion("0 0;2 -2;0 -4;-2 -2;0 0", .8)+path("M9 -6H89V-4H9Z", "#eedba9")+"</g>")
    if night:
        out.append(path("M103 -23L188 -39V-2L103 -18Z", "#fff1aa", .16))
        out.append(circle(102, -20, 41, "url(#lamp)", .92))
    for i in range(10):
        offset = -i * .28
        out.append(f'<g opacity="0">'+motion("84 -55;3 -95;-100 -109", 2.8, offset)
                   + loop("opacity", ".88;.52;0", 2.8, offset)
                   + f'<circle r="4" fill="{"#8cb7d0" if night else "#fff7e2"}">'
                   + loop("r", "4;16;22", 2.8, offset) + '</circle></g>')
    return "".join(out)


def render(night):
    rng = Random(78)
    stone = "#4e6482" if night else "#edb779"
    rail = "#242036"
    platform = [group(arch(night, rng), x, 0) for x in range(-3, 1200, 112)]
    platform.extend([
        path("M0 -10H1200V2H0Z", rail), path("M0 -4H1200V1H0Z", stone),
        path("M0 -9H1200V-7H0Z", "#7e6563"),
        path("".join(f"M{x} -10h4l-4 5h-4Z" for x in range(0, 1210, 12)), rail),
        path("M0 -12H1200V-10H0Z", "#d3d6c6"),
    ])
    for x in range(105, 1200, 224):
        post = path("M-2 0V-61H2V0ZM-6 -61L0 -70 6 -61Z", rail)
        post += path("M-5 -61H5L3 -50H-3Z", "#ffec95" if night else "#fff7de")
        if night:
            post += circle(0, -55, 29, "url(#lamp)", .8)
        platform.append(group(post, x, -10))
    # The train starts on the bridge even in a viewer without animation support.
    train = '<defs><g id="coach">' + carriage(night) + '</g></defs>'
    train += "".join(use("coach", -106*i, 0) for i in range(1, 4)) + engine(night)
    platform.append(group("<g>"+motion("-820 0;920 0", 24, -12)+train+"</g>", 650, -12))
    platform.append(path("M0 -13H1200V-11H0Z", rail))
    out = ['<g transform="matrix(1 .071 0 1 0 461)">',"".join(platform), '</g>']
    for side in (0, 1200):
        for i in range(15):
            x = rng.randint(0, 175)
            scale = round((180-x)/45+rng.random()*2, 2)
            out.append(use(rng.choice(["fir", "spruce"]), abs(side-x), rng.randint(659, 692), scale))
    return "".join(out)
