import sys,time; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W, blocky as B, toolkit as T, bpy
t=time.time()
s=B.reset(spp=16, pct=40); B.sunny(elev=45, azim=-30)
T.anim_setup(40)
oc=W.ocean(1,40,z=-80, wake_foam=False)
H=W.sun_deck()
for i in range(5):
    r=W.rich(i); 
    x,y,rz,p,e=[(-6,-8.2,180,'lounge','smile'),(-2,-8.2,180,'lounge','smirk'),(2,3,0,'swim','happy'),(8,-6,200,'sip','smirk'),(12,7.0,180,'stand','grin')][i]
    r.place((x,y,[0.55,0.55,-0.6,0,0][i]),rz); r.P(p); r.face(1,e)
W.floatie('fl1',(2.5,2.5,0.1),'#ff6fa5')
W.drink('dr',(8.4,-6.6,1.2))
B.cam((-1,-13.4,2.4),(1,-3,0.6),lens=20, focus=(0,-8,0.8), fstop=5)
B.finish(); s.frame_set(1)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'deck.jpg')); print('time',time.time()-t)
