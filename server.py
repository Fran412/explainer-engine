"""Render worker: runs the Explainer Engine for jobs submitted by the Vercel app.

Env vars:
  WORKER_TOKEN        required. Shared secret; the Vercel API sends it in the x-token header.
  FISH_API_KEY / ELEVENLABS_API_KEY / ANTHROPIC_API_KEY   keys live HERE, never in the browser.
  FISH_MODEL          default s2.1-pro-free
  DATA_DIR            where jobs are stored (default /data, falls back to /tmp/explainer_jobs)
  ENGINE_DIR          folder containing run.py (default ./engine_app)
  MAX_SCRIPT_CHARS    default 30000
"""
import hmac
import signal, hashlib, json, os, re, shutil, subprocess, sys, threading, time, uuid
from typing import Any, Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get("ENGINE_DIR", os.path.join(ROOT, "engine_app"))
DATA = os.environ.get("DATA_DIR", "/data")
try:
    os.makedirs(DATA, exist_ok=True)
except OSError:
    DATA = "/tmp/explainer_jobs"
    os.makedirs(DATA, exist_ok=True)
MAX_CHARS = int(os.environ.get("MAX_SCRIPT_CHARS", "30000"))
PROCS = max(1, min(int(os.environ.get("WORKER_PROCS", "1")), 8))   # parallel render processes (1 per CPU core; each needs ~300 MB RAM)
FPS = max(6, min(int(os.environ.get("WORKER_FPS", "24")), 30))      # lower = faster renders (15 is a good free-plan setting)
AUDIO_CACHE = os.path.join(DATA, "_audio_cache")                  # voice clips are reused across jobs
NICE = int(os.environ.get("WORKER_NICE", "15"))   # render runs at low priority so /health and the API stay responsive


def _lower_priority():
    try:
        os.nice(NICE)
    except Exception:
        pass


TTS_SPEED = os.environ.get("WORKER_TTS_SPEED", "1.0")                  # 1.0 normal; 1.1-1.25 matches fast TikTok-style narration
HYPE = os.environ.get("WORKER_HYPE", "1") != "0"                      # high-energy look: caption chunks, camera moves, short shots
MAX_SHOT = os.environ.get("WORKER_MAX_SHOT", "2.3")
ID_RE = re.compile(r"[0-9a-f]{32}")
FILES = {"video.mp4", "captions.srt", "voiceover.wav", "timing.json", "specs.json", "plan.json"}
JOBS = {}
RUN_LOCK = threading.Semaphore(1)   # one render at a time (CPU bound)
RUNNING = {}                        # job id -> running process (so a job can be stopped)
CANCELLED = set()


def _kill_tree(p):
    """Stop a render and everything it started (voice, ffmpeg, worker processes)."""
    try:
        if os.name == "posix":
            os.killpg(os.getpgid(p.pid), signal.SIGTERM)
        else:
            p.terminate()
    except Exception:  # noqa
        pass
    try:
        p.wait(timeout=4)
    except Exception:  # noqa
        try:
            if os.name == "posix":
                os.killpg(os.getpgid(p.pid), signal.SIGKILL)
            else:
                p.kill()
        except Exception:  # noqa
            pass
app = FastAPI(title="Explainer worker")


def token():
    t = os.environ.get("WORKER_TOKEN", "")
    if not t:
        raise HTTPException(500, "WORKER_TOKEN is not set on the worker")
    return t


def auth(x_token):
    if not x_token or not hmac.compare_digest(x_token, token()):
        raise HTTPException(401, "bad token")


def sign(job_id, name, exp):
    return hmac.new(token().encode(), f"{job_id}|{name}|{exp}".encode(), hashlib.sha256).hexdigest()[:32]


class JobIn(BaseModel):
    script: str
    visuals: str = ""               # optional separate visual script (used by the AI planner)
    provider: str = "fish"          # fish | elevenlabs | mock | none
    voice: str = ""
    model: str = ""
    planner: str = "heuristic"      # llm | heuristic | specs
    specs: Optional[list] = None    # required when planner == "specs"
    mode: str = "video"             # video | voice (voice = only the voiceover, timing.json and captions.srt; the visuals are made elsewhere)
    style: str = "classic"          # classic | stage (one continuous directed scene, beta)
    plan: Optional[Any] = None      # stage + planner "plan": the JSON reply pasted from a chat AI
    text: str = "on"                # on | off  (off = no captions or on-screen words anywhere)
    limit: Optional[int] = None     # test run: first N scenes
    workers: Optional[int] = None


