"""Draws the README artwork. Run: uv run --with fonttools tools/build.py

GitHub shows a README's SVGs as plain images: no scripts, no web fonts. So the
lettering is turned into paths here and all motion is CSS inside the SVG.
"""
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
TITLE = instantiateVariableFont(TTFont(FONTS / "GrenzeGotisch.ttf"), {"wght": 600})
LABEL = TTFont(FONTS / "Grenze-SemiBold.ttf")


def text(s, x, y, size, fill, font=LABEL, anchor="start", extra=""):
    glyphs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    k = size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    if font is TITLE:  # the default blackletter L reads as a Polish Ł
        names = ["L.ss01" if n == "L" else n for n in names]
    width = sum(hmtx[n][0] for n in names) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += hmtx[n][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'


def width_of(s, size, font=LABEL):
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * size / font["head"].unitsPerEm


def poly(points, fill, extra=""):
    return f'<polygon fill="{fill}" points="{" ".join(f"{a:g},{b:g}" for a, b in points)}" {extra}/>'


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


def path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


DAY = dict(
    sky0="#1b5f6f", sky1="#5b9f9a", sky2="#fbe3a2", sky3="#f9b765",
    disc="#fff4cf", halo="#ffe9a8", ink="#fffaf0", sub="#fffaf0",
    cloud="#fff0c9", far="#7fb0a6", far_l="#a6cbb2", mid="#4f8f8c", mid_l="#74aea0", snow="#fdf3d8",
    sea0="#f3c07a", sea1="#2f7f8a", sea2="#1d5c6b", glint="#fff0be",
    hill0="#6f9a55", hill1="#4e7f49", hill2="#2f6040", hill3="#1b4434",
    road="#d9b274", road_d="#b98e55",
    wall="#d9c7a2", wall_d="#9c8a70", wall_l="#f2e4c0", stone="#b9a684",
    brick="#c2694a", brick_d="#8a4236", brick_l="#e08c62",
    roof="#b52f3a", roof_d="#7e1f30", wood="#7a4b2e", wood_d="#4d2e20",
    dark="#22302f", win="#3a2f2c", glow="0.25", flag="#c5303a", flag_d="#8d1f2e",
    iron="#3c4a4d", iron_l="#76898a", pine="#1f4f3c", pine_l="#34704c", stars=0,
)
NIGHT = dict(
    sky0="#0a1c33", sky1="#143653", sky2="#2a5c73", sky3="#4a8189",
    disc="#f4f1dc", halo="#bfe0dc", ink="#f8f0d8", sub="#dfe9dd",
    cloud="#3d6c80", far="#2a5468", far_l="#3c6d7d", mid="#1b3f54", mid_l="#2b586a", snow="#b9d6d6",
    sea0="#3f7883", sea1="#174259", sea2="#0e2d42", glint="#e6f3e6",
    hill0="#2a5450", hill1="#1d4244", hill2="#133236", hill3="#0b2229",
    road="#58736b", road_d="#3d5653",
    wall="#6d8083", wall_d="#3c4f58", wall_l="#a5b8b4", stone="#566a70",
    brick="#75505a", brick_d="#43313f", brick_l="#a47873",
    roof="#8c2b3f", roof_d="#521b30", wood="#4b3a36", wood_d="#2a2326",
    dark="#0b181f", win="#ffc861", glow="0.75", flag="#c5303a", flag_d="#7d1c2e",
    iron="#25353e", iron_l="#69828a", pine="#0f2f33", pine_l="#1c4a4b", stars=1,
)

CSS = """
.a{transform-box:fill-box;transform-origin:50% 100%}
.flame{animation:flame 1.1s ease-in-out infinite alternate}
.flame.b{animation-duration:.7s}
.glow{animation:glow 1.6s ease-in-out infinite alternate}
.ship{animation:ship 7s ease-in-out infinite alternate}
.sail{animation:drift 60s linear infinite alternate}
.glint{animation:glint 4s ease-in-out infinite alternate}
.tw{animation:glint 3s ease-in-out infinite alternate}
.rx{animation:rx 14s linear infinite}.ry{animation:ry 14s ease-in-out infinite}
.wing{transform-box:fill-box;transform-origin:50% 100%;animation:wing .45s ease-in-out infinite alternate}
.bx{animation:bx 7s linear infinite}.by{animation:by 7s linear infinite}
.puff{transform-box:fill-box;transform-origin:0% 60%;animation:puff 7s ease-out infinite}
.hit{transform-box:fill-box;transform-origin:50% 60%;animation:hit 7s ease-out infinite}
.gun{transform-box:fill-box;transform-origin:20% 80%;animation:gun 7s ease-out infinite}
.wave{animation:wave 2.6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:0 50%}
.k{animation:k 1.2s ease-in-out infinite alternate}
@keyframes flame{from{transform:scale(1,.92) skewX(-3deg)}to{transform:scale(.94,1.1) skewX(4deg)}}
@keyframes glow{from{opacity:.75}to{opacity:1}}
@keyframes ship{from{transform:rotate(-1.6deg) translateY(1px)}to{transform:rotate(1.8deg) translateY(-3px)}}
@keyframes drift{from{transform:translateX(-14px)}to{transform:translateX(46px)}}
@keyframes glint{from{opacity:.35}to{opacity:1}}
@keyframes rx{from{transform:translateX(-330px)}45%,92%{transform:translateX(0)}to{transform:translateX(0)}}
@keyframes ry{0%{transform:translateY(-60px);opacity:0}6%{opacity:1}22%{transform:translateY(-22px)}34%{transform:translateY(-34px)}45%,88%{transform:none;opacity:1}94%,to{transform:none;opacity:0}}
@keyframes wing{from{transform:scaleY(1)}to{transform:scaleY(-.5)}}
@keyframes bx{0%,8%{transform:translateX(0)}30%,to{transform:translateX(170px)}}
@keyframes by{0%,7.9%{transform:none;opacity:0;animation-timing-function:step-end}8%{transform:none;opacity:1;animation-timing-function:cubic-bezier(.2,.6,.5,1)}20%{transform:translateY(-190px);opacity:1;animation-timing-function:cubic-bezier(.5,0,.8,.4)}30%{transform:translateY(-122px);opacity:1}30.5%,to{transform:translateY(-122px);opacity:0}}
@keyframes puff{0%,7.5%{transform:scale(.2);opacity:0}9%{transform:scale(.8);opacity:.95}26%{transform:scale(1.7) translate(4px,-10px);opacity:0}to{opacity:0}}
@keyframes hit{0%,29.5%{transform:scale(.3);opacity:0}31%{transform:scale(.9);opacity:1}48%{transform:scale(1.6) translateY(-8px);opacity:0}to{opacity:0}}
@keyframes gun{0%,7.5%{transform:none}9%{transform:translate(-9px,4px)}18%,to{transform:none}}
@keyframes wave{from{transform:skewY(-5deg)}to{transform:skewY(6deg) scaleX(.93)}}
@keyframes k{from{transform:none}to{transform:translateY(-2.5px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.ball,.puff,.hit{opacity:0}}
"""


def ribbon(cx, y, s, p, size=23):
    w = width_of(s, size) / 2 + 16
    h = 34
    out = poly([(cx - w - 16, y + 6), (cx - w + 8, y + 6), (cx - w + 8, y + h + 6), (cx - w - 16, y + h + 6), (cx - w - 6, y + h / 2 + 6)], p["flag_d"])
    out += poly([(cx + w + 16, y + 6), (cx + w - 8, y + 6), (cx + w - 8, y + h + 6), (cx + w + 16, y + h + 6), (cx + w + 6, y + h / 2 + 6)], p["flag_d"])
    out += rect(cx - w, y, 2 * w, h, p["flag"])
    out += rect(cx - w, y, 2 * w, 2.5, "#e8685f") + rect(cx - w, y + h - 2.5, 2 * w, 2.5, p["flag_d"])
    return out + text(s, cx, y + 24.5, size, "#fff6de", anchor="middle")


def battlements(x, y, w, n, p, fill, size=9):
    step = w / (2 * n - 1)
    return "".join(rect(x + i * 2 * step, y - size, step, size + 1, fill) for i in range(n))


def tower(x, y, w, h, p, c="wall", roof=None, windows=()):
    """Round tower: (x, y) is the middle of its base. Light falls from the left."""
    l, t = x - w / 2, y - h
    out = rect(l, t, w, h, p[c])
    out += rect(l + w * 0.62, t, w * 0.38, h, p[c + "_d"])
    out += rect(l, t, w * 0.13, h, p[c + "_l"])
    top = w * 0.12
    out += rect(l - top, t - 12, w + 2 * top, 14, p[c]) + rect(l + w * 0.62, t - 12, w * 0.38 + top, 14, p[c + "_d"])
    if roof:
        out += path(f"M{l-top-5:g} {t-11:g}Q{x-w*.2:g} {t-roof*.45:g} {x:g} {t-roof:g}Q{x+w*.2:g} {t-roof*.45:g} {l+w+top+5:g} {t-11:g}Z", p["roof"])
        out += path(f"M{x+2:g} {t-11:g}Q{x+w*.12:g} {t-roof*.45:g} {x:g} {t-roof:g}Q{x+w*.2:g} {t-roof*.45:g} {l+w+top+5:g} {t-11:g}Z", p["roof_d"])
    else:
        out += battlements(l - top, t - 12, w + 2 * top, 4, p, p[c])
    for wx, wy in windows:
        out += path(f"M{x+wx-4:g} {t+wy+13:g}v-9a4 5 0 0 1 8 0v9z", p["win"])
    return out


def flag(x, y, p, c="#e9b44c", s=1):
    return (rect(x - 1, y - 30 * s, 2, 30 * s, p["dark"])
            + path(f"M{x+1:g} {y-30*s:g}q{8*s:g} -4 {14*s:g} 0t{12*s:g} 0l{-7*s:g} {6*s:g} {7*s:g} {7*s:g}q{-6*s:g} 4 {-12*s:g} 0t{-14*s:g} 0z", c, 'class="wave"'))


def pine(x, y, s, p):
    out = rect(x - 2 * s, y - 6 * s, 4 * s, 7 * s, p["wood_d"])
    for i, (w, b, h) in enumerate([(17, 4, 26), (13, 19, 24), (9, 34, 22)]):
        out += poly([(x - w * s, y - b * s), (x, y - (b + h) * s), (x + w * s, y - b * s)], p["pine"])
        out += poly([(x - w * s, y - b * s), (x, y - (b + h) * s), (x - w * 0.25 * s, y - b * s)], p["pine_l"])
    return out


def knight(x, y, s, p, shield, i=0, body="#8fa3a6", side="#5a6c72"):
    g = f'<g transform="translate({x:g} {y:g}) scale({s:g})"><g class="k" style="animation-delay:-{i*.37:.2f}s">'
    g += '<ellipse cx="2" cy="1" rx="13" ry="3.5" fill="#000" opacity=".25"/>'
    g += rect(-6, -13, 5, 13, side) + rect(1, -13, 5, 13, side)
    g += path("M-9 -12V-28Q0 -34 9 -28V-12Z", body) + path("M2 -12V-31Q7 -30 9 -28V-12Z", side)
    g += path("M-7 -33V-41Q0 -49 7 -41V-33Z", body) + path("M1 -33V-45.5Q6 -44 7 -41V-33Z", side) + rect(-7, -39, 14, 2.6, p["dark"])
    g += path("M0 -45Q-2 -55 -12 -53Q-6 -50 -3 -44Z", shield)
    g += rect(11, -50, 2, 50, p["wood_d"]) + poly([(9, -49), (12, -59), (15, -49)], "#e8ece4")
    g += path("M-16 -27H-2V-17Q-3 -9 -9 -6Q-15 -9 -16 -17Z", shield, 'stroke="#fff0cf" stroke-width="1.5"')
    g += '<path d="M-12.5 -17l3 3.5 5-7" fill="none" stroke="#fff6de" stroke-width="2.2"/>'
    return g + "</g></g>"


def ridge(points, base, light, snow, p, cap):
    """Mountain range: peaks (x, y, half width); lit on the left."""
    out = ""
    for x, y, w in points:
        b = 400
        k = (b - y)
        out += poly([(x - w, b), (x - w * .45, y + k * .5), (x - w * .3, y + k * .38), (x, y), (x + w * .28, y + k * .3), (x + w * .5, y + k * .42), (x + w, b)], base)
        out += poly([(x - w, b), (x - w * .45, y + k * .5), (x - w * .3, y + k * .38), (x, y), (x - w * .04, y + k * .3), (x - w * .16, y + k * .5), (x - w * .1, b)], light)
        if cap:
            out += poly([(x - w * .17, y + k * .22), (x, y), (x + w * .16, y + k * .17), (x + w * .07, y + k * .15), (x + w * .02, y + k * .25), (x - w * .06, y + k * .16)], snow)
    return out


def castle(x, y, p):
    """The brick castle under fire: its middle wall has a breach."""
    b, d, l = p["brick"], p["brick_d"], p["brick_l"]
    out = tower(x + 34, y - 6, 34, 134, p, "brick", 46, [(0, 26)]) + flag(x + 34, y - 182, p)
    out += rect(x - 74, y - 78, 150, 80, b) + battlements(x - 74, y - 78, 150, 9, p, b)
    out += rect(x - 74, y - 78, 150, 4, l)
    rnd = random.Random(4)
    for r in range(7):
        for c in range(9):
            if rnd.random() < .42:
                out += rect(x - 70 + c * 16 + (r % 2) * 7, y - 70 + r * 10, 12, 6, rnd.choice([d, l]), 'opacity=".55"')
    out += path(f"M{x-44:g} {y+2:g}L{x-50:g} {y-30:g} {x-38:g} {y-44:g} {x-42:g} {y-66:g} {x-26:g} {y-90:g}H{x+2:g}L{x+4:g} {y-62:g} {x-6:g} {y-46:g} {x+6:g} {y-24:g} {x:g} {y+2:g}Z", p["dark"])
    out += path(f"M{x-44:g} {y+2:g}L{x-50:g} {y-30:g} {x-38:g} {y-44:g} {x-42:g} {y-66:g} {x-26:g} {y-90:g}l5 0L{x-36:g} {y-64:g} {x-31:g} {y-42:g} {x-43:g} {y-28:g} {x-36:g} {y+2:g}Z", d)
    out += tower(x - 78, y + 4, 42, 104, p, "brick", None, [(0, 24), (0, 56)])
    out += tower(x + 82, y + 4, 46, 118, p, "brick", None, [(-3, 26), (-3, 62)])
    # the king on the right tower
    kx, ky = x + 80, y - 126
    out += path(f"M{kx-8:g} {ky:g}l3 -17h10l3 17z", "#b3202f") + f'<circle cx="{kx:g}" cy="{ky-21:g}" r="5.5" fill="#f0c39a"/>'
    out += path(f"M{kx-6:g} {ky-24:g}v-8l3 4 3-5 3 5 3-4v8z", "#f2c14e")
    for i in range(26):
        rx, s = x - 22 + rnd.gauss(0, 30), rnd.uniform(5, 12)
        ry = y + 6 - max(0, 18 - abs(rx - x + 22) * .5) * rnd.random()
        out += rect(rx, ry - s * .6, s, s * .62, rnd.choice([b, d, l]), f'transform="rotate({rnd.uniform(-35,35):.0f} {rx:.0f} {ry:.0f})"')
    return out


def cannon(x, y, p):
    out = f'<ellipse cx="{x+6}" cy="{y+4}" rx="58" ry="9" fill="#000" opacity=".28"/>'
    out += path(f"M{x-52} {y}L{x+4} {y-32}l12 10L{x-38} {y+4}z", p["wood"]) + path(f"M{x-38} {y+4}L{x+16} {y-22}v6L{x-34} {y+7}z", p["wood_d"])
    gun = f'<g transform="translate({x+4} {y-30}) rotate(-38)">'
    gun += path("M-34 -13Q-42 0 -34 13L48 10V-10Z", p["iron"]) + path("M-34 -13L48 -10V-4L-37 -5Z", p["iron_l"])
    gun += rect(-20, -14, 7, 28, p["iron"]) + rect(14, -12.5, 6, 25, p["iron"]) + rect(44, -13, 9, 26, p["iron"]) + rect(44, -13, 9, 6, p["iron_l"]) + '<circle cx="-41" cy="0" r="5" fill="' + p["iron"] + '"/></g>'
    out += f'<g class="gun">{gun}</g>'
    cx, cy = x + 8, y - 18
    out += f'<circle cx="{cx}" cy="{cy}" r="21" fill="none" stroke="{p["wood_d"]}" stroke-width="6"/><circle cx="{cx}" cy="{cy}" r="21" fill="none" stroke="{p["wood"]}" stroke-width="2.5"/>'
    for a in range(0, 180, 30):
        dx, dy = 19 * math.cos(math.radians(a)), 19 * math.sin(math.radians(a))
        out += f'<path d="M{cx-dx:.1f} {cy-dy:.1f}L{cx+dx:.1f} {cy+dy:.1f}" stroke="{p["wood"]}" stroke-width="3.4"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="5" fill="{p["iron_l"]}"/>'
    for i, (a, b) in enumerate([(-86, 2), (-72, 2), (-79, -10)]):
        out += f'<circle cx="{x+a}" cy="{y+b}" r="8" fill="{p["iron"]}"/><circle cx="{x+a-2.5}" cy="{y+b-3}" r="2.4" fill="{p["iron_l"]}"/>'
    return out


def smoke(x, y, cls, s=1):
    c = [(0, 0, 13), (13, -8, 15), (28, -3, 13), (17, 6, 12), (34, -14, 9)]
    return f'<g class="{cls}">' + "".join(f'<circle cx="{x+a*s:g}" cy="{y+b*s:g}" r="{r*s:g}" fill="#f6ead2"/>' for a, b, r in c) + "</g>"


def tent(x, y, s, p, c, d):
    out = f'<g transform="translate({x} {y}) scale({s})">'
    out += '<ellipse cx="6" cy="1" rx="62" ry="8" fill="#000" opacity=".22"/>'
    out += path("M-54 0Q-22 -28 0 -76Q22 -28 54 0Z", c) + path("M8 0Q14 -40 0 -76Q22 -28 54 0Z", d)
    out += path("M-14 0Q-5 -26 0 -50Q6 -26 13 0Z", p["dark"]) + path("M-14 0Q-5 -26 0 -50Q-8 -22 -22 0Z", "#f0d9a6")
    return out + rect(-1, -88, 2, 14, p["wood_d"]) + "</g>"


def fire(x, y, s):
    out = f'<g transform="translate({x} {y}) scale({s})">'
    out += '<rect x="-20" y="-6" width="40" height="7" rx="3" fill="#5b3524" transform="rotate(12)"/><rect x="-20" y="-6" width="40" height="7" rx="3" fill="#432618" transform="rotate(-14)"/>'
    out += path("M-15 -4Q-20 -24 -6 -36Q-6 -26 0 -28Q-3 -46 9 -58Q8 -42 15 -32Q21 -20 14 -4Q0 4 -15 -4Z", "#ee6b2d", 'class="a flame"')
    out += path("M-9 -4Q-12 -17 -3 -26Q0 -20 3 -22Q3 -32 8 -38Q8 -26 11 -20Q13 -10 8 -3Q0 2 -9 -4Z", "#ffc24a", 'class="a flame b"')
    out += path("M-4 -3Q-6 -11 1 -18Q7 -10 4 -3Q0 0 -4 -3Z", "#fff3c4", 'class="a flame b"')
    return out + "</g>"


def creature(x, y, s, kind, p):
    g = f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="2" cy="1" rx="13" ry="3.5" fill="#000" opacity=".28"/>'
    if kind == "skeleton":
        b = "#eee3c4"
        g += rect(-5, -14, 2.6, 14, b) + rect(2.4, -14, 2.6, 14, b) + rect(-1.2, -30, 2.4, 17, b)
        g += "".join(rect(-7, -29 + i * 4.4, 14, 2.2, b) for i in range(3)) + rect(-6, -15, 12, 2.6, b)
        g += path("M-7 -36Q-8 -47 0 -47Q8 -47 7 -36L3 -32H-3Z", b) + '<circle cx="-3" cy="-39.5" r="1.9" fill="#1c2a2a"/><circle cx="3" cy="-39.5" r="1.9" fill="#1c2a2a"/>'
        g += rect(9, -44, 2, 32, "#aebbb8") + rect(6, -20, 8, 2, "#6b4a2c")
    if kind == "demon":
        g += path("M-6 -26Q-22 -50 -32 -38Q-26 -36 -25 -28Q-19 -30 -16 -22ZM6 -26Q22 -50 32 -38Q26 -36 25 -28Q19 -30 16 -22Z", "#6b1a26")
        g += path("M-9 0L-7 -28Q0 -34 7 -28L9 0H3L0 -12L-3 0Z", "#a92c31") + path("M1 -31Q6 -30 7 -28L9 0H3L1 -9Z", "#7b1d29")
        g += path("M-6 -34Q-6 -44 0 -44Q6 -44 6 -34L0 -29Z", "#b93535") + path("M-5 -41Q-12 -44 -10 -53Q-7 -47 -2 -44ZM5 -41Q12 -44 10 -53Q7 -47 2 -44Z", "#eadbb5")
        g += '<circle cx="-2.4" cy="-37" r="1.4" fill="#ffd45c"/><circle cx="2.4" cy="-37" r="1.4" fill="#ffd45c"/>'
    if kind == "mage":
        g += path("M-12 0Q-8 -20 -5 -32H5Q8 -20 12 0Z", "#2f5f86") + path("M2 0Q3 -20 1 -32H5Q8 -20 12 0Z", "#1f4263")
        g += '<circle cy="-35" r="5.4" fill="#efc39b"/>' + path("M-5 -34Q0 -14 5 -34Q0 -30 -5 -34Z", "#f4efe0")
        g += path("M-11 -37Q0 -42 11 -37L3 -44Q2 -56 8 -60Q-4 -58 -4 -44Z", "#2f5f86")
        g += rect(14, -46, 2.2, 46, "#6b4a2c") + '<circle class="glow" cx="15" cy="-49" r="5" fill="#8ff0e0"/>'
    return g + "</g>"


def ship(p):
    out = path("M-62 -4H60Q52 20 38 24H-40Q-56 18 -62 -4Z", p["wood"]) + path("M-62 -4H60L58 3H-60Z", "#d49a56") + path("M-46 24H38Q48 20 54 10H-54Q-50 20 -40 24Z", p["wood_d"])
    out += path("M-62 -4L-64 -20H-38V-4Z", p["wood"]) + rect(-64, -22, 28, 4, "#d49a56")
    out += rect(-4, -98, 4, 96, p["wood_d"]) + rect(30, -72, 3.4, 70, p["wood_d"])
    out += path("M-36 -88H30Q42 -58 30 -30H-36Q-20 -58 -36 -88Z", "#fbeecb") + path("M12 -88H30Q42 -58 30 -30H12Q24 -58 12 -88Z", "#dcc79a")
    # a compass rose on the sail
    out += path("M3 -78L8 -64 22 -59 8 -54 3 -40 -2 -54 -16 -59 -2 -64Z", "#c5303a") + path("M3 -78L8 -64 22 -59 3 -59Z M3 -40L-2 -54 -16 -59 3 -59Z", "#8d1f2e")
    out += path("M36 -68Q62 -44 58 -16L36 -14Z", "#fbeecb") + path("M60 -4L90 -18 60 -8Z", p["wood_d"])
    out += path("M0 -98q9 -4 15 0t13 0l-6 6 6 6q-7 4 -13 0t-15 0z", "#c5303a", 'class="wave"')
    return out


def raven():
    """A post raven with an envelope, facing right."""
    b = "#1d2a31"
    out = path("M-14 0Q-4 -9 10 -5L17 -3 10 0Q2 8 -10 4L-22 6Z", b) + '<circle cx="9" cy="-3.6" r="1.1" fill="#fff"/>'
    out += path("M-6 -2Q-14 -20 -24 -22Q-10 -24 4 -4Z", b, 'class="wing"')
    out += rect(-7, 8, 17, 11, "#fff6de") + '<path d="M-7 8l8.5 6.5L10 8" fill="none" stroke="#c5303a" stroke-width="1.6"/>'
    return out


def hero(p):
    W, H = 1200, 620
    rnd = random.Random(11)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Lukas Lewandowski, QA automation engineer">']
    o.append(f"<style>{CSS}</style><defs>")
    o.append(f'<linearGradient id="s" x2="0" y2="1"><stop stop-color="{p["sky0"]}"/><stop offset=".46" stop-color="{p["sky1"]}"/><stop offset=".78" stop-color="{p["sky2"]}"/><stop offset="1" stop-color="{p["sky3"]}"/></linearGradient>')
    o.append(f'<linearGradient id="w" x2="0" y2="1"><stop stop-color="{p["sea0"]}"/><stop offset=".3" stop-color="{p["sea1"]}"/><stop offset="1" stop-color="{p["sea2"]}"/></linearGradient>')
    o.append(f'<radialGradient id="h"><stop stop-color="{p["halo"]}" stop-opacity=".85"/><stop offset="1" stop-color="{p["halo"]}" stop-opacity="0"/></radialGradient>')
    o.append('<radialGradient id="f"><stop stop-color="#ffb347" stop-opacity=".85"/><stop offset=".5" stop-color="#ff8a3c" stop-opacity=".3"/><stop offset="1" stop-color="#ff8a3c" stop-opacity="0"/></radialGradient></defs>')
    o.append(rect(0, 0, W, 400, "url(#s)"))
    if p["stars"]:
        for i in range(90):
            x, y = rnd.uniform(0, W), rnd.uniform(0, 270)
            o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([.9,1.2,1.7])}" fill="#fff6dc" opacity="{rnd.uniform(.35,.95):.2f}"' + (f' class="tw" style="animation-delay:-{rnd.uniform(0,3):.1f}s"' if i % 4 == 0 else "") + "/>")
    sy = 282 if p["stars"] else 348
    o.append(f'<circle cx="262" cy="{sy}" r="190" fill="url(#h)"/><circle cx="262" cy="{sy}" r="{34 if p["stars"] else 48}" fill="{p["disc"]}"/>')
    if p["stars"]:
        o.append(f'<circle cx="252" cy="{sy-8}" r="6" fill="#d9dcc4"/><circle cx="272" cy="{sy+9}" r="8" fill="#d9dcc4"/><circle cx="270" cy="{sy-15}" r="4" fill="#d9dcc4"/>')
    for x, y, s, d in [(905, 112, 1.15, 0), (1085, 58, .8, -20), (700, 226, .6, -35), (60, 262, .7, -10)]:
        o.append(f'<g class="sail" style="animation-delay:{d}s"><path transform="translate({x} {y}) scale({s})" fill="{p["cloud"]}" opacity=".8" d="M-90 12Q-86 -6 -58 -5Q-46 -28 -16 -20Q6 -38 32 -18Q62 -22 68 0Q92 0 96 12Z"/></g>')
    o.append(ridge([(470, 268, 130), (590, 214, 160), (740, 246, 150), (880, 176, 190), (1050, 226, 170), (1190, 190, 170)], p["far"], p["far_l"], p["snow"], p, True))
    o.append(ridge([(420, 330, 110), (690, 306, 130), (800, 318, 120), (1130, 296, 150)], p["mid"], p["mid_l"], p["snow"], p, False))
    # sea
    o.append(rect(0, 372, 620, 170, "url(#w)"))
    for i in range(15):
        w = 74 - i * 2 + rnd.uniform(-20, 20)
        o.append(rect(262 - w / 2 + rnd.uniform(-10, 10), 377 + i * 8, w, 2.6, p["glint"], f'rx="1.3" class="glint" style="animation-delay:-{rnd.uniform(0,4):.1f}s"'))
    for i in range(16):
        o.append(rect(rnd.uniform(-10, 400), rnd.uniform(392, 500), rnd.uniform(16, 44), 2, p["glint"], 'rx="1" opacity=".28"'))
    # land, back to front
    o.append(path("M290 462Q340 400 420 388Q460 378 500 378Q620 352 760 372Q900 330 1040 340Q1130 342 1200 360V620H290Z", p["hill0"]))
    for x, y, s in [(498, 384, .55), (520, 382, .7), (545, 380, .55), (722, 376, .6), (742, 376, .75), (766, 374, .6), (1176, 366, .8), (1152, 362, .6)]:
        o.append(pine(x, y, s, p))
    o.append(path("M215 500Q270 482 310 456Q380 416 470 424Q620 400 760 430Q860 380 1000 380Q1120 380 1200 410V620H215Z", p["hill1"]))
    o.append(castle(1012, 398, p))
    # the raven post
    o.append(tower(430, 434, 38, 120, p, "wall", 66, [(-2, 20), (-2, 58)]) + flag(430, 252, p, "#c5303a", .8))
    o.append(rect(404, 352, 14, 4, p["wood_d"]) + rect(446, 352, 18, 4, p["wood_d"]) + path("M446 356l14 0-14 12z", p["wood_d"]))
    o.append(poly([(449, 434), (449, 404), (468, 388), (490, 404), (490, 434)], p["wall_d"]) + poly([(442, 408), (466, 382), (496, 408)], p["roof_d"]) + rect(460, 414, 13, 20, p["wood_d"]))
    # the gate
    o.append(rect(560, 386, 100, 56, p["wall"]) + rect(560, 386, 100, 5, p["wall_l"]) + battlements(560, 386, 100, 7, p, p["wall"]))
    o.append(path("M588 442V412a22 22 0 0 1 44 0V442Z", p["dark"]))
    o.append("".join(rect(593 + i * 8.5, 388, 2.4, 22 + 4 * (i % 2), p["iron_l"]) for i in range(5)) + rect(589, 401, 42, 2.2, p["iron_l"]))
    o.append(tower(552, 446, 34, 84, p, "wall", None, [(-2, 26)]) + tower(668, 446, 34, 84, p, "wall", None, [(-2, 26)]))
    for lx in (578, 642):
        o.append(f'<circle class="glow" cx="{lx}" cy="414" r="20" fill="url(#f)"/><circle cx="{lx}" cy="414" r="3.4" fill="#ffd06a"/>')
    # road and foreground
    o.append(path("M0 512Q150 478 330 486Q440 448 600 456Q800 440 920 456Q1060 440 1200 462V620H0Z", p["hill2"]))
    o.append(path("M0 590Q120 566 330 584Q470 598 620 612Q900 572 1200 588V620H0Z", p["hill3"]))
    o.append(path("M592 442H630Q640 478 596 508Q520 552 556 620H700Q640 556 690 516Q736 476 640 442Z", p["road"]))
    o.append(path("M640 442Q736 476 690 516Q640 556 700 620H684Q626 556 676 514Q716 478 630 442Z", p["road_d"]))
    for x, y, s in [(24, 540, 1.1), (62, 556, 1.35), (1172, 548, 1.5), (1128, 560, 1.15), (1090, 556, .9), (500, 494, .8), (478, 500, .65)]:
        o.append(pine(x, y, s, p))
    # knights sent through the gate
    for i, (x, y, s) in enumerate([(618, 480, .72), (652, 512, .92), (612, 556, 1.18)]):
        o.append(knight(x, y, s, p, "#c5303a", i))
    # the encampment
    o.append(tent(150, 562, .95, p, "#b4553d", "#7c3431") + tent(372, 556, .8, p, "#3d7f86", "#28575f"))
    o.append(f'<circle class="glow" cx="262" cy="548" r="120" fill="url(#f)" opacity="{p["glow"]}"/><g opacity="{p["glow"]}"><circle cx="262" cy="548" r="105" fill="url(#f)"/></g>')
    o.append(creature(212, 566, 1.1, "skeleton", p) + creature(312, 566, 1.12, "mage", p) + creature(243, 556, .95, "demon", p) + fire(272, 574, .85))
    # the cannon and its shot
    o.append(cannon(816, 552, p))
    o.append(f'<g class="bx"><g class="by ball"><circle cx="860" cy="488" r="7.5" fill="{p["iron"]}"/><circle cx="857.6" cy="485.5" r="2.2" fill="{p["iron_l"]}"/></g></g>')
    o.append(smoke(862, 486, "puff", 1) + smoke(1000, 362, "hit", 1))
    # ship and raven
    o.append(f'<g transform="translate(118 432) scale(.82)"><g class="ship">{ship(p)}</g></g>' + rect(66, 450, 106, 3, p["glint"], 'rx="1.5" opacity=".5"'))
    o.append(f'<g class="rx"><g class="ry"><g transform="translate(394 338)">{raven()}</g></g></g>')
    # names of the places
    o.append(ribbon(122, 466, "Travel Memory", p) + ribbon(432, 446, "DevMail", p) + ribbon(610, 292, "Claude picks the tests", p, 21))
    o.append(ribbon(1034, 432, "Cannon Castle Crusher", p) + ribbon(262, 578, "Agentholm", p))
    # the title
    o.append(text("Lukas Lewandowski", 48, 104, 92, p["ink"], TITLE))
    o.append(text("QA automation engineer in Switzerland.", 52, 148, 30, p["sub"]) + text("I test payments, build with Claude and make games.", 52, 182, 30, p["sub"]))
    return "".join(o) + "</svg>"


