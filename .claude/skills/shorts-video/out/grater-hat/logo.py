from PIL import Image,ImageDraw,ImageFilter
import math
S=4;W,H=900*S,660*S
def c_mask(grow):
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);cx,cy=450*S,330*S;g=grow*S
    a,b=300*S+g,215*S+g; d.ellipse((cx-a,cy-b,cx+a,cy+b),fill=255)
    a,b=188*S-g,112*S-g; d.ellipse((cx-a+8*S,cy-b,cx+a+8*S,cy+b),fill=0)
    o=52*S-g; d.polygon([(cx+110*S,cy-o),(cx+400*S,cy-o*1.05),(cx+400*S,cy+o*1.05),(cx+110*S,cy+o)],fill=0)
    return m.filter(ImageFilter.GaussianBlur(5*S)).point(lambda v:255 if v>127 else 0)
im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
d.ellipse((30*S,20*S,870*S,640*S),fill=(200,70,20,255));d.ellipse((46*S,36*S,854*S,624*S),fill=(10,20,42,255))
im.paste((236,232,224,255),mask=c_mask(20));im.paste((214,72,14,255),mask=c_mask(0))
im.resize((900,660),Image.LANCZOS).save('logo.png')
