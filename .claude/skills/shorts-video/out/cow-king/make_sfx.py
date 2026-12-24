import json,subprocess,os,concurrent.futures as cf
D=os.path.dirname(os.path.abspath(__file__))+'/'
P=dict(kneel=("many people sitting down at once, cloth rustling and many soft knee thumps on the ground, close, continuous",2),
shoe=("one rubber sneaker being pulled off a foot and dropped on stone, light, close",1.2),
pen=("pen quickly signing a signature on paper on a clipboard, close, scratchy",1.2),
grass=("magical cartoon sound of grass and leaves quickly sprouting and unfolding, soft swish and pop, bright",2.5),
land=("huge soft heavy thing sitting down on thick grass, big cushioned whump with leaves rustle, midrange",1.6),
milk=("steady continuous rain shower on a street, dense constant patter, bright, no thunder, no wind",5),
spoon=("metal spoon clinking in a cereal bowl, crunchy cereal, one bite",1.4),
jet=("small jet plane passing by at a distance, soft whoosh, bright, gentle",3),
bigmoo=("one deep calm long cow moo, single cow, outdoors, close",2.5),
planemoo=("a full plane of people all saying moo together, funny human crowd mooing like cows, indoors",3),
babymoo=("a cute baby making one tiny short moo sound, baby voice, close",1.2),
bag=("leather handbag softly hitting a shoulder, light cartoon thwack, coins jingle inside",1),
slide=("large heavy soft object slowly sliding past outside an airplane cabin, low creak, muffled whoosh",2.2),
tinymoo=("a man making one very tiny quiet shy moo, human voice, close, short",1.2),
touch=("small plane gently set down on grass, soft thump, suspension squeak, leaves rustle",1.6),
paper=("newspaper being unfolded and shaken once, close, crisp",1.2),
goat=("one short cheerful goat bleat, outdoors, medium distance",1.2),
knock=("three polite knocks on a wooden door, close",1.2),
click=("one ballpoint pen click, close, crisp",.8))
def go(k):
    p,d=P[k]; o=D+f'sfx/{k}.mp3'
    if os.path.exists(o) and os.path.getsize(o)>3000: return k,'have'
    r=subprocess.run(['curl','-sS','-o',o,'-w','%{http_code}','-X','POST','https://api.elevenlabs.io/v1/sound-generation','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=p,duration_seconds=max(.5,d),prompt_influence=.5))],capture_output=True,text=True); return k,r.stdout+r.stderr
with cf.ThreadPoolExecutor(4) as e: print(list(e.map(go,P)))
S=json.load(open(D+'shots.json'))
def t(s,f): return round(S[s-1]['cut_in']+(f-1)/12,2)
E=[('kneel',1,9,-28,1.9),('shoe',2,31,-26,1.1),('pen',3,33,-26,1.1),('grass',4,27,-27,2.4),('land',4,60,-24,1.5),('milk',5,1,-33,4.1),('spoon',5,43,-27,1.0),('jet',6,9,-31,2.6),('bigmoo',7,36,-26,1.2),('planemoo',8,29,-28,1.9),('babymoo',9,13,-22,.9),('bag',9,31,-23,.9),('slide',10,8,-29,1.8),('tinymoo',11,63,-20,.6),('touch',12,12,-24,1.3),('paper',13,8,-28,1.1),('goat',14,19,-26,1.0),('knock',15,13,-24,1.1),('click',15,64,-23,.6)]
json.dump([dict(sfx=k,t=t(s,f),db=db,dur=d,fi=.03,fo=round(min(.5,d*.35),2),ss=0) for k,s,f,db,d in E],open(D+'sfx.json','w'),indent=1)
