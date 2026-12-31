"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('headsnap',.44,-33),('flap',.18,-31),('drool',3.04,-25),('slap',3.78,-32),('kick',4.68,-20),('flap',4.82,-30),('bagdrop',5.08,-33),('headsnap',5.88,-33),('splash',6.92,-24),('plop',7.62,-34),('tapglass',8.84,-24),('camera',9.58,-24),
 ('camera',10.52,-25),('slap',10.56,-28),('pop',11.32,-25),('flop',11.55,-30),('pop',12.57,-28),('pop',12.86,-27),('pop',13.28,-25),('crumbs',14.05,-28),('fire',14.36,-24),('nuts',14.99,-25),('headsnap',15.20,-33),('nuts',16.44,-24),('quackflirt',19.08,-24),('slap',19.77,-29),('ruffle',20.42,-31),
 ('crumbs',22.16,-33),('woodknock',23.95,-29),('pop',24.78,-28),('oneflap',25.22,-28),('bagdrop',25.62,-29),('shine',26.38,-28),('lick',28.62,-25),('pop',29.47,-27),('stomp',31.20,-24),('kick',32.28,-21),('slap',32.70,-22),('cloche',34.44,-21),('menudrop',37.40,-25),('ting',39.52,-28),
 ('slap',39.92,-28),('squeakspring',41.70,-31),('bibsnap',44.28,-21),('crumbs',44.60,-26),('headsnap',46.40,-31),('ting',46.62,-31),('pop',47.72,-24),('ting',47.76,-27),('ruffle',48.56,-28),('clang',49.84,-20),('ting',51.08,-30),('poke',51.77,-25),('poke',52.11,-24),('pop',53.52,-27),('forkding',53.72,-27),('gasp',53.80,-26),
 ('slap',56.78,-23),('bagdrop',57.05,-28),('starbonk',58.10,-19),('gulp',60.52,-32),('pop',62.12,-22),('crumbs',62.26,-28),('headsnap',62.96,-30),('slap',63.90,-31),('moth',66.80,-26),('ding',67.76,-20),('headsnap',67.95,-32),('forkding',68.45,-30),('forkding',68.75,-31),('stomp',70.79,-23),('stomp',71.22,-28),('squeakspring',73.50,-29),('phonedrop',74.72,-28)]
B = [('sharpen',1.46,-24,1.05,.02,.1),('hearts',18.2,-33,1.2,.1,.2),('hearts',25.2,-29,.5,.05,.1),('windglam',25.80,-27,1.1,.1,.15),('hearts',29.5,-33,.9,.1,.1),('kickbed',28.98,-29,1.45,.05,.1),('moped',30.52,-24,1.2,.05,.1),
 ('bagride',32.94,-28,1.1,.03,.08),('butterrub',40.15,-25,1.35,.05,.1),('butterslide',42.0,-29,1.2,.05,.1),('forksfall',55.55,-21,.62,.02,.08),('runcry',56.20,-24,1.2,.05,.1),('helmetoff',60.85,-26,1.2,.05,.05),('eagles',69.28,-20,.95,.02,.06),
 ('undertable',70.28,-28,1.1,.05,.08),('nailfile',71.46,-30,.75,.03,.06),('nailfile',72.95,-31,.36,.03,.06),('sob',73.55,-32,.7,.05,.1)]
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
