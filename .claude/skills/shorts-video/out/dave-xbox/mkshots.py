"""shots.json from words.json by hand-picked cut times (eleven.py align splits this script wrongly)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(D + '/words.json'))
C = [0, 3.56, 7.78, 9.30, 13.80, 15.78, 21.12, 23.72, 28.70, 33.16, 36.24, 40.80, 45.42, 47.52, 51.36, 55.51]
S = []
for a, b in zip(C, C[1:]):
    w = [x for x in W if a <= x[1] < b]; S.append(dict(text=' '.join(x[0] for x in w), start=w[0][1], end=w[-1][2], cut_in=a, cut_out=b, len=round(b - a, 2)))
json.dump(S, open(D + '/shots.json', 'w'), indent=1)
for i, s in enumerate(S, 1): print(i, s['len'], round(s['len'] * 12), s['text'])
