"""Beat-locked loop: beatloop.py <in.wav> <out.wav> <duration> [--phrase 16]
Finds the beats (librosa), cuts the track from its first beat to the last whole phrase (default 16 beats = 4 bars),
and tiles that piece end to end with a 20 ms crossfade until <duration>, so the beat never skips at the loop seam and the
music plays to the last frame (only a 0.25 s tail fade against clicks). Run with /opt/demucs/bin/python (has librosa)."""
import sys, numpy as np, librosa, soundfile as sf
a = sys.argv[1:]; src, out, dur = a[0], a[1], float(a[2])
PH = int(a[a.index('--phrase') + 1]) if '--phrase' in a else 16
y, sr = librosa.load(src, sr=44100, mono=False)
y = np.atleast_2d(y)
tempo, beats = librosa.beat.beat_track(y=librosa.to_mono(y), sr=sr, units='samples', trim=False)   # trim=True skipped the first 40 s
tempo = float(np.atleast_1d(tempo)[0])
if len(beats) < PH + 1: PH = 4
n = ((len(beats) - 1) // PH) * PH                       # whole phrases only
b0, b1 = int(beats[0]), int(beats[n])
seg = y[:, b0:b1]
xf = int(0.02 * sr); need = int(dur * sr) + xf
outbuf = seg.copy()
ramp = np.linspace(0, 1, xf)
while outbuf.shape[1] < need:
    head = outbuf[:, -xf:] * (1 - ramp) + seg[:, :xf] * ramp
    outbuf = np.concatenate([outbuf[:, :-xf], head, seg[:, xf:]], axis=1)
outbuf = outbuf[:, :int(dur * sr)]
t = int(0.25 * sr); outbuf[:, -t:] *= np.linspace(1, 0, t)
t = int(0.02 * sr); outbuf[:, :t] *= np.linspace(0, 1, t)
sf.write(out, outbuf.T, sr)
print(f'tempo {tempo:.1f} bpm, loop {b0 / sr:.2f}-{b1 / sr:.2f} s ({n} beats = {n // 4} bars), {dur:.2f} s out')
