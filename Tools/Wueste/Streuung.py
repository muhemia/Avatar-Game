"""Places everything that is not a playable piece on the race track: terrain samples, rocks, plants, perches. Plain Python with numpy -> Art/Wueste/Karte.json"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
import json
from Plan import *
R=np.random.default_rng(31); u=R.uniform; ART=ROOT/'Art/Wueste'; STUECKE=json.loads((ART/'Stuecke.json').read_text()); FORM=json.loads((ART/'Gewaechs.json').read_text())
CX=(np.arange(NX)-(NX-1)/2)*CELL; CY=(np.arange(NY)-(NY-1)/2)*CELL; X,Y=np.meshgrid(CX,CY); H=height(X,Y)
def hz(x,y):
    """Bilinear height of the terrain as Unreal will build it."""
    fx=(np.asarray(x,float)-CX[0])/CELL; fy=(np.asarray(y,float)-CY[0])/CELL; i=np.clip(fx.astype(int),0,NX-2); j=np.clip(fy.astype(int),0,NY-2); a=fx-i; b=fy-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
WAY=[(deck(n,60.)[0],DECKS[n][1]/2) for n in DECKS]+[(hurdle_line(n),60.) for n in HURDLES]
def lanes(x,y,room):
    """True where a tall object keeps clear of the track, the aqueducts, the walls and the start."""
    ok=(np.abs(offset(x,y))>HALF+room*.6)&(np.hypot(x-START[0],y-START[1])>500+room)
    for c,h in WAY: ok&=distance(c,x,y)>h+room
    for q in FEET: ok&=np.hypot(x-q[0],y-q[1])>420+room
    for q in PASSES: ok&=(np.abs(x-q)>620+room*.5)|(offset(x,y)>0)   # the two short cuts stay open
    return ok
def clumps(x,y,size,seed): return .5+.25*(np.sin(x/size+seed)*np.cos(y/size*1.1-seed)+np.sin((x+y)/size*.63+2*seed))
inst={}; stat=[]; taken=[]
def scatter(mesh,x,y,s,cull,sink=3.,tilt=0.):
    n=len(x); inst.setdefault('%s|%d'%(mesh,cull),[]); inst['%s|%d'%(mesh,cull)]+=np.round(np.stack([x,y,hz(x,y)-sink*s,s,u(0,360,n),u(-tilt,tilt,n) if tilt else np.zeros(n),u(-tilt,tilt,n) if tilt else np.zeros(n)],1),2).tolist()
def static(mesh,x,y,z,s,yaw=0.,pitch=0.,roll=0.,solid=False,group='Bewuchs'): stat.append([mesh,round(float(x),1),round(float(y),1),round(float(z),1),list(map(float,s)) if isinstance(s,(tuple,list)) else [float(s)]*3,float(yaw),float(pitch),float(roll),bool(solid),group])
def low(x,y,r):
    """Lowest ground below a rock of this radius, so that nothing hangs out of a cliff."""
    a=np.linspace(0,math.tau,16,endpoint=False); return float(min(hz(x+np.cos(a)*r,y+np.sin(a)*r).min(),hz(x+np.cos(a)*r*.5,y+np.sin(a)*r*.5).min(),hz(x,y)))
def spots(count,lo,hi,room,gap,seed,wet=1.4,box=1.12):
    """Random places with this distance to the middle line (negative on the island) and a minimum distance to everything placed before."""
    r=np.random.default_rng(seed); x=r.uniform(-AX*box,AX*box,count*60); y=r.uniform(-AY*box-900,AY*box+900,count*60); o=offset(x,y); k=(o>lo)&(o<hi)&(pond(x,y)>wet)&lanes(x,y,room)&(np.hypot(x-DEN[0],y-DEN[1])>1000); out=[]
    for a,b in zip(x[k],y[k]):
        if all((a-c)**2+(b-d)**2>(gap+g)**2 for c,d,g in taken): taken.append((a,b,gap)); out.append((a,b,r))
        if len(out)==count: break
    return out
# ---- landmarks and perches: the vulture rests on four needles of the island
PERCH=[((4300,3900),'Nadel_0',.62,15.),((5500,-3700),'Nadel_1',.80,13.),((-1100,-3900),'Nadel_0',.55,14.),((-2500,4300),'Nadel_1',.78,16.)]
seats=[]
for (x,y),m,s,rest in PERCH:
    z=float(hz(x,y))-60*s; static(m,x,y,z,s,(x*.7)%360,solid=True,group='Felsen'); taken.append((x,y,520)); seats.append([x,y,round(z+FORM[m]['axis']*s,1),rest])
for n,(at,s) in ARCHES.items(): x,y,yaw=track(at); static('Felsbogen',x,y,min(float(hz(*track(at,o)[:2])) for o in (-1900,1900))-70,(s,s,s*.92),yaw+90,solid=True,group='Felsen'); [taken.append((*track(at,o)[:2],650)) for o in (-1950,1950)]
# kopjes: groups of boulders and slabs on the island, the largest shades the resting place of the Glutmaehne
for j,(dx,dy,s,m) in enumerate(((-1250,250,1.15,'Tafelfels'),(-900,-900,.62,'Tafelfels'),(350,1250,.60,'Nadel_1'),(-300,1500,.45,'Nadel_0'))): x,y=DEN[0]+dx,DEN[1]+dy; static(m,x,y,low(x,y,380*s)-45*s,(s,s,s*1.1),j*71,solid=True,group='Tiere'); taken.append((x,y,480*s))
for j,(x,y,r) in enumerate(spots(15,-9000,-5300,560,950,5)):
    s=r.uniform(.55,1.05); static('Tafelfels',x,y,low(x,y,480*s)-30*s,(s,s,s*r.uniform(.7,1.3)),r.uniform(0,360),solid=True,group='Felsen')
    for q in range(5): w=r.uniform(0,6.28); d=r.uniform(560,860)*s; t=r.uniform(.6,1.7); a,b=x+math.cos(w)*d,y+math.sin(w)*d; abs(offset(a,b))>HALF+260 and static('Brocken_%d'%(q%5),a,b,low(a,b,110*t)-14*t,t,r.uniform(0,360),r.uniform(-9,9),r.uniform(-9,9),True,'Felsen')
for j,(x,y,r) in enumerate(spots(12,-9500,-5200,300,620,6)): s=r.uniform(.45,.85); static('Nadel_%d'%(j%2),x,y,low(x,y,180*s)-50*s,s,r.uniform(0,360),solid=True,group='Felsen')
# foot of the cliffs
for j,(x,y,r) in enumerate(spots(120,RIM-100,RIM+1500,350,430,7,box=1.1)): s=r.uniform(1.1,2.4); m=('Tafelfels','Nadel_1','Nadel_0')[j%3]; static(m,x,y,low(x,y,(480,190,150)[j%3]*s)-60*s,(s,s,s*r.uniform(.8,1.3)),r.uniform(0,360),r.uniform(-4,4),r.uniform(-4,4),True,'Felsen')
for j,(x,y,r) in enumerate(spots(150,-9800,RIM+200,260,190,8)): s=r.uniform(.5,1.4); static('Brocken_%d'%(j%5),x,y,low(x,y,110*s)-14*s,s,r.uniform(0,360),r.uniform(-9,9),r.uniform(-9,9),True,'Felsen')
# worn marker stones line both sides of the lane, so that its course is clear from far away and from above
r=np.random.default_rng(12); at=0.
while at<LAP-600:
    for sg in (-1,1):
        x,y,yaw=track(at,sg*(HALF+r.uniform(60,190))); s=r.uniform(.30,.46)
        if lanes(np.array([x]),np.array([y]),0)[0] and all(math.hypot(x-c,y-d)>g*.6+90 for c,d,g in taken): static('Reibestein',x,y,float(hz(x,y))-24*s,(s*1.3,s*1.3,s),yaw+r.uniform(-25,25),r.uniform(-5,5),r.uniform(-5,5),True,'Strecke'); taken.append((x,y,70))
    at+=1150
static('Brocken_4',BLOSSOM[0],BLOSSOM[1],float(hz(*BLOSSOM))-14,1.,20,solid=True,group='Felsen'); taken.append((*BLOSSOM,300))
def tree(mesh,x,y,s,yaw,rad,hgt): static(mesh,x,y,float(hz(x,y))-8,s,yaw,group='Bäume'); static('HUELLE',x,y,float(hz(x,y))+hgt*s/2-40,(rad*s/50,rad*s/50,hgt*s/100),0,solid=True,group='Bäume')
# ---- oasis: palms, reed, green grass
r=np.random.default_rng(41); placed=[]
while len(placed)<54:
    a=r.uniform(0,math.tau); q=r.uniform(1.16,1.85); x=OASIS[0]+math.cos(a)*OASIS[2]*q; y=OASIS[1]+math.sin(a)*OASIS[3]*q
    if not lanes(np.array([x]),np.array([y]),150)[0] or any(math.hypot(x-c,y-d)<260 for c,d in placed) or any(math.hypot(x-c,y-d)<g+60 for c,d,g in taken): continue
    placed.append((x,y)); 
    tree('Palme_%d'%(len(placed)%3),x,y,r.uniform(.8,1.25),r.uniform(0,360),27,340)
taken+=[(x,y,120) for x,y in placed]
# umbrella thorns, the trees of the savanna: open stands on the island and along the foot of the cliffs
for j,(x,y,r) in enumerate(spots(96,-9900,-HALF-450,260,400,43,wet=1.95)): tree('Akazie_%d'%(j%2),x,y,r.uniform(.95,1.65),r.uniform(0,360),27,300)
for j,(x,y,r) in enumerate(spots(64,HALF+420,RIM+150,200,420,45)): tree('Akazie_%d'%(j%2),x,y,r.uniform(.8,1.35),r.uniform(0,360),27,300)
for j,(x,y,r) in enumerate(spots(26,-9900,RIM,260,260,44,wet=2.1)): static('Saeulenkaktus_%d'%(j%2),x,y,float(hz(x,y))-10,r.uniform(.75,1.4),r.uniform(0,360),solid=True,group='Kakteen')
n=1700; a=u(0,math.tau,n); q=u(.94,1.16,n); x=OASIS[0]+np.cos(a)*OASIS[2]*q; y=OASIS[1]+np.sin(a)*OASIS[3]*q; k=(clumps(x,y,210,3.)>.42); scatter('Gras_Schilf',x[k][:760],y[k][:760],u(.6,1.15,k[:].sum())[:760],9000,6)
n=9000; a=u(0,math.tau,n); q=1.06+np.abs(R.normal(0,.36,n)); x=OASIS[0]+np.cos(a)*OASIS[2]*q; y=OASIS[1]+np.sin(a)*OASIS[3]*q; k=np.abs(offset(x,y))>HALF; scatter('Gras_2',x[k],y[k],u(.5,1.15,k.sum()),4200)
n=560; a=u(0,math.tau,n); q=u(1.1,1.8,n); x=OASIS[0]+np.cos(a)*OASIS[2]*q; y=OASIS[1]+np.sin(a)*OASIS[3]*q; k=(clumps(x,y,300,7.)>.5)&(np.abs(offset(x,y))>HALF); scatter('Wuestenblume',x[k],y[k],u(.8,1.5,k.sum()),5000,1)
# ---- savanna grass: dense beside the lane, single tufts on it, thickets of thorn as cover for stalking at both edges
def field(n,size,seed,thick,near,low_=.52):
    x=u(-AX,AX,n); y=u(-AY,AY,n); d=np.abs(offset(x,y)); return (lambda k:(x[k],y[k]))((edge(x,y)<1.012)&(pond(x,y)>1.25)&(d>near)&(u(0,1,n)<np.clip((clumps(x,y,size,seed)-low_)*thick,0,1))&(distance(FEET,x,y)>330))
x,y=field(17000,760,1.7,2.6,HALF-150,.56); k=lanes(x,y,-250); x,y=x[k],y[k]; scatter('Busch_Dorn',x,y,u(.85,1.55,len(x)),8000,4); bushes=len(x)
x,y=field(150000,820,1.9,2.6,HALF-250,.27); scatter('Gras_1',x,y,u(.85,1.5,len(x)),7500)
x,y=field(125000,420,5.,2.0,HALF-500,.36); scatter('Gras_0',x,y,u(.7,1.4,len(x)),4600)
n=4200; x=u(-AX,AX,n); y=u(-AY,AY,n); k=(np.abs(offset(x,y))<HALF)&(clumps(x,y,900,4.)>.62)&(distance(FEET,x,y)>420); scatter('Gras_0',x[k],y[k],u(.5,.9,k.sum()),4600)
# islands of cover on the lane itself: from here the hunter can wait for a herd
r=np.random.default_rng(91); cover=[]
for at in np.arange(20500,LAP-9000,9800):
    x,y,_=track(at,r.choice([-1,1])*r.uniform(1900,2900))
    if distance(FEET,x,y)<900 or any(distance(c,x,y)<h+650 for c,h in WAY): continue
    cover.append((x,y)); m=26; w=r.uniform(0,math.tau,m); q=300*np.sqrt(r.random(m)); q=np.where(q<75,75+q,q); scatter('Busch_Dorn',x+np.cos(w)*q*1.5,y+np.sin(w)*q,r.uniform(1.,1.45,m),8000,4); m=90; w=r.uniform(0,math.tau,m); q=460*np.sqrt(r.random(m)); scatter('Gras_1',x+np.cos(w)*q*1.5,y+np.sin(w)*q,r.uniform(.9,1.3,m),7500)
# a thicket within throwing range of every perch, so that the bird can be stalked by day
r=np.random.default_rng(58); hides=[]
for px,py,_,_ in seats:
    best=None
    for k in range(72):
        w=k*math.tau/72; x=px+math.cos(w)*1650; y=py+math.sin(w)*1650; ok=pond(x,y)>1.3 and lanes(np.array([x]),np.array([y]),120)[0] and all(math.hypot(x-c,y-d)>g*.6+170 for c,d,g in taken); away=math.hypot(x-START[0],y-START[1])
        if ok and (best is None or away<best[0]): best=(away,x,y)
    if best is None: raise Exception(('keine Deckung',px,py))
    _,x,y=best; hides.append([round(x),round(y)]); taken.append((x,y,360)); w=r.uniform(0,math.tau,34); q=340*np.sqrt(r.random(34)); q=np.where(q<75,75+q,q); scatter('Busch_Dorn',x+np.cos(w)*q,y+np.sin(w)*q,r.uniform(1.15,1.6,34),8000,4); w=r.uniform(0,math.tau,60); q=430*np.sqrt(r.random(60)); scatter('Gras_1',x+np.cos(w)*q,y+np.sin(w)*q,r.uniform(1.,1.4,60),6000)
print('DECKUNG',hides)
x,y=field(5200,900,3.,1.4,HALF+100,.5); scatter('Agave',x[:520],y[:520],u(.7,1.5,len(x[:520])),6500); scatter('Kugelkaktus',x[520:760],y[520:760],u(.6,1.3,len(x[520:760])),6500,2)
n=7000; x=u(-AX,AX,n)*1.02; y=u(-AY,AY,n)*1.02; k=(edge(x,y)<1.01)&(pond(x,y)>1.05)&(np.abs(offset(x,y))>HALF-300)&(clumps(x,y,700,9.)>.5); x,y=x[k],y[k]; kind=R.integers(0,5,len(x))
for j in range(5): q=kind==j; scatter('Brocken_%d'%j,x[q],y[q],u(.05,.24,q.sum())**1.,7000,10,20)
# golden agaves mark the walls and the low arches
for n in list(GATES)+list(HURDLES):
    at,o=(GATE_SPOTS[n] if n in GATES else HURDLES[n][:2]); w=330 if n in GATES else HURDLES[n][2]/2+260
    for sg in (-1,1): x,y,_=track(at,o+sg*w); scatter('Agave',np.array([x]),np.array([y]),np.array([1.15]),12000)
# ---- animals: two kinds of herds on the lane, single foxes near cover
r=np.random.default_rng(77); herd=[]
def stand(cx,cy,radius,room,most=1e9):
    for k in range(900):
        a=r.uniform(0,math.tau); q=radius*math.sqrt(r.random())*(1+k/300); x=cx+math.cos(a)*q; y=cy+math.sin(a)*q
        if edge(x,y)<.985 and abs(offset(x,y))<most and pond(x,y)>1.3 and all(math.hypot(x-c,y-d)>g+room for c,d,g in taken) and all(distance(c,x,y)>h+room for c,h in WAY) and all(math.hypot(x-h[2],y-h[3])>room*1.5 for h in herd): return x,y
    raise Exception(('kein Platz',cx,cy))
for name,at,n in (('Suedherde',37500,10),('Nordherde',83000,11),('Westherde',117000,8)):
    cx,cy,_=track(at)
    for i in range(n): a,b=stand(cx,cy,1300,150,3300); herd.append(['Kronengnu',name,round(a,1),round(b,1),round(float(hz(a,b)),1),1.14 if i==0 else round(float(r.uniform(.68,.76)),3) if i>=n-2 else round(float(r.uniform(.94,1.06)),3)])
for name,x,y,n in (('Laeufer_Ost',*track(66500)[:2],5),('Laeufer_West',-18500,1500,5)):
    for i in range(n): a,b=stand(x,y,1100,170); herd.append(['Sandlaeufer',name,round(a,1),round(b,1),round(float(hz(a,b)),1),round(float(r.uniform(.86,1.1) if i else 1.16),3)])
for i,(x,y) in enumerate([(-9000,3000),(1500,1500),(14500,-3000),(-22500,-2500),(9000,-1500),(-14500,4200)]): a,b=stand(x,y,600,90); herd.append(['Sandfuchs','Sandfuchs %d'%(i+1),round(a,1),round(b,1),round(float(hz(a,b)),1),round(float(r.uniform(.9,1.1)),3)])
fence=[]; m=112
for i in range(m): a=ROUTE[int(i*len(ROUTE)/m)]; x,y,yaw=track(i*LAP/m,RIM+2200); fence.append([x,y,yaw])
route=[[x,y,round(float(hz(x,y)),1)] for x,y in TRAIL]; place_=lambda p: [*p,round(float(hz(*p)),1)]
data=dict(size=[NX,NY],cell=CELL,heights=np.round(H,1).ravel().tolist(),stat=stat,inst=inst,route=route,start=place_(START),den=place_(DEN),vines={},pieces=STUECKE,fence=fence,seats=seats,pond=OASIS,water=WATER,forms={k:[v['mat'],v['solid']] for k,v in FORM.items()})
data['herden']=herd; data['territory']=[place_(p) for p in TERRITORY]
(ART/'Karte.json').write_text(json.dumps(data)); (ART/'Verstecke.json').write_text(json.dumps(dict(sitze=seats,verstecke=hides,deckung=[[round(a),round(b)] for a,b in cover]))); print('STREUUNG static',len(stat),'instances',{k:len(v) for k,v in inst.items()},'bushes',bushes,'cover',len(cover),'seats',seats)
