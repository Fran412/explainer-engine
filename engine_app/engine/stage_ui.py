"""Stage library, part 3: interface pieces for explaining software tools (Tool Theory).
All origins are the CENTRE of the element. Typing/reveal props are 0..1 (p). Generic placeholders only: no real brand logos."""
import math
import re

from . import stage as S
from .stage import C, f, esc, T, tw, EASE
from .stage_lib import col, lite, dark, mix, vgrad, rr, pg, ci, ln, pth
from .stage_lib2 import _glyph

MONO = "DejaVu Sans Mono, Menlo, Consolas, monospace"
UI_BG, UI_PANEL, UI_LINE, UI_TEXT, UI_DIM = "#0f1426", "#151b33", "#2a3358", "#e8ecf8", "#7d86a3"


def mono(x, y, s, size, fill, anchor="start", op=1.0):
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{MONO}" font-size="{f(size)}" fill="{fill}" fill-opacity="{f(op)}" '
            f'text-anchor="{anchor}" xml:space="preserve">{esc(s)}</text>')


def _reveal(text, p):
    n = int(round(len(text) * max(0.0, min(1.0, p))))
    return text[:n]


def _caret(c, x, y, h, colr="#ffffff"):
    return f'<rect x="{f(x)}" y="{f(y)}" width="2" height="{f(h)}" fill="{colr}" fill-opacity="{1 if int(c.t * 2.2) % 2 == 0 else 0}"/>'


# ------------------------------------------------------------------------------------------------ chrome
def k_window(c, p):
    w, h = p.get("w", 560), p.get("h", 340)
    acc = col(p.get("accent", "blue"))
    o = f'<rect x="{f(-w / 2 + 6)}" y="{f(-h / 2 + 12)}" width="{w}" height="{h}" rx="12" fill="#000" fill-opacity=".35"/>'
    o += rr(-w / 2, -h / 2, w, h, 12, UI_BG, "#3a4570", 2.2)
    o += f'<path d="M {f(-w / 2)} {f(-h / 2 + 34)} L {f(-w / 2)} {f(-h / 2 + 12)} Q {f(-w / 2)} {f(-h / 2)} {f(-w / 2 + 12)} {f(-h / 2)} L {f(w / 2 - 12)} {f(-h / 2)} Q {f(w / 2)} {f(-h / 2)} {f(w / 2)} {f(-h / 2 + 12)} L {f(w / 2)} {f(-h / 2 + 34)} Z" fill="{UI_PANEL}"/>'
    o += ln(-w / 2, -h / 2 + 34, w / 2, -h / 2 + 34, UI_LINE, 1.6)
    for i, cc in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o += ci(-w / 2 + 20 + i * 18, -h / 2 + 17, 5.5, cc)
    if p.get("title"):
        o += T(0, -h / 2 + 22, p["title"], 13, UI_DIM, "middle", 1)
    sb = p.get("sidebar", 0)
    if sb:
        o += rr(-w / 2 + 1, -h / 2 + 35, sb, h - 36, 0, "#121830", "none", 0) + ln(-w / 2 + sb, -h / 2 + 35, -w / 2 + sb, h / 2, UI_LINE, 1.4)
        items = p.get("items") or ["Home", "Projects", "Settings"]
        act = int(p.get("active", 0))
        for i, it in enumerate(items[:8]):
            y = -h / 2 + 62 + i * 34
            if i == act:
                o += rr(-w / 2 + 10, y - 16, sb - 20, 28, 7, mix(acc, "#0f1426", 0.65), "none", 0)
            o += T(-w / 2 + 24, y + 4, str(it), 13, "#ffffff" if i == act else UI_DIM, "start", 0.5)
    return o


