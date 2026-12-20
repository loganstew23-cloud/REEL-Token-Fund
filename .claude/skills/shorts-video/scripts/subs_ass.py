import json,re,sys
w=[x for x in json.load(open(sys.argv[1]))['words'] if x['type']=='word']
groups=[];g=[]
for x in w:
    g.append(x)
    if len(g)==3 or re.search(r'[.,?!"]$',x['text']): groups.append(g);g=[]
if g: groups.append(g)
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h}:{m:02d}:{s:05.2f}"
def esc(s): return s.replace('{','(').replace('}',')')
out=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 2","",
"[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: W,Inter ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00201A14,&H80000000,0,0,0,0,100,100,1,0,1,5,2,2,80,80,560,1","",
"[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi,g in enumerate(groups):
    gend=g[-1]['end']+0.12
    if gi+1<len(groups): gend=min(gend+0.3,groups[gi+1][0]['start'])
    for i,x in enumerate(g):
        st=x['start']; en=g[i+1]['start'] if i+1<len(g) else gend
        txt=' '.join(("{\\c&H3AD7FF&}"+esc(y['text'])+"{\\c&HFFFFFF&}") if j==i else esc(y['text']) for j,y in enumerate(g))
        out.append(f"Dialogue: 0,{ts(st)},{ts(en)},W,,0,0,0,,{txt}")
open(sys.argv[2],'w').write('\n'.join(out)+'\n')
print(len(groups),'groups')
