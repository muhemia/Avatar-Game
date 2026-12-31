"""Layout of the map Violettgrat (home of the violet Ashen) in Unreal centimetres. Shared by all scripts in Tools/Berge.
A mountain with a trail that winds up to the summit. Above the trail runs the parkour line, below every jump lies the trail.
Measures of the obstacles are those proven in Tools/Leuchtwald/Plan.py: gap 600, wall gap 1150 with the face 60 beside the line,
rope anchor 280 behind the edge and 960 above it, landing 915 behind the anchor, needles 790 above the walkway."""
import math, functools
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]; ART=ROOT/'Art/Berge'
A=lambda *v: np.array(v,float)
def lerp(a,b,t): return a+(b-a)*t
def smooth(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def curve(points,step=60.,closed=False):
    """Catmull-Rom through the points, resampled to an even step."""
    p=np.array(points,float); n=len(p)
    if closed: q=np.vstack([p[-1],p,p[0],p[1]]); m=n
    else: q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); m=n-1
    out=[]
    for i in range(m):
        a,b,c,d=q[i:i+4]; t=np.linspace(0,1,24,endpoint=False)[:,None]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    out=np.vstack(out+[p[:1] if closed else p[-1:]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(out,axis=0),axis=1))]; u=np.linspace(0,s[-1],max(2,int(round(s[-1]/step))+1))
    return np.stack([np.interp(u,s,out[:,k]) for k in range(out.shape[1])],1)
def nearest(line,x,y,block=4096):
    """Planar distance to a sampled line and the index of the nearest sample."""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); q=np.stack([x.ravel(),y.ravel()],1); d=np.empty(len(q)); k=np.empty(len(q),int); L=line[:,:2]
    for i in range(0,len(q),block):
        c=q[i:i+block]; e=(c[:,None,0]-L[None,:,0])**2+(c[:,None,1]-L[None,:,1])**2; k[i:i+block]=e.argmin(1); d[i:i+block]=np.sqrt(e.min(1))
    return d.reshape(x.shape),k.reshape(x.shape)
