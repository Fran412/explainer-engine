"""Scene planning: narration beats -> scene specs.

Two planners:
  * LLMPlanner       - asks Claude (Anthropic API) to design every scene from the prop catalog.
  * HeuristicPlanner - offline keyword fallback (no API key needed).
Every spec passes through validate(), so a bad LLM answer can never crash the renderer.
"""
import json, os, re
from .props import PROPS, PROP_DOC, MOOD_DOC, CHARACTERS, MOODS
from .scene import LAYOUTS, MOTIONS, LINKS, POSES, HERO_MOTIONS, CHARTS

SYSTEM = """You are the scene director for a dark-mode animated explainer channel.
Visual system: black background, white glowing line art, ONE orange accent, and a recurring faceless
orange hooded hero character. Each narration beat becomes one scene of 3-9 seconds.

Return ONLY a JSON array with one scene spec per beat, in order. Spec schema:
{
 "headline": "2-4 WORDS IN CAPS with ONE *KEY WORD* in asterisks",
 "layout": one of %(layouts)s,
 "objects": [{"prop": <prop name>, "label": "1-2 word caption or ''", "motion": one of %(motions)s, "mood": optional, character props only: one of %(moods)s}],
 "hero": null OR {"pose": one of %(poses)s, "motion": "bob" or "jump"},
 "link": one of %(links)s,
 "chart": null OR {"kind": one of %(charts)s, "value": number (pie only), "ratio": number (compare only)},
 "callout": null OR "a number or short stat from the beat, e.g. $115.8B",
 "text": optional; "none" hides ALL words in that scene (captions, headline, labels, callout); omit it normally
}
Layout object counts: center=1, split=2, row3=3, row4=4, flow=3 (a loop), hero_scene=2 (hero on the left),
versus=2 (two sides), chart=1 (optional extra object; uses "chart"), hero_center=3 (hero in the middle).
Props (use ONLY these names):
%(props)s
%(mooddoc)s
Hero poses: down/up/fwd/shrug/left_up/right_up are static; run = arriving or hurrying, point = showing or directing attention,
think = deciding or wondering, celebrate = a win (use with motion "jump"). Prefer characters (people props) over the generic
"person" whenever the beat names a role; use a crowd for groups.

The user message may include "visual_script": the director's visual storyboard for the WHOLE video, written separately from the
narration. Match each beat to the part of it that covers the same moment (by order and content) and design that beat's scene(s)
from it. It is never narrated.

Each beat may also carry storyboard direction: "scene" (section title), "visual" (what the director wants to see) and
"cues" (timed visual changes, seconds from the start of the beat). When cues exist (2 or more), return "shots": an array of
2-5 scene specs INSTEAD of the single-scene fields, one per cue, in order. Each shot has the same fields as a normal spec plus
"w": its weight (roughly the seconds until the next cue). Follow the visual direction as closely as the prop catalog allows;
you cannot draw brand logos, so use a prop with a short text label instead (for example node with label "n8n").

Rules:
- The scene must visually explain what the narrator says in that beat. Pick props by meaning, not at random.
- Never use the same layout + prop set as the previous scene. Vary layouts across the whole video.
- Use chart layouts only when the beat talks about numbers, growth, decline, or percentages.
- Use the hero when the beat is about "you", a person's feeling, or a decision (about 1 in 3 scenes).
- Use link "coins" when money flows between objects, "arrow" for cause/effect, "loop" with flow layout for cycles.
- Put real numbers from the beat into "callout" or the chart value. Never invent numbers.
- If the visual script or a beat's visual direction asks for no text, no words, no captions, no subtitles or a clean/textless
  shot for that part, set "text": "none" on that scene (or on that shot only). Never set it otherwise.
- Headline wording must come from the beat. No emojis. No punctuation except ? and $ and %%."""


