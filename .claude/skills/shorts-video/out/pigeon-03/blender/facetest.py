"""Face sheet: facetest.py h|d|p [yaw] -> ../renders/tmp/facetest_X.png (h people, d dogs, p pigeon; about 25 s each)"""
import sys,time,os; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../pigeon2d')]
import relief as Q, clay as C, bpy; from clay import *
s=Q.world('noon_grass_8k',float(sys.argv[2]) if len(sys.argv)>2 else 0,samples=16,pct=50); s.render.resolution_x,s.render.resolution_y=1920,1280
which=sys.argv[1]; t=time.time()
if which=='h':
    for i,(w,o) in enumerate((('oldman',.0),('lady',.6),('poopman',.9),('staff',.25))):
        F=Fig(); human_head(F,np.eye(4),w,open=o,smile=.4*(i==1),st=.2,hat=w=='oldman'); F.build(w,(-.52+.35*i,2.2,1.6),.0125,-90+(35 if i%2==0 else -30)); print(w,time.time()-t)
    Q.aim((0,.2,1.6),(0,2.2,1.6),50,1.95,8)
if which=='d':
    for i,(w,o) in enumerate((('fluffy',.8),('sausage',.0),('bulldog',.2),('poodle',.4),('spotty',.6),('ugly',.3),('shiba',.7))):
        F=Fig(); dog_head(F,np.eye(4),w,open=o); F.build(w,(-.6+.4*(i%4)+.2*(i//4),2.2,1.78-.38*(i//4)),.0135,-90+(40 if i%2==0 else -35)); print(w,time.time()-t)
    Q.aim((0,.2,1.6),(0,2.2,1.6),42,1.95,8)
if which=='p':
    for i,(o,l,y) in enumerate(((0,.4,-50),(.5,.4,-30),(1,.1,-90),(.3,.4,0))):
        F=Fig(); pigeon_head(F,np.eye(4),open=o,lid=l); F.build('p%d'%i,(-.56+.36*i,2.2,1.6),.115,y); print(time.time()-t)
    Q.aim((0,.2,1.6),(0,2.2,1.6),48,1.95,8)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../renders/tmp'); os.makedirs(OUT,exist_ok=True); s.render.filepath=OUT+'/facetest_%s.png'%which; bpy.ops.render.render(write_still=True); print('done',time.time()-t)
