"""Places everything that is not a playable piece: terrain samples, crags, trees, herbs, crystals, water, lights. Plain Python -> Art/Berge/Karte.json"""
import sys, json; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
R=np.random.default_rng(47); u=R.uniform; N=SPAN; C=(np.arange(N)-(N-1)/2)*CELL; X,Y=np.meshgrid(C,C); H=height(X,Y)
def hz(x,y):
    """Height of the terrain as Unreal will build it."""
    fx=(np.asarray(x,float)-C[0])/CELL; fy=(np.asarray(y,float)-C[0])/CELL; i=np.clip(fx.astype(int),0,N-2); j=np.clip(fy.astype(int),0,N-2); a=fx-i; b=fy-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
def slope(x,y): e=70.; return np.degrees(np.arctan(np.hypot((hz(x+e,y)-hz(x-e,y)),(hz(x,y+e)-hz(x,y-e)))/(2*e)))
def tilt(x,y):
    """Yaw towards the downhill side and slope in degrees."""
    e=90.; gx=(hz(x+e,y)-hz(x-e,y))/(2*e); gy=(hz(x,y+e)-hz(x,y-e))/(2*e); return np.degrees(np.arctan2(-gy,-gx)),np.degrees(np.arctan(np.hypot(gx,gy)))
PTS=np.vstack([deck(n,60.)[0][:,:2] for n in DECKS]+[np.linspace(w['a'],w['b'],30) for w in WALLS.values()]+[np.array([[v['at'][0]+t*math.cos(math.radians(v['yaw'])),v['at'][1]+t*math.sin(math.radians(v['yaw']))] for t in np.linspace(-500,950,24)]) for v in VINES.values()])
def play(x,y): d=distance(PTS,x,y); return np.minimum.reduce([d]+[np.hypot(x-a,y-b)-r for a,b,r,_ in NEEDLES.values()])
def lane(x,y): return np.minimum(distance(WEG,x,y),np.minimum(distance(KLAMM,x,y),distance(STEIL,x,y)))
lake=lambda x,y: np.hypot(x-LAKE[0],(y-LAKE[1])*1.25)
inst={}; stat=[]; light=[]
def scatter(mesh,mat,x,y,z,s,yaw,pitch=0.,roll=0.,cull=5200,solid=False):
    n=np.size(x); B=lambda v: np.broadcast_to(v,n); inst.setdefault('%s|%s|%d|%d'%(mesh,mat,cull,solid),[]).extend(np.round(np.stack([B(x),B(y),B(z),B(s),B(yaw),B(pitch),B(roll)],1),2).tolist())
def static(mesh,x,y,z,s,yaw=0.,pitch=0.,roll=0.,mat=None,solid=False,group='Felsen'): stat.append([mesh,round(float(x),1),round(float(y),1),round(float(z),1),list(map(float,s)) if isinstance(s,(tuple,list)) else [float(s)]*3,float(yaw),float(pitch),float(roll),mat,bool(solid),group])
def glow(x,y,z,power,radius,rgb,fog=.10): light.append([round(float(x),1),round(float(y),1),round(float(z),1),power,radius,list(rgb),fog])
clumps=lambda x,y,size,seed: np.clip(.5+.75*noise2(x,y,size,seed)+.35*noise2(x,y,size*.35,seed+1),0,1)
# ---- crags: the steep faces between the turns of the trail and the walls of the gorge are real rock, not stretched terrain
def crags(count,test,size,seed,sink,group):
    r=np.random.default_rng(seed); x=r.uniform(-19500,19500,count*60); y=r.uniform(-19500,19500,count*60); k=test(x,y); x,y=x[k][:count],y[k][:count]; yaw,sl=tilt(x,y)
    for j,(px,py) in enumerate(zip(x,y)): s=r.uniform(*size); static('Schrofen_%d'%(j%3),px,py,hz(px,py)-sink*s,(s*r.uniform(.85,1.2),s*r.uniform(.85,1.2),s*r.uniform(.8,1.25)),yaw[j]+r.uniform(-35,35),-float(sl[j])*.15,r.uniform(-7,7),solid=True,group=group)
    print(group,len(x))
