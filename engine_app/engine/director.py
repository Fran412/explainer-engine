"""The director: script -> stage scene.

The AI never writes pixels or keyframes. It writes a PLAN in a small action language:

  {"cast":  [{"id": "car", "kind": "car", "x": 0.5, "y": "ground", "s": 1.85, "props": {"color": "#c9d0e4"}}, ...],
   "beats": [{"n": 1, "hl": ["DIED", "SEVEN"], "actions": [
        {"do": "enter", "who": "car", "from": "fade", "at": "start"},
        {"do": "chip", "text": "JAMES BOND", "color": "blue", "x": 0.5, "y": 0.26, "at": "James", "until": "save"}]}]}

and this module compiles it, using the narration's word timings, into the keyframed stage spec that engine.stage renders.
"""
import json
import math
import re

from . import stage as S

W, H, GROUND = S.W, S.H, S.GROUND
NO_TEXT_KINDS = {"chip", "text", "title", "stamp"}
COLORISH = {"color", "skin", "coat", "pants", "tie", "hair_color", "hi", "accent", "bag", "screen", "body", "rim"}
HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")
NAMED = set(S.C) | {"silver", "navy", "slate", "brown", "money", "paper", "yellow", "purple", "teal", "orange", "pink", "white"}


def _warn(ws, msg):
    if len(ws) < 60 and msg not in ws:
        ws.append(msg)


# ------------------------------------------------------------------------------------------------ word timing
def _norm(w):
    return re.sub(r"[^a-z0-9$%]", "", str(w).lower())


def estimate_words(text, t0, dur, tail=0.4):
    """Spread the words of a beat over its audio. Real TTS word timestamps can replace this later."""
    words = text.split()
    if not words:
        return []
    span = max(0.5, dur - tail - 0.05)
    wts = []
    for w in words:
        base = len(re.sub(r"\W", "", w)) + 2.0
        pause = 4.0 if w[-1:] in ".?!" else (2.0 if w[-1:] in ",;:" else 0.0)
        wts.append((base, pause))
    tot = sum(a + b for a, b in wts)
    t, out = t0 + 0.05, []
    for w, (a, b) in zip(words, wts):
        d = span * a / tot
        out.append({"raw": w, "norm": _norm(w), "a": t, "b": t + d})
        t += span * (a + b) / tot
    return out


class BeatT:
    def __init__(self, n, text, t0, dur, words=None):
        self.n, self.text, self.t0, self.dur = n, text, t0, dur
        self.no_text = False
        self.words = words if words is not None else estimate_words(text, t0, dur)


def tref(bt, ref, default, ws=None):
    """Resolve a time reference inside beat bt: 'start' | 'end' | seconds | a spoken word | {'word':..,'nth':..}."""
    if ref is None:
        return default
    if isinstance(ref, bool):
        return default
    if isinstance(ref, (int, float)):
        return bt.t0 + max(0.0, min(bt.dur, float(ref)))
    nth = 1
    if isinstance(ref, dict):
        nth, ref = int(ref.get("nth", 1)), ref.get("word", "")
    ref = str(ref)
    if ref == "start":
        return bt.t0
    if ref in ("end", "beat_end"):
        return bt.t0 + bt.dur
    key = _norm(ref.replace("word:", ""))
    hits = [w for w in bt.words if w["norm"] == key] or [w for w in bt.words if key and w["norm"].startswith(key)]
    if len(hits) >= nth >= 1:
        return hits[nth - 1]["a"]
    # close forms of a spoken word (corrects/correct, approves/approve, 'checklists'/'checklist') and near spellings
    if key and bt.words:
        import difflib
        stem = lambda s: re.sub(r"(ing|ed|es|s)$", "", s) if len(s) > 4 else s
        best, score = None, 0.0
        for w in bt.words:
            if len(w["norm"]) < 3:
                continue
            r = difflib.SequenceMatcher(None, stem(key), stem(w["norm"])).ratio()
            if r > score:
                best, score = w, r
        if best is not None and score >= 0.78:
            return best["a"]
    if ws is not None:
        _warn(ws, f"beat {bt.n}: '{ref}' is not spoken in this scene, so that action starts at the scene start")
    return default


# ------------------------------------------------------------------------------------------------ captions
def make_captions(beats, hl_by_beat, maxc=19, maxw=3, force=False):
    caps = []
    for bt in beats:
        if bt.no_text and not force:
            continue
        hl = {_norm(h) for h in hl_by_beat.get(bt.n, [])}
        chunks, cur = [], []
        for w in bt.words:
            cur.append(w)
            line = " ".join(x["raw"] for x in cur)
            if w["raw"][-1:] in ".?!,;:" or len(cur) >= maxw or len(line) >= maxc:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        # merge a tiny last chunk
        if len(chunks) >= 2 and len(" ".join(x["raw"] for x in chunks[-1])) <= 3:
            chunks[-2] += chunks.pop()
        for i, ch in enumerate(chunks):
            t0 = ch[0]["a"]
            t1 = chunks[i + 1][0]["a"] if i + 1 < len(chunks) else bt.t0 + bt.dur
            text = " ".join(x["raw"] for x in ch).upper()
            auto = [x["raw"].upper() for x in ch if re.search(r"\d", x["raw"]) or x["raw"].isupper() and len(x["raw"]) > 1]
            hs = [x["raw"].upper() for x in ch if x["norm"] in hl] or ([] if hl_by_beat.get(bt.n) is not None else auto)
            caps.append({"t0": round(t0, 3), "t1": round(t1, 3), "text": text, "hl": hs})
    return caps


