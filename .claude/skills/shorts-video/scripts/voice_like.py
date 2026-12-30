#!/usr/bin/env python3
"""Plain voice take -> the tone and level of the voice the user likes (pigeon-03, dog park).
  voice_like.py <plain.mp3> <out.wav|mp3> [--ref out/pigeon-03/voice.mp3] [--tempo 1.0] [--max 3]
Only a gentle linear-phase EQ (at most +-3 dB per third octave) + one level change + peak limiter. No copied highs, no gate, no hiss guard: those made pigeon-06 sound muffled."""
import argparse, os, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voice_clear as V
def lufs(f): return float(subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('I:')[-1].split()[0])
p = argparse.ArgumentParser(); p.add_argument('raw'); p.add_argument('out'); p.add_argument('--ref', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../out/pigeon-03/voice.mp3')); p.add_argument('--tempo', type=float, default=1); p.add_argument('--max', type=float, default=3); a = p.parse_args()
R, x = V.third(V.load(a.ref)), V.third(V.load(a.raw)); ok = [i for i, c in enumerate(V.FC) if 90 < c < 13000]; d = np.clip(np.convolve(np.pad(R - x, 1, 'edge'), [.2, .6, .2], 'valid'), -a.max, a.max)
eq = ';'.join(f'entry({V.FC[i]:.0f},{d[i]:.2f})' for i in ok); t = f'atempo={a.tempo},' if a.tempo != 1 else ''; tmp = a.out + '.tmp.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.raw, '-af', f"{t}aresample=48000,firequalizer=gain_entry='{eq}':zero_phase=1", '-ac', '1', '-c:a', 'pcm_f32le', tmp], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'volume={lufs(a.ref) - lufs(tmp):.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=0:latency=1', '-ar', '48000'] + (['-c:a', 'pcm_s16le'] if a.out.endswith('wav') else ['-b:a', '256k']) + [a.out], check=True); os.remove(tmp)
print('EQ dB', {round(V.FC[i]): round(float(d[i]), 1) for i in ok}); print('level', lufs(a.out), 'like', lufs(a.ref))
