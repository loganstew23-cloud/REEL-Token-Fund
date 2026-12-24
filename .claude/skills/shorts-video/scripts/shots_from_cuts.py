#!/usr/bin/env python3
"""shots.json from hand-picked cut times: shots_from_cuts.py out/<slug> 0 2.8 4.95 ... <end>   (len of each shot is a whole number of 12 fps steps)"""
import json, pathlib, sys
d = pathlib.Path(sys.argv[1]); c = [round(round(float(x) * 12) / 12, 4) for x in sys.argv[2:]]; c[-1] = float(sys.argv[-1])
old = json.loads((d / 'shots.json').read_text()) if (d / 'shots.json').exists() else []
out = [dict(cut_in=a, cut_out=b, start=a, end=b, len=round(b - a, 4), frames=round((b - a) * 12), text=(old[i].get('text', '') if len(old) == len(c) - 1 else '')) for i, (a, b) in enumerate(zip(c, c[1:]))]
(d / 'shots.json').write_text(json.dumps(out, indent=1)); print(*(f"{i:02d} {s['cut_in']:6.2f} {s['cut_out']:6.2f} {s['frames'] * 2} frames" for i, s in enumerate(out, 1)), sep='\n'); print('total', sum(s['frames'] * 2 for s in out))
