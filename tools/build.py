"""Draws the chronicle version of the README artwork: an inked map with the HUD of Cannon Castle Crusher.

Run: uv run --with fonttools tools/build.py
Lettering becomes paths and motion is CSS inside the SVG, as GitHub shows SVGs as plain images.
"""
import base64
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
GOTH = instantiateVariableFont(TTFont(HERE / "fonts/GrenzeGotisch.ttf"), {"wght": 700})
CAPS = TTFont(HERE / "fonts/alegreya-sc-latin-700-normal.woff")
BOOK = TTFont(HERE / "fonts/alegreya-latin-500-normal.woff")

# the palette of the game's interface (its src/theme.css), and washes for the map
INK, SOFT = "#2b1d10", "#6a5236"
PAPER, PAPER_HI, PAPER_LO = "#eadcb9", "#f6edd4", "#d3bc8c"
BLOOD, BLOOD_HI, BLOOD_DEEP = "#8c1d14", "#b3301f", "#5a110b"
GOLD, GOLD_DEEP, LAPIS = "#e2b85a", "#a8742a", "#27457f"
LEATHER, LEATHER_DEEP, LIGHT = "#3b291a", "#21160d", "#f4e8cc"
STONE, STONE_D = "#d5c8a6", "#a89672"
BRICK, BRICK_D = "#b9785a", "#8a4c36"
TILE, TILE_D = "#a65a3e", "#7b3b29"
WOOD, WOOD_D = "#9a7146", "#694726"
MEADOW, MOSS, FOREST, FOREST_D = "#b9b27a", "#98995f", "#75804c", "#4d5a35"
WATER, WATER_D = "#9db0a4", "#6f8f8d"

R = random.Random(1403)
n1 = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


# ---------- lettering ----------
def names_of(s, font):
    cmap = font.getBestCmap()
    out = [cmap[ord(c)] for c in s]
    # the default blackletter L reads as a Polish Ł
    return ["L.ss01" if font is GOTH and g == "L" else g for g in out]


def width_of(s, size, font):
    return sum(font["hmtx"][g][0] for g in names_of(s, font)) * size / font["head"].unitsPerEm


