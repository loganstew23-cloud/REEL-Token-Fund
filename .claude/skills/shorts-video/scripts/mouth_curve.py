"""Mouth opening for every 24 fps frame from a voice.  mouth_curve.py out/<slug>   -> mouth.json {fps, open[], round[]}
Loudness (vowel band) opens the mouth, letter times (ElevenLabs speech to text, cached in chars.json) shut it on m / b / p / f / v and in every gap."""
import sys, json, subprocess, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import eleven
D = pathlib.Path(sys.argv[1]); FPS, SR = 24, 16000; cf = D / 'chars.json'
if not cf.exists():
    with open(D / 'voice.mp3', 'rb') as f: r = eleven.client().speech_to_text.convert(model_id='scribe_v1', file=f, timestamps_granularity='character')
    cf.write_text(json.dumps([[c.text, round(c.start, 3), round(c.end, 3)] for w in r.words if w.type == 'word' for c in (w.characters or [])]))
C = json.loads(cf.read_text())
a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(D / 'voice.mp3'), '-af', 'highpass=f=220,lowpass=f=3200', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], stdout=subprocess.PIPE, check=True).stdout, '<i2') / 32768.
n = int(np.ceil(len(a) / SR * FPS)); T = np.arange(n) / FPS; W = int(.05 * SR); e = np.sqrt(np.convolve(a * a, np.hanning(W) / np.hanning(W).sum(), 'same')); t = np.arange(len(a)) / SR
E = np.interp(T, t, e); ref = np.array([np.percentile(E[max(0, i - 36):i + 36], 92) for i in range(n)]); ref = np.maximum(ref, .35 * np.percentile(E, 95)); o = np.clip((E / ref - .10) / .85, 0, 1) ** .75
rnd = np.zeros(n)
for i, x in enumerate(T):
    k = [c for c in C if c[1] <= x < c[2]]; ch = k[0][0].lower() if k else ' '
    if ch in 'ouw': rnd[i] = 1
o = np.convolve(np.pad(o, 1, 'edge'), [.2, .6, .2], 'valid')
say = [c for c in C if c[0].isalpha()]
for i, x in enumerate(T):                                                        # shut in pauses
    if not any(c[1] - .03 <= x <= c[2] + .05 for c in say): o[i] = 0
for c in say:
    if c[0].lower() in 'mbp' or c[0].lower() in 'fv':
        i = int(round((c[1] + c[2]) / 2 * FPS))
        if i < n: o[i] = min(o[i], .02 if c[0].lower() in 'mbp' else .15)
rnd = np.convolve(np.pad(rnd, 1, 'edge'), [.25, .5, .25], 'valid')
(D / 'mouth.json').write_text(json.dumps(dict(fps=FPS, open=[round(float(v), 3) for v in o], round=[round(float(v), 2) for v in rnd])))
print(n, 'frames, mean open', o.mean().round(2), 'shut', (o < .05).mean().round(2)); print(''.join(' .:-=+*#%@'[int(v * 9.99)] for v in o[:240]))
