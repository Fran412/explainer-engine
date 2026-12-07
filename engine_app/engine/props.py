"""Prop library. Every prop is f(cx, cy, s, label, t) -> svg, centred on (cx, cy).

s = scale (1.0 is roughly a 100px box), label = optional caption, t = seconds.
Props may animate themselves using t. Add new props by writing a function and
registering it in PROPS with a one-line description in PROP_DOC.
"""
import math
from .gfx import *


def _lab(cx, cy, s, label, dy=68):
    if not label:
        return ""
    return txt(cx, cy + dy * s, label, min(19, 13 * s + 3))


def building(cx, cy, s, label="", t=0):
    o = rect(cx - 38 * s, cy - 55 * s, 76 * s, 110 * s, PANEL2)
    for r in range(3):
        for c in range(3):
            lit = (int(t * 1.5) + r * 3 + c) % 7 == 0
            o += rect(cx - 28 * s + c * 21 * s, cy - 42 * s + r * 26 * s, 12 * s, 16 * s, ORG if lit else DARK, INK, 2)
    o += rect(cx - 9 * s, cy + 30 * s, 18 * s, 25 * s, DARK, INK, 2)
    return o + _lab(cx, cy, s, label, 74)


def chip(cx, cy, s, label="", t=0):
    o = ""
    for i in range(4):
        d = -24 * s + i * 16 * s
        o += line(cx + d, cy - 44 * s, cx + d, cy - 34 * s) + line(cx + d, cy + 34 * s, cx + d, cy + 44 * s)
        o += line(cx - 44 * s, cy + d, cx - 34 * s, cy + d) + line(cx + 34 * s, cy + d, cx + 44 * s, cy + d)
    o += rect(cx - 34 * s, cy - 34 * s, 68 * s, 68 * s, PANEL)
    o += rect(cx - 16 * s, cy - 16 * s, 32 * s, 32 * s, ORG, EDGE, 2)
    return o + _lab(cx, cy, s, label, 62)


def bolt(cx, cy, s, label="", t=0):
    f = 1 if int(t * 6) % 5 else 0.55
    o = poly([(cx, cy - 40 * s), (cx - 22 * s, cy + 6 * s), (cx - 3 * s, cy + 6 * s), (cx - 11 * s, cy + 40 * s),
              (cx + 22 * s, cy - 10 * s), (cx + 3 * s, cy - 10 * s)], ORG, EDGE, 3)
    return grp(o, alpha=f) + _lab(cx, cy, s, label, 56)


def coin(cx, cy, s, label="", t=0):
    return circ(cx, cy, 20 * s, ORG, EDGE, 3) + txt(cx, cy + 8 * s, "$", 24 * s, INK) + _lab(cx, cy, s, label, 36)


def moneybag(cx, cy, s, label="", t=0):
    o = circ(cx, cy + 8 * s, 34 * s, ORG, EDGE) + rect(cx - 12 * s, cy - 40 * s, 24 * s, 16 * s, ORG, EDGE)
    return o + txt(cx, cy + 20 * s, "$", 36 * s, INK) + _lab(cx, cy, s, label, 58)


def stackcoins(cx, cy, s, label="", t=0):
    o = ""
    for i in range(5):
        o += rect(cx - 34 * s, cy + 36 * s - i * 14 * s, 68 * s, 12 * s, ORG, EDGE, 3)
    return o + _lab(cx, cy, s, label, 62)


def eye(cx, cy, s, label="", t=0):
    d = f"M{cx-48*s} {cy} Q{cx} {cy-38*s} {cx+48*s} {cy} Q{cx} {cy+38*s} {cx-48*s} {cy} Z"
    px = 6 * s * math.sin(t * 1.6)
    return (path(d, DARK) + circ(cx + px, cy, 16 * s, ORG, EDGE, 3) + circ(cx + px, cy, 7 * s, DARK, DARK, 1)
            + _lab(cx, cy, s, label, 52))


def magnifier(cx, cy, s, label="", t=0):
    o = line(cx + 18 * s, cy + 18 * s, cx + 52 * s, cy + 52 * s, INK, 9)
    o += circ(cx - 6 * s, cy - 6 * s, 34 * s, PANEL2)
    if label:
        o += txt(cx - 6 * s, cy - 1 * s, label, 15 * s)
    return o


def cloud(cx, cy, s, label="", t=0):
    o = circ(cx - 32 * s, cy + 6 * s, 24 * s, PANEL) + circ(cx, cy - 12 * s, 32 * s, PANEL) + circ(cx + 34 * s, cy + 6 * s, 24 * s, PANEL)
    o += rect(cx - 32 * s, cy + 4 * s, 66 * s, 26 * s, PANEL, PANEL, 1)
    return o + _lab(cx, cy, s, label, 56)


def document(cx, cy, s, label="", t=0):
    o = rect(cx - 36 * s, cy - 48 * s, 72 * s, 96 * s, PANEL2) + rect(cx - 36 * s, cy - 48 * s, 72 * s, 16 * s, ORG, EDGE, 3)
    for i in range(4):
        o += line(cx - 24 * s, cy - 14 * s + i * 16 * s, cx + 24 * s, cy - 14 * s + i * 16 * s, INK, 3)
    return o + _lab(cx, cy, s, label, 66)


def newspaper(cx, cy, s, label="", t=0):
    o = rect(cx - 52 * s, cy - 44 * s, 104 * s, 88 * s, PANEL2) + rect(cx - 44 * s, cy - 36 * s, 88 * s, 18 * s, ORG, EDGE, 3)
    for i in range(3):
        o += line(cx - 44 * s, cy - 4 * s + i * 16 * s, cx + 44 * s, cy - 4 * s + i * 16 * s, INK, 3)
    return o + _lab(cx, cy, s, label, 62)


def globe(cx, cy, s, label="", t=0):
    o = circ(cx, cy, 46 * s, PANEL2)
    o += poly([(cx - 22 * s, cy - 24 * s), (cx + 4 * s, cy - 32 * s), (cx + 8 * s, cy - 8 * s), (cx - 14 * s, cy - 2 * s)], ORG, EDGE, 2)
    o += poly([(cx + 14 * s, cy + 4 * s), (cx + 34 * s, cy - 2 * s), (cx + 30 * s, cy + 24 * s), (cx + 14 * s, cy + 22 * s)], ORG, EDGE, 2)
    o += line(cx - 46 * s, cy, cx + 46 * s, cy, INK, 2)
    return o + _lab(cx, cy, s, label, 62)


def rocket(cx, cy, s, label="", t=0):
    dx = 1.5 * s * math.sin(t * 38)
    tip = cy + (64 + 12 * abs(math.sin(t * 27))) * s
    o = poly([(cx, cy - 56 * s), (cx - 20 * s, cy - 24 * s), (cx + 20 * s, cy - 24 * s)], ORG, EDGE, 3)
    o += rect(cx - 20 * s, cy - 24 * s, 40 * s, 62 * s, PANEL) + circ(cx, cy - 6 * s, 9 * s, PANEL2, INK, 3)
    o += poly([(cx - 20 * s, cy + 14 * s), (cx - 38 * s, cy + 40 * s), (cx - 20 * s, cy + 38 * s)], ORG, EDGE, 3)
    o += poly([(cx + 20 * s, cy + 14 * s), (cx + 38 * s, cy + 40 * s), (cx + 20 * s, cy + 38 * s)], ORG, EDGE, 3)
    o += poly([(cx - 10 * s, cy + 38 * s), (cx, tip), (cx + 10 * s, cy + 38 * s)], ORG, EDGE, 2)
    return grp(o, dx=dx) + _lab(cx, cy, s, label, 84)


def trophy(cx, cy, s, label="", t=0):
    o = poly([(cx - 34 * s, cy - 44 * s), (cx + 34 * s, cy - 44 * s), (cx + 26 * s, cy + 6 * s), (cx - 26 * s, cy + 6 * s)], ORG, EDGE)
    o += line(cx - 34 * s, cy - 34 * s, cx - 52 * s, cy - 34 * s) + line(cx - 52 * s, cy - 34 * s, cx - 42 * s, cy - 10 * s)
    o += line(cx + 34 * s, cy - 34 * s, cx + 52 * s, cy - 34 * s) + line(cx + 52 * s, cy - 34 * s, cx + 42 * s, cy - 10 * s)
    o += rect(cx - 7 * s, cy + 6 * s, 14 * s, 26 * s, ORG, EDGE, 3) + rect(cx - 26 * s, cy + 32 * s, 52 * s, 12 * s, ORG, EDGE, 3)
    return o + _lab(cx, cy, s, label, 64)


def scale(cx, cy, s, label="", t=0):
    ang = 7 * math.sin(t * 1.2)
    beam = line(cx - 56 * s, cy - 20 * s, cx + 56 * s, cy - 20 * s) + poly([(cx - 62 * s, cy - 2 * s), (cx - 38 * s, cy - 2 * s), (cx - 44 * s, cy + 12 * s), (cx - 56 * s, cy + 12 * s)], ORG, EDGE, 3)
    beam += poly([(cx + 38 * s, cy - 2 * s), (cx + 62 * s, cy - 2 * s), (cx + 56 * s, cy + 12 * s), (cx + 44 * s, cy + 12 * s)], PANEL, INK, 3)
    o = line(cx, cy - 20 * s, cx, cy + 40 * s) + rect(cx - 24 * s, cy + 40 * s, 48 * s, 10 * s, PANEL)
    return o + grp(beam, rot=ang, cx=cx, cy=cy - 20 * s) + _lab(cx, cy, s, label, 70)


def datacentre(cx, cy, s, label="", t=0):
    o = ""
    for i in range(3):
        x = cx - 66 * s + i * 46 * s
        o += rect(x, cy - 52 * s, 40 * s, 104 * s, PANEL2)
        for k in range(4):
            lit = (int(t * 3) + i + k) % 3 == 0
            o += circ(x + 10 * s, cy - 36 * s + k * 24 * s, 4 * s, ORG if lit else DARK, INK, 2)
            o += line(x + 18 * s, cy - 36 * s + k * 24 * s, x + 34 * s, cy - 36 * s + k * 24 * s, INK, 2)
    return o + _lab(cx, cy, s, label, 68)


