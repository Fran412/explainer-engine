"""Stage engine v0.

One persistent world per scene (ground, set, actors) instead of one slide per beat. Everything is data:

  spec = {
    "duration": 21.0,
    "captions": [{"t0": 0.0, "t1": 1.0, "text": "THIS CAR COMPANY", "hl": ["CAR"]}, ...],
    "actors": [
      {"id": "car", "kind": "car_coupe", "props": {"x": 512, "y": 448, "s": 1.7},
       "keys": {"a": [[0, 0], [0.4, 1, "out"]], "x": [[6.4, 512], [6.9, 760, "in"]]}},
      {"id": "chip1", "kind": "chip", "props": {"text": "MARTIN", "color": "blue"}, "attach": {"to": "car", "dx": 0, "dy": -130}},
    ]}

keys: prop -> [[time, value, ease?], ...]. Numbers are tweened (ease applies to the segment that ENDS at that key),
anything else steps at its key time. Reserved props: x y s rot a z flip. The AI director (later) only has to emit this JSON.
"""
import math
import random
import subprocess

from PIL import ImageFont

W, H = 1024, 576
GROUND = 448
OUT_W, OUT_H = 1280, 720

C = {"blue": "#3d7bff", "red": "#e5393f", "gold": "#c99a2e", "gray": "#394058", "cream": "#efe6c9", "green": "#27d17f",
     "white": "#f4f6fb", "ink": "#05070f", "amber": "#f4b860"}


def f(x):
    return f"{x:.2f}"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ------------------------------------------------------------------------------------------------ easing + tracks
def _back(u):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


EASE = {
    "linear": lambda u: u,
    "in": lambda u: u * u * u,
    "out": lambda u: 1 - (1 - u) ** 3,
    "inout": lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2,
    "back": _back,
    "snap": lambda u: 1 - (1 - u) ** 5,
}


def sample(keys, t, default=0):
    if not keys:
        return default
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            va, vb = a[1], b[1]
            if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
                u = (t - a[0]) / max(1e-6, b[0] - a[0])
                return va + (vb - va) * EASE[b[2] if len(b) > 2 else "inout"](u)
            return va
    return keys[-1][1]


# ------------------------------------------------------------------------------------------------ text
_FONTS = {}
_FONT_FILE = None