def _prompt_system():
    return SYSTEM % {
        "layouts": list(LAYOUTS), "motions": MOTIONS, "poses": POSES, "links": LINKS, "charts": CHARTS,
        "props": "\n".join(f"- {k}: {v}" for k, v in PROP_DOC.items()), "moods": MOODS, "mooddoc": MOOD_DOC,
    }


def _headline_fix(h, text):
    h = re.sub(r"[^A-Za-z0-9\s\*\?\$%'\.,/-]", "", str(h or "")).upper().strip()
    if not h:
        h = " ".join(re.findall(r"[A-Za-z0-9$%']+", text)[:4]).upper()
    if "*" not in h:
        w = h.split()
        if w:
            i = max(range(len(w)), key=lambda k: len(w[k]))
            w[i] = f"*{w[i]}*"
            h = " ".join(w)
    if h.count("*") % 2:
        h = h.replace("*", "")
        w = h.split()
        w[-1] = f"*{w[-1]}*"
        h = " ".join(w)
    w = h.split()
    while len(" ".join(w)) > 30 and len(w) > 1:
        idx = [i for i, x in enumerate(w) if "*" not in x]
        if not idx:
            break
        w.pop(idx[-1])
    return " ".join(w)


def validate(spec, text=""):
    s = dict(spec) if isinstance(spec, dict) else {}
    if isinstance(s.get("shots"), list) and len(s["shots"]) >= 2:
        shots = []
        for sh in s["shots"][:6]:
            v = _validate_one(sh, text)
            try:
                v["w"] = max(0.5, min(12.0, float(sh.get("w", 1) or 1)))
            except (TypeError, ValueError, AttributeError):
                v["w"] = 1.0
            shots.append(v)
        out = {k: v for k, v in shots[0].items() if k != "w"}
        out["shots"] = shots
        return out
    return _validate_one(s, text)


def _validate_one(spec, text=""):
    s = dict(spec) if isinstance(spec, dict) else {}
    lay = s.get("layout") if s.get("layout") in LAYOUTS else "center"
    objs = []
    for o in (s.get("objects") or [])[:LAYOUTS[lay]]:
        if not isinstance(o, dict):
            continue
        p = o.get("prop") if o.get("prop") in PROPS else "question"
        m = o.get("motion") if o.get("motion") in MOTIONS else "float"
        ob = {"prop": p, "label": str(o.get("label", ""))[:16], "motion": m}
        if p in CHARACTERS and o.get("mood") in MOODS and o.get("mood") != "neutral":
            ob["mood"] = o["mood"]
        objs.append(ob)
    if not objs and lay != "chart":
        objs = [{"prop": "lightbulb", "label": "", "motion": "float"}]
        lay = "center"
    h = s.get("hero")
    if isinstance(h, str):
        h = {"pose": h}
    if isinstance(h, dict):
        h = {"pose": h.get("pose") if h.get("pose") in POSES else "down", "motion": h.get("motion") if h.get("motion") in HERO_MOTIONS else "bob"}
    else:
        h = None
    ch = s.get("chart") if isinstance(s.get("chart"), dict) else None
    if lay == "chart":
        ch = ch or {"kind": "bars_up"}
        if ch.get("kind") not in CHARTS:
            ch["kind"] = "bars_up"
    out = {"headline": _headline_fix(s.get("headline"), text), "layout": lay, "objects": objs, "hero": h,
           "link": s.get("link") if s.get("link") in LINKS else "none", "chart": ch,
           "callout": (str(s["callout"])[:14] if s.get("callout") else None)}
    if str(s.get("text", "")).strip().lower() in ("none", "off", "hide", "hidden", "no", "false") or s.get("text") is False:
        out["text"] = "none"
    return out


NOTEXT_RE = re.compile(r"\b(?:no|without|hide|hidden|zero)\s+(?:any\s+)?(?:on[- ]screen\s+)?(?:captions?|text|words|subtitles|titles|headlines?)\b"
                       r"|\b(?:text|caption|subtitle)[- ]?(?:less|free)\b|\bclean (?:shot|visual|frame)\b", re.I)
