"""Small SVG primitives. Shared symbols keep the cost per calendar cell low."""


def path(d, color, opacity=1):
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<path fill="{color}" d="{d}"{alpha}/>'


def circle(x, y, r, color, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity="{opacity}"/>'


def group(body, x=0, y=0, scale=1):
    return f'<g transform="translate({x:g} {y:g}) scale({scale:g})">{body}</g>'


def use(symbol, x, y, scale=1):
    return group(f'<use xlink:href="#{symbol}"/>', x, y, scale)


def motion(values, duration, offset=0):
    return (f'<animateTransform attributeName="transform" type="translate" values="{values}" '
            f'dur="{duration}s" begin="{offset}s" repeatCount="indefinite"/>')


def loop(attribute, values, duration, offset=0):
    return (f'<animate attributeName="{attribute}" values="{values}" dur="{duration}s" '
            f'begin="{offset}s" repeatCount="indefinite"/>')


def gradient(name, *colors):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" x2="0" y2="1">{stops}</linearGradient>'


def glow(name, color):
    return (f'<radialGradient id="{name}"><stop stop-color="{color}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