# ------------------------------------------------------------------------------------------------ plan validation
def _safe_val(k, v, depth=0):
    if isinstance(v, bool) or isinstance(v, (int, float)):
        return v if not isinstance(v, float) or math.isfinite(v) else 0
    if isinstance(v, str):
        if k == "svg":
            return v[:12000]
        if k in COLORISH:
            return v if (HEX.match(v) or v in NAMED) else None
        return v[:90]
    if isinstance(v, list) and depth < 2:
        return [_safe_val(k, x, depth + 1) for x in v[:14] if _safe_val(k, x, depth + 1) is not None]
    return None


def clean_props(props):
    out = {}
    for k, v in (props or {}).items() if isinstance(props, dict) else []:
        if not isinstance(k, str) or not re.fullmatch(r"[a-z_][a-z0-9_]{0,24}", k):
            continue
        sv = _safe_val(k, v)
        if sv is not None:
            out[k] = sv
    return out


def pos(v, axis):
    """Plan coordinates are fractions of the frame; 'ground' is the ground line; values over 2 are treated as pixels."""
    if v == "ground":
        return GROUND
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    full = W if axis == "x" else H
    if abs(v) > 2:
        return v
    return v * full


def validate_plan(plan):
    ws = []
    if not isinstance(plan, dict):
        return {"cast": [], "beats": []}, ["plan was not an object"]
    seen, cast = set(), []
    for a in (plan.get("cast") or [])[:60]:
        if not isinstance(a, dict) or not re.fullmatch(r"[A-Za-z0-9_]{1,24}", str(a.get("id", ""))) or a["id"] in seen:
            continue
        kind = a.get("kind")
        if kind not in S.KINDS:
            _warn(ws, f"cast '{a['id']}': unknown kind '{kind}', replaced by a question icon")
            a = dict(a, kind="icon", props={"name": "question"})
        if kind == "svg":
            from .stage_svg import sanitize
            if not sanitize((a.get("props") or {}).get("svg", "")):
                _warn(ws, f"cast '{a['id']}': the custom drawing was empty or not allowed, replaced by a question icon")
                a = dict(a, kind="icon", props={"name": "question"})
        seen.add(a["id"])
        cast.append(a)
    ids = {a["id"] for a in cast}
    beats = []
    for b in (plan.get("beats") or [])[:60]:
        if not isinstance(b, dict):
            continue
        acts = []
        for ac in (b.get("actions") or [])[:30]:
            if not isinstance(ac, dict) or ac.get("do") not in VERBS:
                continue
            if ac["do"] in ("enter", "exit", "move", "set", "show", "hide", "count", "pulse") and ac.get("who") not in ids:
                _warn(ws, f"beat {b.get('n')}: action '{ac['do']}' refers to unknown actor '{ac.get('who')}', skipped")
                continue
            acts.append(ac)
        beats.append({**b, "actions": acts})
    return {"cast": cast, "beats": beats, "world": plan.get("world") or {}}, ws


# ------------------------------------------------------------------------------------------------ compiler
VERBS = {"enter", "exit", "move", "set", "show", "hide", "chip", "count", "stamp", "flash", "pulse", "clear"}
# ------------------------------------------------------------------------------------------------ layout manager
GROUND_KINDS = {"flame", "pot", "person", "crowd", "building", "workshop", "lamp", "car", "car_coupe", "car_vintage", "f1", "truck", "bus", "van", "ship", "laptop",
                "server", "tv", "table", "docstack", "signboard"}
EXEMPT_KINDS = {"flame", "steam", "halo", "hill", "skyline", "road", "water", "cloud", "tree", "ecg", "sparkle", "burst", "ripple", "flash", "chip", "stamp", "text", "title",
                "cursor", "deaths", "badge", "kbd", "arrow", "flow", "xmark", "clapper", "number", "loader"}
UI_CHILDREN = {"input", "button", "toggle", "dropdown", "code", "terminal", "filetree", "table", "chat", "toast", "node", "tile", "tabs", "pricing", "chart",
               "counter", "bar", "gauge", "icon", "panel", "document", "money", "phone", "timeline"}
CONTAINERS = {"window", "browser", "panel"}
BUILDING_SIZES = {"office": (130, 250), "tower": (96, 340), "bank": (280, 170), "shop": (230, 150), "house": (200, 140), "factory": (300, 200),
                  "hospital": (260, 220), "warehouse": (300, 150), "school": (270, 160)}
FIXED_SIZES = {"person": (60, 140), "workshop": (340, 200), "lamp": (30, 170), "car": (310, 110), "car_coupe": (310, 110), "car_vintage": (250, 115),
               "f1": (290, 80), "truck": (230, 115), "bus": (265, 96), "van": (200, 95), "ship": (300, 100), "laptop": (170, 100), "tv": (152, 100),
               "table": (220, 80), "docstack": (90, 50), "signboard": (160, 110), "plane": (270, 70), "rocket": (90, 190), "document": (84, 110),
               "phone": (60, 112), "node": (200, 64), "button": (130, 40), "toggle": (110, 26), "toast": (260, 52), "pricing": (190, 250), "tabs": (260, 40),
               "chart": (300, 170), "gauge": (190, 110), "flame": (60, 90), "pot": (170, 120), "thermometer": (50, 160), "magnet": (100, 130),
               "spring": (70, 130), "lever": (112, 110), "droplet": (60, 70), "gears": (120, 100), "svg": (200, 200)}