NOTEXT_ALL_RE = re.compile(r"(?im)^\s*(?:no\s+(?:on[- ]screen\s+)?(?:captions?|text|words|subtitles)\s+(?:anywhere|everywhere|at all|in the (?:whole|entire) video|in any scene)"
                           r"|(?:captions?|text|words|subtitles)\s*[:=]\s*(?:off|none|no))\s*[.!]?\s*$")


def no_text_phrase(beat):
    """The words in a beat's visual notes that ask for no text ('' if none)."""
    bits = [beat.get("visual") or ""] + [c.get("text", "") for c in (beat.get("cues") or []) if isinstance(c, dict)]
    m = NOTEXT_RE.search(" | ".join(bits))
    return m.group(0) if m else ""


def wants_no_text(beat):
    """True when a beat's own visual direction (or one of its cues) asks for no words on screen."""
    bits = [beat.get("visual") or ""] + [c.get("text", "") for c in (beat.get("cues") or []) if isinstance(c, dict)]
    return bool(NOTEXT_RE.search(" | ".join(bits)))


def visuals_ask_no_text_everywhere(visuals):
    """True when the visual script has a line on its own such as "NO CAPTIONS" or "Captions: off"."""
    return bool(visuals and NOTEXT_ALL_RE.search(visuals))


def extract_specs(raw, n):
    """Pull a list of n scene specs out of a model reply. Tolerates code fences, chatter around the JSON,
    an object wrapper such as {"scenes": [...]}, and extra trailing items. Returns (list or None, reason)."""
    raw = (raw or "").strip()
    if not raw:
        return None, "empty reply"
    cands = []
    m = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S)
    if m:
        cands.append(m.group(1))
    cands.append(raw)
    dec = json.JSONDecoder()
    best = None
    for c in cands:
        found = []
        try:
            found.append(json.loads(c))
        except ValueError:
            for i, ch in enumerate(c):
                if ch in "[{":
                    try:
                        obj, _ = dec.raw_decode(c[i:])
                    except ValueError:
                        continue
                    found.append(obj)
        for obj in found:
            lst = obj if isinstance(obj, list) else next((v for v in obj.values() if isinstance(v, list)), None) if isinstance(obj, dict) else None
            if lst and all(isinstance(x, dict) for x in lst):
                if len(lst) == n:
                    return lst, ""
                if best is None or abs(len(lst) - n) < abs(len(best) - n):
                    best = lst
    if best is None:
        return None, "no JSON list of scenes found"
    if len(best) > n:
        return best[:n], ""
    return None, f"returned {len(best)} scenes for {n} beats"


# ------------------------------------------------------------------ LLM planner
def _clean_key(k):
    k = (k or "").strip().strip("\"'").strip()
    if k.lower().startswith("bearer "):
        k = k[7:].strip()
    return k


def _mask(k):
    return f"starts '{k[:6]}', {len(k)} characters" if k else "EMPTY"


class GatewayBlocked(RuntimeError):
    """The AI gateway answered with a web page (bot protection) instead of an API reply. Retrying will not help."""


