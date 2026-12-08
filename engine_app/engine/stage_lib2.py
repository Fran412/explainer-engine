"""Stage library, part 2: documents, money, devices, icons, charts, flows, effects, scenery."""
import math

from . import stage as S
from .stage import C, f, esc, T, tw, _grad, _pl, _partial, EASE, W, H
from .stage_lib import col, lite, dark, mix, vgrad, rr, pg, ci, ln, pth, shadow


# ------------------------------------------------------------------------------------------------ documents + money
def k_document(c, p):
    w, h = p.get("w", 84), p.get("h", 110)
    o = shadow(w * 0.4, 0.0)
    o += pg([(-w / 2, -h / 2), (w / 2 - 16, -h / 2), (w / 2, -h / 2 + 16), (w / 2, h / 2), (-w / 2, h / 2)], "#f3efe2", "#9aa3bd", 2)
    o += pg([(w / 2 - 16, -h / 2), (w / 2 - 16, -h / 2 + 16), (w / 2, -h / 2 + 16)], "#d6cfb8", "#9aa3bd", 1.4)
    if p.get("title"):
        o += rr(-w / 2 + 8, -h / 2 + 8, w - 28, 13, 2, col(p.get("color", "red")), "none", 0) + T(-w / 2 + 12, -h / 2 + 18, p["title"], 9, "#ffffff", "start", 1)
    n = int(p.get("lines", 6))
    for i in range(n):
        ww = (w - 18) * (0.55 + 0.45 * ((i * 37) % 10) / 10)
        o += ln(-w / 2 + 9, -h / 2 + 32 + i * (h - 56) / max(1, n), -w / 2 + 9 + ww, -h / 2 + 32 + i * (h - 56) / max(1, n), "#8d97b8", 2.2, 0.8)
    if p.get("seal"):
        o += ci(w / 4, h / 2 - 20, 9, col(p["seal"]), "#ffffff", 1.4)
    return o


def k_docstack(c, p):
    n, w, h, o = int(p.get("n", 8)), p.get("w", 90), 7, ""
    for i in range(n):
        o += rr(-w / 2 + (i % 3 - 1) * 2, -(i + 1) * h, w, h - 1, 1.5, "#f3efe2", "#9aa3bd", 1.4)
    return o


def k_stamp(c, p):
    pr = p.get("p", 1.0)
    sc = 1 + (1 - EASE["out"](min(1, pr))) * 1.3
    colr = col(p.get("color", "red"))
    size = p.get("size", 34)
    w = tw(p.get("text", "STAMP"), size, 3) + 30
    o = (f'<g transform="rotate({p.get("tilt", -11)}) scale({f(sc)})" opacity="{f(min(1, pr * 3))}">'
         f'{rr(-w / 2, -size * 0.85, w, size * 1.5, 6, "none", colr, 5)}{rr(-w / 2 + 6, -size * 0.85 + 6, w - 12, size * 1.5 - 12, 3, "none", colr, 1.6)}'
         f'{T(0, size * 0.35, p.get("text", "STAMP"), size, colr, "middle", 3)}</g>')
    return o