def _size(kind, p):
    t = p.get("type")
    if kind == "building":
        return BUILDING_SIZES.get(t or "office", (200, 160))
    if kind == "crowd":
        return max(1, int(p.get("n", 5) or 5)) * 60, 140
    if kind == "server":
        return 92, int(p.get("n", 4) or 4) * 26 + 8
    if kind == "money":
        return {"bill": (96, 52), "coin": (56, 56), "coinstack": (60, 90), "bag": (70, 70), "safe": (100, 100), "card": (104, 64)}.get(t or "bill", (80, 60))
    if kind == "icon":
        return 2 * float(p.get("r", 34) or 34), 2 * float(p.get("r", 34) or 34)
    if kind == "tile":
        return 2 * float(p.get("r", 40) or 40), 2 * float(p.get("r", 40) or 40) + 30
    if kind == "counter":
        return 11 * 0.62 * float(p.get("size", 52) or 52), 1.3 * float(p.get("size", 52) or 52)
    if kind in ("window", "browser", "panel"):
        dw, dh = {"window": (560, 340), "browser": (600, 360), "panel": (260, 160)}[kind]
        return float(p.get("w", dw) or dw), float(p.get("h", dh) or dh)
    if kind in ("input", "dropdown"):
        return float(p.get("w", 340 if kind == "input" else 240) or 300), 60 + (len(p.get("options") or [1, 2, 3]) * 34 if kind == "dropdown" and p.get("open") else 0)
    if kind == "bar":
        return float(p.get("w", 280) or 280), 40
    if kind == "timeline":
        return float(p.get("w", 760) or 760), 60
    if kind in ("code", "terminal"):
        return float(p.get("w", 420) or 420), len(p.get("lines") or [1, 2]) * 24 + 52
    if kind == "filetree":
        return float(p.get("w", 220) or 220), len(p.get("items") or [1, 2, 3, 4]) * 28 + 24
    if kind == "table":
        return float(p.get("w", 440) or 440), len(p.get("rows") or [1, 2, 3]) * 34 + 40
    if kind == "chat":
        return float(p.get("w", 360) or 360), len(p.get("messages") or [1, 2]) * 52 + 20
    return FIXED_SIZES.get(kind, (120, 120))


def _box(kind, props, x, y, s):
    w, h = _size(kind, props)
    w, h = w * s, h * s
    if kind in GROUND_KINDS:
        return (x - w / 2, y - h, x + w / 2, y)
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def _inter(a, b):
    ix, iy = max(0, min(a[2], b[2]) - max(a[0], b[0])), max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix * iy


def _area(a):
    return max(1.0, (a[2] - a[0]) * (a[3] - a[1]))


def _inside(a, b, pad=10):
    return a[0] >= b[0] - pad and a[1] >= b[1] - pad and a[2] <= b[2] + pad and a[3] <= b[3] + pad




class Builder:
    def __init__(self):
        self.actors, self.order = {}, []

    def add(self, aid, kind, props, attach=None, hidden=True):
        a = {"id": aid, "kind": kind, "props": props, "keys": {}}
        if attach:
            a["attach"] = attach
        if hidden:
            a["keys"]["a"] = [[0.0, 0]]
        self.actors[aid] = a
        self.order.append(aid)
        return a

    def val(self, aid, prop, default=0):
        a = self.actors[aid]
        ks = a["keys"].get(prop)
        if ks:
            return ks[-1][1]
        return a["props"].get(prop, default)

    def _push(self, aid, prop, t, v, ease=None):
        ks = self.actors[aid]["keys"].setdefault(prop, [])
        if ks and t <= ks[-1][0]:
            t = ks[-1][0] + 0.001
        ks.append([round(t, 3), v] + ([ease] if ease else []))

    def tween(self, aid, prop, t0, t1, v1, ease="inout"):
        cur = self.val(aid, prop, 1.0 if prop in ("a", "s") else 0)
        ks = self.actors[aid]["keys"].setdefault(prop, [])
        if not ks or ks[-1][0] < t0 - 1e-6:
            self._push(aid, prop, t0, cur)
        self._push(aid, prop, max(t1, t0 + 0.02), v1, ease)

    def step(self, aid, prop, t, v):
        """Instant change at time t (numbers get a hold key just before, so they do not slide from an earlier key)."""
        ks = self.actors[aid]["keys"].setdefault(prop, [])
        if not ks:
            self._push(aid, prop, 0.0, self.actors[aid]["props"].get(prop, v if not isinstance(v, (int, float)) else 0))
        prev = ks[-1][1]
        if isinstance(prev, (int, float)) and isinstance(v, (int, float)) and not isinstance(prev, bool) and ks[-1][0] < t - 0.003:
            self._push(aid, prop, t - 0.002, prev)
        self._push(aid, prop, t, v)


def _dur(ac, default, lo=0.05, hi=4.0):
    try:
        return max(lo, min(hi, float(ac.get("dur", default))))
    except (TypeError, ValueError):
        return default


def _ease(ac, default="inout"):
    e = ac.get("ease")
    return e if e in S.EASE else default


