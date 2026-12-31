"""Builds the rock of the map from Plan.py: ledges, running walls, needles, arches, horns for the ropes.
blender -b --factory-startup -P Tools/Berge/Formen.py [-- NAME ...] -> Art/Berge/Formen/*.fbx, Stuecke.json
What you see is what you touch: the visible mesh is also the collision. Vertex colour: red snow and moss, green shade, blue tone."""
import sys, json
sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Netz import *
from Plan import *
import Netz
only=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set(); listing=ART/'Stuecke.json'
if only and listing.exists(): pieces.update(json.loads(listing.read_text()))
def gz(p): return height(p[...,0],p[...,1])
def strata(q,seed): return rock(q,seed)*1.25
def normals(P):
    """Outward normals of a closed ring grid, for the displacement."""
    u=np.roll(P,-1,1)-np.roll(P,1,1); v=np.gradient(P,axis=0); n=np.cross(u,v); n/=np.linalg.norm(n,axis=-1)[...,None]+1e-9; c=P.mean(1,keepdims=True); return n*np.sign(((P-c)*n).sum(-1).mean())
def frame(c):
    d=np.gradient(c,axis=0); f=d*A(1,1,0); f/=np.linalg.norm(f,axis=1)[:,None]; return f,np.stack([-f[:,1],f[:,0],np.zeros(len(c))],1)