def text(s, x, y, size, fill, font=BOOK, anchor="start", extra=""):
    glyphs, k = font.getGlyphSet(), size / font["head"].unitsPerEm
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width_of(s, size, font)
    pen = SVGPathPen(glyphs, ntos=n1)
    for g in names_of(s, font):
        glyphs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += font["hmtx"][g][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'


# ---------- pen and wash ----------
def poly(pts, fill, extra=""):
    return f'<path d="M{"L".join(f"{n1(a)} {n1(b)}" for a, b in pts)}Z" fill="{fill}" {extra}/>'


def line(pts, w=1.1, col=INK, op=1, shake=.45):
    """A pen stroke: the hand is never quite steady."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        k = max(1, round(math.hypot(x1 - x0, y1 - y0) / 13))
        out += [(x0 + (x1 - x0) * i / k + R.uniform(-shake, shake), y0 + (y1 - y0) * i / k + R.uniform(-shake, shake)) for i in range(k)]
    out.append(pts[-1])
    o = f' opacity="{op}"' if op != 1 else ""
    return f'<path d="M{"L".join(f"{n1(a)} {n1(b)}" for a, b in out)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{o}/>'


def shape(pts, fill, w=1.2, col=INK):
    return poly(pts, fill) + line(pts + [pts[0]], w, col)


def hatch(pts, angle, gap, w=.7, col=INK, op=.6, skip=.06):
    """Parallel strokes inside a polygon, as an engraver shades it."""
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    rot = [(x * c + y * s, -x * s + y * c) for x, y in pts]
    d, y = [], min(p[1] for p in rot) + gap * .6
    while y < max(p[1] for p in rot):
        xs = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(rot, rot[1:] + rot[:1]) if (y0 > y) != (y1 > y))
        for u, v in zip(xs[::2], xs[1::2]):
            if v - u > 1.5 and R.random() > skip:
                u, v = u + R.uniform(0, (v - u) * .08), v - R.uniform(0, (v - u) * .16)
                d.append(f"M{n1(u*c-y*s)} {n1(u*s+y*c)}L{n1(v*c-y*s)} {n1(v*s+y*c)}")
        y += gap * R.uniform(.85, 1.15)
    return f'<path d="{"".join(d)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'


def curve(pts, n=14):
    """Catmull-Rom through the points."""
    p = [pts[0]] + pts + [pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]


def courses(x, y, w, h, op=.45, dens=.02):
    d = "".join(f"M{n1(R.uniform(x+2, x+w-8))} {n1(R.uniform(y+4, y+h-2))}h{n1(R.uniform(3, 7))}" for _ in range(int(w * h * dens)))
    return f'<path d="{d}" stroke="{INK}" stroke-width=".7" opacity="{op}" fill="none"/>'


# ---------- masonry, seen a little from above, lit from the left ----------
def merlons(x0, y0, x1, y1, n, h, fill):
    out, step = "", 1 / (2 * n - 1)
    for i in range(n):
        a, b = i * 2 * step, (i * 2 + 1) * step
        p = lambda t, e: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - e)
        out += shape([p(a, 0), p(a, h), p(b, h), p(b, 0)], fill, .9)
    return out


def slit(x, y, h=8, lit=None):
    lit is not None and lit.append((x, y, h))
    return f'<path d="M{n1(x-1.9)} {n1(y)}v{-h+2}q1.9 -3 3.8 0v{h-2}z" fill="{INK}"/>'


def keep(x, y, w, d, h, c, cd, lit=None, roof=0, n=4, wins=2):
    """Square tower: lit front, shaded side."""
    u = d * .34
    front, side = [(x, y), (x + w, y), (x + w, y - h), (x, y - h)], [(x + w, y), (x + w + d, y - u), (x + w + d, y - h - u), (x + w, y - h)]
    out = shape(front, c) + shape(side, cd) + hatch(side, 72, 3.4) + courses(x, y - h, w, h)
    if roof:
        ax, ay = x + w * .5 + d * .5, y - h - roof
        e = 4
        out += shape([(x - e, y - h + 2), (x + w + 1, y - h + 3), (ax, ay)], TILE)
        r = [(x + w + 1, y - h + 3), (x + w + d + e, y - h - u + 1), (ax, ay)]
        out += shape(r, TILE_D) + hatch(r, 62, 3.2) + hatch([(x - e, y - h + 2), (x + w + 1, y - h + 3), (ax, ay)], 100, 6, op=.35)
    else:
        out += merlons(x + d, y - h - u, x + w + d, y - h - u, n, 6, cd)
        out += poly([(x, y - h), (x + w, y - h), (x + w + d, y - h - u), (x + d, y - h - u)], "#8d7c5b")
        out += merlons(x + w, y - h, x + w + d, y - h - u, max(2, n - 1), 7, cd) + merlons(x, y - h, x + w, y - h, n, 7, c)
    for i in range(wins):
        out += slit(x + w * .5, y - h + 20 + i * 24, 9, lit)
    return out


def drum(x, y, w, h, c, cd, lit=None, roof=0, wins=2):
    """Round tower; (x, y) is the middle of its foot."""
    l, e = x - w / 2, w * .14
    arc = lambda yy, a0=180, a1=0: [(x + w / 2 * math.cos(math.radians(a)), yy + e * math.sin(math.radians(a))) for a in range(a0, a1 - 1, -20)]
    body = [(l, y - h)] + arc(y) + [(x + w / 2, y - h)]
    out = shape(body, c)
    sh = [(x + w * .14, y - h), (x + w * .14, y + e * .95), (x + w * .34, y + e * .7), (x + w / 2, y), (x + w / 2, y - h)]
    out += poly(sh, cd) + hatch(sh, 0, 3.2, op=.6) + courses(l, y - h, w * .6, h)
    if roof:
        L, Rr, top = (l - 5, y - h + 2), (x + w / 2 + 5, y - h + 2), (x, y - h - roof)
        rim = [(L[0] + (Rr[0] - L[0]) * i / 8, y - h + 2 + e * 1.1 * math.sin(math.pi * i / 8)) for i in range(9)]
        out += shape([top] + rim, TILE)
        r = [top, (x + w * .16, y - h + 2 + e), Rr]
        out += poly(r, TILE_D) + hatch(r, 74, 2.8) + line([top] + rim + [top], 1.2)
        out += "".join(line([(x, y - h - roof * .9), (x - w * f, y - h + 3 + e * .8)], .6, op=.5) for f in (.36, .2, .04))
    else:
        out += shape([(l - 3, y - h - 8)] + [(a, b + 1) for a, b in arc(y - h)] + [(x + w / 2 + 3, y - h - 8)], c)
        out += poly([(x + w * .18, y - h - 8), (x + w * .18, y - h + e), (x + w / 2, y - h), (x + w / 2 + 3, y - h - 8)], cd)
        out += merlons(l - 3, y - h - 7, x + w / 2 + 3, y - h - 7, 4, 8, c)
    for i in range(wins):
        out += slit(x - w * .1, y - h + 20 + i * 25, 9, lit)
    return out


def wall(x0, y0, x1, y1, h, c, n):
    p = [(x0, y0), (x1, y1), (x1, y1 - h), (x0, y0 - h)]
    out = shape(p, c)
    if y1 != y0:
        out += hatch(p, 80, 5, op=.35)
    return out + courses(min(x0, x1), min(y0, y1) - h + 4, abs(x1 - x0), h - 6, .4) + merlons(x0, y0 - h, x1, y1 - h, n, 6, c)


def house(x, y, w, d, h, r, c=STONE, roof=TILE, lit=None, frame=False):
    u = d * .3
    front = [(x, y), (x + w, y), (x + w, y - h), (x + w / 2, y - h - r), (x, y - h)]
    side = [(x + w, y), (x + w + d, y - u), (x + w + d, y - h - u), (x + w, y - h)]
    top = [(x + w + 2, y - h + 2), (x + w + d + 2, y - h - u + 2), (x + w / 2 + d, y - h - r - u), (x + w / 2, y - h - r)]
    out = shape(front, c, 1) + shape(side, STONE_D, 1) + hatch(side, 74, 3, op=.5) + shape(top, roof, 1.1)
    a = math.degrees(math.atan2(h + r - h, -w / 2))
    out += hatch(top, a + 180 if a < 0 else -a + 180, 3.4, op=.42)
    if frame:
        out += line([(x, y - h), (x + w, y - h)], 1) + line([(x + w / 2, y), (x + w / 2, y - h - r)], .9) + line([(x, y), (x + w / 2, y - h)], .8)
    lit is not None and lit.append((x + w * .3, y - h * .3, 6))
    return out + f'<path d="M{n1(x+w*.24)} {n1(y-h*.3)}v-5h4v5z" fill="{INK}"/>'


# ---------- land ----------
def oak(x, y, s):
    k = [(x + s * 9 * (1 + .16 * math.sin(a * 5 + x)) * math.cos(a), y - s * 12 + s * 8 * (1 + .16 * math.cos(a * 4 + y)) * math.sin(a)) for a in [i * math.pi / 9 for i in range(18)]]
    sh = [p for p in k if p[0] > x + s * 1.5]
    return line([(x, y), (x, y - s * 5)], 1.6 * s) + shape(k, FOREST, .9) + (poly(sh, FOREST_D, 'opacity=".75"') + hatch(sh, 62, 2.4, .6) if len(sh) > 2 else "")


def spruce(x, y, s):
    l, r = [(x, y - 30 * s)], []
    for i in range(1, 5):
        l += [(x - i * 2.3 * s, y - (30 - i * 6.4) * s), (x - (i * 2.3 - 1.4) * s, y - (30 - i * 6.4) * s)]
        r += [(x + i * 2.3 * s, y - (30 - i * 6.4) * s), (x + (i * 2.3 - 1.4) * s, y - (30 - i * 6.4) * s)]
    half = [(x, y - 30 * s)] + r + [(x, y - 4 * s)]
    return line([(x, y), (x, y - 5 * s)], 1.4 * s) + shape(l + [(x, y - 4 * s)] + r[::-1], FOREST, .8) + poly(half, FOREST_D) + hatch(half, 20, 2.6, .6, op=.5)


def wood(x0, x1, y0, y1, n, kind, s=1, avoid=None):
    pts = sorted(((R.uniform(x0, x1), R.uniform(y0, y1)) for _ in range(n)), key=lambda p: p[1])
    return "".join(kind(x, y, s * R.uniform(.85, 1.2)) for x, y in pts if not (avoid and avoid(x, y)))


def crag(x, y, w, h):
    """A mountain drawn as on old maps: one lit flank, one in hatching."""
    top = (x, y - h)
    left = curve([(x - w, y), (x - w * .62, y - h * .34), (x - w * .36, y - h * .56), (x - w * .16, y - h * .86), top], 5)
    right = curve([top, (x + w * .18, y - h * .74), (x + w * .42, y - h * .5), (x + w * .66, y - h * .22), (x + w, y)], 5)
    ridge = curve([top, (x + w * .02, y - h * .7), (x - w * .1, y - h * .44), (x + w * .04, y - h * .2), (x - w * .04, y)], 5)
    dark = ridge + right[::-1]
    return poly(left + right, "#c9bd98") + poly(dark, "#a3967a") + hatch(dark, 58, 4.2, .8, op=.62) + line(left + right[1:], 1.4) + line(ridge[:14], .8, op=.7) + "".join(line([(x - w * f, y - h * g), (x - w * (f - .07), y - h * (g - .2))], .7, op=.45) for f, g in ((.24, .62), (.36, .46), (.5, .34)))


def field(pts, rows, c):
    a, b, d, e = pts
    out = shape([a, b, d, e], c, .8, SOFT)
    m = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    return out + "".join(line([m(a, e, i / rows), m(b, d, i / rows)], .7, SOFT, .7) for i in range(1, rows))


def soldier(x, y, s, sealed=False):
    """A man-at-arms: kettle hat, gambeson, spear, shield."""
    p = lambda a, b: (x + a * s, y + b * s)
    out = f'<ellipse cx="{n1(x+3*s)}" cy="{n1(y)}" rx="{n1(9*s)}" ry="{n1(2*s)}" fill="{INK}" opacity=".3"/>'
    out += line([p(9, 1), p(9, -48)], 1.3) + poly([p(7.6, -47), p(9, -55), p(10.4, -47)], INK)
    out += shape([p(-4, 0), p(-3.4, -15), p(3.6, -15), p(4.6, 0), p(1.6, 0), p(0, -11), p(-1.4, 0)], "#6b5a45", .9)
    out += shape([p(-5.4, -13), p(-5, -27), p(-2, -30), p(3, -30), p(5.6, -27), p(6, -13)], "#b59f78", 1)
    out += hatch([p(1, -13), p(1, -29), p(5.6, -27), p(6, -13)], 88, 1.8, .6)
    out += shape([p(-2.6, -30), p(-2.8, -35), p(2.8, -35), p(2.6, -30)], "#d9b38c", .8)
    out += shape([p(-6.4, -34.5), p(-3, -36.5), p(-2.4, -40), p(2.4, -40), p(3, -36.5), p(6.4, -34.5)], "#9aa09a", 1)
    sh = [p(-10, -27), p(-.5, -27), p(-.8, -18), p(-5.2, -11), p(-9.7, -18)]
    out += shape(sh, BLOOD if sealed else "#b9a273", 1)
    if sealed:
        out += line([p(-7.8, -20.5), p(-5.8, -17.5), p(-2.8, -23.5)], 1.6 * s, LIGHT, shake=0)
    return out


def pavilion(x, y, s, c, stripe):
    p = lambda a, b: (x + a * s, y + b * s)
    out = f'<ellipse cx="{x+8*s:g}" cy="{y+1:g}" rx="{42*s:g}" ry="{6*s:g}" fill="{INK}" opacity=".25"/>'
    out += line([p(-31, -24), p(-46, 2)], .7) + line([p(31, -24), p(47, 1)], .7)
    out += shape([p(-26, 0), p(-28, -27), p(28, -27), p(26, 0), p(9, 3), p(-9, 3)], c, 1.1)
    out += "".join(poly([p(a, 1.5), p(a * 1.07, -27), p((a + 7) * 1.07, -27), p(a + 7, 1.5)], stripe, 'opacity=".85"') for a in (-24, -10, 11))
    out += poly([p(8, 3), p(9, -27), p(28, -27), p(26, 0)], INK, 'opacity=".16"') + hatch([p(9, 2), p(10, -27), p(28, -27), p(26, 0)], 86, 3)
    out += poly([p(-5, 3), p(0, -24), p(6, 3)], LEATHER_DEEP)
    roof = [p(-32, -24), p(-12, -44), p(0, -68), p(12, -44), p(32, -24)]
    val = [p(32 - i * 8, -24 + (4 if i % 2 else 0)) for i in range(1, 8)]
    out += shape(roof + val, c, 1.2)
    out += poly([p(0, -68), p(-8, -46), p(-20, -22), p(-8, -21), p(-3, -46)], stripe, 'opacity=".85"') + poly([p(0, -68), p(5, -46), p(10, -21), p(21, -22), p(10, -46)], stripe, 'opacity=".85"')
    out += hatch([p(0, -68), p(5, -44), p(12, -22), p(31, -24), p(12, -44)], 62, 3.2)
    return out + line([p(0, -68), p(0, -82)], 1.2) + pennon(x, y - 82 * s, s, BLOOD)


def pennon(x, y, s, c):
    return f'<g class="wave"><path d="M{x:g} {y:g}q{8*s:g} {-3*s:g} {14*s:g} {1*s:g}t{14*s:g} {3*s:g}q{-8*s:g} 0 {-14*s:g} {3*s:g}t{-14*s:g} {1*s:g}z" fill="{c}" stroke="{INK}" stroke-width=".9"/></g>'


def cog(x, y, s):
    """A Hanseatic cog."""
    p = lambda a, b: (x + a * s, y + b * s)
    out = line([p(0, 0), p(0, -112)], 2.6 * s)
    sail = curve([p(-38, -98), p(0, -102), p(40, -98)], 6) + curve([p(40, -98), p(48, -66), p(38, -32)], 6) + curve([p(38, -32), p(0, -26), p(-38, -32)], 6) + curve([p(-38, -32), p(-30, -66), p(-38, -98)], 6)
    out += shape(sail, "#efe3c4", 1.3)
    sh = curve([p(20, -100), p(40, -98), p(48, -66), p(38, -32), p(20, -29), p(28, -66), p(20, -100)], 6)
    out += poly(sh, "#bfa97c", 'opacity=".7"') + hatch(sh, 84, 4)
    c = p(1, -65)
    for i in range(8):
        a, r = i * math.pi / 4, (25 if i % 2 == 0 else 14) * s
        q = lambda b, rr: (c[0] + rr * math.sin(b), c[1] - rr * math.cos(b))
        out += poly([c, q(a - .38, r * .34), q(a, r)], BLOOD) + poly([c, q(a + .38, r * .34), q(a, r)], BLOOD_DEEP)
    out += line([p(-42, -99), p(43, -99)], 2.2 * s)
    out += "".join(line([p(0, -108), p(a, -14)], .8, op=.8) for a in (-54, -46, 50, 58))
    hull = curve([p(-66, -26), p(-60, -6), p(-46, 12)], 6) + curve([p(-46, 12), p(0, 18), p(44, 12)], 6) + curve([p(44, 12), p(62, -8), p(74, -34)], 6) + curve([p(74, -34), p(40, -16), p(0, -12), p(-40, -16), p(-66, -26)], 6)
    out += shape(hull, WOOD, 1.5)
    out += hatch([p(6, 16), p(10, -11), p(40, -16), p(72, -32), p(60, -8), p(44, 12)], 60, 3.4)
    out += "".join(line(curve([p(-62 + i * 5, -16 + i * 9), p(0, -4 + i * 7), p(66 - i * 7, -20 + i * 10)], 8), .9, op=.75) for i in range(3))
    for a, b, w in ((-68, -26, 34), (42, -24, 32)):
        out += shape([p(a, b), p(a - 2, b - 15), p(a + w + 2, b - 15), p(a + w, b + 6)], WOOD_D, 1.1) + merlons(*p(a - 2, b - 15), *p(a + w + 2, b - 15), 4, 5 * s, WOOD)
    out += line([p(0, -112), p(0, -120)], 1.2) + pennon(*p(0, -120), s, BLOOD)
    return out


def rally_car(x, y, s, tilt=-7):
    """A rally car as a wheelwright would build it, with a man-at-arms at the wheel."""
    k, z = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    p = lambda a, b: (x + (a * k - b * z) * s, y + (a * z + b * k) * s)
    out = poly([p(-56, 2), p(-30, 6), p(40, 6), p(60, 2), p(30, -3), p(-40, -3)], INK, 'opacity=".28"')
    body = [p(-50, -10), p(-52, -28), p(-46, -32), p(-36, -52), p(6, -52), p(20, -33), p(47, -28), p(52, -20), p(51, -10)]
    # the wing and the flashes take no random stroke, so the rest of the map keeps its lines
    pen = f'stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"'
    out += poly([p(-43, -50), p(-45, -60), p(-41, -60), p(-38, -50)], GOLD, pen) + poly([p(-62, -66), p(-28, -63), p(-28, -58), p(-62, -59)], GOLD, pen)
    out += shape(body, "#4167ab", 1.5)
    out += poly([p(-51, -20), p(-52, -28), p(-46, -32), p(-30, -32), p(-22, -17)], GOLD) + poly([p(20, -33), p(47, -28), p(48, -24), p(22, -28)], GOLD)
    out += hatch([p(-50, -10), p(-51, -18), p(51, -17), p(51, -10)], tilt, 2.4, .7)
    out += shape([p(-40, -33), p(-32, -48), p(-17, -48), p(-17, -33)], LEATHER_DEEP, 1) + shape([p(-12, -33), p(-12, -48), p(4, -48), p(14, -33)], "#c9bd98", 1)
    out += shape([p(-5, -33), p(-5, -40), p(2, -40), p(2, -33)], "#d9b38c", .8) + shape([p(-9, -39), p(-5, -41), p(-4, -45), p(1, -45), p(2, -41), p(6, -39)], "#9aa09a", .9)
    out += line([p(-36, -52), p(6, -52), p(20, -33), p(47, -28)], 1.8) + line([p(-52, -29), p(-60, -33)], 1.6)
    out += "".join(shape([p(a, -10), p(a + 2, -20), p(a + 8, -25), p(a + 18, -25), p(a + 24, -20), p(a + 26, -10)], LEATHER_DEEP, 1) for a in (-46, 19))
    out += shape([p(46, -27), p(52, -26), p(53, -20), p(48, -20)], GOLD, 1)
    out += f'<g transform="rotate({tilt} {n1(p(8, -15)[0])} {n1(p(8, -15)[1])})">' + poly([p(-3, -30), p(14, -30), p(14, -12), p(-3, -12)], LIGHT, pen) + text("1", *p(5.5, -15), 19 * s, INK, CAPS, "middle") + "</g>"
    for a in (-33, 32):
        c, r = p(a, -8), 11 * s
        ring = lambda q: [(c[0] + q * math.cos(i * math.pi / 9), c[1] + q * math.sin(i * math.pi / 9)) for i in range(18)]
        out += '<g class="wheel">' + shape(ring(r), WOOD_D, 1.4) + poly(ring(r * .7), GOLD)
        out += "".join(line([c, q], 1.3, shake=0) for q in ring(r * .72)[::3]) + poly(ring(r * .24), INK) + "</g>"
    return out + line([p(-46, -32), p(-52, -66)], 1.1) + f'<g transform="translate({n1(2*p(-52, -66)[0])} 0) scale(-1 1)">' + pennon(*p(-52, -66), s * .8, BLOOD) + "</g>"


GUN = math.radians(-38)


def muzzle(x, y):
    return x - 4 + 72 * math.cos(GUN), y - 38 + 72 * math.sin(GUN)


def bombard(x, y):
    """A siege bombard on its timber bed, behind a mantlet."""
    out = f'<ellipse cx="{x+10}" cy="{y+5}" rx="78" ry="9" fill="{INK}" opacity=".28"/>'
    bed = [(x - 62, y + 4), (x + 48, y - 4), (x + 58, y - 14), (x + 50, y - 22), (x - 52, y - 10), (x - 68, y - 4)]
    out += shape(bed, WOOD, 1.3) + hatch(bed, -5, 4.5, op=.5)
    out += shape([(x + 24, y - 4), (x + 27, y - 54), (x + 36, y - 54), (x + 40, y - 5)], WOOD_D, 1.2) + shape([(x - 52, y), (x - 50, y - 18), (x - 42, y - 18), (x - 38, y - 1)], WOOD_D, 1.2)
    a = GUN
    q = lambda u, v: (x - 4 + u * math.cos(a) - v * math.sin(a), y - 38 + u * math.sin(a) + v * math.cos(a))
    out += shape([q(-58, -9), q(-22, -9), q(-20, -15), q(64, -17), q(64, 15), q(-20, 13), q(-22, 8), q(-58, 8)], "#7b7a70", 1.5)
    low = [q(-58, 1), q(-20, 1), q(64, 1), q(64, 15), q(-20, 13), q(-22, 8), q(-58, 8)]
    out += poly(low, "#4e4c45") + hatch(low, -38, 2.6, op=.7)
    for u in (-46, -32, -12, 6, 24, 42, 58):
        t = 10 if u < -20 else 17
        out += shape([q(u, -t), q(u + 5, -t), q(u + 5, t - 2), q(u, t - 2)], "#8d8a7c", .9)
    out += shape([q(64, -17), q(68, -9), q(69, 0), q(67, 9), q(64, 15), q(61, 8), q(60, 0), q(61, -9)], LEATHER_DEEP, 1.2)
    for i, (bx, by) in enumerate([(-98, 6), (-84, 8), (-112, 9), (-91, -4), (-105, -3), (-98, -13)]):
        k = [(x + 185 + bx + 7.4 * math.cos(t * .52), y + by - 3 + 7.4 * math.sin(t * .52)) for t in range(12)]
        out += shape(k, STONE, 1) + hatch([p for p in k if p[0] > x + 186 + bx], 50, 2.2)
    return out


# ---------- interface ----------
def lozenge(x, y, r=6):
    d = lambda k: f"M{n1(x)} {n1(y-k)}L{n1(x+k)} {n1(y)} {n1(x)} {n1(y+k)} {n1(x-k)} {n1(y)}Z"
    return f'<path d="{d(r)}" fill="{BLOOD}" stroke="{BLOOD_DEEP}" stroke-width=".8"/><path d="{d(r*.45)}" fill="{GOLD}"/>'


def card(x, y, w, h, corners=True):
    out = f'<rect x="{x-1}" y="{y+3}" width="{w+2}" height="{h+3}" rx="6" fill="{LEATHER_DEEP}" opacity=".5"/>'
    out += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="url(#card)" stroke="#4a3018" stroke-width="2.4"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="url(#grain)"/>'
    out += f'<rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" fill="none" stroke="{SOFT}" stroke-width="1.1" opacity=".8"/>'
    if corners:
        out += "".join(lozenge(a, b, 5) for a in (x + 6, x + w - 6) for b in (y + 6, y + h - 6))
    return out


def banner(cx, y, label, name, size=27):
    """The game's place name: a red rubric over a gothic title on a swallow-tailed slip."""
    w = max(width_of(name, size, GOTH), width_of(label, 16, CAPS)) / 2 + 24
    h = 54
    pts = [(cx - w - 9, y), (cx + w + 9, y), (cx + w, y + h / 2), (cx + w + 9, y + h), (cx - w - 9, y + h), (cx - w, y + h / 2)]
    out = poly([(a, b + 4) for a, b in pts], LEATHER_DEEP, 'opacity=".5"')
    out += poly(pts, "url(#card)", f'stroke="#4a3018" stroke-width="1.8"') + poly(pts, "url(#grain)")
    return out + text(label, cx, y + 19, 16, BLOOD, CAPS, "middle") + text(name, cx, y + 43, size, INK, GOTH, "middle")


def rule(x0, x1, y, col=SOFT):
    m = (x0 + x1) / 2
    return f'<path d="M{x0} {y}H{m-18}q6 -5 12 0M{x1} {y}H{m+18}q-6 5 -12 0" fill="none" stroke="{col}" stroke-width="1.3"/><circle cx="{x0}" cy="{y}" r="1.9" fill="{col}"/><circle cx="{x1}" cy="{y}" r="1.9" fill="{col}"/>' + lozenge(m, y, 5.5)


def arms(x, y, w, h):
    """Four quarters and a wheel in the middle, one for each project."""
    d = f"M{x} {y}H{x+w}V{y+h*.5}Q{x+w*.98} {y+h*.82} {x+w/2} {y+h}Q{x+w*.02} {y+h*.82} {x} {y+h*.5}Z"
    mx, my = x + w / 2, y + h * .46
    out = f'<path d="{d}" transform="translate(2 4)" fill="{LEATHER_DEEP}" opacity=".45"/><clipPath id="arms"><path d="{d}"/></clipPath><g clip-path="url(#arms)">'
    out += "".join(f'<rect x="{a}" y="{b}" width="{w/2}" height="{h*.56}" fill="{c}"/>' for a, b, c in ((x, y, BLOOD), (mx, y, GOLD), (x, my, GOLD), (mx, my, LAPIS)))
    # castle
    cx, cy = x + w * .25, y + h * .37
    out += f'<path d="M{cx-17} {cy}V{cy-24}h5v5h4v-5h5v11h6v-11h5v5h4v-5h5V{cy}H{cx+5}v-7a5 5 0 0 0-10 0V{cy}Z" fill="{LIGHT}" stroke="{BLOOD_DEEP}" stroke-width=".9"/>'
    # sealed letter
    cx, cy = x + w * .75, y + h * .25
    out += f'<rect x="{cx-17}" y="{cy-11}" width="34" height="23" fill="{LIGHT}" stroke="{INK}" stroke-width="1.4"/><path d="M{cx-17} {cy-11}L{cx} {cy+3}L{cx+17} {cy-11}" fill="none" stroke="{INK}" stroke-width="1.4"/><circle cx="{cx}" cy="{cy+3}" r="5" fill="{BLOOD}"/>'
    # flame
    cx, cy = x + w * .29, y + h * .74
    out += f'<path d="M{cx-9} {cy+4}Q{cx-15} {cy-9} {cx-4} {cy-17}Q{cx-3} {cy-10} {cx} {cy-11}Q{cx-1} {cy-23} {cx+6} {cy-28}Q{cx+5} {cy-17} {cx+10} {cy-11}Q{cx+15} {cy-2} {cx+9} {cy+4}Q{cx} {cy+9} {cx-9} {cy+4}Z" fill="{BLOOD}" stroke="{BLOOD_DEEP}" stroke-width=".9"/><path d="M{cx-4} {cy+3}Q{cx-6} {cy-5} {cx+1} {cy-11}Q{cx+7} {cy-4} {cx+4} {cy+3}Q{cx} {cy+5} {cx-4} {cy+3}Z" fill="{GOLD}"/>'
    # ship
    cx, cy = x + w * .72, y + h * .72
    out += f'<path d="M{cx-15} {cy-2}Q{cx} {cy+3} {cx+16} {cy-4}Q{cx+12} {cy+9} {cx+7} {cy+9}H{cx-8}Q{cx-13} {cy+7} {cx-15} {cy-2}Z" fill="{LIGHT}"/><path d="M{cx-1} {cy-1}V{cy-27}" stroke="{LIGHT}" stroke-width="2"/><path d="M{cx-11} {cy-24}H{cx+10}Q{cx+14} {cy-15} {cx+10} {cy-6}H{cx-11}Q{cx-7} {cy-15} {cx-11} {cy-24}Z" fill="{LIGHT}"/>'
    out += f'<path d="M{mx} {y}V{y+h}M{x} {my}H{x+w}" stroke="{INK}" stroke-width="1.6"/><path d="M{mx} {y}H{x+w}V{y+h}H{mx}Z" fill="{INK}" opacity=".1"/></g>'
    # wheel
    out += f'<circle cx="{mx}" cy="{my}" r="12" fill="{LIGHT}" stroke="{INK}" stroke-width="1.6"/><circle cx="{mx}" cy="{my}" r="7.6" fill="none" stroke="{INK}" stroke-width="2.4"/>'
    out += "".join(f'<path d="M{mx} {my}l{n1(7*math.cos(i*math.pi/3))} {n1(7*math.sin(i*math.pi/3))}" stroke="{INK}" stroke-width="1.4"/>' for i in range(6)) + f'<circle cx="{mx}" cy="{my}" r="2.2" fill="{BLOOD}"/>'
    return out + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="4"/><path d="{d}" fill="none" stroke="{GOLD}" stroke-width="1.6"/>'


def defs():
    uri = lambda f: "data:image/webp;base64," + base64.b64encode((HERE / "paper" / f).read_bytes()).decode()
    return (f'<pattern id="grain" width="200" height="200" patternUnits="userSpaceOnUse"><image href="{uri("grain.webp")}" width="200" height="200"/></pattern>'
            f'<pattern id="mottle" width="400" height="400" patternUnits="userSpaceOnUse"><image href="{uri("mottle.webp")}" width="400" height="400"/></pattern>'
            f'<linearGradient id="land" gradientUnits="userSpaceOnUse" x1="0" y1="170" x2="0" y2="290"><stop stop-color="{MEADOW}" stop-opacity="0"/><stop offset="1" stop-color="{MEADOW}" stop-opacity=".66"/></linearGradient>'
            f'<linearGradient id="card" x2="0" y2="1"><stop stop-color="#fbf4df"/><stop offset=".5" stop-color="#f0e4c5"/><stop offset="1" stop-color="#dcc79a"/></linearGradient>'
            f'<linearGradient id="hide" x2="0" y2="1"><stop stop-color="#4e3824"/><stop offset=".55" stop-color="#36251a"/><stop offset="1" stop-color="#261a10"/></linearGradient>'
            '<radialGradient id="burn" cx=".5" cy=".5" r=".72"><stop offset=".62" stop-color="#6e4619" stop-opacity="0"/><stop offset="1" stop-color="#6e4619" stop-opacity=".5"/></radialGradient>'
            '<radialGradient id="fire"><stop stop-color="#ffb950" stop-opacity=".95"/><stop offset=".45" stop-color="#f08a35" stop-opacity=".35"/><stop offset="1" stop-color="#f08a35" stop-opacity="0"/></radialGradient>')


def binding(W, H):
    """Leather round the sheet, with a gold seam."""
    return (f'<path d="M0 0H{W}V{H}H0ZM15 15V{H-15}H{W-15}V15Z" fill="url(#hide)" fill-rule="evenodd"/><path d="M0 0H{W}V{H}H0ZM15 15V{H-15}H{W-15}V15Z" fill="url(#grain)" fill-rule="evenodd"/>'
            f'<rect x="7.5" y="7.5" width="{W-15}" height="{H-15}" fill="none" stroke="{GOLD_DEEP}" stroke-width="1.5" stroke-dasharray="7 5"/><rect x="15" y="15" width="{W-30}" height="{H-30}" fill="none" stroke="{LEATHER_DEEP}" stroke-width="2"/>')


CSS = """
.wave{transform-box:fill-box;transform-origin:0 50%;animation:wave 2.8s ease-in-out infinite alternate}
.ship{animation:ship 6s ease-in-out infinite alternate}
.rip{animation:rip 5s ease-in-out infinite alternate}
.fl{transform-box:fill-box;transform-origin:50% 100%;animation:fl .9s ease-in-out infinite alternate}
.gl{animation:gl 1.7s ease-in-out infinite alternate}
.sm{transform-box:fill-box;transform-origin:50% 100%;animation:sm 7s ease-out infinite}
.bx{animation:bx 9s linear infinite}.by{animation:by 9s infinite}
.pf{transform-box:fill-box;transform-origin:0 80%;animation:pf 9s ease-out infinite}
.hit{transform-box:fill-box;transform-origin:50% 70%;animation:hit 9s ease-out infinite}
.bird{animation:bird 16s linear infinite}
.wheel{transform-box:fill-box;transform-origin:50% 50%;animation:wheel .9s linear infinite}
.dust{transform-box:fill-box;transform-origin:100% 80%;animation:dust 1.8s ease-out infinite}
@keyframes wave{from{transform:skewY(-4deg)}to{transform:skewY(5deg) scaleX(.92)}}
@keyframes ship{from{transform:rotate(-.9deg)}to{transform:rotate(1.1deg) translateY(-2px)}}
@keyframes rip{from{transform:translateX(-4px)}to{transform:translateX(5px)}}
@keyframes fl{from{transform:scale(1,.93)}to{transform:scale(.93,1.08) skewX(3deg)}}
@keyframes wheel{to{transform:rotate(360deg)}}
@keyframes dust{from{transform:scale(.4);opacity:.95}to{transform:translate(-16px,-5px) scale(1.15);opacity:0}}
@keyframes gl{from{opacity:.72}to{opacity:1}}
@keyframes sm{0%{transform:scale(.5);opacity:0}20%{opacity:.5}to{transform:translate(12px,-34px) scale(1.5);opacity:0}}
@keyframes bird{from{transform:translate(-120px,30px)}to{transform:translate(90px,-26px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.ball,.pf,.hit{opacity:0}}
"""


def puff(x, y, cls, s=1, seed=0):
    r = random.Random(seed)
    out = f'<g class="{cls}">'
    for a, b, q in ((0, 0, 11), (13, -7, 14), (28, -4, 12), (20, 7, 11), (38, -13, 9)):
        k = [(x + (a + q * (1 + r.uniform(-.1, .1)) * math.cos(t * .52)) * s, y + (b + q * math.sin(t * .52)) * s) for t in range(12)]
        out += poly(k, "#efe4c8", f'stroke="{SOFT}" stroke-width="1"')
    return out + "</g>"


def map_sheet(night):
    global R
    R = random.Random(1403)
    W, H = 1200, 660
    lit = [] if night else None
    # the shot: straight in x, part of a parabola in y, so it follows the dotted line exactly
    gx, gy = 756, 556
    (sx, sy), (ex, ey), top = muzzle(gx, gy), (980, 344), 200
    rise, fall = math.sqrt(sy - top), math.sqrt(ey - top)
    ease = f"cubic-bezier(.333,{2*rise/(rise+fall)/3:.3f},.667,{1-2*fall/(rise+fall)/3:.3f})"
    shot = (f"@keyframes bx{{0%,6%{{transform:none}}22%,to{{transform:translateX({ex-sx:.1f}px)}}}}"
            f"@keyframes by{{0%,5.9%{{transform:none;opacity:0}}6%{{transform:none;opacity:1;animation-timing-function:{ease}}}22%{{transform:translateY({ey-sy:.1f}px);opacity:1}}22.4%,to{{transform:translateY({ey-sy:.1f}px);opacity:0}}}}"
            "@keyframes pf{0%,5.5%{transform:scale(.2);opacity:0}7.5%{transform:scale(.9);opacity:1}26%{transform:scale(1.5) translate(5px,-9px);opacity:0}to{opacity:0}}"
            "@keyframes hit{0%,21.8%{transform:scale(.3);opacity:0}23.5%{transform:scale(.8);opacity:1}42%{transform:scale(1.3) translateY(-7px);opacity:0}to{opacity:0}}")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Lukas Lewandowski, QA automation engineer"><style>{CSS}{shot}</style><defs>{defs()}</defs>']
    a = o.append
    a(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    # --- washes ---
    coast = curve([(0, 236), (90, 244), (176, 262), (232, 300), (276, 352), (300, 408), (268, 452), (236, 500), (262, 548), (322, 590), (336, 640), (330, 700)], 10)
    a(poly([(0, 180)] + [(W, 180), (W, H), (330, 700)] + coast[::-1], "url(#land)"))
    for pts, c, op in ((curve([(330, 300), (480, 262), (700, 262), (880, 300), (720, 350), (500, 372), (330, 300)]), MOSS, .4), (curve([(780, 380), (960, 330), (1200, 330), (1200, 470), (1000, 480), (800, 450), (780, 380)]), MOSS, .55), (curve([(330, 520), (520, 480), (760, 500), (1200, 500), (1200, 700), (360, 700), (330, 520)]), "#a59c5e", .42)):
        a(poly(pts, c, f'opacity="{op}"'))
    sea = [(0, 236)] + coast + [(0, 700)]
    a(poly(sea, WATER))
    off = [(x - 26 - 6 * math.sin(y / 30), y + 10) for x, y in coast]
    a(poly([(0, 250)] + off + [(0, 700)], WATER_D, 'opacity=".42"'))
    # wind rose and rhumb lines
    rose = (92, 550)
    for i in range(32):
        t = i * math.pi / 16
        a(f'<path d="M{rose[0]} {rose[1]}l{n1(900*math.cos(t))} {n1(900*math.sin(t))}" stroke="{INK if i%4 else BLOOD}" stroke-width=".7" opacity=".17"/>')
    # --- mountains ---
    for x, y, w, h in ((1140, 246, 105, 116), (1020, 246, 92, 98), (700, 246, 74, 66), (900, 250, 112, 138), (800, 254, 92, 104), (1090, 262, 84, 82), (970, 264, 74, 70), (640, 258, 62, 48)):
        a(crag(x, y, w, h))
    for x, y, w in ((560, 262, 70), (470, 268, 64), (330, 282, 60), (740, 274, 70), (860, 282, 74), (1150, 284, 70)):
        k = curve([(x - w, y), (x - w * .4, y - 15), (x + w * .1, y - 19), (x + w * .6, y - 9), (x + w, y)], 6)
        a(poly(k, "#b1aa75") + line(k, 1, SOFT) + hatch(k[12:] , 64, 4, .7, SOFT, .7))
    # --- river ---
    mid = curve([(832, 262), (800, 292), (826, 324), (786, 362), (716, 398), (640, 428), (540, 440), (430, 436), (350, 424), (286, 418)], 10)
    n, bankl, bankr = len(mid), [], []
    for i, (x, y) in enumerate(mid):
        (x0, y0), (x1, y1) = mid[max(0, i - 1)], mid[min(n - 1, i + 1)]
        d, w = math.hypot(x1 - x0, y1 - y0) or 1, 3 + 13 * i / n
        bankl.append((x + (y1 - y0) / d * w, y - (x1 - x0) / d * w * .7))
        bankr.append((x - (y1 - y0) / d * w, y + (x1 - x0) / d * w * .7))
    a(poly(bankl + bankr[::-1], WATER) + line(bankl, 1.2) + line(bankr, 1.2))
    a('<g class="rip">' + "".join(line([mid[i], mid[min(n - 1, i + 3)]], .8, "#4c6b6a", .7) for i in range(12, n - 4, 7)) + "</g>")
    a(line(coast[:52], 1.6) + line(coast[56:], 1.6))
    for k, op in ((7, .6), (14, .4), (21, .22)):
        a(line([(x - k, y + k * .35) for x, y in coast], .8, "#3f5c5c", op))
    a('<g class="rip">' + "".join(line(curve([(x, y), (x + 7, y - 3), (x + 14, y), (x + 21, y - 3), (x + 28, y)], 4), .9, "#3f5c5c", .65) for x, y in ((36, 300), (120, 292), (196, 344), (40, 372), (212, 420), (30, 462), (190, 500), (150, 590), (206, 566), (222, 380))) + "</g>")
    # --- fields and roads ---
    a(field([(846, 356), (900, 344), (930, 368), (872, 382)], 6, "#cbb469") + field([(704, 292), (764, 284), (776, 306), (712, 316)], 5, "#c7b06a") + field([(664, 470), (742, 456), (770, 484), (684, 500)], 7, "#cbb469") + field([(748, 455), (800, 446), (832, 470), (776, 482)], 5, "#a9a35f") + field([(330, 462), (396, 456), (404, 482), (330, 490)], 6, "#c7b06a"))
    road = lambda pts, w: "".join((f'<path d="M{"L".join(f"{n1(x)} {n1(y)}" for x, y in curve(pts))}" fill="none" stroke="{c}" stroke-width="{ww}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>') for c, ww, op in ((SOFT, w + 2.4, .8), ("#dcc792", w, 1)))
    a(road([(604, 404), (600, 440), (590, 474), (612, 520), (650, 560), (664, 612), (650, 690)], 13) + road([(590, 484), (540, 508), (500, 552)], 7) + road([(626, 540), (700, 546), (770, 540)], 7) + road([(560, 384), (480, 372), (410, 366)], 5) + road([(660, 384), (760, 352), (850, 398), (960, 404), (1010, 384)], 6))
    a(poly([(576, 416), (632, 416), (636, 450), (570, 452)], "#cdbb8f") + line([(576, 414), (570, 453)], 1.6) + line([(632, 414), (637, 451)], 1.6) + "".join(line([(574, y), (634, y - .5)], .7, op=.5) for y in range(420, 450, 5)))
    # --- woods behind ---
    a(wood(300, 356, 304, 336, 13, spruce, .75) + wood(446, 520, 300, 330, 13, oak, .85) + wood(700, 780, 330, 344, 9, oak, .75) + wood(860, 900, 306, 336, 9, spruce, .7) + wood(1130, 1186, 300, 350, 16, spruce, .85))
    # --- DevMail: the post tower ---
    a(house(410, 366, 22, 34, 15, 13, lit=lit, frame=True) + drum(394, 366, 34, 94, STONE, STONE_D, lit, 48) + line([(394, 224), (394, 208)], 1.2) + pennon(394, 208, .8, BLOOD))
    a(f'<path d="M376 304h-13M376 312h-10M412 304h12" stroke="{INK}" stroke-width="2"/>')
    bird = lambda x, y, s: f'<path d="M{x-9*s:g} {y-4*s:g}Q{x-4*s:g} {y-6*s:g} {x:g} {y:g}Q{x+4*s:g} {y-7*s:g} {x+10*s:g} {y-5*s:g}Q{x+4*s:g} {y-3*s:g} {x:g} {y+2.5*s:g}Q{x-4*s:g} {y-2*s:g} {x-9*s:g} {y-4*s:g}Z" fill="{INK}"/>'
    birds = '<g class="bird">' + bird(352, 262, .9) + bird(338, 274, .75) + bird(322, 258, .7) + "</g>"
    # --- the town and its gate ---
    a(wall(520, 352, 590, 334, 24, STONE_D, 8) + wall(590, 334, 690, 350, 24, STONE_D, 10))
    for x, y, w, d, h, r in ((548, 356, 18, 26, 13, 13), (626, 352, 18, 28, 13, 12), (584, 352, 17, 24, 14, 13), (536, 372, 18, 28, 13, 13), (640, 370, 18, 26, 13, 13)):
        a(house(x, y, w, d, h, r, "#e0d3b0", lit=lit, frame=True))
    a(house(588, 376, 24, 44, 24, 20, lit=lit) + keep(572, 378, 16, 9, 54, STONE, STONE_D, lit, 34, wins=1))
    a(drum(520, 372, 24, 44, STONE, STONE_D, lit, 24, 1) + drum(690, 372, 24, 44, STONE, STONE_D, lit, 24, 1))
    a(wall(520, 380, 582, 402, 26, STONE, 7) + wall(626, 402, 690, 380, 26, STONE, 7))
    a(shape([(578, 404), (578, 350), (630, 350), (630, 404)], STONE, 1.3) + courses(578, 352, 52, 40) + f'<path d="M591 404v-20a13 14 0 0 1 26 0v20z" fill="{LEATHER_DEEP}" stroke="{INK}" stroke-width="1.4"/><path d="M596 374v14M601 371v19M607 371v19M612 374v14M592 380h24" stroke="#b7a47c" stroke-width="1.4"/>')
    a(merlons(576, 350, 632, 350, 6, 8, STONE) + drum(574, 406, 26, 72, STONE, STONE_D, lit) + drum(634, 406, 26, 72, STONE, STONE_D, lit))
    # --- the besieged castle ---
    hill = curve([(846, 404), (892, 380), (950, 366), (1050, 362), (1130, 372), (1186, 402)], 8)
    a(poly(hill + [(1186, 416), (846, 414)], "#a39c62") + line(hill, 1.1, SOFT) + "".join(line([(x, 404 - abs(1016 - x) * -.02), (x + 9, 418)], .8, SOFT, .8) for x in range(880, 1170, 13)))
    a(keep(988, 344, 44, 26, 122, BRICK, BRICK_D, lit, 0, 5, 3) + line([(1024, 206), (1024, 182)], 1.3) + pennon(1024, 182, 1, GOLD_DEEP))
    a(house(1050, 346, 28, 48, 38, 26, BRICK, lit=lit) + drum(930, 352, 34, 92, BRICK, BRICK_D, lit, 40) + drum(1122, 358, 36, 86, BRICK, BRICK_D, lit, 42))
    a(wall(930, 384, 1122, 384, 44, BRICK, 17))
    br = [(966, 386), (961, 368), (972, 356), (966, 344), (978, 330), (1006, 330), (1010, 344), (1002, 356), (1014, 370), (1010, 386)]
    a(poly(br, "#5b4632") + hatch(br, 40, 3, .8, LEATHER_DEEP, .8) + line(br, 1.6) + line([(978, 330), (971, 334), (960, 330)], 1.2))
    a(shape([(1048, 386), (1048, 334), (1088, 334), (1088, 386)], BRICK, 1.3) + courses(1048, 336, 40, 30) + merlons(1046, 334, 1090, 334, 5, 8, BRICK) + f'<path d="M1057 386v-17a11 12 0 0 1 22 0v17z" fill="{LEATHER_DEEP}" stroke="{INK}" stroke-width="1.4"/>')
    a(drum(930, 390, 36, 74, BRICK, BRICK_D, lit) + drum(1124, 390, 38, 78, BRICK, BRICK_D, lit))
    for _ in range(34):
        x, s = R.gauss(988, 21), R.uniform(3, 7)
        y = 394 - max(0, 15 - abs(x - 988) * .5) * R.random()
        a(shape([(x, y), (x + s, y - s * .3), (x + s * 1.1, y - s), (x + s * .2, y - s * .9)], R.choice([BRICK, BRICK_D, "#c98d6c"]), .7))
    # --- Polandia Rally: the stage runs into the forest ---
    hand = R.getstate()  # the rest of the map keeps its strokes
    a(road([(660, 622), (740, 634), (850, 618), (930, 588), (1010, 572), (1080, 560), (1130, 540)], 12))
    a('<g class="dust">' + puff(906, 580, "", .62, 3) + '</g><g class="dust" style="animation-delay:-.9s">' + puff(918, 576, "", .5, 4) + "</g>")
    a(rally_car(986, 577, .92))
    R.setstate(hand)
    # --- woods in front ---
    a(wood(1060, 1180, 486, 632, 68, spruce, 1.05) + wood(842, 940, 424, 446, 15, oak, .85) + wood(690, 770, 578, 606, 14, oak, 1.05) + wood(452, 540, 470, 484, 10, oak, .8) + wood(300, 336, 520, 552, 7, oak, .85, lambda x, y: x < 300))
    # --- the sealed men march out ---
    for x, y, s in ((590, 478, .72), (606, 516, .86), (640, 556, 1.02)):
        a(soldier(x, y, s, True))
    # --- the camp ---
    a(pavilion(376, 538, .82, "#dccfa9", "#5f7484") + pavilion(520, 540, .78, "#dccfa9", TILE_D) + pavilion(446, 528, 1, "#e6dab8", BLOOD))
    a(line([(396, 566), (404, 544)], 1.3) + line([(412, 566), (404, 544)], 1.3) + line([(402, 566), (406, 540)], 1.3))
    a(f'<circle class="gl" cx="466" cy="552" r="{78 if night else 34}" fill="url(#fire)"/>' if not night else "")
    a('<g class="sm">' + "".join(line(curve([(466 + d, 536), (470 + d, 522), (463 + d, 508), (470 + d, 494)], 5), 1.1, SOFT, .7) for d in (-3, 3)) + "</g>")
    fire = line([(454, 560), (478, 554)], 3, WOOD_D) + line([(454, 554), (478, 560)], 3, WOOD_D)
    fire += f'<path class="fl" d="M457 556Q454 546 461 540Q462 545 464 544Q463 535 469 530Q469 538 473 543Q478 551 474 557Q466 561 457 556Z" fill="#d8642a" stroke="{BLOOD_DEEP}" stroke-width="1"/><path class="fl" d="M462 556Q461 550 466 545Q471 551 469 556Q466 558 462 556Z" fill="{GOLD}"/>'
    # --- the siege ---
    for x, y in ((872, 540), (900, 552)):
        a(soldier(x, y, .8))
    a(bombard(gx, gy))
    N = 22
    dots = [(sx + (ex - sx) * i / N, top + ((rise - (i / N) * (rise - fall)) ** 2)) for i in range(3, N)]
    a("".join(f'<circle cx="{n1(x)}" cy="{n1(y)}" r="1.7" fill="{BLOOD}"/>' for x, y in dots))
    a(f'<g class="bx"><g class="by ball"><circle cx="{sx:.1f}" cy="{sy:.1f}" r="6" fill="#6d675a" stroke="{INK}" stroke-width="1.3"/></g></g>')
    a(puff(sx + 4, sy + 2, "pf", 1.05, 1) + puff(ex - 8, ey + 6, "hit", 1, 2))
    # --- the ship ---
    a('<g class="ship" style="transform-origin:128px 400px">' + cog(128, 392, .92) + "</g>" + "".join(line(curve([(x, y), (x + 9, y - 3), (x + 18, y), (x + 27, y - 3)], 4), 1.1, "#33504f") for x, y in ((66, 408), (96, 412), (132, 411), (166, 407))))
    # --- the wind rose ---
    a(f'<circle cx="{rose[0]}" cy="{rose[1]}" r="37" fill="{PAPER}" opacity=".85" stroke="{INK}" stroke-width="1.2"/><circle cx="{rose[0]}" cy="{rose[1]}" r="32" fill="none" stroke="{SOFT}" stroke-width=".8"/>')
    for i in sorted(range(16), key=lambda i: (i % 2 == 0) + (i % 4 == 0)):
        t, r = i * math.pi / 8, 36 if i % 4 == 0 else 27 if i % 2 == 0 else 17
        q = lambda b, rr: (rose[0] + rr * math.sin(b), rose[1] - rr * math.cos(b))
        a(poly([rose, q(t - .39, r * .3), q(t, r)], BLOOD if i % 4 == 0 else PAPER_HI, f'stroke="{INK}" stroke-width=".7"') + poly([rose, q(t + .39, r * .3), q(t, r)], INK, f'stroke="{INK}" stroke-width=".7"'))
    # --- paper over everything ---
    a(f'<rect width="{W}" height="{H}" fill="url(#mottle)"/><rect width="{W}" height="{H}" fill="url(#grain)"/><rect width="{W}" height="{H}" fill="url(#burn)"/>')
    if night:
        a('<defs><radialGradient id="dark" gradientUnits="userSpaceOnUse" cx="466" cy="520" r="860"><stop stop-color="#1b120c" stop-opacity=".12"/><stop offset=".3" stop-color="#150f12" stop-opacity=".6"/><stop offset="1" stop-color="#0b0a10" stop-opacity=".82"/></radialGradient></defs>')
        a(f'<rect width="{W}" height="{H}" fill="url(#dark)"/>')
        a('<g class="gl"><circle cx="466" cy="550" r="150" fill="url(#fire)" opacity=".75"/><circle cx="604" cy="396" r="46" fill="url(#fire)" opacity=".6"/><circle cx="988" cy="372" r="44" fill="url(#fire)" opacity=".5"/></g>')
        a("".join(f'<circle cx="{n1(x)}" cy="{n1(y-h/2)}" r="{h*.95:.1f}" fill="url(#fire)" opacity=".7"/><path d="M{n1(x-1.9)} {n1(y)}v{-h+2}q1.9 -3 3.8 0v{h-2}z" fill="#ffd27a"/>' for x, y, h in lit))
        a('<circle class="gl" cx="1036" cy="548" r="30" fill="url(#fire)"/>')
    a(fire + birds)
    # --- the interface ---
    a(banner(136, 440, "Travel map", "Travel Memory") + banner(394, 380, "Test inboxes", "DevMail") + banner(604, 208, "Agent in CI", "Claude picks the tests"))
    a(banner(1022, 424, "Siege game", "Cannon Castle Crusher") + banner(446, 578, "RPG for Claude Code", "Agentholm") + banner(906, 586, "Rally game", "Polandia Rally"))
    a(card(34, 34, 684, 158) + arms(60, 54, 96, 118))
    x0 = 182
    a(text("Lukas Lewandowski", x0, 103, 64, INK, GOTH) + rule(x0 + 2, 690, 122))
    a(text("QA automation engineer in Switzerland.", x0, 148, 23, "#4a3520") + text("I test payments, build with Claude and make games.", x0, 173, 23, "#4a3520"))
    a(card(1040, 34, 126, 82, False) + text("Years in QA", 1103, 61, 18, BLOOD, CAPS, "middle") + text("10+", 1103, 98, 38, INK, CAPS, "middle"))
    a(binding(W, H))
    return "".join(o) + "</svg>"


SPECS = ["login", "checkout", "roles", "export", "refund", "invoice", "search", "webhook", "sign-up", "report"]
CHOSEN = {"checkout", "refund", "webhook"}


def shield(x, y, i, on):
    d = f"M{x-31} {y}H{x+31}V{y+36}Q{x+30} {y+60} {x} {y+76}Q{x-30} {y+60} {x-31} {y+36}Z"
    f, c = [("#5f7484", LIGHT), (BLOOD, GOLD), ("#6f7a48", LIGHT), (GOLD_DEEP, INK), (LAPIS, GOLD), ("#7b3b29", LIGHT), ("#77705f", LIGHT), (GOLD_DEEP, BLOOD), ("#5f7484", GOLD), ("#6f7a48", GOLD)][i]
    # the ordinaries of heraldry, one to a shield
    ch = [f"M{x-9} {y}h18v80h-18z", f"M{x-33} {y+46}L{x} {y+18}l33 28v16L{x} {y+34}l-33 28z", f"M{x-33} {y+24}h66v18h-66z", f"M{x-31} {y}h14l50 58v16z",
          f"M{x-7} {y}h14v24h26v14h-26v42h-14v-42h-26v-14h26z", f"M{x-33} {y}h66v22h-66z", f"M{x-33} {y+12}h66v10h-66zM{x-33} {y+34}h66v10h-66z", f"M{x-31} {y}h12L{x} {y+24} {x+19} {y}h12v10L{x+9} {y+35} {x+30} {y+60}l-9 8L{x} {y+45}l-21 23-9-8L{x-9} {y+35} {x-31} {y+10}z",
          f"M{x} {y+10}l18 25-18 25-18-25z", f"M{x} {y}h33v36h-33zM{x-33} {y+36}h33v44h-33z"][i]
    out = f'<g{"" if on else " opacity=" + chr(34) + ".5" + chr(34)}><clipPath id="c{i}"><path d="{d}"/></clipPath><path d="{d}" transform="translate(2 3)" fill="{INK}" opacity=".3"/>'
    out += f'<g clip-path="url(#c{i})"><rect x="{x-33}" y="{y}" width="66" height="80" fill="{f}"/><path d="{ch}" fill="{c}"/><rect x="{x}" y="{y}" width="33" height="80" fill="{INK}" opacity=".16"/></g>'
    return out + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2"/></g>'


def seal(x, y, i):
    r = random.Random(i + 5)
    k = curve([(x + 23 * r.uniform(.92, 1.13) * math.cos(t * math.pi / 6), y + 23 * r.uniform(.92, 1.13) * math.sin(t * math.pi / 6)) for t in range(12)], 4)
    out = poly([(a + 1.5, b + 3) for a, b in k], INK, 'opacity=".4"') + poly(k, BLOOD, f'stroke="{BLOOD_DEEP}" stroke-width="1.2"')
    out += f'<circle cx="{x}" cy="{y}" r="16" fill="{BLOOD_HI}" stroke="{BLOOD_DEEP}" stroke-width="1.6"/><path d="M{x-14} {y-11}Q{x-4} {y-21} {x+10} {y-17}" fill="none" stroke="#e58a72" stroke-width="2" stroke-linecap="round" opacity=".8"/>'
    out += f'<path d="M{x-8} {y+1}l6 7 11-14" fill="none" stroke="{BLOOD_DEEP}" stroke-width="5" transform="translate(0 1.5)"/><path d="M{x-8} {y+1}l6 7 11-14" fill="none" stroke="{LIGHT}" stroke-width="4"/>'
    return f'<g class="seal" style="animation-delay:{-4 + .35 * i:.2f}s">{out}</g>'


def quill(x, y):
    """A goose quill in its ink horn."""
    spine = curve([(x, y), (x + 14, y - 62), (x + 42, y - 126), (x + 78, y - 176)], 12)
    up = [(a - 15 * math.sin(math.pi * min(1, i / 24)) - 2, b - 5 * math.sin(math.pi * i / 24)) for i, (a, b) in enumerate(spine[12:])]
    dn = [(a + 13 * math.sin(math.pi * min(1, i / 24)) + 1, b + 7 * math.sin(math.pi * i / 24)) for i, (a, b) in enumerate(spine[12:])]
    out = poly([(a + 6, b + 7) for a, b in up + dn[::-1]], "#000", 'opacity=".3"')
    out += poly(up + dn[::-1], "#efe6cf") + poly(spine[12:] + dn[::-1], "#cbbd9b")
    out += "".join(line([spine[12 + i], up[min(len(up) - 1, i + 3)]], .6, SOFT, .6) + line([spine[12 + i], dn[min(len(dn) - 1, i + 3)]], .6, SOFT, .7) for i in range(1, 24, 2))
    out += line(spine, 2.4, "#8a6a3e", shake=0)
    pot = [(x - 26, y + 40), (x - 30, y + 12), (x - 17, y - 4), (x + 17, y - 4), (x + 30, y + 12), (x + 26, y + 40)]
    out += f'<ellipse cx="{x+5}" cy="{y+42}" rx="38" ry="7" fill="#000" opacity=".4"/>' + shape(curve(pot + [pot[0]], 6), "#6e6a5e", 1.4) + hatch([(x + 6, y - 2), (x + 17, y - 2), (x + 30, y + 12), (x + 26, y + 38), (x + 8, y + 40)], 78, 3, op=.8)
    return out + f'<ellipse cx="{x}" cy="{y-4}" rx="18" ry="5" fill="#8d8878" stroke="{INK}" stroke-width="1.4"/><ellipse cx="{x}" cy="{y-4}" rx="12" ry="3" fill="{INK}"/>' + line(spine[:12], 2.4, "#8a6a3e", shake=0)


def roll():
    """How the CI job works: Claude reads the diff and seals the specs that Playwright should run."""
    global R
    R = random.Random(7)
    W, H = 1200, 372
    css = """
.seal{transform-box:fill-box;transform-origin:50% 50%;animation:seal 10s infinite}
@keyframes seal{0%,16%{transform:scale(2.1) rotate(-14deg);opacity:0;animation-timing-function:cubic-bezier(.6,0,.9,.5)}20%{transform:scale(.94);opacity:1}22%,95%{transform:none;opacity:1}to{transform:none;opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Claude reads a diff and seals three of ten end-to-end specs"><style>{css}</style><defs>{defs()}</defs>']
    a = o.append
    a(f'<rect width="{W}" height="{H}" fill="url(#hide)"/><rect width="{W}" height="{H}" fill="url(#grain)"/><rect x="9" y="9" width="{W-18}" height="{H-18}" rx="3" fill="none" stroke="{GOLD_DEEP}" stroke-width="1.6" stroke-dasharray="8 6"/>')
    a(f'<g transform="rotate(-1.2 170 186)">' + card(40, 38, 272, 292))
    a(text("The change", 176, 78, 24, BLOOD, CAPS, "middle") + text("refund.ts", 176, 112, 34, INK, GOTH, "middle") + rule(72, 280, 130))
    for i, (sign, w) in enumerate([(" ", 150), ("-", 128), ("+", 168), ("+", 116), (" ", 142), ("+", 154), (" ", 98)]):
        y, x, c = 158 + i * 23, 98, {" ": SOFT, "-": BLOOD, "+": INK}[sign]
        if sign != " ":
            a(text(sign, 74, y + 6, 26, c, CAPS))
        while x < 98 + w:  # a line of script nobody has to read
            k = R.uniform(14, 34)
            a(line(curve([(x + j * 4, y + (-4 if j % 2 else 2) * R.uniform(.5, 1.1)) for j in range(int(k // 4) + 1)], 4), 1.5 if sign != " " else 1.1, c, 1 if sign != " " else .6, .2))
            x += k + 7
        if sign == "-":
            a(line([(94, y - 1), (98 + w, y - 2)], 1.6, BLOOD))
    a("</g>")
    a(quill(372, 236) + text("Claude", 392, 312, 30, GOLD, GOTH, "middle") + text("reads the diff", 392, 336, 20, LIGHT, BOOK, "middle"))
    a(card(478, 30, 684, 312))
    a(text("End-to-end specs", 506, 66, 24, BLOOD, CAPS) + text("Playwright runs the sealed ones", 1134, 66, 22, "#4a3520", BOOK, "end"))
    a(f'<path d="M506 78H1134" stroke="{SOFT}" stroke-width="1.2" opacity=".8"/>')
    for i, name in enumerate(SPECS):
        x, y, on = 566 + (i % 5) * 127, 94 + (i // 5) * 121, name in CHOSEN
        a(shield(x, y, i, on) + text(name, x, y + 99, 23, INK if on else "#7d6748", CAPS if on else BOOK, "middle"))
        if on:
            a(seal(x + 26, y + 56, i % 4))
    return "".join(o) + "</svg>"


for name, svg in {"map-day": map_sheet(False), "map-night": map_sheet(True), "muster-roll": roll()}.items():
    (ROOT / "assets" / f"{name}.svg").write_text(svg)
    print(name, f"{len(svg)/1024:.0f} KB")