def compile_chapter(plan, bts, prefix, b, hl, ws, last, no_text):
    plan, w2 = validate_plan(plan)
    ws.extend(w2)
    ids = {a["id"]: prefix + a["id"] for a in plan["cast"]}
    for a in plan["cast"]:
        if no_text and a["kind"] in NO_TEXT_KINDS:
            continue
        props = clean_props(a.get("props"))
        for k, full in (("w", W), ("h", H), ("dx", W), ("dy", H)):          # the AI sometimes gives sizes as fractions of the frame
            if isinstance(props.get(k), (int, float)) and not isinstance(props[k], bool) and 0 < abs(props[k]) <= 2:
                props[k] = props[k] * full
        for k in ("x", "y"):
            if a.get(k) is not None:
                v = pos(a[k], k)
                if v is not None:
                    props[k] = v
        for k in ("s", "rot", "z", "flip"):
            if isinstance(a.get(k), (int, float)):
                props[k] = a[k]
        att = None
        if isinstance(a.get("attach"), dict) and a["attach"].get("to") in ids:
            att = {"to": ids[a["attach"]["to"]], "dx": float(a["attach"].get("dx", 0)), "dy": float(a["attach"].get("dy", -120))}
        b.add(ids[a["id"]], a["kind"], props, att, hidden=not a.get("visible", False))
    by_n = {int(bt.n): bt for bt in bts}
    chip_i = 0
    queue = []
    for pb in plan["beats"]:
        try:
            bt = by_n.get(int(pb.get("n")))
        except (TypeError, ValueError):
            bt = None
        if bt is None:
            continue
        if pb.get("no_words") is True or str(pb.get("text", "")).strip().lower() in ("none", "off", "hide"):
            bt.no_text = True
        if isinstance(pb.get("hl"), list):
            hl[bt.n] = [str(x) for x in pb["hl"]][:6]
        for ac in pb["actions"]:
            who_ = ids.get(ac.get("who"))
            if who_ is not None and who_ not in b.actors:
                continue
            tq = tref(bt, ac.get("at"), bt.t0, ws) + float(ac.get("after", 0) or 0)
            queue.append((max(bt.t0 - 0.2, min(bt.t0 + bt.dur, tq)), len(queue), bt, ac))
    vis, keep = {}, {ids[a["id"]] for a in plan["cast"] if a.get("keep") and a["id"] in ids}
    nice = lambda aid: aid.split("_", 1)[-1]

    def retire(aid, t, why):
        if aid not in vis:
            return
        vis.pop(aid, None)
        b._push(aid, "a", t, b.val(aid, "a", 1.0))
        b.tween(aid, "a", t, t + 0.3, 0.0)
        _warn(ws, f"auto-cleared '{nice(aid)}' ({why})")

    def avoid_keep(aid, x, y, s):
        """If a new thing would land on a 'keep' actor (the main subject), slide it sideways to the nearest free spot."""
        a = b.actors[aid]
        if a["kind"] in EXEMPT_KINDS or a.get("attach") or not keep:
            return x
        obst = [_box(b.actors[k]["kind"], b.actors[k]["props"], b.val(k, "x", W / 2), b.val(k, "y", GROUND), b.val(k, "s", 1.0))
                for k in keep if k in vis and k in b.actors and k != aid and b.actors[k]["kind"] not in EXEMPT_KINDS]
        hit = lambda xx: any(_inter(_box(a["kind"], a["props"], xx, y, s), o) / min(_area(_box(a["kind"], a["props"], xx, y, s)), _area(o)) > 0.12 for o in obst)
        if not hit(x):
            return x
        w = _size(a["kind"], a["props"])[0] * s
        lo, hi = w / 2 + 12, W - w / 2 - 12
        for step in range(1, 40):
            for cand in (x + step * 30, x - step * 30):
                if lo <= cand <= hi and not hit(cand):
                    _warn(ws, f"moved '{nice(aid)}' sideways so it does not cover the main subject")
                    return cand
        return x

    def place(aid, t, x, y, s):
        """Register an actor as visible at (x,y); fade out whatever it would sit on top of, and keep at most 5 things on screen."""
        a = b.actors[aid]
        if a["kind"] in EXEMPT_KINDS or a.get("attach"):
            return
        me = _box(a["kind"], a["props"], x, y, s)
        for oid in list(vis):
            if oid == aid or oid in keep:
                continue
            o = b.actors[oid]
            ob = _box(o["kind"], o["props"], b.val(oid, "x", W / 2), b.val(oid, "y", GROUND), b.val(oid, "s", 1.0))
            if _inter(me, ob) / min(_area(me), _area(ob)) < 0.3:
                continue
            if o["kind"] in CONTAINERS and a["kind"] in UI_CHILDREN and _inside(me, ob):
                continue
            retire(oid, t, f"'{nice(aid)}' appeared in the same place")
        vis[aid] = t
        extra = [v for v in vis if v not in keep and v != aid]
        while len(vis) > 5 and extra:
            oldest = min(extra, key=lambda k: vis[k])
            extra.remove(oldest)
            retire(oldest, t, "too many things on screen at once")

    bidx = {int(x.n): i for i, x in enumerate(bts)}
    last_ref = {}                                   # the last scene in which the plan still does something with each actor
    for _t, _qi, _bt, _ac in queue:
        _w = ids.get(_ac.get("who"))
        if _w is not None:
            last_ref[_w] = max(last_ref.get(_w, -1), bidx.get(int(_bt.n), 0))
    touch, cur_bi = {}, -1
    for t, _qi, bt, ac in sorted(queue, key=lambda q: (q[0], q[1])):
            do = ac["do"]
            who = ids.get(ac.get("who"))
            if who is not None and who not in b.actors:
                continue
            bi = bidx.get(int(bt.n), 0)
            if bi != cur_bi:                       # things nobody has used for two scenes leave on their own
                cur_bi = bi
                for oid in list(vis):
                    if oid not in keep and bi - touch.get(oid, bi) >= 2 and last_ref.get(oid, -1) < bi:
                        retire(oid, bt.t0 + 0.1, "not used for two scenes")
            if who is not None and do in ("enter", "show", "move", "set", "count", "pulse"):
                touch[who] = bi
            if do == "enter":
                d, src = _dur(ac, 0.5), ac.get("from", "fade")
                tx, ty = b.val(who, "x", W / 2), b.val(who, "y", GROUND)
                if ac.get("x") is not None and pos(ac["x"], "x") is not None:
                    tx = pos(ac["x"], "x")
                if ac.get("y") is not None and pos(ac["y"], "y") is not None:
                    ty = pos(ac["y"], "y")
                nx_ = avoid_keep(who, tx, ty, b.val(who, "s", 1.0))
                if nx_ != tx:
                    tx = nx_
                    b.actors[who]["props"]["x"] = tx
                place(who, t, tx, ty, b.val(who, "s", 1.0))
                b.step(who, "a", t, 0)
                b._push(who, "a", t + min(0.2, d), 1.0)
                if src in ("left", "right"):
                    b.step(who, "x", t, -220 if src == "left" else W + 220)
                    b.tween(who, "x", t, t + d, tx, _ease(ac, "out"))
                    b.step(who, "y", t, ty)
                elif src in ("top", "bottom"):
                    b.step(who, "y", t, -200 if src == "top" else H + 200)
                    b.tween(who, "y", t, t + d, ty, _ease(ac, "out"))
                    b.step(who, "x", t, tx)
                elif src == "pop":
                    base = b.val(who, "s", 1.0)
                    b.step(who, "s", t, base * 0.6)
                    b.tween(who, "s", t, t + d, base, "back")
                elif src == "rise":
                    b.step(who, "y", t, ty + 26)
                    b.tween(who, "y", t, t + d, ty, "out")
                if ac.get("x") is not None and src not in ("left", "right"):
                    b.step(who, "x", t, tx)
            elif do == "exit":
                d, dst = _dur(ac, 0.5), ac.get("to", "fade")
                vis.pop(who, None)
                b._push(who, "a", t, b.val(who, "a", 1.0))
                if dst in ("left", "right"):
                    b.tween(who, "x", t, t + d, -240 if dst == "left" else W + 240, _ease(ac, "in"))
                    b.tween(who, "a", t + d * 0.6, t + d, 0.0)
                elif dst in ("down", "up"):
                    b.tween(who, "y", t, t + d, b.val(who, "y", GROUND) + (90 if dst == "down" else -90), "in")
                    b.tween(who, "a", t + d * 0.3, t + d, 0.0)
                else:
                    b.tween(who, "a", t, t + d, 0.0)
            elif do == "move" and ac.get("along") == "hill" and ac.get("x") is not None:
                d, x0, x1 = _dur(ac, 1.5), b.val(who, "x", 0), pos(ac["x"], "x")
                ez = S.EASE[_ease(ac, "inout")]
                n = max(2, int(d / 0.08))
                for i in range(n + 1):
                    x = x0 + (x1 - x0) * ez(i / n)
                    tt = t + d * i / n
                    b.tween(who, "x", tt - 0.001 if i else t, tt, x, "linear")
                    b.tween(who, "y", tt - 0.001 if i else t, tt, S.hill_y(x), "linear")
                    b.tween(who, "rot", tt - 0.001 if i else t, tt, math.degrees(math.atan2(S.hill_y(x + 6) - S.hill_y(x - 6), 12)), "linear")
            elif do == "move":
                d = _dur(ac, 0.8)
                nx = pos(ac["x"], "x") if ac.get("x") is not None and pos(ac["x"], "x") is not None else b.val(who, "x", W / 2)
                ny = pos(ac["y"], "y") if ac.get("y") is not None and pos(ac["y"], "y") is not None else b.val(who, "y", GROUND)
                if who in vis:
                    place(who, t + d, nx, ny, float(ac["s"]) if isinstance(ac.get("s"), (int, float)) else b.val(who, "s", 1.0))
                for k in ("x", "y"):
                    if ac.get(k) is not None and pos(ac[k], k) is not None:
                        b.tween(who, k, t, t + d, pos(ac[k], k), _ease(ac))
                for k in ("s", "rot"):
                    if isinstance(ac.get(k), (int, float)):
                        b.tween(who, k, t, t + d, ac[k], _ease(ac))
            elif do == "set":
                prop = str(ac.get("prop", ""))
                if not re.fullmatch(r"[a-z_][a-z0-9_]{0,24}", prop):
                    continue
                v = _safe_val(prop, ac.get("value"))
                if v is None:
                    continue
                if prop in ("x", "y") and isinstance(v, (int, float)):
                    v = pos(v, prop)
                d = float(ac.get("dur", 0) or 0)
                if isinstance(v, (int, float)) and not isinstance(v, bool) and d > 0:
                    b.tween(who, prop, t, t + min(4.0, d), v, _ease(ac))
                else:
                    b.step(who, prop, t, v)
            elif do == "clear":
                for oid in list(vis):
                    if oid not in keep:
                        retire(oid, t, "cleared on purpose")
            elif do in ("show", "hide"):
                d = _dur(ac, 0.25)
                if do == "show":
                    place(who, t, b.val(who, "x", W / 2), b.val(who, "y", GROUND), b.val(who, "s", 1.0))
                else:
                    vis.pop(who, None)
                b._push(who, "a", t, b.val(who, "a", 0 if do == "show" else 1.0))
                b.tween(who, "a", t, t + d, 1.0 if do == "show" else 0.0)
            elif do == "count":
                d = _dur(ac, 1.0, 0.1, 6.0)
                try:
                    v0, v1 = float(ac.get("from", 0)), float(ac.get("to", 0))
                except (TypeError, ValueError):
                    continue
                b.step(who, "value", t, v0)
                b.tween(who, "value", t, t + d, v1, _ease(ac, "out"))
            elif do == "pulse":
                d, k = _dur(ac, 0.5, 0.1, 2.0), max(0.7, min(1.5, float(ac.get("scale", 1.15) or 1.15)))
                s0 = b.val(who, "s", 1.0)
                b.tween(who, "s", t, t + d / 2, s0 * k, "out")
                b.tween(who, "s", t + d / 2, t + d, s0, "inout")
            elif do in ("chip", "stamp"):
                if no_text or bt.no_text:
                    continue
                chip_i += 1
                aid = f"{prefix}{do}{bt.n}_{chip_i}"
                props = clean_props({k: ac.get(k) for k in ("text", "color", "size", "tilt") if ac.get(k) is not None})
                props["text"] = str(ac.get("text", ""))[:40].upper() if do == "chip" else str(ac.get("text", ""))[:24].upper()
                att = None
                if isinstance(ac.get("attach"), dict) and ac["attach"].get("to") in ids:
                    att = {"to": ids[ac["attach"]["to"]], "dx": float(ac["attach"].get("dx", 0)), "dy": float(ac["attach"].get("dy", -150))}
                else:
                    props["x"] = pos(ac.get("x", 0.5), "x") or W / 2
                    props["y"] = pos(ac.get("y", 0.27), "y") or H * 0.27
                props["z"] = 6
                b.add(aid, do, props, att)
                until = tref(bt, ac.get("until"), bt.t0 + bt.dur, ws) if ac.get("until") is not None else bt.t0 + bt.dur
                if do == "chip":
                    b._push(aid, "a", t, 0)
                    b._push(aid, "a", t + 0.12, 1.0)
                    b._push(aid, "s", t, 0.7)
                    b._push(aid, "s", t + 0.24, 1.0, "back")
                else:
                    b._push(aid, "a", t, 0)
                    b._push(aid, "a", t + 0.02, 1.0)
                    b._push(aid, "p", t, 0.0)
                    b._push(aid, "p", t + 0.2, 1.0, "snap")
                if until > t + 0.4 and ac.get("until") is not None or do == "chip":
                    b._push(aid, "a", max(t + 0.3, until), 1.0)
                    b._push(aid, "a", max(t + 0.3, until) + 0.22, 0.0)
            elif do == "flash":
                aid = f"{prefix}flash{bt.n}_{len(b.order)}"
                b.add(aid, "flash", {"z": 30}, None)
                st = max(0.05, min(0.8, float(ac.get("strength", 0.5) or 0.5)))
                b._push(aid, "a", t, 0)
                b._push(aid, "a", t + 0.05, st, "out")
                b._push(aid, "a", t + 0.5, 0.0, "out")
    # leave the stage clean at the end of a chapter
    t_end = bts[-1].t0 + bts[-1].dur
    if not last:
        for aid in list(b.actors):
            if aid.startswith(prefix) and b.val(aid, "a", 1.0) > 0:
                b._push(aid, "a", t_end - 0.15, b.val(aid, "a", 1.0))
                b._push(aid, "a", t_end + 0.25, 0.0)


