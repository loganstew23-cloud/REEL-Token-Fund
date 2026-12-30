"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('headsnap',.42,-32),('flap',.20,-30),('halo',2.16,-23),('glassbonk',4.00,-20),('keysdrop',5.66,-21),('chairroll',6.42,-28),('squeakspring',6.46,-27),
 ('squeakspring',9.80,-28),('moonpop',11.92,-23),('headsnap',13.0,-33),('hop',13.75,-31),('pop',15.52,-27),('headsnap',17.42,-32),('land',20.05,-30),('switch',20.83,-20),
 ('oneflap',23.90,-26),('halo',24.92,-30),('slap',29.6,-31),('plop',29.75,-28),('shine',31.80,-31),('flap',33.15,-30),('crash',34.28,-19),
 ('switch',37.50,-21),('lick',40.9,-36),('ruffle',39.75,-33),('headsnap',42.74,-31),('flap',47.70,-28),('kick',49.00,-20),('oneflap',51.4,-31),
 ('wingsopen',57.42,-20),('bagdrop',58.25,-28),('doorkick',59.60,-22),('angel',59.75,-26),('plop',60.70,-28),('lick',62.02,-21),('gulp',63.95,-26),('ruffle',67.55,-29),('halo',68.7,-31),('bagdrop',68.15,-33)]
B = [('glassslide',4.38,-27,.62,.03,.05),('buttonhum',9.90,-27,1.15,.1,.1),('howl',11.12,-28,.85,.05,.1),('phones',14.55,-24,.60,.03,.06),('phone1',13.62,-29,.9,.02,.05),('begcrowd',16.38,-29,1.65,.05,.1),('flap',19.1,-31,1.0,.05,.1),
 ('whooshup',22.10,-25,1.0,.05,.15),('cheer',22.4,-31,.68,.05,.1),('pour',27.35,-26,1.8,.1,.1),('splash',28.70,-25,.6,.02,.1),('sharks',29.9,-24,.95,.05,.1),('bubble',29.2,-34,1.6,.05,.1),('strain',35.0,-26,1.45,.08,.1),
 ('gravity',37.52,-27,.42,.02,.05),('moo',38.35,-24,1.2,.05,.15),('glassware',39.62,-30,1.95,.1,.15),('phone1',43.40,-25,1.75,.02,.05),('cheer',57.6,-31,.95,.1,.1),('party',65.72,-26,1.6,.08,.1),('footfall',68.9,-29,1.0,.1,.05)]
R = [(0,11.05,-42),(12.68,18.05,-42),(20.34,21.74,-42),(24.6,25.55,-42),(27.18,30.8,-42),(32.35,33.55,-42),(36.5,39.55,-42),(41.7,45.15,-44),(47.0,48.55,-42),(54.35,56.15,-44),(58.6,69.9,-42)]   # wind over the clouds
Q = [(18.05,20.3),(21.76,24.55),(34.92,36.48),(45.18,46.98),(48.6,54.3),(56.18,58.55)]                                       # street
out = []
def bed(n, t, e, db, fi=.15, fo=.2):
    x = 0
    while x < e - t - .05: d = min(5.9, e - t - x); out.append(dict(sfx=n, t=round(t + x, 2), db=db, dur=round(d, 2), fi=fi if not x else .4, fo=fo if x + 5.5 >= e - t else .5)); x += 5.5
for t, e, db in R: bed('heaven', t, e, db, fi=.02 if t == 0 else .15, fo=.05 if e > 69 else .15)
for t, e in Q: bed('street', t, e, -44, .1, .1)
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