def k_money(c, p):
    t = p.get("type", "bill")
    sym = p.get("symbol", "$")
    if t == "bill":
        return (rr(-48, -26, 96, 52, 4, vgrad(c, "bl", "money", 0.1, 0.3), "#d8ffe6", 2.2) + rr(-42, -20, 84, 40, 2, "none", "#d8ffe6", 1.2)
                + ci(0, 0, 14, "#1d8a53", "#d8ffe6", 1.6) + T(0, 7, sym, 18, "#d8ffe6") + ci(-32, 0, 3, "#d8ffe6") + ci(32, 0, 3, "#d8ffe6"))
    if t == "coin":
        return ci(0, 0, 28, vgrad(c, "cn", "#f2b84b", 0.2, 0.25), "#fff2c0", 2.6) + ci(0, 0, 21, "none", "#c98f1c", 1.8) + T(0, 9, sym, 26, "#8a5a0a")
    if t == "coinstack":
        n, o = int(p.get("n", 6)), ""
        for i in range(n):
            o += f'<ellipse cx="0" cy="{-8 - i * 9}" rx="30" ry="9" fill="#e0a82e" stroke="#fff2c0" stroke-width="1.8"/>'
        return o
    if t == "bag":
        return (pth("M -14 -62 Q 0 -54 14 -62 L 10 -46 L -10 -46 Z", "#a5772a", "#fff2c0", 2) + pth("M -10 -46 Q -44 -20 -34 0 Q -26 8 0 8 Q 26 8 34 0 Q 44 -20 10 -46 Z", "#c99a2e", "#fff2c0", 2.4)
                + T(0, -12, sym, 34, "#5e3f06"))
    if t == "safe":
        op = p.get("open", 0.0)
        o = rr(-50, -100, 100, 100, 6, vgrad(c, "sf", "#5b6685", 0.15, 0.3), "#ffffff", 2.6) + rr(-40, -90, 80, 80, 3, "#161b2e", "#9aa3bd", 1.6)
        if op > 0.02:
            o += pg([(-40, -90), (-40 - 36 * op, -84), (-40 - 36 * op, -16), (-40, -10)], "#7a86a8", "#ffffff", 2)
        else:
            o += rr(-40, -90, 80, 80, 3, "#7a86a8", "#ffffff", 2) + ci(0, -50, 16, "#aab3c8", "#161b2e", 2) + ln(0, -50, 0, -62, "#161b2e", 2.4)
        return o + ln(-36, 0, -36, 8, "#fff", 4) + ln(36, 0, 36, 8, "#fff", 4)
    if t == "card":
        return (rr(-52, -32, 104, 64, 7, vgrad(c, "cd", p.get("color", "blue"), 0.2, 0.35), "#ffffff", 2.2) + rr(-44, -16, 28, 20, 3, "#f2b84b", "#fff2c0", 1.4)
                + ln(-44, 14, 20, 14, "#ffffff", 3, 0.7) + ln(-44, 22, -4, 22, "#ffffff", 3, 0.5))
    return ""


def k_wallet(c, p):
    return k_money(c, {"type": "bill"})


# ------------------------------------------------------------------------------------------------ devices
def k_phone(c, p):
    ring = p.get("ring", 0.0)
    sh = 2.2 * math.sin(c.t * 40) * ring
    scr = col(p.get("screen", "#10131f"))
    o = f'<g transform="translate({f(sh)},0) rotate({f(sh * 1.4)})">'
    o += rr(-30, -56, 60, 112, 9, "#0d0f18", "#ffffff", 2.6) + rr(-25, -48, 50, 92, 3, scr, "none", 0) + rr(-8, -52, 16, 3, 1.5, "#2a3150", "none", 0)
    if p.get("text"):
        o += T(0, 6, p["text"], p.get("size", 12), "#ffffff", "middle", 1)
    if p.get("bars", True) and not p.get("text"):
        for i in range(4):
            o += rr(-18, -38 + i * 20, 36 if i % 2 == 0 else 26, 10, 2, mix(col(p.get("accent", "blue")), "#10131f", 0.3 + 0.1 * i), "none", 0)
    if ring > 0:
        for k in range(2):
            o += pth(f"M {36 + k * 9} -14 Q {42 + k * 9} 0 {36 + k * 9} 14", "none", "#27d17f", 2.6, 0.9 - k * 0.3)
    return o + "</g>"