def compile_plans(chapters, beats_t, no_text=False):
    """chapters: [(plan, [BeatT])]. Returns (stage spec, warnings)."""
    b, ws, hl = Builder(), [], {}
    for i, (plan, bts) in enumerate(chapters):
        compile_chapter(plan, bts, f"c{i}_", b, hl, ws, i == len(chapters) - 1, no_text)
    dur = beats_t[-1].t0 + beats_t[-1].dur
    actors = []
    for aid in b.order:
        a = b.actors[aid]
        a["keys"] = {k: v for k, v in a["keys"].items() if v}
        actors.append(a)
    caps = [] if no_text else make_captions(beats_t, hl)
    srt = make_captions(beats_t, hl, force=True)          # the subtitle file always has every line, even when words are hidden on screen
    hidden = [bt for bt in beats_t if bt.no_text]
    if hidden and not no_text:
        _warn(ws, "captions and words are hidden in scene(s) " + ", ".join(str(bt.n) for bt in hidden[:12]) +
              ("" if not getattr(hidden[0], "no_text_why", "") else f" (the visual notes say '{hidden[0].no_text_why}')"))
    ground = any((validate_plan(pl)[0].get("world") or {}).get("ground", True) is not False for pl, _ in chapters)
    return {"duration": round(dur, 3), "captions": caps, "srt": srt, "actors": actors, "ground": ground}, ws


