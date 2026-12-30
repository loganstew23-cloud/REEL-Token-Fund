"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('gavel',1.82,-21),('gavel',2.17,-33),('headsnap',5.4,-32),('land',6.80,-30),('squeakspring',8.45,-30),
 ('slap',10.20,-28),('slap',10.66,-28),('slap',11.14,-28),('slap',11.58,-28),('slap',11.88,-28),('slap',12.23,-28),
 ('slap',13.05,-25),('flop',13.40,-30),('hop',13.67,-30),('flop',13.97,-29),('pop',17.03,-28),('plop',21.31,-30),('typeding',24.6,-32),('headsnap',26.06,-31),
 ('headsnap',27.10,-31),('loafdrop',27.95,-28),('slap',29.72,-28),('flap',32.60,-29),('tray',34.60,-25),('gulp',35.35,-32),('ruffle',36.4,-33),('wring',38.45,-28),
 ('headsnap',42.15,-30),('headsnap',43.11,-30),('gasp',47.02,-25),('flop',47.45,-32),('loafdrop',49.45,-26),('gavel',50.68,-21),('gavel',50.98,-32),('flap',52.60,-27),
 ('bookslam',54.63,-23),('bookshut',58.12,-24),('doors',58.75,-27),('squeakspring',59.25,-30),('robe',60.40,-27),('pop',61.10,-31),('shine',63.25,-29),('gavel',64.18,-26),('loafdrop',65.11,-27),
 ('meow',65.95,-27),('meow',66.62,-29),('land',68.73,-28),('land',69.05,-30),('headsnap',70.1,-33)]
B = [('creakbox',17.8,-33,1.9,.1,.3),('typing',22.1,-30,3.0,.05,.15),('typing',25.35,-31,.70,.02,.05),('sob',36.5,-31,2.7,.1,.3),('crumbs',42.18,-32,.8,.02,.2),('crumbs',43.14,-32,.8,.02,.2),('crumbs',32.65,-33,.7,.02,.2),
 ('pages',55.1,-28,1.4,.1,.15),('breadrain',64.70,-29,1.0,.1,.2),('cheer',64.75,-33,1.2,.1,.4)]
Q = [(0,3.78),(6.5,47.0),(53.4,71.5)]                                       # courtroom murmur; dead silent after the hammer and after the gasp
out = []
for t, d in Q:
    x = 0
    d -= t; x = 0
    while x < d: n = min(9.0, d - x); out.append(dict(sfx='crowd', t=round(t + x, 2), db=-47, dur=round(n, 2), fi=.4, fo=.5)); x += 8.6
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
