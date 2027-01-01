"""Distant scenery, independent of the contribution grid."""
from random import Random

from .svg import circle, glow, gradient, group, loop, motion, path


def sky(night):
    rng = Random(131)
    colors = ("#0b1232", "#192e68", "#246898", "#57b8bb", "#f1aca4") if night else (
        "#59bbe4", "#93d9ec", "#ffe4bd", "#ffbb98", "#ffb39e")
    out = [gradient("sky", *colors), glow("halo", "#8cfdfa" if night else "#fff698"),
           path("M0 0H1200V370H0Z", "url(#sky)")]
    if night:
        out.append('<linearGradient id="aurora" x2="0" y2="1">'
                   '<stop stop-color="#478edd" stop-opacity="0"/>'
                   '<stop offset=".71" stop-color="#45ffd7" stop-opacity=".31"/>'
                   '<stop offset="1" stop-color="#58d8fd" stop-opacity="0"/></linearGradient>')
        for i in range(3):
            ribbon = path("M430 166Q570 -68 824 -91H1320V15Q1055 113 800 45Q602 -11 430 166", "url(#aurora)")
            out.append(group("<g>" + motion("0 0;35 -16;0 0", 20+i*4) + ribbon + "</g>", 0, i*19))
        for _ in range(136):
            x, y = rng.randrange(1200), rng.randrange(210)
            if x < 435 and y < 142:
                continue
            if rng.random() < .12:
                star = path("M0 -5L1 -1 4 0 1 1 0 5 -1 1 -4 0 -1 -1Z", "#fffde4")
                out.append(group(star+loop("opacity", ".3;1;.3", rng.randint(3, 7), -y), x, y))
            else:
                out.append(circle(x, y, rng.choice([.6, 1, 1.4]), "#c9faff", .8))
        out.append(circle(589, 91, 123, "url(#halo)", .45))
        out.append(path("M601 55A37 37 0 1 0 623 111A38 38 0 0 1 601 55", "#fffbd8"))
        out.append('<g>' + motion("0 0;-236 113;-236 113", 17, -2)
                   + loop("opacity", "0;1;0;0;0;0;0;0;0;0;0;0;0;0;0;0;0;0;0", 17, -2)
                   + path("M761 53l98 -46 -95 49Z", "#eeffff") + '</g>')
    else:
        out.extend([circle(586, 151, 225, "url(#halo)", .82), circle(586, 151, 60, "#fffde0")])
        for x, y, s in [(475, 109, 1), (487, 89, .74), (508, 99, .51), (502, 120, .48), (533, 82, .44)]:
            bird = path("M-11 -3Q-3 -3 0 1Q3 -5 12 -5Q5 -3 0 4Q-5 -2 -11 -3", "#30617b")
            out.append(group('<g>'+motion("0 0;28 -6;0 0", 16)+bird+'</g>', x, y, s))
    cloud = path("M-64 0Q-60 -5 -39 -5Q-33 -15 -20 -12C-15 -38 22 -31 22 -15Q38 -19 41 -7"
                 "Q59 -8 63 -3L87 0H34L-15 3H-75Z", "#fbf8ed")
    for x, y, s in [(45, 190, 1.4), (265, 160, .67), (498, 168, 1.2), (671, 131, .65),
                    (719, 76, .48), (1112, 87, 1.2), (1181, 58, .67)]:
        out.append(group(f'<g opacity="{.11 if night else .72}">'+motion("0 0;40 0;0 0", 50)+cloud+'</g>', x, y, s))
    return "".join(out)


def peak(night, x, y, size, far=False):
    if night:
        colors = ("#3b6e9f", "#233e77", "#254e89", "#8fdce2", "#5286be", "#3972a8")
    else:
        colors = ("#9093ae", "#546d93", "#7688ac", "#fff7dd", "#b8d1e6", "#ffd3b6")
    lit, dark, mid, ice, blue, pink = colors
    # Each ridge has its own seam between the warm western and shaded eastern faces.
    facets = [
        (lit, "M-311 205L-188 118 -167 112 -132 77 -118 82 -80 57 -72 59 -42 30 -34 29 "
              "-29 21 0 0 18 14 26 15 61 58 77 61 112 100 129 92 163 125 170 124 298 230 -311 235Z"),
        (dark, "M0 0L18 14 26 15 61 58 77 61 112 100 129 92 163 125 170 124 298 230 "
               "58 230 3 155 15 149 -13 116 5 98 -5 64 10 59 -1 29 6 29Z"),
        (mid, "M21 16L60 58 76 61 151 167 90 114 101 132 62 84 59 93 33 55 48 70Z"
              "M129 92L164 127 170 124 224 179 161 140 169 153 119 117Z"),
        (dark, "M-132 77L-116 117 -112 108 -86 143 -96 145 -42 226 -154 215 -143 160 -170 183 -144 116Z"),
        (mid, "M-81 57L-48 99 -55 102 -31 149 -69 113 -91 109 -121 83Z"),
        (pink, "M-311 205L-188 118 -167 112 -132 77 -118 82 -80 57 -72 59 -42 30 -34 29 -29 21 0 0 "
               "-27 55 -44 60 -98 125 -79 85 -119 101 -134 93 -167 136 -166 123Z"),
        (ice, "M0 0L-29 21 -34 29 -42 30 -80 68 -64 62 -97 103 -49 55 -55 68 -19 30 -41 76 "
              "-28 68 -67 125 -26 88 -43 125 -11 78 -15 99 4 65 12 61 -1 30 7 31Z"
              "M-167 112L-132 77 -115 84 -93 65 -113 92 -132 86 -158 112 -149 97Z"),
        (blue, "M0 0L18 14 26 15 61 58 77 61 111 100 79 77 84 87 58 64 53 71 34 43 40 61 24 40 "
               "21 45 12 32 17 54 3 39 -1 29 6 29Z"
               "M6 60L42 90 23 80 48 121 18 92 22 111 -6 71Z"
               "M-132 77L-112 85 -93 65 -115 98 -104 112 -129 92Z"
               "M112 100L129 92 163 125 170 124 192 145 165 131 163 136 129 109 136 124Z"),
        (ice, "M-21 114L-43 152 -30 137 -57 193 -12 126 -21 132Z"
              "M-162 124l-54 55 32 -23 -7 14 35 -39Z"),
    ]
    body = "".join(path(d, c) for c, d in facets)
    if far:
        body += path(facets[0][1], "#447aa3" if night else "#ffd9c8", .46)
    return group(body, x, y, size)


