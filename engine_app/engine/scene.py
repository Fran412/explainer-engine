"""Scene compositor: spec (JSON) + time -> SVG body.

Spec schema (all keys optional except headline):
{
  "headline": "REVENUE *DOUBLED*",          # *word* is highlighted in orange
  "layout": "center|split|row3|row4|flow|hero_scene|versus|chart|hero_center",
  "objects": [{"prop": "chip", "label": "GPU", "motion": "float"}],   # character props also take "mood": neutral|happy|worried|shocked
  "hero": {"pose": "up|down|fwd|shrug|right_up|left_up|run|point|think|celebrate", "motion": "bob|jump"},
  "link": "none|arrow|coins|loop",
  "chart": {"kind": "bars_up|bars_down|line_up|line_down|pie|compare", "value": 61, "ratio": 2},
  "callout": "$115.8B",
  "text": "none"        # optional: hide ALL words in this scene (captions, headline, labels, callout)
}
"""
import math
from .gfx import *
from .props import PROPS, CHARACTERS, MOODS
from . import fx

LAYOUTS = {"center": 1, "split": 2, "row3": 3, "row4": 4, "flow": 3, "hero_scene": 2, "versus": 2, "chart": 1, "hero_center": 3}
MOTIONS = ["none", "float", "pulse", "shake", "bounce", "spin"]
LINKS = ["none", "arrow", "coins", "loop"]
POSES = ["down", "up", "fwd", "shrug", "right_up", "left_up", "run", "point", "think", "celebrate"]
HERO_MOTIONS = ["bob", "jump"]
CHARTS = ["bars_up", "bars_down", "line_up", "line_down", "pie", "compare"]

SLOTS = {
    "center": [(340, 175)], "split": [(185, 180), (495, 180)], "row3": [(120, 180), (340, 180), (560, 180)],
    "row4": [(95, 185), (260, 185), (425, 185), (590, 185)], "flow": [(340, 95), (525, 255), (155, 255)],
    "hero_scene": [(405, 180), (565, 180)], "versus": [(170, 175), (510, 175)], "chart": [(585, 105)],
    "hero_center": [(140, 150), (540, 150), (340, 92)],
}
SCALES = {"center": 1.7, "split": 1.45, "row3": 1.2, "row4": 1.0, "flow": 1.1, "hero_hero": 1.0,
          "hero_scene": 1.3, "versus": 1.4, "chart": 0.8, "hero_center": 0.9}


def hero(cx, cy, s=1.0, arms="down", t=0.0):
    """The orange hooded protagonist. Ground line is at cy + 75*s.
    Static arm poses: down up fwd shrug right_up left_up. Animated poses (use t): run point think celebrate."""
    sw = math.sin(t * 14)
    A = {"down": [(-28, 14), (28, 14)], "up": [(-34, -46), (34, -46)], "left_up": [(-34, -46), (28, 14)],
         "right_up": [(-28, 14), (34, -46)], "fwd": [(46, 8), (46, 16)], "shrug": [(-38, -24), (38, -24)],
         "run": [(-30 + 16 * sw, 10 - 14 * sw), (30 - 16 * sw, 10 + 14 * sw)],
         "point": [(-28, 14), (58 + 2 * math.sin(t * 6), -8)],
         "think": [(-28, 14), (26, 14)],
         "celebrate": [(-32 - 4 * math.sin(t * 9), -46 + 5 * math.sin(t * 9)), (32 + 4 * math.sin(t * 9 + 1), -46 + 5 * math.sin(t * 9 + 1))]}.get(arms)
    if A is None:
        A = [(-28, 14), (28, 14)]
    pre, post = "", ""
    if arms == "run":
        for k in range(3):
            f = (t * 3 + k / 3) % 1
            y = cy - 20 * s + k * 26 * s
            pre += grp(line(cx - 40 * s - f * 30 * s, y, cx - 66 * s - f * 30 * s, y, INK, 3), alpha=1 - f)
    o = "".join(line(cx + (-26 * s if dx < 0 else 26 * s), cy - 4 * s, cx + dx * s, cy + dy * s, ORG, 9) for dx, dy in A)
    if arms == "point":
        px, py = cx + A[1][0] * s, cy + A[1][1] * s
        o += circ(px + 5 * s, py, 4.5 * s, ORG, EDGE, 2)
        post += grp(line(px + 16 * s, py, px + 26 * s, py, INK, 3), alpha=0.5 + 0.5 * math.sin(t * 8))
    if arms == "think":
        hx, hy = cx + 13 * s, cy - 20 * s
        post += line(cx + 26 * s, cy - 4 * s, hx, hy, "#a63e00", 12) + line(cx + 26 * s, cy - 4 * s, hx, hy, ORG, 9) + circ(hx, hy, 4.5 * s, ORG, EDGE, 2)
        for k, (bx, by, br) in enumerate([(22, -76, 3), (29, -90, 4.5), (30, -110, 8)]):
            a2 = 0.4 + 0.6 * abs(math.sin(t * 3 - k * 0.7))
            post += grp(circ(cx + bx * s, cy + by * s, br * s, DARK, INK, 2), alpha=a2)
        post += grp(txt(cx + 30 * s, cy - 104 * s, "?", 11 * s, ORG), alpha=0.4 + 0.6 * abs(math.sin(t * 3 - 1.4)))
    if arms == "celebrate":
        for k in range(9):
            f = (t * 1.3 + k * 0.11) % 1
            x = cx + (-36 + 9 * k) * s + 4 * s * math.sin(t * 5 + k)
            y = cy - 112 * s + f * 38 * s
            col = ORG if k % 2 == 0 else INK
            post += grp(rect(x - 2.5 * s, y - 2.5 * s, 5 * s, 5 * s, col, col, 1), rot=t * 200 + k * 40, cx=x, cy=y, alpha=min(1, f * 6) * (1 - f * 0.5))
    o += poly([(cx - 30 * s, cy + 75 * s), (cx - 29 * s, cy - 4 * s), (cx - 18 * s, cy - 24 * s), (cx + 18 * s, cy - 24 * s),
               (cx + 29 * s, cy - 4 * s), (cx + 30 * s, cy + 75 * s)], ORG, EDGE, 2.5)
    o += circ(cx, cy - 42 * s, 26 * s, ORG, EDGE, 2.5)
    o += f'<ellipse cx="{cx}" cy="{cy - 42 * s}" rx="{13 * s}" ry="{15 * s}" fill="#0b0b0d"/>'
    o += poly([(cx - 16 * s, cy + 30 * s), (cx + 16 * s, cy + 30 * s), (cx + 16 * s, cy + 50 * s), (cx - 16 * s, cy + 50 * s)], "none", "#a63e00", 2.5)
    if arms == "run":
        o = grp(o, rot=9 + 2 * math.sin(t * 14), cx=cx, cy=cy + 75 * s)
    return pre + o + post