def beats_with_times(beats, durs):
    out, t = [], 0.0
    from .planner import no_text_phrase
    for bt, d in zip(beats, durs):
        b = BeatT(bt["id"], bt["text"], t, d)
        b.no_text_why = no_text_phrase(bt)
        b.no_text = bool(b.no_text_why)
        out.append(b)
        t += d
    return out


# ------------------------------------------------------------------------------------------------ the AI
def _doc():
    from .director_doc import KIND_DOC, EXAMPLE
    return KIND_DOC, EXAMPLE


def system_prompt():
    kd, ex = _doc()
    return f"""You are the DIRECTOR of an animated explainer. You turn narration into ONE continuous scene on a persistent stage,
like a calm motion-graphics short: a few well-drawn things stay on screen and change as the story moves. You do not make slides.

CANVAS. Coordinates are fractions of the frame: x 0 (left) .. 1 (right); y 0 (top) .. 1 (bottom); y "ground" = the ground line (about 0.78).
The top 18% is reserved for captions (the engine writes them from the narration): put nothing important above y 0.2. Chips and counters live at y 0.24-0.34.
Standing things (people, buildings, vehicles on the ground) use y "ground". Floating things (icons, documents, counters) use a y fraction.

OUTPUT. One JSON object, nothing else. Add "world": {{"ground": false}} when the scene has no standing objects (software screens, diagrams, data) so no ground line is drawn:
{{"world": {{}}, "cast": [ {{"id": "short_id", "kind": "<kind>", "x": 0.5, "y": "ground", "s": 1.0, "z": 0, "flip": 1, "visible": false, "props": {{...}}, "attach": {{"to": "id", "dx": 0, "dy": -150}} }} ],
 "beats": [ {{"n": <beat number>, "hl": ["WORDS","TO","HIGHLIGHT"], "actions": [ ... ]}} ]}}

Declare every persistent thing in "cast" (hidden until an action shows it). Then give each beat a few actions, tied to the spoken words:
  {{"do":"enter","who":id,"from":"left|right|top|bottom|fade|pop|rise","at":WHEN,"dur":0.5,"x":..,"y":..}}
  {{"do":"exit","who":id,"to":"left|right|down|up|fade","at":WHEN,"dur":0.5}}
  {{"do":"move","who":id,"x":..,"y":..,"s":..,"rot":..,"at":WHEN,"dur":0.8,"ease":"inout|out|in|linear|back"}}
  {{"do":"set","who":id,"prop":"<prop>","value":<number|text>,"at":WHEN,"dur":0.6}}        (tweens numbers when dur>0; colors/text change instantly)
  {{"do":"show"|"hide","who":id,"at":WHEN}}
  {{"do":"count","who":id,"from":0,"to":100000000,"at":WHEN,"dur":1.4}}                   (for counter / number actors)
  {{"do":"pulse","who":id,"at":WHEN,"scale":1.15}}
  {{"do":"chip","text":"SHORT LABEL","color":"blue|red|gold|green|gray|cream|teal|purple|orange","x":0.5,"y":0.27,"at":WHEN,"until":WHEN}}   (or "attach":{{"to":id,"dy":-150}} to follow an actor)
  {{"do":"stamp","text":"TOP SECRET","color":"red","x":..,"y":..,"at":WHEN}}
  {{"do":"flash","strength":0.5,"at":WHEN}}
  {{"do":"clear","at":WHEN}}                                                                  (everything that is not marked "keep": true leaves the stage)
WHEN is "start", "end", a number of seconds into the beat, or a WORD that is spoken in that beat (copy it exactly from that beat's "text"; never use a word that only appears in the visual script, or the action will fire at the scene start) (the action starts when the word is said; use {{"word":"seven","nth":2}} for a repeated word). Add "after":0.3 to delay.

HOW TO DIRECT (this is what makes it look good):
- ONE world. Keep the main subject on stage across beats and let things change around it. Do not replace everything every beat.
- Motion must mean something: arrivals, departures, a counter running up, a stamp landing, a line drawing, something breaking. No decorative bobbing.
- Time actions to the exact word they illustrate. One clear visual idea per phrase; 1-4 actions per beat. Leave quiet beats quiet.
- Use specific, concrete things from the story (the real car, the right building, the right object) and chips for names, places, dates and numbers.
- COMPOSITION. Show at most 3 main things at once. When something new appears where something else is, the old thing must leave first (exit, hide or clear); the engine also fades out whatever a new thing lands on, so decide what stays. Mark the one subject that must stay as "keep": true in cast.
- Use ONE window or browser at a time; never stack windows. Put UI pieces (inputs, buttons, code, nodes) inside a window only if they fit within it, otherwise show them without a window. Never put a person inside a window.
- Spread things out: a left-centre-right row uses x 0.25 / 0.5 / 0.75. Keep the hero at scale 1.3 or more so it reads on a phone. Leave the top 20% empty for captions.
- Never show an empty window or browser: put real content in it (a code, input, chat, table or node actor positioned inside it) or leave the window out. For code use the "code" kind, not a window.
- Sizes (w, h, dx, dy) are in PIXELS of a 1024x576 frame, for example a window w 560 h 340; never fractions. Only x, y are fractions.
- Things you do not touch for two scenes fade out on their own, so mention a thing again (move, set, pulse) if it should stay, or mark it "keep": true.
- Max ~14 cast members per chapter. Chips: 1-3 words, ALL CAPS meaning. At most one or two chips on screen at once.
- Scene changes: exit the old things (fade or slide) and enter the new ones at the transition word. Keep ground items on y "ground".
- Never invent kinds or props. Use only the kinds below.
- NEVER use an unrelated icon as a stand-in for a real object (a gear is not a rice cooker, a padlock is not a magnet). Use a specific kind from the list, or draw it yourself with the "svg" kind.
- If the visual script asks for no text, no words or no captions for a part, set "no_words": true on that beat (the engine then shows no captions or chips for it). Otherwise omit it.

KINDS (anchor: ground = origin at the ground line; float = origin at the centre):
{kd}

EXAMPLE (first beats of a story about a car company that kept dying):
{ex}
"""


