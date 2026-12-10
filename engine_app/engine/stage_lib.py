"""Stage library, part 1: shared helpers, people, buildings, vehicles.
Every kind is  k_name(ctx, props) -> svg string  in local coordinates (ground-standing things have their origin at
the ground centre, floating things at their centre). Registered into stage.KINDS at import."""
import math
import random

from . import stage as S
from .stage import C, f, esc, T, tw, _grad, _pl, _partial, GROUND

C.update({"purple": "#8b5cf6", "teal": "#14b8a6", "orange": "#ff7a1a", "pink": "#ec4899", "slate": "#1d2539", "navy": "#12203f",
          "brown": "#7a5538", "money": "#2fbf71", "paper": "#f3efe2", "yellow": "#facc15"})


def col(n):
    return C.get(n, n)


def _rgb(h):
    h = col(h).lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(int(round(x + (y - x) * t)) for x, y in zip(ra, rb))


def lite(c, t=0.35):
    return mix(c, "#ffffff", t)


def dark(c, t=0.45):
    return mix(c, "#000000", t)


def vgrad(c, key, base, a=0.28, b=0.42):
    return _grad(c, f"{key}_{c.id}", [(0, lite(base, a), 1), (1, dark(base, b), 1)])


def rr(x, y, w, h, r=6, fill="#222", stroke="#fff", sw=2.4, op=1.0):
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-opacity="{op}" stroke-linejoin="round"/>')


def pg(pts, fill="#222", stroke="#fff", sw=2.4):
    return f'<polygon points="{" ".join(f"{f(x)},{f(y)}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


def ci(x, y, r, fill="#222", stroke="none", sw=2.4, op=1.0):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>'


def ln(x1, y1, x2, y2, stroke="#fff", w=2.4, op=1.0):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round"/>'


def pth(d, fill="none", stroke="#fff", sw=2.4, op=1.0):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"/>'


def shadow(w=30, op=0.4):
    return f'<ellipse cx="0" cy="0" rx="{w}" ry="5" fill="#000" fill-opacity="{op}"/>'


# ------------------------------------------------------------------------------------------------ people
SKIN = {"light": "#f0c4a3", "tan": "#d9a67d", "brown": "#a8714c", "dark": "#7a4a30", "deep": "#5a3524"}