def _motion(m, t, ph, amp=1.0):
    """-> (dx, dy, scale, rot). amp scales every motion (1.0 = high energy, ~0.45 = calm)."""
    if m == "float":
        return 7 * amp * math.cos(t * 1.7 + ph), 13 * amp * math.sin(t * 2.3 + ph), 1, 3 * amp * math.sin(t * 1.9 + ph)
    if m == "pulse":
        return 0, 0, 1 + 0.11 * amp * math.sin(t * 4.0 + ph), 0
    if m == "shake":
        return 4 * amp * math.sin(t * 38 + ph), 2 * amp * math.cos(t * 31 + ph), 1, 0
    if m == "bounce":
        return 0, -30 * amp * abs(math.sin(t * 3.2 + ph)), 1, 0
    if m == "spin":
        return 0, 0, 1, 22 * amp * math.sin(t * 2.2 + ph)
    return 5 * amp * math.cos(t * 1.3 + ph), 8 * amp * math.sin(t * 1.9 + ph), 1, 0      # "none" still breathes


HEROPOS = {"hero_scene": (130, 200, 1.25), "hero_center": (340, 250, 1.1), "chart": (85, 215, 1.0),
           "center": (95, 215, 1.0), "split": (340, 225, 0.9), "versus": (340, 250, 0.7)}


def _strip(spec):
    """Scene with "text": "none" shows no words at all: no prop labels, no callout, no chart labels."""
    if spec.get("text") != "none":
        return spec
    sp = dict(spec)
    sp["callout"] = None
    sp["objects"] = [dict(o, label="") for o in (spec.get("objects") or []) if isinstance(o, dict)]
    if isinstance(spec.get("chart"), dict):
        sp["chart"] = {**{k: v for k, v in spec["chart"].items() if k != "labels"}, "_notext": True}
    return sp


def _slots(spec):
    lay = spec.get("layout", "center")
    if lay not in LAYOUTS:
        lay = "center"
    objs = (spec.get("objects") or [])[:LAYOUTS[lay]]
    slots = SLOTS[lay]
    if lay == "hero_scene" and len(objs) == 1:
        slots = [(450, 180)]
    return lay, objs, slots


def centers(spec):
    """Scene-space centres of everything the camera can focus on (objects first, then the hero)."""
    spec = _strip(spec)
    lay, objs, slots = _slots(spec)
    c = [slots[min(i, len(slots) - 1)] for i in range(len(objs))]
    if lay == "chart":
        c = [(340, 190)] + c
    h = spec.get("hero")
    if h and HEROPOS.get(lay):
        c.append((HEROPOS[lay][0], HEROPOS[lay][1] - 10))
    return c or [(340, 191)]