def laptop(cx, cy, s, label="", t=0):
    o = rect(cx - 46 * s, cy - 38 * s, 92 * s, 60 * s, PANEL2) + poly([(cx - 58 * s, cy + 22 * s), (cx + 58 * s, cy + 22 * s), (cx + 66 * s, cy + 36 * s), (cx - 66 * s, cy + 36 * s)], PANEL)
    o += poly([(cx - 34 * s, cy + 10 * s), (cx - 14 * s, cy - 6 * s), (cx + 4 * s, cy), (cx + 36 * s, cy - 24 * s)], "none", ORG, 4, False)
    return o + _lab(cx, cy, s, label, 62)


def phone(cx, cy, s, label="", t=0):
    o = rect(cx - 26 * s, cy - 46 * s, 52 * s, 92 * s, PANEL2) + rect(cx - 20 * s, cy - 36 * s, 40 * s, 62 * s, PANEL)
    o += circ(cx, cy + 36 * s, 4 * s, DARK, INK, 2)
    b = 1 if int(t * 2) % 2 else 0.4
    return o + grp(circ(cx + 22 * s, cy - 46 * s, 9 * s, ORG, EDGE, 2), alpha=b) + _lab(cx, cy, s, label, 66)


def bank(cx, cy, s, label="", t=0):
    o = rect(cx - 52 * s, cy + 30 * s, 104 * s, 14 * s, PANEL) + poly([(cx - 56 * s, cy - 24 * s), (cx, cy - 56 * s), (cx + 56 * s, cy - 24 * s)], PANEL2)
    for i in range(5):
        o += rect(cx - 44 * s + i * 20 * s, cy - 18 * s, 12 * s, 48 * s, PANEL)
    return o + _lab(cx, cy, s, label, 66)


def house(cx, cy, s, label="", t=0):
    o = rect(cx - 40 * s, cy - 10 * s, 80 * s, 56 * s, PANEL2) + poly([(cx - 50 * s, cy - 10 * s), (cx, cy - 52 * s), (cx + 50 * s, cy - 10 * s)], ORG, EDGE, 3)
    o += rect(cx - 10 * s, cy + 16 * s, 20 * s, 30 * s, DARK, INK, 3)
    return o + _lab(cx, cy, s, label, 66)


def car(cx, cy, s, label="", t=0):
    o = rect(cx - 56 * s, cy - 4 * s, 112 * s, 32 * s, ORG, EDGE, 3) + poly([(cx - 30 * s, cy - 4 * s), (cx - 16 * s, cy - 30 * s), (cx + 24 * s, cy - 30 * s), (cx + 40 * s, cy - 4 * s)], PANEL, INK, 3)
    o += circ(cx - 32 * s, cy + 30 * s, 12 * s, DARK) + circ(cx + 32 * s, cy + 30 * s, 12 * s, DARK)
    return o + _lab(cx, cy, s, label, 58)


def factory(cx, cy, s, label="", t=0):
    o = rect(cx - 52 * s, cy - 6 * s, 104 * s, 52 * s, PANEL2) + rect(cx - 40 * s, cy - 40 * s, 14 * s, 36 * s, PANEL) + rect(cx - 14 * s, cy - 30 * s, 14 * s, 26 * s, PANEL)
    for k in range(3):
        q = (t * 28 + k * 22) % 66
        o += grp(circ(cx - 33 * s + q * 0.2 * s, cy - 48 * s - q * s, (5 + q / 9) * s, PANEL3, INK, 2), alpha=1 - q / 66)
    return o + _lab(cx, cy, s, label, 62)


def clock(cx, cy, s, label="", t=0):
    o = circ(cx, cy, 46 * s, PANEL2)
    a = t * 1.4
    o += line(cx, cy, cx + 30 * s * math.sin(a), cy - 30 * s * math.cos(a), INK, 5)
    o += line(cx, cy, cx + 20 * s * math.sin(a / 12), cy - 20 * s * math.cos(a / 12), ORG, 6)
    return o + _lab(cx, cy, s, label, 62)


def lightbulb(cx, cy, s, label="", t=0):
    o = ""
    for k in range(8):
        a = k * math.pi / 4
        o += line(cx + 52 * s * math.cos(a), cy - 10 * s + 52 * s * math.sin(a), cx + 66 * s * math.cos(a), cy - 10 * s + 66 * s * math.sin(a), ORG, 4)
    o += circ(cx, cy - 10 * s, 38 * s, ORG, EDGE) + rect(cx - 16 * s, cy + 26 * s, 32 * s, 22 * s, PANEL) + line(cx - 12 * s, cy + 56 * s, cx + 12 * s, cy + 56 * s)
    return grp(o, s=1 + 0.03 * math.sin(t * 4), cx=cx, cy=cy) + _lab(cx, cy, s, label, 80)


def gear(cx, cy, s, label="", t=0):
    pts = []
    for k in range(16):
        r = 46 * s if k % 2 == 0 else 36 * s
        a = k * math.pi / 8 + t * 0.9
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return poly(pts, PANEL) + circ(cx, cy, 14 * s, ORG, EDGE, 3) + _lab(cx, cy, s, label, 62)


def shield(cx, cy, s, label="", t=0):
    o = poly([(cx - 40 * s, cy - 40 * s), (cx + 40 * s, cy - 40 * s), (cx + 40 * s, cy + 8 * s), (cx, cy + 50 * s), (cx - 40 * s, cy + 8 * s)], PANEL2)
    o += poly([(cx - 16 * s, cy), (cx - 4 * s, cy + 14 * s), (cx + 20 * s, cy - 16 * s)], "none", ORG, 6, False)
    return o + _lab(cx, cy, s, label, 66)


def lock(cx, cy, s, label="", t=0):
    o = path(f"M{cx-18*s} {cy-6*s} V{cy-24*s} A{18*s} {18*s} 0 0 1 {cx+18*s} {cy-24*s} V{cy-6*s}", "none", INK, 6)
    o += rect(cx - 32 * s, cy - 8 * s, 64 * s, 50 * s, ORG, EDGE) + circ(cx, cy + 16 * s, 6 * s, DARK, DARK, 1)
    return o + _lab(cx, cy, s, label, 62)


def question(cx, cy, s, label="", t=0):
    b = 1 + 0.06 * math.sin(t * 4)
    return grp(txt(cx, cy + 30 * s, "?", 110 * s, ORG), s=b, cx=cx, cy=cy) + _lab(cx, cy, s, label, 60)


def exclaim(cx, cy, s, label="", t=0):
    b = 1 + 0.06 * math.sin(t * 5)
    return grp(txt(cx, cy + 30 * s, "!", 110 * s, ORG), s=b, cx=cx, cy=cy) + _lab(cx, cy, s, label, 60)


def check(cx, cy, s, label="", t=0):
    o = circ(cx, cy, 44 * s, PANEL2) + poly([(cx - 22 * s, cy), (cx - 6 * s, cy + 18 * s), (cx + 24 * s, cy - 20 * s)], "none", ORG, 9, False)
    return o + _lab(cx, cy, s, label, 62)


def cross(cx, cy, s, label="", t=0):
    o = circ(cx, cy, 44 * s, PANEL2) + line(cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s, ORG, 9) + line(cx + 22 * s, cy - 22 * s, cx - 22 * s, cy + 22 * s, ORG, 9)
    return o + _lab(cx, cy, s, label, 62)


def fire(cx, cy, s, label="", t=0):
    f = 1 + 0.12 * math.sin(t * 13)
    o = poly([(cx, cy - 52 * s * f), (cx + 30 * s, cy - 6 * s), (cx + 22 * s, cy + 34 * s), (cx - 22 * s, cy + 34 * s), (cx - 30 * s, cy - 6 * s)], ORG, EDGE)
    o += poly([(cx, cy - 14 * s), (cx + 12 * s, cy + 8 * s), (cx + 8 * s, cy + 30 * s), (cx - 8 * s, cy + 30 * s), (cx - 12 * s, cy + 8 * s)], INK, INK, 2)
    return o + _lab(cx, cy, s, label, 56)


def heart(cx, cy, s, label="", t=0):
    d = (f"M{cx} {cy+40*s} C{cx-62*s} {cy-2*s} {cx-34*s} {cy-48*s} {cx} {cy-16*s} "
         f"C{cx+34*s} {cy-48*s} {cx+62*s} {cy-2*s} {cx} {cy+40*s} Z")
    b = 1 + 0.07 * abs(math.sin(t * 3))
    return grp(path(d, ORG, EDGE), s=b, cx=cx, cy=cy) + _lab(cx, cy, s, label, 62)


def balloon(cx, cy, s, label="", t=0):
    b = 1 + 0.05 * math.sin(t * 2.5)
    o = circ(cx, cy - 8 * s, 42 * s, ORG, EDGE) + line(cx, cy + 34 * s, cx + 6 * s, cy + 70 * s)
    return grp(o, s=b, cx=cx, cy=cy) + (txt(cx, cy - 2 * s, label, 14 * s) if label else "")


def tag(cx, cy, s, label="", t=0):
    o = poly([(cx - 52 * s, cy), (cx - 28 * s, cy - 28 * s), (cx + 52 * s, cy - 28 * s), (cx + 52 * s, cy + 28 * s), (cx - 28 * s, cy + 28 * s)], ORG, EDGE)
    o += circ(cx - 32 * s, cy, 5 * s, DARK, DARK, 1)
    return o + (txt(cx + 8 * s, cy + 7 * s, label, 18 * s) if label else "")


def calendar(cx, cy, s, label="", t=0):
    o = rect(cx - 44 * s, cy - 40 * s, 88 * s, 84 * s, PANEL2) + rect(cx - 44 * s, cy - 40 * s, 88 * s, 22 * s, ORG, EDGE, 3)
    return o + (txt(cx, cy + 20 * s, label, 22 * s) if label else "")


def person(cx, cy, s, label="", t=0):
    o = circ(cx, cy - 36 * s, 18 * s, SOFT, INK, 3)
    o += poly([(cx - 24 * s, cy + 44 * s), (cx - 27 * s, cy - 6 * s), (cx - 14 * s, cy - 16 * s), (cx + 14 * s, cy - 16 * s), (cx + 27 * s, cy - 6 * s), (cx + 24 * s, cy + 44 * s)], SOFT, INK, 3)
    return o + _lab(cx, cy, s, label, 66)


