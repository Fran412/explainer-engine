"""Stage library, part 4: mechanics and household pieces (heat, water, magnets, springs, switches, gears)."""
import math

from . import stage as S
from .stage import f, T, _pl
from .stage_lib import col, lite, dark, mix, vgrad, rr, pg, ci, ln, pth, shadow


def k_flame(c, p):
    """Origin at the bottom centre. props: intensity 0-1."""
    it = max(0.1, min(1.0, p.get("intensity", 1.0)))
    tip = 5 * math.sin(c.t * 11) + 3 * math.sin(c.t * 19 + 1)
    h = 86 * (0.55 + 0.45 * it) + 4 * math.sin(c.t * 14)

    def blob(k, fill, op=1.0):
        return pth(f"M {-30 * k:.1f} 0 C {-44 * k:.1f} {-h * 0.35 * k:.1f} {-14 * k:.1f} {-h * 0.58 * k:.1f} {tip * k:.1f} {-h * k:.1f} "
                   f"C {12 * k:.1f} {-h * 0.6 * k:.1f} {46 * k:.1f} {-h * 0.36 * k:.1f} {30 * k:.1f} 0 Z", fill, "none", 0, op)
    return blob(1.0, "#ff6a1a") + blob(0.7, "#ffb21e") + blob(0.4, "#fff3b0")


def k_steam(c, p):
    """Origin at the bottom centre. props: amount 0-1."""
    amt = max(0.0, min(1.0, p.get("amount", 1.0)))
    o = ""
    for i in range(5):
        u = (c.t * 0.42 + i / 5) % 1.0
        x = math.sin(u * 6 + i * 1.7) * (10 + 14 * u) + (i - 2) * 9
        o += ci(x, -u * 120, 9 + 20 * u, "#cfd8ff", "none", 0, (1 - u) * 0.6 * amt)
    return o


def k_thermometer(c, p):
    v = max(0.0, min(1.0, p.get("value", 0.5)))
    hot = mix("#4d8dff", "#ff4b4b", v)
    o = rr(-11, -78, 22, 128, 11, "#10162a", "#ffffff", 2.4) + ci(0, 56, 22, "#10162a", "#ffffff", 2.4)
    o += ci(0, 56, 15, hot) + rr(-4.5, 50 - 118 * v, 9, 6 + 118 * v, 4.5, hot, "none", 0)
    for i in range(6):
        o += ln(14, -70 + i * 22, 22 if i % 2 == 0 else 19, -70 + i * 22, "#9aa3bd", 2)
    if p.get("label"):
        o += T(0, 98, str(p["label"]), 14, "#8d97b8", "middle", 2)
    return o


def k_magnet(c, p):
    st = max(0.0, min(1.0, p.get("strength", 1.0)))
    body = "#aab3c8" if st > 0.2 else "#6b7388"
    o = ""
    for k, a in enumerate((1.0, 0.7, 0.45)):
        rr_ = 22 + k * 15
        o += pth(f"M {-34 - k * 2:.1f} {-62 - k * 7:.1f} Q 0 {-118 - k * 16:.1f} {34 + k * 2:.1f} {-62 - k * 7:.1f}", "none", "#9fc8ff", 3.2,
                 min(1.0, st * a * (0.7 + 0.3 * math.sin(c.t * 4 - k))))
    o += pth("M -34 -40 L -34 8 A 34 34 0 0 0 34 8 L 34 -40", "none", body, 24)
    o += rr(-46, -56, 24, 24, 3, "#e5393f" if st > 0.2 else "#7a4a4d", "#ffffff", 2) + rr(22, -56, 24, 24, 3, "#4d8dff" if st > 0.2 else "#4b5878", "#ffffff", 2)
    return o


def k_spring(c, p):
    comp = max(0.0, min(1.0, p.get("compress", 0.0)))
    h = 110 * (1 - 0.62 * comp)
    n = 8
    pts = [(0, -h / 2)]
    for i in range(1, n * 2):
        pts.append((22 if i % 2 else -22, -h / 2 + h * i / (n * 2)))
    pts.append((0, h / 2))
    clr = col(p.get("color", "#cfd6ea"))
    return rr(-30, -h / 2 - 10, 60, 8, 3, "#3a4570", "#ffffff", 1.8) + _pl(pts, clr, 5) + rr(-30, h / 2 + 2, 60, 8, 3, "#3a4570", "#ffffff", 1.8)


