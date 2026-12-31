"""Layout of the map Leuchtwald in Unreal centimetres. Shared by Formen.py (Blender), Karte.py (Unreal) and Pruefe.py.
The measures come from Spiel_v_alpha/Phase_0/WORLD_RULES.md and from the proven course Traverse:
wall face 60 beside the running line, anchor 280 behind the edge and 970 above it, landing 915 behind the anchor."""
import json, math, functools
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
START = (-8200., -800.)
WATER = -14.
# ---------------------------------------------------------------- Velis: closed escape route on the ground
TRAIL = [(-4300,800),(-2900,1500),(-1000,2500),(1700,2900),(5200,2500),(7700,3500),(7900,5200),(6000,6500),(2500,7100),
 (-2500,6700),(-6500,5900),(-8900,4200),(-9900,1800),(-9500,-700),(-7800,-3200),(-4800,-4800),(-600,-5500),(3400,-5600),
 (6600,-5000),(7500,-3500),(5900,-2400),(2600,-2500),(-600,-2600),(-2800,-1700),(-3700,-450)]
DEN = (-7600, -6000)
# ---------------------------------------------------------------- living giants: x, y, scale, yaw (tree_Urwald)
GIANTS = [(-4750,-1780,.95,35),(-900,-1400,1.0,148),(1700,1400,1.05,282),(3000,-1320,.92,126),(-3900,2700,1.0,61),(-6900,2050,1.12,183),
 (3200,4000,1.0,286),(-600,4000,1.0,32),(-4700,3900,.98,118),(-5200,-6500,1.15,254),(200,-7300,1.1,129),(5000,-7000,1.2,195),
 (9300,1900,1.2,20),(9100,-2300,1.15,300),(-11300,-900,1.2,75),(-10900,4300,1.1,140),(4300,8700,1.2,10),(-700,8600,1.15,230),(-6400,7900,1.2,85),(9700,6300,1.1,45),(-10300,-4300,1.15,100)]
# ---------------------------------------------------------------- broken giants with a flat top: x, y, radius, top
STUMPS = {'H1':(4700,-600,360,1150),'H2':(-2420,300,330,1424),'H3':(4560,-3900,340,1150),'H4':(-2700,4250,300,1200)}
G = None  # marks a point on the ground
# ---------------------------------------------------------------- the land around the first valley. Nothing inside the old rim moves.
# regions: centre x, y, half axes. Auen: open meadows for the herds. Schlucht: dark fern gorge for the foxes.
LAND = {'Auen':(0,19400,16500,7600),'Schlucht':(1500,-16800,13500,6000)}
# passes through the rim: from, to, half width
PASS = [((-3400,8300),(-3400,13500),620),((7000,7400),(9200,13800),620),((2600,-7900),(2700,-12500),620),((-7600,-6900),(-8000,-13500),620)]
POND = (7200,21800,3100,1700)
GIANTS2 = [(-12800,17200,1.1,40),(-13200,22400,1.2,200),(-7600,25200,1.1,310),(-900,25900,1.2,95),(4300,13900,1.05,15),(13200,17400,1.15,150),(13600,23200,1.2,280),(-5600,14100,1.0,75),
 (-9800,-15200,1.1,20),(-7400,-19800,1.2,140),(-4300,-14600,1.0,260),(-2600,-20600,1.15,80),(300,-17200,1.05,200),(3300,-20900,1.2,330),(5600,-15000,1.0,110),(7200,-18900,1.1,45),(10400,-15600,1.15,230),(11600,-19000,1.1,10)]
