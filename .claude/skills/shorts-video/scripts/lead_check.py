# usage: lead_check.py <shot dirs...>: flashes, black/white frames, size, contact sheet of 10 (chk_shotNN.jpg). 'jump' on a one-take shot = camera too fast; 'glitch' = odd single frame
import sys,glob,os
from PIL import Image
import numpy as np
S=os.environ.get('CHK',os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'chk'))+'/'; os.makedirs(S,exist_ok=True)   # sheets go to renders/tmp/chk (git-ignored)
for d in sys.argv[1:]:
    fs=sorted(glob.glob(d+'/f_*.jpg')); a=[np.asarray(Image.open(f).convert('L').resize((90,160)),float) for f in fs]
    m=np.array([x.mean() for x in a]); df=np.array([abs(x-y).mean() for x,y in zip(a,a[1:])]); med=np.median(df)+.5
    # single-frame glitch: frame differs from both neighbours, neighbours agree
    gl=[int(fs[i][-8:-4]) for i in range(1,len(a)-1) if min(df[i-1],df[i])>3*max(1,abs(a[i-1]-a[i+1]).mean()/1.5) ]
    jump=[int(fs[i+1][-8:-4]) for i in range(len(df)) if df[i]>4*med+4]
    sz=set(Image.open(f).size for f in fs); print(os.path.basename(d),len(fs),sz,'mean %d-%d'%(m.min(),m.max()),'glitch',gl,'jump',jump,'still',int((df<.15).sum()))
    p=[fs[round(k*(len(fs)-1)/9)] for k in range(10)]; i=[Image.open(f).resize((248,441)) for f in p]; w=Image.new('RGB',(2480,441))
    for k,x in enumerate(i): w.paste(x,(k*248,0))
    w.save(S+'chk_'+os.path.basename(d)+'.jpg',quality=88)
