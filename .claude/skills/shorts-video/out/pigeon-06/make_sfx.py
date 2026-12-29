"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('gavel',1.84,-22),('gavel',2.03,-32),('headsnap',5.4,-31),('land',6.7,-31),('ruffle',9.0,-32),('slap',11.2,-31),('flop',13.5,-32),('flap',17.0,-32),('turn',21.0,-32),('plop',21.6,-30),
 ('typeding',24.2,-32),('headsnap',26.1,-31),('loafdrop',27.8,-28),('hop',29.0,-32),('ruffle',32.0,-31),('tray',33.8,-28),('wring',38.6,-30),('headsnap',42.28,-30),('headsnap',43.24,-30),('gulp',46.1,-31),
 ('gasp',47.05,-25),('loafdrop',49.4,-27),('gavel3',50.7,-26),('flap',52.6,-29),('bookslam',54.62,-25),('bookshut',58.15,-26),('doors',59.0,-28),('robe',60.5,-28),('shine',63.0,-31),('gavel',63.5,-26),('meow',66.0,-27),('land',68.75,-29),('turn',70.0,-32)]
B = [('papers',10.0,-31,1.9,.05,.3),('creakbox',17.8,-32,1.9,.1,.3),('typing',22.1,-30,2.6,.05,.2),('sob',38.0,-32,1.3,.1,.3),('crumbs',42.3,-33,.8,.05,.2),('pages',55.1,-28,1.5,.1,.2),('breadrain',64.7,-31,.9,.1,.2),('cheer',64.7,-33,1.1,.1,.3)]
Q = [(0,3.75),(6.5,47.0),(53.4,71.5)]                                       # courtroom murmur; dead silent after the hammer and after the gasp
out = []
for t, d in Q:
    x = 0
    d -= t; x = 0
    while x < d: n = min(9.0, d - x); out.append(dict(sfx='crowd', t=round(t + x, 2), db=-41, dur=round(n, 2), fi=.4, fo=.5)); x += 8.6
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
