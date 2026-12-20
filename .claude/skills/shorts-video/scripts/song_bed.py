#!/usr/bin/env python3
"""Background music from a real song the user supplies: strip the vocals, make it twice as long, play it at 2x speed.
usage: song_bed.py <song file> <outdir> <duration> [--first 60] [--start 0] [--speed 2] [--beatloop] [--pitch] [--lufs -27]
  (vocals come out first: the separator works best on the song at its real speed; the result is the same)   (needs /opt/demucs; see below)
  1. vocals out: demucs htdemucs --two-stems=vocals -> instrumental only (no lyrics, no singing)
  2. twice as long: the instrumental played twice, joined with a 2 s crossfade
  3. 2x speed: atempo 2.0 keeps the key (--pitch: speed AND pitch up, the 'sped up' sound)
  4. fit: trimmed to <duration>, 0.3 s fade in, 2 s fade out, ONE linear gain to --lufs -> outdir/music.wav
  5. mix: DUCK=0 scripts/mix_final.sh <outdir> <duration>  (steady music, never dips when the voice talks)
install once: python3 -m venv /opt/demucs && /opt/demucs/bin/pip install torch torchaudio demucs soundfile
              (PyPI; the pytorch.org wheel host may be blocked)"""
import sys, os, subprocess, glob, shutil
a = sys.argv[1:]; song, out, dur = a[0], a[1], float(a[2]); pitch = '--pitch' in a
FIRST = float(a[a.index('--first') + 1]) if '--first' in a else None   # use only the song's first N seconds
START = float(a[a.index('--start') + 1]) if '--start' in a else 0.0    # skip leading silence (e.g. a screen recording)
LUFS = float(a[a.index('--lufs') + 1]) if '--lufs' in a else -27.0     # steady level, ~11 LU under a -16 LUFS voice
work = os.path.join(out, '_song'); os.makedirs(work, exist_ok=True)
run = lambda *c: subprocess.run(list(c), check=True)
src = os.path.join(work, 'src.wav'); run('ffmpeg', '-v', 'error', '-y', '-ss', str(START), '-i', song, *(['-t', str(FIRST)] if FIRST else []), '-ac', '2', '-ar', '44100', src)
run('/opt/demucs/bin/python', '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-o', work, src)
inst = glob.glob(os.path.join(work, 'htdemucs', '*', 'no_vocals.wav'))[0]
dbl = os.path.join(work, 'double.wav')
run('ffmpeg', '-v', 'error', '-y', '-i', inst, '-i', inst, '-filter_complex', '[0][1]acrossfade=d=2:c1=tri:c2=tri', dbl)
SPD = float(a[a.index('--speed') + 1]) if '--speed' in a else 2.0      # 1 = real speed
speed = 'anull' if SPD == 1 else (f'asetrate=44100*{SPD},aresample=44100' if pitch else f'atempo={SPD}')
sped = os.path.join(work, 'sped.wav'); run('ffmpeg', '-v', 'error', '-y', '-i', dbl, '-af', speed, sped)
blen = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
while blen(sped) < dur + 0.5:   # source too short for the video: loop it back to its start with a 1 s crossfade
    lp = os.path.join(work, 'loop.wav'); run('ffmpeg', '-v', 'error', '-y', '-i', sped, '-i', sped, '-filter_complex', '[0][1]acrossfade=d=1:c1=tri:c2=tri', lp); os.replace(lp, sped)
fit = os.path.join(work, 'fit.wav')
if '--beatloop' in a:   # loop whole phrases from the first beat: same beat start to end, no fade-out (user 2026-12-14)
    one = os.path.join(work, 'one.wav'); run('ffmpeg', '-v', 'error', '-y', '-i', inst, '-af', speed, one)
    bl = os.path.join(work, 'bl.wav'); run('/opt/demucs/bin/python', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beatloop.py'), one, bl, str(dur))
    run('ffmpeg', '-v', 'error', '-y', '-i', bl, '-af', 'aresample=48000', fit)
else:
    run('ffmpeg', '-v', 'error', '-y', '-i', sped, '-af', f'atrim=0:{dur},afade=t=in:d=0.3,afade=t=out:st={max(0, dur - 2)}:d=2,aresample=48000', fit)
# ONE steady level: measure the integrated loudness, then a single linear gain to LUFS (no riding / ducking anywhere)
import json, re
meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', fit, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(json.loads(re.findall(r'\{[^{}]*\}', meas)[-1])['input_i'])
gain = LUFS - I
run('ffmpeg', '-v', 'error', '-y', '-i', fit, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.7:level=false', os.path.join(out, 'music.wav'))
print(f'music {I:.1f} LUFS -> {LUFS} LUFS (gain {gain:+.1f} dB)')
print('wrote', os.path.join(out, 'music.wav'))