def save_state(job_id):
    j = JOBS.get(job_id)
    if not j:
        return
    try:
        with open(os.path.join(DATA, job_id, "state.json"), "w") as f:
            json.dump({k: j.get(k) for k in ("status", "progress", "stage", "error", "log")}, f)
    except OSError:
        pass


def recover():
    """After a restart: reload finished/failed jobs, and mark interrupted ones as failed with a clear reason."""
    for d in os.listdir(DATA):
        p = os.path.join(DATA, d, "state.json")
        if ID_RE.fullmatch(d) and os.path.exists(p):
            try:
                s = json.load(open(p))
            except (OSError, ValueError):
                continue
            if s.get("status") in ("queued", "running"):
                s.update(status="failed", stage="Failed", error=INTERRUPTED)
            s.setdefault("log", [])
            JOBS[d] = s


INTERRUPTED = ("The worker restarted while rendering, which usually means it ran out of memory. "
               "Check Render > Logs, use a bigger plan, and keep WORKER_PROCS=1.")


def cleanup(max_age=24 * 3600):
    now = time.time()
    for d in os.listdir(DATA):
        p = os.path.join(DATA, d)
        if ID_RE.fullmatch(d) and os.path.isdir(p) and now - os.path.getmtime(p) > max_age:
            shutil.rmtree(p, ignore_errors=True)
            JOBS.pop(d, None)


recover()


def run_job(job_id, cmd, env):
    job = JOBS[job_id]
    out = os.path.join(DATA, job_id)
    with RUN_LOCK:
        if job_id in CANCELLED:
            job.update(status="failed", stage="Stopped", error="Stopped by you.")
            save_state(job_id)
            return
        job.update(status="running", stage="Starting...")
        save_state(job_id)
        scene_done = 0
        try:
            p = subprocess.Popen(cmd, cwd=ENGINE, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding="utf-8", errors="replace", start_new_session=(os.name == "posix"),
                                 preexec_fn=_lower_priority if (os.name == "posix" and NICE) else None)
            RUNNING[job_id] = p
            for line in p.stdout:
                if job_id in CANCELLED:
                    _kill_tree(p)
                    break
                line = line.rstrip()
                job["log"] = (job["log"] + [line])[-60:]
                if line.startswith("Directing"):
                    job["stage"] = "Directing the scene..."
                if line.startswith("Planning"):
                    job["stage"] = "Designing scenes..."
                m = re.search(r"voice (\d+)/(\d+)", line)
                if m:
                    job["progress"] = round(30 * int(m.group(1)) / int(m.group(2)))
                    job["stage"] = f"Voice {m.group(1)}/{m.group(2)}"
                    save_state(job_id)
                m = re.search(r"segment (\d+)/(\d+)", line)
                if m:
                    job["progress"] = round(30 + 68 * int(m.group(1)) / int(m.group(2)))
                    job["stage"] = f"Rendering {m.group(1)}/{m.group(2)}"
                    save_state(job_id)
                m = re.search(r"scene (\d+)/(\d+)", line)
                if m:
                    scene_done += 1
                    job["progress"] = round(30 + 68 * scene_done / int(m.group(2)))
                    job["stage"] = f"Rendering {scene_done}/{m.group(2)}"
                    save_state(job_id)
            p.wait()
            RUNNING.pop(job_id, None)
            if job_id in CANCELLED:
                job.update(status="failed", stage="Stopped", error="Stopped by you.")
            elif p.returncode == 0 and (os.path.exists(os.path.join(out, "video.mp4")) or ("--voice-only" in cmd and os.path.exists(os.path.join(out, "voiceover.wav")))):
                job.update(status="done", progress=100, stage="Done")
            elif p.returncode in (-9, 137):
                job.update(status="failed", stage="Failed", error=INTERRUPTED)
            else:
                job.update(status="failed", stage="Failed", error="\n".join(job["log"][-8:]))
        except Exception as e:  # noqa
            job.update(status="failed", stage="Failed", error=str(e))
        save_state(job_id)
        os.utime(out, None)


class PromptIn(BaseModel):
    script: str
    visuals: str = ""
    style: str = "classic"