def crane(cx, cy, s, label="", t=0):
    sw = math.sin(t * 2.4)
    ex, ey = cx + 30 * s + 14 * s * sw, cy - 40 * s + 50 * s
    o = line(cx - 30 * s, cy + 50 * s, cx - 30 * s, cy - 50 * s, INK, 6) + line(cx - 50 * s, cy - 50 * s, cx + 56 * s, cy - 50 * s, INK, 6)
    o += line(cx + 30 * s, cy - 50 * s, ex, ey, INK, 3) + rect(ex - 18 * s, ey, 36 * s, 24 * s, ORG, EDGE, 3)
    return o + _lab(cx, cy, s, label, 70)


def email(cx, cy, s, label="", t=0):
    o = rect(cx - 48 * s, cy - 32 * s, 96 * s, 64 * s, PANEL2)
    o += line(cx - 48 * s, cy - 32 * s, cx, cy + 6 * s, INK, 3) + line(cx + 48 * s, cy - 32 * s, cx, cy + 6 * s, INK, 3)
    b = 1 + 0.15 * math.sin(t * 5)
    o += grp(circ(cx + 44 * s, cy - 32 * s, 9 * s, ORG, EDGE, 2), s=b, cx=cx + 44 * s, cy=cy - 32 * s)
    return o + _lab(cx, cy, s, label, 58)


def spreadsheet(cx, cy, s, label="", t=0):
    o = ""
    fill = int(t * 3) % 17
    for r in range(4):
        for c in range(4):
            idx = r * 4 + c
            o += rect(cx - 44 * s + c * 22 * s, cy - 40 * s + r * 20 * s, 22 * s, 20 * s, ORG if idx < fill else (PANEL3 if r == 0 else PANEL2), INK, 2)
    return o + _lab(cx, cy, s, label, 62)


def node(cx, cy, s, label="node", t=0):
    glow = 0.5 + 0.5 * math.sin(t * 3)
    o = grp(rect(cx - 50 * s, cy - 28 * s, 100 * s, 56 * s, ORG, EDGE, 3), alpha=0.25 + 0.2 * glow, s=1.06, cx=cx, cy=cy)
    o += rect(cx - 46 * s, cy - 26 * s, 92 * s, 52 * s, PANEL)
    o += circ(cx - 50 * s, cy, 6 * s, ORG, EDGE, 2) + circ(cx + 50 * s, cy, 6 * s, ORG, EDGE, 2)
    return o + txt(cx, cy + 5 * s, label, min(17 * s, 120 / max(len(label), 1) * s * 1.4))


def chat(cx, cy, s, label="", t=0):
    o = poly([(cx - 46 * s, cy - 34 * s), (cx + 46 * s, cy - 34 * s), (cx + 46 * s, cy + 22 * s), (cx - 14 * s, cy + 22 * s), (cx - 30 * s, cy + 42 * s), (cx - 28 * s, cy + 22 * s), (cx - 46 * s, cy + 22 * s)], PANEL2)
    for i in range(3):
        o += circ(cx - 18 * s + i * 18 * s, cy - 6 * s, 5 * s, ORG if int(t * 3) % 3 == i else INK, INK, 1)
    return o + _lab(cx, cy, s, label, 64)


def robot(cx, cy, s, label="", t=0):
    blink = 1 if int(t * 2) % 7 else 0.2
    o = line(cx, cy - 34 * s, cx, cy - 50 * s, INK, 4) + circ(cx, cy - 54 * s, 6 * s, ORG, EDGE, 2)
    o += rect(cx - 36 * s, cy - 34 * s, 72 * s, 58 * s, PANEL) + rect(cx - 22 * s, cy + 24 * s, 44 * s, 22 * s, PANEL2)
    o += grp(circ(cx - 14 * s, cy - 12 * s, 7 * s, ORG, EDGE, 2) + circ(cx + 14 * s, cy - 12 * s, 7 * s, ORG, EDGE, 2), alpha=blink)
    o += line(cx - 14 * s, cy + 8 * s, cx + 14 * s, cy + 8 * s, INK, 3)
    return o + _lab(cx, cy, s, label, 66)


# ---------------------------------------------------------------------------------------------------------------
# Character kit. Pale line-art people with ONE orange accent item each. Every character accepts an optional
# mood: neutral | happy | worried | shocked (spec: {"prop": "doctor", "mood": "shocked"}). They animate on their own.
# ---------------------------------------------------------------------------------------------------------------
MOODS = ["neutral", "happy", "worried", "shocked"]
FACE = "#16161a"
WHITE = "#fbfbfb"


def _p(d, col=FACE, w=2.2, fill="none"):
    return (f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{w:.2f}" stroke-linecap="round"'
            f' stroke-linejoin="round"/>')


def _mood(m):
    return m if m in MOODS else "neutral"


def _face(x, y, r, mood, t):
    """Simple expressive face on a head of radius r centred (x, y)."""
    ex, ey = r * 0.38, y - r * 0.08
    w = max(1.4, r * 0.11)
    blink = (t * 1.0) % 3.4 > 3.28
    o = ""
    if mood == "happy":
        for sx in (-1, 1):
            o += _p(f"M{x + sx * ex - r * 0.17:.1f} {ey + r * 0.06:.1f} Q{x + sx * ex:.1f} {ey - r * 0.2:.1f} {x + sx * ex + r * 0.17:.1f} {ey + r * 0.06:.1f}", FACE, w)
        o += _p(f"M{x - r * 0.4:.1f} {y + r * 0.28:.1f} Q{x:.1f} {y + r * 0.78:.1f} {x + r * 0.4:.1f} {y + r * 0.28:.1f} Z", FACE, w * 0.8, FACE)
    elif mood == "shocked":
        for sx in (-1, 1):
            o += f'<circle cx="{x + sx * ex:.1f}" cy="{ey:.1f}" r="{r * 0.2:.1f}" fill="#ffffff" stroke="{FACE}" stroke-width="{w * 0.8:.2f}"/>'
            o += f'<circle cx="{x + sx * ex:.1f}" cy="{ey:.1f}" r="{r * 0.08:.1f}" fill="{FACE}"/>'
        mo = r * (0.16 + 0.05 * math.sin(t * 14))
        o += f'<ellipse cx="{x:.1f}" cy="{y + r * 0.5:.1f}" rx="{mo * 0.85:.1f}" ry="{mo * 1.25:.1f}" fill="{FACE}"/>'
    elif mood == "worried":
        for sx in (-1, 1):
            if blink:
                o += _p(f"M{x + sx * ex - r * 0.12:.1f} {ey:.1f} L{x + sx * ex + r * 0.12:.1f} {ey:.1f}", FACE, w)
            else:
                o += f'<circle cx="{x + sx * ex:.1f}" cy="{ey:.1f}" r="{r * 0.095:.1f}" fill="{FACE}"/>'
            o += _p(f"M{x + sx * ex + sx * r * 0.2:.1f} {ey - r * 0.3:.1f} L{x + sx * ex - sx * r * 0.2:.1f} {ey - r * 0.46:.1f}", FACE, w * 0.85)
        o += _p(f"M{x - r * 0.34:.1f} {y + r * 0.5:.1f} Q{x - r * 0.17:.1f} {y + r * 0.34:.1f} {x:.1f} {y + r * 0.5:.1f} T{x + r * 0.34:.1f} {y + r * 0.5:.1f}", FACE, w * 0.85)
        dy = (t * 40) % 30
        o += grp(_p(f"M{x + r * 0.95:.1f} {y - r * 0.9:.1f} q{r * 0.2:.1f} {r * 0.38:.1f} 0 {r * 0.46:.1f} q{-r * 0.2:.1f} {-r * 0.08:.1f} 0 {-r * 0.46:.1f} z", ORG, 1.2, ORG),
                 dy=dy * r / 18, alpha=1 - dy / 36)
    else:
        for sx in (-1, 1):
            if blink:
                o += _p(f"M{x + sx * ex - r * 0.12:.1f} {ey:.1f} L{x + sx * ex + r * 0.12:.1f} {ey:.1f}", FACE, w)
            else:
                o += f'<circle cx="{x + sx * ex:.1f}" cy="{ey:.1f}" r="{r * 0.1:.1f}" fill="{FACE}"/>'
        o += _p(f"M{x - r * 0.26:.1f} {y + r * 0.42:.1f} Q{x:.1f} {y + r * 0.56:.1f} {x + r * 0.26:.1f} {y + r * 0.42:.1f}", FACE, w * 0.85)
    return o


def _mood_fx(cx, top, s, mood, t):
    """Small orange effects above the head: sparkles (happy), jolt marks (shocked)."""
    if mood == "happy":
        o = ""
        for k, (ox, oy) in enumerate([(-30, 0), (30, -6)]):
            a = 0.5 + 0.5 * math.sin(t * 5 + k * 2)
            x, y, r = cx + ox * s, top + oy * s, (4 + 4 * a) * s
            o += grp(line(x - r, y, x + r, y, ORG, 3) + line(x, y - r, x, y + r, ORG, 3), alpha=0.35 + 0.65 * a)
        return o
    if mood == "shocked":
        a = 0.45 + 0.55 * abs(math.sin(t * 9))
        o = ""
        for k, ang in enumerate((-0.9, 0, 0.9)):
            x1, y1 = cx + 22 * s * math.sin(ang), top - 4 * s - 4 * s * math.cos(ang)
            x2, y2 = cx + 36 * s * math.sin(ang), top - 14 * s - 4 * s * math.cos(ang)
            o += line(x1, y1, x2, y2, ORG, 3.5)
        return grp(o, alpha=a)
    return ""


def _mood_body(mood, t):
    """-> (dx, dy, scale, rot) applied to the whole figure for its mood."""
    if mood == "happy":
        return 0, -9 * abs(math.sin(t * 4.2)), 1, 2.5 * math.sin(t * 4.2)
    if mood == "shocked":
        k = (t * 1.1) % 1
        pop = max(0.0, 1 - k * 4)
        return 0, -22 * pop, 1 + 0.07 * pop, 0
    if mood == "worried":
        return 2.5 * math.sin(t * 17), 0, 1, 1.5 * math.sin(t * 8)
    return 0, 1.6 * math.sin(t * 2.2), 1, 0


def _arm(x0, y0, x1, y1, col=INK, w=5):
    return line(x0, y0, x1, y1, col, w)


