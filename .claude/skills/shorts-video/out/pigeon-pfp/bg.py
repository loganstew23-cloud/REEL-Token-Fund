import sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter; import math; from PIL import ImageEnhance
src, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
C = {i: ('#4a4a50', '#08080a') for i in range(1, 7)}   # middle, edge
h=lambda c: tuple(int(c[i:i+2],16) for i in (1,3,5))
sheet=Image.new('RGB',(N*3+40*4,N*2+40*3),'#2b2b30')
for i in C:
    a,b=map(h,C[i]); g=Image.radial_gradient('L').resize((N,N)); bg=Image.composite(Image.new('RGB',(N,N),b),Image.new('RGB',(N,N),a),g)
    r=Image.new('L',(N,N),0); d=ImageDraw.Draw(r)
    for k in range(12): t=k*math.pi/6; d.polygon([(N/2,N/2)]+[(N/2+N*math.cos(t+q),N/2+N*math.sin(t+q)) for q in (0,.26)],fill=16)
    bg.paste('#ffffff',(0,0),r); p=Image.open(f'{src}/shot99_{i:.2f}.png').convert('RGBA').resize((N,N),Image.LANCZOS)
    A=p.split()[3]; q=ImageEnhance.Contrast(ImageEnhance.Color(p.convert('RGB')).enhance(1.35)).enhance(1.08); p=Image.merge('RGBA',(*q.split(),A)); ink=A.filter(ImageFilter.MaxFilter(max(1,N//170)*2+1)).filter(ImageFilter.GaussianBlur(.8)); w=max(3,N//75)*2+1; o=A.filter(ImageFilter.MaxFilter(w)).filter(ImageFilter.GaussianBlur(1)); bg.paste('#ffffff',(0,0),o); bg.paste('#14121f',(0,0),ink); bg.paste(p,(0,0),p); bg.save(f'{out}/pfp_{i}.png')
    x,y=40+((i-1)%3)*(N+40),40+((i-1)//3)*(N+40); m=Image.new('L',(N,N),0); ImageDraw.Draw(m).ellipse((0,0,N-1,N-1),fill=255); sheet.paste(bg,(x,y),m)
    d=ImageDraw.Draw(sheet); d.text((x+6,y+2),str(i),fill='white',font=ImageFont.truetype('DejaVuSans-Bold.ttf',N//9))
sheet.save(f'{out}/options.png')
