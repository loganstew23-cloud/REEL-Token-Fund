#!/usr/bin/env python3
"""Background music from a real song the user supplies: strip the vocals, make it twice as long, play it at 2x speed.
usage: song_bed.py <song file> <outdir> <duration> [--pitch]   (needs /opt/demucs; see below)
  1. vocals out: demucs htdemucs --two-stems=vocals -> instrumental only (no lyrics, no singing)
  2. twice as long: the instrumental played twice, joined with a 2 s crossfade
  3. 2x speed: atempo 2.0 keeps the key (--pitch: speed AND pitch up, the 'sped up' sound)
  4. fit: trimmed to <duration>, 0.3 s fade in, 2 s fade out -> outdir/music.wav (then scripts/mix_final.sh ducks it under the voice)
install once: python3 -m venv /opt/demucs && /opt/demucs/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
              && /opt/demucs/bin/pip install demucs soundfile"""
import sys, os, subprocess, glob, shutil
a = sys.argv[1:]; song, out, dur = a[0], a[1], float(a[2]); pitch = '--pitch' in a
work = os.path.join(out, '_song'); os.makedirs(work, exist_ok=True)
run = lambda *c: subprocess.run(list(c), check=True)
src = os.path.join(work, 'src.wav'); run('ffmpeg', '-v', 'error', '-y', '-i', song, '-ac', '2', '-ar', '44100', src)
run('/opt/demucs/bin/python', '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-o', work, src)
inst = glob.glob(os.path.join(work, 'htdemucs', '*', 'no_vocals.wav'))[0]
dbl = os.path.join(work, 'double.wav')
run('ffmpeg', '-v', 'error', '-y', '-i', inst, '-i', inst, '-filter_complex', '[0][1]acrossfade=d=2:c1=tri:c2=tri', dbl)
speed = 'asetrate=44100*2,aresample=44100' if pitch else 'atempo=2.0'
run('ffmpeg', '-v', 'error', '-y', '-i', dbl, '-af', f'{speed},atrim=0:{dur},afade=t=in:d=0.3,afade=t=out:st={max(0, dur - 2)}:d=2,aresample=48000',
    os.path.join(out, 'music.wav'))
print('wrote', os.path.join(out, 'music.wav'))