def _font(size):
    global _FONT_FILE
    if _FONT_FILE is None:
        import os
        here = os.path.dirname(os.path.abspath(__file__))
        for p in (os.path.join(here, "fonts", "DejaVuSans-Bold.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
            if os.path.exists(p):
                _FONT_FILE = p
                break
        else:
            _FONT_FILE = ""
    k = int(round(size * 4))
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(_FONT_FILE, k) if _FONT_FILE else None
    return _FONTS[k]


def tw(s, size, ls=0.0):
    fo = _font(size)
    w = fo.getlength(s) / 4 if fo else 0.62 * size * len(s)
    return w + ls * max(0, len(s) - 1)


def T(x, y, s, size, fill="#fff", anchor="middle", ls=0.0, op=1.0):
    w = tw(s, size, ls)
    x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
    return (f'<text x="{f(x0)}" y="{f(y)}" font-family="DejaVu Sans, Arial, sans-serif" font-weight="bold" font-size="{f(size)}" '
            f'letter-spacing="{f(ls)}" fill="{fill}" fill-opacity="{f(op)}">{esc(s)}</text>')


def rich(cx, y, words, size, ls=0.0, op=1.0, dy=0.0):
    """words: [(word, color)]. Centred; every word is placed on its own with a fixed gap, so renderers that measure
    glyphs slightly wider than we do (hinting) cannot make long words run into the next one."""
    gap = size * 0.32 + ls
    ws_ = [tw(w, size, ls) * 1.03 + 1.0 for w, _ in words]
    x = cx - (sum(ws_) + gap * (len(ws_) - 1)) / 2
    out = ""
    for (w, col_), wd in zip(words, ws_):
        out += T(x, y + dy, w, size, col_, "start", ls, op)
        x += wd + gap
    return out


def caption_svg(spec, t):
    cap = None
    for c in spec.get("captions", []):
        if c["t0"] <= t < c["t1"]:
            cap = c
    if not cap:
        return ""
    k = min(1.0, (t - cap["t0"]) / 0.12)
    e = EASE["out"](k)
    hl = {h.upper().strip(".,:;!?'") for h in cap.get("hl", [])}
    words = [(w, C["blue"] if w.upper().strip(".,:;!?'") in hl else "#ffffff") for w in cap["text"].split()]
    return rich(W / 2, 74, words, 40, 1.0, op=e, dy=9 * (1 - e))


# ------------------------------------------------------------------------------------------------ background + ground
_STARS = None


def background(t):
    global _STARS
    if _STARS is None:
        rnd = random.Random(7)
        _STARS = [(rnd.uniform(0, W), rnd.uniform(0, GROUND - 20), rnd.uniform(0.6, 1.6), rnd.uniform(0, 6.28)) for _ in range(70)]
    o = ('<defs><linearGradient id="bgv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04050c"/><stop offset="1" stop-color="#0a0f20"/></linearGradient>'
         '<linearGradient id="gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101731"/><stop offset="1" stop-color="#05070f"/></linearGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#bgv)"/>')
    for x in range(0, W + 1, 64):
        o += f'<line x1="{x}" y1="0" x2="{x}" y2="{GROUND}" stroke="#7b8cff" stroke-opacity=".045" stroke-width="1"/>'
    for y in range(0, GROUND + 1, 64):
        o += f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#7b8cff" stroke-opacity=".045" stroke-width="1"/>'
    for x, y, r, ph in _STARS:
        o += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#cfd8ff" fill-opacity="{f(0.25 + 0.2 * math.sin(t * 1.3 + ph))}"/>'
    return o


def ground_svg():
    o = f'<rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#gnd)"/>'
    o += f'<line x1="0" y1="{GROUND}" x2="{W}" y2="{GROUND}" stroke="#3a4570" stroke-width="2"/>'
    for x in range(-10, W + 20, 36):
        o += f'<line x1="{x}" y1="{GROUND + 14}" x2="{x + 22}" y2="{GROUND + 14}" stroke="#2a3358" stroke-width="2"/>'
    return o


# ------------------------------------------------------------------------------------------------ drawing kinds
def _grad(c, gid, stops, vertical=True, radial=False, r="50%"):
    if radial:
        s = f'<radialGradient id="{gid}" cx="50%" cy="50%" r="{r}">'
    else:
        s = f'<linearGradient id="{gid}" x1="0" y1="0" x2="{0 if vertical else 1}" y2="{1 if vertical else 0}">'
    for off, col, op in stops:
        s += f'<stop offset="{off}" stop-color="{col}" stop-opacity="{op}"/>'
    c.defs.append(s + ("</radialGradient>" if radial else "</linearGradient>"))
    return f"url(#{gid})"


def k_halo(c, p):
    col = p.get("color", "#2c4bff")
    r = p.get("r", 280) * (1 + 0.03 * math.sin(c.t * 1.6 + p.get("ph", 0)))
    g = _grad(c, f"h_{c.id}", [(0, col, p.get("op", 0.55)), (0.55, col, p.get("op", 0.55) * 0.35), (1, col, 0)], radial=True)
    return f'<circle cx="0" cy="0" r="{f(r)}" fill="{g}"/>'


def _wheel(c, x, y, r, rot, rim="#aeb7cc", spokes=5, spoke_col="#12141c", hub="#f2b84b", thin=False):
    o = f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="#0d0f18" stroke="#ffffff" stroke-width="3"/>'
    o += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 0.62)}" fill="{rim}" stroke="#0d0f18" stroke-width="1.5"/>'
    for i in range(spokes * (2 if thin else 1)):
        a = math.radians(rot + i * 360 / (spokes * (2 if thin else 1)))
        o += (f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x + math.cos(a) * r * 0.6)}" y2="{f(y + math.sin(a) * r * 0.6)}" '
              f'stroke="{spoke_col}" stroke-width="{1.2 if thin else 3}"/>')
    return o + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 0.2)}" fill="{hub}" stroke="#0d0f18" stroke-width="1"/>'