face=lambda x,y,lo: (slope(x,y)>lo)&(lane(x,y)>1000)&(play(x,y)>760)&(distance(ROUTE,x,y)>650)&(lake(x,y)>2200)
crags(210,lambda x,y: face(x,y,36)&(np.hypot(x,y)<10600)&(lane(x,y)<2300),(.55,1.15),5,430,'Hang')
crags(120,lambda x,y: face(x,y,38)&(distance(KLAMM,x,y)<1950)&(distance(KLAMM,x,y)>1330)&(edge(x,y)>1.),(.8,1.6),6,430,'Klamm')
crags(150,lambda x,y: face(x,y,30)&(edge(x,y)>1.02)&(edge(x,y)<1.30)&(distance(KLAMM,x,y)>1700),(1.2,2.9),7,430,'Rand')
def stones(count,test,size,seed,solid,cull=7500):
    r=np.random.default_rng(seed); x=r.uniform(-18500,18500,count*14); y=r.uniform(-18500,18500,count*14); k=test(x,y); x,y=x[k][:count],y[k][:count]; kind=r.integers(0,4,len(x)); s=r.uniform(*size,len(x))*r.uniform(.6,1,len(x))
    for j in range(4):
        q=kind==j
        if solid:
            for a,b,c in zip(x[q],y[q],s[q]): static('Brocken_%d'%j,a,b,hz(a,b)-24*c,c,r.uniform(0,360),r.uniform(-14,14),r.uniform(-14,14),solid=True,group='Brocken')
        else: scatter('Brocken_%d'%j,'Fels',x[q],y[q],hz(x[q],y[q])-16*s[q],s[q],r.uniform(0,360,q.sum()),r.uniform(-18,18,q.sum()),r.uniform(-18,18,q.sum()),cull)
free=lambda x,y,a,b: (np.hypot(x-BAU[0],y-BAU[1])>1900)&(distance(ROUTE,x,y)>a)&(play(x,y)>b)&(np.hypot(x-START[0],y-START[1])>700)&(lake(x,y)>1500)
stones(170,lambda x,y: free(x,y,480,330)&(lane(x,y)>520)&(slope(x,y)<34)&(edge(x,y)<1.05),(.7,2.4),8,True)
stones(3600,lambda x,y: free(x,y,170,60)&(lane(x,y)>210)&(clumps(x,y,1500,60)>.45)&(edge(x,y)<1.15),(.07,.42),9,False)
# ---- cairns: small piles of stones mark every place to jump from, a golden herb light beside them
for n,d in DECKS.items():
    c,w=deck(n,30.); f=np.gradient(c,axis=0)[:,:2]; f/=np.linalg.norm(f,axis=1)[:,None]
    for e,g in ((3,d['ground'][0]),(len(c)-4,d['ground'][1])):
        if g: continue
        for sg in (-1,1): p=c[e,:2]+np.array([-f[e][1],f[e][0]])*sg*w*.41; scatter('Kristall_2','KristallGold',p[0],p[1],c[e,2]-3,.42,u(0,360),cull=9000)
    k=int(len(c)*2.2); i=R.integers(1,len(c)-1,k); o=u(.74,.97,k)*R.choice([-1,1],k)*w/2; p=c[i,:2]+np.stack([-f[i][:,1],f[i][:,0]],1)*o[:,None]; kind=R.integers(0,4,k)
    for j,m in enumerate(('Gras_0','Gras_1','Blume_0','Blume_1')): q=kind==j; scatter(m,'Kraut',p[q,0],p[q,1],c[i[q],2]-5,u(.55,1.05,q.sum()),u(0,360,q.sum()),cull=3400)