def k_laptop(c, p):
    t = p.get("screen", "code")
    acc = col(p.get("accent", "blue"))
    o = rr(-70, -88, 140, 90, 6, "#0d0f18", "#ffffff", 2.6) + rr(-63, -81, 126, 76, 2, "#10162a", "none", 0)
    if t == "code":
        for i in range(7):
            w = [60, 82, 44, 70, 90, 36, 58][i]
            o += rr(-54 + (i % 3) * 8, -72 + i * 10, w, 5, 2, [acc, "#27d17f", "#f2b84b"][i % 3], "none", 0)
    elif t == "chart":
        o += _pl([(-50, -20), (-30, -34), (-10, -28), (14, -52), (36, -44), (52, -66)], acc, 3) + ln(-54, -12, 56, -12, "#3a4570", 1.4)
    elif t == "video":
        o += ci(0, -43, 15, acc, "none", 0) + pg([(-5, -50), (8, -43), (-5, -36)], "#ffffff", "none", 0)
    o += pg([(-82, 0), (82, 0), (74, 10), (-74, 10)], "#aab3c8", "#ffffff", 2) + rr(-14, 2, 28, 4, 2, "#7d86a3", "none", 0)
    return o


def k_server(c, p):
    n, o = int(p.get("n", 4)), ""
    o += rr(-46, -n * 26 - 8, 92, n * 26 + 8, 4, "#0d1020", "#ffffff", 2.4)
    for i in range(n):
        y = -n * 26 + i * 26
        o += rr(-40, y, 80, 20, 2, "#1a2140", "#3a4570", 1.4)
        for k in range(3):
            on = math.sin(c.t * (3 + k) + i * 2 + k) > 0
            o += ci(-30 + k * 10, y + 10, 2.8, ["#27d17f", "#f2b84b", "#4d8dff"][k] if on else "#2a3358")
        o += ln(4, y + 10, 34, y + 10, "#3a4570", 2)
    return o


def k_tv(c, p):
    o = rr(-76, -100, 152, 96, 6, "#0d0f18", "#ffffff", 2.6) + rr(-69, -93, 138, 82, 2, "#141a30", "none", 0)
    o += ci(0, -52, 17, col(p.get("accent", "red")), "none", 0) + pg([(-5, -60), (10, -52), (-5, -44)], "#ffffff", "none", 0)
    return o + ln(-20, -4, -30, 0, "#fff", 3) + ln(20, -4, 30, 0, "#fff", 3)


def k_table(c, p):
    w = p.get("w", 220)
    return rr(-w / 2, -76, w, 12, 3, "#6b4a33", "#e6c9a0", 1.8) + rr(-w / 2 + 14, -64, 10, 64, 1, "#4e3523", "#e6c9a0", 1.4) + rr(w / 2 - 24, -64, 10, 64, 1, "#4e3523", "#e6c9a0", 1.4)


# ------------------------------------------------------------------------------------------------ icons
def _star_pts(r1, r2, n=5):
    return [((r1 if i % 2 == 0 else r2) * math.cos(-math.pi / 2 + i * math.pi / n), (r1 if i % 2 == 0 else r2) * math.sin(-math.pi / 2 + i * math.pi / n)) for i in range(n * 2)]


