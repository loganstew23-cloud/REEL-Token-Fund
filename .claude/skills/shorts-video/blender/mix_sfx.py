#!/usr/bin/env python3
"""Mix voice + SFX timeline for a Short: out/<slug>/sfx.json [{sfx, t, vol}] (files in out/<slug>/sfx/<name>.mp3).
SFX bus is soft-limited and side-chain ducked under the voice, then everything is normalised to -14 LUFS -> mix.wav.
usage: python3 mix_sfx.py out/<slug>   (assemble.py uses mix.wav instead of voice.mp3 when it exists)"""
import json, os, subprocess, sys
D = os.path.abspath(sys.argv[1]); T = json.load(open(os.path.join(D, 'sfx.json')))
voice = os.path.join(D, 'voice.mp3')
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]))
args = ['ffmpeg', '-v', 'error', '-y', '-i', voice]; fl = []
for i, e in enumerate(T, 1):
    args += ['-i', os.path.join(D, 'sfx', e['sfx'] + '.mp3')]
    ms = int(e['t'] * 1000)
    fl.append(f"[{i}]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=9000,afade=t=in:d=0.02,volume={e['vol']},adelay={ms}|{ms}[s{i}]")
n = len(T)
fl.append(''.join(f'[s{i}]' for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0:duration=longest,alimiter=limit=0.7[bus]")
fl.append("[0]aformat=sample_rates=48000:channel_layouts=stereo,asplit[v][vk]")
fl.append("[bus][vk]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=250[duck]")
fl.append(f"[v][duck]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{dur:.3f}[out]")
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', os.path.join(D, 'mix.wav')]
subprocess.run(args, check=True); print('wrote', os.path.join(D, 'mix.wav'), f'{dur:.2f} s, {n} sfx')