class LLMPlanner:
    """Designs scenes with an LLM. Two protocols are supported:
      anthropic (default)  ANTHROPIC_API_KEY, optional ANTHROPIC_BASE_URL, PLANNER_MODEL (default claude-sonnet-5-5)
      openai-compatible    PLANNER_PROVIDER=openai, OPENAI_API_KEY, OPENAI_BASE_URL (e.g. https://agentrouter.org/v1),
                           PLANNER_MODEL (e.g. gpt-6.2-sol). Works with any /chat/completions gateway."""

    def __init__(self, model=None, api_key=None, chunk=12):
        prov = os.environ.get("PLANNER_PROVIDER", "").lower()
        if not prov:
            has_oa = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
            prov = "openai" if (has_oa and not os.environ.get("ANTHROPIC_API_KEY")) else "anthropic"
        self.provider = prov
        self.chunk = chunk
        self.fallback = HeuristicPlanner()
        if prov == "openai":
            self.base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
            or_key = os.environ.get("OPENROUTER_API_KEY") if "openrouter.ai" in self.base else None   # OPENROUTER_API_KEY wins for OpenRouter
            self.key = _clean_key(api_key or or_key or os.environ.get("OPENAI_API_KEY"))
            self.model = model or os.environ.get("PLANNER_MODEL", "gpt-6.2-sol")
            self.client = None
        else:
            import anthropic
            kw = {"api_key": api_key or os.environ.get("ANTHROPIC_API_KEY")}
            if os.environ.get("ANTHROPIC_BASE_URL"):
                kw["base_url"] = os.environ["ANTHROPIC_BASE_URL"]
            self.client = anthropic.Anthropic(**kw)
            self.model = model or os.environ.get("PLANNER_MODEL", "claude-sonnet-5-5")

    def describe(self):
        if self.provider == "openai":
            return f"OpenAI-style gateway {self.base}, model {self.model}, key {_mask(self.key)}"
        return f"Anthropic API, model {self.model}"

    def _complete(self, system, user):
        if self.provider == "openai":
            import requests
            body_in = {"model": self.model, "max_tokens": int(os.environ.get("PLANNER_MAX_TOKENS", "16000")), "stream": False,
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            hdrs = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
            if "openrouter.ai" in self.base:
                # Many OpenRouter models always "think" first and the thinking counts against max_tokens, which can leave an empty answer.
                body_in["reasoning"] = {"effort": os.environ.get("PLANNER_REASONING", "low")}
                hdrs["X-Title"] = "Explainer Engine"
            r = requests.post(self.base + "/chat/completions", timeout=240, headers=hdrs, json=body_in)
            ct, body = r.headers.get("content-type", "no content-type"), (r.text or "")
            if r.status_code == 401:
                raise RuntimeError(f"HTTP 401: the gateway rejected the key. The worker sent a key that {_mask(self.key)} to {self.base}. "
                                   f"Check OPENAI_API_KEY (and OPENAI_BASE_URL) on Render, and that the service restarted after you changed them. "
                                   f"Gateway said: {body[:160]!r}")
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code} ({ct}): {body[:300]!r}")
            try:
                data = r.json()
            except ValueError:
                low = body[:3000].lower()
                if low.lstrip().startswith(("<!doctype html", "<html")) or "aliyun_waf" in low or "captcha" in low:
                    raise GatewayBlocked(
                        f"{self.base} answered with a web page (bot protection) instead of an API reply, so it is blocking this server "
                        f"(HTTP {r.status_code}). This is not a prompt problem and retrying will not help. Use a different provider: set "
                        f"ANTHROPIC_API_KEY, or OPENAI_API_KEY with another OPENAI_BASE_URL, on the worker.")
                if body.lstrip().startswith("data:"):          # some gateways stream even when asked not to
                    out = []
                    for ln_ in body.splitlines():
                        if ln_.startswith("data:") and "[DONE]" not in ln_:
                            try:
                                d = json.loads(ln_[5:])
                                out.append(((d.get("choices") or [{}])[0].get("delta") or {}).get("content") or "")
                            except ValueError:
                                pass
                    if "".join(out).strip():
                        return "".join(out)
                raise RuntimeError(f"the reply was not JSON (HTTP {r.status_code}, {ct}, {len(body)} bytes). It began: {body[:300]!r}. "
                                   f"Check PLANNER_MODEL ({self.model}) and OPENAI_BASE_URL ({self.base}).")
            if not data.get("choices"):
                raise RuntimeError(f"no 'choices' in the reply: {str(data)[:300]}")
            return data["choices"][0]["message"]["content"] or ""
        r = self.client.messages.create(model=self.model, max_tokens=6000, system=system, messages=[{"role": "user", "content": user}])
        return "".join(c.text for c in r.content if getattr(c, "type", "") == "text")

    def plan(self, beats, visuals=""):
        specs, recent = [], []
        for i in range(0, len(beats), self.chunk):
            part = beats[i:i + self.chunk]
            payload = {"previous_scenes": recent[-3:], **({"visual_script": visuals[:12000]} if visuals.strip() else {}), "beats": [
                {"n": b["id"], "text": b["text"], **{k: b[k] for k in ("scene", "visual", "cues") if b.get(k)}} for b in part]}
            got = None
            for attempt in range(2):
                try:
                    raw = self._complete(_prompt_system(), json.dumps(payload))
                except Exception as e:  # noqa
                    print(f"  planner attempt {attempt + 1} failed: {e}")
                    continue
                arr, why = extract_specs(raw, len(part))
                if arr is not None:
                    got = arr
                    print(f"  planner ({self.model}) designed beats {part[0]['id']}-{part[-1]['id']}")
                    break
                print(f"  planner attempt {attempt + 1} unusable: {why}. Reply began: {raw[:140]!r}")
            if got is None:
                print("  falling back to heuristic planner for this chunk")
                got = self.fallback.plan(part)
            for b, sp in zip(part, got):
                v = validate(sp, b["text"])
                if wants_no_text(b):
                    v["text"] = "none"
                    for sh in v.get("shots") or []:
                        sh["text"] = "none"
                specs.append(v)
                recent.append({"layout": v["layout"], "props": [o["prop"] for o in v["objects"]]})
        return specs