def k_browser(c, p):
    w, h = p.get("w", 600), p.get("h", 360)
    o = rr(-w / 2, -h / 2, w, h, 12, UI_BG, "#3a4570", 2.2)
    o += f'<path d="M {f(-w / 2)} {f(-h / 2 + 64)} L {f(-w / 2)} {f(-h / 2 + 12)} Q {f(-w / 2)} {f(-h / 2)} {f(-w / 2 + 12)} {f(-h / 2)} L {f(w / 2 - 12)} {f(-h / 2)} Q {f(w / 2)} {f(-h / 2)} {f(w / 2)} {f(-h / 2 + 12)} L {f(w / 2)} {f(-h / 2 + 64)} Z" fill="{UI_PANEL}"/>'
    for i, cc in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o += ci(-w / 2 + 20 + i * 18, -h / 2 + 16, 5, cc)
    o += rr(-w / 2 + 84, -h / 2 + 5, 150, 22, 7, UI_BG, UI_LINE, 1.2) + T(-w / 2 + 96, -h / 2 + 20, str(p.get("tab", "New tab"))[:16], 11, UI_TEXT, "start", 0.5)
    o += rr(-w / 2 + 14, -h / 2 + 34, w - 28, 24, 12, "#0b1020", UI_LINE, 1.2) + ci(-w / 2 + 30, -h / 2 + 46, 4, col("green"))
    o += T(-w / 2 + 42, -h / 2 + 50, _reveal(str(p.get("url", "tool.example.com")), p.get("p", 1.0)), 12, UI_TEXT, "start", 0.5)
    return o


def k_cursor(c, p):
    clk = p.get("click", 0.0)
    o = ""
    if 0 < clk < 1:
        o += f'<circle r="{f(8 + 30 * clk)}" fill="none" stroke="{col(p.get("color", "blue"))}" stroke-width="3" stroke-opacity="{f(1 - clk)}"/>'
    sc = 1 - 0.12 * math.sin(math.pi * min(1, max(0, clk)))
    o += (f'<g transform="scale({f(sc)})"><path d="M 0 0 L 0 26 L 7 20 L 12 31 L 17 29 L 12 18 L 21 18 Z" fill="#ffffff" stroke="#0d0f18" stroke-width="2" '
          f'stroke-linejoin="round"/></g>')
    return o


# ------------------------------------------------------------------------------------------------ controls
def k_button(c, p):
    text = str(p.get("text", "Run"))
    w = max(90, tw(text, 15, 0.5) + 44)
    h = p.get("h", 40)
    clr = col(p.get("color", "blue"))
    pr = p.get("press", 0.0)
    sc = 1 - 0.07 * pr
    o = ""
    if p.get("hl", 0) > 0:
        o += f'<rect x="{f(-w / 2 - 8)}" y="{f(-h / 2 - 8)}" width="{f(w + 16)}" height="{f(h + 16)}" rx="16" fill="{clr}" fill-opacity="{f(0.28 * p["hl"])}"/>'
    o += f'<g transform="scale({f(sc)})">' + rr(-w / 2, -h / 2, w, h, 10, vgrad(c, "bt", clr, 0.15, 0.25), "#ffffff", 1.4, 0.35)
    o += T(0, 5.5, text, 15, "#ffffff", "middle", 0.5) + "</g>"
    return o


def k_toggle(c, p):
    on = max(0.0, min(1.0, p.get("on", 0.0)))
    clr = mix("#3a4570", col(p.get("color", "green")), on)
    o = rr(-24, -13, 48, 26, 13, clr, "#ffffff", 1.4, 0.3) + ci(-11 + 22 * on, 0, 10, "#ffffff")
    if p.get("label"):
        o += T(36, 5, p["label"], 14, UI_TEXT, "start", 0.5)
    return o


def k_input(c, p):
    w = p.get("w", 340)
    foc = p.get("focus", 1.0)
    txt = _reveal(str(p.get("text", "")), p.get("p", 1.0))
    o = ""
    if p.get("label"):
        o += T(-w / 2, -30, p["label"], 12, UI_DIM, "start", 1)
    o += rr(-w / 2, -20, w, 40, 9, "#0b1020", col(p.get("color", "blue")) if foc > 0.5 else UI_LINE, 2)
    if txt:
        o += T(-w / 2 + 14, 5, txt, 15, UI_TEXT, "start", 0.3)
        o += _caret(c, -w / 2 + 14 + tw(txt, 15, 0.3) + 2, -9, 18) if foc > 0.5 else ""
    else:
        o += T(-w / 2 + 14, 5, str(p.get("placeholder", "Type here...")), 15, "#4a5170", "start", 0.3)
        o += _caret(c, -w / 2 + 14, -9, 18) if foc > 0.5 else ""
    return o