def _glyph(c, name, t):
    w = "#ffffff"
    g = {
        "check": pth("M -14 0 L -4 11 L 15 -11", "none", w, 6),
        "cross": ln(-12, -12, 12, 12, w, 6) + ln(12, -12, -12, 12, w, 6),
        "warning": pg([(0, -17), (18, 13), (-18, 13)], "none", w, 3.4) + ln(0, -6, 0, 3, w, 3.4) + ci(0, 9, 1.8, w),
        "lock": rr(-12, -2, 24, 18, 3, w, "none", 0) + pth("M -7 -2 L -7 -9 A 7 7 0 0 1 7 -9 L 7 -2", "none", w, 3.4),
        "unlock": rr(-12, -2, 24, 18, 3, w, "none", 0) + pth("M -7 -2 L -7 -9 A 7 7 0 0 1 7 -9", "none", w, 3.4),
        "shield": pth("M 0 -17 L 14 -11 L 14 2 Q 14 12 0 18 Q -14 12 -14 2 L -14 -11 Z", "none", w, 3.4) + pth("M -6 0 L -1 6 L 7 -5", "none", w, 3),
        "search": ci(-3, -3, 10, "none", w, 3.6) + ln(5, 5, 15, 15, w, 4.4),
        "key": ci(-8, 0, 7, "none", w, 3.4) + ln(-1, 0, 16, 0, w, 3.6) + ln(11, 0, 11, 6, w, 3) + ln(16, 0, 16, 5, w, 3),
        "gear": ci(0, 0, 9, "none", w, 3.6) + "".join(ln(14 * math.cos(a), 14 * math.sin(a), 18 * math.cos(a), 18 * math.sin(a), w, 5) for a in [i * math.pi / 4 + t * 0.6 for i in range(8)]),
        "bulb": ci(0, -4, 11, "none", w, 3.4) + ln(-5, 11, 5, 11, w, 3.4) + ln(-4, 16, 4, 16, w, 3.4),
        "bell": pth("M -12 10 Q -9 8 -9 -2 Q -9 -14 0 -14 Q 9 -14 9 -2 Q 9 8 12 10 Z", "none", w, 3.4) + ci(0, 15, 3, w),
        "heart": pth("M 0 14 C -22 -2 -10 -18 0 -8 C 10 -18 22 -2 0 14 Z", w, w, 1),
        "star": pg(_star_pts(17, 7), w, w, 1),
        "bolt": pg([(4, -18), (-10, 3), (-1, 3), (-5, 18), (11, -5), (2, -5)], w, w, 1),
        "flag": ln(-10, -17, -10, 17, w, 3.4) + pg([(-10, -15), (13, -9), (-10, -2)], w, w, 1),
        "pin": pth("M 0 17 C -16 0 -12 -17 0 -17 C 12 -17 16 0 0 17 Z", "none", w, 3.4) + ci(0, -5, 4, w),
        "cloud": pth("M -14 10 Q -20 10 -18 2 Q -16 -4 -9 -3 Q -6 -14 6 -11 Q 14 -9 13 -2 Q 20 -2 19 5 Q 18 10 12 10 Z", "none", w, 3.4),
        "mail": rr(-16, -11, 32, 22, 3, "none", w, 3.2) + pth("M -16 -9 L 0 3 L 16 -9", "none", w, 3.2),
        "chat": pth("M -16 -12 L 16 -12 L 16 6 L 2 6 L -8 15 L -8 6 L -16 6 Z", "none", w, 3.2) + ci(-6, -3, 1.8, w) + ci(0, -3, 1.8, w) + ci(6, -3, 1.8, w),
        "fire": pth("M 0 17 C -14 17 -16 5 -9 -3 C -8 4 -4 4 -3 -2 C -2 -9 2 -13 4 -18 C 10 -8 16 -2 14 6 C 12 14 6 17 0 17 Z", w, w, 1),
        "clock": ci(0, 0, 16, "none", w, 3.4) + ln(0, 0, 0, -9, w, 3.2) + ln(0, 0, 7 * math.cos(t * 2), 7 * math.sin(t * 2), w, 3.2),
        "globe": ci(0, 0, 16, "none", w, 3.2) + f'<ellipse cx="0" cy="0" rx="7" ry="16" fill="none" stroke="{w}" stroke-width="2.4"/>' + ln(-16, 0, 16, 0, w, 2.4),
        "eye": pth("M -18 0 Q 0 -16 18 0 Q 0 16 -18 0 Z", "none", w, 3.2) + ci(0, 0, 5, w),
        "user": ci(0, -7, 7, w) + pth("M -14 17 Q -14 5 0 5 Q 14 5 14 17 Z", w, w, 1),
        "up": _pl([(-16, 10), (-4, -2), (4, 5), (16, -12)], w, 4) + pth("M 8 -13 L 17 -13 L 17 -4", "none", w, 3.4),
        "down": _pl([(-16, -10), (-4, 2), (4, -5), (16, 12)], w, 4) + pth("M 8 13 L 17 13 L 17 4", "none", w, 3.4),
        "dollar": T(0, 11, "$", 32, w),
        "naira": T(0, 11, "N", 30, w) + ln(-10, -3, 10, -3, w, 2.6) + ln(-10, 3, 10, 3, w, 2.6),
        "question": T(0, 11, "?", 32, w),
        "exclaim": T(0, 11, "!", 32, w),
        "wifi": "".join(pth(f"M {-r * 0.7:.1f} {10 - r * 0.7:.1f} A {r} {r} 0 0 1 {r * 0.7:.1f} {10 - r * 0.7:.1f}", "none", w, 3.4) for r in (8, 15, 22)) + ci(0, 11, 2.4, w),
        "play": pg([(-8, -13), (14, 0), (-8, 13)], w, w, 1),
        "code": T(0, 8, "</>", 22, w),
        "arrow": ln(-15, 0, 14, 0, w, 4.4) + pth("M 5 -9 L 15 0 L 5 9", "none", w, 4.4),
        "database": "".join(f'<ellipse cx="0" cy="{y}" rx="14" ry="5" fill="none" stroke="{w}" stroke-width="3"/>' for y in (-10, 0, 10)) + ln(-14, -10, -14, 10, w, 3) + ln(14, -10, 14, 10, w, 3),
        "chip": rr(-10, -10, 20, 20, 3, "none", w, 3) + "".join(ln(-6 + i * 6, -15, -6 + i * 6, -10, w, 2.6) + ln(-6 + i * 6, 10, -6 + i * 6, 15, w, 2.6) for i in range(3)),
        "bank": pg([(-16, -6), (0, -16), (16, -6)], "none", w, 3) + "".join(ln(-10 + i * 10, -3, -10 + i * 10, 10, w, 3.2) for i in range(3)) + ln(-17, 14, 17, 14, w, 3.4),
        "bug": ci(0, 2, 8, "none", w, 3.2) + ci(0, -8, 4, w) + "".join(ln(s * 8, y, s * 15, y - 3, w, 2.6) for s in (-1, 1) for y in (-2, 4, 10)),
    }
    return g.get(name, T(0, 8, "?", 24, w))


