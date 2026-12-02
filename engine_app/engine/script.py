"""Parse a narration script into beats. Supports plain prose or '(m:ss) text' timestamped lines."""
import re

TS = re.compile(r"^\(?\s*(\d{1,2}):(\d{2})(?:\s*[-–]\s*(\d{1,2}):(\d{2}))?\s*\)?\s*(.*)$")


def _clean(line):
    line = line.strip()
    line = re.sub(r"^#+\s*", "", line)
    line = line.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return line.replace("\u2014", ", ").replace("\u2013", "-")


RANGE_ANY = re.compile(r"[\(\[]?\s*(\d{1,2}):(\d{2})\s*(?:-|\u2013|\u2014|to)\s*(\d{1,2}):(\d{2})\s*[\)\]]?", re.I)
VO_LINE = re.compile(r"^(?:voice[\s-]?over|narration|narrator|vo)\s*(?:\([^)]*\))?\s*[:\uff1a]\s*(.*)$", re.I)
VIS_LINE = re.compile(r"^(?:visuals?|visual notes?|on[\s-]?screen(?: visuals?)?|b-?roll|animation|scene description|shot)\s*[:\uff1a]\s*(.*)$", re.I)
OTHER_LINE = re.compile(r"^(?:music|sfx|sound(?: effects?)?|audio|notes?|on[\s-]?screen text|text on screen|transition|camera|duration|timing|time)\s*[:\uff1a]", re.I)
SCENE_LINE = re.compile(r"^(?:scene|shot|part|section|segment|chapter)\s*\d+\b", re.I)
CUE = re.compile(r"^[-*\u2022]?\s*\(?(\d{1,2}):(\d{2})\)?\s*[-:]?\s*(.+)$")
STOP = re.compile(r"^#{1,4}\s*(PRODUCTION|NOTES|CREDITS|APPENDIX)", re.I)
LABEL_ONLY = re.compile(r"^(?:scene|shot|part|section|segment|chapter)\s*\d+\b[^.!?]{0,50}$", re.I)


def _md(s):
    s = s.replace("**", "").replace("__", "").strip()
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s)


def _plain(l):
    """Line without leading markdown (#, >, bullets, bold markers)."""
    return _md(re.sub(r"^[\s#>*_\-\u2022]+", "", l))


def _unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] in "\"'" and s[-1] == s[0]:
        s = s[1:-1].strip()
    return s


def is_storyboard(text):
    return any(VO_LINE.match(_plain(l)) for l in text.splitlines() if l.strip())


def is_headed(text):
    """Headers like '(0:00-0:07) Scene 1' (label only) followed by plain narration lines, with no VOICEOVER label."""
    n = 0
    for l in text.splitlines():
        p = _plain(l)
        r = RANGE_ANY.search(p) if p else None
        if r:
            rest = re.sub(r"^(?:scene|shot|part|section|segment|chapter)\s*\d+\s*[-:\u2013\u2014]?\s*", "", RANGE_ANY.sub("", p), flags=re.I).strip(" -:\u2013\u2014()[]")
            if len(rest.split()) <= 6 and not re.search(r"[.!?]$", rest):
                n += 1
    return n >= 2


def parse_storyboard(text, default_mode=None):
    """Scripts that mark the narration with 'VOICEOVER:' (alone on a line, or inline: 'Voiceover: "..."'),
    with optional time ranges ('(0:00-0:07)', '[0:00-0:07]'), scene headings and 'VISUAL:' notes.
    Only the voiceover is narrated; visual notes and timed cues steer the scene planner."""
    raw, scene, cur, mode = [], "", None, None

    def new_beat(start=None, end=None):
        nonlocal cur
        cur = {"start": start, "end": end, "scene": scene, "vo": [], "vis": []}
        raw.append(cur)

    for ln in text.splitlines():
        l = ln.strip()
        if not l:
            continue
        if STOP.match(l):
            break
        if re.fullmatch(r"[-=*_ ]{3,}", l):
            continue
        p = _plain(l)
        if not p:
            continue
        m = VO_LINE.match(p)
        if m:
            if cur is None or cur["vo"]:
                new_beat()
            mode = "vo"
            if m.group(1).strip():
                cur["vo"].append(_unquote(m.group(1)))
            continue
        m = VIS_LINE.match(p)
        if m:
            if cur is None:
                new_beat()
            mode = "vis"
            if m.group(1).strip():
                cur["vis"].append(m.group(1).strip())
            continue
        if OTHER_LINE.match(p):
            mode = None
            continue
        r = RANGE_ANY.search(p)
        is_heading = bool(re.match(r"^#{1,4}\s", l)) or bool(SCENE_LINE.match(p))
        if r and (is_heading or len(p) - len(r.group(0)) < 60):
            title = re.sub(r"^(?:scene|shot|part|section|segment|chapter)\s*\d+\s*[-:\u2013\u2014]?\s*", "", RANGE_ANY.sub("", p), flags=re.I).strip(" -:\u2013\u2014()[]")
            if title:
                scene = title
            new_beat(int(r.group(1)) * 60 + int(r.group(2)), int(r.group(3)) * 60 + int(r.group(4)))
            mode = default_mode
            continue
        if is_heading:
            scene = re.sub(r"^(?:scene|shot|part|section|segment|chapter)\s*\d+\s*[-:\u2013\u2014]?\s*", "", p, flags=re.I).strip()
            cur = None
            mode = None
            if default_mode:
                new_beat()
                mode = default_mode
            continue
        if cur is None:
            continue
        if mode == "vo":
            cur["vo"].append(_unquote(p))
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


def check_beats(beats):
    """Returns an error message if the parsed 'narration' looks like labels instead of speech, else None."""
    if not beats:
        return "No narration found in the script. Put the spoken text after 'VOICEOVER:' or write timed lines like '(0:12) text'."
    words = sorted(len(b["text"].split()) for b in beats)
    med = words[len(words) // 2]
    labels = sum(1 for b in beats if LABEL_ONLY.match(b["text"]))
    if med < 5 or labels >= max(2, len(beats) // 2):
        ex = "; ".join(repr(b["text"][:40]) for b in beats[:3])
        return ("The script's narration looks like labels, not speech (for example " + ex + "). "
                "Put the spoken text after 'VOICEOVER:' (same line or next line) and keep headings like 'Scene 1' separate.")
    return None


def parse(text, max_words=34, min_words=9):
    if is_storyboard(text):
        return parse_storyboard(text)
    if is_headed(text):
        return parse_storyboard(text, "vo")
    lines = [_clean(l) for l in text.splitlines() if l.strip()]
    stamped = sum(1 for l in lines if TS.match(l)) >= max(2, len(lines) // 3)
    beats = []
    if stamped:
        for l in lines:
            m = TS.match(l)
            if not m or not m.group(5).strip() or LABEL_ONLY.match(m.group(5).strip()):
                continue  # headings, titles, '---', 'Scene 1' labels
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