def forest(rng, ridge, floor, color, height):
    """Silhouette with a jagged conifer canopy, batched into a single path."""
    pieces = []
    for (x0, y0), (x1, y1) in zip(ridge, ridge[1:]):
        for x in range(x0, x1, 5):
            y = round(y0+(y1-y0)*(x-x0)/(x1-x0)) + rng.randint(-3, 3)
            h = rng.randint(3, height)
            pieces.append(f"{x} {y}l2 -{h} 3 {h-1}L")
    return path(f"M0 {floor}L" + "".join(pieces) + f"1200 {floor}Z", color)


def lake(night):
    rng = Random(57)
    colors = ("#588caa", "#136488", "#133f61", "#0b233e") if night else (
        "#c2f2de", "#51cbca", "#28a2b8", "#176589")
    out = [gradient("lake", *colors), path("M0 315H1200V640H0Z", "url(#lake)")]
    for _ in range(158):
        x, y = rng.randint(0, 1200), rng.randint(328, 640)
        d = f"M{x} {y}h{rng.randint(7, 60)}l-4 2h-40Z"
        out.append(path(d, rng.choice(["#e4ffec", "#105078"]), .15))
    for x in [80, 560, 1078]:
        strips = "".join(path(f"M{x+rng.randrange(-68,68)} {rng.randint(320,640)}h{rng.randrange(5,27)}l-5 2h-18Z",
                              "#fffdca", .52) for _ in range(32))
        out.append("<g>"+motion("0 0;16 0;0 0", 6)+loop("opacity", ".25;.88;.25", 5, -x)+strips+"</g>")
    return "".join(out)


def balloon(x, y, s, night):
    shade, red, gold = ("#882d54", "#e76657", "#ffde99") if night else ("#b93342", "#ff5838", "#fff9c9")
    balloon = (
        path("M-8 35L-5 51H5L8 35H6L4 49H-4L-6 35Z", "#61354a")
        + path("M-7 48H7L5 58H-5Z", "#733044") + path("M-7 48H1V57H-5Z", "#db7842")
        + path("M-8 38C-12 28 -36 13 -36 -7A36 35 0 0 1 36 -7C36 13 12 28 8 38Z", shade)
        + path("M-8 38C-12 28 -36 13 -36 -7A36 35 0 0 1 17 -38Q35 -8 3 38Z", red)
        + path("M-7 37C-20 15 -52 -35 -1 -42C-35 -39 -15 16 -4 37ZM6 37C14 17 50 -31 0 -42C34 -36 15 15 4 37Z", gold)
        + path("M-2 37Q-21 -39 0 -42Q17 -39 1 37Z", gold)
        + path("M-35 -1Q-12 25 35 -1Q32 13 8 38H-8Q-33 12 -35 -1", "#813251", .22)
        + path("M-10 34H10L8 40H-8Z", shade))
    if night:
        balloon += circle(0, 33, 42, "url(#lamp)", .87)
    return group('<g>'+motion("0 0;8 -16;0 0", 14, -x)+balloon+'</g>', x, y, s)


def scenery(night):
    rng = Random(377)
    haze, pines, trees = ("#2b5688", "#183968", "#102749") if night else ("#91b9c2", "#428c9b", "#246274")
    return "".join([
        sky(night),
        peak(night, 218, 175, .78, True), peak(night, 443, 185, .8, True),
        peak(night, 679, 167, .8, True), peak(night, 1166, 94, 1.2, True),
        peak(night, 38, 152, .95), peak(night, 793, 120, 1.08), peak(night, 960, 37, 1.39),
        gradient("mist", "#244b81" if night else "#ffdcbf", haze),
        '<linearGradient id="fade" x2="0" y2="1"><stop stop-color="white" stop-opacity="0"/>'
        '<stop offset="1" stop-color="white" stop-opacity=".65"/></linearGradient>',
        '<mask id="haze"><path fill="url(#fade)" d="M0 117H1200V305H0Z"/></mask>',
        '<path mask="url(#haze)" d="M0 117H1200V305H0Z" fill="url(#mist)"/>',
        forest(rng, [(0,217),(181,256),(343,232),(559,293),(767,246),(932,257),(1200,158)], 325, haze, 10),
        forest(rng, [(0,241),(110,264),(266,253),(572,306),(833,266),(890,279),(1200,208)], 325, pines, 15),
        forest(rng, [(0,272),(113,289),(298,276),(604,325),(779,310),(1015,268),(1200,253)], 328, trees, 22),
        lake(night),
        balloon(1101, 147, .87, night), balloon(697, 95, .44, night),
    ])