# ------------------------------------------------------------------ heuristic planner
KW = [
    (("chip", "gpu", "processor", "semiconductor"), "chip"), (("data centre", "data center", "server", "infrastructure"), "datacentre"),
    (("billion", "million", "revenue", "profit", "cash", "money", "dollar", "$", "sales"), "moneybag"),
    (("sec ", "investigat", "audit", "scrutiny", "inquiry", "regulator"), "magnifier"), (("report", "filing", "accounting", "accounts", "statement"), "document"),
    (("news", "reuters", "headline", "press"), "newspaper"), (("country", "countries", "global", "world", "geograph"), "globe"),
    (("company", "companies", "business", "headquarters", "firm"), "building"), (("bank", "loan", "lender", "borrow", "debt"), "bank"),
    (("doctor", "physician", "medical", "patient", "hospital", "clinic"), "doctor"), (("nurse", "nursing", "caregiver"), "nurse"),
    (("developer", "programmer", "engineer", "coder"), "developer"), ((" ceo ", "executive", "boss", "manager", "founder", "banker", "businessman", "billionaire"), "businessperson"),
    (("customer", "shopper", "buyer", "client"), "customer"), (("child", " kid ", " kids ", "student"), "kid"),
    (("crowd", "people", "public", "audience", "population", "employees", "workers"), "crowd"), (("investor", "person"), "person"), (("grow", "boom", "launch", "surge", "rocket"), "rocket"),
    (("win", "record", "success", "champion", "best"), "trophy"), (("time", "year", "week", "day", "hour", "deadline"), "clock"),
    (("idea", "lesson", "insight", "realize", "understand"), "lightbulb"), (("risk", "danger", "crisis", "collapse", "crash"), "fire"),
    (("safe", "protect", "hedge", "secure"), "shield"), (("power", "electric", "energy"), "bolt"), (("cloud",), "cloud"),
    (("process", "system", "mechanism", "works"), "gear"), (("house", "home", "real estate", "property"), "house"),
    (("watch", "attention", "eyes", "scrutin"), "eye"), (("balance", "fair", "verdict", "guilty"), "scale"),
    (("email", "mail", "newsletter"), "email"), (("spreadsheet", "cells", "records", "sheet"), "spreadsheet"),
    (("workflow", "trigger", "node", "automation", "automate"), "node"), (("message", "chat", "chatbot", "support request"), "chat"),
    (("ai ", "agent", "model", "bot"), "robot"), (("calendar", "reminder", "schedule"), "calendar"), (("app ", "apps", "window", "editor", "code", "developer", "javascript", "python", "api"), "laptop"),
    (("server", "self-hosted", "hosted"), "datacentre"), (("checkmark", "approved", "success", "done"), "check"), (("error", "mistake", "wrong", "fail"), "cross"),
    (("price", "cost", "cheap", "expensive"), "tag"), (("phone", "message", "notification"), "phone"), (("no ", "not ", "never", "without"), "cross"),
]

