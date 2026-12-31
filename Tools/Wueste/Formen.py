"""Builds the stone of the race track from Plan.py: two aqueducts across the lane, low arches to slide under, broken walls to jump.
blender -b --factory-startup -P Tools/Wueste/Formen.py [-- NAME ...] -> Art/Wueste/Formen/*.fbx, Stuecke.json. What you see is what you touch."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Gestalt import *
clear(); only={a for a in sys.argv[sys.argv.index('--')+1:] if a[0]!='-'} if '--' in sys.argv else set(); listing=OUT.parent/'Stuecke.json'; pieces=json.loads(listing.read_text()) if listing.exists() and only else {}
def keep(name,shape,mat,solid=True): pieces[name]=shape.save(name,mat,solid)
def causeway(name):
    """Ruined aqueduct: paved top on a masonry beam, a projecting cornice, broken ends."""
    c,w,t=deck(name,20.); R=rng(name); seed=int(R.integers(1000)); flat,side=frames(c); n=len(c); along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; h=w/2
    prof=np.array([(-h+7,0),(-h*.5,1),(0,1.5),(h*.5,1),(h-7,0),(h,-6),(h,-24),(h-5,-29),(h-17,-32),(h-19,-t*.62),(h-24,-t+4),(h-34,-t),(0,-t-2),(-h+34,-t),(-h+24,-t+4),(-h+19,-t*.62),(-h+17,-32),(-h+5,-29),(-h,-24),(-h,-6)],float); k=len(prof)
    P=c[:,None]+side[:,None]*prof[None,:,:1]+UP*prof[None,:,1:]; q=P*1.; rim=np.array([0,0,0,0,1,1,1,1,.5,.4,.5,.3,0,.3,.5,.4,.5,1,1,1]); chip=np.clip(noise(q,70.,seed)-.25,0,1)*26+noise(q,24.,seed+1)*1.5
    P=P-side[:,None]*(np.sign(prof[:,0])*rim*chip)[...,None]; P[...,2]+=noise(q,130.,seed+2)*1.6*(prof[:,1]>-3)
    for e,sg in ((0,-1),(n-1,1)): P[e]+=flat[e]*(sg*(np.round(noise(P[e],60.,seed+8)*1.4)*11+noise(P[e],30.,seed+9)*4))[:,None]
    ends=[]
    for e in (0,n-1): mid=c[e]+A(0,0,-t*.5); ends.append(np.stack([mid+(P[e]-mid)*f for f in (.98,.6,.02)]))
    P=np.concatenate([ends[0][::-1],P,ends[1]]); arc=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([prof,prof[:1]]),axis=0).T))]; v=np.r_[along[0]-np.array([90,50,4]),along,along[-1]+np.array([4,50,90])]/300.
    m=np.zeros(P.shape[:2]); m[3:-3]=np.clip((prof[:,1]>-3)*(.32+.75*noise(P[3:-3],190.,seed+4)+.3*np.abs(prof[:,0])/h),0,1); ao=np.where(prof[:,1]>-30,1,.72)[None,:]*np.ones_like(m); S=Shape(); S.grid(P,(arc/arc[-1]*round(arc[-1]/300))[None,:],v[:,None],np.stack([m,ao,np.full_like(m,R.random())],-1)); keep(name,S,'Quader')
def piers(name,every,width=240.):
    """Masonry piers and tall round arches below the aqueduct. The middle line of the track runs through the middle of one arch."""
    c,w,t=deck(name,20.); flat,side=frames(c); along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; mitte=along[int(np.argmin(np.abs(offset(c[:,0],c[:,1]))))]; at=[a for a in mitte+(np.arange(-20,20)+.5)*every if 130<a<along[-1]-130]; S=Shape(); R=rng(name+'P'); good=[]
    for a in at:
        i=int(np.argmin(np.abs(along-a))); x,y,z=c[i]; g=ground(x,y)
        if z-t-g<110 or not free(x,y,name,120): continue
        good.append(i); d=h=w/2-24; rows=max(2,round((z-t-g+60)/62)); hh=(z-t+4-g+60)/rows/2
        for r in range(rows):
            zz=g-60+hh*(2*r+1); f=1+.10*(1-r/rows)+(.10 if r in (rows-1,) else 0); S.box(A(x,y,zz),flat[i],side[i],UP,(width/2*f,d*f,hh+.6),7.,int(R.integers(999)),3.,R.uniform(.2,.8),.25,.6+.4*min(1,r/4))
    for i,j in zip(good,good[1:]):
        span=np.linalg.norm(c[j]-c[i])-width*1.1; rise=min(span*.42,(min(c[i][2],c[j][2])-t-ground(*c[(i+j)//2][:2]))*.55); stones=max(7,int(span/62))
        if span>1900 or rise<60: continue
        mid=(c[i]+c[j])/2; e=(c[j]-c[i])*A(1,1,0); e/=np.linalg.norm(e); s=np.cross(UP,e); base=min(c[i][2],c[j][2])-t-rise-26
        for q in range(stones):   # voussoirs, one row
            an=math.pi*(q+.5)/stones; p=A(*mid[:2],base)+e*(-math.cos(an)*span/2)+UP*math.sin(an)*rise; nrm=-e*math.cos(an)/span*2+UP*math.sin(an)/rise; nrm/=np.linalg.norm(nrm); tan=np.cross(s,nrm); step=np.hypot(math.sin(an)*span/2,math.cos(an)*rise)*math.pi/stones; S.box(p+nrm*18,tan,s,nrm,(step/2+1,w/2-30,24),5.,int(R.integers(999)),2.,R.uniform(.25,.75),0,.8)
            top=(c[i]*(1-(q+.5)/stones)+c[j]*(q+.5)/stones)[2]-t+4; lo=(p+nrm*36)[2]
            if top-lo>14: S.box(A(*p[:2],(top+lo)/2),e,s,UP,(math.sin(an)*span/2*math.pi/stones/2+4,w/2-36,(top-lo)/2+2),3.,int(R.integers(999)),1.5,R.uniform(.3,.7),0,.72)
    if S.n: keep(name+'_B',S,'Quader')
def hurdle(name):
    """Broken wall across the lane, a good hand's breadth lower than a jump. Two courses of old blocks that follow the ground."""
    at,o,L=HURDLES[name]; x,y,yaw=track(at,o); a=math.radians(yaw); f=A(math.cos(a),math.sin(a),0); s=np.cross(UP,f); R=rng(name); S=Shape()
    for row in range(2):
        t=-L/2+row*52
        while t<L/2-60-row*40:
            h=R.uniform(48,70); q=A(x,y,0)+s*(t+h); u=abs(t+h)/(L/2); t+=2*h+2
            if row and (R.random()<.10 or R.random()<(u-.72)*3): continue
            q[2]=ground(q[0],q[1])+(18 if not row else 66)+R.uniform(-2,2); S.box(q+f*R.uniform(-4,4),nz2(s+f*R.uniform(-.04,.04)),f,UP,(h,38+R.uniform(-3,3),26 if not row else 23),7.,int(R.integers(999)),3.,R.uniform(.2,.85),.35,.75+.25*row)
    for k in range(9): e=R.choice([-1,1]); q=A(x,y,0)+s*(e*(L/2+R.uniform(0,220)))+f*R.uniform(-160,160); q[2]=ground(q[0],q[1])+14; w=R.uniform(0,3); S.box(q,A(math.cos(w),math.sin(w),.1),A(-math.sin(w),math.cos(w),0),UP,(R.uniform(34,58),32,24),7.,int(R.integers(999)),3.,R.uniform(.2,.8),.4,.8)
    keep(name,S,'Quader')
