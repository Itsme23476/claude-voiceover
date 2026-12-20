#!/usr/bin/env python3
"""Claude Voiceover: free voiceovers on your own computer (Apple Silicon Mac).

  python3 voice.py check                      what is installed, what setup would download
  python3 voice.py setup --yes                install the voice engine and models (about 4 GB, once)
  python3 voice.py voices                     list the voices
  python3 voice.py page                       open a page to listen to every voice
  python3 voice.py speak  --voice Narrator --text "Hello there." [--speed 0.9] [--out ~/Desktop/hello.wav]
  python3 voice.py design --name Captain --describe "a deep British man in his sixties, calm" [--mood excited] [--say "..."] [--replace]
  python3 voice.py clone  --name Damian --recording ~/Desktop/me.m4a --words "what is said in it" --my-own-voice [--replace]
  python3 voice.py remove --name Damian       delete a voice you made
  python3 voice.py selftest                   quick check of the parts that need no model

Every command prints one JSON object on its last line. Nothing is played out loud.
Engine: Qwen3-TTS (Apache-2.0) through mlx-audio (MIT). Everything runs locally after setup.
"""
import argparse, json, os, platform, re, shutil, subprocess, sys, time, wave
from pathlib import Path

SKILL = Path(__file__).resolve().parent
HOME = Path(os.environ.get("VOICEOVER_HOME", Path.home() / ".claude-voiceover")).expanduser().resolve()
PY = HOME / "venv" / "bin" / "python"
BUILTIN, MINE = SKILL / "voices", HOME / "voices"
DESIGN = "mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit"   # makes a voice from a description
BASE = "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit"            # says new lines in a saved voice
ENGINE = "mlx-audio==0.6.12"                                    # the version this was tested with
REF_TEXT = ("Every small project starts with a clear idea. Today I am recording a short sample in my normal voice, "
            "with enough space to finish each sentence.")
DEMO = "Hi, this is one of the voices you can use for free. Type anything you want, press one button, and I will read it for you."
SR = 24000


def done(**info):
    print(json.dumps(info), flush=True)
    sys.exit(0 if info.get("ok", True) or info.get("needs_yes") else 1)  # asking for a yes is not a failure


def status():
    hub = HOME / "hf" / "hub"
    have = lambda m: (hub / ("models--" + m.replace("/", "--")) / "snapshots").exists()
    return dict(
        apple_silicon_mac=sys.platform == "darwin" and platform.machine() == "arm64",
        uv=bool(shutil.which("uv")), engine=PY.exists(), models=have(DESIGN) and have(BASE),
        free_disk_gb=round(shutil.disk_usage(HOME if HOME.exists() else Path.home()).free / 1e9, 1), home=str(HOME))


def setup(yes):
    s = status()
    if not s["apple_silicon_mac"]:
        done(ok=False, error="This version needs a Mac with an M1 chip or newer.", **s)
    if s["engine"] and s["models"]:
        done(ok=True, message="Already set up.", **s)
    if not s["uv"]:
        done(ok=False, error="uv is missing. Ask the user, then install it: curl -LsSf https://astral.sh/uv/install.sh | sh", **s)
    if s["free_disk_gb"] < 5:
        done(ok=False, error="Not enough free disk: about 5 GB is needed during setup.", **s)
    if not yes:
        done(ok=False, needs_yes=True, will_do="Install the voice engine (about 0.5 GB) and download two voice models "
             "(about 3.7 GB, Apache-2.0 licence) into " + str(HOME) + ". Run again with --yes after the user agrees.", **s)
    HOME.mkdir(parents=True, exist_ok=True)
    run = lambda *c, **k: subprocess.run(c, check=True, stdout=sys.stderr, **k)
    if not PY.exists():
        run("uv", "venv", "--python", "3.12", str(HOME / "venv"))
    run("uv", "pip", "install", "--python", str(PY), ENGINE)
    run(str(PY), "-c", "from huggingface_hub import snapshot_download as d\nfor m in %r: d(m)" % ([DESIGN, BASE],),
        env=dict(os.environ, HF_HOME=str(HOME / "hf"), HF_HUB_DISABLE_TELEMETRY="1"))
    done(ok=True, message="Set up. Try: voice.py speak --voice Narrator --text \"Hello there.\"", **status())


