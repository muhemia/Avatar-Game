"""Layout of the map Wueste in Unreal centimetres. Shared by Formen.py, Gewaechs.py (Blender), Streuung.py, Karte.py (Unreal), Laufweg.py, Pruefe.py.
All gaps, wall and vine distances are the proven ones of the forest (Tools/Leuchtwald/Plan.py), written once in the local frame of a line and then
turned into place: jump 600, wall run 1150 with the face 62 beside the lane, vine 280 behind the edge and 955 above it, landing 915 behind the vine."""
import math, functools
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
START = (-10900., -1950.)
AX, AY = 17000., 13500.                    # half axes of the basin
OASIS = (-3300., 3900., 1750., 1250.)      # pond: x, y, half axes
WATER = -20.
DEN = (8300., -9600.)                      # salt pan of the heavy beast
G = None                                   # marks a point on the ground
TRAIL = [(-12300,-2900),(-13000,800),(-10300,3700),(-8000,6300),(-4600,7300),(-600,7100),(3000,6500),(6500,6300),(10000,4900),(12700,1700),
 (12300,-2700),(9200,-5400),(5400,-5200),(1500,-4500),(-2500,-4350),(-6500,-4100),(-9800,-4250)]
# ---------------------------------------------------------------- lines: origin, yaw, side the wall lies on, style, last deck
LINES = {'A':((-9000,-1500),5,-1,'bau','H1'),'N':((6300,9700),183,1,'fels',None),'S':((-10500,-6500),-8,1,'fels','H3')}
UNIT = {1:([(0,0,G),(1400,40,330),(2200,20,380),(2800,0,396)],420,110),2:([(3400,0,396),(4300,30,398),(5200,0,400)],400,120),
        3:([(6350,0,380),(7200,30,390),(8000,0,385)],470,125),4:([(9195,0,380),(10150,-40,370),(11100,0,360)],470,125)}
DOWN = ([(9195,0,380),(10100,30,360),(10900,20,330),(12300,0,G)],450,120)
def place(line,x,y):
    (ox,oy),yaw,*_=LINES[line]; a=math.radians(yaw); return ox+x*math.cos(a)-y*math.sin(a),oy+x*math.sin(a)+y*math.cos(a)
DECKS={}; STYLE={}; WALLS={}; VINES={}; STUMPS={}; GATE_AT={}
for _l,(_o,_yaw,_side,_style,_end) in LINES.items():
    for _k,(_p,_w,_t) in UNIT.items():
        if _k==4 and _end is None: _p,_w,_t=DOWN
        DECKS[_l+str(_k)]=([(*place(_l,x,y),z) for x,y,z in _p],_w,_t); STYLE[_l+str(_k)]=_style
    WALLS['W'+_l]=(*place(_l,5780,_side*62),_yaw,_side,1720,150,1110)             # centre of the face, yaw, side, length, bottom, top
    VINES['V'+_l]=(*place(_l,8280,0),1338,_yaw,(*place(_l,8240,-_side*760),1470))   # x, y, top, travel yaw, support
    if _end: STUMPS[_end]=(*place(_l,11400,0),360,1150)
GATE_AT={'T1':('A1',.62),'T3':('S1',.62)}
# high line: from the top of H1 north-east over the second needle, and the long rock bridge H3 -> H1
def ray(p,q,s,off=0.):
    d=np.subtract(q,p)[:2].astype(float); d/=np.linalg.norm(d); return p[0]+d[0]*s-d[1]*off,p[1]+d[1]*s+d[0]*off
H1=STUMPS['H1'][:2]; H3=STUMPS['H3'][:2]; H2=ray(H1,(H1[0]+math.cos(math.radians(58)),H1[1]+math.sin(math.radians(58))),10350); STUMPS['H2']=(*H2,310,1200)
KYAW=math.degrees(math.atan2(H2[1]-H1[1],H2[0]-H1[0]))
DECKS['K1']=([(*ray(H1,H2,s,o),z) for s,o,z in ((100,0,1150),(1000,120,1200),(2300,160,1330),(3500,40,1440),(4300,0,1450))],380,120)
DECKS['K2']=([(*ray(H1,H2,s,o),z) for s,o,z in ((5500,0,1445),(6400,-60,1430),(7600,-260,1385),(9000,-160,1290),(10250,0,1198))],390,120)
VINES['VK']=(*ray(H1,H2,4580),2420,KYAW,(*ray(H1,H2,4540,820),2560)); _d=math.dist(H3,H1)
DECKS['K5']=([(*ray(H3,H1,s*_d,o),z) for s,o,z in ((.012,0,1150),(.25,170,1200),(.5,60,1215),(.75,-120,1190),(.988,0,1150))],360,120)
STYLE.update(K1='fels',K2='fels',K5='bau'); GATE_AT['T2']=('K5',.52)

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
ROUTE=curve(TRAIL,100.,True)
def distance(line,x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); q=np.stack([x.ravel(),y.ravel()],1); out=np.empty(len(q)); L=np.asarray(line)[:,:2]
    for i in range(0,len(q),4096):
        c=q[i:i+4096]; out[i:i+4096]=np.sqrt(((c[:,None,0]-L[None,:,0])**2+(c[:,None,1]-L[None,:,1])**2).min(1))
    return out.reshape(x.shape)