def _partial(pts, p):
    """Polyline points truncated to progress p (0..1)."""
    if p <= 0:
        return []
    if p >= 1:
        return pts
    tot = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    need, out = tot * p, [pts[0]]
    for i in range(len(pts) - 1):
        d = math.dist(pts[i], pts[i + 1])
        if need >= d:
            out.append(pts[i + 1])
            need -= d
        else:
            u = need / d
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u))
            break
    return out


def _pl(pts, col, w, op=1.0):
    if len(pts) < 2:
        return ""
    d = " ".join(f"{f(x)},{f(y)}" for x, y in pts)
    return f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"/>'


COUPE = ("M -150 -16 L -152 -50 C -150 -60 -138 -64 -120 -66 L -78 -72 C -60 -90 -40 -98 -10 -98 L 18 -98 C 40 -98 56 -86 72 -68 "
         "L 128 -58 C 146 -54 152 -44 152 -34 L 152 -16 L 135.3 -16 A 38 38 0 1 0 64.7 -16 L -64.7 -16 A 38 38 0 1 0 -135.3 -16 Z")


def k_car_coupe(c, p):
    glow = p.get("glow", 0.0)
    if p.get("color"):
        from .stage_lib import col as _col, lite as _lite, dark as _dark
        g = _grad(c, f"cb_{c.id}", [(0, _lite(_col(p["color"]), 0.3), 1), (1, _dark(_col(p["color"]), 0.35), 1)])
    else:
        g = _grad(c, f"cb_{c.id}", [(0, "#f6f8fd", 1), (1, "#a5aec6", 1)])
    rot = p["_x"] / 30 * 57.2958
    o = ""
    if glow > 0:
        o += f'<path d="{COUPE}" fill="none" stroke="#ffd98a" stroke-width="{f(14 + 6 * glow)}" stroke-opacity="{f(0.16 * glow)}" stroke-linejoin="round"/>'
    o += f'<path d="{COUPE}" fill="none" stroke="#9fb4ff" stroke-width="10" stroke-opacity=".13" stroke-linejoin="round"/>'
    o += f'<path d="{COUPE}" fill="{g}" stroke="#ffffff" stroke-width="3" stroke-linejoin="round"/>'
    o += '<path d="M -62 -74 C -50 -88 -36 -92 -10 -92 L 16 -92 C 34 -92 46 -82 58 -68 L -62 -68 Z" fill="#1d2440" stroke="#ffffff" stroke-width="1.6"/>'
    o += '<path d="M -40 -86 L -26 -70" stroke="#6f86d6" stroke-width="2" stroke-opacity=".6"/>'
    o += '<path d="M 6 -66 L 6 -24 M -60 -40 L 120 -40" stroke="#7d86a3" stroke-width="1.4" fill="none"/>'
    o += '<rect x="-4" y="-56" width="12" height="3" rx="1.5" fill="#6d7692"/>'
    o += '<ellipse cx="146" cy="-48" rx="6" ry="4" fill="#fff6c8"/><rect x="-153" y="-48" width="5" height="10" rx="2" fill="#e5393f"/>'
    o += _wheel(c, -100, -30, 30, rot) + _wheel(c, 100, -30, 30, rot)
    cr = p.get("cracks", 0.0)
    if cr > 0:
        for pts in ([(-34, -97), (-20, -74), (-38, -58), (-14, -38), (-30, -18)], [(64, -72), (50, -52), (70, -40), (54, -20)],
                    [(-20, -74), (4, -64), (-2, -46)]):
            sp = _partial(pts, cr)
            o += _pl(sp, "#0a0d1c", 3.4) + _pl(sp, "#ff6b6b", 1.1, 0.8)
    return o


