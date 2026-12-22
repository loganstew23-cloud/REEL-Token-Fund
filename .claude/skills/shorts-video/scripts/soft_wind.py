#!/usr/bin/env python3
"""Whistle-free wind for quiet SFX beds (AI wind clips often hide a thin whistle or a mains-like hum).
usage: soft_wind.py <out.mp3> <dur s> <lo Hz> <hi Hz> [swell s = 0 (one rise and fall)] [seed]
  rushing air: 250 1800    hollow, eerie canyon wind: 180 700 with swell 2.6"""
import subprocess, sys
import numpy as np
out, dur, lo, hi = sys.argv[1], *map(float, sys.argv[2:5])
swell = float(sys.argv[5]) if len(sys.argv) > 5 else 0; seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
SR = 44100; n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(seed); ch = []
def band(x, a, b):                                                    # smooth band-pass (no scipy needed)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1); return np.fft.irfft(np.fft.rfft(x) / np.sqrt((1 + (a / f) ** 4) * (1 + (f / b) ** 4)), len(x))
for c in range(2):
    x = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); x[1:] /= np.sqrt(f[1:]); x = np.fft.irfft(x, n)      # pink noise
    dark = band(x, lo, (lo * hi) ** .5); bright = band(x, lo, hi)
    k = .5 - .5 * np.cos(2 * np.pi * t / swell + c * .5) if swell else np.sin(np.pi * t / dur) ** .7                                 # 0..1 gust, opens up as it swells
    g = np.interp(t, np.arange(0, dur + .5, .25), .85 + .15 * rng.random(int((dur + .5) / .25) + 1)[:len(np.arange(0, dur + .5, .25))])
    ch.append((dark / dark.std() * (1 - k) + bright / bright.std() * k) * (.35 + .65 * k) * g)
y = np.stack(ch, 1); y = y / abs(y).max() * .8
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', '192k', out], input=y.astype('f4').tobytes(), check=True); print(out)