def edge(x,y):
    """1 at the foot of the cliffs, with bays and spurs."""
    x=np.asarray(x,float); y=np.asarray(y,float); a=np.arctan2(y/AY,x/AX); return np.hypot(x/AX,y/AY)*(1+.035*np.sin(5*a+.6)+.022*np.sin(11*a+2.)+.012*np.sin(23*a))
def pond(x,y): return np.hypot((np.asarray(x,float)-OASIS[0])/OASIS[2],(np.asarray(y,float)-OASIS[1])/OASIS[3])
FEET=np.array([[*START]]+[[p[0],p[1]] for pts,_,_ in DECKS.values() for p in pts if p[2] is None]+[[DEN[0],DEN[1]]],float)
LANE=np.vstack([curve([(p[0],p[1]) for p in pts],150.) for n,(pts,_,_) in DECKS.items()])   # flat ground below the walkways
def ridge(u): u=u%1.; return np.where(u<.68,smooth(0,.68,u),1-smooth(.68,1.,u))           # dune profile: long windward side, short slip face
def height(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); e=edge(x,y)
    calm=smooth(420,1900,np.minimum(np.minimum(distance(ROUTE[::3],x,y),distance(LANE,x,y)),distance(FEET,x,y)))*smooth(1.15,2.1,pond(x,y))
    wave=x*.86+y*.5; warp=520*np.sin(y/2300+.4)+260*np.sin(x/1500-y/2900)
    dunes=ridge((wave+warp)/3300.)*(150+190*smooth(-.4,.8,np.sin(x/5200+1.)*np.cos(y/4300))); low=26*np.sin(x/1500+.7)*np.cos(y/1250)+14*np.sin(x/640-y/810)
    z=42+low*.7+5*np.sin(.0091*x+.0031*y)+calm*dunes
    # cliffs in three steps, each too steep to walk
    r=np.maximum(0,e-1.)*15000; step=lambda a,b,h: h*smooth(a,b,r); z=z+np.minimum(r,500)*.22+step(160,620,900)+step(1100,1500,760)+step(2100,2600,620)+smooth(0,900,r)*(45*np.sin(x/410)+45*np.cos(y/370))
    p=pond(x,y); bed=-95+9*np.sin(x/170)+7*np.cos(y/140); return np.where(p<1.5,lerp(bed,z,smooth(.72,1.22,p)),z)
def ground(x,y): return float(height(x,y))
@functools.lru_cache(None)
def deck(name,step=25.):
    pts,w,t=DECKS[name]; return curve([(x,y,ground(x,y)-12 if z is None else z) for x,y,z in pts],step),w,t
def gate_at(n):
    d,f=GATE_AT[n]; c,w,t=deck(d); i=int(f*(len(c)-1)); v=c[i+1]-c[i-1]; return float(c[i][0]),float(c[i][1]),math.degrees(math.atan2(v[1],v[0])),float(c[i][2]),w/2
GATES={n:gate_at(n) for n in GATE_AT}
def wall_line(n,back=80.,k=12):
    x,y,yaw,sg,L,_,_=WALLS[n]; a=math.radians(yaw); t=np.linspace(-L/2,L/2,k); return np.stack([x+t*math.cos(a)-sg*back*math.sin(a),y+t*math.sin(a)+sg*back*math.cos(a)],1)
def vine_line(n,k=20):
    x,y,_,yaw,_=VINES[n]; a=math.radians(yaw); t=np.linspace(-600,1000,k); return np.stack([x+t*math.cos(a),y+t*math.sin(a)],1)