@app.post("/prompt")
def make_prompt(j: PromptIn, x_token: str = Header(None)):
    """Returns a ready-to-paste prompt (for ChatGPT/Claude) that makes a specs.json matching this script's beats."""
    auth(x_token)
    script = j.script.strip()
    if len(script.split()) < 8:
        raise HTTPException(400, "Script is too short")
    if len(script) > MAX_CHARS:
        raise HTTPException(400, f"Script is too long (max {MAX_CHARS} characters)")
    if ENGINE not in sys.path:
        sys.path.insert(0, ENGINE)
    from engine import script as S, promptkit
    beats = S.parse(script)
    bad = S.check_beats(beats)
    if bad:
        raise HTTPException(400, bad)
    if j.style == "stage":
        from engine import director as _D
        return {"beats": len(beats), "prompt": _D.external_prompt(beats, (j.visuals or "")[:MAX_CHARS]),
                "preview": [b["text"][:90] + ("..." if len(b["text"]) > 90 else "") for b in beats[:3]]}
    return {"beats": len(beats), "prompt": promptkit.build_prompt(beats, (j.visuals or "")[:MAX_CHARS]),
            "preview": [b["text"][:90] + ("..." if len(b["text"]) > 90 else "") for b in beats[:3]]}


@app.get("/health")
def health():
    return {"ok": True, "ffmpeg": bool(shutil.which("ffmpeg")), "engine": os.path.exists(os.path.join(ENGINE, "run.py"))}


@app.post("/jobs")
def create(j: JobIn, x_token: str = Header(None)):
    auth(x_token)
    script = j.script.strip()
    if j.mode == "voice":
        j.planner, j.style, j.plan, j.specs = "heuristic", "classic", None, None
    if j.planner == "plan" and j.style == "stage" and j.plan:
        # a project file carries its own narration: use it, so beat numbers always match the plan
        if ENGINE not in sys.path:
            sys.path.insert(0, ENGINE)
        try:
            from engine import director as _Dp
            own = _Dp.beats_from_plans(_Dp.plans_from_text(j.plan))
            if own:
                script = "\n\n".join(b["text"] for b in own)
        except Exception:
            pass
    if len(script.split()) < 8:
        raise HTTPException(400, "Script is too short")
    if len(script) > MAX_CHARS:
        raise HTTPException(400, f"Script is too long (max {MAX_CHARS} characters)")
    if ENGINE not in sys.path:
        sys.path.insert(0, ENGINE)
    from engine import script as _S
    _bad = _S.check_beats(_S.parse(script))     # catch label-only scripts before any voice credit is spent
    if _bad:
        raise HTTPException(400, _bad)
    if j.provider not in ("fish", "elevenlabs", "mock", "none"):
        raise HTTPException(400, "Unknown voice provider")
    if j.planner not in ("llm", "heuristic", "specs", "plan"):
        raise HTTPException(400, "Unknown planner")
    if j.provider == "fish" and not os.environ.get("FISH_API_KEY"):
        raise HTTPException(400, "FISH_API_KEY is not set on the worker")
    if j.provider == "elevenlabs" and not os.environ.get("ELEVENLABS_API_KEY"):
        raise HTTPException(400, "ELEVENLABS_API_KEY is not set on the worker")
    if j.planner == "llm" and not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENROUTER_API_KEY")):
        raise HTTPException(400, "No planner key on the worker: set ANTHROPIC_API_KEY, or OPENAI_API_KEY with OPENAI_BASE_URL and PLANNER_MODEL")
    if j.style != "stage" and j.planner == "specs" and not j.specs:
        raise HTTPException(400, "Paste your specs JSON")
    if j.planner == "plan":
        if j.style != "stage":
            raise HTTPException(400, "A pasted plan needs the Stage visual style")
        if not j.plan:
            raise HTTPException(400, "Paste the plan JSON from your chat AI")
        if ENGINE not in sys.path:
            sys.path.insert(0, ENGINE)
        from engine import director as _Dr
        try:
            _Dr.plans_from_text(j.plan)
        except Exception as e:
            raise HTTPException(400, f"Could not read the pasted plan: {e}")
    if any(JOBS[k]["status"] in ("queued", "running") for k in JOBS) and sum(1 for k in JOBS if JOBS[k]["status"] == "queued") >= 3:
        raise HTTPException(429, "Worker is busy, try again in a few minutes")
    cleanup()
    job_id = uuid.uuid4().hex
    out = os.path.join(DATA, job_id)
    os.makedirs(out)
    sp = os.path.join(out, "script.txt")
    open(sp, "w", encoding="utf-8").write(script)
    visuals = (j.visuals or "").strip()[:MAX_CHARS]
    cmd = [sys.executable, "-u", "run.py", sp, "--out", out, "--tts", j.provider, "--workers", str(PROCS), "--fps", str(FPS), "--cache-dir", AUDIO_CACHE, "--max-shot", MAX_SHOT, "--speed", TTS_SPEED] + ([] if HYPE else ["--calm"])
    if j.provider in ("fish", "elevenlabs"):
        if j.voice.strip():
            cmd += ["--voice", j.voice.strip()[:80]]
        model = j.model.strip() or (os.environ.get("FISH_MODEL", "s2.1-pro-free") if j.provider == "fish" else "")
        if model:
            cmd += ["--tts-model", model[:60]]
    if visuals and (j.planner == "llm" or j.style == "stage"):
        vp = os.path.join(out, "visuals.txt")
        open(vp, "w", encoding="utf-8").write(visuals)
        cmd += ["--visuals", vp]
    if j.style == "stage":
        cmd += ["--style", "stage", "--planner", "llm" if j.planner == "llm" else "heuristic"]
        if j.planner == "plan":
            pp = os.path.join(out, "input_plan.json")
            open(pp, "w", encoding="utf-8").write(j.plan if isinstance(j.plan, str) else json.dumps(j.plan))
            cmd += ["--plan", pp]
    elif j.planner == "specs":
        specs_path = os.path.join(out, "input_specs.json")
        json.dump(j.specs, open(specs_path, "w"))
        cmd += ["--specs", specs_path]
    else:
        cmd += ["--planner", j.planner]
    if str(j.text).lower() == "off":
        cmd += ["--no-text"]
    if j.limit:
        cmd += ["--limit", str(max(1, min(j.limit, 200)))]
    if j.mode == "voice":
        cmd += ["--voice-only"]
    JOBS[job_id] = {"status": "queued", "progress": 0, "stage": "Queued", "log": [], "error": None, "created": time.time()}
    save_state(job_id)
    threading.Thread(target=run_job, args=(job_id, cmd, os.environ.copy()), daemon=True).start()
    return {"id": job_id}