def k_dropdown(c, p):
    w = p.get("w", 240)
    op = max(0.0, min(1.0, p.get("open", 0.0)))
    opts = p.get("options") or ["Option A", "Option B", "Option C"]
    sel = int(p.get("sel", -1))
    o = rr(-w / 2, -20, w, 40, 9, "#0b1020", UI_LINE, 2) + T(-w / 2 + 14, 5, str(p.get("text", opts[0] if sel < 0 else opts[sel]))[:26], 15, UI_TEXT, "start", 0.3)
    o += pth(f"M {f(w / 2 - 28)} -3 L {f(w / 2 - 20)} 5 L {f(w / 2 - 12)} -3", "none", UI_DIM, 2.4)
    if op > 0.02:
        h = len(opts) * 34 + 8
        o += f'<g opacity="{f(op)}" transform="translate(0,{f(-8 * (1 - op))})">' + rr(-w / 2, 26, w, h, 9, UI_PANEL, "#3a4570", 2)
        for i, t in enumerate(opts[:7]):
            y = 26 + 22 + i * 34
            if i == sel:
                o += rr(-w / 2 + 6, y - 18, w - 12, 28, 6, mix(col("blue"), "#151b33", 0.6), "none", 0)
            o += T(-w / 2 + 18, y + 3, str(t)[:26], 14, "#ffffff" if i == sel else "#aab3c8", "start", 0.3)
        o += "</g>"
    return o


def k_panel(c, p):
    w, h = p.get("w", 260), p.get("h", 160)
    o = rr(-w / 2, -h / 2, w, h, 12, UI_PANEL, "#3a4570", 1.8)
    if p.get("title"):
        o += T(-w / 2 + 16, -h / 2 + 26, str(p["title"]), 14, UI_TEXT, "start", 1) + ln(-w / 2, -h / 2 + 38, w / 2, -h / 2 + 38, UI_LINE, 1.2)
    if p.get("hl", 0) > 0:
        o += rr(-w / 2, -h / 2, w, h, 12, "none", col(p.get("color", "blue")), 3, p["hl"])
    return o


def k_tile(c, p):
    """A generic app tile: coloured rounded square with a letter (use for 'a tool', not real logos)."""
    r = p.get("r", 40)
    clr = col(p.get("color", "purple"))
    o = rr(-r, -r, 2 * r, 2 * r, r * 0.42, vgrad(c, "tl", clr, 0.2, 0.3), "#ffffff", 2, 0.5)
    o += T(0, r * 0.32, str(p.get("letter", "A"))[:2], r * 0.95, "#ffffff", "middle", 0)
    if p.get("label"):
        o += T(0, r + 26, str(p["label"]), 15, UI_TEXT, "middle", 1)
    return o


def k_badge(c, p):
    text = str(p.get("text", "NEW"))
    w = tw(text, 12, 1.2) + 20
    clr = col(p.get("color", "green"))
    return rr(-w / 2, -12, w, 24, 12, mix(clr, "#0f1426", 0.55), clr, 1.6) + T(0, 4.5, text, 12, lite(clr, 0.4), "middle", 1.2)


def k_kbd(c, p):
    keys = str(p.get("keys", "Ctrl K")).split()
    o, x = "", -sum(tw(k, 15, 0.5) + 28 + 8 for k in keys) / 2
    for k in keys:
        w = tw(k, 15, 0.5) + 28
        o += rr(x, -17, w, 34, 7, "#1b2240", "#5a6690", 2) + rr(x + 2, -15, w - 4, 26, 5, "#232b4d", "none", 0) + T(x + w / 2, 5, k, 15, UI_TEXT, "middle", 0.5)
        x += w + 8
    return o


# ------------------------------------------------------------------------------------------------ code, terminal, files
KW = {"def", "return", "import", "from", "const", "let", "var", "function", "if", "else", "for", "while", "class", "async", "await", "new", "export", "true", "false", "null", "print"}


def _tokens(line):
    out = []
    for m in re.finditer(r'(#.*|//.*)|("[^"]*"|\'[^\']*\')|(\b\d+\b)|([A-Za-z_]\w*)|(\s+)|(.)', line):
        cm, st, nu, idn, ws, other = m.groups()
        t = m.group(0)
        if cm:
            out.append((t, "#6b7aa6"))
        elif st:
            out.append((t, "#8be28f"))
        elif nu:
            out.append((t, "#f2b84b"))
        elif idn:
            out.append((t, "#c792ea" if t in KW else ("#7fb7ff" if line[m.end():m.end() + 1] == "(" else "#e8ecf8")))
        else:
            out.append((t, "#e8ecf8" if not other else "#89ddff"))
    return out