KW += [
    ((" car ", " cars ", "vehicle", "drive ", "driving"), "car"), ((" chair", "seat "), "chair"), ((" table", "dining"), "table"), ((" desk", "workstation"), "desk"),
    ((" sofa", " couch", "living room"), "sofa"), ((" bed ", "sleep", "bedroom"), "bed"), ((" lamp", "lighting"), "lamp"), ((" door", "entrance", "exit "), "door"),
    ((" window", "outside"), "window"), ((" key ", " keys ", "unlock", "access"), "key"), ((" box ", "package", "parcel", "deliver", "shipment"), "box"),
    ((" bag ", "shopping", "purchase", "retail"), "shoppingbag"), ((" cart", "checkout", "e-commerce", "online store"), "cart"),
    (("credit card", "debit card", "cashless", " card "), "card"), ((" wallet", "spending"), "wallet"), ((" truck", "lorry", "logistics", "freight"), "truck"),
    ((" bus ", " buses ", "commute", "public transport"), "bus"), ((" plane", "flight", "airline", "airport", "aviation"), "plane"), ((" ship ", " ships ", "shipping", "cargo", "seaport"), "ship"),
    ((" bike", "bicycle", "cycling"), "bicycle"), ((" train ", " trains ", "railway", "railroad"), "train"), ((" camera", "photo", "filming"), "camera"),
    ((" tv ", "television", "broadcast"), "tv"), (("headphone", "music", "listen", "audio"), "headphones"), (("microphone", "podcast", "interview", "speech"), "microphone"),
    ((" book", "textbook", "reading", "study", "studies"), "book"), ((" pen ", "writing", "signature", "exam"), "pen"), ((" bottle", "water ", "drink"), "bottle"),
    ((" coffee", " tea ", " cup "), "cup"), ((" tree", "forest", "nature", "environment"), "tree"), ((" sun ", "sunny", "sunshine", "morning"), "sun"),
    ((" moon", "night", "overnight"), "moon"), ((" star ", " stars ", "rating", "favourite", "favorite"), "star"), ((" flag", "nation", "milestone"), "flag"),
    (("location", "address", " map ", "where "), "pin"), (("wifi", "wi-fi", "internet", "online", "network"), "wifi"), (("battery", "charge ", "charging"), "battery"),
    (("pill", "medicine", "medication", "drug", "tablet", "dose"), "pill"), (("syringe", "injection", "vaccine", "needle"), "syringe"),
    (("stethoscope", "check-up", "checkup", "examination"), "stethoscope"), (("ambulance", "emergency", "rescue", "accident"), "ambulance"),
    (("hospital bed", " ward ", "admitted", "bedside"), "hospitalbed"), (("first aid", "first-aid"), "firstaid"),
]
STOP = set("the a an and or but of to in on at for with from by is are was were be been it its this that these those you your we our they their he she i as so if then than when what which who how why not no do does did have has had will would can could should may might just very also".split())


