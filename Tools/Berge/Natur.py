"""Rocks, crystals, conifers, dwarf pine, grass, flowers and the far mountains. blender -b --factory-startup -P Tools/Berge/Natur.py [-- NAME ...] -> Art/Berge/Formen, Natur.json
Names Gras_ and Busch_ are read by the senses of the animals as cover (GroveSinne.cpp)."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Netz import *
from Plan import *
only=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set(); listing=ART/'Natur.json'
if only and listing.exists(): pieces.update(json.loads(listing.read_text()))
want=lambda n: not only or n in only
def polytope(R,size,k,rings=44,seg=64,sink=.25):
    """Boulder: a ball cut by planes, so that it keeps clear faces and edges."""
    a=np.linspace(0,math.pi,rings)[:,None]; b=np.linspace(0,math.tau,seg,endpoint=False)[None]; d=np.stack([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)*np.ones_like(b)],-1); n=R.normal(size=(k,3)); n/=np.linalg.norm(n,axis=1)[:,None]; h=R.uniform(.62,1.,k); q=d@n.T; r=np.min(np.where(q>.12,h/np.maximum(q,.12),9),-1); return d*np.minimum(r,1.25)[...,None]*A(*size)
def boulder(n,size,parts,amp,seed):
    if not want(n): return
    R=np.random.default_rng(seed); S=Shape(); S0=A(*size)
    for j in range(parts):
        f=1 if j==0 else R.uniform(.45,.8); P=polytope(R,S0*f*A(R.uniform(.8,1.1),R.uniform(.8,1.1),R.uniform(.85,1.1)),15); o=A(0,0,0) if j==0 else A(R.uniform(-.8,.8)*S0[0],R.uniform(-.8,.8)*S0[1],-S0[2]*(1-f)*R.uniform(.7,1.05)); P=P+o; c=P.mean((0,1)); N=(P-c)/(np.linalg.norm(P-c,axis=-1)[...,None]+1e-9); g=S0.mean(); P=P+N*(rock(P,seed+j,(g*.55,g*.55,g*.30))*amp*g)[...,None]
        up=np.clip(N[...,2],0,1); m=np.clip(smooth(.45,.85,up)*.9+.3*noise(P,g*.5,seed),0,1); ao=.6+.4*smooth(-S0[2],-S0[2]*.2,P[...,2]); S.grid(P,np.linspace(0,round(math.tau*g/300)+1,P.shape[1]+1)[None],P[...,2][:,:1]/300,np.stack([m,ao,np.full_like(m,R.random())],-1))
    S.save(n,'Fels')
for j,(s,p) in enumerate([((95,80,62),1),((120,85,70),2),((70,70,90),1),((150,110,75),3)]): boulder('Brocken_%d'%j,s,p,.10,10+j)
for j,(s,p) in enumerate([((420,300,520),4),((560,330,430),5),((300,280,720),3)]): boulder('Schrofen_%d'%j,s,p,.085,30+j)
def crystal(n,k,size,seed):
    if not want(n): return
    R=np.random.default_rng(seed); S=Shape()
    for j in range(k):
        a=R.uniform(0,math.tau); t=0 if j==0 else R.uniform(.25,.75); L=size*(1-.75*t)*R.uniform(.8,1.1); r=L*R.uniform(.11,.16); d=A(math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)); u_=np.cross(d,A(.3,.9,.1)); u_/=np.linalg.norm(u_); v_=np.cross(d,u_); o=A(math.cos(a),math.sin(a),0)*size*.10*(j>0); th=np.linspace(0,math.tau,6,endpoint=False)+R.uniform(0,1); w=R.uniform(.75,1.2,6); rows=[]
        for z,f in ((-.18,.75),(.0,1.),(.40,1.04),(.74,.98)): rows.append(o+d*z*L+(u_*np.cos(th)[:,None]+v_*np.sin(th)[:,None])*(r*f*w)[:,None])
        tip=o+d*L+u_*r*R.uniform(-.3,.3); rows.append(np.repeat(tip[None],6,0)+(rows[-1]-o-d*.74*L)*.02); P=np.stack(rows); g=np.array([0,.1,.5,.85,1.])[:,None]*np.ones((1,6)); S.grid(P,np.linspace(0,1,7)[None],g[:,:1],np.stack([g*0,.5+.5*g,np.full_like(g,R.random())],-1))
    S.save(n,'Kristall')
crystal('Kristall_0',7,150,51); crystal('Kristall_1',11,230,52); crystal('Kristall_2',5,90,53)
def card(S,base,dirn,side,L,w,u0,u1,droop,rows=4,tone=.5,v0=0.,v1=1.,shade=1.):
    t=np.linspace(0,1,rows)[:,None]; c=base+dirn*L*t+A(0,0,-1)*(droop*L*t**2); P=np.stack([c-side*w/2,c+side*w/2],1); S.grid(P,np.array([[u0,u1]]),v0+(v1-v0)*t,np.dstack([np.full((rows,2),.0),np.full((rows,2),shade)*(.55+.45*t),np.full((rows,2),tone)]),wrap=False)
def conifer(n,H,seed,spread=.24,bare=.10):
    if not want(n): return
    R=np.random.default_rng(seed); S=Shape(); r0=H*.022; bend=R.uniform(-.03,.03,2)*H; ax=lambda t: A(bend[0]*t*t,bend[1]*t*t,H*t); S.tube([ax(0)-A(0,0,30),ax(.33),ax(.66),ax(.985)],[r0*1.25,r0*.85,r0*.5,r0*.12],12,200.,.08,seed,0,.8); S.uv[-1]=np.c_[.82+.16*np.abs((S.uv[-1][:,0]*2)%2-1),S.uv[-1][:,1]]; levels=int(H/38)
    for i in range(levels):
        t=bare+(1-bare)*(i/levels)**.92; L=H*spread*(1-t)**.80*R.uniform(.82,1.12)+H*.028; k=8 if t<.6 else 6; a0=R.uniform(0,math.tau)
        for j in range(k):
            a=a0+j*math.tau/k+R.uniform(-.2,.2); lift=lerp(-.10,.75,t**1.6)+R.uniform(-.10,.10); d=A(math.cos(a),math.sin(a),lift); d/=np.linalg.norm(d); sd=A(-math.sin(a),math.cos(a),0); up=np.cross(d,sd); l=L*R.uniform(.8,1.1); w=l*.46+12; tone=R.random()
            for tilt in (.35,-.35): card(S,ax(t),d,sd*math.cos(tilt)+up*math.sin(tilt),l,w,0,.78,lerp(.30,.06,t),4,tone,shade=.55+.45*t)
    card(S,ax(.94),A(0,0,1),A(1,0,0),H*.075,H*.04,0,.78,0,2); card(S,ax(.94),A(0,0,1),A(0,1,0),H*.075,H*.04,0,.78,0,2); S.save(n,'Arve')
conifer('Arve_0',980,61); conifer('Arve_1',720,62,.27,.06); conifer('Arve_2',1250,63,.20,.16)
if want('Busch_Latsche'):
    R=np.random.default_rng(71); S=Shape()
    for j in range(46):
        a=R.uniform(0,math.tau); q=R.uniform(0,95); e=R.uniform(.25,1.3); d=A(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)); sd=A(-math.sin(a),math.cos(a),0); L=R.uniform(75,125); b=A(math.cos(a)*q,math.sin(a)*q,R.uniform(0,28)); up=np.cross(d,sd)
        for tilt in (.6,-.6): card(S,b,d,sd*math.cos(tilt)+up*math.sin(tilt),L,L*.72,0,.78,.12,3,R.random(),shade=.9)
    S.save('Busch_Latsche','Arve')
def tuft(n,cell,k,H,W,seed):
    if not want(n): return
    R=np.random.default_rng(seed); S=Shape(); u0,u1=cell/4+.012,cell/4+.238
    for j in range(k): a=j*math.pi/k+R.uniform(-.2,.2); s=A(math.cos(a),math.sin(a),0); f=A(-s[1],s[0],0); card(S,f*R.uniform(-.2,.2)*W,A(0,0,1)+f*R.uniform(-.22,.22),s,H*R.uniform(.85,1.1),W,u0,u1,0,3,R.random())
    S.save(n,'Kraut')
tuft('Gras_0',0,4,34,42,81); tuft('Gras_1',1,4,38,42,82); tuft('Blume_0',2,3,30,34,83); tuft('Blume_1',3,3,28,34,84)
if want('Horst'):
    # slender rock tower, exactly 900 high with a flat top 80 wide: perch of the Gratgeier, small ones stop the charge of the Kristallbueffel
    S=Shape(); k=72; th=np.linspace(0,math.tau,k,endpoint=False); d=np.stack([np.cos(th),np.sin(th),th*0],1); z=np.linspace(-80,890,64); r=46+118*(1-np.clip(z/890,0,1))**1.5+10*np.sin(z/95.); lob=1+.10*np.sin(3*th+1)+.06*np.sin(5*th); P=d[None]*(r[:,None]*lob[None])[...,None]+A(0,0,1)*z[:,None,None]; P=P+d[None]*(rock(P,91,(90,90,70))*15*smooth(890,800,z)[:,None])[...,None]; rings=[P]
    for f,h in ((.93,6),(.7,9.5),(.35,10),(.01,10)): rings.append((d*(46*lob*f)[:,None]+A(0,0,890+h))[None])
    P=np.concatenate(rings); m=np.zeros(P.shape[:2]); m[64:]=.6; S.grid(P,np.linspace(0,2,k+1)[None],P[...,2][:,:1]/300,np.stack([m,.6+.4*smooth(-80,200,P[...,2]),np.full_like(m,.5)],-1)); S.save('Horst','Fels')
if want('Bergkranz'):
    # the far mountains: one ring of terrain round the map, scenery only
    ra=np.r_[np.geomspace(21500,95000,130)]; th=np.linspace(0,math.tau,900,endpoint=False); X=ra[:,None]*np.cos(th)[None]; Y=ra[:,None]*np.sin(th)[None]; t=(ra[:,None]-21500)/73500; c=ridged(X,Y,52000,91,7); d=ridged(X,Y,15000,97,5); e_=.5+.5*noise2(X,Y,30000,99); Z=lerp(1500.,8000.,smooth(0,.3,t))+(4200+25000*smooth(.02,.45,t))*(c-.12)*(.55+.6*e_)+4200*(d-.35)*smooth(0,.2,t); Z=np.where(t<.02,Z-2600*(1-t/.02),Z); P=np.stack([X,Y,Z],-1); S=Shape(); g=smooth(3000,9000,Z); S.grid(P,(th/math.tau*300)[None][:,:1]+np.linspace(0,300,901)[None],ra[:,None]/900,np.stack([g,np.ones_like(g),np.full_like(g,.5)],-1)); S.save('Bergkranz','Ferne')
listing.write_text(json.dumps(pieces,indent=0)); print('NATUR',{k:v['tris'] for k,v in pieces.items()})