def k_person(c, p):
    outfit = p.get("outfit", "casual")
    base = col(p.get("coat", p.get("color", "blue")))
    _r, _g, _b = _rgb(base)
    if 0.299 * _r + 0.587 * _g + 0.114 * _b < 90:      # very dark clothes vanish on the dark stage
        base = lite(base, 0.5)
    skin = SKIN.get(p.get("skin", ""), p.get("skin", "#e3b08f"))
    hair = p.get("hair", p.get("hat", "short"))
    hcol = col(p.get("hair_color", "#231a16"))
    pose = p.get("pose", "stand")
    acc = p.get("accessory", "none")
    pants = col(p.get("pants", "#161b2e"))
    moving = abs(c.vx) > 8
    sw = math.sin(p["_x"] * 0.075) * 20 if moving else 0
    br = 0 if moving else 1.2 * math.sin(c.t * 2.2)
    o = shadow(26)
    if outfit == "dress":
        o += pg([(-17, -50 + br), (17, -50 + br), (26, -12), (-26, -12)], base, "#ffffff", 1.8)
        for sg in (-1, 1):
            o += ln(sg * 6, -12, sg * 6 + sg * sw * 0.5, -3, skin, 8)
    else:
        for sg in (-1, 1):
            o += ln(sg * 6, -44, sg * 6 + sg * sw * 0.6, -3, pants, 11)
            o += f'<ellipse cx="{f(sg * 6 + sg * sw * 0.6 + 4)}" cy="-3" rx="9" ry="4.5" fill="#0b0d16"/>'
    if hair in ("hijab",):
        o += pg([(-20, -100 + br), (20, -100 + br), (24, -52), (-24, -52)], mix(base, "#000", 0.1), "#ffffff", 1.4)
    tcol = {"suit": mix(base, "#000", 0.1), "coat": "#f4f6fb", "scrubs": col(p.get("color", "teal")), "hoodie": base}.get(outfit, base)
    if outfit == "hoodie":
        o += ci(0, -102 + br, 17, dark(tcol, 0.25), "#ffffff", 1.2)
    o += rr(-19, -98 + br, 38, 58, 13, tcol, "#ffffff", 1.8, 0.5)
    if outfit == "suit":
        o += pg([(-8, -98 + br), (0, -80 + br), (8, -98 + br)], "#f4f6fb", "none") + pg([(-3, -92 + br), (3, -92 + br), (4, -66 + br), (0, -62 + br), (-4, -66 + br)], col(p.get("tie", "red")), "none")
    elif outfit == "coat":
        o += ln(0, -96 + br, 0, -40, "#9aa3bd", 1.6) + rr(6, -72 + br, 10, 9, 2, "#e1e6f2", "#9aa3bd", 1)
        o += pth(f"M -10 {f(-98 + br)} L 0 {f(-82 + br)} L 10 {f(-98 + br)}", "none", "#1d2440", 3)
    elif outfit == "scrubs":
        o += pth(f"M -9 {f(-98 + br)} L 0 {f(-84 + br)} L 9 {f(-98 + br)}", "none", lite(tcol, 0.5), 3) + rr(5, -70 + br, 10, 9, 2, dark(tcol, 0.2), "none", 0)
    elif outfit == "hoodie":
        o += rr(-11, -66 + br, 22, 12, 4, dark(tcol, 0.2), "none", 0) + ln(-4, -92 + br, -4, -80 + br, "#ffffff", 1.6) + ln(4, -92 + br, 4, -80 + br, "#ffffff", 1.6)
    # arms
    sh = -92 + br
    hands = {"stand": [(-20 + sw * 0.4, -58), (20 - sw * 0.4, -58)], "point": [(-20, -58), (50, -96)], "hold": [(14, -68), (26, -72)],
             "cheer": [(-34, -124), (34, -124)], "shock": [(-24, -112), (24, -112)], "think": [(-20, -58), (8, -96)]}.get(pose, [(-20, -58), (20, -58)])
    arm_c = tcol if outfit != "coat" else "#e9edf7"
    for sg, (hx, hy) in zip((-1, 1), hands):
        o += ln(sg * 17, sh, hx, hy, arm_c, 9) + ci(hx, hy, 5.2, skin)
    rhx, rhy = hands[1]
    # head + hair
    hy0 = -112 + br
    if hair == "afro":
        o += ci(0, hy0 - 2, 19, hcol)
    if hair == "long":
        o += rr(-16, hy0 - 6, 32, 38, 12, hcol, "none", 0)
    o += ci(0, hy0, 14, skin)
    if hair == "short":
        o += pth(f"M -14 {f(hy0 - 2)} A 14 14 0 0 1 14 {f(hy0 - 2)} Q 4 {f(hy0 - 10)} -14 {f(hy0 - 2)} Z", hcol, hcol, 1)
    elif hair == "long":
        o += pth(f"M -15 {f(hy0 + 2)} A 15 15 0 0 1 15 {f(hy0 + 2)} L 12 {f(hy0 - 6)} Q 0 {f(hy0 - 14)} -12 {f(hy0 - 6)} Z", hcol, hcol, 1)
    elif hair == "bun":
        o += pth(f"M -14 {f(hy0 - 2)} A 14 14 0 0 1 14 {f(hy0 - 2)} Q 0 {f(hy0 - 9)} -14 {f(hy0 - 2)} Z", hcol, hcol, 1) + ci(0, hy0 - 17, 6, hcol)
    elif hair == "cap":
        o += pth(f"M -15 {f(hy0 - 2)} A 15 15 0 0 1 15 {f(hy0 - 2)} Z", dark(base, 0.2), "#c9d8ff", 1.2) + rr(2, hy0 - 5, 20, 4, 2, dark(base, 0.2), "none", 0)
    elif hair == "bowler":
        o += pth(f"M -12 {f(hy0 - 6)} A 12 14 0 0 1 12 {f(hy0 - 6)} Z", "#2a1d14", "#c9b08a", 1.2) + rr(-19, hy0 - 7, 38, 4, 2, "#2a1d14", "none", 0)
    elif hair == "hijab":
        o += pth(f"M -17 {f(hy0 + 14)} A 17 18 0 1 1 17 {f(hy0 + 14)} Q 0 {f(hy0 + 22)} -17 {f(hy0 + 14)} Z", mix(base, "#000", 0.1), "#ffffff", 1.4) + ci(0, hy0 + 1, 10.5, skin)
    # accessory in the hand
    if acc == "briefcase":
        o += rr(rhx - 14, rhy + 2, 28, 20, 3, "#6b4a33", "#fff2c0", 1.6) + rr(rhx - 5, rhy - 3, 10, 5, 2, "none", "#fff2c0", 1.6)
    elif acc == "phone":
        o += rr(rhx - 5, rhy - 12, 10, 18, 2, "#10131f", "#ffffff", 1.4) + rr(rhx - 3.5, rhy - 10, 7, 13, 1, "#4d8dff", "none", 0)
    elif acc == "clipboard":
        o += rr(rhx - 11, rhy - 16, 22, 28, 3, "#d6c9a2", "#ffffff", 1.4) + rr(rhx - 5, rhy - 19, 10, 5, 2, "#8c8470", "none", 0) + ln(rhx - 7, rhy - 8, rhx + 7, rhy - 8, "#6a6a6a", 1.2) + ln(rhx - 7, rhy - 2, rhx + 7, rhy - 2, "#6a6a6a", 1.2)
    elif acc == "bag":
        o += ln(rhx, rhy, rhx, rhy + 8, "#fff", 2) + rr(rhx - 11, rhy + 6, 22, 26, 3, col(p.get("bag", "gold")), "#ffffff", 1.6)
    elif acc == "laptop":
        o += rr(rhx - 14, rhy - 4, 28, 3, 1, "#cfd6ea", "none", 0) + pg([(rhx - 14, rhy - 4), (rhx - 8, rhy - 22), (rhx + 14, rhy - 22), (rhx + 14, rhy - 4)], "#1d2440", "#ffffff", 1.4)
    elif acc == "papers":
        o += rr(rhx - 10, rhy - 18, 20, 26, 1, "#f3efe2", "#9aa3bd", 1) + ln(rhx - 6, rhy - 10, rhx + 6, rhy - 10, "#6a6a6a", 1.2)
    elif acc == "megaphone":
        o += pg([(rhx, rhy - 4), (rhx + 22, rhy - 14), (rhx + 22, rhy + 8), (rhx, rhy + 4)], col("orange"), "#ffffff", 1.6)
    return o


