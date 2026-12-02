"""Build a copy-paste prompt for any chat AI so it returns specs.json for a script.
The beats are the engine's own numbered beats, so the answer lines up exactly."""
import json
from .planner import _prompt_system


def build_prompt(beats, visuals=""):
    items = [{"n": b["id"], "text": b["text"], **{k: b[k] for k in ("scene", "visual", "cues") if b.get(k)}} for b in beats]
    return (
        _prompt_system()
        + f"\n\nOUTPUT FORMAT (very important): reply with ONLY a JSON array. No commentary, no code fences, no text before or after.\n"
        f"It must contain exactly {len(items)} items, one per beat below, in the same order. A beat that uses \"shots\" is still ONE item.\n"
        "Use only the layout names, prop names, motions, poses and links listed above.\n\n"
        + ("VISUAL SCRIPT (the director's storyboard for the whole video; match it to the beats by order and content; never narrated):\n"
           + visuals.strip()[:12000] + "\n\n" if visuals.strip() else "")
        + "BEATS (JSON):\n" + json.dumps(items, indent=1, ensure_ascii=False) + "\n"
    )
