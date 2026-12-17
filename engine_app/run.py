#!/usr/bin/env python3
"""Explainer Engine CLI.

  python run.py script.txt --tts elevenlabs --voice VOICE_ID
  python run.py script.txt --tts fish --voice REFERENCE_ID
  python run.py script.txt --tts mock --planner heuristic --limit 8     # no API keys needed
  python run.py --catalog                                               # render a sheet of every prop
Edit out/specs.json by hand, then re-run with --specs out/specs.json to re-render only changed scenes.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def load_env(path=".env"):
    if os.path.exists(path):
        for l in open(path):
            l = l.strip()
            if l and not l.startswith("#") and "=" in l:
                k, v = l.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def catalog(out):
    from engine import gfx
    from engine.props import PROPS
    from engine.render import png, _svg, BG
    os.makedirs(out, exist_ok=True)
    names = list(PROPS)
    cols = 7
    body = ""
    gfx.seed(3)
    for i, n in enumerate(names):
        cx = 50 + (i % cols) * 96
        cy = 60 + (i // cols) * 120
        body += PROPS[n](cx, cy, 0.62, n, 0.4)
    # taller canvas
    rows = (len(names) + cols - 1) // cols
    svg = (f'<svg width="1400" height="{rows * 240}" viewBox="0 0 680 {rows * 120}" xmlns="http://www.w3.org/2000/svg">'
           f'<rect width="680" height="{rows * 120}" fill="#0b0b0d"/>{body}</svg>')
    p = os.path.join(out, "prop_catalog.png")
    from engine.render import png_size
    open(p, "wb").write(png_size(svg, 1400, rows * 240))
    print("wrote", p)
    # character sheet: every character in every mood, then the hero poses
    from engine.props import MOODS, CHARACTERS
    from engine.scene import hero, POSES
    chars = [n for n in PROPS if n in CHARACTERS]
    body = ""
    for ri, n in enumerate(chars):
        for ci, m in enumerate(MOODS):
            body += PROPS[n](85 + ci * 170, 70 + ri * 135, 0.85, n if ci == 0 else m, 0.37, mood=m)
    top = len(chars) * 135
    for i, pz in enumerate(POSES):
        body += hero(70 + (i % 5) * 130, top + 70 + (i // 5) * 170, 0.8, pz, 0.4) + gfx.txt(70 + (i % 5) * 130, top + 160 + (i // 5) * 170, pz, 13)
    H = top + 2 * 170
    svg = (f'<svg width="1360" height="{H * 2}" viewBox="0 0 680 {H}" xmlns="http://www.w3.org/2000/svg">'
           f'<rect width="680" height="{H}" fill="#0b0b0d"/>{body}</svg>')
    p2 = os.path.join(out, "character_catalog.png")
    open(p2, "wb").write(png_size(svg, 1360, H * 2))
    print("wrote", p2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script", nargs="?")
    ap.add_argument("--out", default="out")
    ap.add_argument("--planner", choices=["llm", "heuristic"], default=None, help="default: llm if ANTHROPIC_API_KEY is set")
    ap.add_argument("--specs", help="use an existing specs.json (skips planning)")
    ap.add_argument("--tts", default="mock", help="elevenlabs | fish | mock | none")
    ap.add_argument("--voice", help="ElevenLabs voice_id or Fish reference_id")
    ap.add_argument("--tts-model")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--limit", type=int, help="only the first N beats (for testing)")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--workers", type=int)
    ap.add_argument("--cache-dir", help="folder for cached voice clips (default: <out>/audio_cache)")
    ap.add_argument("--visuals", help="text file with a separate visual script (used by the AI planner and --make-prompt)")
    ap.add_argument("--make-prompt", action="store_true", help="write out/prompt.txt (a prompt for ChatGPT/Claude that returns specs.json) and exit")
    ap.add_argument("--calm", action="store_true", help="turn OFF high-energy mode (caption chunks, camera moves, 2 s shots)")
    ap.add_argument("--max-shot", type=float, default=2.3, help="longest a shot may stay on one camera angle (seconds)")
    ap.add_argument("--style", choices=["classic", "stage"], default="classic", help="stage = one continuous story scene directed by the AI (beta)")
    ap.add_argument("--plan", help="stage style: use this pasted plan (JSON from a chat AI) instead of calling the AI director")
    ap.add_argument("--voice-only", action="store_true", help="make only the voiceover + timing.json + captions.srt (no video); the visuals are made elsewhere")
    ap.add_argument("--no-text", action="store_true", help="hide ALL captions and on-screen words in the video (captions.srt is still written)")
    ap.add_argument("--qa", help="measure how much a video moves (per-second motion report) and exit")
    ap.add_argument("--catalog", action="store_true")
    a = ap.parse_args()
    load_env()
    if a.catalog:
        return catalog(a.out)
    if a.qa:
        from engine import qa
        return qa.report(a.qa)
    if not a.script:
        ap.error("script path required")
    from engine import script as S, planner as P, tts as T, render as Rn
    os.makedirs(a.out, exist_ok=True)
    beats = S.parse(open(a.script, encoding="utf-8").read())
    if a.limit:
        beats = beats[:a.limit]
    bad = S.check_beats(beats)
    if bad:
        raise SystemExit("SCRIPT PROBLEM: " + bad)
    print(f"{len(beats)} beats")
    visuals = open(a.visuals, encoding="utf-8").read() if a.visuals and os.path.exists(a.visuals) else ""
    if a.make_prompt:
        from engine import promptkit
        pp = os.path.join(a.out, "prompt.txt")
        open(pp, "w", encoding="utf-8").write(promptkit.build_prompt(beats, visuals))
        print("Prompt written to", pp, "- paste it into ChatGPT or Claude, then save the JSON reply as specs.json")
        return
    json.dump(beats, open(os.path.join(a.out, "beats.json"), "w"), indent=1)
    project_plans = None
    if a.style == "stage" and a.plan:
        from engine import director as _Dp
        project_plans = _Dp.plans_from_text(open(a.plan, encoding="utf-8").read())
        own = _Dp.beats_from_plans(project_plans)
        if own:
            beats = own[:a.limit] if a.limit else own
            print(f"Project file: {len(beats)} scenes with their own narration.", flush=True)
    # 1) plan
    specs = []
    if a.style != "stage" and not a.voice_only:
        if a.specs:
            specs = [P.validate(s, b["text"]) for s, b in zip(json.load(open(a.specs)), beats)]
            if len(specs) < len(beats):
                raise SystemExit(f"{a.specs} has {len(specs)} specs for {len(beats)} beats")
        else:
            mode = a.planner or ("llm" if (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY")) else "heuristic")
            print(f"Planning scenes ({mode})...")
            specs = P.LLMPlanner().plan(beats, visuals) if mode == "llm" else P.HeuristicPlanner().plan(beats)
            if mode == "heuristic":
                specs = [P.validate(s, b["text"]) for s, b in zip(specs, beats)]
        json.dump(specs, open(os.path.join(a.out, "specs.json"), "w"), indent=1)
    # 2) voice
    audio, durs = None, []
    if a.tts.lower() != "none":
        eng = T.make(a.tts, a.cache_dir or os.path.join(a.out, "audio_cache"), a.voice, a.tts_model, a.speed)
        audio = []
        for i, b in enumerate(beats):
            prev = beats[i - 1]["text"] if i else ""
            nxt = beats[i + 1]["text"] if i + 1 < len(beats) else ""
            print(f"  voice {i + 1}/{len(beats)}", flush=True)
            audio.append(eng.synth(b["text"], prev, nxt))
        durs = [max(2.5, T.probe_duration(p) + 0.45) for p in audio]
    else:
        for i, b in enumerate(beats):
            if "start" in b and i + 1 < len(beats) and "start" in beats[i + 1]:
                durs.append(max(2.0, beats[i + 1]["start"] - b["start"]))
            else:
                durs.append(max(2.5, len(b["text"].split()) / 2.7 + 0.5))
    if a.voice_only:
        import subprocess
        from engine import director as _Dv
        os.makedirs(a.out, exist_ok=True)
        if not audio:
            sys.exit("Voice only needs a real voice (not --tts none).")
        wavs = []
        for i, (src, secs) in enumerate(zip(audio, durs)):
            w = os.path.join(a.out, f"_a{i:03d}.wav")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", "apad", "-t", f"{secs:.3f}", "-ar", "44100", "-ac", "2", w], check=True)
            wavs.append(w)
        lst = os.path.join(a.out, "_audio_list.txt")
        with open(lst, "w") as fh:
            for w in wavs:
                fh.write("file '" + w.replace("\\", "/") + "'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(a.out, "voiceover.wav")], check=True)
        for w in wavs + [lst]:
            os.remove(w)
        bts = _Dv.beats_with_times(beats, durs)
        json.dump({"total": round(sum(durs), 3), "beats": [{"n": b.n, "start": round(b.t0, 3), "dur": round(b.dur, 3), "text": b.text} for b in bts]},
                  open(os.path.join(a.out, "timing.json"), "w"), indent=1, ensure_ascii=False)
        with open(os.path.join(a.out, "captions.srt"), "w") as fh:
            for i, c in enumerate(_Dv.make_captions(bts, {}, force=True)):
                fh.write(f"{i + 1}\n{Rn.srt_time(c['t0'])} --> {Rn.srt_time(c['t1'])}\n{c['text']}\n\n")
        print(f"\nDONE: voiceover only ({sum(durs):.0f}s, {len(beats)} scenes)", flush=True)
        return
    # 3) render + assemble
    no_text = a.no_text or P.visuals_ask_no_text_everywhere(visuals)
    if no_text:
        why = "the page option is off" if a.no_text else "the visual script has a line asking for no captions anywhere"
        print(f"NOTE: captions and on-screen words are OFF for the whole video ({why}).", flush=True)
    if a.style == "stage":
        from engine import director as Dr, stage as St
        bts = Dr.beats_with_times(beats, durs)
        mode = a.planner or ("llm" if (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY")) else "basic")
        print(f"Directing the scene ({'your pasted plan' if a.plan else ('AI' if mode == 'llm' else 'basic')})...", flush=True)
        if a.plan:
            chapters = Dr.chapters_from_plans(Dr.plans_from_text(open(a.plan, encoding="utf-8").read()), bts)
            print(f"Using the pasted plan ({len(chapters)} part(s)).", flush=True)
        else:
            chapters = (Dr.LLMDirector().plan(bts, visuals) if mode == "llm" else Dr.HeuristicDirector().plan(bts, visuals))
        json.dump([c[0] for c in chapters], open(os.path.join(a.out, "plan.json"), "w"), indent=1)
        spec, warns = Dr.compile_plans(chapters, bts, no_text=no_text)
        for w in warns[:25]:
            print("  note:", w)
        final = St.render(spec, os.path.join(a.out, "video.mp4"), a.fps, workers=a.workers or max(1, min(os.cpu_count() or 1, 4)),
                          audio=list(zip(audio, durs)) if audio else None)
        t = 0.0
        with open(os.path.join(a.out, "captions.srt"), "w") as fh:
            for i, c in enumerate(spec.get("srt") or spec["captions"]):
                fh.write(f"{i + 1}\n{Rn.srt_time(c['t0'])} --> {Rn.srt_time(c['t1'])}\n{c['text']}\n\n")
        print("\nDONE:", final, f"({sum(durs):.0f}s)")
        return
    final = Rn.build(beats, specs, durs, audio, a.out, fps=a.fps, workers=a.workers, hype=not a.calm, max_shot=a.max_shot,
                   text=not (a.no_text or P.visuals_ask_no_text_everywhere(visuals)))
    print("\nDONE:", final, f"({sum(durs):.0f}s)")
    print("captions:", os.path.join(a.out, "captions.srt"))


if __name__ == "__main__":
    main()
