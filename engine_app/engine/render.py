"""Frame rendering + assembly: specs + durations -> MP4 (with voiceover and captions.srt)."""
import hashlib, json, math, os, random, subprocess, sys
from multiprocessing import Pool
from PIL import ImageFont
from . import gfx
from .scene import compose, centers, bbox
from . import fx

# ffmpeg auto-uses as many threads as the host has cores; on shared hosts that can mean 60+ threads and
# hundreds of MB. Keep it small (1 thread = ~125 MB, 64 threads = ~650 MB). Raise with FFMPEG_THREADS on big machines.
FFMPEG_THREADS = os.environ.get("FFMPEG_THREADS", "1")
W, H = 1280, 720
VB = "0 0 680 383"
BUNDLED_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "DejaVuSans-Bold.ttf")
FONT_PATHS = [BUNDLED_FONT, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
              "/Library/Fonts/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]
BG = ('<defs><radialGradient id="g" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1b1b21"/><stop offset="1" stop-color="#050507"/></radialGradient>'
      '<pattern id="p" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="0.8" fill="#ffffff" fill-opacity=".12"/></pattern></defs>'
      '<rect width="680" height="383" fill="url(#g)"/><rect width="680" height="383" fill="url(#p)"/>')


def _font(size=27):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return None


def headline_svg(h, size=27):
    f = _font(size)
    parts = h.split("*")
    x0 = 340 - (f.getlength(h.replace("*", "")) if f else 0.66 * size * len(h.replace("*", ""))) / 2
    out = ""
    for i, p in enumerate(parts):
        if not p.strip():
            continue
        before = "".join(parts[:i]) + (p[: len(p) - len(p.lstrip())])
        x = x0 + (f.getlength(before) if f else 0.66 * size * len(before))
        out += gfx.txt(x, 44, p.strip(), size, "#ff6a00" if i % 2 else "#ffffff", "start")
    return out


def _svg(inner):
    return f'<svg width="{W}" height="{H}" viewBox="{VB}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


_BACKEND = None


def _pick_backend():
    """cairosvg is fastest but needs the native Cairo library (a pain on Windows).
    Fall back to resvg (pure pip wheel, no system libraries). Force one with EXPLAINER_RENDERER=cairo|resvg."""
    global _BACKEND
    want = os.environ.get("EXPLAINER_RENDERER", "").lower()
    if want != "resvg":
        try:
            import cairosvg
            cairosvg.svg2png(bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>')
            _BACKEND = "cairo"
            return
        except Exception:
            if want == "cairo":
                raise
    try:
        import resvg_py  # noqa: F401
    except ImportError:
        raise SystemExit("No SVG renderer found. Run:  pip install resvg-py")
    _BACKEND = "resvg"
    print("SVG renderer: resvg", flush=True)


def png_size(svg, w, h):
    if _BACKEND is None:
        _pick_backend()
    if _BACKEND == "cairo":
        import cairosvg
        return cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h)
    import resvg_py
    return bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w, height=h, skip_system_fonts=True, font_files=[BUNDLED_FONT]))


def png(svg):
    return png_size(svg, W, H)


def caption_svg(chunks, tb):
    """Word-chunk caption for beat time tb: pops in with overshoot, the key word in orange and pulsing."""
    cur = None
    for c in chunks:
        if c["t0"] <= tb:
            cur = c
    if cur is None:
        return ""
    tl = tb - cur["t0"]
    size = 31
    f = _font(size)
    words = cur["words"]
    widths = [(f.getlength(w) if f else 0.66 * size * len(w)) for w in words]
    space = (f.getlength(" ") if f else 0.3 * size) * 1.5
    total = sum(widths) + space * (len(words) - 1)
    x = 340 - total / 2
    sc = 0.70 + 0.30 * fx.out_back(tl / 0.17)
    dy = -14 * (1 - fx.out_cubic(tl / 0.17))
    al = min(1.0, tl / 0.06)
    out = ""
    for i, (w, wd) in enumerate(zip(words, widths)):
        acc = (i == cur["accent"])
        pulse = 1 + (0.06 * max(0.0, 1 - tl / 0.3) + 0.015 * math.sin(tl * 12)) if acc else 1
        cx = x + wd / 2
        inner = gfx.txt(cx, 42, w, size, "#ff6a00" if acc else "#ffffff", "middle")
        out += f'<g transform="translate({cx:.1f},36) scale({pulse:.3f}) translate({-cx:.1f},-36)">{inner}</g>'
        x += wd + space
    return f'<g opacity="{al:.3f}" transform="translate(0,{dy:.1f}) translate(340,36) scale({sc:.3f}) translate(-340,-36)">{out}</g>'


def _glitch(sc_id, tl):
    """Horizontal slice displacement for the first ~0.2 s of a cut."""
    n = 7
    h = 325 / n
    rr = random.Random(int(tl * 60) + 7)
    amp = 70 * (1 - tl / 0.2)
    defs, uses = "", ""
    for k in range(n):
        dx = rr.uniform(-amp, amp) if rr.random() < 0.7 else 0
        defs += f'<clipPath id="b{k}"><rect x="-100" y="{58 + k * h:.1f}" width="900" height="{h + 0.6:.1f}"/></clipPath>'
        uses += f'<use href="#{sc_id}" xlink:href="#{sc_id}" clip-path="url(#b{k})" transform="translate({dx:.1f},0)"/>'
    return defs, uses