def k_car_vintage(c, p):
    col = p.get("color", "#1f7a4c")
    rot = p["_x"] / 26 * 57.2958
    gbody = _grad(c, f"vb_{c.id}", [(0, "#2a9a64", 1), (1, "#14543a", 1)])
    body = "M -110 -28 L -112 -54 L -100 -62 L 10 -62 L 18 -70 L 36 -70 L 40 -58 L 118 -58 L 124 -54 L 124 -28 Z"
    o = f'<path d="{body}" fill="none" stroke="#7dffb4" stroke-width="10" stroke-opacity=".10" stroke-linejoin="round"/>'
    o += f'<path d="M -104 -30 A 30 30 0 0 1 -50 -30 M 50 -30 A 30 30 0 0 1 104 -30" fill="none" stroke="#0e3a28" stroke-width="7" stroke-linecap="round"/>'
    o += f'<path d="{body}" fill="{gbody}" stroke="#d8fff0" stroke-width="2.6" stroke-linejoin="round"/>'
    o += '<rect x="-84" y="-65" width="76" height="6" rx="3" fill="#07130d"/>'
    o += '<path d="M 14 -62 L 22 -88" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'
    o += '<line x1="-100" y1="-42" x2="110" y2="-42" stroke="#d8fff0" stroke-opacity=".35" stroke-width="1.4"/>'
    if p.get("driver", True):
        o += ('<rect x="-62" y="-92" width="36" height="34" rx="10" fill="#2b5cff" stroke="#c9d8ff" stroke-width="1.8"/>'
              '<circle cx="-44" cy="-104" r="11" fill="#e3b08f"/>'
              '<path d="M -55 -106 A 11 11 0 0 1 -33 -106 Z" fill="#1a3fc4" stroke="#c9d8ff" stroke-width="1.4"/>'
              '<rect x="-35" y="-108" width="6" height="4" rx="2" fill="#10131f"/>'
              '<line x1="-30" y1="-80" x2="2" y2="-74" stroke="#2b5cff" stroke-width="6" stroke-linecap="round"/>'
              '<ellipse cx="6" cy="-74" rx="3" ry="9" fill="none" stroke="#ffffff" stroke-width="2.4"/>')
    o += '<rect x="122" y="-56" width="9" height="28" rx="2" fill="#d6a74a" stroke="#fff2c0" stroke-width="1.4"/>'
    for yy in (-50, -44, -38, -32):
        o += f'<line x1="123" y1="{yy}" x2="130" y2="{yy}" stroke="#7a5a18" stroke-width="1"/>'
    o += '<circle cx="118" cy="-70" r="7" fill="#fff2b8" stroke="#d6a74a" stroke-width="2"/>'
    o += _wheel(c, -78, -26, 26, rot, "#e9e1c8", 6, "#8c8470", "#d6a74a", thin=True)
    o += _wheel(c, 78, -26, 26, rot, "#e9e1c8", 6, "#8c8470", "#d6a74a", thin=True)
    return o


def k_ecg(c, p):
    x0, x1, y = p.get("x0", 40), p.get("x1", 984), 0
    head, amp, col = p.get("head", 1.0), p.get("amp", 1.0), p.get("color", C["green"])
    sp = p.get("spacing", 150)
    shape = [(0, 0), (0.08, -4), (0.14, 0), (0.30, 0), (0.34, 7), (0.38, -50), (0.43, 18), (0.48, 0), (0.66, 0), (0.73, -10), (0.80, 0), (1, 0)]
    xe = x0 + (x1 - x0) * head
    pts, x = [], x0
    ph0 = c.t * p.get("scroll", 0.0)
    while x <= xe:
        u = ((x - x0) / sp - ph0) % 1.0
        for (ua, va), (ub, vb) in zip(shape, shape[1:]):
            if ua <= u <= ub:
                yy = va + (vb - va) * (u - ua) / max(1e-6, ub - ua)
                break
        pts.append((x, y + yy * amp))
        x += 3
    o = _pl(pts, col, 9, 0.16) + _pl(pts, col, 3.2)
    if pts:
        hx, hy = pts[-1]
        pr = 6 + 1.6 * math.sin(c.t * 8)
        o += f'<circle cx="{f(hx)}" cy="{f(hy)}" r="{f(pr * 2.2)}" fill="{col}" fill-opacity=".18"/><circle cx="{f(hx)}" cy="{f(hy)}" r="{f(pr)}" fill="{col}"/>'
    return o


