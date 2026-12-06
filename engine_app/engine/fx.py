"""High-energy effects: easing, word-chunk captions, camera moves, glitch cuts, burst lines, particles."""
import math, random, re
from .gfx import cl, ez, ORG

_STOP = set("the a an and or but of to in on at for with from by is are was were be been it its this that these those you your we our they their he she i as so if then than when what which who how why not no do does did have has had will would can could should may might just very also".split())


def out_back(x, s=1.9):
    x = cl(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def out_cubic(x):
    x = cl(x)
    return 1 - (1 - x) ** 3


def _clean_word(w):
    w = w.replace("\u2019", "'").replace("\u2014", "").replace("\u2013", "")
    w = re.sub(r"[\"\u201c\u201d]", "", w)
    w = re.sub(r"[,;:.!]+$", "", w)
    return w.upper()


def pick_accent(words):
    """Index of the word to highlight in orange: numbers/money first, then the longest meaningful word."""
    best, score = 0, -1
    for i, w in enumerate(words):
        core = re.sub(r"[^\w$%]", "", w)
        s = len(core)
        if re.search(r"\d|\$|%", core):
            s += 20
        if core.lower() in _STOP:
            s -= 6
        if w.endswith("?"):
            s += 2
        if s > score:
            best, score = i, s
    return best


def word_chunks(text, t_start, t_end, max_words=3, max_chars=19, min_dur=0.55):
    """Split narration into 2-3 word caption chunks with estimated timings (proportional to syllable-ish weight)."""
    words = text.split()
    if not words:
        return []

    def weight(w):
        base = len(re.sub(r"\W", "", w)) + 2
        if re.search(r"[.!?]$", w):
            base += 7
        elif re.search(r"[,;:\u2014-]$", w):
            base += 3
        return base

    wts = [weight(w) for w in words]
    groups, cur, clen = [], [], 0
    for i, w in enumerate(words):
        cur.append(i)
        clen += len(w) + 1
        if re.search(r"[.!?,;:]$", w) or len(cur) >= max_words or clen >= max_chars:
            groups.append(cur)
            cur, clen = [], 0
    if cur:
        groups.append(cur)
    merged = []                        # fold tiny leading words ("A", "TO") into the next group
    for g in groups:
        if merged and len(merged[-1]) == 1 and len(words[merged[-1][0]]) <= 3 and not re.search(r"[.!?,;:]$", words[merged[-1][0]]) and len(merged[-1]) + len(g) <= max_words + 1:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    total = sum(wts)
    span = max(t_end - t_start, 0.6)
    out, cum = [], 0.0
    for g in merged:
        w = sum(wts[i] for i in g)
        t0 = t_start + span * cum / total
        cum += w
        out.append({"t0": t0, "t1": t_start + span * cum / total, "idx": g})
    fixed = []                         # enforce a minimum on-screen time by merging into the neighbour
    for c in out:
        if fixed and (c["t1"] - c["t0"] < min_dur or fixed[-1]["t1"] - fixed[-1]["t0"] < min_dur) and len(fixed[-1]["idx"]) + len(c["idx"]) <= 4:
            fixed[-1]["idx"] += c["idx"]
            fixed[-1]["t1"] = c["t1"]
        else:
            fixed.append(dict(c))
    res = []
    for c in fixed:
        ws = [_clean_word(words[i]) for i in c["idx"]]
        res.append({"t0": round(c["t0"], 3), "t1": round(c["t1"], 3), "words": ws, "accent": pick_accent([words[i] for i in c["idx"]])})
    return res


MOVES = ["push", "whip", "pan", "pull", "whip", "drift"]


def camera(cam, t, d, centers):
    """-> (scale, cx, cy, rotation_deg): the scene point (cx, cy) that sits at the middle of the screen."""
    move = cam.get("move", "push")
    z = cam.get("zoom", 1.0)
    pts = centers or [(340, 191)]
    fx, fy = pts[cam.get("focus", 0) % len(pts)]
    px, py = pts[cam.get("prev_focus", 0) % len(pts)]
    u = cl(t / max(d, 0.1))
    k = 0.5
    cx, cy = 340 + (fx - 340) * k, 191 + (fy - 191) * k
    rot = cam.get("rot", 0) * math.sin(u * math.pi)
    if move == "push":
        s = 1.08 + 0.32 * u * z
    elif move == "pull":
        s = 1.50 - 0.34 * u * z
    elif move == "pan":
        ax, ay = 340 + (px - 340) * k, 191 + (py - 191) * k
        e = out_cubic(u * 1.5)
        cx, cy = ax + (cx - ax) * e, ay + (cy - ay) * e
        s = 1.30 + 0.08 * u
    elif move == "whip":
        w = out_cubic(t / 0.32)
        cx += (1 - w) * cam.get("dir", 1) * -150
        s = 1.62 - 0.30 * w + 0.20 * u * z
        rot += (1 - w) * cam.get("dir", 1) * 2.4
    else:  # drift
        s = 1.12 + 0.05 * math.sin(t * 2.0)
        cx += 16 * math.sin(t * 1.7)
        cy += 9 * math.cos(t * 1.3)
        rot = 1.8 * math.sin(t * 1.4)
    return s, cx, cy, rot


def plan_cameras(n, nobj, start=0, prev_focus=0):
    """A camera plan for n consecutive sub-shots: alternating move, focus, zoom, roll and direction."""
    plan = []
    for j in range(n):
        idx = start + j
        focus = idx % max(nobj, 1)
        plan.append({"move": MOVES[idx % len(MOVES)], "focus": focus, "prev_focus": prev_focus if j == 0 else (idx - 1) % max(nobj, 1),
                     "zoom": 1.0 if idx % 2 == 0 else 1.25, "rot": 2.2 if idx % 2 == 0 else -2.2, "dir": 1 if idx % 2 == 0 else -1})
    return plan


def burst(cx, cy, p, r0=46, r1=86, n=10):
    """Radial tick marks that expand and fade (p runs 0..1)."""
    if p <= 0 or p >= 1:
        return ""
    e = out_cubic(p)
    a = 1 - p
    o = ""
    for k in range(n):
        ang = 2 * math.pi * k / n + 0.3
        r_in, r_out = r0 + (r1 - r0) * e, r0 + 14 + (r1 - r0) * e
        o += (f'<line x1="{cx + r_in * math.cos(ang):.1f}" y1="{cy + r_in * math.sin(ang):.1f}" x2="{cx + r_out * math.cos(ang):.1f}"'
              f' y2="{cy + r_out * math.sin(ang):.1f}" stroke="{ORG}" stroke-width="3" stroke-linecap="round" opacity="{a:.2f}"/>')
    return o


_PR = random.Random(42)
_PARTS = [(_PR.uniform(0, 700), _PR.uniform(0, 420), _PR.uniform(-60, -18), _PR.uniform(6, 26), _PR.uniform(1.0, 2.4), _PR.uniform(0.15, 0.38)) for _ in range(26)]


def particles(t):
    """Drifting dots behind the scene so the background is never still."""
    o = ""
    for x0, y0, vx, vy, r, a in _PARTS:
        x = (x0 + vx * t) % 720 - 20
        y = (y0 + vy * t) % 420 - 20
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#ffffff" opacity="{a:.2f}"/>'
    return o


VX0, VX1, VY0, VY1 = 16, 664, 68, 370       # the safe viewport inside the 680x383 frame (below the captions)


def fit_camera(s, cx, cy, bbox, rot=0.0, margin=0.97):
    """Keep the whole composition (bbox, scene coords) inside the screen, even when the camera is tilted:
    cap the zoom and nudge the view centre."""
    if not bbox:
        return s, cx, cy
    x0, y0, x1, y1 = bbox
    Fx0, Fx1, Fy0, Fy1 = 61 + 0.82 * x0, 61 + 0.82 * x1, 72 + 0.82 * y0, 72 + 0.82 * y1
    a = abs(math.radians(rot))
    hw, hh = (Fx1 - Fx0) / 2, (Fy1 - Fy0) / 2
    rw, rh = hw * math.cos(a) + hh * math.sin(a), hw * math.sin(a) + hh * math.cos(a)      # box half-size after the tilt
    bx, by = (Fx0 + Fx1) / 2, (Fy0 + Fy1) / 2
    s = min(s, margin * min((VX1 - VX0) / (2 * rw), (VY1 - VY0) / (2 * rh)))
    cxF, cyF = 61 + 0.82 * cx, 72 + 0.82 * cy
    lo, hi = bx + rw - (VX1 - 340) / s, bx - rw + (340 - VX0) / s
    cxF = (lo + hi) / 2 if lo > hi else min(max(cxF, lo), hi)
    lo, hi = by + rh - (VY1 - 229) / s, by - rh + (229 - VY0) / s
    cyF = (lo + hi) / 2 if lo > hi else min(max(cyF, lo), hi)
    return s, (cxF - 61) / 0.82, (cyF - 72) / 0.82