def ledge(n):
    """A rib of rock that carries a walkway. Low ones stand on the trail, high ones are free bridges with a heavy belly."""
    c,w=deck(n,14.); f,s=frame(c); m=len(c); R=rng(n); seed=int(R.integers(1000)); along=np.arange(m)*14.; g=gz(c); clear=c[:,2]-g; bridge=clear.max()>620
    a1=lambda size,k: noise(np.c_[along,along*0,along*0],size,k); half=w/2*(1+.05*a1(260.,seed)); lo=1+.09*a1(300.,seed+1); ro=1+.09*a1(300.,seed+2)
    if bridge: t=along/along[-1]; depth=np.minimum(clear+70,170+230*np.abs(2*t-1)**2.2+30*a1(240.,seed+3))
    else: depth=np.maximum(clear,0)+75
    # profile: top from left to right, right flank, underside, left flank
    k1,k2,k3=26,24,14; X=np.r_[np.linspace(-1,1,k1),np.ones(k2),np.linspace(1,-1,k3),-np.ones(k2)]; D=np.r_[np.zeros(k1),np.linspace(.02,.98,k2),np.ones(k3),np.linspace(.98,.02,k2)]; K=len(X)
    rnd=np.r_[(np.abs(np.linspace(-1,1,k1))**9)*9,np.zeros(K-k1)]; wide=np.where(X[None]>0,ro[:,None],lo[:,None])*half[:,None]
    flare=1+(.20 if not bridge else -.30)*D[None]**1.5; P=c[:,None]+s[:,None]*(X[None]*wide*flare)[...,None]-A(0,0,1)*(D[None]*depth[:,None]+rnd[None])[...,None]
    N=normals(P); wall=smooth(.0,.06,D)[None,:]; amp=21*wall+1.0*(1-wall); P=P+N*(strata(P,seed)*amp)[...,None]; P[...,2]+=(noise(P,150.,seed+6)*2.2)*(1-wall)
    ends=[]
    for e,sg in ((0,-1),(m-1,1)):
        P[e]+=f[e]*(sg*(strata(P[e],seed+9)*13))[:,None]; mid=c[e]-A(0,0,depth[e]*.5); rings=[]
        for q in (.94,.78,.55,.3,.03): r=mid+(P[e]-mid)*q; r=r+f[e]*(sg*((1-q)*5+strata(r,seed+9)*9))[:,None]; rings.append(r)
        ends.append(np.stack(rings))
    P=np.concatenate([ends[0][::-1],P,ends[1]]); cap=5; V=np.r_[along[0]-np.linspace(150,30,cap),along,along[-1]+np.linspace(30,150,cap)]/300.; mid=P[len(P)//2]; arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([mid,mid[:1]]),axis=0),axis=1))]
    top=np.r_[np.zeros(cap),np.ones(m),np.zeros(cap)][:,None]*(1-smooth(0,.05,D))[None]; snow=np.clip(top*(.62+.5*noise(P,170.,seed+12)+.2*noise(P,50.,seed+13)),0,1); ao=np.where(D[None]>0,.62+.38*(1-D[None]),1)*(.9+.1*noise(P,70.,seed+14))
    S=Shape(); S.grid(P,(arc/300)[None],V[:,None],np.stack([snow,ao,np.full_like(snow,R.random())],-1),flip=True); S.save(n,'Fels')
    if bridge:   # feet that carry the bridge, beside the trail
        S=Shape(); j=0
        for q in ((.12,.5,.86) if m*14>2000 else (.5,)):
            i=int(q*(m-1)); 
            if clear[i]<420: continue
            for sg in (-1,1):
                p=c[i]+s[i]*sg*(w*.5+R.uniform(120,190)); gg=gz(p[None])[0]; stone(S,[c[i]+s[i]*sg*w*.20-A(0,0,depth[i]*.55),c[i]*.4+p*.6+A(0,0,(gg-c[i][2])*.42),A(p[0],p[1],gg+190),A(*(p[:2]+s[i][:2]*sg*60),gg-100)],[150,128,150,235],30,seed+20+j,24.,snow=.3); j+=1
        if j: S.save(n+'_B','Fels')
def wall(n):
    w=WALLS[n]; a,b=A(*w['a'],0),A(*w['b'],0); L=np.linalg.norm(b-a); d=(b-a)/L; sg=w['side']; s=A(-d[1],d[0],0)*sg; R=rng(n); seed=int(R.integers(999)); T=300.; rad=62.; step=17.; per=[]
    for x in np.arange(rad,L-rad,step): per.append((x,0.,0))
    arc=np.linspace(0,math.pi/2,7)[:-1]
    for q in arc: per.append((L-rad+rad*math.sin(q),rad-rad*math.cos(q),1))
    for z in np.arange(rad,T-rad,step*1.5): per.append((L,z,1))
    for q in arc: per.append((L-rad+rad*math.cos(q),T-rad+rad*math.sin(q),1))
    for x in np.arange(rad,L-rad,step*1.3): per.append((L-x,T,2))
    for q in arc: per.append((rad-rad*math.sin(q),T-rad+rad*math.cos(q),1))
    for z in np.arange(rad,T-rad,step*1.5): per.append((0,T-z,1))
    for q in arc: per.append((rad-rad*math.cos(q),rad-rad*math.sin(q),1))
    per=np.array(per); k=len(per); face=(per[:,2]==0)[None]; xy=a+d*per[:,:1]+s*(per[:,1:2]+60); base=min(gz(xy)) -70; top=w['z']+690+110*noise(np.c_[per[:,0],per[:,1]*.3,per[:,0]*0],330.,seed)+60*np.sign(noise(np.c_[per[:,0],per[:,1],per[:,0]*0],170.,seed+1))*(per[:,2]!=0)
    top=np.where(per[:,2]==0,np.maximum(top,w['z']+600),top); rows=np.linspace(0,1,78); P=np.repeat(xy[None],78,0); P[...,2]=base+rows[:,None]*(top-base); nxt=np.roll(xy,-1,0)-np.roll(xy,1,0); N=np.c_[nxt[:,1],-nxt[:,0],nxt[:,0]*0]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N*=np.sign(((xy-xy.mean(0))*N).sum(1).mean())
    q=P*1.; line=np.abs(P[...,2]-w['z']-150)<420; rough=np.where(face,np.where(line,3.2,smooth(420,640,np.abs(P[...,2]-w['z']-150))*20+3.2),34.); foot=np.where(face,10,70)*np.exp(-(P[...,2]-base-70)/90); glatt=np.where(face,np.where(line,1.,smooth(640,420,np.abs(P[...,2]-w['z']-150))),0.); P=P+N[None]*(strata(q,seed)*rough*(1-glatt)+noise(q,A(620,620,640),seed)*4.*glatt+foot)[...,None]   # the running face bends by less than the runner notices
    rings=[P]; mid=a+d*per[:,:1]*1.+s*(T/2+60); mid=mid+d*np.clip(rad*1.3-per[:,:1],0,99)-d*np.clip(per[:,:1]-L+rad*1.3,0,99)
    for f,h in ((.8,10),(.5,22),(.2,30),(.0,32)): r=mid*(1-f)+xy*f; r=r*A(1,1,0); r[:,2]=top*f+(1-f)*np.interp(per[:,0],np.sort(per[:,0]),top[np.argsort(per[:,0])])+h; r[:,2]+=noise(r,60.,seed+5)*12*(f>0); rings.append(r[None])
    P=np.concatenate(rings); lenp=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([xy,xy[:1]]),axis=0),axis=1))]; m=np.zeros(P.shape[:2]); m[78:]=.9; m[:78]=np.clip(smooth(top-70,top+20,P[:78,:,2])*.8,0,1); ao=.55+.45*smooth(base,base+330,P[...,2])
    S=Shape(); S.grid(P,(lenp/300)[None],P[...,2][:,:1]/300.,np.stack([m,ao,np.full_like(m,.4)],-1)); S.save(n,'Fels')
