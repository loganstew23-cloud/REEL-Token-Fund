#!/usr/bin/env python3
"""words.py out/<slug>   voice.mp3 -> words.json [{w,s,e}] + words_by_shot.txt (each word @ its 12 fps key frame inside its shot; needs shots.json)."""
import json, sys, pathlib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eleven as E
D = pathlib.Path(sys.argv[1])
with open(D / 'voice.mp3', 'rb') as f: r = E.client().speech_to_text.convert(model_id='scribe_v1', file=f, timestamps_granularity='word')
W = [dict(w=w.text, s=round(w.start, 2), e=round(w.end, 2)) for w in r.words if w.type == 'word']
json.dump(W, open(D / 'words.json', 'w'), indent=0)
out = []
for i, s in enumerate(json.load(open(D / 'shots.json')), 1):
    a, b = s['cut_in'], s['cut_out']; out.append(f"{i:02d} F{round((b - a) * 12)} " + ' '.join(f"{w['w']}@{round((w['s'] - a) * 12) + 1}" for w in W if a - .05 <= (w['s'] + w['e']) / 2 < b))
(D / 'words_by_shot.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
