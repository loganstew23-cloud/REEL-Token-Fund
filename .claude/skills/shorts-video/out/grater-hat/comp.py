from PIL import Image,ImageFilter,ImageDraw,ImageChops
import numpy as np,sys
def B(x,r):
    k=np.exp(-np.arange(-3,4)**2/(2*r*r));k/=k.sum()
    for ax in(0,1):x=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),ax,x)
    return x
AX,AY=map(float,sys.argv[1:3]);E=270;rng=np.random.default_rng(3)
im=Image.open(sys.argv[3]).convert('RGB');a=np.asarray(im).astype(float);H,W,_=a.shape
row=a[0:3].mean(0)
# the picture frame touches the top edge: above it is plain wall
x0,x1=600,759;wall=a[0:4,560:640].mean((0,1));edge=a[0:4,560:600].mean((0,1))
g0=a[0:4,585:625].mean((0,1));k0=np.clip((np.arange(W)-600)/40,0,1)[:,None];p0=761;row[600:p0]=(row*(1-k0)+g0*k0)[600:p0];row[p0:p0+3]=row[p0+4];row[p0-1]=(g0+row[p0+4])/2
k=np.ones(5)/5
ext=np.zeros((E,W,3));xs=np.arange(W)
for y in range(E):
    s=xs-(E-y)*.052
    for c in range(3):ext[y,:,c]=np.interp(s,xs,row[:,c])
n=rng.normal(0,1,(E,W,1));n=B(n[:,:,0],.7)[...,None]*2.2
full=np.concatenate([ext+n,a],0)
# finish the frame's top edge (it leaves the photo between x 690 and 760)
base=Image.fromarray(full.clip(0,255).astype('uint8')).convert('RGBA')
base.save('ext.png')
T=28.2;SC=1.0
def place(p):
    g=Image.open(p).convert('RGBA');q=np.asarray(g).astype(float);q[...,:3]*=q[...,3:]/255   # premultiplied
    L=Image.new('RGBA',(W,H+E));out=[]
    import math
    t=math.radians(T);cx,cy=X0,Y0+E;c,s=math.cos(t),math.sin(t);m=2/SC
    co=(c*m,s*m,AX*2-(c*cx+s*cy)*m,-s*m,c*m,AY*2-(-s*cx+c*cy)*m)
    for i in range(4):
        ch=Image.fromarray(B(q[...,i],.8).astype('f')).transform((W,H+E),Image.AFFINE,co,Image.BICUBIC);out.append(np.asarray(ch))
    return np.stack(out,-1)
X0,Y0=585,143
b=np.asarray(base.convert('RGB')).astype(float)
hsv=np.asarray(base.convert('RGB').convert('HSV')).astype(int)
ym=((hsv[...,0]>22)&(hsv[...,0]<42)&(hsv[...,1]>165)&(hsv[...,2]>90)).astype('uint8')*255;ym[E+420:]=0;ym[:, :300]=0;ym[:,775:]=0
yy,xx=np.mgrid[0:H+E,0:W];ym[(yy-E>92.5+(xx-500)*.537+3)&(xx>470)&(xx<745)&(yy-E<330)&(yy-E<300)]=255
ym=Image.fromarray(ym).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(.8));cm=np.asarray(ym)[...,None]/255.
g=place('grater.png');al=g[...,3:]/255*(1-cm);r=b*(1-al)+g[...,:3]*(1-cm)
# contact shade on the cheese under the grater
s=place('shreds.png');col=s[...,:3];sa=s[...,3:]/255
isS=((col.max(-1,keepdims=True)>18)).astype(float);isS=B(isS[...,0],.6)[...,None]
sh=sa*(1-isS)*cm*.8+sa*isS      # shadow only on the cheese
tint=np.array([.55,.75,1.]);k=sa*(1-isS)*cm*.6*tint+sa*isS
r=r*(1-k)+col
o=r+rng.normal(0,1.3,r.shape[:2]+(1,))*np.clip(al+sh,0,1)
Image.fromarray(o.clip(0,255).astype('uint8')).save('out.png')