def k_icon(c, p):
    name = p.get("name", "check")
    cl = col(p.get("color", "blue"))
    r = p.get("r", 34)
    if p.get("bare"):
        return f'<g transform="scale({f(r / 22)})">{_glyph(c, name, c.t)}</g>'
    g = _grad(c, f"ic_{c.id}", [(0, lite(cl, 0.25), 1), (1, dark(cl, 0.35), 1)])
    return (ci(0, 0, r * 1.35, cl, "none", 0, 0.14) + ci(0, 0, r, g, "#ffffff", 2.6) + f'<g transform="scale({f(r / 28)})">{_glyph(c, name, c.t)}</g>')


# ------------------------------------------------------------------------------------------------ data visuals
def k_counter(c, p):
    v = p.get("value", 0)
    fmt = p.get("fmt", "money")
    if fmt == "money":
        s = p.get("prefix", "$") + f"{int(round(v)):,}"
    elif fmt == "pct":
        s = f"{v:.0f}%"
    elif fmt == "dec":
        s = f"{v:,.1f}"
    else:
        s = p.get("prefix", "") + f"{int(round(v)):,}" + p.get("suffix", "")
    size = p.get("size", 52)
    clr = col(p.get("color", "gold"))
    o = T(0, size * 0.36, s, size, clr, "middle", p.get("ls", 1))
    if p.get("label"):
        o += T(0, size * 0.36 + 28, p["label"], 15, "#8d97b8", "middle", 3)
    return o


