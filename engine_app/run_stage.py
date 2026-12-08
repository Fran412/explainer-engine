"""Render a stage demo: python run_stage.py aston --out out/ [--fps 30]"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import stage, stage_demo

ap = argparse.ArgumentParser()
ap.add_argument("demo", choices=["aston", "catalog"])
ap.add_argument("--out", default="out_stage")
ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
t0 = time.time()
if a.demo == "catalog":
    from engine import stage_catalog
    for n in stage_catalog.SHEETS:
        p = os.path.join(a.out, f"catalog_{n}.png")
        open(p, "wb").write(stage_catalog.sheet_png(n))
        print("wrote", p)
    raise SystemExit(0)
spec = getattr(stage_demo, a.demo)()
p = stage.render(spec, os.path.join(a.out, f"{a.demo}.mp4"), a.fps)
print("DONE", p, f"{time.time() - t0:.0f}s")
