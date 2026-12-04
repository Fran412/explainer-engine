"""Motion QA: how much does a video move, second by second? (reference TikTok-style videos score ~7; calm ones ~1.5)"""
import subprocess
import numpy as np


def motion(path, fps=10, w=160, h=90):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, dtype=np.uint8)
    n = len(a) // (w * h)
    a = a[:n * w * h].reshape(n, h, w).astype(np.float32)
    return np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))


def stats(path, fps=10):
    d = motion(path, fps)
    sec = len(d) // fps
    per = [d[i * fps:(i + 1) * fps] for i in range(sec)]
    energy = np.array([x.mean() for x in per])
    peak = np.array([x.max() for x in per])
    return {"seconds": sec, "mean": float(energy.mean()), "still_pct": float(100 * (energy < 0.5).mean()),
            "event_pct": float(100 * (peak > 3).mean()), "cuts": int((d > 12).sum()), "energy": energy, "peak": peak}


def report(path):
    s = stats(path)
    print(f"{path}\n  seconds: {s['seconds']}   mean motion: {s['mean']:.2f}   seconds with a big visual event: {s['event_pct']:.0f}%   "
          f"nearly-still seconds: {s['still_pct']:.0f}%   hard cuts: {s['cuts']}")
    weak = [i for i, (e, p) in enumerate(zip(s["energy"], s["peak"])) if p <= 3]
    print("  weak seconds (no big event):", weak[:40] if weak else "none")
    print("  target for a fast-paced explainer: mean >= 5, big event in >= 90% of seconds")
    return s