def _arms(cx, sy, s, mood, t, side="both", base=INK):
    """Mood-driven arms from shoulders at height sy. side: both | left | right (the other arm holds an item)."""
    sh = 24 * s
    o = ""
    for sx in (-1, 1):
        if (side == "left" and sx == 1) or (side == "right" and sx == -1):
            continue
        x0 = cx + sx * sh
        if mood == "happy":
            wv = 6 * s * math.sin(t * 9 + (0 if sx < 0 else 2))
            x1, y1 = cx + sx * (40 * s) + wv, sy - 36 * s
        elif mood == "shocked":
            x1, y1 = cx + sx * (34 * s), sy - 22 * s + 4 * s * math.sin(t * 20)
        elif mood == "worried":
            x1, y1 = cx + sx * (11 * s) + 3 * s * math.sin(t * 15 + sx), sy + 16 * s
        else:
            x1, y1 = cx + sx * (30 * s), sy + 30 * s + 3 * s * math.sin(t * 2 + sx)
        o += _arm(x0, sy, x1, y1, base, 5) + circ(x1, y1, 3.2 * s, SOFT, INK, 1.5)
    return o


def _legs(cx, hip, foot, s, t, walk=0.0):
    sw = 5 * s * math.sin(t * 6) * walk
    return (line(cx - 9 * s, hip, cx - 9 * s + sw, foot, INK, 5) + line(cx + 9 * s, hip, cx + 9 * s - sw, foot, INK, 5))


def _hair(cx, cy, r, kind, col="#3a3a46"):
    if kind == "short":
        return path(f"M{cx - r:.1f} {cy - r * 0.1:.1f} Q{cx - r * 0.9:.1f} {cy - r * 1.25:.1f} {cx:.1f} {cy - r * 1.2:.1f} Q{cx + r * 0.9:.1f} {cy - r * 1.25:.1f} {cx + r:.1f} {cy - r * 0.1:.1f} Q{cx + r * 0.2:.1f} {cy - r * 0.62:.1f} {cx - r:.1f} {cy - r * 0.1:.1f} Z", col, INK, 2)
    if kind == "bun":
        return (path(f"M{cx - r:.1f} {cy - r * 0.1:.1f} Q{cx - r * 0.9:.1f} {cy - r * 1.2:.1f} {cx:.1f} {cy - r * 1.15:.1f} Q{cx + r * 0.9:.1f} {cy - r * 1.2:.1f} {cx + r:.1f} {cy - r * 0.1:.1f} Q{cx:.1f} {cy - r * 0.7:.1f} {cx - r:.1f} {cy - r * 0.1:.1f} Z", col, INK, 2)
                + circ(cx, cy - r * 1.35, r * 0.34, col, INK, 2))
    if kind == "tuft":
        return path(f"M{cx - r * 0.9:.1f} {cy - r * 0.35:.1f} Q{cx - r * 0.7:.1f} {cy - r * 1.2:.1f} {cx:.1f} {cy - r * 1.05:.1f} Q{cx + r * 0.7:.1f} {cy - r * 1.2:.1f} {cx + r * 0.9:.1f} {cy - r * 0.35:.1f} Q{cx:.1f} {cy - r * 0.7:.1f} {cx - r * 0.9:.1f} {cy - r * 0.35:.1f} Z", col, INK, 2)
    return ""


def _figure(cx, cy, s, mood, t, body, head_hair, accent, head_r=18, legs=True, walk=0.0, item_side=None):
    """Generic standing character. `accent(cx, cy, s, mood, t)` draws the orange item(s) in front/behind."""
    mood = _mood(mood)
    hy = cy - 36 * s
    o = ""
    if legs:
        o += _legs(cx, cy + 22 * s, cy + 50 * s, s, t, walk)
    o += body(cx, cy, s)
    o += _arms(cx, cy - 12 * s, s, mood, t, item_side or "both")
    o += circ(cx, hy, head_r * s, SOFT, INK, 3)
    o += head_hair(cx, hy, head_r * s)
    o += _face(cx, hy, head_r * s, mood, t)
    o += accent(cx, cy, s, mood, t)
    dx, dy, ms, rot = _mood_body(mood, t)
    return grp(o + _mood_fx(cx, hy - head_r * s - 6 * s, s, mood, t), dx=dx * s, dy=dy * s, s=ms, rot=rot, cx=cx, cy=cy + 50 * s)


def _torso(cx, cy, s, fill=SOFT, w=24):
    return poly([(cx - w * s, cy + 26 * s), (cx - (w + 3) * s, cy - 8 * s), (cx - 14 * s, cy - 18 * s), (cx + 14 * s, cy - 18 * s),
                 (cx + (w + 3) * s, cy - 8 * s), (cx + w * s, cy + 26 * s)], fill, INK, 3)


def businessperson(cx, cy, s, label="", t=0, mood="neutral"):
    def body(cx, cy, s):
        o = _torso(cx, cy, s, PANEL)
        o += poly([(cx - 8 * s, cy - 18 * s), (cx, cy - 4 * s), (cx + 8 * s, cy - 18 * s)], WHITE, INK, 2)
        return o

    def acc(cx, cy, s, mood, t):
        tie = poly([(cx - 3.5 * s, cy - 14 * s), (cx + 3.5 * s, cy - 14 * s), (cx + 5 * s, cy + 14 * s), (cx, cy + 20 * s), (cx - 5 * s, cy + 14 * s)], ORG, EDGE, 1.5)
        bx = cx + 46 * s
        case = rect(bx - 15 * s, cy + 36 * s, 30 * s, 20 * s, ORG, EDGE, 2.5) + path(f"M{bx - 7 * s} {cy + 36 * s} v{-5 * s} h{14 * s} v{5 * s}", "none", INK, 2.5)
        return tie + case
    return _figure(cx, cy, s, mood, t, body, lambda x, y, r: _hair(x, y, r, "short"), acc) + _lab(cx, cy, s, label, 70)


def developer(cx, cy, s, label="", t=0, mood="neutral"):
    mood = _mood(mood)

    def body(cx, cy, s):
        return _torso(cx, cy, s, PANEL3)

    def acc(cx, cy, s, mood, t):
        o = path(f"M{cx - 19 * s} {cy - 38 * s} Q{cx} {cy - 66 * s} {cx + 19 * s} {cy - 38 * s}", "none", ORG, 4)           # headphones band
        o += circ(cx - 19 * s, cy - 36 * s, 5 * s, ORG, EDGE, 2) + circ(cx + 19 * s, cy - 36 * s, 5 * s, ORG, EDGE, 2)
        lid = rect(cx - 36 * s, cy - 2 * s, 72 * s, 46 * s, PANEL2) + circ(cx, cy + 21 * s, 5 * s, ORG, EDGE, 2)             # laptop seen from behind
        base = poly([(cx - 44 * s, cy + 44 * s), (cx + 44 * s, cy + 44 * s), (cx + 50 * s, cy + 52 * s), (cx - 50 * s, cy + 52 * s)], PANEL, INK, 2.5)
        keys = ""
        if mood in ("neutral", "worried"):                                                                                  # typing hands
            for sx in (-1, 1):
                hx = cx + sx * (16 * s) + 3 * s * math.sin(t * 17 + sx)
                keys += circ(hx, cy - 1 * s + 3 * s * abs(math.sin(t * 13 + sx * 2)), 4 * s, SOFT, INK, 1.5)
        return lid + base + keys

    mood_arms = mood in ("happy", "shocked")
    return _figure(cx, cy, s, mood, t, body, lambda x, y, r: _hair(x, y, r, "tuft"), acc, legs=False,
                   item_side=None if mood_arms else "none") + _lab(cx, cy, s, label, 70)


def customer(cx, cy, s, label="", t=0, mood="neutral"):
    def body(cx, cy, s):
        return _torso(cx, cy, s, SOFT)

    def acc(cx, cy, s, mood, t):
        hx, hy = cx - 33 * s, cy + 34 * s
        o = _arm(cx - 24 * s, cy - 12 * s, hx, hy - 2 * s, INK, 5)
        sw = 2 * s * math.sin(t * 3)
        o += path(f"M{hx - 8 * s + sw} {hy + 2 * s} Q{hx + sw} {hy - 14 * s} {hx + 8 * s + sw} {hy + 2 * s}", "none", INK, 2.5)
        o += poly([(hx - 15 * s + sw, hy + 2 * s), (hx + 15 * s + sw, hy + 2 * s), (hx + 12 * s + sw, hy + 30 * s), (hx - 12 * s + sw, hy + 30 * s)], ORG, EDGE, 2.5)
        return o

    return _figure(cx, cy, s, mood, t, body, lambda x, y, r: _hair(x, y, r, "bun"), acc, item_side="right") + _lab(cx, cy, s, label, 70)


def doctor(cx, cy, s, label="", t=0, mood="neutral"):
    def body(cx, cy, s):
        o = _torso(cx, cy, s, WHITE, 25)
        o += poly([(cx - 9 * s, cy - 18 * s), (cx, cy + 2 * s), (cx + 9 * s, cy - 18 * s)], PANEL, INK, 2)
        o += line(cx, cy + 2 * s, cx, cy + 26 * s, INK, 2)
        return o

    def acc(cx, cy, s, mood, t):
        o = path(f"M{cx - 11 * s} {cy - 18 * s} Q{cx - 16 * s} {cy + 12 * s} {cx} {cy + 12 * s} Q{cx + 16 * s} {cy + 12 * s} {cx + 11 * s} {cy - 18 * s}", "none", ORG, 3)
        o += circ(cx, cy + 14 * s, 3.5 * s, ORG, EDGE, 1.5)
        px, py = cx + 14 * s, cy + 6 * s                                                                                  # cross badge
        o += rect(px - 2 * s, py - 6 * s, 4 * s, 12 * s, ORG, ORG, 1) + rect(px - 6 * s, py - 2 * s, 12 * s, 4 * s, ORG, ORG, 1)
        return o
    return _figure(cx, cy, s, mood, t, body, lambda x, y, r: _hair(x, y, r, "short"), acc) + _lab(cx, cy, s, label, 70)


