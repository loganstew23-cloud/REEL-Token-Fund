#!/usr/bin/env python3
"""Assemble the Short: renders/tmp/shotNN/f_####.jpg (24 real fps from render_anim; env FPS=12 for old on-twos renders) -> 1080x1920 24 fps clips cut to each shot's exact
voice span (shots.json cut_in..cut_out) -> one MP4 with voice.mp3. Missing shots become a black placeholder (reported).
usage: python3 assemble.py out/<slug> [out.mp4]"""
import json, os, subprocess, sys, glob, concurrent.futures as cf
FPS = int(os.environ.get('FPS', 24))   # rate the frames were rendered at; output is always 24 (never 30: 12->30 judders)
# LOWRES=1 (low-poly look, lowpoly.py): glow + vignette + 6-bit colour at render size, then nearest-neighbour upscale (crunchy pixels)
LOWRES = os.environ.get('LOWRES') == '1'
POST = ("format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/1',gblur=sigma=9[g];[a][g]blend=all_mode=screen:all_opacity=0.55,vignette=PI/5,"
        "lutrgb=r='bitand(val\\,252)':g='bitand(val\\,252)':b='bitand(val\\,252)',scale=1080:1920:flags=neighbor,format=yuv420p,")

D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()     # out/<slug>
shots = json.load(open(os.path.join(D, 'shots.json')))
tmp = os.path.join(D, 'renders', 'tmp'); os.makedirs(tmp, exist_ok=True)
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'short_phone.mp4')
clips, missing, jobs = [], [], []
for i, s in enumerate(shots, 1):
    dur = s['cut_out'] - s['cut_in']
    frames = sorted(glob.glob(os.path.join(tmp, f'shot{i:02d}', 'f_*.jpg')))
    if any(os.path.getsize(f) == 0 for f in frames): frames = []      # still rendering (empty placeholders): treat as missing
    clip = os.path.join(tmp, f'clip{i:02d}.mp4')
    if frames:
        first = int(os.path.basename(frames[0])[2:6])
        vf = (POST if LOWRES else "scale=1080:1920:flags=lanczos,") + f"fps=24,tpad=stop_mode=clone:stop_duration={dur:.3f},trim=duration={dur:.3f},setpts=PTS-STARTPTS"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-start_number', str(first), '-i', os.path.join(tmp, f'shot{i:02d}', 'f_%04d.jpg'),
               '-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', clip]
    else:
        missing.append(i)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=black:s=1080x1920:r=24:d={dur:.3f}', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', clip]
    clips.append(clip); tag = clip + '.src'; src = ' '.join(cmd) + ''.join(f' {f}:{os.path.getsize(f)}:{os.stat(f).st_mtime_ns}' for f in frames)
    if not (os.path.exists(clip) and os.path.exists(tag) and open(tag).read() == src): jobs.append((cmd, tag, src))      # a clip whose frames and length did not change is kept
def encode(j): subprocess.run(j[0], check=True); open(j[1], 'w').write(j[2])
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(encode, jobs))
lst = os.path.join(tmp, 'clips.txt'); open(lst, 'w').write(''.join(f"file '{c}'\n" for c in clips))
audio = os.path.join(D, 'mix.wav') if os.path.exists(os.path.join(D, 'mix.wav')) else os.path.join(D, 'voice.mp3')   # mix_sfx.py output wins
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', audio,
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]))
print(f'wrote {out}  {d:.2f} s' + (f'  MISSING shots (black): {missing}' if missing else ''))
