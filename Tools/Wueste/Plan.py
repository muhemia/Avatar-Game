"""Layout of the map Wueste in Unreal centimetres: the race track of the savanna. Shared by Formen.py, Gewaechs.py (Blender), Streuung.py, Karte.py (Unreal), Laufweg.py, Pruefe.py.
From above a wide rounded rectangle, 600 x 210 m along its middle, 84 m broad. Cliffs outside, an island of low hills with the oasis inside, two passes as short cuts."""
import math, functools
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
NX, NY, CELL = 1009, 505, 90.                  # terrain samples
A, B, R_ = 30000., 10500., 8500.               # middle line: half length, half width, radius of the curves
HALF = 4200.                                   # half width of the track
RIM = 5600.                                    # foot of the cliffs, measured from the middle line
AX, AY = A+RIM, B+RIM
START = (-21000., -B)
OASIS = (-4000., 0., 2400., 1450.); WATER = -20.
PASSES = (-14500., 12500.)
DEN = (23500., 0.)                             # resting place of the Glutmaehne
TERRITORY = [(23500,0),(29300,-3600),(30600,2600),(26800,8200),(25600,1700),(27200,-7800)]
G = None
def offset(x,y):
    """Signed distance to the middle line of the track, negative on the island."""
    qx=np.abs(np.asarray(x,float))-(A-R_); qy=np.abs(np.asarray(y,float))-(B-R_); return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-R_
def _loop(step=100.):
    p=[]; add=lambda q: p.extend(q); cx,cy=A-R_,B-R_; line=lambda a,b: [tuple(np.add(a,np.subtract(b,a)*t)) for t in np.linspace(0,1,max(2,int(math.dist(a,b)/step)),endpoint=False)]; arc=lambda mx,my,a: [(mx+R_*math.cos(w),my+R_*math.sin(w)) for w in np.linspace(math.radians(a),math.radians(a+90),int(R_*math.pi/2/step),endpoint=False)]
    add(line((-cx,-B),(cx,-B))); add(arc(cx,-cy,-90)); add(line((A,-cy),(A,cy))); add(arc(cx,cy,0)); add(line((cx,B),(-cx,B))); add(arc(-cx,cy,90)); add(line((-A,cy),(-A,-cy))); add(arc(-cx,-cy,180)); return np.array(p)
ROUTE=_loop(); LAP=len(ROUTE)*100.
def track(s,off=0.):
    """Place on the track: way from the start of the south straight, offset to the outside. Returns x, y, direction."""
    i=int(round(s/100.))%len(ROUTE); a=ROUTE[i-1]; b=ROUTE[(i+1)%len(ROUTE)]; d=(b-a)/np.linalg.norm(b-a); return float(ROUTE[i][0]+d[1]*off),float(ROUTE[i][1]-d[0]*off),math.degrees(math.atan2(d[1],d[0]))
# Path of the fleeing Sahir, begins 260 m ahead of the hunter. Offsets lead round walls and low arches and through the middle of the aqueduct arches.
_AUS=((0,0),(4400,0),(6000,1400),(14200,1400),(17000,0),(27000,0),(28600,700),(30400,700),(33600,-500),(37500,-500),(40000,0),(73500,0),(75500,-850),(77500,-850),(80000,0),(94000,0),(96500,1050),(98500,1050),(101000,-600),(104000,-600),(106000,-150),(110000,-150),(125000,0),(127500,-750),(129500,-750),(132300,600),(135300,600),(138000,0),(LAP,0))
trail_off=lambda s: float(np.interp(s%LAP,[a for a,_ in _AUS],[b for _,b in _AUS]))
_n=92; TRAIL=[track(s,trail_off(s))[:2] for s in (27000+LAP*k/_n for k in range(_n))]
# ---------------------------------------------------------------- what stands on the track
GATE_SPOTS={'T1':(6700,0),'T2':(35500,500),'T3':(82000,-900),'T4':(102500,400),'T5':(133800,-400)}        # low arches to slide under, at least 45 m between two obstacles
HURDLES={'H1':(9900,0,2300),'H2':(29500,-700,2000),'H3':(76500,600,2200),'H4':(97500,-500,2400),'H5':(108000,1100,1800),'H6':(128500,600,2000)}   # walls to jump, 90 high
ARCHES={'B1':(2300,1.62),'B2':(56800+0,1.7),'B3':(92500,1.6),'B4':(127800,1.7)}                          # rock arches over the whole lane
BLOSSOM=(-1500.,-7300.)
DECKS={}; STYLE={}
def bridge(name,x,sg):
    DECKS[name]=([(x,sg*(B+7200),1010),(x+40,sg*(B+3400),1000),(x,sg*B,1006),(x-40,sg*(B-2600),1000),(x,sg*(B-4700),985)],460,120); STYLE[name]='bau'