SPECS = ["login", "checkout", "roles", "export", "refund", "invoice", "search", "webhook", "sign-up", "report"]
CHOSEN = {"checkout", "refund", "webhook"}


def selector():
    """How the CI job works: a diff goes in, a few specs come out."""
    W, H = 1200, 330
    css = """
.go{animation:up 9s ease-in-out -3.4s infinite}.lit{animation:lit 9s ease-in-out -3.4s infinite}
.orb{animation:orb 9s ease-in-out -3.4s infinite}.ray{animation:ray 9s ease-in-out -3.4s infinite}
@keyframes up{0%,24%{transform:none}32%,94%{transform:translateY(-12px)}to{transform:none}}
@keyframes lit{0%,24%{opacity:0}30%,94%{opacity:1}to{opacity:0}}
@keyframes orb{0%,8%{opacity:.35}22%,94%{opacity:1}to{opacity:.35}}
@keyframes ray{0%,16%{opacity:0}26%,40%{opacity:.5}60%,to{opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.go{transform:translateY(-12px)}.ray{opacity:.3}}
"""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Claude reads a diff and picks three of ten end-to-end specs"><style>{css}</style>']
    o.append('<defs><radialGradient id="g"><stop stop-color="#ffe09a" stop-opacity=".9"/><stop offset="1" stop-color="#ffe09a" stop-opacity="0"/></radialGradient><linearGradient id="r"><stop stop-color="#ffe09a" stop-opacity=".7"/><stop offset="1" stop-color="#ffe09a" stop-opacity="0"/></linearGradient></defs>')
    o.append(rect(0, 0, W, H, "#1b525c") + path("M0 268Q300 250 620 262T1200 256V330H0Z", "#123c45"))
    # the scroll with the diff
    o.append('<ellipse cx="160" cy="278" rx="112" ry="9" fill="#000" opacity=".25"/>')
    o.append(rect(66, 62, 188, 206, "#f6e6bd") + rect(236, 62, 18, 206, "#dcc592"))
    for y in (52, 260):
        o.append(f'<rect x="52" y="{y}" width="216" height="20" rx="10" fill="#cfae72"/><rect x="52" y="{y}" width="216" height="8" rx="4" fill="#ecd39b"/><circle cx="52" cy="{y+10}" r="12" fill="#8a5a34"/><circle cx="268" cy="{y+10}" r="12" fill="#6e4528"/>')
    o.append(text("refund.ts", 84, 104, 27, "#33241b"))
    for i, (sign, w, c) in enumerate([(" ", 118, "#c9b382"), ("-", 96, "#c5303a"), ("+", 126, "#3f7d4d"), ("+", 84, "#3f7d4d"), (" ", 106, "#c9b382"), ("+", 112, "#3f7d4d")]):
        y = 126 + i * 21
        if sign != " ":
            o.append(text(sign, 82, y + 9, 24, c))
        o.append(f'<rect x="100" y="{y}" width="{w}" height="7" rx="3.5" fill="{c}" opacity="{.75 if sign != " " else 1}"/>')
    # the seer who reads it
    o.append('<circle class="orb" cx="438" cy="142" r="92" fill="url(#g)"/><ellipse cx="392" cy="278" rx="70" ry="9" fill="#000" opacity=".25"/>')
    o.append(path("M326 276Q338 176 362 124Q384 84 412 122Q438 178 452 276Z", "#b52f3a") + path("M396 276Q404 180 398 104Q408 108 414 124Q438 178 452 276Z", "#7e1f30"))
    o.append(path("M356 138Q360 88 388 82Q420 86 420 138Q406 158 388 158Q368 156 356 138Z", "#c93b43") + path("M368 134Q370 104 390 102Q412 106 411 134Q402 150 390 150Q376 148 368 134Z", "#2a1720"))
    o.append('<circle cx="385" cy="126" r="3.2" fill="#ffe09a"/><circle cx="401" cy="126" r="3.2" fill="#ffe09a"/>')
    o.append(path("M344 176Q372 204 424 176L430 194Q380 224 338 196Z", "#d8a546") + path("M404 184Q428 180 436 166L446 176Q438 200 410 206Z", "#c93b43"))
    o.append('<circle cx="444" cy="146" r="23" fill="#f3b64a"/><circle class="orb" cx="444" cy="146" r="23" fill="#ffe7a6"/><circle cx="437" cy="138" r="6" fill="#fff" opacity=".9"/>')
    o.append(poly([(470, 138), (1160, 40), (1160, 250), (470, 154)], "url(#r)", 'class="ray"'))
    # ten shields, three of them raised
    for i, name in enumerate(SPECS):
        x, y = 586 + (i % 5) * 132, 56 + (i // 5) * 128
        on = name in CHOSEN
        shape = f"M{x-34} {y}Q{x} {y+9} {x+34} {y}V{y+36}Q{x+30} {y+64} {x} {y+78}Q{x-30} {y+64} {x-34} {y+36}Z"
        half = f"M{x} {y+4.5}Q{x+18} {y+4} {x+34} {y}V{y+36}Q{x+30} {y+64} {x} {y+78}Z"
        base = path(shape, "#4b7f86", 'stroke="#6c9ba0" stroke-width="3"') + path(half, "#3a6a72")
        if on:
            lit = path(shape, "#c5303a", 'stroke="#ffd98a" stroke-width="4"') + path(half, "#93202f") + f'<path d="M{x-14} {y+36}l10 12 19-24" fill="none" stroke="#fff6de" stroke-width="6.5"/>'
            o.append(f'<g class="go">{base}<g class="lit">{lit}</g></g>')
        else:
            o.append(base)
        o.append(text(name, x, y + 101, 24, "#fff6de" if on else "#a9c8c8", anchor="middle"))
    return "".join(o) + "</svg>"


for name, svg in {"realm-day": hero(DAY), "realm-night": hero(NIGHT), "test-picker": selector()}.items():
    out = ROOT / "assets" / f"{name}.svg"
    out.write_text(svg)
    print(out.name, f"{len(svg)/1024:.0f} KB")
