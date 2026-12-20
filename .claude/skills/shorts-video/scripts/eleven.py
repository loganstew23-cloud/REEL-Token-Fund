#!/usr/bin/env python3
"""ElevenLabs tools for the doc-process shorts.

  eleven.py align  <voice.mp3> <script.md>                 # check voice vs narration, write shots.json
  eleven.py voice  <script.md> <out.mp3> [--target 45] [--voice ID] [--pitch 1]   # make the voice from "## Voice script" ([emotion] tags)
  eleven.py sfx    "<prompt>" <out.mp3> [--dur 3]          # one sound effect

Key: the SDK reads ELEVENLABS_API_KEY (from the shell, or a .env next to the repo root).
In cloud sessions the proxy injects the real key; any placeholder works there.
"""
import argparse, difflib, json, os, re, subprocess, sys, pathlib

VOICE_ID = "UgBBYS2sOqTuMpoF3BR0"  # Mark - Natural Conversations (user's narrator)


def client():
    env = pathlib.Path(__file__).resolve().parents[4] / ".env"  # repo root .env, if any
    if "ELEVENLABS_API_KEY" not in os.environ and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ELEVENLABS_API_KEY="):
                os.environ["ELEVENLABS_API_KEY"] = line.split("=", 1)[1].strip().strip('"')
    os.environ.setdefault("ELEVENLABS_API_KEY", "proxy-injected")
    from elevenlabs.client import ElevenLabs
    return ElevenLabs()


def section(md, name):
    m = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1).strip() if m else ""


def norm(s):
    s = s.lower().replace("a.m.", "am").replace("3:00", "3")
    return re.sub(r"[^a-z0-9' ]", " ", s).split()


def sentences(text):
    """One sentence per shot; never split inside a quote ("Watering in a freeze? You're...")."""
    out, cur, inq = [], "", False
    for i, ch in enumerate(text):
        cur += ch
        if ch in '"“”':
            inq = not inq
        nxt = text[i + 1:i + 3]
        if not inq and (ch in ".!?" or (ch in '"”' and cur[-2:-1] in ".!?")) and (nxt[:1] == "" or (nxt[:1] == " " and nxt[1:2] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ"“')):
            out.append(cur.strip()); cur = ""
    if cur.strip():
        out.append(cur.strip())
    return out


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def align(voice, script_md):
    narr = section(pathlib.Path(script_md).read_text(), "Narration")
    with open(voice, "rb") as f:
        r = client().speech_to_text.convert(model_id="scribe_v1", file=f, timestamps_granularity="word")
    words = [w for w in r.words if w.type == "word"]
    heard = norm(" ".join(w.text for w in words))
    # map each spoken word to its normalised tokens so timings survive "3:00" -> "3"
    tok_time = []
    for w in words:
        for _ in norm(w.text):
            tok_time.append((w.start, w.end))
    sm = difflib.SequenceMatcher(None, norm(narr), heard, autojunk=False)
    bad = [(op, norm(narr)[a:b], heard[c:d]) for op, a, b, c, d in sm.get_opcodes() if op != "equal"]
    print("voice matches script word for word" if not bad else "\n".join(f"DIFF {o}: {x} -> {y}" for o, x, y in bad))
    # sentence spans via the alignment
    amap = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            amap[a + k] = b + k
    shots, i, total = [], 0, duration(voice)
    for s in sentences(narr):
        n = len(norm(s))
        idx = [amap[k] for k in range(i, i + n) if k in amap]
        i += n
        if idx:
            shots.append({"text": s, "start": round(tok_time[idx[0]][0], 2), "end": round(tok_time[idx[-1]][1], 2)})
    # cut points sit mid-gap between sentences
    for k, sh in enumerate(shots):
        sh["cut_in"] = 0.0 if k == 0 else round((shots[k - 1]["end"] + sh["start"]) / 2, 2)
        sh["cut_out"] = round(total, 2) if k == len(shots) - 1 else round((sh["end"] + shots[k + 1]["start"]) / 2, 2)
        sh["len"] = round(sh["cut_out"] - sh["cut_in"], 2)
        flag = "  <4 s: make 4 s, trim" if sh["len"] < 4 else ("  >6 s: split or slow cam" if sh["len"] > 6 else "")
        print(f"SHOT {k+1:2d} {sh['cut_in']:5.2f}-{sh['cut_out']:5.2f} ({sh['len']:.1f} s){flag}")
    out = pathlib.Path(voice).with_name("shots.json")
    out.write_text(json.dumps(shots, indent=1))
    print(f"total {total:.2f} s, tail after last word {total - shots[-1]['end']:.2f} s -> {out}")


def voice(script_md, out, target, voice_id=None, pitch=0.0):
    lines = section(pathlib.Path(script_md).read_text(), "Voice script")
    text = " ".join(l.strip() for l in lines.splitlines() if l.strip())  # v3 reads [emotion] tags
    audio = client().text_to_speech.convert(voice_id=voice_id or VOICE_ID, text=text, model_id="eleven_v4", output_format="mp3_44100_192")
    raw, tight = out + ".raw.mp3", out + ".tight.wav"
    with open(raw, "wb") as f:
        for chunk in audio:
            f.write(chunk)
    # fast-narrator pacing: trim the start, cap every pause at 0.22 s (v3 leaves 0.6-1.0 s between lines)
    gaps = "silenceremove=start_periods=1:start_threshold=-50dB,silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-40dB:stop_silence=0.22"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", gaps, tight], check=True)
    d0, d = duration(raw), duration(tight)
    tempo = 1.0
    if target and abs(d - target) / target > 0.02:
        tempo = max(0.92, min(1.1, d / target))  # beyond this range speech sounds off: rewrite instead
    # pitch: semitones up/down with formants kept (user 2026-12-16: "a little higher pitched male voice")
    ps = f"rubberband=pitch={2 ** (pitch / 12):.4f}:formant=preserved," if pitch else ""
    af = f"{ps}atempo={tempo:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,apad=pad_dur=0.5"  # -14 LUFS for Shorts, 0.5 s tail
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-af", af, "-ar", "48000", "-b:a", "192k", out], check=True)
    os.remove(raw); os.remove(tight)
    print(f"raw {d0:.1f} s, pauses capped {d:.1f} s, tempo x{tempo:.2f}")
    nd = duration(out)
    print(f"final {nd:.1f} s" + (f" (target {target} s)" if target else ""))
    if target and abs(nd - 0.5 - target) / target > 0.05:
        words = len(norm(section(pathlib.Path(script_md).read_text(), "Narration")))
        print(f"still off target: about {round(words * target / (nd - 0.5))} words would fit {target} s")


def sfx(prompt, out, dur):
    audio = client().text_to_sound_effects.convert(text=prompt, duration_seconds=dur, prompt_influence=0.5)
    with open(out, "wb") as f:
        for chunk in audio:
            f.write(chunk)
    print(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("align"); a.add_argument("voice"); a.add_argument("script")
    v = sp.add_parser("voice"); v.add_argument("script"); v.add_argument("out"); v.add_argument("--target", type=float)
    v.add_argument("--voice", help="ElevenLabs voice id (default Mark)"); v.add_argument("--pitch", type=float, default=0.0, help="semitones")
    s = sp.add_parser("sfx"); s.add_argument("prompt"); s.add_argument("out"); s.add_argument("--dur", type=float)
    x = p.parse_args()
    {"align": lambda: align(x.voice, x.script), "voice": lambda: voice(x.script, x.out, x.target, x.voice, x.pitch),
     "sfx": lambda: sfx(x.prompt, x.out, x.dur)}[x.cmd]()
