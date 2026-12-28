"""AGENT_BRIEF.md = brief_text.md + the shot table (SHOTPLAN pictures + word times inside each shot)"""
import json, re, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open('shots.json')); W = json.load(open('words.json')); plan = {}
for l in open('SHOTPLAN.md'):
    m = re.match(r'\|(\d\d)\|([\d.]+)\|(.*)\|$', l.strip())
    if m: plan[int(m[1])] = m[3]
plan[1] = 'DONE by the lead: `shot01.py`, THE LOOK. Hero on the stone man, splat, Kevin on the lamp post behind.'; rows = []
for i, s in enumerate(S):
    w = ' '.join(f"{x['w']}({x['s'] - s['cut_in']:.2f})" for x in W if s['cut_in'] - .05 <= x['s'] < s['cut_out'] - .05); rows.append(f"|{i + 1:02d}|{s['cut_in']:.2f}|{s['len']:.2f}|{w}|{plan[i + 1]}|")
open('AGENT_BRIEF.md', 'w').write(open('brief_text.md').read().replace('@@TABLE@@', '\n'.join(rows)))
