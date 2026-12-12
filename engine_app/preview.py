"""Preview a stage project without voice, API keys or the worker.

  python preview.py project.json --out preview            contact sheets (preview/sheet_1.png ...) + a report
  python preview.py project.json --out preview --zoom 12.5,31   full-size frames at those seconds
  python preview.py project.json --out preview --video          also a small silent MP4

A project is the director's JSON: {"cast": [...], "beats": [{"n": 1, "text": "narration", "hl": [...], "actions": [...]}]}.
Look at the sheets, fix what is wrong in the JSON, run again. That loop is what makes the result good.
"""
import argparse
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import director as D, stage  # noqa: E402


def durations(beats, wps=2.7):
    return [max(2.5, len(b["text"].split()) / wps + 0.5) for b in beats]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--out", default="preview")
    ap.add_argument("--every", type=float, default=0, help="seconds between sheet frames (default: auto, about 3 per scene)")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--per-sheet", type=int, default=16)
    ap.add_argument("--zoom", default="", help="comma separated seconds: save these frames full size")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--wps", type=float, default=2.7, help="speaking speed in words per second (used for timing; the real voice sets the real timing)")
    ap.add_argument("--no-text", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    plans = D.plans_from_text(open(a.project, encoding="utf-8").read())
    beats = D.beats_from_plans(plans)
    if not beats:
        sys.exit("Every beat needs a unique integer \"n\" and a \"text\" (the narration for that beat).")
    durs = durations(beats, a.wps)
    bts = D.beats_with_times(beats, durs)
    chapters = D.chapters_from_plans(plans, bts)
    spec, warns = D.compile_plans(chapters, bts, no_text=a.no_text)

    print(f"{len(beats)} scenes, {spec['duration']:.1f}s, {len(spec['actors'])} actors, {len(spec['captions'])} caption chunks")
    used = set()
    for pl in plans:
        for b in pl.get("beats", []):
            for ac in b.get("actions", []):
                if ac.get("who"):
                    used.add(ac["who"])
    unused = [x["id"] for pl in plans for x in pl.get("cast", []) if x["id"] not in used and x.get("kind") not in ("halo",)]
    quiet = [b["n"] for pl in plans for b in pl.get("beats", []) if not b.get("actions")]
    if warns:
        print("\nNotes from the compiler (each one is something to check):")
        for w in warns:
            print("  -", w)
    if unused:
        print("\nCast members that no action uses (remove them or use them):", ", ".join(unused))
    if quiet:
        print("\nScenes with no actions at all (fine for a short pause, otherwise give them something):", quiet)
    print("\nScene timing (seconds):")
    for bt in bts:
        print(f"  {bt.n:>3}  {bt.t0:6.1f} - {bt.t0 + bt.dur:6.1f}  {bt.text[:70]}")

    from PIL import Image, ImageDraw
    from engine.render import png_size
    tw_, th_ = 480, 270
    step = a.every or max(1.2, spec["duration"] / max(8, len(beats) * 3))
    times, t = [], 0.4
    while t < spec["duration"]:
        times.append(round(t, 2))
        t += step
    sheets = [times[i:i + a.per_sheet] for i in range(0, len(times), a.per_sheet)]
    for si, chunk in enumerate(sheets, 1):
        rows = (len(chunk) + a.cols - 1) // a.cols
        sheet = Image.new("RGB", (a.cols * tw_, rows * th_), (0, 0, 0))
        dr = ImageDraw.Draw(sheet)
        for i, tt in enumerate(chunk):
            im = Image.open(io.BytesIO(png_size(stage.frame_svg(spec, tt), tw_, th_))).convert("RGB")
            x, y = (i % a.cols) * tw_, (i // a.cols) * th_
            sheet.paste(im, (x, y))
            dr.rectangle([x + 3, y + th_ - 18, x + 58, y + th_ - 3], fill=(0, 0, 0))
            dr.text((x + 6, y + th_ - 16), f"{tt:5.1f}s", fill=(255, 255, 255))
        p = os.path.join(a.out, f"sheet_{si}.png")
        sheet.save(p)
        print("wrote", p, f"({chunk[0]}s to {chunk[-1]}s)")
    if a.zoom:
        for z in [float(x) for x in a.zoom.split(",") if x.strip()]:
            p = os.path.join(a.out, f"frame_{z:g}s.png")
            open(p, "wb").write(png_size(stage.frame_svg(spec, z), 1024, 576))
            print("wrote", p)
    json.dump(spec, open(os.path.join(a.out, "compiled_scene.json"), "w"))
    if a.video:
        stage.OUT_W, stage.OUT_H = 640, 360
        p = stage.render(spec, os.path.join(a.out, "preview.mp4"), fps=10, workers=max(1, min(4, os.cpu_count() or 1)), quiet=True)
        print("wrote", p)


if __name__ == "__main__":
    main()