class LLMDirector:
    """Uses the same provider setup as the scene planner (ANTHROPIC_API_KEY, or OPENAI_API_KEY + OPENAI_BASE_URL)."""

    def __init__(self, model=None, chunk=14):
        from .planner import LLMPlanner
        self.p = LLMPlanner(model=model)
        self.chunk = chunk
        self.model = self.p.model

    def plan(self, beats_t, visuals=""):
        chapters = []
        print("  AI director using:", self.p.describe(), flush=True)
        for i in range(0, len(beats_t), self.chunk):
            part = beats_t[i:i + self.chunk]
            payload = {"visual_script": visuals[:8000], "beats": [{"n": bt.n, "seconds": round(bt.dur, 1), "text": bt.text} for bt in part]}
            plan = None
            for attempt in range(2):
                try:
                    raw = self.p._complete(system_prompt(), json.dumps(payload))
                    plan = extract_json(raw)
                    if plan:
                        break
                except Exception as e:  # noqa
                    print(f"  director attempt {attempt + 1} failed: {e}")
                    if type(e).__name__ == "GatewayBlocked":
                        break
            if not plan:
                print("  director fell back to the basic director for this chapter")
                plan = HeuristicDirector().plan_chapter(part)
            chapters.append((plan, part))
        return chapters


def extract_json(raw):
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    i, j = raw.find("{"), raw.rfind("}")
    if i < 0 or j <= i:
        return None
    try:
        d = json.loads(raw[i:j + 1])
    except json.JSONDecodeError:
        return None
    return d if isinstance(d, dict) and isinstance(d.get("beats"), list) else None