def needle(n):
    x,y,r,top=NEEDLES[n]; R=rng(n); seed=int(R.integers(999)); k=150; th=np.linspace(0,math.tau,k,endpoint=False); d=np.stack([np.cos(th),np.sin(th),th*0],1); c=A(x,y,0); g=min(gz(c+d*r*1.2))-70
    z=np.linspace(g,top-12,int((top-g)/15)); u=((top-z)/(top-g))[:,None]; lob=1+.075*np.sin(3*th+seed)+.05*np.sin(5*th+2*seed); cut=np.min([np.where(np.cos(th-a)>.2,h/np.maximum(np.cos(th-a),.2),9) for a,h in zip(R.uniform(0,math.tau,7),R.uniform(.88,1.04,7))],0); lob=np.minimum(lob,cut*1.03)
    P=c+d[None]*(r*lob[None]*(1+.24*u**1.3))[...,None]+A(0,0,1)*z[:,None,None]; P=P+d[None]*(noise(P,A(260,260,420),seed)*7+noise(P,A(90,90,260),seed+1)*3+34*np.exp(-(z-g-70)/110)[:,None])[...,None]; rings=[P]
    for f,h in ((.985,5),(.95,11),(.8,12),(.55,12),(.3,12),(.1,12),(.004,12)): q=c+d*(r*lob*f)[:,None]+A(0,0,top-12+h); q[:,2]+=noise(q,120.,seed+3)*2.*(f<.9); rings.append(q[None])
    P=np.concatenate(rings); m=np.zeros(P.shape[:2]); m[len(z):]=np.clip(.75+.5*noise(P[len(z):],150.,seed+5),0,1); ao=np.r_[.55+.45*smooth(g,g+380,z),np.ones(7)][:,None]*np.ones((1,k))
    S=Shape(); S.grid(P,np.linspace(0,round(math.tau*r/300),k+1)[None],np.r_[z/300,z[-1]/300+np.linspace(.03,1.1,7)][:,None],np.stack([m,ao,np.full_like(m,R.random())],-1),flip=True); S.save(n,'Fels')
def arch(n):
    x,y,yaw,z,half=gate(n); a=math.radians(yaw); s=A(-math.sin(a),math.cos(a),0); f=A(math.cos(a),math.sin(a),0); c=A(x,y,z); R=rng(n); seed=int(R.integers(99)); S=Shape()
    rim=[(-half-44,-150),(-half-66,40),(-half-8,176),(-half*.62,228),(0,238),(half*.62,228),(half+8,176),(half+66,40),(half+44,-150)]; inner=c+A(0,0,60)
    # The inside keeps the proven clear height, blocks grow only on the outside.
    out=lambda P: smooth(-.1,.5,((P-P.mean(1,keepdims=True))*(P.mean(1,keepdims=True)-inner)).sum(-1)/(np.linalg.norm(P-P.mean(1,keepdims=True),axis=-1)*np.linalg.norm(P.mean(1,keepdims=True)-inner,axis=-1)+1e-6))
    stone(S,[c+s*u+A(0,0,v) for u,v in rim],[104,84,80,78,80,78,80,84,104],40,seed,38.,out,.9,.92,(90,90,70)); S.save(n,'Fels')
def horn(n):
    """A bent horn of rock beside the trail, the rope hangs from its tip."""
    v=VINES[n]; x,y,z=v['at']; a=math.radians(v['yaw']); s=A(-math.sin(a),math.cos(a),0)*v['side']; f=A(math.cos(a),math.sin(a),0); R=rng(n); seed=int(R.integers(99)); o=A(x,y,z+30); b=o+s*690; g=gz(b[None])[0]; H=z-g; b[2]=g
    S=Shape(); stone(S,[b+s*70-A(0,0,90),b+s*46+A(0,0,H*.30),b+s*10+A(0,0,H*.68),b-s*150+A(0,0,H*.96),b-s*400+A(0,0,H*1.045),o+A(0,0,34),o-s*70+A(0,0,6)],[300,215,172,140,100,60,22],44,seed,30.,snow=.55,size=(170,170,95)); S.save('Horn_'+n,'Fels')
jobs=[(n,ledge) for n in DECKS]+[(n,wall) for n in WALLS]+[(n,needle) for n in NEEDLES]+[(n,arch) for n in GATES]+[(n,horn) for n in VINES]
for n,f in jobs:
    if not only or n in only: f(n)
listing.write_text(json.dumps(pieces,indent=0)); print('FORMEN',len(pieces),'pieces',sum(p['tris'] for p in pieces.values()),'triangles')