def k_code(c, p):
    lines = p.get("lines") or ["def hello():", "    print(\"hi\")"]
    w = p.get("w", 420)
    size = p.get("size", 15)
    cw = size * 0.602
    lh = size * 1.55
    h = len(lines) * lh + 52
    total = sum(len(x) + 1 for x in lines)
    shown = int(total * max(0.0, min(1.0, p.get("p", 1.0))))
    o = rr(-w / 2, -h / 2, w, h, 12, "#0b1020", "#3a4570", 2) + rr(-w / 2, -h / 2, w, 30, 12, UI_PANEL, "none", 0) + rr(-w / 2, -h / 2 + 18, w, 12, 0, UI_PANEL, "none", 0)
    for i, cc in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o += ci(-w / 2 + 16 + i * 15, -h / 2 + 15, 4.5, cc)
    if p.get("title"):
        o += T(0, -h / 2 + 20, str(p["title"]), 12, UI_DIM, "middle", 1)
    used, cx, cy = 0, -w / 2 + 18, -h / 2
    for i, line in enumerate(lines):
        y = -h / 2 + 52 + i * lh
        take = max(0, min(len(line), shown - used))
        x = -w / 2 + 18
        pos = 0
        for tok, tc in _tokens(line):
            if pos >= take:
                break
            part = tok[: take - pos]
            if part.strip():
                o += mono(x, y, part, size, tc)
            x += cw * len(part)
            pos += len(tok)
        if used <= shown < used + len(line) + 1 or (shown >= total and i == len(lines) - 1):
            cx, cy = (-w / 2 + 18 + cw * take, y - size * 0.95)
        used += len(line) + 1
    if p.get("p", 1.0) < 1.0 or p.get("caret", False):
        o += _caret(c, cx + 1, cy, size * 1.15, "#ffffff")
    return o


def k_terminal(c, p):
    lines = p.get("lines") or ["$ npm install", "added 42 packages"]
    w = p.get("w", 420)
    size = p.get("size", 15)
    cw, lh = size * 0.602, size * 1.6
    h = len(lines) * lh + 50
    total = sum(len(x) + 1 for x in lines)
    shown = int(total * max(0.0, min(1.0, p.get("p", 1.0))))
    o = rr(-w / 2, -h / 2, w, h, 12, "#070a14", "#3a4570", 2) + rr(-w / 2, -h / 2, w, 28, 12, UI_PANEL, "none", 0) + rr(-w / 2, -h / 2 + 16, w, 12, 0, UI_PANEL, "none", 0)
    for i, cc in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o += ci(-w / 2 + 16 + i * 15, -h / 2 + 14, 4.5, cc)
    used, cx, cy = 0, -w / 2 + 18, -h / 2 + 40
    for i, line in enumerate(lines):
        y = -h / 2 + 50 + i * lh
        take = max(0, min(len(line), shown - used))
        txt = line[:take]
        if txt:
            if line.startswith("$"):
                o += mono(-w / 2 + 18, y, txt[:1], size, "#27d17f") + mono(-w / 2 + 18 + cw, y, txt[1:], size, "#e8ecf8")
            else:
                o += mono(-w / 2 + 18, y, txt, size, "#8d97b8" if not line.lower().startswith(("error", "fail")) else "#ff6b6b")
        if take < len(line) or i == len(lines) - 1:
            if used <= shown < used + len(line) + 1 or shown >= total:
                cx, cy = -w / 2 + 18 + cw * take, y - size * 0.95
        used += len(line) + 1
    return o + _caret(c, cx + 1, cy, size * 1.15, "#27d17f")