def frame_hype(spec, t, D, seed):
    gfx.seed(spec.get("_seed", seed))
    body = compose(spec, t, D)
    cam = spec.get("_cam") or {}
    s, cx, cy, rot = fx.camera(cam, t, D, centers(spec))
    tb = float(spec.get("_beat_off", 0.0)) + t                       # time inside the beat (for captions)
    chunks = spec.get("_chunks") or []
    starts = [c["t0"] for c in chunks if c["t0"] <= tb]
    kick = 0.0
    if starts:                                                        # punch on every caption change: zoom + vertical kick
        k = max(0.0, 1 - (tb - starts[-1]) / 0.22)
        s *= 1 + 0.07 * k ** 2
        kick = 7 * k ** 2
    s, cx, cy = fx.fit_camera(s, cx, cy, bbox(spec), rot)             # never crop the composition
    cont = bool(spec.get("_cont"))
    shake = ""
    if not cont and t < 0.25 and not spec.get("_first"):
        shake = f'translate({9 * (1 - t / 0.25) * math.sin(t * 110):.1f},{5 * (1 - t / 0.25) * math.cos(t * 97):.1f})'
    Fx, Fy = 61 + 0.82 * cx, 72 + 0.82 * cy
    scene_g = (f'<g transform="{shake} translate(0,{kick:.1f}) translate(340,229) rotate({rot:.2f}) scale({s:.3f}) translate({-Fx:.1f},{-Fy:.1f})">'
               f'<g transform="translate(61,72) scale(0.82)">{body}</g></g>')
    defs = ""
    if not cont and t < 0.2 and not spec.get("_first"):
        defs, uses = _glitch("sc", t)
        defs += f'<g id="sc">{scene_g}</g>'
        scene_out = uses
    else:
        scene_out = scene_g
    flash = ""
    if not cont and t < 0.12 and not spec.get("_first"):
        flash = f'<rect width="680" height="383" fill="#ffffff" opacity="{0.38 * (1 - t / 0.12):.2f}"/>'
    if spec.get("text") == "none":
        cap = ""                                                     # clean scene: no captions, no headline
    else:
        cap = caption_svg(chunks, tb) if chunks else headline_svg(spec["headline"])
    svg = (f'<svg width="{W}" height="{H}" viewBox="{VB}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
           f'<defs><clipPath id="vp"><rect x="0" y="58" width="680" height="325"/></clipPath>{defs}</defs>'
           f'{fx.particles(float(spec.get("_beat_off", 0.0)) + float(spec.get("_t0", 0.0)) + t)}'
           f'<g clip-path="url(#vp)">{scene_out}</g>{flash}{cap}</svg>')
    return png(svg)


def frame(spec, t, D, seed):
    if spec.get("_hype"):
        return frame_hype(spec, t, D, seed)
    gfx.seed(seed)
    body = compose(spec, t, D)
    e = min(1, t / 0.3)
    off = 22 * (1 - gfx.ez(t / 0.35))
    return png(_svg(f'<g opacity="{e:.3f}" transform="translate(61,{72 + off:.2f}) scale(0.82)">{body}</g>'))


def spec_hash(spec, D, fps):
    return hashlib.sha1(json.dumps([spec, round(D, 2), fps], sort_keys=True).encode()).hexdigest()[:10]