def distance(line,x,y): return nearest(line,x,y)[0]
def hashed(i,j,seed):
    n=(i*374761393+j*668265263+seed*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/32767.5-1.
def noise2(x,y,size,seed=0):
    """Gradient noise, about -1..1, turned by an angle of its own so that no grid shows."""
    w=.7+seed*1.9; c,q=math.cos(w)/size,math.sin(w)/size; x=np.asarray(x,float); y=np.asarray(y,float); x,y=x*c-y*q+seed*7.3,x*q+y*c-seed*3.1
    i=np.floor(x).astype(np.int64); j=np.floor(y).astype(np.int64); f=x-i; g=y-j; u=f*f*f*(f*(f*6-15)+10); v=g*g*g*(g*(g*6-15)+10)
    def corner(a,b): t=hashed(i+a,j+b,seed)*math.pi; return np.cos(t)*(f-a)+np.sin(t)*(g-b)
    return ((corner(0,0)*(1-u)+corner(1,0)*u)*(1-v)+(corner(0,1)*(1-u)+corner(1,1)*u)*v)*1.5
def ridged(x,y,size,seed,octaves=5):
    """Sharp crests: 0 in the valleys, 1 on the ridges."""
    x=np.asarray(x,float); y=np.asarray(y,float); x,y=x+size*.16*noise2(x,y,size*.7,seed+40),y+size*.16*noise2(x,y,size*.7,seed+41)
    out=0; amp=.55; w=1.
    for o in range(octaves): n=(1-np.minimum(1,np.abs(noise2(x,y,size/2**o,seed+o))*1.25))**2; out=out+n*amp*w; w=np.clip(n*1.8,0,1); amp*=.5
    return out
# ---------------------------------------------------------------- the mountain
TOP=4300.; FOOT=10300.; START=(-14300.,300.); SPAN=757; CELL=60.
TURN=9.10  # radians the trail winds round the mountain, first southwards
def spiral():
    u=np.linspace(0,1,1400); a=math.pi+TURN*u; r=9700*(1-u)**.96+1350+420*np.sin(a*3+.6)*np.clip(1-u,0,1)*smooth(0,.05,u)
    p=np.stack([np.cos(a)*r,np.sin(a)*r],1); return p
def spine(pts,step=50.):
    p=curve(pts[::10] if len(pts)>300 else pts,step); return p
TRAIL2=spine(spiral()); LEN=(len(TRAIL2)-1)*50.
def trail_z(s):
    """Height of the trail: a steady climb with a few gentler terraces, never steeper than 12 degrees."""
    t=np.clip(np.asarray(s,float)/LEN,0,1); return 60+(TOP-60)*(t+.020*np.sin(t*math.tau*4))
WEG=np.c_[TRAIL2,trail_z(np.arange(len(TRAIL2))*50.)]
# ---------------------------------------------------------------- second line: a gorge in the northern mountains
KLAMM2=spine(np.array([[-11300,9500],[-10700,11300],[-9600,13050],[-7900,14500],[-5800,15500],[-2600,15300],[600,15900],[3800,15500],[6900,14700],[9400,13200],[10900,11000],[10900,9000]],float))
def klamm_z(s): s=np.asarray(s,float); return 40+60*np.sin(s/3100)
KLAMM=np.c_[KLAMM2,klamm_z(np.arange(len(KLAMM2))*50.)]
# ---------------------------------------------------------------- third line: straight down the east face, from the summit to the trail
def descent():
    e=TRAIL2[np.argmin(np.abs(np.arctan2(TRAIL2[:,1],TRAIL2[:,0]))+(np.hypot(*TRAIL2.T)<3000)*9)]; return curve([(1100,-120),(2600,-420),(4300,120),(e[0]-250,e[1])],50.)
STEIL2=descent(); STEIL_END=float(WEG[nearest(WEG,*STEIL2[-1])[1]][2])
def steil_z(s): t=np.clip(np.asarray(s,float)/((len(STEIL2)-1)*50.),0,1); return lerp(TOP,STEIL_END,smooth(-.12,1.02,t))
STEIL=np.c_[STEIL2,steil_z(np.arange(len(STEIL2))*50.)]
LINES={'G':WEG,'T':KLAMM,'A':STEIL}
def on(line,s):
    L=LINES[line]; i=np.clip(np.asarray(s,float)/50.,0,len(L)-1.001); k=i.astype(int); f=(i-k)[...,None]; return L[k]*(1-f)+L[k+1]*f
# ---------------------------------------------------------------- composing the parkour. All heights are above the trail below.
DECKS={}; WALLS={}; VINES={}; NEEDLES={}; GATES={}; ROUTES={}
class Weg:
    """Builds obstacles along a line. s is the way along it, z the absolute height of the walking surface."""
    def __init__(q,line,name,s): q.l=line; q.n=name; q.s=s; q.k=0; q.z=None; q.parts=[]
    def deck(q,length,up=None,width=430,gate=None,at=None,dz=None,start=None):
        """up: height above the trail at the far end, 0 leads back to the ground. dz: change of the absolute height instead."""
        q.k+=1; n='%s%d'%(q.n,q.k); s1=q.s+length; m=max(3,int(length/500)+1); s=np.linspace(q.s,s1,m); g=on(q.l,s); z0=start if start is not None else q.z if q.z is not None else g[0,2]-10
        z1=q.z+dz if dz is not None else g[-1,2]+up-(10 if up==0 else 0); t=smooth(0,1,(s-s[0])/length)*.35+(s-s[0])/length*.65; z=lerp(z0,z1,t)
        DECKS[n]=dict(p=np.c_[g[:,:2],z],w=width,ground=(q.z is None and start is None,up==0)); q.z=None if up==0 else float(z1); q.s=s1; q.parts.append(('deck',n)); 
        if gate: GATES['%s_%s'%(n,'Tor')]=(n,gate); q.parts.append(('gate','%s_Tor'%n))
        return q
    def gap(q,length=600,dz=0): q.z+=dz; q.s+=length; q.parts.append(('jump',)); return q
    def wall(q,side,dz=0,length=1150):
        """Running wall. side 1: on the left of the line, -1: on the right."""
        a,b=on(q.l,q.s),on(q.l,q.s+length); q.k+=1; n='%sW%d'%(q.n,q.k); d=(b-a)[:2]/np.linalg.norm((b-a)[:2]); WALLS[n]=dict(a=a[:2]-d*280,b=b[:2]+d*290,side=side,z=min(q.z,q.z+dz)); q.s+=length; q.z+=dz; q.parts.append(('jump',)); return q
    def rope(q,dz=0,side=1):
        a,b=on(q.l,q.s),on(q.l,q.s+1195); q.k+=1; n='%sS%d'%(q.n,q.k); d=(b-a)[:2]/np.linalg.norm((b-a)[:2]); VINES[n]=dict(at=(*(a[:2]+d*280),q.z+958),yaw=math.degrees(math.atan2(d[1],d[0])),side=side); q.s+=1195; q.z+=dz; q.parts.append(('grip',)); return q
    def needle(q,up=790,r=340):
        """A rock needle with a flat top, to be climbed. The next deck starts on it."""
        q.k+=1; n='%sN%d'%(q.n,q.k); c=on(q.l,q.s+r+45); NEEDLES[n]=(float(c[0]),float(c[1]),float(r),float(q.z+up)); q.z+=up; q.s+=2*r-50; q.parts.append(('climb',n)); return q
def build():
    R=lambda n,l,s: ROUTES.setdefault(n,Weg(l,n,s))
    # G1 to G4: up the mountain. Four stages, between them the trail itself, so that every stage can be entered on foot.
    R('Ga','G',900).deck(2500,390,gate=.60).gap().deck(1900,410).wall(-1).deck(1750,400).rope().deck(1900,390).needle().deck(2400,950,width=380).gap(560,-40).deck(3300,0,width=400)
    R('Gb','G',18300).deck(2300,380).gap().deck(1500,400).rope(side=-1).deck(1500,400).wall(1).deck(2100,390,gate=.55).needle(760).deck(1900,980,width=380).rope(side=-1).deck(3300,0,width=400)
    R('Gc','G',35600).deck(2300,390).gap(620).deck(1400,410).gap(620).deck(1400,400).wall(1).deck(1700,390).needle().deck(3200,0,width=400)
    # T: through the gorge, low above the water
    R('Ta','T',150).deck(3000,390,gate=.46).gap().deck(1800,400).wall(1).deck(1700,390).wall(-1).deck(1800,390).rope().deck(1700,380).gap(620).deck(1500,390).rope(side=-1).deck(3000,0)
    # A: down the east face
    R('Aa','A',150).deck(850,60,width=440).gap(560,-330).deck(700,dz=-30,width=460).gap(560,-400).deck(700,dz=-30,width=480).rope(-90).deck(1500,dz=-60,width=480)
build()
# ---------------------------------------------------------------- the ibex: closed escape route through the valley round the mountain
def ring():
    a=math.radians(207)+np.linspace(0,math.tau,22,endpoint=False); r=12350+330*np.sin(3*a+.4)+260*np.sin(5*a+1.1); return [(float(math.cos(t)*q),float(math.sin(t)*q)) for t,q in zip(a,r)]
FLUCHT=ring(); ROUTE=curve(FLUCHT,100.,True); BAU=(-11300.,7600.)
LAKE=(-9200.,-12300.,1750.); SEE=-95.
def edge(x,y):
    """1 on the foot of the outer mountains."""
    x=np.asarray(x,float); y=np.asarray(y,float); a=np.arctan2(y,x); r=np.hypot(x,y); return r/(15300+900*np.sin(2*a+.5)+700*np.sin(5*a+2.)+1500*np.exp(-((a+2.21)/.38)**2))
def height(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); r=np.hypot(x,y); e=edge(x,y)
    meadow=40+95*noise2(x,y,2300,3)+38*noise2(x,y,900,4)+7*noise2(x,y,260,5); dr=distance(ROUTE,x,y); meadow=lerp(30+45*noise2(x,y,2600,9),meadow,smooth(250,1200,dr))
    # massif: a cone with sharp ribs, the trail is cut into it as a terrace
    c=np.clip(1-r/FOOT,-.2,1); rib=ridged(x,y,2600,11)-.45; cone=TOP*np.sign(c)*np.abs(c)**1.02*1.02+rib*1150*smooth(-.02,.16,c)*(1-.55*smooth(.7,1.,c)); z=np.where(r<FOOT*1.03,np.maximum(cone,meadow-50*smooth(0,-.03,c)),meadow); z=lerp(z,meadow,smooth(FOOT*.985,FOOT*1.03,r))
    d,k=nearest(WEG,x,y); dw=d; t=WEG[k,2]+14*noise2(x,y,520,21)+5*noise2(x,y,190,22); z=lerp(t,z,smooth(760,1420,d))
    d,k=nearest(STEIL,x,y); zs=STEIL[k,2]-330*smooth(0,.10,k/len(STEIL))*(1-smooth(.80,1,k/len(STEIL)))+18*noise2(x,y,420,23); z=lerp(zs,z,np.maximum(smooth(620,1250,d),smooth(900,500,distance(WEG,x,y))*smooth(len(STEIL)*.7,len(STEIL)*.9,k)))
    z=z+(130*noise2(x,y,620,61)+85*(ridged(x,y,420,63,3)-.45))*smooth(820,1250,dw)*smooth(500,900,distance(STEIL,x,y))*smooth(FOOT*1.02,FOOT*.9,r)
    summit=smooth(1750,1050,r); z=lerp(z,TOP+10*noise2(x,y,300,24),summit)
    # outer mountains, with the gorge cut into them
    out=np.maximum(0,e-1)*15800; crest=ridged(x,y,5200,31,6); wild=out*(.75+1.15*crest)*smooth(0,2600,out)+out*.42+260*(crest-.3)*smooth(0,700,out); wild=15000*np.tanh(wild/15000)+(170*noise2(x,y,900,65)+120*(ridged(x,y,560,67,3)-.45))*smooth(300,1500,out)
    z=np.where(e>1,meadow*(1-smooth(0,900,out))+wild,z)
    d,k=nearest(KLAMM,x,y); wide=820+170*noise2(x,y,1500,41); rim=smooth(wide,wide+520,d); bed=KLAMM[k,2]-55*smooth(520,150,d)+12*noise2(x,y,300,42); mouth=smooth(0,26,np.minimum(k,len(KLAMM)-1-k)); wall=np.maximum(z,1500+500*crest)*mouth+z*(1-mouth); z=np.where(d<2600,lerp(lerp(bed,wall,rim),z,smooth(1500,2600,d)),z)
    # the lake in the south-west
    q=np.hypot(x-LAKE[0],(y-LAKE[1])*1.25)/LAKE[2]+.10*noise2(x,y,700,51); z=lerp(SEE-190-60*(1-q),z,smooth(.72,1.22,q)); return z
def ground(x,y): return float(height(np.array([x]),np.array([y]))[0])
@functools.lru_cache(None)
def deck(n,step=25.):
    d=DECKS[n]; p=curve(d['p'],step)
    for e,f in ((0,d['ground'][0]),(-1,d['ground'][1])):
        if f: z=ground(*p[e][:2])-14; m=min(len(p),int(400/step)); w=smooth(m,0,np.arange(m)); idx=np.arange(m) if e==0 else len(p)-1-np.arange(m); p[idx,2]=lerp(p[idx,2],z,w)
    return p,d['w']
def gate(n):
    d,f=GATES[n]; c,w=deck(d); i=int(f*(len(c)-1)); v=c[i+1]-c[i-1]; return float(c[i][0]),float(c[i][1]),math.degrees(math.atan2(v[1],v[0])),float(c[i][2]),w/2