class HeuristicPlanner:
    CYCLE = ["hero_scene", "split", "row3", "center", "flow", "versus", "hero_center"]

    def plan(self, beats, offset_specs=None):
        st = {"last": None, "k": 0}
        out = []
        for b in beats:
            cues = b.get("cues") or []
            if len(cues) >= 2:   # storyboard cues -> one shot per cue
                total = max((b.get("end", 0) - b.get("start", 0)) if b.get("end") else 0, cues[-1]["t"] + 3)
                shots = []
                for i, c in enumerate(cues):
                    nxt = cues[i + 1]["t"] if i + 1 < len(cues) else total
                    sh = self._scene(c["text"], st)
                    if NOTEXT_RE.search(c["text"]):
                        sh["text"] = "none"
                    sh["w"] = max(1.0, nxt - c["t"])
                    shots.append(sh)
                spec = dict(shots[0])
                spec["shots"] = shots
                out.append(spec)
            else:
                sp = self._scene(b["text"] + (" " + b["visual"] if b.get("visual") else ""), st)
                if wants_no_text(b):
                    sp["text"] = "none"
                out.append(sp)
        return out

    def _scene(self, text, st):
        last, k = st["last"], st["k"]
        low = " " + text.lower() + " "
        props = []
        for keys, p in KW:
            if any(w in low for w in keys) and p not in props:
                props.append(p)
        if "?" in text and "question" not in props:
            props.insert(0, "question")
        nums = re.findall(r"\$?\d[\d,\.]*\s?(?:billion|million|%|B|M)?", text)
        callout = nums[0].strip() if nums else None
        if callout:
            callout = re.sub(r"\s*billion", "B", callout)
            callout = re.sub(r"\s*million", "M", callout)
        if callout and len(callout) < 2:
            callout = None
        lay = None
        chart = None
        if callout and re.search(r"grew|double|rise|rose|growth|increase|up|record|surge", low):
            lay, chart = "chart", {"kind": "bars_up"}
        elif callout and re.search(r"fell|drop|decline|down|collapse|lose|loss", low):
            lay, chart = "chart", {"kind": "bars_down"}
        elif callout and "%" in text:
            lay, chart = "chart", {"kind": "pie", "value": float(re.search(r"(\d+(?:\.\d+)?)\s?%", text).group(1))}
        elif len(props) >= 3:
            lay = "row3"
        elif len(props) == 2:
            lay = "flow" if re.search(r"loop|cycle|ecosystem|each other|circular", low) else "split"
        if lay is None or lay == last:
            lay = self.CYCLE[k % len(self.CYCLE)]
            k += 1
            if lay == last:
                lay = self.CYCLE[k % len(self.CYCLE)]
                k += 1
        need = LAYOUTS[lay]
        fill = ["lightbulb", "gear", "globe", "eye"]
        while len(props) < need:
            props.append(fill[len(props) % len(fill)])
        objs = [{"prop": p, "label": "", "motion": MOTIONS[(i + k) % 4 + 1]} for i, p in enumerate(props[:need])]
        hero = None
        if lay in ("hero_scene", "hero_center") or re.search(r"\byou\b|\byour\b|\bi\b", low):
            pose = "up" if re.search(r"win|grow|record|strong|success|rocket", low) else ("shrug" if "?" in text else "fwd")
            hero = {"pose": pose, "motion": "jump" if pose == "up" else "bob"}
            if lay not in ("hero_scene", "hero_center", "chart", "center"):
                hero = None
        link = "coins" if re.search(r"money|fund|financ|invest|pay|loan|borrow|\$", low) and need > 1 else ("arrow" if need > 1 else "none")
        if lay == "flow" and link == "arrow":
            link = "loop"
        words = [w for w in re.findall(r"\$?\d[\d,\.]*[%BM]?|[A-Za-z0-9']+", text) if w.lower() not in STOP]
        head = " ".join(words[:4]) if words else text[:24]
        st["last"], st["k"] = lay, k
        return validate({"headline": head, "layout": lay, "objects": objs, "hero": hero, "link": link,
                         "chart": chart, "callout": callout}, text)