# ---------- voices on disk ----------
def all_voices():
    out = {}
    for folder, mine in ((BUILTIN, False), (MINE, True)):
        f = folder / "voices.json"
        for key, v in (json.loads(f.read_text()) if f.exists() else {}).items():
            out[key] = dict(v, key=key, folder=str(folder), mine=mine)
    return out


def find(name):
    norm = lambda t: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(the|my|a|voice)\b", "", t.lower()))
    want, vs = norm(name), list(all_voices().values())
    hit = [v for v in vs if want in (norm(v["name"]), norm(v["key"]))] or \
          [v for v in vs if want and (want in norm(v["name"]) or norm(v["name"]) in want)]
    if len(hit) == 1:
        return hit[0]
    done(ok=False, error="No voice called %r." % name, voices=[v["name"] for v in vs])


def save_voice(key, **v):
    MINE.mkdir(parents=True, exist_ok=True)
    f = MINE / "voices.json"
    data = json.loads(f.read_text()) if f.exists() else {}
    data[key] = v
    f.write_text(json.dumps(data, indent=1))


def slug(name, replace=False):
    key = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not key:
        done(ok=False, error="Give the voice a name with letters in it.")
    if key in json.loads((BUILTIN / "voices.json").read_text()):
        done(ok=False, error="%r is a built-in voice. Pick another name." % name)
    if key in all_voices() and not replace:   # a clone is hard to get back: never overwrite one silently
        done(ok=False, error="A voice called %r already exists. Pick another name, or ask the user and pass --replace." % name)
    return key


# ---------- audio helpers (numpy only inside the engine) ----------
def write_wav(path, a):
    import numpy as np
    path = Path(path).expanduser(); path.parent.mkdir(parents=True, exist_ok=True)
    a = np.asarray(a, dtype=np.float32).reshape(-1)
    peak = float(np.abs(a).max()) if len(a) else 0
    if peak > 0:
        a = a / peak * 0.9   # same level for every voice
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    return round(len(a) / SR, 1)


def read_wav(path):
    import numpy as np
    with wave.open(str(path)) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, "expected 24 kHz mono"
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767


def to_m4a(wav):
    """Small file for the listening page. macOS has afconvert built in; without it the page uses the WAV."""
    out = Path(wav).with_suffix(".m4a")
    if shutil.which("afconvert") and subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", str(wav), str(out)],
                                                    capture_output=True).returncode == 0:
        return out
    return Path(wav)