# the northern line repeats the proven southern one, moved as a whole
MOVE = (1500,20400)
# ---------------------------------------------------------------- walkways: points (x, y, top), width, thickness
DECKS = {
 # middle line along the brook, eastwards
 'M1':([(-6700,-760,G),(-5300,-590,330),(-4500,-493,380),(-3900,-420,396)],420,100),
 'M2':([(-3300,-380,396),(-2400,-290,398),(-1500,-250,400)],390,120),
 'M3':([(-350,-250,380),(400,-60,390),(1300,200,385)],470,125),
 'M4':([(2495,240,380),(3400,30,370),(4000,-330,360),(4400,-560,360)],470,125),
 'M5':([(4130,560,330),(4900,620,340),(5700,560,250),(6900,560,G)],400,115),
 # high line above the brook, westwards
 'K1':([(4610,-330,1150),(4000,60,1190),(2750,215,1325),(1580,250,1450),(900,320,1460),(300,350,1450)],370,120),
 'K2':([(-900,430,1445),(-1700,520,1434),(-2350,800,1426),(-2800,1400,1412),(-2960,2200,1370),(-2900,3200,1280),(-2720,4060,1198)],380,120),
 'K5':([(4560,-3700,1150),(4608,-2700,1190),(4655,-1700,1180),(4700,-800,1150)],340,115),
 # north line above the escape route, westwards
 'N1':([(6400,4450,G),(5000,4950,340),(4300,5120,375),(3700,5200,380)],420,120),
 'N2':([(3100,5250,385),(2300,5330,410),(1500,5350,420)],400,120),
 'N3':([(350,5350,395),(-600,5290,390),(-1500,5240,380)],470,125),
 'N4':([(-4295,5190,370),(-5200,5060,360),(-6000,4720,340),(-7250,3950,G)],450,120),
 # south line, eastwards
 'S1':([(-6400,-2520,G),(-5050,-2977,335),(-4400,-3197,365),(-3800,-3400,380)],410,120),
 'S2':([(-3200,-3560,385),(-2400,-3850,410),(-1600,-3900,420)],390,120),
 'S3':([(-450,-3900,395),(400,-3950,390),(1200,-3950,380)],470,104),
 'S4':([(2395,-3950,370),(3300,-3930,365),(4260,-3900,360)],460,125),
}
def moved(pts): return [(x+MOVE[0],y+MOVE[1],z) for x,y,z in pts]
for a_,s_ in (('A1','S1'),('A2','S2'),('A3','S3'),('A4','S4')): DECKS[a_]=(moved(DECKS[s_][0]),)+DECKS[s_][1:]
STUMPS['H5']=(STUMPS['H3'][0]+MOVE[0],STUMPS['H3'][1]+MOVE[1])+STUMPS['H3'][2:]
# ---------------------------------------------------------------- running walls: x0, x1, y of the face, side the wall lies on, bottom, top
WALLS = {'W1':(-1780,-60,-312,-1,150,1120),'W2':(60,1780,5412,1,150,1080),'W3':(-1880,-160,-3962,-1,150,1100)}
WALLS['W4']=(WALLS['W3'][0]+MOVE[0],WALLS['W3'][1]+MOVE[0],WALLS['W3'][2]+MOVE[1])+WALLS['W3'][3:]
# ---------------------------------------------------------------- grips: x, y, top, travel direction, support
VINES = {'V1':(1580,215,1338,1,None),'V2':(20,380,2420,-1,('giant',2,2520)),'V4':(-1780,5232,1350,-1,('giant',7,1470)),'V5':(-3380,5205,1345,-1,('giant',8,1460)),
 'V6':(1480,-3950,1350,1,('pillar',(1500,-4720),1490)),'V7':(1480+MOVE[0],-3950+MOVE[1],1350,1,('pillar',(1500+MOVE[0],-4720+MOVE[1]),1490))}
# ---------------------------------------------------------------- sliding gates: walkway and how far along it
GATE_AT = {'T1':('M1',.62),'T2':('K5',.52),'T3':('S1',.62),'T4':('A1',.62)}
# ---------------------------------------------------------------- mushroom steps round a stump: first angle, turn, count
STEPS = {'H2':(230,-1,10),'H4':(100,1,8),'H5':(145,-1,8)}
NEW = ('A1','A2','A3','A4')   # walkways of the wider forest

def lerp(a,b,t): return a+(b-a)*t
def smooth(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def brook(x): return 180*np.sin(np.asarray(x)/2100)+110*np.sin(np.asarray(x)/900+1)
def breadth(x): return 340+55*np.sin(np.asarray(x)/700)+260*smooth(6600,8200,x)+420*smooth(-9300,-10600,x)
def bank(x,y): return np.abs(y-brook(x))-breadth(x)
def curve(points,step=60.,closed=False):
    """Catmull-Rom through the points, resampled to an even step."""
    p=np.array(points,float); n=len(p)
    if closed: q=np.vstack([p[-1],p,p[0],p[1]]); m=n
    else: q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); m=n-1
    out=[]
    for i in range(m):
        a,b,c,d=q[i:i+4]; t=np.linspace(0,1,24,endpoint=False)[:,None]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    out=np.vstack(out+[p[:1] if closed else p[-1:]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(out,axis=0),axis=1))]
    u=np.linspace(0,s[-1],max(2,int(round(s[-1]/step))+1))
    return np.stack([np.interp(u,s,out[:,k]) for k in range(out.shape[1])],1)
ROUTE=curve(TRAIL,100.,True)
def distance(line,x,y):
    """Planar distance to a densely sampled line, in blocks to stay small in memory."""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); q=np.stack([x.ravel(),y.ravel()],1); out=np.empty(len(q)); L=line[:,:2]
    for i in range(0,len(q),4096):
        c=q[i:i+4096]; out[i:i+4096]=np.sqrt(((c[:,None,0]-L[None,:,0])**2+(c[:,None,1]-L[None,:,1])**2).min(1))
    return out.reshape(x.shape)
