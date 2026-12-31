"""Places everything that is not a playable piece: terrain samples, giants, plants, rocks, lights. Plain Python -> Art/Leuchtwald/Karte.json"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
R=np.random.default_rng(31); u=R.uniform; STUECKE=json.loads((ROOT/'Art/Leuchtwald/Stuecke.json').read_text())
N=1009; C=(np.arange(N)-(N-1)/2)*60.; X,Y=np.meshgrid(C,C); H=height(X,Y)
def hz(x,y):
    """Bilinear height of the terrain as Unreal will build it."""
    fx=(np.asarray(x)-C[0])/60; fy=(np.asarray(y)-C[0])/60; i=np.clip(fx.astype(int),0,N-2); j=np.clip(fy.astype(int),0,N-2); a=fx-i; b=fy-j
    return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
WAY=[(deck(n,60.)[0],DECKS[n][1]/2) for n in DECKS]
def lanes(x,y,room,low=300.):
    """True where a tall object keeps clear of walkways, walls, vines and steps."""
    ok=np.ones(np.shape(x),bool)
    for c,h in WAY: ok&=distance(c,x,y)>h+room
    for a,b,wy,sg,_,_ in WALLS.values(): ok&=distance(np.array([[t,wy+sg*80] for t in np.linspace(a,b,20)]),x,y)>90+room
    for vx,vy,_,d,_ in VINES.values(): ok&=distance(np.array([[vx+t*d,vy] for t in np.linspace(-600,950,20)]),x,y)>260+room
    for sx,sy,r,_ in STUMPS.values(): ok&=np.hypot(x-sx,y-sy)>r+room
    return ok
def bole_gap(x,y,z0=250.):
    g=np.full(np.shape(x),1.e9)
    for i,(gx,gy,s,yaw) in enumerate(ALL):
        d=np.hypot(x-gx,y-gy); near=d<1300
        for k in np.flatnonzero(near): g[k]=min(g[k],d[k]-(girth(i,foot(i)+z0,math.degrees(math.atan2(y[k]-gy,x[k]-gx))) or 0))
    return g
inst={}; stat=[]; light=[]
def scatter(mesh,mat,x,y,z,s,yaw,pitch=0.,roll=0.,cull=5200,solid=False):
    key='%s|%s|%d|%d'%(mesh,mat or '',cull,solid); inst.setdefault(key,[]); n=np.size(x); B=lambda v: np.broadcast_to(v,n)
    inst[key]+=np.round(np.stack([B(x),B(y),B(z),B(s),B(yaw),B(pitch),B(roll)],1),2).tolist()
def static(mesh,x,y,z,s,yaw=0.,pitch=0.,roll=0.,mat=None,solid=False,group='Bewuchs'): stat.append([mesh,round(float(x),1),round(float(y),1),round(float(z),1),list(map(float,s)) if isinstance(s,(tuple,list)) else [float(s)]*3,float(yaw),float(pitch),float(roll),mat,bool(solid),group])
def glow(x,y,z,power,radius,rgb,fog=.12): light.append([round(float(x),1),round(float(y),1),round(float(z),1),power,radius,list(rgb),fog])
def clumps(x,y,size,seed): return .5+.25*(np.sin(x/size+seed)*np.cos(y/size*1.1-seed)+np.sin((x+y)/size*.63+2*seed))
# ---- giants, their roots and wild mushrooms
for i,(x,y,s,yaw) in enumerate(GIANTS):
    static('tree_Urwald',x,y,foot(i),s,yaw,group='Riesen'); static('/Game/Leuchtwald/Formen/Stammhuelle',x,y,foot(i),s,yaw,solid=True,group='Riesen',mat='HIDDEN')
    for k in range(6):
        a=math.radians(k*60+u(-18,18)+yaw); r=(girth(i,foot(i)+130,math.degrees(a)) or 400)+u(60,190); px,py=x+math.cos(a)*r,y+math.sin(a)*r
        if distance(ROUTE,px,py)>420 and lanes(np.array([px]),np.array([py]),150)[0] and bank(px,py)>40: static('root_cluster_010' if k%2 else 'root_cluster_020',px,py,hz(px,py)-22,u(1.3,2.2),math.degrees(a)+12,group='Wurzeln')
    if i<9 or i in (12,13,19):
        a=u(0,360); z=foot(i)+u(330,420)
        for k in range(int(u(9,14))):
            r=girth(i,z,a); 
            if r is None: break
            q=math.radians(a); sc=u(.42,.85); px,py=x+math.cos(q)*(r+70*sc),y+math.sin(q)*(r+70*sc); free=all(np.hypot(c[:,0]-px,c[:,1]-py).min()>h+190*sc or abs(np.interp(0,[0],[c[np.hypot(c[:,0]-px,c[:,1]-py).argmin(),2]])-z)>330 for c,h in WAY)
            if free and (z-hz(px,py)>420 or distance(ROUTE,px,py)>380): static('/Game/Leuchtwald/Formen/Kappe',px,py,z-128*sc,sc,u(0,360),u(-4,4),u(-4,4),solid=True,group='Pilze')
            a+=math.degrees(210*sc/r)*1.25; z+=u(70,125)
# ---- mushroom steps up the broken giants
for n,(a0,turn,count) in STEPS.items():   # no dice in here
    x,y,r,top=STUMPS[n]; g=ground(x+math.cos(math.radians(a0))*r,y+math.sin(math.radians(a0))*r); dz=(top-g)/(count+1)
    for k in range(count):
        a=math.radians(a0+turn*k*(318./(r+122)*57.3)); static('/Game/Leuchtwald/Formen/Kappe',x+math.cos(a)*(r+122),y+math.sin(a)*(r+122),g+dz*(k+1)-135.5,1.,k*73,solid=True,group='Stufen')
        if k%3==1: glow(x+math.cos(a)*(r+150),y+math.sin(a)*(r+150),g+dz*(k+1)-90,1.1,420,(255,150,60))
# ---- plants on the floor
n=52000; x=u(-13000,13000,n); y=u(-10200,11200,n); d=distance(ROUTE,x,y); z=hz(x,y); e=edge(x,y); keep=(e<1.10)&(bank(x,y)>35)&(u(0,1,n)<np.clip(clumps(x,y,430,1.7)*1.5-.12,0.05,1)*smooth(120,430,d))&(distance(FEET,x,y)>170); x,y,z,d=x[keep],y[keep],z[keep],d[keep]; g=bole_gap(x,y,150); k=g>-30; x,y,z,d=x[k],y[k],z[k],d[k]; n=len(x); tone=clumps(x,y,900,4.1)+u(-.22,.22,n); kind=R.integers(0,3,n); size=u(1.0,2.5,n)*(1.+.25*(d>900))
for j in range(3):
    for mat,sel in (('Amethyst',tone>.52),('Azur',(tone<=.52)&(tone>.24)),('fern_02',tone<=.24)): q=(kind==j)&sel; scatter('fern_02%d'%j,mat,x[q],y[q],z[q]-4,size[q],u(0,360,q.sum()),u(-6,6,q.sum()),u(-6,6,q.sum()))
ferns=n; n=9000; x=u(-12800,12800,n); y=u(-10000,11000,n); k=(edge(x,y)<1.08)&(bank(x,y)>10)&(distance(ROUTE,x,y)>190)&(u(0,1,n)<clumps(x,y,300,8.)*1.1-.1); x,y=x[k],y[k]; kind=R.integers(0,3,len(x))
for j in range(3): q=kind==j; scatter('nettle_plant%d'%j,None,x[q],y[q],hz(x[q],y[q])-3,u(3.4,7.5,q.sum()),u(0,360,q.sum()),cull=3800)
n=1500; x=u(-12000,12000,n); y=u(-9500,10500,n); k=(edge(x,y)<1.05)&(bank(x,y)>60)&(distance(ROUTE,x,y)>230); x,y=x[k],y[k]; kind=R.integers(0,3,len(x))
for j in range(3): q=kind==j; scatter('dry_branches_medium_01%d'%j,None,x[q],y[q],hz(x[q],y[q])+4,u(1.2,2.6,q.sum()),u(0,360,q.sum()),cull=3500)
# ---- golden fern lights both sides of the escape route and marks every edge to jump from
L=np.arange(4,len(ROUTE)-1,8); t=np.gradient(ROUTE,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
for m,i in enumerate(L):
    sg=1 if m%2 else -1
    for q in range(2):
        px,py=ROUTE[i]+np.array([-t[i][1],t[i][0]])*sg*u(235,330)+t[i]*u(-90,90)
        if bank(px,py)>30: scatter('fern_02%d'%(q%3),'Goldfarn',px,py,hz(px,py)-3,u(1.,1.7),u(0,360))
for name in [n for n in DECKS if n not in NEW]:
    c,w,_=deck(name,30.); s=np.gradient(c,axis=0)[:,:2]; s/=np.linalg.norm(s,axis=1)[:,None]; nrm=np.stack([-s[:,1],s[:,0]],1); n=int(len(c)*1.5); i=R.integers(2,len(c)-2,n); o=u(.70,.97,n)*R.choice([-1,1],n)*w/2; p=c[i,:2]+nrm[i]*o[:,None]; kind=R.integers(0,3,n)
    for j in range(3): q=kind==j; scatter('fern_02%d'%j,['Amethyst','Azur','fern_02'][(j+len(name)+ord(name[1]))%3],p[q,0],p[q,1],c[i[q],2]-7,u(.42,.95,q.sum()),u(0,360,q.sum()),u(-12,12,q.sum()),u(-12,12,q.sum()),cull=4600)
    n=int(len(c)*7); i=R.integers(0,len(c),n); o=np.sign(u(-1,1,n))*u(.05,1,n)**.45*w/2*.99; p=c[i,:2]+nrm[i]*o[:,None]; kind=R.integers(0,3,n)
    for j in range(3): q=kind==j; scatter('moss_01%d'%j,None,p[q,0],p[q,1],c[i[q],2]-3.5,u(4.,9.,q.sum()),u(0,360,q.sum()),cull=2600)
    for e in (0,len(c)-1):
        if DECKS[name][0][0 if e==0 else -1][2] is None: continue
        for sg in (-1,1):
            f=c[e,:2]+nrm[e]*sg*w*.40+s[e]*(45 if e==0 else -45); scatter('fern_02%d'%(2 if sg>0 else 1),'Goldfarn',f[0],f[1],c[e,2]-6,u(.85,1.15),u(0,360),cull=9000)
for sx,sy,r,top in [STUMPS[n] for n in STUMPS if n!='H5']:
    a=u(0,math.tau,46); rr=u(.80,.97,46)*r; scatter('fern_020','Azur',sx+np.cos(a[:23])*rr[:23],sy+np.sin(a[:23])*rr[:23],top-7,u(.5,1.1,23),u(0,360,23)); scatter('fern_021','Amethyst',sx+np.cos(a[23:])*rr[23:],sy+np.sin(a[23:])*rr[23:],top-7,u(.5,1.1,23),u(0,360,23))
# ---- rocks: small ones without collision on the shore, large ones off the lanes
n=900; x=u(-11800,11200,n); y=brook(x)+R.choice([-1,1],n)*(breadth(x)+u(-150,190,n)); k=distance(ROUTE,x,y)>230; x,y=x[k],y[k]; kind=R.integers(0,6,len(x)); s=u(.10,.52,len(x))
for j in range(6): q=kind==j; scatter('rock_moss_set_01%d'%j,None,x[q],y[q],hz(x[q],y[q])-10*s[q],s[q],u(0,360,q.sum()),u(-14,14,q.sum()),cull=7000)
def large(count,lo,hi,size,far,room,mesh,group,seed,solid=True,wet=60,sink=22):
    r=np.random.default_rng(seed); x=r.uniform(-14000,14000,count*30); y=r.uniform(-11500,12500,count*30); e=edge(x,y); k=(e>lo)&(e<hi)&(distance(ROUTE,x,y)>far)&lanes(x,y,room)&(bank(x,y)>wet)&(np.hypot(x-START[0],y-START[1])>900)&(np.abs(y-DEN[1])+np.abs(x-DEN[0])>900); x,y=x[k],y[k]; k=bole_gap(x,y)>90; x,y=x[k][:count],y[k][:count]
    for j,(px,py) in enumerate(zip(x,y)):
        s=r.uniform(*size); static(mesh%(j%6) if '%' in mesh else mesh,px,py,hz(px,py)-sink*s,s,r.uniform(0,360),r.uniform(-9,9) if group=='Felsen' else 0,r.uniform(-9,9) if group=='Felsen' else 0,solid=solid,group=group)
large(70,0,1.0,(.8,2.1),430,170,'rock_moss_set_01%d','Felsen',5); large(75,1.0,1.10,(1.8,4.6),600,300,'rock_moss_set_01%d','Felsen',6,wet=-500)
large(14,0,.97,(1.6,2.6),560,260,'dead_tree_trunk_020','Totholz',7); large(34,0,1.,(.8,1.9),420,160,'tree_stump_010','Totholz',8,sink=12)
large(20,.15,.99,(.95,1.45),900,620,'jacaranda_tree0','Bäume',9,wet=350,sink=45); large(86,1.0,1.30,(1.1,2.0),900,600,'jacaranda_tree0','Bäume',10,wet=-900,sink=45)
large(34,.1,1.,(1.3,2.7),560,420,'island_tree_010','Bäume',11,wet=220,sink=16); large(34,.1,1.05,(1.3,3.0),560,420,'island_tree_020','Bäume',12,wet=220,sink=16)
static('jacaranda_tree0',1500,-4740,2180,1.0,40,group='Bäume')
# ---- glowing calyx flowers with their light
def bed(x,y,count,power,seed,wet=True):
    r=np.random.default_rng(seed); done=0
    for _ in range(count*3):
        px,py=x+r.uniform(-150,150),y+r.uniform(-150,150)
        if done>=count or distance(ROUTE,px,py)<290 or not lanes(np.array([px]),np.array([py]),20)[0]: continue
        s=r.uniform(.55,1.55); static('Kelch',px,py,hz(px,py)-5,(s,s,s*r.uniform(1,1.5)),r.uniform(0,360),r.uniform(-11,11),r.uniform(-9,9),group='Kelche'); done+=1
    if done: glow(x,y,hz(np.array([x]),np.array([y]))[0]+115,power*.8,820,(255,158,112))
for j,x in enumerate(np.arange(-9400,9300,1130)):
    sg=-1 if j%2 else 1; bed(x,float(brook(x)+sg*(breadth(x)+25)),5,3.2,100+j)
for j,i in enumerate(range(9,len(ROUTE)-4,27)):
    sg=1 if j%3 else -1; p=ROUTE[i]+np.array([-t[i][1],t[i][0]])*sg*430
    if bank(*p)>20: bed(float(p[0]),float(p[1]),4,2.6,200+j)
# ---- moonlit fill so that no part of the lines sinks into black
for name in ('M2','M4','K1','K2','N1','N2','N3','N4','S1','S2','S3','S4','K5'):
    c,w,_=deck(name); p=c[len(c)//2]; glow(p[0],p[1],p[2]+420,1.5,1500,(96,140,255),.05)
for x,y in ((-8600,2900),(7600,4300),(7000,-4200),(-7600,-3600),(8900,300),(1000,6700),(-600,-5900)): glow(x,y,560,1.4,1700,(96,140,255),.05)
# ---- spring and fall at the eastern rim
FX=11950.; fy=float(brook(FX))
for w,dx,h,o in ((250,0,1150,-40),(150,55,1290,250),(120,40,1060,-300)):
    static('Sturz',FX+dx,fy+o,-30,(2.4,w/132,h/313),0,mat='Kaskade',group='Quelle')
r=np.random.default_rng(77)
for j in range(34):
    a=j/33; py=fy-950+1900*a; hgt=r.uniform(100,1250)*(1 if abs(py-fy)>420 else .85); static('rock_moss_set_01%d'%(j%6),FX+230+hgt*.35+r.uniform(-60,120),py,hgt-120,r.uniform(2.4,4.2),r.uniform(0,360),r.uniform(-15,15),r.uniform(-15,15),solid=True,group='Quelle')
for j in range(12): static('rock_moss_set_01%d'%(j%6),FX-250+r.uniform(-170,90),fy-520+95*j+r.uniform(-40,40),-40,r.uniform(.5,1.5),r.uniform(0,360),solid=True,group='Quelle')
glow(FX-420,fy,330,3.4,1900,(110,190,255),.3)
# ---- drifting spores
n=1500; x=u(-11000,11000,n); y=u(-8500,9500,n); scatter('PLANE','Sporen',x,y,hz(x,y)+u(30,900,n),u(.018,.06,n),u(0,360,n),u(42,128,n),cull=6500)
# ---- the slopes round the valley: undergrowth, boulders and trees, out of reach of all lanes. Own dice, nothing above moves.
r=np.random.default_rng(4711); n=30000; a=r.uniform(0,math.tau,n); q=r.uniform(1.03,1.27,n); x=np.cos(a)*11900*q-400; y=np.sin(a)*9500*q+600
k=(r.uniform(0,1,n)<np.clip(clumps(x,y,520,2.9)*1.5-.05,.12,1))&(np.hypot(x-FX,y-fy)>1500)&(bank(x,y)>200); x,y=x[k],y[k]; tone=clumps(x,y,1100,.7)+r.uniform(-.2,.2,len(x)); kind=r.integers(0,3,len(x)); size=r.uniform(1.8,4.2,len(x))
for j in range(3):
    for mat,sel in (('Amethyst',tone>.55),('Azur',(tone<=.55)&(tone>.27)),('fern_02',tone<=.27)): q=(kind==j)&sel; scatter('fern_02%d'%j,mat,x[q],y[q],hz(x[q],y[q])-8,size[q],r.uniform(0,360,q.sum()),cull=9000)
large(46,1.04,1.24,(2.4,6.),900,500,'rock_moss_set_01%d','Felsen',21,wet=-500,sink=60); large(44,1.04,1.24,(2.4,4.4),900,500,'island_tree_010','Bäume',22,wet=200,sink=20); large(30,1.05,1.26,(2.4,4.2),900,500,'island_tree_020','Bäume',23,wet=200,sink=20)
# ---- trees and rocks of the old rim leave the new passes, meadows and the gorge
raus=lambda s: s[10] in ('Felsen','Bäume','Totholz','Wurzeln') and ((passes(s[1],s[2])<330) or min(region('Auen',s[1],s[2]),region('Schlucht',s[1],s[2]))<0) and edge(s[1],s[2])>.93
weg=[s for s in stat if raus(s)]; stat=[s for s in stat if not raus(s)]; print('PASS frei',len(weg))
exec((Path(__file__).parent/'Weite.py').read_text(encoding='utf8'))
route=[[x,y,round(float(hz(x,y)),1)] for x,y in TRAIL]
steps=zaun()
data=dict(size=N,cell=60,heights=np.round(H,1).ravel().tolist(),stat=stat,inst=inst,light=light,route=route,start=[*START,round(float(hz(*START)),1)],den=[*DEN,round(float(hz(*DEN)),1)],vines={k:v[:4] for k,v in VINES.items()},pieces=STUECKE,fence=steps,fall=[FX,fy],pond=POND)
(ROOT/'Art/Leuchtwald/Karte.json').write_text(json.dumps(data)); print('STREUUNG ferns',ferns,'static',len(stat),'instances',sum(map(len,inst.values())),'lights',len(light)); from collections import Counter; print(Counter(s[10] for s in stat))