bridge('Q1',-8300,-1); bridge('Q2',8600,1)
WALLS={}; VINES={}; STUMPS={}

def lerp(a,b,t): return a+(b-a)*t
def smooth(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def curve(points,step=60.,closed=False):
    """Catmull-Rom through the points, resampled to an even step."""
    p=np.array(points,float); n=len(p)
    if closed: q=np.vstack([p[-1],p,p[0],p[1]]); m=n
    else: q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); m=n-1
    out=[]
    for i in range(m):
        a,b,c,d=q[i:i+4]; t=np.linspace(0,1,24,endpoint=False)[:,None]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    out=np.vstack(out+[p[:1] if closed else p[-1:]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(out,axis=0),axis=1))]
    u=np.linspace(0,s[-1],max(2,int(round(s[-1]/step))+1)); return np.stack([np.interp(u,s,out[:,k]) for k in range(out.shape[1])],1)
def distance(line,x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    if line is ROUTE: return np.abs(offset(x,y))
    q=np.stack([x.ravel(),y.ravel()],1); out=np.empty(len(q)); L=np.asarray(line)[:,:2]
    for i in range(0,len(q),4096):
        c=q[i:i+4096]; out[i:i+4096]=np.sqrt(((c[:,None,0]-L[None,:,0])**2+(c[:,None,1]-L[None,:,1])**2).min(1))
    return out.reshape(x.shape)
def edge(x,y):
    """1 at the foot of the cliffs, with shallow bays and spurs. Outside of it 1 per 150 m."""
    x=np.asarray(x,float); y=np.asarray(y,float); return 1+(offset(x,y)-RIM+230*np.sin(x/2100+.6)*np.cos(y/1700)+130*np.sin(x/870-y/990+2.)+60*np.sin(x/390+y/430))/15000.
def pond(x,y): return np.hypot((np.asarray(x,float)-OASIS[0])/OASIS[2],(np.asarray(y,float)-OASIS[1])/OASIS[3])
FEET=np.array([[*START],[*DEN],[*BLOSSOM]]+[track(s,o)[:2] for s,o in GATE_SPOTS.values()]+[track(s,o)[:2] for s,o,_ in HURDLES.values()],float)
def ridge(u): u=u%1.; return np.where(u<.68,smooth(0,.68,u),1-smooth(.68,1.,u))           # dune profile: long windward side, short slip face
def height(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); e=edge(x,y); off=offset(x,y); p=pond(x,y)
    low=26*np.sin(x/1500+.7)*np.cos(y/1250)+14*np.sin(x/640-y/810); z=42+low*.7+5*np.sin(.0091*x+.0031*y)
    # island: a chain of hills between the passes, low dunes over them
    gap=1.
    for q in PASSES: gap=gap*(1-np.exp(-((x-q)/1500.)**4))
    calm=smooth(700,2300,distance(FEET,x,y))*smooth(1.25,2.3,p); inner=smooth(-4600,-8300,off)*gap*calm
    z=z+inner*(330+150*np.sin(x/3100+1.))+smooth(-4400,-6200,off)*calm*ridge((x*.86+y*.5+420*np.sin(y/2300+.4))/2900.)*85+smooth(HALF+100,RIM,off)*80
    # cliffs in three steps, each too steep to walk
    r=np.maximum(0,e-1.)*15000; step=lambda a,b,h: h*smooth(a,b,r); z=z+np.minimum(r,500)*.22+step(160,620,900)+step(1100,1500,760)+step(2100,2600,620)+smooth(0,900,r)*(45*np.sin(x/410)+45*np.cos(y/370))
    bed=-95+9*np.sin(x/170)+7*np.cos(y/140); return np.where(p<1.5,lerp(bed,z,smooth(.72,1.22,p)),z)
def ground(x,y): return float(height(x,y))
@functools.lru_cache(None)
def deck(name,step=25.):
    pts,w,t=DECKS[name]; return curve([(x,y,ground(x,y)-12 if z is None else z) for x,y,z in pts],step),w,t
def _gate(n): x,y,yaw=track(*GATE_SPOTS[n]); return x,y,yaw,ground(x,y),195.
GATES={n:_gate(n) for n in GATE_SPOTS}
def hurdle_line(n):
    s,o,L=HURDLES[n]; x,y,yaw=track(s,o); a=math.radians(yaw+90); t=np.linspace(-L/2,L/2,12); return np.stack([x+t*math.cos(a),y+t*math.sin(a)],1)
def wall_line(n,back=80.,k=12): raise KeyError(n)
def vine_line(n,k=20): raise KeyError(n)