def render_beat(job):
    idx, spec, D, outdir, fps = job
    out = os.path.join(outdir, "clips", f"clip_{idx:03d}_{spec_hash(spec, D, fps)}.mp4")
    if os.path.exists(out):
        return idx, out
    bg = os.path.join(outdir, "clips", "bg.png")
    hype = bool(spec.get("_hype"))
    hl = os.path.join(outdir, "clips", f"h_{idx:03d}.png")
    if not hype:
        with open(hl, "wb") as f:
            f.write(png(_svg("" if spec.get("text") == "none" else headline_svg(spec["headline"]))))
    fc = ("[0:v][1:v]overlay=shortest=1,fps=30,tpad=stop_mode=clone:stop_duration=0.5[o]") if hype else ("[1:v]format=rgba[s];[2:v]format=rgba,fade=t=in:st=0.05:d=0.25:alpha=1[h];[0:v][s]overlay=shortest=1[a];"
          "[a][h]overlay=x=0:y='-18*max(0,1-t/0.3)':eval=frame:shortest=1,fps=30,tpad=stop_mode=clone:stop_duration=0.5[o]")
    tmp = out + ".tmp.mp4"
    th = FFMPEG_THREADS
    cmd = ["ffmpeg", "-y", "-v", "error", "-filter_threads", th, "-filter_complex_threads", th,
           "-threads", th, "-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", bg,
           "-threads", th, "-f", "image2pipe", "-c:v", "png", "-framerate", str(fps), "-i", "-",
           *([] if hype else ["-threads", th, "-loop", "1", "-framerate", str(fps), "-t", f"{D:.3f}", "-i", hl]),
           "-filter_complex", fc, "-map", "[o]", "-c:v", "libx264", "-threads", th, "-pix_fmt", "yuv420p", "-preset", "veryfast",
           "-crf", "20", "-r", "30", "-t", f"{D:.3f}", "-f", "mp4", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(int(D * fps)):
        p.stdin.write(frame(spec, fi / fps, D, 5 + idx))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on beat {idx}")
    os.replace(tmp, out)
    return idx, out


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build(beats, specs, durations, audio_paths, outdir, out_name="video.mp4", fps=24, workers=None, hype=True, max_shot=2.3, text=True):
    if not text:      # global switch: no captions or words anywhere (captions.srt is still written)
        specs = [dict(sp, text="none", **({"shots": [dict(x, text="none") for x in sp["shots"]]} if sp.get("shots") else {})) for sp in specs]
    os.makedirs(os.path.join(outdir, "clips"), exist_ok=True)
    with open(os.path.join(outdir, "clips", "bg.png"), "wb") as f:
        f.write(png(_svg(BG)))
    jobs = []
    cam_i = 0
    for i in range(len(beats)):
        shots = specs[i].get("shots") or [specs[i]]
        ws = [max(0.5, float(s.get("w", 1))) for s in shots]
        d = [durations[i] * w / sum(ws) for w in ws]
        if min(d) < 1.2 and durations[i] >= 1.2 * len(d):      # keep every shot readable, total stays equal to the audio
            d = [max(1.2, x) for x in d]
            extra = sum(d) - durations[i]
            big = [j for j, x in enumerate(d) if x > 1.2]
            for j in big:
                d[j] -= extra * (d[j] - 1.2) / max(sum(d[k] - 1.2 for k in big), 1e-6)
        elif min(d) < 1.2:
            d = [durations[i] / len(d)] * len(d)
        if not hype:
            for s, x in zip(shots, d):
                jobs.append((len(jobs) + 1, s, x, outdir, fps))
            continue
        chunks = fx.word_chunks(beats[i]["text"], 0.05, max(durations[i] - 0.4, 0.8))
        off, prev_focus = 0.0, 0
        for si, (s, dur) in enumerate(zip(shots, d)):
            nobj = len(centers(s))
            n = max(1, min(round(dur / max_shot), int(dur // 1.0) or 1))
            sub = dur / n
            plan = fx.plan_cameras(n, nobj, cam_i, prev_focus)
            for j in range(n):
                sp = {k: v for k, v in s.items() if k != "shots"}
                sp.update({"_first": len(jobs) == 0, "_hype": True, "_t0": round(j * sub, 3), "_cont": j > 0, "_beat_off": round(off + j * sub, 3),
                           "_seed": 1000 * (i + 1) + si, "_chunks": chunks, "_cam": plan[j]})
                jobs.append((len(jobs) + 1, sp, sub, outdir, fps))
            off += dur
            cam_i += n
            prev_focus = plan[-1]["focus"]
    workers = workers or max(1, min(os.cpu_count() or 1, 4))
    print(f"Rendering {len(jobs)} scenes ({sum(durations):.0f}s) with {workers} worker(s)...")
    done = {}
    if workers == 1:
        for j in jobs:
            i, p = render_beat(j)
            done[i] = p
            print(f"  scene {i}/{len(jobs)}", flush=True)
    else:
        with Pool(workers) as pool:
            for i, p in pool.imap_unordered(render_beat, jobs):
                done[i] = p
                print(f"  scene {i}/{len(jobs)}", flush=True)
    lst = os.path.join(outdir, "clips", "list.txt")
    with open(lst, "w") as f:
        for i in range(1, len(jobs) + 1):
            f.write("file '" + os.path.abspath(done[i]).replace("\\", "/") + "'\n")
    vid = os.path.join(outdir, "video_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    # captions
    t = 0.0
    with open(os.path.join(outdir, "captions.srt"), "w") as f:
        for i, b in enumerate(beats):
            f.write(f"{i + 1}\n{srt_time(t)} --> {srt_time(t + durations[i] - 0.1)}\n{b['text']}\n\n")
            t += durations[i]
    final = os.path.join(outdir, out_name)
    if not audio_paths:
        os.replace(vid, final)
        return final
    parts = []
    for i, ap in enumerate(audio_paths):
        pw = os.path.join(outdir, "clips", f"a_{i + 1:03d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", ap, "-af", "apad", "-t", f"{durations[i]:.3f}", "-ar", "44100", "-ac", "2", pw], check=True)
        parts.append(pw)
    al = os.path.join(outdir, "clips", "alist.txt")
    with open(al, "w") as f:
        for pw in parts:
            f.write("file '" + os.path.abspath(pw).replace("\\", "/") + "'\n")
    wav = os.path.join(outdir, "voiceover.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", al, "-c", "copy", wav], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    return final