def _chart(c, t, callout):
    kind = c.get("kind", "bars_up")
    x0, x1, yb, ht = 150, 530, 300, 190
    o = line(x0 - 10, yb + 6, x1 + 10, yb + 6, INK, 3) + line(x0 - 10, yb + 6, x0 - 10, yb - ht - 16, INK, 3)
    if kind in ("bars_up", "bars_down"):
        hs = [0.3, 0.5, 0.75, 1.0] if kind == "bars_up" else [1.0, 0.75, 0.5, 0.3]
        for i, h in enumerate(hs):
            g = ez((t - (0.3 + 0.55 * i)) / 0.55)
            hh = ht * h * g
            o += _bar(x0 + 20 + i * 90, yb, 64, ht * h, g, i == 3)
    elif kind in ("line_up", "line_down"):
        pts = [(150, 285), (225, 245), (290, 262), (370, 195), (445, 165), (530, 100)]
        if kind == "line_down":
            pts = [(x, 385 - y) for x, y in pts]
        p = ez(t / 2.0)
        n = len(pts) - 1
        seg = p * n
        vis = [pts[0]]
        for i in range(1, len(pts)):
            if seg >= i:
                vis.append(pts[i])
            elif seg > i - 1:
                f = seg - (i - 1)
                vis.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f))
        if len(vis) < 2:
            vis.append((pts[0][0] + 0.1, pts[0][1]))
        o += poly(vis, "none", ORG, 7, False)
        o += circ(vis[-1][0], vis[-1][1], 9, ORG, EDGE, 3)
    elif kind == "pie":
        val = float(c.get("value", 60))
        r = 78
        circum = 2 * math.pi * r
        fill = circum * val / 100 * ez(t / 1.3)
        o = (f'<circle cx="340" cy="195" r="{r}" fill="none" stroke="{PANEL3}" stroke-width="26"/>'
             f'<circle cx="340" cy="195" r="{r}" fill="none" stroke="{ORG}" stroke-width="26" stroke-dasharray="{fill:.1f} {circum:.1f}"'
             f' transform="rotate(-90 340 195)"/>')
        if not c.get("_notext"):
            o += txt(340, 210, f"{int(round(val * ez(t / 1.3)))}%", 44)
    elif kind == "compare":
        ratio = float(c.get("ratio", 2))
        g1, g2 = ez(t / 0.8), ez((t - 1.0) / 1.2)
        o += _bar(220, yb, 90, 70, g1, False) + _bar(400, yb, 90, min(185, 70 * ratio), g2, True)
        if not c.get("_notext"):
            o += grp(txt(445, yb - min(185, 70 * ratio) - 14, f"x{ratio:g}", 36, ORG), alpha=ez((t - 2.2) / 0.5))
        lb = c.get("labels")
        if lb and len(lb) >= 2:
            o += txt(265, yb + 28, str(lb[0])[:14], 16) + txt(445, yb + 28, str(lb[1])[:14], 16)
    return o


def _bar(x, yb, w, h, g, hot):
    hh = max(h * g, 0.1)
    return grp(rect(x, yb - hh, w, hh, ORG if hot else PANEL, EDGE if hot else INK), alpha=1 if hh > 3 else 0)


def _link_pts(lay, pos, scs):
    L = []
    if lay in ("split", "row3", "row4", "hero_scene"):
        for i in range(len(pos) - 1):
            L.append((pos[i], pos[i + 1], scs))
    elif lay == "flow":
        for i in range(len(pos)):
            L.append((pos[i], pos[(i + 1) % len(pos)], scs))
    return L


def bbox(spec):
    """Scene-space box (x0, y0, x1, y1) around everything that must stay on screen: objects, labels, hero, chart, callout."""
    spec = _strip(spec)
    lay, objs, slots = _slots(spec)
    sc = SCALES.get(lay, 1.2)
    xs0, ys0, xs1, ys1 = [], [], [], []

    def add(x0, y0, x1, y1):
        xs0.append(x0); ys0.append(y0); xs1.append(x1); ys1.append(y1)
    for i in range(len(objs)):
        cx, cy = slots[min(i, len(slots) - 1)]
        add(cx - 64 * sc, cy - 66 * sc - 30, cx + 64 * sc, cy + 80 * sc)      # prop + label + float/bounce room
    if lay == "chart":
        add(125, 80, 555, 322)
    h = spec.get("hero")
    if h and HEROPOS.get(lay):
        hx, hy, hs = HEROPOS[lay]
        add(hx - 40 * hs, hy - 72 * hs - 46, hx + 40 * hs, hy + 80 * hs)
    if spec.get("callout"):
        add(230, 318, 450, 366 if lay == "chart" else 350)
    if lay == "versus":
        add(325, 60, 355, 305)
    if not xs0:
        return (40, 60, 640, 330)
    m = 14
    return (min(xs0) - m, min(ys0) - m, max(xs1) + m, max(ys1) + m)