def pitch(a):
    """Rough pitch in Hz (median over voiced frames). Men are about 85-180, women about 150-320."""
    import numpy as np
    n, hop, lo, hi, out = int(SR * .04), int(SR * .02), int(SR / 400), int(SR / 60), []
    for i in range(0, len(a) - n, hop):
        x = a[i:i + n]
        if np.sqrt((x ** 2).mean()) < .02:
            continue
        x = x - x.mean(); ac = np.correlate(x, x, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        seg = ac[lo:hi] / ac[0]; best = seg.max()
        if best < .5:
            continue
        k = lo + int(np.argmax(seg >= .9 * best))   # shortest lag nearly as strong as the best: no half-pitch answers
        while k + 1 < hi and ac[k + 1] > ac[k]:
            k += 1
        out.append(SR / k)
    return round(float(np.median(out))) if out else 0


def stretch(a, speed):
    """Change the speed and keep the pitch (WSOLA).
    ponytail: tuned for speech between 0.7x and 1.3x; use a real time-stretch library for music or bigger changes."""
    import numpy as np
    if abs(speed - 1) < 0.01:
        return a
    win, search = int(SR * .03), int(SR * .008)
    hop_out = win // 2; hop_in = int(round(hop_out * speed)); w = np.hanning(win).astype(np.float32)
    frames = max(1, (len(a) - win - search) // hop_in)
    out = np.zeros(frames * hop_out + win, np.float32); norm = np.zeros_like(out)
    out[:win] += a[:win] * w; norm[:win] += w
    pos = 0
    for k in range(1, frames):
        want = a[pos + hop_out: pos + hop_out + win]            # how the last frame naturally continues
        lo, hi = max(0, k * hop_in - search), min(len(a) - win, k * hop_in + search)
        if len(want) < win or hi <= lo:
            break
        pos = lo + int(np.argmax(np.correlate(a[lo: hi + win], want, "valid")))   # the nearby spot that sounds most like it
        o = k * hop_out
        out[o:o + win] += a[pos:pos + win] * w; norm[o:o + win] += w
    return out / np.maximum(norm, 1e-3)


def chunks(text, limit=220):
    """Whole sentences, a few at a time: short takes stay stable."""
    parts, cur = [], ""
    for s in re.split(r"(?<=[.!?])\s+", " ".join(text.split())):
        if cur and len(cur) + len(s) + 1 > limit:
            parts.append(cur); cur = s
        else:
            cur = (cur + " " + s).strip()
    return parts + ([cur] if cur else [])


# ---------- the engine ----------
def quiet(fn):
    """The engine prints loading notes; keep stdout for our one JSON line."""
    import contextlib
    with contextlib.redirect_stdout(sys.stderr):
        return fn()


def load(model):
    from mlx_audio.tts.utils import load_model
    return quiet(lambda: load_model(model))


def say(base, voice, text):
    """One passage of text in a saved voice.
    About 1 passage in 50 stops a moment too early and clips its last word (2 of about 110 in a 19-minute test).
    A clipped take is still loud in its last 40 ms (0.9 and 1.1 of the take's own level); a finished one has faded
    (0.1 or less in ten takes). So a take that ends loud is made again, up to three times, and the quietest ending wins."""
    import mlx.core as mx, numpy as np
    ref = str(Path(voice["folder"]) / voice["ref"])
    kw = dict(ref_audio=ref, ref_text=voice["ref_text"]) if voice.get("ref_text") else dict(ref_audio=ref)
    best, best_tail = None, 9.0
    for _ in range(3):
        r = quiet(lambda: list(base.generate(text=text, **kw)))
        a = np.array(mx.concatenate([x.audio for x in r]) if len(r) > 1 else r[0].audio, dtype=np.float32).reshape(-1)
        tail = ends_loud(a)
        if tail < best_tail:
            best, best_tail = a, tail
        if tail <= 0.35:
            break
    return best


def ends_loud(a):
    """Level of the last 40 ms against the whole take. Near 0 = the voice finished; near 1 = it was cut off."""
    import numpy as np
    whole = float(np.sqrt((a ** 2).mean())) or 1.0
    return float(np.sqrt((a[-int(SR * .04):] ** 2).mean())) / whole


def speak(a):
    import numpy as np
    text = Path(a.file).expanduser().read_text() if a.file else a.text
    if not (text or "").strip():
        done(ok=False, error="Nothing to say: give --text or --file.")
    voice, base, t = find(a.voice), load(BASE), time.time()
    gap = np.zeros(int(SR * .25), np.float32)
    parts = []
    for c in chunks(text):
        parts += [say(base, voice, c), gap]
    audio = stretch(np.concatenate(parts[:-1]), min(1.3, max(0.7, a.speed)))
    out = Path(a.out).expanduser() if a.out else Path.cwd() / "voiceovers" / ("%s-%s.wav" % (voice["key"], time.strftime("%H%M%S")))
    wav = out.with_suffix(".wav")
    secs = write_wav(wav, audio)
    final = to_m4a(wav) if out.suffix.lower() == ".m4a" else wav
    if final != wav:
        wav.unlink()
    warn = "The text has digits or symbols. They are often read wrong: write them out as words." if re.search(r"[\d$%&@#+=/]", text) else ""
    done(ok=True, file=str(final), voice=voice["name"], seconds=secs, words=len(text.split()),
         made_in_seconds=round(time.time() - t, 1), warning=warn)


def add_voice(key, name, description, ref_text, kind):
    """Save the voice and make its demo line for the listening page."""
    v = dict(name=name, description=description, ref="ref_%s.wav" % key, ref_text=ref_text, kind=kind, folder=str(MINE), key=key)
    base = load(BASE)
    write_wav(MINE / ("demo_%s.wav" % key), say(base, v, DEMO))
    demo = to_m4a(MINE / ("demo_%s.wav" % key))
    save_voice(key, name=name, description=description, ref=v["ref"], ref_text=ref_text, kind=kind, demo=demo.name)
    return v, base


def design(a):
    import mlx.core as mx, numpy as np
    key = slug(a.name, a.replace)
    describe = a.describe.strip().rstrip(".") + ((", speaking in a " + a.mood.strip() + " way") if a.mood else "")
    man = bool(re.search(r"\b(man|male|boy|guy|father|grandfather)\b", describe.lower()))
    woman = bool(re.search(r"\b(woman|female|girl|lady|mother|grandmother)\b", describe.lower()))
    model, note = load(DESIGN), ""
    for attempt in range(1, 5):
        hint = "" if attempt == 1 else (", with a clearly male, medium-low voice" if man else ", with a clearly female voice" if woman else "")
        r = quiet(lambda: list(model.generate_voice_design(text=REF_TEXT, instruct=describe + hint, language="English")))
        audio = np.array(r[0].audio, dtype=np.float32).reshape(-1)
        hz, secs = pitch(audio), len(audio) / SR
        # a description without a pitch hint often gives a man's voice that is far too high: check, and try again
        if 6 <= secs <= 16 and not (man and hz > 175) and not (woman and 0 < hz < 140):
            break
    else:
        note = "After four tries the voice still may not match the description (pitch %d Hz). Listen before you use it." % hz
    MINE.mkdir(parents=True, exist_ok=True)
    write_wav(MINE / ("ref_%s.wav" % key), audio)
    del model; mx.clear_cache()
    v, base = add_voice(key, a.name, describe, REF_TEXT, "described")
    out, secs = None, None
    if a.say:   # the file is the --say line in the new voice
        out = Path.cwd() / "voiceovers" / ("%s-%s.wav" % (key, time.strftime("%H%M%S")))
        secs = write_wav(out, say(base, v, a.say))
    done(ok=True, voice=a.name, description=describe, pitch_hz=hz, tries=attempt, note=note, file=str(out) if out else None, seconds=secs)


def clone(a):
    if not a.my_own_voice:
        done(ok=False, error="Not cloned. Only clone the user's own voice, or a voice they have clear permission to use. "
             "Ask the user to confirm, then run again with --my-own-voice.")
    key, src = slug(a.name, a.replace), Path(a.recording).expanduser()
    if not src.exists():
        done(ok=False, error="No file at %s." % src)
    MINE.mkdir(parents=True, exist_ok=True)
    ref = MINE / ("ref_%s.wav" % key)
    r = subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@%d" % SR, "-c", "1", str(src), str(ref)], capture_output=True, text=True)
    if r.returncode != 0:
        done(ok=False, error="Could not read that recording: " + r.stderr.strip()[:200])
    audio = read_wav(ref)
    secs = len(audio) / SR
    if secs < 5:
        done(ok=False, error="The recording is only %.0f seconds. Record 10 to 20 seconds of clear speech." % secs)
    if secs > 30:   # a long reference slows every line down and adds nothing
        audio = audio[: SR * 30]
    write_wav(ref, audio)
    words = " ".join((a.words or "").split())
    add_voice(key, a.name, "A clone of a real voice, made from a recording.", words, "clone")
    notes = ([] if words else ["No words were given for the recording, so the match may be weaker. Pass --words with what is said in it."]) + \
            (["The recording is under 10 seconds. It works, but 10 to 20 seconds usually matches better."] if secs < 10 else [])
    done(ok=True, voice=a.name, seconds_used=round(min(secs, 30), 1), note=" ".join(notes))


def remove(a):
    v = find(a.name)
    if not v["mine"]:
        done(ok=False, error="Built-in voices can't be removed.")
    data = json.loads((MINE / "voices.json").read_text()); data.pop(v["key"])
    (MINE / "voices.json").write_text(json.dumps(data, indent=1))
    for f in MINE.glob("*_%s.*" % v["key"]):
        f.unlink()
    done(ok=True, removed=v["name"])


def page(a):
    import base64, html
    cards = []
    for v in all_voices().values():
        f = Path(v["folder"]) / v.get("demo", "")
        if not f.is_file():
            continue
        mime = "audio/mp4" if f.suffix == ".m4a" else "audio/wav"
        tag = {"described": "You made this one", "clone": "Your clone"}.get(v.get("kind"), "")
        cards.append('<div class="card"><b>%s</b>%s<p>%s</p><audio controls preload="metadata" src="data:%s;base64,%s"></audio></div>' % (
            html.escape(v["name"]), ' <span class="tag">%s</span>' % tag if tag else "", html.escape(v["description"]), mime,
            base64.b64encode(f.read_bytes()).decode()))
    out = Path(a.out).expanduser().resolve() if a.out else HOME / "Voices.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Voices</title>
<style>body{margin:0;background:#f6f1e7;color:#1c1b19;font:16px/1.45 -apple-system,Helvetica,Arial,sans-serif}main{max-width:1100px;margin:0 auto;padding:28px 20px 40px}
h1{font-size:30px;margin:0 0 6px}.sub{color:#5b574f;margin:0 0 22px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:16px}
.card{background:#fff;border-radius:14px;padding:16px 16px 14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}.card b{font-size:19px}.card p{margin:6px 0 12px;color:#4a463f;font-size:14.5px;min-height:42px}
.tag{font-size:12px;background:#c4552d;color:#fff;border-radius:6px;padding:2px 7px;vertical-align:middle}audio{width:100%}</style>
<main><h1>Voices</h1><p class="sub">''' + str(len(cards)) + ''' voices on this computer. Every voice says the same line. Nothing plays until you press play.</p>
<div class="grid">''' + "".join(cards) + '''</div></main>
<script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>a!==e.target&&a.pause()),true)</script></html>''', encoding="utf-8")
    if not a.no_open:
        subprocess.run(["open", str(out)])
    done(ok=True, page=str(out), voices=len(cards))


def selftest():
    import numpy as np
    assert chunks("One. Two! Three?") == ["One. Two! Three?"] and len(chunks("A sentence here. " * 40)) > 2
    t = np.arange(SR * 2) / SR
    tone = (0.5 * np.sin(2 * np.pi * 120 * t)).astype(np.float32)
    assert 110 <= pitch(tone) <= 130, pitch(tone)
    for speed in (0.8, 1.25):
        s = stretch(tone, speed)
        assert abs(len(s) / len(tone) - 1 / speed) < 0.05 and 110 <= pitch(s) <= 130, (speed, len(s), pitch(s))
    fade = tone * np.linspace(1, 0, len(tone)) ** 8
    assert ends_loud(tone) > 0.8 and ends_loud(fade) < 0.1, (ends_loud(tone), ends_loud(fade))
    assert find("the narrator voice")["name"] == "Narrator" and len(all_voices()) >= 15
    done(ok=True, message="selftest passed")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check"); sub.add_parser("voices"); sub.add_parser("selftest")
    sub.add_parser("setup").add_argument("--yes", action="store_true")
    s = sub.add_parser("page"); s.add_argument("--no-open", action="store_true"); s.add_argument("--out")
    s = sub.add_parser("speak"); s.add_argument("--voice", required=True); s.add_argument("--text"); s.add_argument("--file")
    s.add_argument("--speed", type=float, default=1.0); s.add_argument("--out")
    s = sub.add_parser("design"); s.add_argument("--name", required=True); s.add_argument("--describe", required=True)
    s.add_argument("--mood"); s.add_argument("--say"); s.add_argument("--replace", action="store_true")
    s = sub.add_parser("clone"); s.add_argument("--name", required=True); s.add_argument("--recording", required=True)
    s.add_argument("--words"); s.add_argument("--my-own-voice", action="store_true"); s.add_argument("--replace", action="store_true")
    sub.add_parser("remove").add_argument("--name", required=True)
    a = p.parse_args()
    if a.cmd == "check":
        done(ok=True, **status())
    if a.cmd == "setup":
        setup(a.yes)
    if a.cmd == "voices":
        done(ok=True, voices=[dict(name=v["name"], description=v["description"], yours=v["mine"]) for v in all_voices().values()])
    if a.cmd in ("page", "remove"):
        (page if a.cmd == "page" else remove)(a)
    s = status()
    if not (s["engine"] and s["models"]):
        done(ok=False, error="Not set up yet. Run: voice.py setup", **s)
    if Path(sys.prefix).resolve() != (HOME / "venv").resolve():   # hand over to the engine's own Python, offline
        os.execve(str(PY), [str(PY), __file__] + sys.argv[1:],
                  dict(os.environ, HF_HOME=str(HOME / "hf"), HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false"))
    dict(speak=speak, design=design, clone=clone, selftest=lambda _: selftest())[a.cmd](a)


if __name__ == "__main__":
    main()