ICON_WORDS = [(("money", "cash", "dollar", "price", "cost", "paid", "fine", "$"), "dollar"), (("bank", "loan", "debt"), "bank"), (("phone", "call"), "phone"),
              (("secret", "hidden", "private", "lock"), "lock"), (("danger", "risk", "warning", "crisis", "crash"), "warning"), (("idea", "invent", "discover"), "bulb"),
              (("world", "global", "country", "countries"), "globe"), (("watch", "see", "spy", "noticed"), "eye"), (("time", "year", "years", "history"), "clock"),
              (("grow", "rise", "increase", "profit", "boom"), "up"), (("fall", "drop", "decline", "loss", "lost"), "down"), (("fire", "burn"), "fire"),
              (("code", "software", "app", "program"), "code"), (("data", "database", "server"), "database"), (("win", "won", "best", "top"), "star")]


class HeuristicDirector:
    """No-key fallback: one icon and one chip per beat. Works, but it is basic. The AI director is the real thing."""

    def plan_chapter(self, bts):
        cast, beats = [], []
        for bt in bts:
            low = " " + bt.text.lower() + " "
            icon = next((ic for keys, ic in ICON_WORDS if any(k in low for k in keys)), "star")
            cid = f"i{bt.n}"
            cast.append({"id": cid, "kind": "icon", "x": 0.5, "y": 0.52, "s": 1.9, "props": {"name": icon, "color": "blue"}})
            nums = re.findall(r"[$]?\d[\d,\.]*[%]?", bt.text)
            words = [w for w in re.findall(r"[A-Za-z']+", bt.text) if len(w) > 5]
            acts = [{"do": "enter", "who": cid, "from": "pop", "at": "start", "dur": 0.5}]
            label = nums[0] if nums else (words[0] if words else "")
            if label:
                acts.append({"do": "chip", "text": label.upper(), "color": "orange", "x": 0.5, "y": 0.3, "at": 0.6})
            acts.append({"do": "exit", "who": cid, "to": "fade", "at": max(0.5, bt.dur - 0.4), "dur": 0.3})
            beats.append({"n": bt.n, "actions": acts})
        return {"cast": cast, "beats": beats}

    def plan(self, beats_t, visuals=""):
        return [(self.plan_chapter(beats_t), beats_t)]


# ------------------------------------------------------------------------------------------------ paste-in mode (any chat AI)
def external_prompt(beats, visuals=""):
    """A complete prompt to paste into ChatGPT / Claude / Gemini. Its reply goes back into the engine as the plan."""
    payload = {"beats": [{"n": b["id"], "seconds": round(max(2.5, len(b["text"].split()) / 2.7 + 0.5), 1), "text": b["text"]} for b in beats]}
    vs = (visuals or "").strip()
    return (system_prompt() +
            "\n\nNARRATION. Direct every beat below; use the beat numbers as the \"n\" values. Seconds are approximate.\n" +
            json.dumps(payload, ensure_ascii=False, indent=1) +
            (f"\n\nVISUAL NOTES FROM THE CREATOR (follow them where they apply):\n{vs[:6000]}" if vs else "") +
            "\n\nREPLY WITH THE JSON OBJECT ONLY: no explanation, no markdown fences. Cover every beat. Keep cast to at most 18 things and let old things leave as the story moves on.")


def plans_from_text(raw):
    """Pasted reply (text, fenced or not) -> a list of plan dicts. Accepts one plan, a list of plans, or {"plans": [...]}."""
    if isinstance(raw, (dict, list)):
        data = raw
    else:
        txt = re.sub(r"^```(?:json)?|```$", "", str(raw).strip(), flags=re.M).strip()
        data = None
        for a, b in (("{", "}"), ("[", "]")):
            i, j = txt.find(a), txt.rfind(b)
            if 0 <= i < j:
                try:
                    data = json.loads(txt[i:j + 1])
                    break
                except json.JSONDecodeError:
                    continue
        if data is None:
            raise ValueError("no JSON found in the pasted reply")
    if isinstance(data, dict) and isinstance(data.get("plans"), list):
        data = data["plans"]
    plans = data if isinstance(data, list) else [data]
    plans = [p for p in plans if isinstance(p, dict) and isinstance(p.get("beats"), list)]
    if not plans:
        raise ValueError('the reply has no plan: it needs a "beats" list')
    return plans


def chapters_from_plans(plans, bts):
    if len(plans) == 1:
        return [(plans[0], bts)]
    out, used = [], set()
    for pl in plans:
        ns = set()
        for b in pl.get("beats", []):
            try:
                ns.add(int(b.get("n")))
            except (TypeError, ValueError):
                pass
        part = [bt for bt in bts if int(bt.n) in ns and int(bt.n) not in used]
        if part:
            out.append((pl, part))
            used |= {int(bt.n) for bt in part}
    rest = [bt for bt in bts if int(bt.n) not in used]
    if rest and out:
        out[-1] = (out[-1][0], sorted(out[-1][1] + rest, key=lambda x: x.t0))
    return out or [(plans[0], bts)]


def beats_from_plans(plans):
    """A 'project' carries its own narration: every plan beat has a "text". Returns [{"id": n, "text": ...}] sorted, or None if any text is missing."""
    seen, out = set(), []
    for pl in plans:
        for b in pl.get("beats", []):
            try:
                n = int(b.get("n"))
            except (TypeError, ValueError):
                return None
            t = str(b.get("text", "")).strip()
            if not t or n in seen:
                return None
            seen.add(n)
            out.append({"id": n, "text": t[:600]})
    return sorted(out, key=lambda x: x["id"]) or None