def k_filetree(c, p):
    items = p.get("items") or ["src/", "  app.js", "  utils.js", "README.md"]
    n = int(round(len(items) * max(0.0, min(1.0, p.get("p", 1.0)))))
    w = p.get("w", 220)
    hl = int(p.get("hl", -1))
    o = rr(-w / 2, -(len(items) * 28 + 24) / 2, w, len(items) * 28 + 24, 10, UI_PANEL, "#3a4570", 1.8)
    for i, it in enumerate(items[:n]):
        ind = (len(it) - len(it.lstrip(" "))) // 2
        y = -(len(items) * 28) / 2 + i * 28 + 14
        name = it.strip()
        if i == hl:
            o += rr(-w / 2 + 6, y - 14, w - 12, 26, 6, mix(col("blue"), "#151b33", 0.6), "none", 0)
        if name.endswith("/"):
            o += pg([(-w / 2 + 18 + ind * 16, y - 5), (-w / 2 + 34 + ind * 16, y - 5), (-w / 2 + 34 + ind * 16, y + 7), (-w / 2 + 18 + ind * 16, y + 7)], col("gold"), "none", 0)
        else:
            o += rr(-w / 2 + 19 + ind * 16, y - 7, 11, 14, 2, "none", UI_DIM, 1.6)
        o += T(-w / 2 + 42 + ind * 16, y + 4, name, 14, "#ffffff" if i == hl else UI_TEXT, "start", 0.3)
    return o


def k_table(c, p):
    cols_ = p.get("columns") or ["Name", "Status", "Value"]
    rows = p.get("rows") or [["Alpha", "Active", "120"], ["Beta", "Paused", "87"], ["Gamma", "Active", "301"]]
    w = p.get("w", 440)
    n = int(round(len(rows) * max(0.0, min(1.0, p.get("p", 1.0)))))
    h = 40 + len(rows) * 34
    hl = int(p.get("hl", -1))
    o = rr(-w / 2, -h / 2, w, h, 10, UI_PANEL, "#3a4570", 1.8) + rr(-w / 2, -h / 2, w, 38, 10, "#1a2142", "none", 0) + rr(-w / 2, -h / 2 + 20, w, 18, 0, "#1a2142", "none", 0)
    cw = (w - 28) / len(cols_)
    for j, cn in enumerate(cols_):
        o += T(-w / 2 + 16 + j * cw, -h / 2 + 24, str(cn).upper(), 11, UI_DIM, "start", 1.5)
    for i, r in enumerate(rows[:n]):
        y = -h / 2 + 38 + i * 34
        if i == hl:
            o += rr(-w / 2 + 4, y + 2, w - 8, 30, 6, mix(col("blue"), "#151b33", 0.6), "none", 0)
        o += ln(-w / 2, y, w / 2, y, UI_LINE, 1)
        for j, v in enumerate(r[:len(cols_)]):
            vs = str(v)
            clr = {"active": "#27d17f", "done": "#27d17f", "paused": "#f2b84b", "error": "#ff6b6b", "failed": "#ff6b6b"}.get(vs.lower(), UI_TEXT)
            o += T(-w / 2 + 16 + j * cw, y + 22, vs[:18], 14, clr, "start", 0.3)
    return o


# ------------------------------------------------------------------------------------------------ feedback + workflow
def k_toast(c, p):
    pr = EASE["out"](max(0.0, min(1.0, p.get("p", 1.0))))
    w = max(220, tw(str(p.get("text", "Done")), 15, 0.4) + 80)
    clr = col(p.get("color", "green"))
    return (f'<g transform="translate({f((1 - pr) * 40)},0)" opacity="{f(pr)}">' + rr(-w / 2, -26, w, 52, 12, UI_PANEL, clr, 2) + ci(-w / 2 + 28, 0, 13, clr)
            + f'<g transform="translate({f(-w / 2 + 28)},0) scale(.62)">{_glyph(c, str(p.get("icon", "check")), c.t)}</g>' + T(-w / 2 + 52, 5, str(p.get("text", "Done")), 15, UI_TEXT, "start", 0.4) + "</g>")


def k_chat(c, p):
    msgs = p.get("messages") or [["user", "Hello"], ["bot", "Hi! How can I help?"]]
    n = max(0.0, min(1.0, p.get("p", 1.0))) * len(msgs)
    w = p.get("w", 360)
    o, y = "", -len(msgs) * 30
    for i, m in enumerate(msgs):
        if i >= n:
            break
        who, txt = (m + ["", ""])[:2]
        a = min(1.0, n - i)
        bw = min(w * 0.8, tw(str(txt), 14, 0.2) + 30)
        right = who == "user"
        x0 = w / 2 - bw if right else -w / 2
        o += f'<g opacity="{f(a)}">' + rr(x0, y, bw, 40, 14, col("blue") if right else UI_PANEL, "#3a4570" if not right else "none", 1.6) + T(x0 + 15, y + 25, str(txt)[:44], 14, "#ffffff", "start", 0.2) + "</g>"
        y += 52
    return o