def k_deaths(c, p):
    n, shown, sp = int(p.get("n", 7)), p.get("shown", 0.0), 38
    o = ""
    for i in range(n):
        x = (i - (n - 1) / 2) * sp
        if i < int(shown):
            k = min(1.0, (shown - i) / 0.6) if i == int(shown) - 1 else 1.0
            sc = 0.6 + 0.4 * EASE["back"](k)
            o += (f'<g transform="translate({f(x)},0) scale({f(sc)})"><circle r="14" fill="#2a0c12" stroke="#ff4b4b" stroke-width="2.5"/>'
                  '<path d="M -6 -6 L 6 6 M 6 -6 L -6 6" stroke="#ff4b4b" stroke-width="3" stroke-linecap="round"/></g>')
        else:
            o += f'<circle cx="{f(x)}" cy="0" r="12" fill="none" stroke="#4a5170" stroke-width="2.2"/>'
    return o


def k_flash(c, p):
    return f'<rect x="-60" y="-60" width="{W + 120}" height="{H + 120}" fill="#ffffff"/>'


def k_chip(c, p):
    size = p.get("size", 19)
    text = p.get("text", "")
    col = C.get(p.get("color", "gray"), p.get("color", "#394058"))
    w = tw(text, size, 1.2) + 30
    h = size + 16
    o = (f'<rect x="{f(-w / 2)}" y="{f(-h / 2)}" width="{f(w)}" height="{f(h)}" rx="8" fill="{col}" stroke="#ffffff" stroke-opacity=".28" stroke-width="1.4"/>')
    try:
        hx = col.lstrip("#")
        lum = 0.299 * int(hx[0:2], 16) + 0.587 * int(hx[2:4], 16) + 0.114 * int(hx[4:6], 16)
    except (ValueError, IndexError):
        lum = 0
    return o + T(0, size * 0.35, text, size, "#1a1d2b" if lum > 170 else "#ffffff", "middle", 1.2)


def k_clapper(c, p):
    op = p.get("open", 0.0)
    o = ('<rect x="-58" y="-40" width="116" height="84" rx="4" fill="#10131f" stroke="#ffffff" stroke-width="2.4"/>'
         + T(0, 4, p.get("text", "JAMES BOND"), 15, "#ffffff", "middle", 1.0)
         + T(0, 26, "SCENE 007  TAKE 1", 9, "#7d86a3", "middle", 0.6)
         + '<line x1="-58" y1="-14" x2="58" y2="-14" stroke="#3a4570" stroke-width="1.4"/>')
    bar = '<rect x="0" y="-20" width="116" height="20" fill="#10131f" stroke="#ffffff" stroke-width="2.4"/>'
    for i in range(6):
        x = 8 + i * 19
        bar += f'<polygon points="{x},0 {x + 10},0 {x + 4},-20 {x - 6},-20" fill="#ffffff"/>'
    o += f'<g transform="translate(-58,-40) rotate({f(-op * 30)})">{bar}</g>'
    return o


def k_xmark(c, p):
    pr = p.get("p", 1.0)
    a, b = _partial([(-34, -34), (34, 34)], min(1, pr * 2)), _partial([(34, -34), (-34, 34)], max(0, pr * 2 - 1))
    return _pl(a, "#ff3b3b", 12, 0.25) + _pl(a, "#ff3b3b", 8) + _pl(b, "#ff3b3b", 12, 0.25) + _pl(b, "#ff3b3b", 8)


def k_sparkle(c, p):
    s = p.get("size", 14) * (0.55 + 0.45 * math.sin(c.t * 5 + p.get("ph", 0)))
    col = p.get("color", "#ffe9a8")
    return (f'<path d="M 0 {f(-s)} Q 0 0 {f(s)} 0 Q 0 0 0 {f(s)} Q 0 0 {f(-s)} 0 Q 0 0 0 {f(-s)} Z" fill="{col}"/>'
            f'<circle r="{f(s * 1.6)}" fill="{col}" fill-opacity=".14"/>')


def k_number(c, p):
    v = int(round(p.get("value", 0)))
    return T(0, p.get("size", 54) * 0.36, str(v), p.get("size", 54), C.get(p.get("color", "blue"), p.get("color")), "middle", 2.0)