def edge(x,y): return np.hypot((np.asarray(x)+400)/11900,(np.asarray(y)-600)/9500)
def capsule(x,y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1); return np.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
def passes(x,y): return np.min([capsule(np.asarray(x,float),np.asarray(y,float),a,b)-w for a,b,w in PASS],0)
def region(n,x,y): cx,cy,a,b=LAND[n]; return (np.hypot((np.asarray(x,float)-cx)/a,(np.asarray(y,float)-cy)/b)-1)*math.sqrt(a*b)
def fresh(x,y): return np.minimum(np.min([region(n,x,y) for n in LAND],0),passes(x,y))
def rimmed(x,y):
    """How far outside the walkable land, in cm of the old rim formula. Below zero inside."""
    a=(edge(x,y)-1.)*10400; b=fresh(x,y); k=420.; h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-np.where(a>0,h*h*k*.25,0)
def pond(x,y): cx,cy,a,b=POND; return (np.hypot((np.asarray(x,float)-cx)/a,(np.asarray(y,float)-cy)/b)-1)*math.sqrt(a*b)+90*np.sin(np.asarray(x)/520.)+70*np.cos(np.asarray(y)/410.)
def height(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); d=bank(x,y)
    lane=smooth(350,1100,np.minimum(distance(ROUTE,x,y),distance(FEET,x,y)))
    fine=7*np.sin(.0091*x+.0031*y)+5*np.cos(.0127*y-.004*x)
    hill=95*np.sin(x/1130+.7)*np.cos(y/980)+70*np.sin(x/640-y/810)
    z=34+fine+(26+hill)*(.22+.78*lane); low=8+.35*fine; z=np.where(z<low+20,low+20*np.exp((z-low-20)/20),z)   # never below the water table
    # The rim is steeper than any walkable slope and shallower than any climbable face.
    far=smooth(300,3000,(edge(x,y)-1)*10400); calm=smooth(1500,4200,distance(LINE_A,x,y)); z=z+far*calm*(150*np.sin(x/3300+.4)*np.cos(y/2900)+90*np.sin(x/1900-y/2300))
    z=np.where(far>0,np.maximum(z,18+.35*fine),z); w=smooth(520,-420,pond(x,y)); z=lerp(z,-50+6*np.sin(x/170)+5*np.cos(y/140),w)
    rim=np.maximum(0,rimmed(x,y))
    z=z+np.where(rim<260,rim**2/520*1.0,rim*1.55-273)*(1)
    z=np.minimum(z,2300+60*np.sin(x/500)+60*np.cos(y/430))
    wet=smooth(-190,470,d); gorge=smooth(1.03,1.10,edge(x,y))
    bed=-46+6*np.sin(x/170)+5*np.cos(y/140)
    return np.where(gorge<1,lerp(bed,z,np.maximum(wet,gorge)),z)
LINE_A=np.array([p[:2] for n in NEW for p in DECKS[n][0]],float); LINE_A=np.vstack([np.linspace(a,b,12) for a,b in zip(LINE_A[:-1],LINE_A[1:])])
FEET=np.array([[START[0],START[1]]]+[[p[0],p[1]] for pts,_,_ in DECKS.values() for p in pts if p[2] is None],float)
def ground(x,y): return float(height(x,y))
@functools.lru_cache(None)
def deck(name,step=25.):
    pts,w,t=DECKS[name]
    return curve([(x,y,ground(x,y)-12 if z is None else z) for x,y,z in pts],step),w,t
def gate_at(n):
    d,f=GATE_AT[n]; c,w,t=deck(d); i=int(f*(len(c)-1)); v=c[i+1]-c[i-1]; return float(c[i][0]),float(c[i][1]),math.degrees(math.atan2(v[1],v[0])),float(c[i][2]),w/2
GATES={n:gate_at(n) for n in GATE_AT}
ALL=GIANTS+GIANTS2
RINGS={float(k):v for k,v in json.loads((ROOT/'Art/Leuchtwald/Stammringe.json').read_text()).items()}
@functools.lru_cache(None)
def foot(i):   # counts through GIANTS and GIANTS2
    """Origin height of giant i, sunk into the ground."""
    return ground(*ALL[i][:2])-120
def girth(i,z,angle):
    """Trunk surface of giant i in cm at world height z and world angle in degrees, None where the bole has split."""
    x,y,s,yaw=ALL[i]; h=(z-foot(i))/s/100; key=min(RINGS,key=lambda k:abs(k-h))
    r=RINGS[key][int(round(-(angle-yaw)%360/15))%24]
    return None if r is None or r<.3 else r*100*s
