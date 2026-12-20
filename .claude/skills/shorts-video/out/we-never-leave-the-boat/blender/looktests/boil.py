import sys,time; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W, blocky as B, toolkit as T, bpy
t=time.time()
s=B.reset(spp=16, pct=40)

T.anim_setup(40)
H=W.boiler_room()
L=W.louis(); L.place((1.0,-1.0,0),-15); L.P('wave_a'); L.face(1,'grin')
for i,(x,y,p) in enumerate([(-3.8,1.2,'shovel_dig'),(-6.0,0.2,'shovel_throw'),(-12.6,-5.0,'tired')]):
    w_=W.worker(i); w_.place((x,y,0),[200,160,90][i]); w_.P(p); w_.face(1,['tired','frown','sleep'][i])
sl=W.worker(3,'sleeper'); sl.place((-13.8,-6.2,H['bunks'][1].z+0.35),0); sl.root.rotation_euler=(1.5708,0,1.5708); sl.P('lie'); sl.face(1,'sleep')
B.cam((-1.5,-6.2,2.0),(1.5,2,2.2),lens=20, focus=(1,-1,1.4), fstop=4)
B.finish(); s.frame_set(1)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'boil.jpg')); print('time',time.time()-t)