@app.get("/jobs/{job_id}")
def status(job_id: str, x_token: str = Header(None)):
    auth(x_token)
    if not ID_RE.fullmatch(job_id):
        raise HTTPException(400, "bad id")
    out = os.path.join(DATA, job_id)
    job = JOBS.get(job_id)
    if not job:
        if os.path.exists(os.path.join(out, "video.mp4")) or os.path.exists(os.path.join(out, "timing.json")):
            job = {"status": "done", "progress": 100, "stage": "Done", "log": [], "error": None}
        else:
            raise HTTPException(404, "Job not found. The worker most likely restarted (out of memory on a small plan) and lost it. "
                                     "Check Render > Logs, use a bigger plan, and start again.")
    res = {k: job[k] for k in ("status", "progress", "stage", "error")}
    res["log"] = job["log"][-12:]
    res["downloads"] = []
    if job["status"] == "done":
        exp = int(time.time()) + 3600
        for name in sorted(FILES):
            if os.path.exists(os.path.join(out, name)):
                u = f"/download/{job_id}/{name}?exp={exp}&sig={sign(job_id, name, exp)}"
                res["downloads"].append({"name": name, "url": u, "view": u + "&inline=1"})
    return res


class CancelIn(BaseModel):
    id: Optional[str] = None


@app.post("/cancel")
def cancel(j: CancelIn, x_token: str = Header(None)):
    """Stop one job (id given) or every queued/running job (no id). Frees the worker."""
    auth(x_token)
    if j.id is not None and not ID_RE.fullmatch(j.id):
        raise HTTPException(400, "bad id")
    ids = [j.id] if j.id else [k for k, s in JOBS.items() if s.get("status") in ("queued", "running")]
    stopped = []
    for k in ids:
        s = JOBS.get(k)
        if not s or s.get("status") not in ("queued", "running"):
            continue
        CANCELLED.add(k)
        if s.get("status") == "queued":
            s.update(status="failed", stage="Stopped", error="Stopped by you.")
            save_state(k)
        elif k in RUNNING:
            threading.Thread(target=_kill_tree, args=(RUNNING[k],), daemon=True).start()
        stopped.append(k)
    return {"stopped": stopped}


@app.get("/download/{job_id}/{name}")
def download(job_id: str, name: str, exp: int, sig: str, inline: int = 0):
    if not re.fullmatch(r"[0-9a-f]{32}", job_id) or name not in FILES:
        raise HTTPException(404, "not found")
    if exp < time.time() or not hmac.compare_digest(sig, sign(job_id, name, exp)):
        raise HTTPException(403, "link expired or invalid")
    path = os.path.join(DATA, job_id, name)
    if not os.path.exists(path):
        raise HTTPException(404, "not found")
    return FileResponse(path, filename=name, content_disposition_type="inline" if inline else "attachment")
