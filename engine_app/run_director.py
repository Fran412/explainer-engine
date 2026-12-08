"""python run_director.py demo --out OUT           compile + render the hand-written Aston plan
   python run_director.py script.txt --out OUT [--mode llm|basic] [--plan plan.json] [--workers 4] [--no-text]"""
import argparse, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import director as D, stage, stage_demo

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("--out", default="out_director")
ap.add_argument("--mode", default="")
ap.add_argument("--plan", help="use this plan.json instead of asking the AI")
ap.add_argument("--visuals", default="")
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--workers", type=int, default=1)
ap.add_argument("--no-text", action="store_true")
ap.add_argument("--limit", type=float, default=0, help="only render the first N seconds")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
t0 = time.time()
if a.src in ("demo", "demo_tool"):
    import importlib
    DD = importlib.import_module("engine.director_demo" + ("_tool" if a.src == "demo_tool" else ""))
    beats = [{"id": n, "text": t} for n, t in DD.BEATS]
else:
    raw = open(a.src, encoding="utf-8").read()
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n", raw) if p.strip()]
    beats = [{"id": i + 1, "text": p} for i, p in enumerate(paras)]
durs = [max(2.5, len(b["text"].split()) / 2.7 + 0.5) for b in beats]
bts = D.beats_with_times(beats, durs)
if a.src in ("demo", "demo_tool"):
    chapters = [(DD.plan(), bts)]
elif a.plan:
    chapters = [(json.load(open(a.plan)), bts)]
else:
    mode = a.mode or ("llm" if (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY")) else "basic")
    print(f"Directing ({mode})...")
    visuals = open(a.visuals, encoding="utf-8").read() if a.visuals else ""
    chapters = (D.LLMDirector() if mode == "llm" else D.HeuristicDirector()).plan(bts, visuals)
json.dump([c[0] for c in chapters], open(os.path.join(a.out, "plan.json"), "w"), indent=1)
spec, warns = D.compile_plans(chapters, bts, no_text=a.no_text)
for w in warns:
    print("  note:", w)
if a.limit:
    spec["duration"] = min(spec["duration"], a.limit)
json.dump(spec, open(os.path.join(a.out, "stage_spec.json"), "w"))
print(f"{len(spec['actors'])} actors, {len(spec['captions'])} caption chunks, {spec['duration']:.1f}s")
p = stage.render(spec, os.path.join(a.out, "video.mp4"), a.fps, workers=a.workers)
print("DONE", p, f"{time.time() - t0:.0f}s")