def k_bar(c, p):
    w, h = p.get("w", 280), p.get("h", 22)
    v = max(0.0, min(1.0, p.get("value", 0.5)))
    clr = col(p.get("color", "blue"))
    o = rr(-w / 2, -h / 2, w, h, h / 2, "#141a30", "#3a4570", 1.8)
    if v > 0.01:
        o += rr(-w / 2 + 2, -h / 2 + 2, max(h - 4, (w - 4) * v), h - 4, (h - 4) / 2, clr, "none", 0)
    if p.get("label"):
        o += T(-w / 2, -h / 2 - 8, p["label"], 14, "#cfd6ea", "start", 2)
    if p.get("show", True):
        o += T(w / 2, -h / 2 - 8, f"{v * 100:.0f}%", 14, clr, "end", 1)
    return o


def k_gauge(c, p):
    v = max(0.0, min(1.0, p.get("value", 0.5)))
    r = p.get("r", 90)
    o = ""
    zones = [("#e5393f", 0, 0.33), ("#f2b84b", 0.33, 0.66), ("#27d17f", 0.66, 1.0)]
    for zc, a0, a1 in zones:
        x0, y0 = r * math.cos(math.pi * (1 - a0)), -r * math.sin(math.pi * (1 - a0))
        x1, y1 = r * math.cos(math.pi * (1 - a1)), -r * math.sin(math.pi * (1 - a1))
        o += pth(f"M {f(x0)} {f(y0)} A {r} {r} 0 0 1 {f(x1)} {f(y1)}", "none", zc, 14)
    a = math.pi * (1 - v)
    o += ln(0, 0, (r - 16) * math.cos(a), -(r - 16) * math.sin(a), "#ffffff", 4.4) + ci(0, 0, 8, "#ffffff", "#10131f", 2)
    if p.get("label"):
        o += T(0, 34, p["label"], 15, "#cfd6ea", "middle", 3)
    return o


def k_chart(c, p):
    t = p.get("type", "bars")
    data = p.get("data") or [3, 5, 4, 8, 6, 9]
    pr = p.get("p", 1.0)
    clr = col(p.get("color", "blue"))
    w, h = p.get("w", 300), p.get("h", 170)
    o = ln(-w / 2, h / 2, w / 2, h / 2, "#3a4570", 2) + ln(-w / 2, -h / 2, -w / 2, h / 2, "#3a4570", 2)
    mx = max(data) or 1
    if t == "bars":
        n = len(data)
        bw = w / n * 0.62
        for i, v in enumerate(data):
            u = EASE["out"](max(0.0, min(1.0, pr * (n + 1) - i)))
            hh = (h - 10) * v / mx * u
            cc = col(p.get("hi", "orange")) if i == data.index(max(data)) and p.get("highlight", True) else clr
            o += rr(-w / 2 + 14 + i * w / n, h / 2 - hh, bw, hh, 3, cc, "none", 0)
    elif t == "line":
        pts = [(-w / 2 + 8 + i * (w - 16) / (len(data) - 1), h / 2 - (h - 14) * v / mx) for i, v in enumerate(data)]
        sp = _partial(pts, pr)
        if len(sp) > 1:
            area = " ".join(f"{f(x)},{f(y)}" for x, y in sp) + f" {f(sp[-1][0])},{f(h / 2)} {f(sp[0][0])},{f(h / 2)}"
            o += f'<polygon points="{area}" fill="{clr}" fill-opacity=".16"/>' + _pl(sp, clr, 9, 0.18) + _pl(sp, clr, 3.4) + ci(sp[-1][0], sp[-1][1], 5, clr, "#ffffff", 1.6)
    elif t in ("pie", "donut"):
        tot, a, r = sum(data), -math.pi / 2, p.get("r", 76)
        cols = [clr, "#ff7a1a", "#27d17f", "#8b5cf6", "#f2b84b", "#ec4899"]
        for i, v in enumerate(data):
            sweep = 2 * math.pi * v / tot * pr
            if sweep <= 0.001:
                continue
            x0, y0, x1, y1 = r * math.cos(a), r * math.sin(a), r * math.cos(a + sweep), r * math.sin(a + sweep)
            o += pth(f"M 0 0 L {f(x0)} {f(y0)} A {r} {r} 0 {1 if sweep > math.pi else 0} 1 {f(x1)} {f(y1)} Z", cols[i % len(cols)], "#05070f", 2.4)
            a += 2 * math.pi * v / tot
        if t == "donut":
            o += ci(0, 0, r * 0.55, "#05070f")
        o = o.replace(ln(-w / 2, h / 2, w / 2, h / 2, "#3a4570", 2), "").replace(ln(-w / 2, -h / 2, -w / 2, h / 2, "#3a4570", 2), "")
    if p.get("label"):
        o += T(0, h / 2 + 30, p["label"], 15, "#8d97b8", "middle", 3)
    return o