def k_node(c, p):
    """A workflow step: icon + label. status idle|running|done|error."""
    st = str(p.get("status", "idle"))
    clr = {"idle": "#3a4570", "running": col("blue"), "done": "#27d17f", "error": "#ff5b5b"}.get(st, "#3a4570")
    w = max(150, tw(str(p.get("label", "Step")), 15, 0.4) + 78)
    o = ""
    if st == "running":
        o += rr(-w / 2 - 5, -37, w + 10, 74, 17, "none", clr, 3, 0.35 + 0.25 * math.sin(c.t * 6))
    o += rr(-w / 2, -32, w, 64, 13, UI_PANEL, clr, 2.4) + ci(-w / 2 + 34, 0, 20, mix(col(p.get("color", "purple")), "#151b33", 0.25), "#ffffff", 1.6)
    o += f'<g transform="translate({f(-w / 2 + 34)},0) scale(.7)">{_glyph(c, str(p.get("icon", "gear")), c.t)}</g>'
    o += T(-w / 2 + 62, 5, str(p.get("label", "Step"))[:18], 15, UI_TEXT, "start", 0.4)
    if st == "done":
        o += ci(w / 2 - 4, -28, 11, "#27d17f", "#05070f", 2) + pth(f"M {f(w / 2 - 9)} -28 L {f(w / 2 - 5)} -24 L {f(w / 2 + 1)} -32", "none", "#ffffff", 2.4)
    return o


def k_loader(c, p):
    if p.get("type", "spinner") == "bar":
        v = max(0.0, min(1.0, p.get("value", 0.5)))
        return rr(-90, -5, 180, 10, 5, "#141a30", UI_LINE, 1.4) + rr(-88, -3, max(8, 176 * v), 6, 3, col(p.get("color", "blue")), "none", 0)
    o = ""
    for i in range(10):
        a = i * math.pi / 5 + c.t * 6
        o += ln(math.cos(a) * 12, math.sin(a) * 12, math.cos(a) * 20, math.sin(a) * 20, col(p.get("color", "blue")), 4, 0.15 + 0.85 * ((i - c.t * 10) % 10) / 10)
    return o


def k_pricing(c, p):
    w, h = 190, 250
    clr = col(p.get("color", "blue"))
    feats = p.get("features") or ["Feature one", "Feature two", "Feature three"]
    o = rr(-w / 2, -h / 2, w, h, 14, UI_PANEL, clr if p.get("hl") else "#3a4570", 3 if p.get("hl") else 1.8)
    o += T(0, -h / 2 + 34, str(p.get("name", "Pro")), 16, UI_DIM, "middle", 2) + T(0, -h / 2 + 84, str(p.get("price", "$12")), 44, "#ffffff", "middle", 0)
    o += T(0, -h / 2 + 106, str(p.get("per", "per month")), 12, UI_DIM, "middle", 1)
    for i, ft in enumerate(feats[:5]):
        y = -h / 2 + 142 + i * 24
        o += pth(f"M {f(-w / 2 + 20)} {f(y)} l 4 4 l 8 -8", "none", clr, 2.6) + T(-w / 2 + 42, y + 5, str(ft)[:18], 13, UI_TEXT, "start", 0.2)
    return o


def k_tabs(c, p):
    items = p.get("items") or ["Overview", "Usage", "Billing"]
    act = int(p.get("active", 0))
    o, x = "", 0
    ws = [tw(str(t), 14, 0.5) + 34 for t in items]
    x = -sum(ws) / 2
    o += ln(x, 18, x + sum(ws), 18, UI_LINE, 1.4)
    for t, w in zip(items, ws):
        on = items.index(t) == act
        o += T(x + w / 2, 6, str(t), 14, "#ffffff" if on else UI_DIM, "middle", 0.5)
        if on:
            o += ln(x + 6, 18, x + w - 6, 18, col(p.get("color", "blue")), 3.4)
        x += w
    return o


def register():
    S.KINDS.update({n[2:]: fn for n, fn in globals().items() if n.startswith("k_") and callable(fn)})


register()