def k_title(c, p):
    o = T(0, 0, p.get("text", ""), p.get("size", 64), p.get("color", "#ffffff"), "middle", p.get("ls", 10))
    ul = p.get("ul", 0.0)
    if ul > 0:
        w = tw(p.get("text", ""), p.get("size", 64), p.get("ls", 10)) * ul
        o += f'<line x1="{f(-w / 2)}" y1="22" x2="{f(w / 2)}" y2="22" stroke="#3d7bff" stroke-width="3" stroke-linecap="round"/>'
    return o


def k_text(c, p):
    return T(0, 0, p.get("text", ""), p.get("size", 16), p.get("color", "#8d97b8"), "middle", p.get("ls", 3))


def k_workshop(c, p):
    glow = p.get("glow", 0.2)
    gw = _grad(c, f"ww_{c.id}", [(0, "#ffd98a", 0.55 + 0.4 * glow), (1, "#f4b860", 0.35 + 0.4 * glow)])
    gwin = _grad(c, f"wi_{c.id}", [(0, "#ffe2a0", 1), (1, "#e9a64a", 1)])
    o = '<rect x="-170" y="-190" width="340" height="190" fill="#1d2539" stroke="#4a5578" stroke-width="2.4"/>'
    o += '<rect x="-176" y="-200" width="352" height="14" fill="#121828" stroke="#4a5578" stroke-width="2"/>'
    o += '<rect x="-118" y="-182" width="236" height="30" rx="3" fill="#2a1f18" stroke="#efe6c9" stroke-width="1.6"/>'
    o += T(0, -162, p.get("sign", "BAMFORD & MARTIN"), 15, "#efe6c9", "middle", 2.0)
    for wx in (-152, 90):
        o += f'<rect x="{wx}" y="-134" width="62" height="58" fill="{gwin}" stroke="#4a5578" stroke-width="2.2"/>'
        o += f'<line x1="{wx + 31}" y1="-134" x2="{wx + 31}" y2="-76" stroke="#4a5578" stroke-width="2"/><line x1="{wx}" y1="-105" x2="{wx + 62}" y2="-105" stroke="#4a5578" stroke-width="2"/>'
    o += f'<rect x="-50" y="-112" width="100" height="112" fill="{gw}" stroke="#4a5578" stroke-width="2.2"/>'
    o += '<line x1="0" y1="-112" x2="0" y2="0" stroke="#7a5a30" stroke-width="2.4"/>'
    for i in range(4):
        o += f'<line x1="-50" y1="{-96 + i * 26}" x2="50" y2="{-96 + i * 26}" stroke="#8a6736" stroke-opacity=".5" stroke-width="1.4"/>'
    if glow > 0.4:
        o += f'<ellipse cx="0" cy="2" rx="{f(60 + 30 * glow)}" ry="10" fill="#ffd98a" fill-opacity="{f(0.18 * glow)}"/>'
    return o


def k_lamp(c, p):
    g = _grad(c, f"lp_{c.id}", [(0, "#ffd37a", 0.5), (1, "#ffd37a", 0)], radial=True)
    return (f'<circle cx="0" cy="-150" r="64" fill="{g}"/><line x1="0" y1="0" x2="0" y2="-150" stroke="#3a4260" stroke-width="4"/>'
            '<rect x="-9" y="-160" width="18" height="11" rx="2" fill="#ffe3a0"/>')


