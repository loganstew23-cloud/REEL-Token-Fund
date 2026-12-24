"""python3 sheet.py NN t,t,t [top|bot|all]: single test pictures side by side -> renders/tmp/key/cmp.jpg"""
import sys; from PIL import Image
K='/home/user/reel-token-fund/.claude/skills/shorts-video/out/the-phone/renders/tmp/key/'; n,t,w=sys.argv[1],sys.argv[2].split(','),(sys.argv+['all'])[3]
I=[Image.open(f'{K}s{n}_{x}.jpg') for x in t]; W,H=I[0].size; a,b={'top':(.16,.53),'bot':(.585,.94),'all':(.15,.94)}[w]; a,b=int(a*H),int(b*H); c=3 if w!='all' else 4
O=Image.new('RGB',(W*min(c,len(I)),(b-a)*-(-len(I)//c)))
for i,q in enumerate(I): O.paste(q.crop((0,a,W,b)),(W*(i%c),(b-a)*(i//c)))
O.save(K+'cmp.jpg')