def nurse(cx, cy, s, label="", t=0, mood="neutral"):
    def body(cx, cy, s):
        o = _torso(cx, cy, s, PANEL3, 24)
        o += poly([(cx - 8 * s, cy - 18 * s), (cx, cy - 2 * s), (cx + 8 * s, cy - 18 * s)], SOFT, INK, 2)
        return o

    def acc(cx, cy, s, mood, t):
        hy = cy - 36 * s - 18 * s
        o = poly([(cx - 15 * s, hy + 6 * s), (cx - 12 * s, hy - 10 * s), (cx + 12 * s, hy - 10 * s), (cx + 15 * s, hy + 6 * s)], WHITE, INK, 2.5)
        o += rect(cx - 2 * s, hy - 8 * s, 4 * s, 12 * s, ORG, ORG, 1) + rect(cx - 6 * s, hy - 4 * s, 12 * s, 4 * s, ORG, ORG, 1)
        px, py = cx + 14 * s, cy + 6 * s
        o += poly([(px - 9 * s, py - 9 * s), (px + 9 * s, py - 9 * s), (px + 9 * s, py + 9 * s), (px - 9 * s, py + 9 * s)], ORG, EDGE, 1.8)  # clipboard
        return o
    return _figure(cx, cy, s, mood, t, body, lambda x, y, r: "", acc) + _lab(cx, cy, s, label, 70)


def kid(cx, cy, s, label="", t=0, mood="neutral"):
    mood = _mood(mood)
    k = 0.78

    def body(cx, cy, s):
        return poly([(cx - 20 * s, cy + 26 * s), (cx - 22 * s, cy - 4 * s), (cx - 12 * s, cy - 14 * s), (cx + 12 * s, cy - 14 * s),
                     (cx + 22 * s, cy - 4 * s), (cx + 20 * s, cy + 26 * s)], PANEL3, INK, 3)

    def acc(cx, cy, s, mood, t):
        return (line(cx - 12 * s, cy - 14 * s, cx - 15 * s, cy + 10 * s, ORG, 4) + line(cx + 12 * s, cy - 14 * s, cx + 15 * s, cy + 10 * s, ORG, 4)
                + poly([(cx - 24 * s, cy - 6 * s), (cx - 34 * s, cy - 2 * s), (cx - 34 * s, cy + 22 * s), (cx - 24 * s, cy + 24 * s)], ORG, EDGE, 2.5))   # backpack side

    base = _figure(cx, cy + 14 * s, s * k, mood, t + 0.4, body, lambda x, y, r: _hair(x, y, r, "tuft"), acc, head_r=23, walk=0.0)
    return grp(base, dy=-5 * s * abs(math.sin(t * 3.6)) * (1 if mood == "neutral" else 0), cx=cx, cy=cy + 50 * s) + _lab(cx, cy, s, label, 70)


def _mini(x, y, s, mood, t, ph, accent=False):
    """A tiny background person for crowds: head + body + arms, no face."""
    fill = ORG if accent else SOFT
    edge = EDGE if accent else INK
    if mood == "happy":
        jump = -9 * s * abs(math.sin(t * 4.5 + ph))
    elif mood == "shocked":
        jump = -16 * s * max(0.0, 1 - ((t * 1.1 + ph * 0.1) % 1) * 4)
    elif mood == "worried":
        jump = 0
    else:
        jump = -2.5 * s * abs(math.sin(t * 2.6 + ph))
    sway = 3 * s * math.sin(t * 15 + ph) if mood == "worried" else 0
    o = poly([(x - 11 * s, y + 26 * s), (x - 12 * s, y - 2 * s), (x - 6 * s, y - 8 * s), (x + 6 * s, y - 8 * s), (x + 12 * s, y - 2 * s), (x + 11 * s, y + 26 * s)], fill, edge, 2.5)
    if mood == "happy":
        for sx in (-1, 1):
            o += line(x + sx * 10 * s, y - 2 * s, x + sx * (19 * s) + 3 * s * math.sin(t * 9 + ph), y - 22 * s, fill if accent else INK, 3.5)
    elif mood == "shocked":
        for sx in (-1, 1):
            o += line(x + sx * 10 * s, y - 2 * s, x + sx * 17 * s, y - 14 * s, fill if accent else INK, 3.5)
    o += circ(x, y - 20 * s, 10 * s, fill, edge, 2.5)
    return grp(o, dx=sway, dy=jump)


def crowd(cx, cy, s, label="", t=0, mood="neutral"):
    mood = _mood(mood)
    o = ""
    rows = [(-10, [(-22, 0.0), (22, 1.7)]), (14, [(-44, 0.9), (0, 2.6), (44, 3.4)])]
    for ry, people in rows:
        k = 0.78 if ry < 0 else 0.92
        for px, ph in people:
            o += _mini(cx + px * s, cy + ry * s - 4 * s, s * k, mood, t, ph, accent=(ry > 0 and px == 0))
    return o + _lab(cx, cy, s, label, 70)


# ---------------------------------------------------------------------------------------------------------------
# Object pack 2: furniture, home, vehicles, shopping, media, nature, health. Same contract as every prop.
# ---------------------------------------------------------------------------------------------------------------
def _R(cx, cy, s, x, y, w, h, fill=DARK, col=INK, sw=3):
    return rect(cx + x * s, cy + y * s, w * s, h * s, fill, col, sw)


def _P(cx, cy, s, pts, fill=DARK, col=INK, sw=3, close=True):
    return poly([(cx + x * s, cy + y * s) for x, y in pts], fill, col, sw, close)


def _C(cx, cy, s, x, y, r, fill=DARK, col=INK, sw=3):
    if r < 8:      # tiny circles: a clean SVG circle (the wobbly outline looks messy at this size)
        return (f'<circle cx="{cx + x * s:.1f}" cy="{cy + y * s:.1f}" r="{r * s:.1f}" fill="{fill}" stroke="{col}"'
                f' stroke-width="{max(1.0, sw * 0.7):.1f}"/>')
    return circ(cx + x * s, cy + y * s, r * s, fill, col, sw)


def _L(cx, cy, s, x1, y1, x2, y2, col=INK, w=4):
    return line(cx + x1 * s, cy + y1 * s, cx + x2 * s, cy + y2 * s, col, w)


def _wheel(cx, cy, s, x, y, r, t, spin=5.0):
    o = _C(cx, cy, s, x, y, r, DARK, INK, 3)
    a = t * spin
    for k in range(2):
        b = a + k * math.pi / 2
        o += _L(cx, cy, s, x - r * 0.7 * math.cos(b), y - r * 0.7 * math.sin(b), x + r * 0.7 * math.cos(b), y + r * 0.7 * math.sin(b), INK, 1.8)
    return o + _C(cx, cy, s, x, y, r * 0.28, ORG, EDGE, 1.5)


def chair(cx, cy, s, label="", t=0):
    o = _L(cx, cy, s, -24, 10, -24, 46) + _L(cx, cy, s, 26, 10, 26, 46) + _L(cx, cy, s, -14, 10, -14, 40, PANEL3, 3)
    o += _R(cx, cy, s, -30, -50, 12, 62, ORG, EDGE, 3) + _R(cx, cy, s, -30, 0, 66, 12, PANEL)
    return o + _lab(cx, cy, s, label, 66)


def table(cx, cy, s, label="", t=0):
    o = _L(cx, cy, s, -46, -2, -52, 46) + _L(cx, cy, s, 46, -2, 52, 46) + _L(cx, cy, s, -30, 4, -30, 40, PANEL3, 3)
    o += _R(cx, cy, s, -62, -14, 124, 14, ORG, EDGE, 3)
    return o + _lab(cx, cy, s, label, 66)


def desk(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -56, -4, 6, 50, PANEL) + _R(cx, cy, s, 20, -4, 36, 50, PANEL2)
    o += _L(cx, cy, s, 20, 20, 56, 20, INK, 2.5) + _R(cx, cy, s, 32, 6, 12, 4, ORG, EDGE, 1.5) + _R(cx, cy, s, 32, 30, 12, 4, ORG, EDGE, 1.5)
    o += _R(cx, cy, s, -60, -16, 120, 12, PANEL) + _R(cx, cy, s, -40, -28, 30, 12, ORG, EDGE, 2.5)
    return o + _lab(cx, cy, s, label, 66)


def sofa(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -50, -32, 100, 40, PANEL2) + _R(cx, cy, s, -50, 6, 100, 24, PANEL)
    o += _R(cx, cy, s, -62, -10, 16, 42, PANEL3) + _R(cx, cy, s, 46, -10, 16, 42, PANEL3)
    o += _L(cx, cy, s, -50, 30, -50, 42) + _L(cx, cy, s, 50, 30, 50, 42) + _R(cx, cy, s, -30, -24, 30, 26, ORG, EDGE, 2.5)
    return o + _lab(cx, cy, s, label, 66)


def bed(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -58, -34, 10, 74, PANEL) + _R(cx, cy, s, -58, 14, 118, 12, PANEL) + _R(cx, cy, s, -48, -6, 108, 20, PANEL2)
    o += _R(cx, cy, s, -44, -16, 34, 12, SOFT, INK, 2.5) + _R(cx, cy, s, -6, -10, 66, 24, ORG, EDGE, 3)
    o += _L(cx, cy, s, 56, 26, 56, 42) + _L(cx, cy, s, -50, 40, -50, 44)
    return o + _lab(cx, cy, s, label, 66)


def lamp(cx, cy, s, label="", t=0):
    fl = 0.16 + 0.05 * math.sin(t * 6) if int(t * 3) % 11 else 0.07
    o = grp(_P(cx, cy, s, [(-22, -6), (22, -6), (46, 44), (-46, 44)], ORG, ORG, 1), alpha=fl)
    o += _L(cx, cy, s, 0, 44, 0, -6, INK, 5) + _R(cx, cy, s, -20, 44, 40, 8, PANEL)
    o += _P(cx, cy, s, [(-26, -6), (26, -6), (16, -42), (-16, -42)], ORG, EDGE, 3)
    return o + _lab(cx, cy, s, label, 72)


def door(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -34, -58, 68, 116, PANEL, INK, 3) + _R(cx, cy, s, -28, -52, 56, 104, PANEL2, INK, 2)
    o += _R(cx, cy, s, -20, -42, 40, 34, PANEL, INK, 2) + _R(cx, cy, s, -20, 2, 40, 42, PANEL, INK, 2)
    return o + _C(cx, cy, s, 20, 4, 5.5, ORG, EDGE, 2) + _lab(cx, cy, s, label, 74)


def window(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -44, -44, 88, 88, PANEL2, INK, 4) + _L(cx, cy, s, 0, -44, 0, 44, INK, 3) + _L(cx, cy, s, -44, 0, 44, 0, INK, 3)
    sh = 0.25 + 0.2 * math.sin(t * 2.5)
    o += grp(_P(cx, cy, s, [(-36, -36), (-12, -36), (-36, -12)], ORG, ORG, 1), alpha=sh)
    return o + _R(cx, cy, s, -52, 44, 104, 8, PANEL) + _lab(cx, cy, s, label, 70)


