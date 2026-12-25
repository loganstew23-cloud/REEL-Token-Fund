import bpy,math,random,sys
from mathutils import Vector as V, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C=bpy.data.collections
def mat(n,col,met=0,ro=.5,bump=0,bs=60,em=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'] if 'Principled BSDF' in t.nodes else [x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro
    if bump:
        no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=bs;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.02
        tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],no.inputs['Vector']);t.links.new(no.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
steel=mat('steel',(.62,.63,.65),.9,.34,.05,25);dark=mat('dark',(.012,.012,.015),0,.8);navy=mat('navy',(.006,.016,.05),0,.55,.4,50)
orange=mat('or',(.72,.09,.008),0,.55,.4,50);cheese=mat('ch',(1,.56,.012),0,.6,.4,30)
GR=C.new('grater');SH=C.new('shreds');CA=C.new('catch')
for c in(GR,SH,CA):sc.collection.children.link(c)
def mesh(n,v,f,m,col=GR,smooth=False,mods=()):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(x) for x in v],[],f);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return o
def frus(n,z0,z1,w0,d0,w1,d1,m,bev):
    v=[(sx*w/2,sy*d/2,z) for z,w,d in((z0,w0,d0),(z1,w1,d1)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    o=mesh(n,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5;b.limit_method='NONE'
    for p in o.data.polygons:p.use_smooth=True
    o.modifiers.new('w','WEIGHTED_NORMAL');return o
W0,D0,W1,D1,H=2.5,1.6,1.9,1.15,2.7
frus('body',0,H,W0,D0,W1,D1,steel,.1)
frus('base',-.12,.17,W0+.14,D0+.14,W0+.1,D0+.1,navy,.07)
frus('cap',H-.1,H+.14,W1+.14,D1+.14,W1+.08,D1+.08,navy,.07)
# handle
cu=bpy.data.curves.new('h','CURVE');cu.dimensions='3D';sp=cu.splines.new('BEZIER');P=[(-.68,H+.05),(-.5,H+.55),(.5,H+.55),(.68,H+.05)]
sp.bezier_points.add(3)
for b,(x,z) in zip(sp.bezier_points,P):b.co=(x,0,z);b.handle_left_type=b.handle_right_type='AUTO'
cu.bevel_depth=.13;cu.bevel_resolution=8;h=bpy.data.objects.new('h',cu);GR.objects.link(h);cu.materials.append(orange)
# faces: frame (origin on face, u right, v up, n out)
def face(side):
    if side=='f':
        a=math.atan2((D0-D1)/2,H);return lambda u,v,n:V((u,-(D0/2)+v*math.sin(a)-n*math.cos(a),v*math.cos(a)+n*math.sin(a))),W0,W1
    a=math.atan2((W0-W1)/2,H);return lambda u,v,n:V((-(W0/2)+v*math.sin(a)-n*math.cos(a),-u,v*math.cos(a)+n*math.sin(a))),D0,D1
holes=[]
def hole(F,u,v,r):
    # dark opening
    vs=[F(u,v,.004)]+[F(u+r*math.cos(t),v+r*.9*math.sin(t),.004) for t in [i*math.tau/24 for i in range(24)]]
    mesh('d',vs,[(0,i+1,(i+1)%24+1) for i in range(24)],dark)
    # raised lip: a dome over the upper part, open at the bottom
    n1,n2=10,16;vs=[];fs=[]
    for i in range(n1+1):
        s=i/n1; 
        for j in range(n2+1):
            t=math.pi*j/n2                      # across, right to left
            y=-.35+1.4*s; w=math.sqrt(max(0,1-(max(y,0)/1.05)**2)); hh=.62*w*(1-.55*max(0,y))
            vs.append(F(u+r*1.05*w*math.cos(t),v+r*y,r*hh*math.sin(t)+.002))
    for i in range(n1):
        for j in range(n2):
            a=i*(n2+1)+j;fs.append((a,a+1,a+n2+2,a+n2+1))
    o=mesh('l',vs,fs,steel,smooth=True);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.022
    if F is Ff:holes.append((u,v))
Ff,_,_=face('f');Fl,_,_=face('l')
for r in range(7):
    v=.42+r*.325;w=W0+(W1-W0)*v/H;n=6 if r%2==0 else 5;st=.36
    for i in range(n):
        u=(i-(n-1)/2)*st
        if abs(u)<w/2-.17 and ((u/.86)**2+((v-1.55)/.66)**2>1.0):hole(Ff,u,v,.105)
    for i in range(3 if r%2==0 else 2):
        u=(i-(1 if r%2==0 else .5))*.36
        hole(Fl,u,v,.09)
# logo patch
im=bpy.data.images.load(sys.argv[sys.argv.index('--')+1]+'/logo.png')
lm=mat('logo',(1,1,1),0,.75,.5,70);t=lm.node_tree;b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0];tx=t.nodes.new('ShaderNodeTexImage');tx.image=im;t.links.new(tx.outputs[0],b.inputs['Base Color'])
N=64;vs=[F for F in()];uv=[(.5,.5)]+[(.5+.466*math.cos(i*math.tau/N),.5+.47*math.sin(i*math.tau/N)) for i in range(N)]
pw,ph=1.62,1.19;vs=[Ff((x-.5)*pw,1.55+(y-.5)*ph,.05) for x,y in uv]+[Ff((x-.5)*pw,1.55+(y-.5)*ph,0) for x,y in uv[1:]]
o=mesh('logo',vs,[(0,i+1,(i+1)%N+1) for i in range(N)]+[(i+1,N+1+i,N+1+(i+1)%N,(i+1)%N+1) for i in range(N)],lm)
ul=o.data.uv_layers.new();U=uv+uv[1:]
for p in o.data.polygons:
    for li in p.loop_indices:ul.data[li].uv=U[o.data.loops[li].vertex_index]
# shreds
R=random.Random(5)
def shred(p,L,dirv,curl,wd=.045):
    cu=bpy.data.curves.new('s','CURVE');cu.dimensions='3D';sp=cu.splines.new('NURBS');n=9;sp.points.add(n-1);d=V(dirv).normalized();q=V(p)
    side=d.cross(V((0,1,.3))).normalized();up=side.cross(d);ph=R.uniform(0,6)
    for i in range(n):
        s=i/(n-1);a=ph+curl*s*4
        c=q+d*(L*s)+side*(L*.16*(math.sin(a)-math.sin(ph)))+up*(L*.12*(math.cos(a)-math.cos(ph)))
        sp.points[i].co=(*c,1);sp.points[i].radius=1-.5*abs(2*s-1)**3
    sp.use_endpoint_u=True;sp.order_u=4;cu.bevel_depth=wd;cu.bevel_resolution=3
    o=bpy.data.objects.new('s',cu);SH.objects.link(o);cu.materials.append(cheese)
for u,v in holes:
    if v<1.1 or R.random()<.35:
        for k in range(R.choice((1,1,2)) if v<.9 else 1):shred(Ff(u+R.uniform(-.03,.03),v-.02,.03),R.uniform(.16,.36),(R.uniform(-.4,.4),-.55,-1),R.uniform(.3,1),.028)
# pile along the base and over the edge of the cheese
fy=-D0/2-.16
for i in range(120):
    u=R.gauss(-.3,.55);u=max(-1.5,min(1.05,u));hgt=.32*math.exp(-((u+.2)/.8)**2)+.05
    shred((u,fy-R.uniform(.02,.16),(.1 if u>.1 else .0)+R.random()*hgt),R.uniform(.22,.5),(R.choice((-1,1))*R.uniform(.5,1),R.uniform(-.25,.1),R.uniform(-.05,.35) if u>.0 else R.uniform(-.5,.35)),R.uniform(.3,1.1),R.uniform(.026,.04))
for i in range(13):   # hanging / falling down the front of the cheese
    u=R.uniform(-1.3,.05);shred((u,fy-.1,-R.uniform(.05,.3)),R.uniform(.25,.45),(R.uniform(-.5,.5),-.05,-1),R.uniform(.3,1),R.uniform(.026,.036))
# shadow catcher = front of the cheese hat
o=mesh('cat',[(-4,fy+.02,-3),(4,fy+.02,-3),(4,fy+.02,-.02),(-4,fy+.02,-.02)],[(0,1,2,3)],steel,CA);o.is_shadow_catcher=True
# light: soft room light from camera side, upper left, like the photo
def area(p,e,s,col):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=col;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
area((-5,-9,6),820,3.5,(1,.95,.88));area((6,-7,3),220,4,(1,.93,.85));area((0,3,8),260,4,(1,.96,.9))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground');ow=t.nodes.get('World Output') or t.nodes.new('ShaderNodeOutputWorld');t.links.new(bg.outputs[0],ow.inputs[0])
tc=t.nodes.new('ShaderNodeTexCoord');nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;rp=t.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.38;rp.color_ramp.elements[1].position=.62;rp.color_ramp.elements[0].color=(.10,.085,.065,1);rp.color_ramp.elements[1].color=(.75,.68,.58,1)
t.links.new(tc.outputs['Generated'],nz.inputs[0]);t.links.new(nz.outputs[0],rp.inputs[0]);t.links.new(rp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=6;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
yaw,pit=math.radians(-13),math.radians(-9);tgt=V((0,-D0/2,1.3));co.location=tgt+V((math.sin(yaw)*math.cos(pit),-math.cos(yaw)*math.cos(pit),math.sin(pit)))*20
co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=96;sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=1200
sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
import os;D=sys.argv[sys.argv.index('--')+1]
from bpy_extras.object_utils import world_to_camera_view as wc
p=wc(sc,co,V((0,fy,-.02)));print('ANCHOR',p.x*600,(1-p.y)*600)
CA.hide_render=True;SH.hide_render=False
for o in SH.objects:o.visible_camera=False
sc.render.filepath=D+'/grater.png';bpy.ops.render.render(write_still=True)
CA.hide_render=False
for o in SH.objects:o.visible_camera=True
for o in GR.objects:o.is_holdout=True if False else False
for o in GR.objects:o.visible_camera=False
sc.render.filepath=D+'/shreds.png';bpy.ops.render.render(write_still=True)