def k_crowd(c, p):
    n, o = int(p.get("n", 5)), ""
    cols = [p.get("color", "blue"), "orange", "teal", "purple", "gold", "pink"]
    skins = ["light", "tan", "brown", "dark", "deep"]
    hairs = ["short", "bun", "afro", "long", "cap", "short"]
    sp = p.get("spacing", 62)
    for i in range(n):
        x = (i - (n - 1) / 2) * sp
        dy = -4 * abs(math.sin(c.t * 2.4 + i * 1.7)) if p.get("bounce") else 0
        sub = {"coat": cols[i % len(cols)], "skin": skins[i % 5], "hair": hairs[i % 6], "outfit": "casual", "_x": 0,
               "pose": p.get("pose", "stand"), "s": 1}
        o += f'<g transform="translate({f(x)},{f(dy + (i % 2) * -10)}) scale(0.85)">{k_person(c, sub)}</g>'
    return o


# ------------------------------------------------------------------------------------------------ buildings
def _windows(c, x0, y0, cols, rows, ww, wh, gx, gy, lit, seed, lcol="#ffd98a"):
    rnd, o = random.Random(seed), ""
    for r in range(rows):
        for q in range(cols):
            on = rnd.random() < lit
            fl = 0.85 + 0.15 * math.sin(c.t * 2 + r * 1.3 + q) if on else 1
            o += rr(x0 + q * (ww + gx), y0 + r * (wh + gy), ww, wh, 1.5, lcol if on else "#141a2b", "#3a4570", 1.2, 1) if not on else \
                f'<rect x="{f(x0 + q * (ww + gx))}" y="{f(y0 + r * (wh + gy))}" width="{ww}" height="{wh}" rx="1.5" fill="{lcol}" fill-opacity="{f(fl)}" stroke="#3a4570" stroke-width="1.2"/>'
    return o