def key(cx, cy, s, label="", t=0):
    o = _C(cx, cy, s, -30, 0, 18, ORG, EDGE, 3) + _C(cx, cy, s, -30, 0, 6, DARK, DARK, 1)
    o += _R(cx, cy, s, -14, -5, 62, 10, ORG, EDGE, 3) + _R(cx, cy, s, 30, 5, 8, 14, ORG, EDGE, 2.5) + _R(cx, cy, s, 42, 5, 8, 10, ORG, EDGE, 2.5)
    return grp(o, rot=-22 + 6 * math.sin(t * 2.2), cx=cx, cy=cy) + _lab(cx, cy, s, label, 50)


def box(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -36, -16, 72, 56, PANEL2) + _P(cx, cy, s, [(-36, -16), (-22, -34), (50, -34), (36, -16)], PANEL, INK, 3)
    o += _R(cx, cy, s, -7, -16, 14, 56, ORG, EDGE, 2.5) + _P(cx, cy, s, [(-7, -16), (-3, -34), (11, -34), (7, -16)], ORG, EDGE, 2)
    return o + _lab(cx, cy, s, label, 64)


def shoppingbag(cx, cy, s, label="", t=0):
    o = path(f"M{cx - 14 * s} {cy - 14 * s} Q{cx - 14 * s} {cy - 46 * s} {cx} {cy - 46 * s} Q{cx + 14 * s} {cy - 46 * s} {cx + 14 * s} {cy - 14 * s}", "none", INK, 3.5)
    o += _P(cx, cy, s, [(-32, -14), (32, -14), (38, 46), (-38, 46)], ORG, EDGE, 3)
    return grp(o, rot=3 * math.sin(t * 2.4), cx=cx, cy=cy - 46 * s) + _lab(cx, cy, s, label, 66)


def cart(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -14, -44, 34, 22, ORG, EDGE, 2.5)
    o += path(f"M{cx - 66 * s} {cy - 38 * s} L{cx - 46 * s} {cy - 38 * s} L{cx - 34 * s} {cy + 22 * s} L{cx + 40 * s} {cy + 22 * s} L{cx + 54 * s} {cy - 20 * s} L{cx - 42 * s} {cy - 20 * s}", PANEL2, INK, 3.5)
    for k in range(3):
        o += _L(cx, cy, s, -26 + k * 20, -18, -22 + k * 18, 20, INK, 2)
    return o + _C(cx, cy, s, -24, 40, 7, DARK) + _C(cx, cy, s, 32, 40, 7, DARK) + _lab(cx, cy, s, label, 68)


def card(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -50, -32, 100, 64, ORG, EDGE, 3) + _R(cx, cy, s, -50, -16, 100, 14, DARK, DARK, 1) + _R(cx, cy, s, -40, 8, 26, 18, PANEL, EDGE, 2)
    o += _L(cx, cy, s, 0, 18, 40, 18, INK, 3)
    return grp(o, rot=-8 + 4 * math.sin(t * 2.1), cx=cx, cy=cy) + _lab(cx, cy, s, label, 60)


def wallet(cx, cy, s, label="", t=0):
    bob = 4 * s * math.sin(t * 3)
    o = _R(cx, cy, s, -26, -34, 52, 20, ORG, EDGE, 2.5) + _R(cx, cy, s, -40, -22, 80, 54, PANEL2) + _P(cx, cy, s, [(-40, -22), (40, -22), (40, -6), (-40, -6)], PANEL, INK, 3)
    o = grp(_R(cx, cy, s, -26, -34, 52, 20, ORG, EDGE, 2.5), dy=-bob) + _R(cx, cy, s, -40, -22, 80, 54, PANEL2) + _R(cx, cy, s, -40, -22, 80, 16, PANEL)
    return o + _R(cx, cy, s, 28, 2, 12, 16, ORG, EDGE, 2) + _lab(cx, cy, s, label, 62)


def truck(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -64, -34, 72, 54, PANEL2) + _R(cx, cy, s, -64, -6, 72, 8, ORG, EDGE, 2)
    o += _P(cx, cy, s, [(8, -22), (34, -22), (56, 2), (56, 20), (8, 20)], ORG, EDGE, 3) + _P(cx, cy, s, [(14, -16), (32, -16), (46, 0), (14, 0)], PANEL, INK, 2)
    return o + _wheel(cx, cy, s, -40, 24, 11, t) + _wheel(cx, cy, s, 30, 24, 11, t) + _lab(cx, cy, s, label, 62)


def bus(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -64, -32, 128, 58, ORG, EDGE, 3)
    for k in range(4):
        o += _R(cx, cy, s, -54 + k * 24, -24, 20, 18, DARK, INK, 2)
    o += _R(cx, cy, s, 40, -24, 18, 40, DARK, INK, 2)
    return o + _wheel(cx, cy, s, -38, 28, 10, t) + _wheel(cx, cy, s, 38, 28, 10, t) + _lab(cx, cy, s, label, 62)


def plane(cx, cy, s, label="", t=0):
    o = _P(cx, cy, s, [(-30, 4), (4, 4), (-12, 40), (-32, 40)], PANEL, INK, 3)
    o += _P(cx, cy, s, [(-58, 0), (-46, -12), (30, -12), (60, -2), (60, 4), (30, 12), (-46, 12)], PANEL2, INK, 3)
    o += _P(cx, cy, s, [(-58, 0), (-64, -30), (-44, -30), (-30, -12)], ORG, EDGE, 3)
    for k in range(5):
        o += _C(cx, cy, s, -26 + k * 14, -3, 3, DARK, INK, 1.5)
    return grp(o, dy=4 * s * math.sin(t * 2), rot=-3 + 2 * math.sin(t * 1.6), cx=cx, cy=cy) + _lab(cx, cy, s, label, 62)


def ship(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -8, -42, 16, 24, PANEL) + _R(cx, cy, s, -8, -34, 16, 6, ORG, EDGE, 1.5) + _R(cx, cy, s, -30, -18, 60, 26, PANEL2)
    for k in range(4):
        o += _C(cx, cy, s, -20 + k * 14, -5, 3.5, DARK, INK, 1.5)
    o += _P(cx, cy, s, [(-64, 8), (64, 8), (46, 34), (-46, 34)], ORG, EDGE, 3)
    pts = [(cx + (-60 + 10 * k) * s, cy + (42 + 3 * math.sin(t * 3 + k * 0.9)) * s) for k in range(13)]
    return grp(o, dy=2.5 * s * math.sin(t * 2), cx=cx, cy=cy) + poly(pts, "none", INK, 3, False) + _lab(cx, cy, s, label, 70)


def bicycle(cx, cy, s, label="", t=0):
    o = ""
    for wx in (-34, 34):
        o += _C(cx, cy, s, wx, 16, 26, "none", INK, 3)
        for k in range(3):
            b = t * 5 + k * math.pi / 3
            o += _L(cx, cy, s, wx - 26 * math.cos(b), 16 - 26 * math.sin(b), wx + 26 * math.cos(b), 16 + 26 * math.sin(b), INK, 1.4)
    for (a, b, c, d) in [(-34, 16, -2, 16), (-2, 16, -12, -14), (-34, 16, -12, -14), (-12, -14, 22, -16), (-2, 16, 22, -16), (22, -16, 34, 16), (22, -16, 28, -28)]:
        o += _L(cx, cy, s, a, b, c, d, ORG, 5)
    o += _L(cx, cy, s, -20, -16, -6, -16, INK, 5)
    return o + _lab(cx, cy, s, label, 66)


def train(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -64, -28, 112, 48, PANEL2) + _P(cx, cy, s, [(48, -28), (68, -4), (68, 20), (48, 20)], ORG, EDGE, 3)
    for k in range(4):
        o += _R(cx, cy, s, -54 + k * 24, -20, 16, 14, DARK, INK, 2)
    o += _R(cx, cy, s, -64, 6, 112, 6, ORG, EDGE, 2)
    o += _wheel(cx, cy, s, -40, 26, 7, t) + _wheel(cx, cy, s, -8, 26, 7, t) + _wheel(cx, cy, s, 34, 26, 7, t)
    return o + _L(cx, cy, s, -70, 35, 72, 35, INK, 3) + _lab(cx, cy, s, label, 62)


def camera(cx, cy, s, label="", t=0):
    fl = 1.0 if int(t * 2) % 4 == 0 else 0.25
    o = _R(cx, cy, s, -46, -22, 92, 58, PANEL2) + _R(cx, cy, s, -18, -34, 36, 14, PANEL) + _C(cx, cy, s, 0, 8, 24, PANEL) + _C(cx, cy, s, 0, 8, 13, ORG, EDGE, 2.5)
    o += _C(cx, cy, s, -5, 3, 3, INK, INK, 1) + grp(_R(cx, cy, s, 26, -18, 14, 8, ORG, EDGE, 2), alpha=fl)
    return o + _lab(cx, cy, s, label, 66)


def tv(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -54, -38, 108, 70, PANEL) + _R(cx, cy, s, -46, -30, 92, 54, PANEL2, INK, 2)
    y = -30 + (t * 36) % 50
    o += grp(_R(cx, cy, s, -46, y, 92, 5, ORG, ORG, 1), alpha=0.7) + _P(cx, cy, s, [(-14, 24), (14, 24), (20, 40), (-20, 40)], PANEL, INK, 2) + _L(cx, cy, s, -30, 42, 30, 42, INK, 4)
    o += path(f"M{cx - 30 * s} {cy + 8 * s} L{cx - 14 * s} {cy - 6 * s} L{cx} {cy + 2 * s} L{cx + 30 * s} {cy - 18 * s}", "none", ORG, 3.5)
    return o + _lab(cx, cy, s, label, 66)


def headphones(cx, cy, s, label="", t=0):
    o = path(f"M{cx - 36 * s} {cy + 8 * s} Q{cx - 38 * s} {cy - 48 * s} {cx} {cy - 48 * s} Q{cx + 38 * s} {cy - 48 * s} {cx + 36 * s} {cy + 8 * s}", "none", INK, 6)
    o += _R(cx, cy, s, -50, -4, 20, 40, ORG, EDGE, 3) + _R(cx, cy, s, 30, -4, 20, 40, ORG, EDGE, 3)
    return grp(o, s=1 + 0.03 * abs(math.sin(t * 5)), cx=cx, cy=cy) + _lab(cx, cy, s, label, 62)


