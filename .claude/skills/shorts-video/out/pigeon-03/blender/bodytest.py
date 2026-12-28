"""Body sheet: bodytest.py p|d|b -> ../renders/tmp/body_X.png"""
import sys,time,os; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../pigeon2d')]
import relief as Q, bpy; from claybody import *
s=Q.world('noon_grass_8k',0,samples=12,pct=50); s.render.resolution_x,s.render.resolution_y=1920,1280
w=sys.argv[1]; t=time.time()
def put(f,x,y,yaw,z=0): F=Fig(); f(F); F.build('f',(x,y,z),.01,yaw)
if w=='p':
    p=walk(.1); q=walk(.6)
    put(lambda F:(bench(F),),-1.55,3.6,-60)
    def sit(F):
        o=person(F,'oldman',hip=(-8,0,52),lean=8,feet=((34,10,0,0),(30,-12,0,0)),hands=((26,8,78),(30,-10,72)),grip=(.6,.6),head=(20,12,0),st=.4); bread(F,Tr(26,8,80)@Rz(70))
    put(sit,-1.55,3.6,-60)
    put(lambda F:person(F,'lady',hands=((18,30,120),None),grip=(.1,.4),open=.5,st=.4),-.55,3.4,-70)
    def w1(F): p_={k:v for k,v in p.items() if k[0]!='_'}; person(F,'poopman',hands=(swing(p,0),swing(p,1)),st=.4,**p_)
    put(w1,.45,3.4,0)
    def w2(F): p_={k:v for k,v in q.items() if k[0]!='_'}; person(F,'staff',**{**p_,'lean':12},hands=((29,12,93),(29,-12,93)),grip=(.9,.9),st=.4)
    put(w2,1.55,3.6,20)
    def s2(F): stroller(F); dog(F,'ugly',dogpose('ugly','sit'),dz=0,legs=True,sweater='#e0342e',st=.4)
    def s3(F): F.M=Tr(81,0,0); stroller(F); F.M=Tr(81+2,0,46); dog(F,'ugly',dogpose('ugly','sit'),sweater='#e0342e',st=.4)
    put(s3,1.55,3.6,20)
    Q.aim((.2,-.6,1.5),(.1,3.5,.8),36)
if w=='d':
    for i,(b,m,ph,y) in enumerate((('fluffy','run',.1,20),('sausage','stand',0,0),('bulldog','sit',0,-40),('poodle','walk',.3,200),('spotty','bow',0,-20),('ugly','stand',0,-60),('shiba','squat',0,-30),('fluffy','sit',0,-60))):
        put(lambda F:dog(F,b,dogpose(b,m,ph),wag=.5,open=.4*(i%2==0),st=.4),(-1.35,-.1,.65,1.6)[i%4],(4.0,2.4)[i//4],y)
    Q.aim((.1,-.9,1.7),(.1,3.2,.45),36)
if w=='b':
    for i,k in enumerate((dict(),dict(wings=(55,55),z=20,legs=True,open=.6,feet=((-8,7,8),(-6,-7,8))),dict(head=(-80,0,0),open=.4,leash=True),dict(wings=(-25,-25),pitch=-10))): put(lambda F:pigeon(F,1,**k),-1.05+1.1*(i%2)*1.9,(3.4,2.0)[i//2],(0,-40,-20,-90)[i])
    Q.aim((0,-.9,1.5),(0,2.6,.45),36)
print('build',time.time()-t); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../renders/tmp'); s.render.filepath=OUT+'/body_%s.png'%w; bpy.ops.render.render(write_still=True); print('done',time.time()-t)
