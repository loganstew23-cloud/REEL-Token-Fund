#!/usr/bin/env python3
"""Clear up a boxy / muffled ("puffy") voice take; same length, same timing.
  voice_clear.py <raw.mp3> <out.mp3> [--lufs -16] [--strength 0.9] [--cut 7300]
1. EQ towards the average tone of 7 delivered voices (REF, third octaves, dB of the total), moves limited to -7..+12 dB
2. --cut: where the take's own highs stop; above it, the 3.6 kHz-wide band just below is copied up at REF level (0 = off)
3. hiss guard: a frame's 5-16 kHz may not go over its loudest-1% limit in the good voices; then level + limiter."""
import argparse, subprocess, numpy as np
FC = [63 * 2 ** (i / 3) for i in range(25)]
REF = [-26.9, -16.8, -11.3, -10.5, -11.6, -10.5, -9.8, -11.5, -11, -11.2, -12.9, -14.9, -15.9, -15.4, -16.1, -18.1, -18.5, -19.6, -18.2, -17.3, -18.7, -19.8, -20.9, -24.5, -38.4]
SR, N, H = 48000, 2048, 512
W = np.sqrt(np.hanning(N + 1)[:N]); FR = np.fft.rfftfreq(N, 1 / SR)
def load(f): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), 'f4').astype(float)
def stft(x): y = np.pad(x, (N, 2 * N)); return np.array([np.fft.rfft(y[i:i + N] * W) for i in range(0, len(y) - N, H)])
def istft(S, n):
    y = np.zeros(len(S) * H + N)
    for i, s in enumerate(S): y[i * H:i * H + N] += np.fft.irfft(s) * W
    return y[N:N + n] / (N / H / 2)
def third(x):
    n = 8192; w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR)
    F = np.array([np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2 for i in range(0, len(x) - n, 2048)]); t = F.sum(1); m = F[t > t.max() * 1e-3].mean(0)
    return np.array([10 * np.log10(m[(fr >= c / 2 ** (1 / 6)) & (fr < c * 2 ** (1 / 6))].sum() / m.sum() + 1e-12) for c in FC])
def main():
    p = argparse.ArgumentParser(); p.add_argument('raw'); p.add_argument('out'); p.add_argument('--lufs', type=float, default=-16)
    p.add_argument('--strength', type=float, default=.9); p.add_argument('--cut', type=float, default=7300); a = p.parse_args()
    x = load(a.raw); S = stft(x); g = np.zeros(len(FC)); lf = np.log2(np.maximum(FR, 20)); lc = np.log2(FC); ok = np.array([100 < c < (a.cut or 16000) * .95 for c in FC])
    for _ in range(4):                                         # a few passes: the bands leak into each other
        d = np.array(REF) - third(istft(S * 10 ** (np.interp(lf, lc[ok], g[ok]) / 20), len(x))); d -= d[ok].mean()
        g[ok] = np.clip(g[ok] + d[ok] * a.strength * .7, -7, 12)
    E = 10 ** (np.interp(lf, lc[ok], g[ok]) / 20) * np.clip((FR - 40) / 45, 0, 1); S = S * E
    if a.cut:
        c = int(a.cut / SR * N); w = int(3600 / SR * N) // 4 * 4;  # multiple of N/H, else the copied frames cancel
        fade = np.clip((np.arange(len(FR)) - c + 6) / 12, 0, 1); T = S * (1 - fade)
        for k in range(1, 4):                                  # copy 1 patches cut..cut+3.6k, copy 2 the next, ...
            lo = c + (k - 1) * w; hi = min(lo + w, len(FR)); T[:, lo:hi] += S[:, c - w:c][:, :hi - lo] * fade[lo:hi]
        src = (np.abs(S[:, c - w:c]) ** 2).mean(); tot = (np.abs(S) ** 2).sum(1).mean()
        dens = np.array([10 ** (r / 10) / (FC[i] * .2316) for i, r in enumerate(REF)]) * tot * SR / N   # wanted power per bin
        want = np.exp(np.interp(lf, lc, np.log(dens)))
        tilt = np.sqrt(want / src) * 10 ** (-1.5 / 20); T[:, c - 6:] *= np.where(np.arange(c - 6, len(FR)) < c, 1, np.minimum(tilt[c - 6:], 1)); S = T
    P = np.abs(S) ** 2; hf = P[:, (FR > 5000) & (FR < 16000)].sum(1); lim = 1.0 * P.sum(1)[P.sum(1) > P.sum(1).max() * 1e-3].mean()
    q = np.minimum(1, np.sqrt(lim / np.maximum(hf, 1e-12))); q = np.convolve(np.pad(q, 1, 'edge'), [.25, .5, .25], 'valid')
    S = S * np.where(FR > 4500, q[:, None], 1); print('EQ dB', dict(zip([round(c) for c in FC], g.round(1).tolist()))); print(f'hiss guard on {(q < .97).mean() * 100:.1f}% of frames')
    y = istft(S, len(x)).astype('f4').tobytes(); src = ['ffmpeg', '-hide_banner', '-nostats', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']
    r = subprocess.run(src + ['-af', 'ebur128', '-f', 'null', '-'], input=y, capture_output=True).stderr.decode(); I = float(r.split('I:')[-1].split()[0])
    subprocess.run(src + ['-v', 'error', '-af', f'volume={a.lufs - I:.2f}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=0:latency=1,aresample=48000,apad=whole_len={len(x)},atrim=end_sample={len(x)}', '-ar', str(SR), '-b:a', '192k', a.out], input=y, check=True)
    print(f'{I:.1f} -> {a.lufs} LUFS, {len(x) / SR:.3f} s')
if __name__ == '__main__': main()