def microphone(cx, cy, s, label="", t=0):
    o = ""
    for k in range(2):
        a = 0.25 + 0.5 * abs(math.sin(t * 4 - k))
        o += grp(path(f"M{cx + (26 + 14 * k) * s} {cy - 28 * s} Q{cx + (34 + 14 * k) * s} {cy - 16 * s} {cx + (26 + 14 * k) * s} {cy - 4 * s}", "none", ORG, 3), alpha=a)
    o += _L(cx, cy, s, 0, 20, 0, 46, INK, 4) + _L(cx, cy, s, -20, 48, 20, 48, INK, 5)
    o += path(f"M{cx - 24 * s} {cy - 10 * s} Q{cx - 24 * s} {cy + 20 * s} {cx} {cy + 20 * s} Q{cx + 24 * s} {cy + 20 * s} {cx + 24 * s} {cy - 10 * s}", "none", INK, 3.5)
    o += _R(cx, cy, s, -14, -48, 28, 54, ORG, EDGE, 3) + _L(cx, cy, s, -14, -30, 14, -30, DARK, 2) + _L(cx, cy, s, -14, -16, 14, -16, DARK, 2)
    return o + _lab(cx, cy, s, label, 74)


def book(cx, cy, s, label="", t=0):
    o = _P(cx, cy, s, [(-52, -30), (0, -22), (0, 38), (-52, 30)], PANEL2) + _P(cx, cy, s, [(0, -22), (52, -30), (52, 30), (0, 38)], PANEL2)
    for k in range(3):
        o += _L(cx, cy, s, -42, -12 + k * 14, -10, -8 + k * 14, INK, 2.5) + _L(cx, cy, s, 10, -8 + k * 14, 42, -12 + k * 14, INK, 2.5)
    o += _R(cx, cy, s, 30, -30, 10, 26, ORG, EDGE, 2)
    return grp(o, s=1 + 0.02 * math.sin(t * 3), cx=cx, cy=cy) + _lab(cx, cy, s, label, 62)


def pen(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -56, -8, 80, 16, ORG, EDGE, 3) + _P(cx, cy, s, [(24, -8), (48, 0), (24, 8)], SOFT, INK, 2.5) + _R(cx, cy, s, -56, -8, 18, 16, PANEL, INK, 2.5)
    o += _L(cx, cy, s, -30, -8, -30, 8, INK, 1.5)
    return grp(o, rot=-38 + 5 * math.sin(t * 6), cx=cx, cy=cy) + _lab(cx, cy, s, label, 56)


def bottle(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -9, -54, 18, 8, ORG, EDGE, 2) + _R(cx, cy, s, -8, -46, 16, 26, PANEL2)
    o += _P(cx, cy, s, [(-8, -22), (-26, -8), (-26, 46), (26, 46), (26, -8), (8, -22)], PANEL2) + _R(cx, cy, s, -26, 6, 52, 22, ORG, EDGE, 2.5)
    return grp(o, rot=2 * math.sin(t * 2), cx=cx, cy=cy + 46 * s) + _lab(cx, cy, s, label, 68)


def cup(cx, cy, s, label="", t=0):
    o = ""
    for k in range(3):
        f = (t * 0.8 + k / 3) % 1
        o += grp(path(f"M{cx + (-12 + 12 * k) * s} {cy - 18 * s} q{6 * s} {-8 * s} 0 {-16 * s} q{-6 * s} {-8 * s} 0 {-16 * s}", "none", INK, 3), dy=-14 * s * f, alpha=1 - f)
    o += path(f"M{cx + 25 * s} {cy - 4 * s} Q{cx + 46 * s} {cy - 2 * s} {cx + 42 * s} {cy + 16 * s} Q{cx + 38 * s} {cy + 28 * s} {cx + 20 * s} {cy + 26 * s}", "none", INK, 4.5)
    o += _P(cx, cy, s, [(-28, -14), (28, -14), (22, 38), (-22, 38)], PANEL2) + _P(cx, cy, s, [(-26, 2), (26, 2), (24, 20), (-24, 20)], ORG, EDGE, 2)
    return o + _lab(cx, cy, s, label, 62)


def tree(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -8, 12, 16, 40, PANEL3)
    sw = 1.5 * s * math.sin(t * 1.8)
    can = _C(cx, cy, s, -22, -2, 24, PANEL, INK, 3) + _C(cx, cy, s, 22, -2, 24, PANEL, INK, 3) + _C(cx, cy, s, 0, -26, 28, PANEL, INK, 3)
    can += _C(cx, cy, s, -14, -10, 4, ORG, EDGE, 1.5) + _C(cx, cy, s, 16, 4, 4, ORG, EDGE, 1.5) + _C(cx, cy, s, 2, -34, 4, ORG, EDGE, 1.5)
    return o + grp(can, dx=sw) + _lab(cx, cy, s, label, 70)


def sun(cx, cy, s, label="", t=0):
    o = ""
    for k in range(10):
        a = k * math.pi / 5 + t * 0.6
        o += _L(cx, cy, s, 38 * math.cos(a), 38 * math.sin(a), 54 * math.cos(a), 54 * math.sin(a), ORG, 4)
    return o + _C(cx, cy, s, 0, 0, 26, ORG, EDGE, 3) + _lab(cx, cy, s, label, 66)


def moon(cx, cy, s, label="", t=0):
    o = path(f"M{cx + 12 * s} {cy - 36 * s} A{37 * s} {37 * s} 0 1 0 {cx + 12 * s} {cy + 36 * s} A{46 * s} {46 * s} 0 0 1 {cx + 12 * s} {cy - 36 * s} Z", ORG, EDGE, 3)
    for k, (x, y) in enumerate([(30, -26), (42, -2), (28, 24)]):
        a = 0.3 + 0.7 * abs(math.sin(t * 3 + k * 1.3))
        r = (3 + 2 * a) * s
        o += grp(_L(cx, cy, s, x - r / s, y, x + r / s, y, INK, 2.5) + _L(cx, cy, s, x, y - r / s, x, y + r / s, INK, 2.5), alpha=a)
    return o + _lab(cx, cy, s, label, 54)


def star(cx, cy, s, label="", t=0):
    pts = []
    for k in range(10):
        r = 44 if k % 2 == 0 else 19
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((r * math.cos(a), r * math.sin(a)))
    return grp(_P(cx, cy, s, pts, ORG, EDGE, 3), s=1 + 0.08 * math.sin(t * 4), rot=6 * math.sin(t * 2), cx=cx, cy=cy) + _lab(cx, cy, s, label, 58)


def flag(cx, cy, s, label="", t=0):
    top, bot = [], []
    for k in range(8):
        x = -30 + k * 10
        w = 4 * math.sin(t * 5 + k * 0.8) * (k / 7)
        top.append((x, -52 + w))
        bot.append((x, -8 + w))
    o = _L(cx, cy, s, -30, -58, -30, 52, INK, 5) + _P(cx, cy, s, top + bot[::-1], ORG, EDGE, 3) + _L(cx, cy, s, -40, 52, -20, 52, INK, 5)
    return o + _lab(cx, cy, s, label, 70)


def pin(cx, cy, s, label="", t=0):
    b = 6 * s * abs(math.sin(t * 3.4))
    o = f'<ellipse cx="{cx}" cy="{cy + 52 * s}" rx="{(18 - b / s * 0.6) * s}" ry="{5 * s}" fill="#000" fill-opacity=".45"/>'
    d = (f"M{cx} {cy + 46 * s} C{cx - 44 * s} {cy + 4 * s} {cx - 36 * s} {cy - 48 * s} {cx} {cy - 48 * s} "
         f"C{cx + 36 * s} {cy - 48 * s} {cx + 44 * s} {cy + 4 * s} {cx} {cy + 46 * s} Z")
    return o + grp(path(d, ORG, EDGE, 3) + f'<circle cx="{cx:.1f}" cy="{cy - 18 * s:.1f}" r="{10 * s:.1f}" fill="#0b0b0d"/>', dy=-b) + _lab(cx, cy, s, label, 70)


def wifi(cx, cy, s, label="", t=0):
    o = ""
    for k, r in enumerate((16, 30, 44)):
        a = 0.25 + 0.75 * max(0.0, math.sin(t * 4 - k * 0.9))
        x1, y1 = r * math.cos(math.radians(-135)), r * math.sin(math.radians(-135))
        x2, y2 = r * math.cos(math.radians(-45)), r * math.sin(math.radians(-45))
        o += grp(path(f"M{cx + x1 * s} {cy + 24 * s + y1 * s} A{r * s} {r * s} 0 0 1 {cx + x2 * s} {cy + 24 * s + y2 * s}", "none", ORG, 6), alpha=a)
    return o + _C(cx, cy, s, 0, 24, 5, ORG, EDGE, 2) + _lab(cx, cy, s, label, 58)


def battery(cx, cy, s, label="", t=0):
    f = 0.15 + 0.85 * ((t * 0.4) % 1)
    o = _R(cx, cy, s, -46, -22, 86, 44, PANEL2) + _R(cx, cy, s, 40, -8, 8, 16, INK, INK, 1)
    o += _R(cx, cy, s, -40, -16, 74 * f, 32, ORG, EDGE, 2)
    return o + _lab(cx, cy, s, label, 50)


def pill(cx, cy, s, label="", t=0):
    def cap(x, y, rot):
        L = f"M{cx + x * s} {cy + (y - 14) * s} h{-22 * s} a{14 * s} {14 * s} 0 0 0 0 {28 * s} h{22 * s} Z"
        R = f"M{cx + x * s} {cy + (y - 14) * s} h{22 * s} a{14 * s} {14 * s} 0 0 1 0 {28 * s} h{-22 * s} Z"
        return grp(path(L, ORG, EDGE, 3) + path(R, SOFT, INK, 3), rot=rot, cx=cx + x * s, cy=cy + y * s)
    return cap(-8, -10, -35 + 6 * math.sin(t * 2.5)) + cap(14, 22, 40 - 6 * math.sin(t * 2.1)) + _lab(cx, cy, s, label, 62)


