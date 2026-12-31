"""Places everything that is not a playable piece: terrain samples, rocks, plants, perches. Plain Python with numpy -> Art/Wueste/Karte.json"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
import json
from Plan import *
R=np.random.default_rng(31); u=R.uniform; ART=ROOT/'Art/Wueste'; STUECKE=json.loads((ART/'Stuecke.json').read_text()); FORM=json.loads((ART/'Gewaechs.json').read_text())
N=505; CELL=90.; C=(np.arange(N)-(N-1)/2)*CELL; X,Y=np.meshgrid(C,C); H=height(X,Y)
def hz(x,y):
    """Bilinear height of the terrain as Unreal will build it."""
    fx=(np.asarray(x,float)-C[0])/CELL; fy=(np.asarray(y,float)-C[0])/CELL; i=np.clip(fx.astype(int),0,N-2); j=np.clip(fy.astype(int),0,N-2); a=fx-i; b=fy-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
WAY=[(deck(n,60.)[0],DECKS[n][1]/2) for n in DECKS]
def lanes(x,y,room):
    """True where a tall object keeps clear of walkways, walls, vines, needles and the start."""
    ok=np.hypot(x-START[0],y-START[1])>500+room
    for c,h in WAY: ok&=distance(c,x,y)>h+room
    for n in WALLS: ok&=distance(wall_line(n),x,y)>150+room
    for n,v in VINES.items(): ok&=(distance(vine_line(n),x,y)>260+room)&(np.hypot(x-v[4][0],y-v[4][1])>240+room)
    for sx,sy,r,_ in STUMPS.values(): ok&=np.hypot(x-sx,y-sy)>r+room
    for p in FEET: ok&=np.hypot(x-p[0],y-p[1])>420+room
    return ok
def clumps(x,y,size,seed): return .5+.25*(np.sin(x/size+seed)*np.cos(y/size*1.1-seed)+np.sin((x+y)/size*.63+2*seed))
inst={}; stat=[]; taken=[]
def scatter(mesh,x,y,s,cull,sink=3.,tilt=0.):
    n=len(x); inst.setdefault('%s|%d'%(mesh,cull),[]); inst['%s|%d'%(mesh,cull)]+=np.round(np.stack([x,y,hz(x,y)-sink*s,s,u(0,360,n),u(-tilt,tilt,n) if tilt else np.zeros(n),u(-tilt,tilt,n) if tilt else np.zeros(n)],1),2).tolist()
def static(mesh,x,y,z,s,yaw=0.,pitch=0.,roll=0.,solid=False,group='Bewuchs'): stat.append([mesh,round(float(x),1),round(float(y),1),round(float(z),1),list(map(float,s)) if isinstance(s,(tuple,list)) else [float(s)]*3,float(yaw),float(pitch),float(roll),bool(solid),group])
def low(x,y,r):
    """Lowest ground below a rock of this radius, so that nothing hangs out of a cliff."""
    a=np.linspace(0,math.tau,16,endpoint=False); return float(min(hz(x+np.cos(a)*r,y+np.sin(a)*r).min(),hz(x+np.cos(a)*r*.5,y+np.sin(a)*r*.5).min(),hz(x,y)))
def spots(count,lo,hi,far,room,gap,seed,wet=1.35,box=1.35):
    """Random places with a minimum distance to lanes and to everything placed before."""
    r=np.random.default_rng(seed); x=r.uniform(-AX*box,AX*box,count*40); y=r.uniform(-AY*box,AY*box,count*40); e=edge(x,y); k=(e>lo)&(e<hi)&(distance(ROUTE,x,y)>far)&(pond(x,y)>wet)&lanes(x,y,room)&(np.hypot(x-DEN[0],y-DEN[1])>1100); out=[]
    for a,b in zip(x[k],y[k]):
        if all((a-c)**2+(b-d)**2>(gap+g)**2 for c,d,g in taken): taken.append((a,b,gap)); out.append((a,b,r))
        if len(out)==count: break
    return out
# ---- landmarks and perches: the vulture rests on four needles beside the lines
PERCH=[((-5200,1300),'Nadel_0',.62,15.),((5900,-2600),'Nadel_1',.80,13.),((-600,-6100),'Nadel_0',.55,14.),((1500,5000),'Nadel_1',.78,16.)]
seats=[]
for (x,y),m,s,rest in PERCH:
    z=float(hz(x,y))-60*s; static(m,x,y,z,s,(x*.7)%360,solid=True,group='Felsen'); taken.append((x,y,520)); seats.append([x,y,round(z+FORM[m]['axis']*s,1),rest])
for x,y,yaw,s in ((-9300,8600,25,.95),(12600,-6900,-62,.8)): static('Felsbogen',x,y,float(hz(x,y))-60,s,yaw,solid=True,group='Felsen'); taken.append((x,y,1500))
for j,(x,y,r) in enumerate(spots(13,.40,.96,1050,700,900,5)): s=r.uniform(.75,1.35); static('Tafelfels',x,y,low(x,y,480*s)-30*s,(s,s,s*r.uniform(.8,1.5)),r.uniform(0,360),solid=True,group='Felsen')
for j,(x,y,r) in enumerate(spots(20,.30,1.,850,520,500,6)): s=r.uniform(.55,1.15); static('Nadel_%d'%(j%2),x,y,low(x,y,180*s)-50*s,s,r.uniform(0,360),solid=True,group='Felsen')
for j,(x,y,r) in enumerate(spots(46,1.02,1.13,800,500,430,7)): s=r.uniform(1.2,2.6); m=('Tafelfels','Nadel_1','Nadel_0')[j%3]; static(m,x,y,low(x,y,(480,190,150)[j%3]*s)-60*s,(s,s,s*r.uniform(.8,1.3)),r.uniform(0,360),r.uniform(-4,4),r.uniform(-4,4),True,'Felsen')
for j,(x,y,r) in enumerate(spots(120,0,1.02,430,170,190,8)): s=r.uniform(.55,1.7); static('Brocken_%d'%(j%5),x,y,low(x,y,110*s)-14*s,s,r.uniform(0,360),r.uniform(-9,9),r.uniform(-9,9),True,'Felsen')
# ---- fallen blocks round the aqueduct
for j,(x,y,r) in enumerate([(a,b,np.random.default_rng(90+j)) for j,(a,b) in enumerate([place('A',s,o) for s,o in ((900,640),(2500,-700),(3900,620),(5600,690),(7000,-760),(9900,720),(10700,-690))])]): static('Brocken_2',x,y,float(hz(x,y))-20,r.uniform(.4,.8),r.uniform(0,360),r.uniform(-14,14),0,True,'Felsen')
def tree(mesh,x,y,s,yaw,rad,hgt): static(mesh,x,y,float(hz(x,y))-8,s,yaw,group='Bäume'); static('HUELLE',x,y,float(hz(x,y))+hgt*s/2-40,(rad*s/50,rad*s/50,hgt*s/100),0,solid=True,group='Bäume')
# ---- oasis: palms, reed, green grass
r=np.random.default_rng(41); placed=[]
while len(placed)<46:
    a=r.uniform(0,math.tau); q=r.uniform(1.14,1.95); x=OASIS[0]+math.cos(a)*OASIS[2]*q; y=OASIS[1]+math.sin(a)*OASIS[3]*q
    if distance(ROUTE,x,y)<430 or not lanes(np.array([x]),np.array([y]),150)[0] or any(math.hypot(x-c,y-d)<250 for c,d in placed): continue
    placed.append((x,y)); taken.append((x,y,120)); tree('Palme_%d'%(len(placed)%3),x,y,r.uniform(.8,1.25),r.uniform(0,360),27,340)
for j,(x,y,r) in enumerate(spots(26,.05,.98,520,430,420,43,wet=2.0)): tree('Akazie_%d'%(j%2),x,y,r.uniform(.8,1.25),r.uniform(0,360),27,300)
for j,(x,y,r) in enumerate(spots(70,.05,1.,400,230,170,44,wet=2.1)): static('Saeulenkaktus_%d'%(j%2),x,y,float(hz(x,y))-10,r.uniform(.75,1.5),r.uniform(0,360),solid=True,group='Kakteen')
n=1500; a=u(0,math.tau,n); q=u(.94,1.16,n); x=OASIS[0]+np.cos(a)*OASIS[2]*q; y=OASIS[1]+np.sin(a)*OASIS[3]*q; k=(clumps(x,y,210,3.)>.42); scatter('Gras_Schilf',x[k][:620],y[k][:620],u(.6,1.15,k[:].sum())[:620],9000,6)
n=9000; a=u(0,math.tau,n); q=1.06+np.abs(R.normal(0,.42,n)); x=OASIS[0]+np.cos(a)*OASIS[2]*q; y=OASIS[1]+np.sin(a)*OASIS[3]*q; k=distance(ROUTE,x,y)>170; scatter('Gras_2',x[k],y[k],u(.5,1.15,k.sum()),4200)
n=520; a=u(0,math.tau,n); q=u(1.1,1.8,n); x=OASIS[0]+np.cos(a)*OASIS[2]*q; y=OASIS[1]+np.sin(a)*OASIS[3]*q; k=clumps(x,y,300,7.)>.5; scatter('Wuestenblume',x[k],y[k],u(.8,1.5,k.sum()),5000,1)
# ---- cover for stalking: shrubs and tall grass in thickets, denser beside the route and round the salt pan
def field(n,size,seed,thick,near): x=u(-AX,AX,n); y=u(-AY,AY,n); d=distance(ROUTE,x,y); k=(edge(x,y)<1.02)&(pond(x,y)>1.25)&(d>near)&(u(0,1,n)<np.clip((clumps(x,y,size,seed)-.52)*thick,0,1)*(1-.55*smooth(900,3200,d)))&(distance(FEET,x,y)>330); return x[k],y[k]
x,y=field(17000,640,1.7,3.4,235); k=lanes(x,y,30); x,y=x[k],y[k]; scatter('Busch_Dorn',x,y,u(.85,1.55,len(x)),8000,4); bushes=len(x)
x,y=field(60000,640,1.9,3.2,205); scatter('Gras_1',x,y,u(.8,1.35,len(x)),6000)
x,y=field(60000,380,5.,1.5,150); scatter('Gras_0',x,y,u(.6,1.3,len(x)),4200)
# a thicket within throwing range of every perch, so that the bird can be stalked by day
r=np.random.default_rng(58); hides=[]
for px,py,_,_ in seats:
    best=None
    for k in range(72):
        w=k*math.tau/72; x=px+math.cos(w)*1650; y=py+math.sin(w)*1650; far=float(distance(ROUTE,x,y)); ok=far>620 and pond(x,y)>1.5 and lanes(np.array([x]),np.array([y]),330)[0] and all(math.hypot(x-c,y-d)>g+330 for c,d,g in taken); away=math.hypot(x-START[0],y-START[1])
        if ok and (best is None or away<best[0]): best=(away,x,y)
    if best is None: raise Exception(('keine Deckung',px,py))
    _,x,y=best; hides.append([round(x),round(y)]); taken.append((x,y,360)); w=r.uniform(0,math.tau,34); q=340*np.sqrt(r.random(34)); q=np.where(q<75,75+q,q); scatter('Busch_Dorn',x+np.cos(w)*q,y+np.sin(w)*q,r.uniform(1.15,1.6,34),8000,4); w=r.uniform(0,math.tau,60); q=430*np.sqrt(r.random(60)); scatter('Gras_1',x+np.cos(w)*q,y+np.sin(w)*q,r.uniform(1.,1.4,60),6000)
print('DECKUNG',hides)
a=u(0,math.tau,150); q=u(1050,1700,150); x=DEN[0]+np.cos(a)*q; y=DEN[1]+np.sin(a)*q; scatter('Busch_Dorn',x,y,u(.9,1.6,150),8000,4)
x,y=field(9000,900,3.,1.4,260); scatter('Agave',x[:420],y[:420],u(.7,1.5,len(x[:420])),6500); scatter('Kugelkaktus',x[420:720],y[420:720],u(.6,1.3,len(x[420:720])),6500,2)
n=5200; x=u(-AX,AX,n)*1.06; y=u(-AY,AY,n)*1.06; k=(edge(x,y)<1.005)&(pond(x,y)>1.05)&(distance(ROUTE,x,y)>190)&(clumps(x,y,700,9.)>.5); x,y=x[k],y[k]; kind=R.integers(0,5,len(x))
for j in range(5): q=kind==j; scatter('Brocken_%d'%j,x[q],y[q],u(.05,.24,q.sum())**1.,7000,10,20)
# agaves with golden rim mark every edge to jump from, like the golden ferns of the forest
for name in DECKS:
    c,w,_=deck(name,30.); s=np.gradient(c,axis=0)[:,:2]; s/=np.linalg.norm(s,axis=1)[:,None]
    for e in (0,len(c)-1):
        if DECKS[name][0][0 if e==0 else -1][2] is None: continue
        for sg in (-1,1): f=c[e,:2]+np.array([-s[e][1],s[e][0]])*sg*w*.41+s[e]*(48 if e==0 else -48); inst.setdefault('Agave|9000',[]).append([round(float(f[0]),1),round(float(f[1]),1),round(float(c[e,2])-3,1),.52,float(u(0,360)),0.,0.])
t=np.gradient(ROUTE,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
for m,i in enumerate(range(4,len(ROUTE)-1,11)): sg=1 if m%2 else -1; p=ROUTE[i]+np.array([-t[i][1],t[i][0]])*sg*u(240,320); scatter('Agave',np.array([p[0]]),np.array([p[1]]),np.array([u(.8,1.2)]),9000)
# ---- worn stones round the salt pan: the heavy beast rubs its plates on them and can be lured into them
for j,(dx,dy,s) in enumerate(((560,860,1.05),(620,-320,.95),(-420,560,.92),(1350,1150,1.1),(-900,-520,1.))): x,y=DEN[0]+dx,DEN[1]+dy; static('Reibestein',x,y,float(hz(x,y))-40,s,j*77,solid=True,group='Tiere'); taken.append((x,y,150))
# ---- herds of runners on the open plain, single foxes near cover
r=np.random.default_rng(77); herd=[]
def stand(cx,cy,radius,room):
    for k in range(600):
        a=r.uniform(0,math.tau); q=radius*math.sqrt(r.random())*(1+k/300); x=cx+math.cos(a)*q; y=cy+math.sin(a)*q
        if edge(x,y)<.97 and pond(x,y)>1.3 and lanes(np.array([x]),np.array([y]),60)[0] and all(math.hypot(x-c,y-d)>g+room for c,d,g in taken) and all(math.hypot(x-h[2],y-h[3])>room*1.5 for h in herd): return x,y
    raise Exception(('kein Platz',cx,cy))
for name,x,y,n in (('Ostherde',9800,900,6),('Dünenherde',-8200,-9000,5),('Nordherde',-9000,5200,4),('Oasenherde',900,3600,4)):
    for i in range(n): a,b=stand(x,y,1300,170); herd.append(['Sandlaeufer',name,round(a,1),round(b,1),round(float(hz(a,b)),1),round(float(r.uniform(.86,1.1) if i else 1.16),3)])
for i,(x,y) in enumerate([(-6400,8400),(3900,-9600),(11500,4300),(-12600,-5300),(5200,2300),(-3800,-2600),(700,8600)]): a,b=stand(x,y,500,90); herd.append(['Sandfuchs','Sandfuchs %d'%(i+1),round(a,1),round(b,1),round(float(hz(a,b)),1),round(float(r.uniform(.9,1.1)),3)])
fence=[[math.cos(a)*AX*1.115,math.sin(a)*AY*1.115,math.degrees(math.atan2(AY*math.cos(a),-AX*math.sin(a)))] for a in np.linspace(0,math.tau,72,endpoint=False)]
route=[[x,y,round(float(hz(x,y)),1)] for x,y in TRAIL]
data=dict(size=N,cell=CELL,heights=np.round(H,1).ravel().tolist(),stat=stat,inst=inst,route=route,start=[*START,round(float(hz(*START)),1)],den=[*DEN,round(float(hz(*DEN)),1)],vines={k:v[:4] for k,v in VINES.items()},pieces=STUECKE,fence=fence,seats=seats,pond=OASIS,water=WATER,forms={k:[v['mat'],v['solid']] for k,v in FORM.items()})
data['herden']=herd; data['territory']=[[x,y,round(float(hz(x,y)),1)] for x,y in (DEN[:2],(9600,-8500),(6900,-8700),(7100,-10200),(9800,-9900))]
(ART/'Karte.json').write_text(json.dumps(data)); print('STREUUNG static',len(stat),'instances',{k:len(v) for k,v in inst.items()},'bushes',bushes,'seats',seats)
