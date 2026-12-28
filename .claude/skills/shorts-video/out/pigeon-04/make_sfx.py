"""Writes sfx.json: (clip, time of its loudest hit in the video, db, dur). align=False: time = clip start."""
import json, subprocess, numpy as np
def hit(n):
    x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar','16000','-af','highpass=f=150','-f','f32le','-']), 'f4')
    r = np.array([np.abs(x[i:i+320]).max() for i in range(0, len(x)-320, 320)]); return float(np.argmax(r > .5*r.max())*.02)
A = [('splat',1.42,-29),('stonenod',2.85,-31),('wipe',4.05,-29),('stonenod',4.95,-33),('turn',7.0,-32),('notebook',10.2,-29),('pencil',12.40,-29),('pencil',12.80,-33),
 ('ruffle',14.7,-32),('gasp',17.3,-38),('headsnap',21.14,-29),('turn',21.95,-31),('ticket',24.3,-29),('gulp',25.45,-28),('camera',26.38,-28),('camera',27.60,-28),
 ('jaildoor',28.44,-28),('tray',30.42,-29),('meow',32.3,-29),('cloth',33.5,-31),('bigstep',36.1,-28),('climb',37.9,-29),('coo',44.6,-31),
 ('plop',47.3,-28),('slap',48.22,-28),('pop',49.0,-32),('reveal',51.95,-31),('pop',52.75,-32),('birdstep',53.1,-31),('splat',60.5,-26),('wipe',61.85,-30),('ruffle',63.05,-32),('coo',65.6,-30),('turn',66.6,-32)]
B = [('pages',11.1,-31,1.3,.05,.3),('stonestep',16.7,-28,1.1,.02,.3),('hum',39.42,-33,3.5,.3,.3),('cheer',45.0,-33,2.7,.2,.4),('breadrain',48.9,-31,2.2,.05,.4),('time',56.4,-34,3.0,.4,.6)]
Q = [(0,6),(6,9.4),(14.3,9.0),(52.9,8.6),(61.3,7.1)]
out = [dict(sfx='square', t=t, db=-39, dur=d, fi=.4, fo=.5) for t, d in Q]
out += [dict(sfx=n, t=round(max(0, t-hit(n)), 2), db=db) for n, t, db in A]
out += [dict(sfx=n, t=t, db=db, dur=d, fi=a, fo=b) for n, t, db, d, a, b in B]
json.dump(sorted(out, key=lambda e: e['t']), open('sfx.json','w'), indent=0)