def nz2(v): return v/np.linalg.norm(v)
def gate(name):
    """Low stone arch, clear height 118 as on Traverse. Cut blocks follow the same rim as in the forest."""
    x,y,yaw,z,half=GATES[name]; a=math.radians(yaw); s=A(-math.sin(a),math.cos(a),0); f=A(math.cos(a),math.sin(a),0); c=A(x,y,z); S=Shape(); R=rng(name)
    rim=curve([(-half-30,-85),(-half-46,40),(-half+4,150),(-half*.62,198),(0,207),(half*.62,198),(half-4,150),(half+46,40),(half+30,-85)],20.); L=np.r_[0,np.cumsum(np.hypot(*np.diff(rim,axis=0).T))]; n=15
    for j in range(n):
        q=[np.interp((j+e)/n*L[-1],L,rim[:,i]) for e in (.5,) for i in (0,1)]; p=[np.interp(np.clip((j+e)/n,0,1)*L[-1],L,rim[:,i]) for e in (0,1) for i in (0,1)]; t=s*(p[2]-p[0])+UP*(p[3]-p[1]); t/=np.linalg.norm(t); o=np.cross(f,t); S.box(c+s*q[0]+UP*q[1],t,f,o,(L[-1]/n/2+1.5,58+R.uniform(-4,5),46+R.uniform(-1.5,1.5)),7.,int(R.integers(999)),3.,R.uniform(.2,.8),.3)
    keep(name,S,'Quader')
jobs=[(n,causeway,(n,)) for n in DECKS]+[(n+'_B',piers,(n,1350.)) for n in DECKS]+[(n,gate,(n,)) for n in GATES]+[(n,hurdle,(n,)) for n in HURDLES]
for n,f,a in jobs:
    if not only or n in only: f(*a)
listing.write_text(json.dumps(pieces,indent=0)); print('FORMEN',len(pieces),'pieces',sum(p['tris'] for p in pieces.values()),'triangles')