def k_timeline(c, p):
    w, pr = p.get("w", 760), p.get("p", 1.0)
    marks = p.get("marks") or [[0.0, "1913"], [0.5, "1947"], [1.0, "2020"]]
    o = ln(-w / 2, 0, -w / 2 + w * pr, 0, "#3d7bff", 4)
    for pos, lab in marks:
        if pos <= pr + 1e-6:
            x = -w / 2 + w * pos
            o += ci(x, 0, 8, "#3d7bff", "#ffffff", 2.4) + T(x, 34, str(lab), 17, "#ffffff", "middle", 1.5)
    return o


# ------------------------------------------------------------------------------------------------ flows + effects
def k_arrow(c, p):
    dx, dy, pr = p.get("dx", 200), p.get("dy", 0), p.get("p", 1.0)
    bend = p.get("bend", 0)
    clr = col(p.get("color", "orange"))
    mx_, my_ = dx / 2 - dy * bend, dy / 2 + dx * bend
    pts = [((1 - u) ** 2 * 0 + 2 * (1 - u) * u * mx_ + u * u * dx, (1 - u) ** 2 * 0 + 2 * (1 - u) * u * my_ + u * u * dy) for u in [i / 24 for i in range(25)]]
    sp = _partial(pts, pr)
    o = _pl(sp, clr, 10, 0.16) + _pl(sp, clr, p.get("w", 5))
    if pr > 0.97 and len(pts) > 2:
        (x0, y0), (x1, y1) = pts[-3], pts[-1]
        a = math.atan2(y1 - y0, x1 - x0)
        o += pg([(x1 + 4 * math.cos(a), y1 + 4 * math.sin(a)), (x1 - 15 * math.cos(a - 0.5), y1 - 15 * math.sin(a - 0.5)), (x1 - 15 * math.cos(a + 0.5), y1 - 15 * math.sin(a + 0.5))], clr, "none", 0)
    return o


def k_flow(c, p):
    dx, dy = p.get("dx", 300), p.get("dy", 0)
    n, sp_, item = int(p.get("n", 5)), p.get("speed", 0.35), p.get("item", "coin")
    clr = col(p.get("color", "gold"))
    o = _pl([(0, 0), (dx, dy)], "#3a4570", 2, 0.7) if p.get("track", True) else ""
    for i in range(n):
        u = (c.t * sp_ + i / n) % 1.0
        x, y = dx * u, dy * u + p.get("arc", 0) * math.sin(math.pi * u)
        al = min(1, u * 8, (1 - u) * 8)
        if item == "coin":
            g = ci(x, y, 11, "#e0a82e", "#fff2c0", 1.6) + T(x, y + 5, p.get("symbol", "$"), 14, "#8a5a0a")
        elif item == "doc":
            g = rr(x - 9, y - 12, 18, 24, 2, "#f3efe2", "#9aa3bd", 1.4) + ln(x - 5, y - 4, x + 5, y - 4, "#8d97b8", 1.6) + ln(x - 5, y + 2, x + 5, y + 2, "#8d97b8", 1.6)
        elif item == "bill":
            g = rr(x - 17, y - 9, 34, 18, 2, "#2fbf71", "#d8ffe6", 1.4) + T(x, y + 5, "$", 12, "#d8ffe6")
        else:
            g = ci(x, y, 6, clr, "#ffffff", 1.2)
        o += f'<g opacity="{f(al)}">{g}</g>'
    return o


