"""Parse a narration script into beats. Supports plain prose or '(m:ss) text' timestamped lines."""
import re

TS = re.compile(r"^\(?\s*(\d{1,2}):(\d{2})(?:\s*[-–]\s*(\d{1,2}):(\d{2}))?\s*\)?\s*(.*)$")


def _clean(line):
    line = line.strip()
    line = re.sub(r"^#+\s*", "", line)
    line = line.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return line.replace("\u2014", ", ").replace("\u2013", "-")


RANGE = re.compile(r"^\*{0,2}\(?\s*(\d{1,2}):(\d{2})\s*[-\u2013\u2014]\s*(\d{1,2}):(\d{2})\s*\)?\*{0,2}$")
VO_LABEL = re.compile(r"^\*{0,2}\s*VOICE[\s-]?OVER\s*:?\s*\*{0,2}\s*:?$", re.I)
VIS_LABEL = re.compile(r"^\*{0,2}\s*VISUALS?\s*:?\s*\*{0,2}\s*:?$", re.I)
CUE = re.compile(r"^[-*\u2022]?\s*\(?(\d{1,2}):(\d{2})\)?\s*[-:]?\s*(.+)$")
STOP = re.compile(r"^#{1,4}\s*(PRODUCTION|NOTES|CREDITS|APPENDIX)", re.I)


def _md(s):
    s = s.replace("**", "").replace("__", "").strip()
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s)


def is_storyboard(text):
    return any(VO_LABEL.match(l.strip()) for l in text.splitlines())


def parse_storyboard(text):
    """Scripts with '**(0:00-0:07)**', 'VOICEOVER:' and 'VISUAL:' blocks. Only the voiceover is narrated;
    the visual notes (and their timed cues) are kept as direction for the scene planner."""
    raw, scene, cur, mode = [], "", None, None
    for ln in text.splitlines():
        l = ln.strip()
        if not l:
            continue
        if STOP.match(l):
            break
        if re.fullmatch(r"[-=*_ ]{3,}", l):
            continue
        m = re.match(r"^#{1,4}\s*(.+)$", l)
        if m:
            scene = re.sub(r"^SCENE\s*\d+\s*[-:\u2013\u2014]\s*", "", _md(m.group(1)), flags=re.I)
            mode = None
            continue
        m = RANGE.match(l)
        if m:
            cur = {"start": int(m.group(1)) * 60 + int(m.group(2)), "end": int(m.group(3)) * 60 + int(m.group(4)),
                   "scene": scene, "vo": [], "vis": []}
            raw.append(cur)
            mode = None
            continue
        if VO_LABEL.match(l):
            if cur is None or cur["vo"]:
                cur = {"start": None, "end": None, "scene": scene, "vo": [], "vis": []}
                raw.append(cur)
            mode = "vo"
            continue
        if VIS_LABEL.match(l):
            mode = "vis"
            continue
        if cur is None:
            continue
        if mode == "vo":
            cur["vo"].append(_md(l))
        elif mode == "vis":
            cur["vis"].append(l)
    beats = []
    for c in raw:
        narr = " ".join(c["vo"]).strip()
        if not narr:
            continue
        cues, notes = [], []
        for v in c["vis"]:
            m = CUE.match(v)
            if m:
                t_abs = int(m.group(1)) * 60 + int(m.group(2))
                cues.append({"t": max(0, t_abs - (c["start"] or 0)), "text": _md(m.group(3))})
            else:
                notes.append(_md(re.sub(r"^[-*\u2022]\s*", "", v)))
        b = {"text": narr, "scene": c["scene"], "visual": " | ".join(notes + [x["text"] for x in cues])}
        if c["start"] is not None:
            b["start"], b["end"] = c["start"], c["end"]
        if cues:
            b["cues"] = cues
        if notes:
            b["notes"] = notes
        beats.append(b)
    for i, b in enumerate(beats):
        b["id"] = i + 1
    return beats


def parse(text, max_words=34, min_words=9):
    if is_storyboard(text):
        return parse_storyboard(text)
    lines = [_clean(l) for l in text.splitlines() if l.strip()]
    stamped = sum(1 for l in lines if TS.match(l)) >= max(2, len(lines) // 3)
    beats = []
    if stamped:
        for l in lines:
            m = TS.match(l)
            if not m or not m.group(5).strip():
                continue  # headings, titles, '---'
            start = int(m.group(1)) * 60 + int(m.group(2))
            beats.append({"text": m.group(5).strip(), "start": start})
    else:
        sents = []
        for l in lines:
            if re.fullmatch(r"[-=*_ ]{3,}", l):
                continue
            if len(l.split()) < 5 and not re.search(r"[.!?]$", l):
                continue  # looks like a heading
            sents += [s.strip() for s in re.split(r"(?<=[.!?])\s+", l) if s.strip()]
        cur = ""
        for s in sents:
            if cur and len((cur + " " + s).split()) > max_words:
                beats.append({"text": cur})
                cur = s
            else:
                cur = (cur + " " + s).strip()
            if len(cur.split()) >= min_words and re.search(r"[.!?]$", cur):
                beats.append({"text": cur})
                cur = ""
        if cur:
            beats.append({"text": cur})
    for i, b in enumerate(beats):
        b["id"] = i + 1
    return beats