def k_lever(c, p):
    on = max(0.0, min(1.0, p.get("on", 0.0)))
    ang = math.radians(-90 - 42 + 84 * on)
    tx, ty = 70 * math.cos(ang), 24 + 70 * math.sin(ang)
    clr = mix("#e5393f", "#27d17f", on)
    o = rr(-56, 22, 112, 28, 6, "#1a2142", "#ffffff", 2.2) + ln(0, 24, tx, ty, "#cfd6ea", 9) + ci(tx, ty, 12, clr, "#ffffff", 2.2) + ci(0, 24, 9, "#3a4570", "#ffffff", 2)
    if 0.05 < on < 0.95:
        for i in range(4):
            a = i * 1.5 + c.t * 20
            o += ln(math.cos(a) * 16, 24 + math.sin(a) * 16, math.cos(a) * 28, 24 + math.sin(a) * 28, "#ffd98a", 3)
    if p.get("label"):
        o += T(0, 76, str(p["label"]), 14, "#8d97b8", "middle", 2)
    return o


def k_pot(c, p):
    """Origin at the bottom centre. props: water 0-1, boil 0-1, lid 0-1 (open), rice 0-1, color."""
    water, boil, lid, rice = (max(0.0, min(1.0, p.get(k, d))) for k, d in (("water", 0.6), ("boil", 0.0), ("lid", 0.0), ("rice", 0.0)))
    body = col(p.get("color", "#8d97b8"))
    o = shadow(100, 0.35) + rr(-98, -66, 20, 10, 5, "#3a4570", "#ffffff", 1.8) + rr(78, -66, 20, 10, 5, "#3a4570", "#ffffff", 1.8)
    o += rr(-80, -100, 160, 100, 12, vgrad(c, "pt", body, 0.2, 0.35), "#ffffff", 2.6)
    wl = 80 * water
    if wl > 2:
        wc = mix("#46b9e8", "#d8f3ff", rice * 0.6)
        wave = "".join(f"L {-76 + i * 19:.1f} {-8 - wl + 2.5 * math.sin(c.t * (3 + 6 * boil) + i):.1f} " for i in range(9))
        o += pth(f"M -76 -6 {wave}L 76 -6 Z", wc, "none", 0, 0.9)
        for i in range(int(boil * 9)):
            u = (c.t * (0.7 + 0.5 * boil) + i * 0.37) % 1.0
            o += ci(-60 + (i * 53) % 120, -10 - u * wl, 3 + 3 * (i % 2), "#ffffff", "none", 0, (1 - u) * 0.8)
    for i in range(int(rice * 26)):
        o += ci(-66 + (i * 37) % 132, -10 - (i * 23) % 30, 3, "#fbf6e6", "none", 0, 0.95)
    o += rr(-86, -112 - lid * 34, 172, 14, 6, "#cfd6ea", "#ffffff", 2.2) + ci(0, -118 - lid * 34, 7, "#7d86a3", "#ffffff", 1.6)
    return o


def k_droplet(c, p):
    clr = col(p.get("color", "#46b9e8"))
    g = vgrad(c, "dr", clr, 0.3, 0.25)
    return pth("M 0 -44 C 20 -14 30 2 30 16 A 30 30 0 0 1 -30 16 C -30 2 -20 -14 0 -44 Z", g, "#ffffff", 2.4) + pth("M -14 8 Q -14 20 -4 24", "none", "#ffffff", 3, 0.7)


def _gear(cx, cy, r, teeth, rot, color):
    pts = []
    for i in range(teeth * 4):
        a = rot + i * 2 * math.pi / (teeth * 4)
        rad = r * (1.22 if i % 4 in (0, 1) else 1.0)
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pg(pts, color, "#ffffff", 2.2) + ci(cx, cy, r * 0.35, "#0b0f1f", "#ffffff", 2)


def k_gears(c, p):
    sp = p.get("speed", 1.0)
    a = c.t * 0.9 * sp
    return _gear(-28, 0, 36, 10, a, "#3a5fcf") + _gear(40, 24, 24, 7, -a * 10 / 7 + 0.2, col("orange"))


def register():
    S.KINDS.update({n[2:]: fn for n, fn in globals().items() if n.startswith("k_") and callable(fn)})


register()