# ---- conifers: dense on the valley edge, single ones up to 28 m, none on the lanes
r=np.random.default_rng(12); n=9000; x=r.uniform(-18500,18500,n); y=r.uniform(-18500,18500,n); z=hz(x,y); k=free(x,y,640,560)&(lane(x,y)>780)&(slope(x,y)<37)&(r.uniform(0,1,n)<clumps(x,y,2600,70)*1.5*np.clip(1-(z-300)/2600,0,1)*np.where(edge(x,y)<.96,.22,1.)*(z<2800)); x,y,z=x[k],y[k],z[k]; keep=[]
for i in range(len(x)):
    if all((x[i]-x[j])**2+(y[i]-y[j])**2>330**2 for j in keep[-400:]): keep.append(i)
x,y,z=x[keep],y[keep],z[keep]; kind=r.integers(0,3,len(x)); s=r.uniform(.75,1.45,len(x))
for j in range(3): q=kind==j; scatter('Arve_%d'%j,'Arve',x[q],y[q],z[q]-14,s[q],r.uniform(0,360,q.sum()),r.uniform(-3,3,q.sum()),r.uniform(-3,3,q.sum()),60000,True)
trees=len(x)
# ---- dwarf pine: the cover for sneaking, in groups beside the pastures
n=9000; x=r.uniform(-16500,16500,n); y=r.uniform(-16500,16500,n); z=hz(x,y); k=free(x,y,330,250)&(lane(x,y)>430)&(slope(x,y)<33)&(z<3300)&(r.uniform(0,1,n)<np.clip(clumps(x,y,1300,80)*2.6-1.15,0,1)); x,y,z=x[k],y[k],z[k]; scatter('Busch_Latsche','Arve',x,y,z-10,r.uniform(.7,1.5,len(x)),r.uniform(0,360,len(x)),r.uniform(-6,6,len(x)),r.uniform(-6,6,len(x)),9000); bush=len(x)
# ---- grass and flowers, thinning out with the height
n=230000; x=r.uniform(-16500,16500,n); y=r.uniform(-16500,16500,n); z=hz(x,y); k=(edge(x,y)<1.08)&(z>SEE+45)&(z<3000)&(r.uniform(0,1,n)<np.clip(clumps(x,y,900,90)*1.6-.25,.06,1)*np.clip(1.1-(z-200)/2400,.05,1)); x,y,z=x[k],y[k],z[k]; k=(distance(ROUTE,x,y)>150)&(lane(x,y)>170)&(slope(x,y)<36)&(np.hypot(x-START[0],y-START[1])>240); x,y,z=x[k],y[k],z[k]; t=clumps(x,y,700,95); a=r.uniform(0,1,len(x))
for m,q in (('Gras_0',a<.52),('Gras_1',(a>=.52)&(a<.80)),('Blume_0',(a>=.80)&(t>.5)),('Blume_1',(a>=.80)&(t<=.5))): scatter(m,'Kraut',x[q],y[q],z[q]-4,r.uniform(.8,1.9 if 'Gras' in m else 1.4,q.sum()),r.uniform(0,360,q.sum()),r.uniform(-8,8,q.sum()),r.uniform(-8,8,q.sum()),4200)
herbs=len(x)
# ---- amethyst: big groups with their light along the trail, in the gorge and round the summit
def druse(px,py,s,power=2.6):
    a=float(px); b=float(py); z=float(hz(a,b)); static('Kristall_1',a,b,z-12,s,u(0,360),u(-10,10),u(-10,10),'Kristall',True,'Kristalle')
    for j in range(4): q=u(0,math.tau); d=u(140,260)*s; static('Kristall_%d'%(0 if j%2 else 2),a+math.cos(q)*d,b+math.sin(q)*d,float(hz(a+math.cos(q)*d,b+math.sin(q)*d))-8,s*u(.5,.95),u(0,360),u(-14,14),u(-14,14),'Kristall',True,'Kristalle')
    glow(a,b,z+190*s,power,1050*s,(150,96,255))
def beside(line,step,first,out,s,power):
    for j,i in enumerate(range(first,len(line)-20,step)):
        t=line[min(i+2,len(line)-1),:2]-line[i-2,:2]; t/=np.linalg.norm(t); done=False
        for sg in ((1,-1) if j%2 else (-1,1)):
            for q in (out,out+130,out-110):
                p=line[i,:2]+np.array([-t[1],t[0]])*sg*q
                if not done and play(p[:1],p[1:])[0]>230: druse(*p,s*u(.8,1.15),power); done=True
