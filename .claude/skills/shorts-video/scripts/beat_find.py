#!/usr/bin/env python3
"""Beat grid of a song (numpy + ffmpeg only). usage: beat_find.py <song> <out.json> [start s] [length s]  -> {bpm, first, beats[], drop}
Steady tempo is assumed: best comb over the kick/onset curve, then tempo + phase refined together. `drop` = beat with the biggest jump in loudness (s)."""
import sys, json, subprocess, numpy as np
def onset(x, sr=22050, hop=128, n=1024):
    F = np.lib.stride_tricks.sliding_window_view(np.pad(x, (n // 2, n // 2)), n)[::hop] * np.hanning(n); S = np.log1p(50 * np.abs(np.fft.rfft(F, axis=1))); f = np.fft.rfftfreq(n, 1 / sr)
    d = np.maximum(0, np.diff(S, axis=0, prepend=S[:1])); o = 2 * d[:, f < 160].mean(1) + d.mean(1); return np.maximum(0, o - np.convolve(o, np.ones(150) / 150, 'same')), sr / hop
def find(x, sr=22050):
    o, r = onset(x, sr); T = len(o) / r; o = np.convolve(o, np.hanning(9) / 4, 'same')
    def score(bpm, k=48):
        p = 60 / bpm; ph = np.arange(k) * p / k; t = ph[:, None] + np.arange(int(T / p) - 1) * p; v = np.interp(t, np.arange(len(o)) / r, o).mean(1); i = v.argmax(); return v[i] / v.mean() * np.exp(-.5 * (np.log2(bpm / 120) / .9) ** 2), ph[i]
    c = max(np.arange(70, 180, .1), key=lambda b: score(b)[0]); b = max(np.arange(c - .12, c + .12, .01), key=lambda b: score(b, 160)[0]); return float(b), float(score(b, 160)[1])
if __name__ == '__main__':
    a = sys.argv; cut = (['-ss', a[3]] if len(a) > 3 else []) + (['-t', a[4]] if len(a) > 4 else [])
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *cut, '-i', a[1], '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    b, f = find(x); beats = np.arange(f, len(x) / 22050, 60 / b); e = [float(np.sqrt((x[int(t * 22050):int((t + 240 / b) * 22050)] ** 2).mean() + 1e-9)) for t in beats[:-5]]; j = max(range(4, len(e) - 1), key=lambda i: e[i] - e[i - 4]); json.dump(dict(bpm=round(b, 2), first=round(f, 3), drop=round(float(beats[j]), 3), beats=[round(float(t), 3) for t in beats]), open(a[2], 'w')); print(f'{b:.2f} bpm, first beat {f:.3f} s, drop {beats[j]:.2f} s')
