#!/usr/bin/env python3
"""Pace a straight-read voiceover and make caption word stamps without a speech model.
Splits the audio at its pauses (ffmpeg silencedetect), maps each speech chunk to one script line,
inserts the beat gap you ask for after it, and spreads that line's words over the chunk by letter count.

usage: pace_voice.py <raw.mp3|wav> <lines.txt> <outdir> [--noise -35] [--min 0.12] [--tight 0.2]
--tight S: trim every natural pause down to at most S seconds (removes dead air), then add the beat gaps from lines.txt.
lines.txt: one speech chunk per line as  "<gap seconds> | <text>"  (gap = silence added after it).
Run once with a wrong line count: it prints the detected chunks so you can split/merge lines to match.
Writes outdir/voice.wav, outdir/words.json ([{word,start,end,brk?}]) and outdir/segs.json.
(Cloud sessions can't download Whisper models; with network access, real word stamps are better.)"""
import json, re, subprocess, sys
args = sys.argv[1:]
raw, lines_f, out = args[:3]
noise = args[args.index('--noise') + 1] if '--noise' in args else '-35'
mind = args[args.index('--min') + 1] if '--min' in args else '0.12'
tight = float(args[args.index('--tight') + 1]) if '--tight' in args else None
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', f'silencedetect=noise={noise}dB:d={mind}', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = []  # (start, end) of silences
for i, e in enumerate(en): s = st[i] if i < len(st) else 0.0; sil.append((s if s < e else 0.0, e))
if len(st) > len(en): sil.append((st[-1], dur))
speech, cur = [], 0.0
for s, e in sorted(sil):
    if s > cur + 0.05: speech.append((cur, s))
    cur = max(cur, e)
if cur < dur - 0.05: speech.append((cur, dur))
lines = [l.split('|', 1) for l in open(lines_f, encoding='utf-8').read().splitlines() if l.strip()]
lines = [(float(g), t.strip()) for g, t in lines]
if len(lines) != len(speech):
    print(f'{len(speech)} speech chunks detected, {len(lines)} lines given. Chunks:')
    for a, b in speech: print(f'  {a:6.2f}-{b:6.2f}')
    sys.exit(1)
cuts = [0.0] + [(speech[i][1] + speech[i + 1][0]) / 2 for i in range(len(speech) - 1)] + [dur]
parts, words, segs, t = [], [], [], 0.0
for i, ((s, e), (gap, txt)) in enumerate(zip(speech, lines)):
    a, b = cuts[i], cuts[i + 1]
    if tight is not None: a, b = max(a, s - tight / 2), min(b, e + tight / 2)
    off = t - a
    parts.append(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={max(0, b - a - 0.08):.3f}:d=0.08,apad=pad_dur={gap}[p{i}]')
    ws = txt.split(); wt = [max(2, len(w.strip('.,?!'))) for w in ws]; tot = sum(wt); c = s
    for w, k in zip(ws, wt):
        d = (e - s) * k / tot; word = w.strip('.,?!').replace('...', '')
        if word: words.append({'word': word, 'start': round(c + off, 3), 'end': round(c + d + off, 3), **({'brk': True} if w[-1] in '.,?!' else {})})
        c += d
    segs.append({'i': i, 'text': txt, 'start': round(s + off, 3), 'end': round(e + off, 3)}); t += (b - a) + gap
fc = ';'.join(parts) + ';' + ''.join(f'[p{i}]' for i in range(len(lines))) + f'concat=n={len(lines)}:v=0:a=1[o]'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-filter_complex', fc, '-map', '[o]', '-ar', '44100', '-ac', '1', f'{out}/voice.wav'], check=True)
json.dump(words, open(f'{out}/words.json', 'w'), indent=0); json.dump(segs, open(f'{out}/segs.json', 'w'), indent=0)
print(f'total {t:.2f}s'); [print(f"{g['start']:6.2f}-{g['end']:6.2f} {g['text']}") for g in segs]
