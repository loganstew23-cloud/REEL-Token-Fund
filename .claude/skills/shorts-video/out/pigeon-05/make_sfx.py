"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('ruffle',1.35,-32),('poke',3.38,-29),('poke',3.60,-30),('poke',3.90,-30),('poke',4.34,-30),('hop',5.25,-31),('flop',5.79,-28),('turn',7.1,-33),('noseblow',11.0,-31),('plop',16.95,-31),('pop',20.35,-31),
 ('headsnap',24.5,-31),('ruffle',26.1,-30),('gulp',29.8,-30),('plop',30.40,-26),('doorkick',31.40,-24),('latpat',32.42,-28),('doorkick',32.85,-26),('sackshake',34.95,-30),('slap',38.50,-29),('slap',39.04,-32),
 ('turn',41.9,-31),('turn',42.25,-31),('bagdrop',47.42,-27),('shoedrop',48.08,-27),('cloth',49.95,-31),('squeakspring',52.6,-28),('flap',54.5,-29),('forkding',55.55,-28),('headsnap',57.9,-32),
 ('pop',61.02,-29),('forkding',61.55,-32),('latpat',64.86,-28),('flop',65.86,-28),('clearthroat',68.2,-30)]
B = [('sob',9.9,-32,2.3,.2,.4),('bubble',12.3,-33,2.6,.2,.4),('sob',17.9,-35,2.0,.2,.5),('stomp',33.0,-29,1.25,.05,.3),('ghostrise',35.6,-31,1.6,.1,.4),('scream',40.80,-30,1.0,.03,.2),('stampede',42.75,-29,1.9,.1,.5),
 ('hatroll',44.7,-31,1.4,.05,.3),('creak',45.0,-34,1.6,.2,.4),('shake',48.7,-32,.9,.05,.2),('forkpan',60.3,-31,1.1,.05,.2),('wheels',61.9,-31,2.2,.2,.3),('splash',66.75,-31,.9,.05,.2)]
Q = [(0,28.6),(63.8,5.5)]                                                   # church murmur; real silence from 28.6 on, empty church later
out = []
for t, d in Q:
    x = 0
    while x < d: n = min(9.6, d - x); out.append(dict(sfx='room', t=round(t + x, 2), db=-40, dur=round(n, 2), fi=.4, fo=.5)); x += 9.2
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