def k_person(c, p):
    coat, hat, skin = p.get("coat", "#2b5cff"), p.get("hat", "cap"), p.get("skin", "#e3b08f")
    moving = abs(c.vx) > 8
    ph = p["_x"] * 0.075
    sw = math.sin(ph) * 20 if moving else 0
    br = 1.2 * math.sin(c.t * 2.2) if not moving else 0
    dark = p.get("pants", "#161b2e")
    o = f'<ellipse cx="0" cy="0" rx="26" ry="5" fill="#000" fill-opacity=".4"/>'
    for sgn in (-1, 1):
        o += f'<line x1="{sgn * 6}" y1="-44" x2="{f(sgn * 6 + sgn * sw * 0.6)}" y2="-3" stroke="{dark}" stroke-width="11" stroke-linecap="round"/>'
        o += f'<ellipse cx="{f(sgn * 6 + sgn * sw * 0.6 + 4)}" cy="-3" rx="9" ry="4.5" fill="#0b0d16"/>'
    o += f'<rect x="-19" y="{f(-98 + br)}" width="38" height="58" rx="13" fill="{coat}" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.6"/>'
    for sgn in (-1, 1):
        o += f'<line x1="{sgn * 17}" y1="-90" x2="{f(sgn * 18 - sgn * sw * 0.5)}" y2="-58" stroke="{coat}" stroke-width="9" stroke-linecap="round"/>'
    o += f'<circle cx="0" cy="{f(-112 + br)}" r="14" fill="{skin}"/>'
    if hat == "cap":
        o += f'<path d="M -15 {f(-114 + br)} A 15 15 0 0 1 15 {f(-114 + br)} Z" fill="#1a3fc4" stroke="#c9d8ff" stroke-width="1.2"/><rect x="2" y="{f(-117 + br)}" width="20" height="4" rx="2" fill="#1a3fc4"/>'
    else:
        o += (f'<path d="M -12 {f(-118 + br)} A 12 14 0 0 1 12 {f(-118 + br)} Z" fill="#2a1d14" stroke="#c9b08a" stroke-width="1.2"/>'
              f'<rect x="-19" y="{f(-119 + br)}" width="38" height="4" rx="2" fill="#2a1d14"/>')
    return o


HILL_P = (-60, 470, 1100, 240)


def hill_y(x):
    x0, y0, x1, y1 = HILL_P
    u = max(0.0, min(1.0, (x - x0) / (x1 - x0)))
    return y0 + (y1 - y0) * (u ** 1.15)


def k_hill(c, p):
    g = _grad(c, f"hl_{c.id}", [(0, "#1b5a3f", 1), (1, "#07160f", 1)])
    pts = [(x, hill_y(x)) for x in range(-60, 1101, 20)]
    d = "M " + " L ".join(f"{f(x)} {f(y)}" for x, y in pts) + f" L 1100 700 L -60 700 Z"
    o = f'<path d="{d}" fill="{g}" stroke="#3a9a6a" stroke-width="2.4" stroke-linejoin="round"/>'
    for i, tx in enumerate((150, 250, 340, 430, 560, 640, 730, 930)):
        ty, hh = hill_y(tx), 46 + 14 * (i % 3)
        o += (f'<polygon points="{tx - 15},{f(ty + 2)} {tx + 15},{f(ty + 2)} {tx},{f(ty - hh)}" fill="#0f3a28" stroke="#2c6b4b" stroke-width="1.4"/>'
              f'<polygon points="{tx - 11},{f(ty - hh * 0.4)} {tx + 11},{f(ty - hh * 0.4)} {tx},{f(ty - hh * 1.05)}" fill="#14503a"/>')
    return o


def k_signboard(c, p):
    return ('<line x1="0" y1="0" x2="0" y2="-70" stroke="#6b5a3a" stroke-width="5"/>'
            '<rect x="-76" y="-108" width="152" height="40" rx="5" fill="#efe6c9" stroke="#b9a77a" stroke-width="2.4"/>'
            + T(0, -82, p.get("text", "ASTON HILL"), 18, "#2a2418", "middle", 2.0))


KINDS = {n[2:]: fn for n, fn in globals().items() if n.startswith("k_") and callable(fn)}


# ------------------------------------------------------------------------------------------------ resolve + render
class Ctx:
    def __init__(self, t):
        self.t = t
        self.defs = []
        self.id = ""
        self.vx = 0.0


def resolve(actor, t, byid, cache):
    aid = actor["id"]
    if aid in cache and cache[aid][0] == t:
        return cache[aid][1]
    p = dict(actor.get("props", {}))
    for k, keys in (actor.get("keys") or {}).items():
        p[k] = sample(keys, t, p.get(k))
    att = actor.get("attach")
    if att and att["to"] in byid:
        par = resolve(byid[att["to"]], t, byid, cache)
        p["x"] = par.get("x", 0) + att.get("dx", 0) + p.get("x", 0)
        p["y"] = par.get("y", 0) + att.get("dy", 0) + p.get("y", 0)
        p["a"] = min(p.get("a", 1.0), par.get("a", 1.0)) if att.get("inherit_alpha", False) else p.get("a", 1.0)
    cache[aid] = (t, p)
    return p