beside(WEG,58,24,640,.85,2.4); beside(KLAMM,46,30,600,1.0,3.2); beside(np.c_[ROUTE,ROUTE[:,0]*0],62,20,620,.7,2.0)
for a in np.linspace(0,math.tau,6,endpoint=False)+.5: druse(math.cos(a)*930,math.sin(a)*930,1.05,2.6)
for i in range(6,len(ROUTE),7): t=ROUTE[(i+1)%len(ROUTE)]-ROUTE[i-1]; t/=np.linalg.norm(t); p=ROUTE[i]+np.array([-t[1],t[0]])*(260 if i%2 else -260); scatter('Kristall_2','KristallGold',p[0],p[1],float(hz(*p))-4,.38,u(0,360),cull=8000)
# ---- the peak behind the summit plateau
for a,q,s,h in ((150,1500,1.7,2.3),(172,1650,1.5,1.7),(128,1620,1.45,1.5)): x_,y_=math.cos(math.radians(a))*q,math.sin(math.radians(a))*q; static('Schrofen_%d'%(a%3),x_,y_,float(hz(x_,y_))-330*h,(s,s,h),a,0,0,solid=True,group='Gipfel')
# ---- waterfalls: one feeds the lake, one falls into the gorge
falls=[]
def fall(x,y,yaw,h,w): static('Sturz',x,y,float(hz(x,y))-30,(2.2,w/132,h/313),yaw,mat='Kaskade',group='Wasser'); falls.append([x,y,float(hz(x,y))+200])
i=np.argmin([abs(edge(LAKE[0]*f,LAKE[1]*f)-1.045) for f in np.linspace(1,1.6,61)]); f=np.linspace(1,1.6,61)[i]; b=math.degrees(math.atan2(-LAKE[1],-LAKE[0])); a=math.radians(b); fall(LAKE[0]*f,LAKE[1]*f,b,1500,420); fall(LAKE[0]*f+260*math.sin(a),LAKE[1]*f-260*math.cos(a),b,1250,210)
fence=[]; 
for a in np.linspace(0,math.tau,76,endpoint=False):
    rr=np.linspace(12000,22000,500); e=edge(rr*math.cos(a),rr*math.sin(a)); q=rr[np.argmin(np.abs(e-1.13))]; fence.append((a,q))
# the gorge lies outside the valley, the fence runs round it
K=np.degrees(np.arctan2(KLAMM[:,1],KLAMM[:,0])); kr=np.hypot(KLAMM[:,0],KLAMM[:,1]); fence=[(a,max(q,(kr[np.argmin(np.abs(K-math.degrees(a if a<math.pi else a-math.tau)))]+1500) if K.min()-3<math.degrees(a if a<math.pi else a-math.tau)<K.max()+3 else 0)) for a,q in fence]; P=np.array([[math.cos(a)*q,math.sin(a)*q] for a,q in fence]); nxt=np.roll(P,-1,0); fence=[[*map(float,(p+q)/2),float(math.degrees(math.atan2(*(q-p)[::-1]))),float(np.hypot(*(q-p)))] for p,q in zip(P,nxt)]
fl=[[a,b,round(float(hz(a,b)),1)] for a,b in FLUCHT]
data=dict(size=N,cell=CELL,heights=np.round(H,1).ravel().tolist(),stat=stat,inst=inst,light=light,route=fl,start=[*START,round(float(hz(*START)),1)],den=[*BAU,round(float(hz(*BAU)),1)],vines={k:[*map(float,v['at'])] for k,v in VINES.items()},pieces=json.loads((ART/'Stuecke.json').read_text()),fence=fence,falls=falls,lake=[*LAKE,SEE])
(ART/'Karte.json').write_text(json.dumps(data)); print('STREUUNG trees',trees,'bush',bush,'herbs',herbs,'static',len(stat),'instances',sum(map(len,inst.values())),'lights',len(light))