def k_burst(c, p):
    pr = p.get("p", 1.0)
    clr = col(p.get("color", "#ffd98a"))
    n, r0, r1 = int(p.get("n", 14)), p.get("r0", 30), p.get("r1", 120)
    e = EASE["out"](pr)
    o = ""
    for i in range(n):
        a = i * 2 * math.pi / n
        o += ln(math.cos(a) * (r0 + (r1 - r0) * e * 0.6), math.sin(a) * (r0 + (r1 - r0) * e * 0.6), math.cos(a) * (r0 + (r1 - r0) * e), math.sin(a) * (r0 + (r1 - r0) * e), clr, 5, 1 - pr)
    return o + f'<circle r="{f(r0 + (r1 - r0) * e * 0.8)}" fill="none" stroke="{clr}" stroke-width="3" stroke-opacity="{f(1 - pr)}"/>'


def k_ripple(c, p):
    clr, o = col(p.get("color", "blue")), ""
    for i in range(int(p.get("n", 3))):
        u = (c.t * 0.5 + i / 3) % 1.0
        o += f'<circle r="{f(10 + p.get("r", 90) * u)}" fill="none" stroke="{clr}" stroke-width="3" stroke-opacity="{f((1 - u) * 0.8)}"/>'
    return o


# ------------------------------------------------------------------------------------------------ scenery
def k_cloud(c, p):
    dx = 6 * math.sin(c.t * 0.4 + p.get("ph", 0))
    cl = col(p.get("color", "#2a3358"))
    return f'<g transform="translate({f(dx)},0)">' + ci(-26, 0, 20, cl) + ci(0, -12, 26, cl) + ci(28, -2, 20, cl) + rr(-42, -2, 86, 20, 10, cl, "none", 0) + "</g>"


def k_tree(c, p):
    sw = 1.6 * math.sin(c.t * 1.6 + p.get("ph", 0))
    o = rr(-6, -46, 12, 46, 2, "#4e3523", "#8a6a45", 1.4)
    return o + f'<g transform="translate({f(sw)},0)">' + ci(-18, -62, 22, "#1b5a3f", "#3a9a6a", 1.6) + ci(18, -62, 22, "#1b5a3f", "#3a9a6a", 1.6) + ci(0, -84, 26, "#217a52", "#3a9a6a", 1.6) + "</g>"


def k_road(c, p):
    sp = p.get("speed", 0.0)
    o = rr(-60, 0, W + 120, 70, 0, "#0e1224", "none", 0) + ln(-60, 0, W + 60, 0, "#3a4570", 2.4)
    off = (c.t * sp) % 60
    for i in range(-1, int(W / 60) + 3):
        o += ln(-60 + i * 60 - off, 35, -60 + i * 60 + 30 - off, 35, "#f4f6fb", 4, 0.8)
    return o


def k_water(c, p):
    o = rr(-60, 0, W + 120, 140, 0, "#0b2a52", "none", 0)
    for k in range(3):
        d = "M -60 %s " % f(12 + k * 18) + "".join(f"L {f(-60 + i * 24)} {f(12 + k * 18 + 4 * math.sin(c.t * 2 + i * 0.7 + k))} " for i in range(int((W + 120) / 24) + 1))
        o += pth(d, "none", "#4d8dff", 2.4, 0.7 - k * 0.2)
    return o


def register():
    S.KINDS.update({n[2:]: fn for n, fn in globals().items() if n.startswith("k_") and callable(fn)})


register()