def frame_svg(spec, t):
    actors = spec["actors"]
    byid = {a["id"]: a for a in actors}
    cache, ctx = {}, Ctx(t)
    body = []
    for idx, a in enumerate(actors):
        p = resolve(a, t, byid, cache)
        al = p.get("a", 1.0)
        if al <= 0.003 or a["kind"] not in KINDS:
            continue
        ctx.id = a["id"]
        pb = resolve(a, t - 0.04, byid, {})
        ctx.vx = (p.get("x", 0) - pb.get("x", 0)) / 0.04
        p["_x"] = p.get("x", 0)
        sc = p.get("s", 1.0)
        fl = p.get("flip", 1)
        g = (f'<g transform="translate({f(p.get("x", 0))},{f(p.get("y", 0))}) rotate({f(p.get("rot", 0))}) scale({f(sc * fl)},{f(sc)})" '
             f'opacity="{f(min(1.0, al))}">{KINDS[a["kind"]](ctx, p)}</g>')
        body.append((p.get("z", 0), idx, g))
    body.sort(key=lambda b: (b[0], b[1]))
    cam = spec.get("camera") or {}
    cz = sample(cam.get("z"), t, 1.0) if cam.get("z") else 1.0
    world = "".join(b[2] for b in body)
    world = f'<g transform="translate({W / 2},{H / 2}) scale({f(cz)}) translate({-W / 2},{-H / 2})">{ground_svg() if spec.get("ground", True) else ""}{world}</g>'
    return (f'<svg width="{OUT_W}" height="{OUT_H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>{"".join(ctx.defs)}</defs>{background(t)}{world}{caption_svg(spec, t)}</svg>')


def _render_frames(args):
    spec, i0, i1, fps, path = args
    from .render import png_size
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "png", "-framerate", str(fps), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", "-r", str(fps), path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(png_size(frame_svg(spec, i / fps), OUT_W, OUT_H))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return path


def render(spec, out, fps=30, workers=1, audio=None, quiet=False):
    """Render the scene to an MP4. audio: optional list of (wav_path, seconds) per beat, concatenated and muxed in."""
    import os
    import tempfile
    n = int(spec["duration"] * fps)
    workers = max(1, int(workers))
    tmp = tempfile.mkdtemp(prefix="stage_")
    silent = os.path.join(tmp, "v.mp4") if audio else out
    if workers == 1:
        _render_frames((spec, 0, n, fps, silent))
    else:
        from multiprocessing import Pool
        cuts = [round(n * k / (workers * 2)) for k in range(workers * 2 + 1)]
        jobs = [(spec, cuts[k], cuts[k + 1], fps, os.path.join(tmp, f"s{k:03d}.mp4")) for k in range(workers * 2) if cuts[k + 1] > cuts[k]]
        with Pool(workers) as pool:
            parts = []
            for i, pth in enumerate(pool.imap(_render_frames, jobs)):
                parts.append(pth)
                if not quiet:
                    print(f"  segment {i + 1}/{len(jobs)}", flush=True)
        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w") as fh:
            for pth in parts:
                fh.write("file '" + pth.replace("\\", "/") + "'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    if audio:
        wavs = []
        for i, (src, secs) in enumerate(audio):
            w = os.path.join(tmp, f"a{i:03d}.wav")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", "apad", "-t", f"{secs:.3f}", "-ar", "44100", "-ac", "2", w], check=True)
            wavs.append(w)
        al = os.path.join(tmp, "al.txt")
        with open(al, "w") as fh:
            for w in wavs:
                fh.write("file '" + w.replace("\\", "/") + "'\n")
        full = os.path.join(tmp, "vo.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", al, "-c", "copy", full], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", full, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    return out


# more drawing kinds (people, buildings, vehicles, objects, icons, charts, effects, scenery)
from . import stage_lib, stage_lib2, stage_ui, stage_lib3, stage_svg  # noqa: E402,F401