def k_building(c, p):
    t = p.get("type", "office")
    base = col(p.get("color", "slate"))
    acc = col(p.get("accent", "blue"))
    sign = p.get("sign", "")
    lit = p.get("lit", 0.5)
    seed = int(p.get("seed", 3))
    g = vgrad(c, "bd", base, 0.12, 0.3)
    ed = "#4a5578"
    o = shadow(p.get("w", 160) * 0.55, 0.3)
    if t in ("office", "tower"):
        w, h = p.get("w", 130 if t == "office" else 96), p.get("h", 250 if t == "office" else 340)
        o += rr(-w / 2, -h, w, h, 3, g, ed, 2.4)
        if t == "tower":
            o += ln(0, -h, 0, -h - 40, ed, 3) + ci(0, -h - 42, 3.5, "#ff4b4b") + rr(-w / 2 - 6, -h - 8, w + 12, 8, 2, base, ed, 2)
        cols = max(2, int((w - 18) // 26))
        rows = max(2, int((h - 30) // 34))
        o += _windows(c, -w / 2 + 12, -h + 16, cols, rows, 16, 20, (w - 24 - cols * 16) / max(1, cols - 1), 14, lit, seed)
        o += rr(-16, -34, 32, 34, 2, "#10162a", ed, 2) + (T(0, -h + 10, sign, 12, acc, "middle", 2) if sign else "")
    elif t == "bank":
        w, h = p.get("w", 280), p.get("h", 170)
        o += rr(-w / 2, -h + 36, w, h - 36, 2, g, ed, 2.4) + pg([(-w / 2 - 8, -h + 36), (0, -h), (w / 2 + 8, -h + 36)], mix(base, "#fff", 0.08), ed, 2.4)
        o += ci(0, -h + 22, 9, "none", acc, 2) + T(0, -h + 26, "$", 12, acc)
        for q in range(6):
            o += rr(-w / 2 + 22 + q * (w - 56) / 5, -h + 44, 14, h - 62, 2, "#cfd6ea", "#9aa3bd", 1.4)
        o += rr(-w / 2 - 6, -18, w + 12, 8, 2, "#aab3c8", ed, 1.6) + rr(-w / 2 - 14, -10, w + 28, 10, 2, "#8791ab", ed, 1.6)
        if sign:
            o += rr(-60, -h + 58, 120, 22, 3, "#10162a", acc, 1.6) + T(0, -h + 74, sign, 13, acc, "middle", 2)
    elif t == "shop":
        w, h = p.get("w", 230), p.get("h", 150)
        o += rr(-w / 2, -h, w, h, 3, g, ed, 2.4)
        sw = w / 8
        for q in range(8):
            o += pg([(-w / 2 + q * sw, -h + 28), (-w / 2 + (q + 1) * sw, -h + 28), (-w / 2 + (q + 1) * sw + 3, -h + 54), (-w / 2 + q * sw - 3, -h + 54)], acc if q % 2 == 0 else "#f4f6fb", "none")
        o += rr(-w / 2 + 14, -h + 66, w * 0.5, h - 80, 3, "#ffe2a0", ed, 2) + rr(w / 2 - 70, -h + 66, 54, h - 66, 2, "#2a1f18", ed, 2) + ci(w / 2 - 28, -h * 0.35, 2.6, "#ffd98a")
        o += rr(-w / 2 + 18, -h + 4, w - 36, 22, 3, "#10162a", acc, 1.6) + (T(0, -h + 20, sign or "SHOP", 14, "#ffffff", "middle", 2))
    elif t == "house":
        w, h = p.get("w", 200), p.get("h", 140)
        o += rr(-w / 2, -h + 40, w, h - 40, 2, g, ed, 2.4) + pg([(-w / 2 - 12, -h + 40), (0, -h), (w / 2 + 12, -h + 40)], dark(acc, 0.25), ed, 2.4)
        o += rr(w / 4, -h + 8, 18, 40, 2, base, ed, 2) + rr(-18, -64, 36, 64, 3, "#2a1f18", ed, 2) + ci(10, -32, 2.6, "#ffd98a")
        for wx in (-w / 2 + 20, w / 2 - 56):
            o += rr(wx, -h + 62, 36, 32, 2, "#ffd98a", ed, 2) + ln(wx + 18, -h + 62, wx + 18, -h + 94, ed, 1.6)
    elif t == "factory":
        w, h = p.get("w", 300), p.get("h", 160)
        o += rr(-w / 2, -h + 30, w, h - 30, 2, g, ed, 2.4)
        for q in range(4):
            x0 = -w / 2 + q * w / 4
            o += pg([(x0, -h + 30), (x0, -h), (x0 + w / 4, -h + 30)], mix(base, "#fff", 0.06), ed, 2)
        for cx_ in (w / 2 - 50, w / 2 - 90):
            o += rr(cx_ - 10, -h - 40, 20, 80, 2, "#2a3150", ed, 2)
            for k in range(3):
                ph = (c.t * 0.5 + k / 3 + cx_ * 0.01) % 1
                o += ci(cx_ + 14 * ph, -h - 48 - 40 * ph, 8 + 12 * ph, "#9aa3bd", op=0.35 * (1 - ph))
        o += _windows(c, -w / 2 + 16, -h + 50, 6, 1, 28, 22, 10, 0, lit, seed) + rr(-34, -68, 68, 68, 2, "#10162a", ed, 2)
        for q in range(4):
            o += ln(-34, -60 + q * 14, 34, -60 + q * 14, ed, 1.4)
    elif t == "hospital":
        w, h = p.get("w", 260), p.get("h", 200)
        o += rr(-w / 2, -h, w, h, 3, mix(base, "#fff", 0.1), ed, 2.4) + rr(-30, -h - 18, 60, 24, 2, acc, "#ffffff", 2)
        o += rr(-4, -h - 14, 8, 16, 1, "#fff", "none", 0) + rr(-8, -h - 10, 16, 8, 1, "#fff", "none", 0)
        o += _windows(c, -w / 2 + 14, -h + 20, 7, 3, 20, 22, 14, 18, lit, seed, "#bfe6ff") + rr(-26, -46, 52, 46, 2, "#10162a", ed, 2) + ln(0, -46, 0, 0, ed, 1.6)
        o += rr(-w / 2 + 16, -34, 30, 22, 3, acc, "none", 0)
    elif t == "warehouse":
        w, h = p.get("w", 300), p.get("h", 130)
        o += rr(-w / 2, -h, w, h, 3, g, ed, 2.4) + pg([(-w / 2 - 6, -h), (-w / 2 + 20, -h - 20), (w / 2 - 20, -h - 20), (w / 2 + 6, -h)], mix(base, "#fff", 0.06), ed, 2)
        for q in range(3):
            o += rr(-w / 2 + 24 + q * (w - 48) / 3, -92, (w - 70) / 3, 92, 2, "#10162a", ed, 2)
            for k in range(6):
                o += ln(-w / 2 + 24 + q * (w - 48) / 3, -88 + k * 14, -w / 2 + 24 + q * (w - 48) / 3 + (w - 70) / 3, -88 + k * 14, ed, 1.2)
        if sign:
            o += T(0, -h + 18, sign, 13, acc, "middle", 3)
    elif t == "school":
        w, h = p.get("w", 270), p.get("h", 150)
        o += rr(-w / 2, -h + 30, w, h - 30, 2, g, ed, 2.4) + pg([(-60, -h + 30), (0, -h - 6), (60, -h + 30)], mix(base, "#fff", 0.08), ed, 2.4)
        o += ci(0, -h + 14, 10, "#f4f6fb", ed, 2) + ln(0, -h + 14, 0, -h + 8, "#10162a", 1.6) + ln(0, -h + 14, 5, -h + 14, "#10162a", 1.6)
        o += _windows(c, -w / 2 + 14, -h + 50, 6, 2, 22, 22, 14, 14, lit, seed) + rr(-18, -48, 36, 48, 2, "#2a1f18", ed, 2)
        o += ln(w / 2 - 20, -h + 30, w / 2 - 20, -h - 30, "#9aa3bd", 2.4) + pg([(w / 2 - 20, -h - 30), (w / 2 + 6, -h - 22), (w / 2 - 20, -h - 14)], acc, "none")
    return o


def k_skyline(c, p):
    rnd = random.Random(int(p.get("seed", 5)))
    o, x = "", -520
    base = col(p.get("color", "#141b30"))
    while x < 520:
        w = rnd.uniform(50, 100)
        h = rnd.uniform(90, p.get("h", 260))
        o += rr(x, -h, w, h, 2, base, "#2a3558", 1.6)
        for q in range(int(h // 26)):
            for k in range(int(w // 22)):
                if rnd.random() < p.get("lit", 0.35):
                    o += f'<rect x="{f(x + 8 + k * 20)}" y="{f(-h + 10 + q * 26)}" width="9" height="12" fill="#ffd98a" fill-opacity=".8"/>'
        x += w + rnd.uniform(0, 8)
    return o


# ------------------------------------------------------------------------------------------------ vehicles
def _whl(x, y, r, rot, rim="#aeb7cc", hub="#f2b84b"):
    o = ci(x, y, r, "#0d0f18", "#ffffff", 2.6) + ci(x, y, r * 0.62, rim, "#0d0f18", 1.4)
    for i in range(5):
        a = math.radians(rot + i * 72)
        o += ln(x, y, x + math.cos(a) * r * 0.58, y + math.sin(a) * r * 0.58, "#12141c", 2.6)
    return o + ci(x, y, r * 0.2, hub, "#0d0f18", 1)


def k_f1(c, p):
    base = col(p.get("color", "#d62828"))
    rot = p["_x"] / 24 * 57.2958
    g = vgrad(c, "f1", base, 0.25, 0.4)
    o = shadow(120, 0.35)
    o += pg([(-96, -22), (-96, -62), (-82, -62), (-82, -34)], "#10131f", "#ffffff", 1.6)                        # rear wing
    o += rr(-104, -72, 40, 10, 2, base, "#ffffff", 2) + rr(-104, -66, 6, 24, 1, "#fff", "none", 0)
    o += pth("M -90 -26 L -86 -46 L -30 -50 L 10 -62 L 40 -52 L 100 -34 L 132 -30 L 134 -22 L -90 -22 Z", g, "#ffffff", 2.8)   # tub
    o += pth("M -20 -50 L 0 -58 L 20 -52 L 30 -34 L -20 -34 Z", dark(base, 0.35), "#ffffff", 1.6)                 # sidepod
    o += ci(2, -63, 9, "#f4f6fb", "#ffffff", 1.4) + pth("M -4 -64 A 8 8 0 0 1 10 -64 Z", "#0d0f18", "none", 1)   # helmet
    o += rr(110, -22, 40, 7, 2, "#10131f", "#ffffff", 1.6) + rr(144, -30, 5, 14, 1, base, "none", 0)               # front wing
    o += ln(-90, -34, -30, -34, "#ffffff", 1.4, 0.5)
    o += _whl(-70, -24, 24, rot) + _whl(86, -20, 20, rot)
    return o


def k_car(c, p):
    return S.KINDS["car_coupe"](c, dict(p, color=p.get("color", "#c9d0e4")))


def k_truck(c, p):
    base = col(p.get("color", "orange"))
    rot = p["_x"] / 17 * 57.2958
    o = shadow(120, 0.35)
    o += rr(-120, -112, 156, 88, 4, vgrad(c, "tk", "#cfd6ea", 0.1, 0.35), "#ffffff", 2.6)
    o += pg([(36, -24), (36, -94), (72, -94), (100, -62), (100, -24)], vgrad(c, "tc", base, 0.2, 0.35), "#ffffff", 2.6)
    o += pg([(44, -88), (68, -88), (90, -62), (44, -62)], "#1d2440", "#ffffff", 1.6) + rr(94, -48, 8, 8, 2, "#fff6c8", "none", 0)
    if p.get("text"):
        o += T(-42, -62, p["text"], p.get("size", 20), dark(base, 0.1), "middle", 2)
    else:
        o += rr(-120, -64, 156, 10, 0, base, "none", 0)
    o += rr(-120, -26, 222, 8, 3, "#10131f", "#ffffff", 1.4)
    o += _whl(-84, -17, 17, rot, hub="#9aa3bd") + _whl(-44, -17, 17, rot, hub="#9aa3bd") + _whl(62, -17, 17, rot, hub="#9aa3bd")
    return o


def k_bus(c, p):
    base = col(p.get("color", "orange"))
    rot = p["_x"] / 17 * 57.2958
    o = shadow(130, 0.35) + rr(-130, -96, 262, 76, 12, vgrad(c, "bs", base, 0.2, 0.35), "#ffffff", 2.6)
    for q in range(6):
        o += rr(-118 + q * 36, -86, 28, 28, 4, "#1d2440", "#ffffff", 1.4)
    o += rr(100, -86, 24, 52, 4, "#1d2440", "#ffffff", 1.4) + rr(-130, -40, 262, 8, 0, dark(base, 0.3), "none", 0)
    if p.get("text"):
        o += T(0, -46, p["text"], 14, "#ffffff", "middle", 2)
    o += _whl(-84, -17, 18, rot, hub="#9aa3bd") + _whl(70, -17, 18, rot, hub="#9aa3bd")
    return o


def k_van(c, p):
    base = col(p.get("color", "white"))
    rot = p["_x"] / 17 * 57.2958
    o = shadow(90, 0.35)
    o += pth("M -96 -24 L -96 -86 Q -96 -92 -88 -92 L 30 -92 Q 50 -92 62 -70 L 92 -52 Q 98 -48 98 -40 L 98 -24 Z", vgrad(c, "vn", base, 0.15, 0.3), "#ffffff", 2.6)
    o += pg([(36, -84), (52, -84), (74, -60), (36, -60)], "#1d2440", "#ffffff", 1.4)
    if p.get("text"):
        o += T(-34, -56, p["text"], 18, col(p.get("accent", "blue")), "middle", 2)
    o += ln(-30, -92, -30, -26, "#9aa3bd", 1.2) + _whl(-62, -17, 17, rot, hub="#9aa3bd") + _whl(60, -17, 17, rot, hub="#9aa3bd")
    return o


def k_plane(c, p):
    base = col(p.get("color", "white"))
    acc = col(p.get("accent", "blue"))
    o = pg([(-26, -4), (14, -4), (-20, 52), (-40, 52)], dark(base, 0.15), "#ffffff", 2)
    o += pth("M -120 -2 Q -118 -16 -100 -18 L 90 -18 Q 130 -14 140 0 Q 130 14 90 16 L -100 16 Q -118 14 -120 -2 Z", vgrad(c, "pl", base, 0.1, 0.25), "#ffffff", 2.6)
    o += pg([(-120, -2), (-132, -52), (-104, -52), (-76, -18)], acc, "#ffffff", 2) + pg([(-18, 14), (24, 14), (4, 40), (-12, 40)], "#9aa3bd", "#ffffff", 1.6)
    for q in range(9):
        o += ci(-78 + q * 17, -4, 3.2, "#1d2440", "#ffffff", 1)
    o += pth("M 96 -14 Q 118 -12 128 -2 L 100 -2 Z", "#1d2440", "none", 1)
    return o


def k_ship(c, p):
    base = col(p.get("color", "orange"))
    o = ""
    for q in range(-1, 3):
        o += rr(-60 + q * 0, -46 - q * 0, 0, 0, 0, "none", "none", 0)
    o += pg([(-140, -30), (150, -30), (118, 6), (-112, 6)], vgrad(c, "sh", base, 0.15, 0.35), "#ffffff", 2.6)
    cols = [col("blue"), col("red"), col("gold"), col("teal")]
    for r_ in range(2):
        for q in range(7):
            o += rr(-118 + q * 30, -46 - r_ * 18, 28, 16, 1, cols[(q + r_) % 4], "#ffffff", 1.2)
    o += rr(70, -78, 52, 48, 3, "#cfd6ea", "#ffffff", 2) + rr(80, -66, 32, 10, 1, "#1d2440", "none", 0) + rr(92, -98, 14, 22, 2, base, "#ffffff", 1.6)
    wv = "".join(f"L {f(-150 + k * 20)} {f(4 + 3 * math.sin(c.t * 3 + k))}" for k in range(16))
    return o + pth("M -150 4 " + wv, "none", "#4d8dff", 3, 0.8)


def k_rocket(c, p):
    base = col(p.get("color", "white"))
    fl = 14 * math.sin(c.t * 22) + 6 * math.sin(c.t * 37)
    o = pg([(-12, 62), (12, 62), (0, 100 + fl + p.get("thrust", 20))], "#ffb84a", "none") + pg([(-6, 62), (6, 62), (0, 84 + fl * 0.6)], "#fff2c0", "none")
    o += pg([(-22, 20), (-44, 62), (-22, 56)], "#e5393f", "#ffffff", 2) + pg([(22, 20), (44, 62), (22, 56)], "#e5393f", "#ffffff", 2)
    o += pth("M 0 -90 Q 24 -50 24 20 L 24 62 L -24 62 L -24 20 Q -24 -50 0 -90 Z", vgrad(c, "rk", base, 0.1, 0.3), "#ffffff", 2.6) + ci(0, -20, 11, "#1d2440", "#ffffff", 2.4)
    return o + rr(-24, 34, 48, 8, 0, "#e5393f", "none", 0)


# ------------------------------------------------------------------------------------------------ register
def register():
    S.KINDS.update({n[2:]: fn for n, fn in globals().items() if n.startswith("k_") and callable(fn)})


register()
