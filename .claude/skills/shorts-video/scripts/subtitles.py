#!/usr/bin/env python3
"""Burn word-timed Shorts subtitles onto a finished video (only when the user asks for subtitles).

  subtitles.py out/<slug> [in.mp4] [out.mp4]      # default: short_phone.mp4 -> short_phone_subs.mp4

Words come from script.md "## Narration" (exact spelling), timed by ElevenLabs word timestamps of voice.mp3.
Style: 2-3 word chunks, Inter ExtraBold, white with thick black outline, the spoken word turns yellow, small pop-in;
placed low (bottom of text ~80% down), just above the Shorts title/button zone.
CRF=20 (env) makes a smaller, phone-friendly file that still looks sharp (default 17).
STYLE=word (env): one word at a time, lowercase, yellow with a thick black outline, small pop-in, lower middle
(the look of the user's Roblox-style reference video, first used in out/we-never-leave-the-boat).
STYLE=slight (env): 2-3 words at a time, small white text with a thin dark edge, sentence case, low; "slight but noticable" (PIGEON series).
"""
import difflib, os, re, subprocess, sys, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eleven as E

D = pathlib.Path(sys.argv[1]).resolve()
src = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else D / 'short_phone.mp4'
dst = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else D / 'short_phone_subs.mp4'

narr = E.section((D / 'script.md').read_text(), 'Narration')
with open(D / 'voice.mp3', 'rb') as f:
    r = E.client().speech_to_text.convert(model_id='scribe_v1', file=f, timestamps_granularity='word')
heard = [w for w in r.words if w.type == 'word']
htok, htime = [], []
for w in heard:
    for t in E.norm(w.text): htok.append(t); htime.append((w.start, w.end))

# script words (display text) -> normalised tokens -> heard times
words = [w for w in re.split(r'\s+', narr.replace('\n', ' ')) if w]
wtok = [E.norm(w) for w in words]
flat = [(i, t) for i, ts in enumerate(wtok) for t in ts]
sm = difflib.SequenceMatcher(None, [t for _, t in flat], htok, autojunk=False)
amap = {a + k: b + k for a, b, n in sm.get_matching_blocks() for k in range(n)}
times = [None] * len(words)
for k, (i, _) in enumerate(flat):
    if k in amap:
        s, e = htime[amap[k]]
        times[i] = (s, e) if times[i] is None else (times[i][0], e)
known = [i for i, t in enumerate(times) if t]
i = 0
while i < len(times):                               # runs of unmatched words ("four hundred" heard as "400"): share what was heard there evenly
    if times[i]: i += 1; continue
    n = i
    while n < len(times) and times[n] is None: n += 1
    lo = times[i - 1][1] if i else 0.0; hi = times[n][0] if n < len(times) else lo + 0.3 * (n - i)
    gap = [t for t in htime if t[0] >= lo - 0.01 and t[1] <= hi + 0.01]
    if gap: lo, hi = gap[0][0], gap[-1][1]
    step = max((hi - lo) / (n - i), 0.12)
    for k in range(i, n): times[k] = (lo + (k - i) * step, lo + (k - i + 1) * step)
    i = n

# chunks: 2-3 words, break after punctuation, max ~16 characters
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    txt = ' '.join(words[j] for j in cur)
    if len(cur) == 3 or re.search(r'[.,!?;:"”]$', w) or len(txt) > 13:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

def ts(t):
    t = max(0.0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
def clean(w): return w.replace('{', '').replace('}', '').upper()

WORD = os.environ.get('STYLE') == 'word'; SLIGHT = os.environ.get('STYLE') == 'slight'
if WORD:
    chunks = [[i] for i in range(len(words))]
ev = []
for c, idx in enumerate(chunks):
    if WORD:
        wi = idx[0]; s = times[wi][0]; e = times[wi + 1][0] if wi + 1 < len(words) else times[wi][1] + 0.4
        e = min(e, times[wi][1] + 0.5)
        ev.append(f'Dialogue: 0,{ts(s)},{ts(e)},S,,0,0,0,,' + r'{\fscx80\fscy80\t(0,70,\fscx100\fscy100)}' + re.sub(r'[^\w\'°-]', '', words[wi]).lower())
        continue
    c_end = times[chunks[c + 1][0]][0] if c + 1 < len(chunks) else times[idx[-1]][1] + 0.4
    c_end = min(c_end, times[idx[-1]][1] + 0.6)
    if SLIGHT:
        ev.append(f'Dialogue: 0,{ts(times[idx[0]][0])},{ts(c_end)},S,,0,0,0,,' + r'{\fad(60,40)}' + ' '.join(words[j] for j in idx).replace('{', '').rstrip(',.;:')); continue
    for k, wi in enumerate(idx):                     # one event per spoken word: that word yellow
        s = times[wi][0]
        e = times[idx[k + 1]][0] if k + 1 < len(idx) else c_end
        pop = r'{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}' if k == 0 else ''
        txt = ' '.join((r'{\c&H00E5FF&}' + clean(words[j]) + r'{\c&HFFFFFF&}') if j == wi else clean(words[j]) for j in idx)
        ev.append(f'Dialogue: 0,{ts(s)},{ts(e)},S,,0,0,0,,{pop}{txt}')

ass = D / 'renders' / 'tmp' / 'subs.ass'
ass.write_text('\n'.join([
    '[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 0', '',
    '[V4+ Styles]',
    'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
    ('Style: S,Inter ExtraBold,78,&H0028E6FF,&H0028E6FF,&H00000000,&H00000000,1,0,0,0,100,100,1,0,1,6,0,2,80,80,520,1' if WORD else
     'Style: S,Inter SemiBold,60,&H00FFFFFF,&H00FFFFFF,&H00201810,&H70000000,1,0,0,0,100,100,0,0,1,3.5,1.5,2,90,90,400,1' if SLIGHT else
     'Style: S,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,1,0,1,7,3,2,80,80,400,1'), '',
    '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'] + ev) + '\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vf', f'ass={ass}', '-c:v', 'libx264', '-preset', 'slow',
                '-crf', os.environ.get('CRF', '17'), '-pix_fmt', 'yuv420p', '-c:a', 'copy', str(dst)], check=True)
print(f'wrote {dst}  ({len(chunks)} chunks, {len(words) - len(known)} of {len(words)} words untimed)')