def syringe(cx, cy, s, label="", t=0):
    push = 8 * s * math.sin(t * 3)
    o = _R(cx, cy, s, -40, -9, 64, 18, PANEL2) + _R(cx, cy, s, -36, -5, 30, 10, ORG, ORG, 1) + _R(cx, cy, s, 22, -15, 5, 30, PANEL, INK, 2)
    o += _L(cx, cy, s, -40, 0, -64, 0, INK, 2.5)
    pl = _L(cx, cy, s, 24, 0, 46, 0, INK, 4) + _R(cx, cy, s, 46, -14, 6, 28, PANEL, INK, 2.5)
    return grp(o + grp(pl, dx=-push), rot=-32, cx=cx, cy=cy) + _lab(cx, cy, s, label, 62)


def stethoscope(cx, cy, s, label="", t=0):
    o = path(f"M{cx - 22 * s} {cy - 46 * s} Q{cx - 30 * s} {cy + 14 * s} {cx} {cy + 18 * s}", "none", INK, 4.5)
    o += path(f"M{cx + 22 * s} {cy - 46 * s} Q{cx + 30 * s} {cy + 14 * s} {cx} {cy + 18 * s}", "none", INK, 4.5)
    o += _L(cx, cy, s, 0, 18, 0, 36, INK, 4.5) + _C(cx, cy, s, -22, -48, 4, SOFT, INK, 2) + _C(cx, cy, s, 22, -48, 4, SOFT, INK, 2)
    pu = 1 + 0.07 * abs(math.sin(t * 4.5))
    return o + grp(_C(cx, cy, s, 0, 46, 12, ORG, EDGE, 3), s=pu, cx=cx, cy=cy + 46 * s) + _lab(cx, cy, s, label, 74)


def ambulance(cx, cy, s, label="", t=0):
    on = int(t * 4) % 2
    o = _R(cx, cy, s, -62, -32, 82, 52, WHITE, INK, 3) + _P(cx, cy, s, [(20, -32), (44, -32), (60, -8), (60, 20), (20, 20)], WHITE, INK, 3)
    o += _P(cx, cy, s, [(26, -26), (42, -26), (52, -8), (26, -8)], PANEL, INK, 2) + _R(cx, cy, s, -62, 4, 122, 7, ORG, EDGE, 1.5)
    o += _R(cx, cy, s, -44, -22, 8, 22, ORG, ORG, 1) + _R(cx, cy, s, -51, -15, 22, 8, ORG, ORG, 1)
    o += grp(_R(cx, cy, s, -8, -42, 18, 10, ORG, EDGE, 2), alpha=1 if on else 0.25)
    return o + _wheel(cx, cy, s, -38, 24, 11, t) + _wheel(cx, cy, s, 36, 24, 11, t) + _lab(cx, cy, s, label, 62)


def hospitalbed(cx, cy, s, label="", t=0):
    o = _R(cx, cy, s, -58, -34, 8, 62, PANEL) + _R(cx, cy, s, 54, -14, 8, 42, PANEL) + _R(cx, cy, s, -50, 4, 104, 12, PANEL2)
    o += _R(cx, cy, s, -48, -8, 32, 12, SOFT, INK, 2.5) + _R(cx, cy, s, -14, -8, 66, 14, ORG, EDGE, 3)
    o += _L(cx, cy, s, -50, 16, -50, 30, INK, 3) + _L(cx, cy, s, 54, 16, 54, 30, INK, 3) + _L(cx, cy, s, -50, 30, 54, 30, INK, 3)
    return o + _C(cx, cy, s, -46, 40, 7, DARK) + _C(cx, cy, s, 50, 40, 7, DARK) + _lab(cx, cy, s, label, 62)


def firstaid(cx, cy, s, label="", t=0):
    o = path(f"M{cx - 14 * s} {cy - 24 * s} v{-12 * s} h{28 * s} v{12 * s}", "none", INK, 4)
    o += _R(cx, cy, s, -42, -26, 84, 58, WHITE, INK, 3)
    p = 1 + 0.06 * math.sin(t * 4)
    o += grp(_R(cx, cy, s, -6, -16, 12, 38, ORG, ORG, 1) + _R(cx, cy, s, -19, -3, 38, 12, ORG, ORG, 1), s=p, cx=cx, cy=cy + 3 * s)
    return o + _lab(cx, cy, s, label, 62)


NEW_OBJECTS = [chair, table, desk, sofa, bed, lamp, door, window, key, box, shoppingbag, cart, card, wallet, truck, bus, plane, ship,
               bicycle, train, camera, tv, headphones, microphone, book, pen, bottle, cup, tree, sun, moon, star, flag, pin, wifi,
               battery, pill, syringe, stethoscope, ambulance, hospitalbed, firstaid]

NEW_DOC = {
    "chair": "chair, seat, a place to sit, interview seat", "table": "table, dining table, meeting table", "desk": "desk, workstation, office desk, study desk",
    "sofa": "sofa, couch, living room, rest", "bed": "bed, sleep, rest, hotel room", "lamp": "lamp, light, reading lamp, bright idea in a room",
    "door": "door, entrance, exit, opportunity, access", "window": "window, view, outside, opening", "key": "key, access, solution, ownership, unlock",
    "box": "package, parcel, delivery, shipment, product box", "shoppingbag": "shopping bag, purchase, retail, buying",
    "cart": "shopping cart, e-commerce, checkout, store", "card": "payment card, credit or debit card, cashless payment",
    "wallet": "wallet, personal money, spending, cash on hand", "truck": "truck, lorry, logistics, freight, delivery vehicle",
    "bus": "bus, public transport, commute", "plane": "aeroplane, flight, air travel, airline", "ship": "ship, shipping, ports, sea trade, cargo",
    "bicycle": "bicycle, cycling, cheap transport, exercise", "train": "train, railway, rail transport", "camera": "camera, photo, photography, content creation",
    "tv": "television, screen, broadcast, media, watching", "headphones": "headphones, music, listening, audio, podcast",
    "microphone": "microphone, speaking, podcast, interview, voice, announcement", "book": "book, reading, study, knowledge, textbook",
    "pen": "pen, writing, signing, notes, exam", "bottle": "bottle, water, drink, liquid", "cup": "cup, coffee, tea, break, cafe",
    "tree": "tree, nature, environment, growth, forest", "sun": "sun, day, sunshine, heat, energy, morning",
    "moon": "moon, night, sleep, late hours", "star": "star, rating, favourite, quality, award", "flag": "flag, country, goal, milestone, nation",
    "pin": "map pin, location, place, address, where", "wifi": "wifi, internet, network, online, connection",
    "battery": "battery, charging, energy level, power left", "pill": "pills, medicine, drugs, tablets, treatment",
    "syringe": "syringe, injection, vaccine, needle", "stethoscope": "stethoscope, examination, check-up, listening to the heart",
    "ambulance": "ambulance, emergency, rescue, urgent care", "hospitalbed": "hospital bed, ward, admitted patient, recovery",
    "firstaid": "first aid kit, emergency supplies, safety kit",
}


PROPS = {f.__name__: f for f in [
    building, chip, bolt, coin, moneybag, stackcoins, eye, magnifier, cloud, document, newspaper, globe, rocket,
    trophy, scale, datacentre, laptop, phone, bank, house, car, factory, clock, lightbulb, gear, shield, lock,
    question, exclaim, check, cross, fire, heart, balloon, tag, calendar, person, crane, email, spreadsheet, node, chat, robot,
    businessperson, developer, customer, doctor, nurse, kid, crowd] + NEW_OBJECTS}

# Props that understand the optional "mood" field of a scene object.
CHARACTERS = {"businessperson", "developer", "customer", "doctor", "nurse", "kid", "crowd"}

PROP_DOC = {
    "building": "company / office / headquarters", "chip": "processor, GPU, semiconductor",
    "bolt": "power, electricity, energy, speed", "coin": "a single dollar / small money",
    "moneybag": "money, profit, funds", "stackcoins": "savings, pile of cash, wealth",
    "eye": "watching, scrutiny, attention, investors", "magnifier": "investigation, audit, looking closely (label shows inside)",
    "cloud": "cloud computing, uncertainty, fog", "document": "report, filing, contract, accounts",
    "newspaper": "news, press report, headline", "globe": "world, countries, global, geography",
    "rocket": "launch, growth, boom, engines", "trophy": "win, record, success", "scale": "balance, fairness, trade-off, verdict",
    "datacentre": "servers, data centres, infrastructure", "laptop": "software, work, using a product, AI tool",
    "phone": "mobile, notifications, messages", "bank": "bank, lender, finance institution", "house": "home, real estate",
    "car": "vehicle, cars", "factory": "manufacturing, industry", "clock": "time, deadline, duration",
    "lightbulb": "idea, insight, lesson", "gear": "process, mechanism, how it works", "shield": "protection, safety, hedge",
    "lock": "security, locked, restricted", "question": "uncertainty, a question", "exclaim": "warning, surprise",
    "check": "confirmed, correct, success", "cross": "wrong, blocked, removed, no", "fire": "danger, hot, urgent",
    "heart": "love, care, health", "balloon": "bubble, inflating, hype (label shows inside)", "tag": "price, label (label inside)",
    "calendar": "date, schedule (label = the date)", "person": "a person, customer, investor, staff",
    "crane": "construction, building projects", "email": "email, mail, newsletter, confirmation email",
    "spreadsheet": "spreadsheet, table of data, records, rows filling up", "node": "workflow step / automation node (label inside, e.g. 'Trigger')",
    "chat": "message, chat, customer messages, chatbot", "robot": "AI agent, AI model, bot, automation assistant",
    "businessperson": "CHARACTER: executive, boss, manager, founder, banker, employer (suit, orange tie, briefcase)",
    "developer": "CHARACTER: programmer, engineer, coder, someone working on a laptop",
    "customer": "CHARACTER: customer, shopper, buyer, client (carries an orange shopping bag)",
    "doctor": "CHARACTER: doctor, physician, medical expert, patient care (white coat, stethoscope)",
    "nurse": "CHARACTER: nurse, clinical staff, caregiver, health worker (cap with cross, clipboard)",
    "kid": "CHARACTER: child, student, young learner, the next generation (orange backpack)",
    "crowd": "CHARACTER: group of people, public, audience, population, market, employees",
}
PROP_DOC.update(NEW_DOC)
MOOD_DOC = "CHARACTER props (businessperson, developer, customer, doctor, nurse, kid, crowd) accept an optional object field " \
           "\"mood\": neutral | happy | worried | shocked. Use mood to show how people react (happy = good news or win, " \
           "worried = risk or doubt, shocked = surprise or bad news). Omit it for neutral."