_DIRS = [(-1, 0), (1, 0), (0, 1), (0, -1)]


def compose(spec, t, D):
    spec = _strip(spec)
    hype = bool(spec.get("_hype"))
    amp = 1.0 if hype else 0.45
    cont = bool(spec.get("_cont"))
    ta = t + float(spec.get("_t0", 0.0))                  # animation clock (continues across sub-shots)
    lay, objs, slots = _slots(spec)
    sc = SCALES.get(lay, 1.2)
    o = ""
    pos = []
    if lay == "chart":
        o += _chart(spec.get("chart") or {"kind": "bars_up"}, ta, spec.get("callout"))
    if lay == "versus":
        o += line(340, 70, 340, 300, INK, 3, "8 7") + grp(txt(340, 195, "VS", 34, ORG), alpha=1 if cont else ez((ta - 0.4) / 0.3))
    for i, ob in enumerate(objs):
        cx, cy = slots[min(i, len(slots) - 1)]
        pos.append((cx, cy))
        fn = PROPS.get(ob.get("prop"), PROPS["question"])
        dx, dy, ms, rot = _motion(ob.get("motion", "none"), ta, i * 1.3, amp)
        if cont:
            p = 1.0
        else:
            p = cl((ta - 0.04 - 0.16 * i) / 0.5)
        e = fx.out_back(p) if hype else ez(p)
        ddx, ddy = _DIRS[(i + int(spec.get("_seed", 0))) % 4]
        fly = (1 - e) * (1.0 if hype else 0.0)
        if ob.get("prop") in CHARACTERS:
            drawn = fn(cx, cy, sc, str(ob.get("label", "")), ta, mood=ob.get("mood", "neutral"))
        else:
            drawn = fn(cx, cy, sc, str(ob.get("label", "")), ta)
        o += grp(drawn, dx=dx + ddx * 200 * fly, dy=dy + ddy * 120 * fly,
                 s=(0.55 + 0.45 * e) * ms, rot=rot + ddx * 25 * fly, alpha=1 if cont else cl(p * 5), cx=cx, cy=cy)
        if hype and not cont:
            o += fx.burst(cx, cy, (ta - 0.04 - 0.16 * i - 0.30) / 0.45)
    link = spec.get("link", "none")
    if link != "none" and len(pos) > 1:
        r = 56 * sc
        for (a, b, _) in _link_pts(lay, pos, sc):
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            a2 = (a[0] + r * math.cos(ang), a[1] + r * math.sin(ang))
            b2 = (b[0] - r * math.cos(ang), b[1] - r * math.sin(ang))
            if math.hypot(b2[0] - a2[0], b2[1] - a2[1]) < 24:
                continue
            al = 1 if cont else ez((ta - 0.5) / 0.3)
            o += grp(arrow(a2[0], a2[1], b2[0], b2[1]), alpha=al)
            if link in ("coins", "loop"):
                for k in range(4):
                    f = (ta * (0.9 if hype else 0.5) + k / 4) % 1
                    env = min(1, f * 6) * min(1, (1 - f) * 6)
                    o += grp(PROPS["coin"](a2[0] + (b2[0] - a2[0]) * f, a2[1] + (b2[1] - a2[1]) * f, 0.6, "", ta), alpha=env * al)
    h = spec.get("hero")
    if isinstance(h, str):
        h = {"pose": h}
    if h:
        pose = h.get("pose", "down") if h.get("pose") in POSES else "down"
        mot = h.get("motion", "bob")
        pos_h = HEROPOS.get(lay)
        if pos_h:
            hx, hy, hs = pos_h
            by = 5 * amp * math.sin(2 * math.pi * 1.6 * ta) if mot == "bob" else -42 * amp * abs(math.sin(2 * math.pi * 1.0 * ta))
            run = 0.0 if (cont or not hype) else (1 - fx.out_back(cl(ta / 0.6))) * -190      # the hero runs in from the left
            run_bob = -10 * abs(math.sin(ta * 14)) * (1 - cl(ta / 0.6)) if (hype and not cont) else 0
            o += grp(hero(hx, hy + by + run_bob, hs, pose, ta), dx=run)
    if spec.get("callout"):
        cyc = 352 if lay == "chart" else 332
        q = 1 if cont else cl((ta - 0.5) / 0.3)
        o += grp(txt(340, cyc, str(spec["callout"]), 34, ORG), alpha=cl(q * 3), s=(0.5 + 0.5 * (fx.out_back(q) if hype else q)), cx=340, cy=cyc - 12)
    return o
