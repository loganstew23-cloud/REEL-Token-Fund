"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('headsnap',.44,-33),('flap',.18,-31),('drool',2.75,-27),('kick',4.68,-20),('flap',4.80,-30),('bagdrop',5.05,-32),('headsnap',5.88,-32),('plop',7.50,-33),('tapglass',8.84,-24),('camera',9.58,-26),
 ('camera',10.52,-24),('pop',11.32,-28),('headsnap',12.86,-32),('crumbs',14.02,-29),('fire',14.20,-24),('nuts',15.00,-25),('nuts',16.46,-27),('quackflirt',19.10,-24),('slap',19.78,-31),('ruffle',20.42,-31),
 ('woodknock',23.72,-24),('pop',25.24,-28),('shine',26.40,-28),('lick',28.62,-25),('kickbed',29.6,-27),('moped',31.20,-22),('stuffbag',32.30,-21),('cloche',34.44,-21),('menudrop',37.25,-25),('ting',39.42,-29),
 ('butterslide',42.1,-27),('squeakspring',41.70,-31),('bibsnap',44.30,-21),('ting',47.74,-28),('ruffle',48.56,-29),('clang',49.86,-20),('ting',50.10,-34),('headsnap',52.10,-31),('gasp',53.62,-25),
 ('starbonk',58.12,-20),('gulp',60.45,-32),('pop',62.50,-28),('slap',63.90,-30),('moth',66.95,-26),('ding',67.78,-20),('headsnap',67.95,-31),('phonedrop',74.40,-29),('cloth',74.0,-32)]
B = [('sharpen',1.50,-24,1.0,.02,.1),('chilipop',12.10,-28,1.3,.02,.1),('hearts',18.2,-32,1.4,.1,.2),('hearts',25.2,-29,.55,.05,.1),('windglam',25.80,-27,1.1,.1,.15),('hearts',29.4,-33,1.0,.1,.1),
 ('bagride',32.94,-28,1.1,.03,.08),('butterrub',40.20,-25,1.3,.05,.1),('forksfall',55.15,-22,1.0,.02,.1),('runcry',56.30,-23,1.1,.05,.1),('helmetoff',60.95,-25,1.5,.05,.05),('eagles',68.45,-22,1.75,.05,.1),
 ('undertable',70.28,-28,1.1,.05,.08),('nailfile',71.46,-30,1.2,.03,.08),('sob',73.4,-33,.9,.05,.1)]
R = [(0,3.40,-41),(34.10,47.2,-41),(47.27,54.2,-41),(57.45,70.2,-42),(73.36,75.17,-41)]      # restaurant room
Q = [(6.6,7.98,'rain',-33),(8.02,10.2,'night',-42),(21.2,24.2,'night',-42),(30.52,32.9,'night',-42)]
out = []
def bed(n, t, e, db, fi=.15, fo=.2):
    x = 0
    while x < e - t - .05: d = min(5.9, e - t - x); out.append(dict(sfx=n, t=round(t + x, 2), db=db, dur=round(d, 2), fi=fi if not x else .4, fo=fo if x + 5.5 >= e - t else .5)); x += 5.5
for t, e, db in R: bed('resto', t, e, db, fi=.02 if t == 0 else .15, fo=.05 if e > 74 else .15)
for t, e, n, db in Q: bed(n, t, e, db, .06, .08)
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
