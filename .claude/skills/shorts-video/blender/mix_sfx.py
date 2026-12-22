#!/usr/bin/env python3
"""Mix voice + SFX timeline for a Short: out/<slug>/sfx.json [{sfx, t, vol}] (files in out/<slug>/sfx/<name>.mp3).
SFX bus is soft-limited and side-chain ducked under the voice, then everything is normalised to -14 LUFS -> mix.wav.
Quiet mode (user 2026-12-22: few effects, never loud): give events "db" (loudest 0.4 s of the clip, in dBFS; beds about -34, accents about -26)
instead of "vol", plus optional "dur", "fi", "fo" (length and fades, s) and "ss" (start inside the clip). Levels are
measured above 150 Hz, so they match what a phone speaker plays; prompt for midrange, bass-only clips are silent on phones. Then the voice keeps its own level (no loudnorm).
usage: python3 mix_sfx.py out/<slug>   (assemble.py uses mix.wav instead of voice.mp3 when it exists; sfx_only.wav = the effects alone, for level checks)"""
import json, os, subprocess, sys
D = os.path.abspath(sys.argv[1]); T = json.load(open(os.path.join(D, 'sfx.json')))
voice = os.path.join(D, 'voice.mp3')
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]))
quiet = any('db' in e for e in T)
def gain(e):
    if 'db' not in e: return e['vol']
    import numpy as np
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'sfx', e['sfx'] + '.mp3'), '-ac', '1', '-ar', '16000', '-af', 'highpass=f=150,lowpass=f=7000', '-ss', str(e.get('ss', 0)), '-t', str(e.get('dur', 60)), '-f', 'f32le', '-'])
    x = np.frombuffer(raw, 'f4'); k = 6400; r = max(np.sqrt((x[i:i + k] ** 2).mean()) for i in range(0, max(1, len(x) - k), 1600))
    return round(float(10 ** (e['db'] / 20) / max(r, 1e-5)), 4)
args = ['ffmpeg', '-v', 'error', '-y', '-i', voice]; fl = []
for i, e in enumerate(T, 1):
    args += ['-i', os.path.join(D, 'sfx', e['sfx'] + '.mp3')]
    ms = int(e['t'] * 1000); d = e.get('dur'); fo = e.get('fo', .3)
    trim = f"highpass=f=90,atrim={e.get('ss', 0)}:{e.get('ss', 0) + d},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, d - fo):.3f}:d={fo}," if d else ''
    fl.append(f"[{i}]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=9000,{trim}afade=t=in:d={e.get('fi', .02)},volume={gain(e)},adelay={ms}|{ms}[s{i}]")
n = len(T)
fl.append(''.join(f'[s{i}]' for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0:duration=longest,alimiter=limit=0.7{':level=0' if quiet else ''}[bus]")
fl.append("[0]aformat=sample_rates=48000:channel_layouts=stereo,asplit[v][vk]")
fl.append("[bus][vk]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=250,asplit[duck][solo]")
fl.append(f"[v][duck]amix=inputs=2:normalize=0:duration=first,{'alimiter=limit=0.84:level=0' if quiet else 'loudnorm=I=-14:TP=-1.5:LRA=11'},atrim=0:{dur:.3f}[out]")
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', os.path.join(D, 'mix.wav'), '-map', '[solo]', '-t', f'{dur:.3f}', '-ar', '48000', os.path.join(D, 'sfx_only.wav')]
subprocess.run(args, check=True); print('wrote', os.path.join(D, 'mix.wav'), f'{dur:.2f} s, {n} sfx')
