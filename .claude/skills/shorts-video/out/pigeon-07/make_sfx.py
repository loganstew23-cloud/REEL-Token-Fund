"""Writes sfx.json: (clip, time of its loudest hit in the video, db). B = beds and long sounds: (clip, start, db, dur, fade in, fade out)."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('headsnap',.50,-32),('shake',1.62,-27),('headsnap',2.20,-31),('pop',3.50,-27),('lanyard',5.72,-24),('headsnap',8.80,-32),
 ('spit',14.70,-25),('marker',16.90,-30),('pop',18.88,-26),('hop',22.30,-29),('gasp',30.10,-33),('hop',30.90,-31),('slap',31.17,-28),('slap',31.37,-29),('headsnap',31.64,-31),
 ('plop',32.80,-22),('headsnap',33.4,-33),('loafdrop',35.80,-27),('loafdrop',36.02,-27),('loafdrop',36.40,-28),('loafdrop',36.60,-29),('shine',42.72,-29),('pencil',45.68,-30),('pencildrop',46.05,-26),
 ('flap',49.42,-28),('pop',49.84,-33),('pop',50.22,-33),('lighter',50.55,-24),('sting',54.84,-25),('slap',56.46,-27),('sip',59.72,-24),('ruffle',61.94,-29),
 ('windowbang',67.84,-24),('flap',68.00,-30),('flop',68.25,-26),('splash',68.27,-31),('slidewet',68.95,-27),('slap',70.66,-24),('flap',71.85,-31),('clearthroat',72.25,-27)]
B = [('applause',2.5,-31,1.7,.05,.3),('typing',9.42,-32,3.3,.05,.15),('keyspop',12.9,-26,1.1,.02,.2),('crumbs',13.9,-34,.5,.02,.2),('snore',17.75,-27,1.05,.05,.05),('pencil',19.6,-34,1.2,.1,.2),
 ('chairroll',21.62,-30,1.0,.02,.2),('chairspin',22.80,-27,2.1,.05,.15),('marker',25.75,-29,1.0,.02,.1),('applause',27.15,-29,.75,.02,.1),('cheer',27.18,-32,.75,.02,.1),('linefall',28.20,-28,.9,.02,.1),('sob',29.75,-29,1.0,.1,.2),
 ('breadrain',36.44,-30,.60,.05,.15),('applause',34.95,-30,.75,.05,.1),('watercooler',37.3,-32,1.8,.1,.2),('sip',40.0,-30,.6,.02,.1),('hop',41.2,-34,.5,.02,.2),('doorcreak',51.45,-26,1.9,.1,.3),
 ('birdstep',52.6,-29,1.2,.05,.1),('march',62.85,-29,1.6,.15,.3),('wee',66.35,-28,.95,.1,.1)]
R = [(0,2.08,-34),(41.08,51.0,-46),(55.58,62.4,-46),(67.25,67.80,-46),(67.80,73.67,-37)]   # rain: open window loud, behind the glass quiet
Q = [(2.2,41.0),(62.5,64.3)]                                                 # office murmur; none in the boss office, none when all are gone
out = []
def bed(n, t, e, db, fi=.15, fo=.2):
    x = 0
    while x < e - t - .05: d = min(9.0, e - t - x); out.append(dict(sfx=n, t=round(t + x, 2), db=db, dur=round(d, 2), fi=fi if not x else .4, fo=fo if x + 8.6 >= e - t else .5)); x += 8.6
for t, e, db in R: bed('rain', t, e, db, fi=.02 if db > -40 else .3, fo=.05 if e > 73 else .2)
for t, e in Q: bed('office', t, e, -47, .3, .4)
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
