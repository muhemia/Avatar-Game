"""Schneeluchs: snow leopard and lynx crossed with an owl. Feather ruff and mantle, very long feathered tail, slate rosettes.
Bone names of Velis for trunk, neck, head and legs (hoof_ and toe_ are the paws), tail_1..tail_5 for the tail.
blender -b --factory-startup -P Tools/Berge/Tiere/Schneeluchs.py -> Art/Berge/Tiere/Schneeluchs"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Bergkern import *
out,tx=folder('Schneeluchs'); rng=np.random.default_rng(12)
J=dict(root=(0,0,0),hips=(-36,0,64),spine=(-10,0,64),chest=(18,0,62),neck_1=(35,0,66),neck_2=(43,0,73),head=(51,0,80),jaw=(56,0,76),tail_1=(-52,0,63),tail_2=(-70,0,54),tail_3=(-89,0,45),tail_4=(-109,0,41),tail_5=(-128,0,45)); END=(-147,0,55)
par=dict(hips='root',spine='hips',chest='spine',neck_1='chest',neck_2='neck_1',head='neck_2',jaw='head',tail_1='hips',tail_2='tail_1',tail_3='tail_2',tail_4='tail_3',tail_5='tail_4')
for s,n in sides():
    J.update({'ear_'+n:(49,s*7,89),'scapula_'+n:(27,s*8,71),'fore_'+n:(26,s*9.5,46),'knee_'+n:(31,s*9.5,22),'cannon_'+n:(30.5,s*9.5,8),'hoof_'+n:(35.5,s*9.5,4.5),'femur_'+n:(-37,s*7,62),'tibia_'+n:(-26,s*10,44),'hock_'+n:(-48,s*9.5,23),'pastern_'+n:(-44,s*9.5,8),'toe_'+n:(-39,s*9.5,4.5)})
    par.update({f'ear_{n}':'head',f'scapula_{n}':'chest',f'fore_{n}':f'scapula_{n}',f'knee_{n}':f'fore_{n}',f'cannon_{n}':f'knee_{n}',f'hoof_{n}':f'cannon_{n}',f'femur_{n}':'hips',f'tibia_{n}':f'femur_{n}',f'hock_{n}':f'tibia_{n}',f'pastern_{n}':f'hock_{n}',f'toe_{n}':f'pastern_{n}'})
clear()
F=Field((-154,-22,0),(76,22,104),.42)
F.ball((24,0,58),(20,12,16.5),k=1); F.ball((0,0,57),(27,11.5,14),9); F.ball((-20,0,59),(20,10.6,13),9); F.ball((-36,0,60),(15,11.5,13.5),8)
F.limb([(34,0,70,8),(18,0,70,6.5),(-10,0,68,6),(-36,0,68,6.5),(-49,0,64,5.5)],8); F.limb([(33,0,62,12),(42,0,71,9.8),(50,0,79,8.6)],7,.92)
F.limb([(-46,0,63,7),(-58,0,60,6),(-70,0,54,5.6),(-89,0,45,5.4),(-109,0,41,5.2),(-128,0,45,4.6),(-145,0,54,2.6)],6)
F.ball((53,0,82.5),(10,9.2,8.8),5); F.limb([(57,0,81.5,6.2),(62.5,0,79,4.9),(66,0,77.6,4.1)],4,1.05); F.limb([(56,0,76.4,4.6),(63,0,74.4,3.4)],3); F.ball((68.8,0,79.4),(1.9,2.4,1.6),1.5,rot=-20)
def side(s):
    F.ball((57,s*5.2,78.6),(6,3.4,4.6),4); F.ball((65.2,s*2.6,76.6),(3.9,2.7,2.7),2); F.ball((60,s*4.3,86.6),(4,2,1.7),2,rot=-18); F.ball((61.7,s*5.0,83.3),(2.6,2.4,2.3),1.1,cut=True,yaw=s*20); F.ball((70.3,s*1.2,79.0),(1.,.65,.6),.5,cut=True,yaw=s*25); F.limb([(69.8,0,77.0,.28),(67.5,s*2,75.1,.34),(63,s*4.2,75.6,.3)],.7,cut=True)
    F.ball((27,s*9,62),(11,5.4,15),7,rot=16); F.limb([(25,s*9.2,54,7.2),(26,s*9.5,45,5.8),(29.5,s*9.5,33,4.7),(31,s*9.5,22,4.1),(30.5,s*9.5,10,4.0)],5,.92); F.ball((24.6,s*9.5,46),(3.4,3.2,3.8),3)
    F.ball((-36,s*7.5,55),(13,6.4,15),7,rot=-20); F.limb([(-30,s*9.4,52,8.4),(-26.5,s*10,44,6.4),(-37,s*9.8,33,5),(-47.4,s*9.5,23.4,3.6)],5,.88); F.ball((-48.5,s*9.5,23.6),(2.8,2.6,3.2),2); F.limb([(-47.8,s*9.5,22,3.5),(-44.5,s*9.5,10,3.8)],3,.95)
    for x in(34,-40.2):
        F.ball((x,s*9.5,5.4),(8.2,6.3,4.9),3)
        for k in(-1.5,-.5,.5,1.5): F.ball((x+6.6-abs(k)*1.1,s*9.5+k*2.9,3.9),(3.6,1.75,2.9),1.3)
        for k in(-1,0,1): F.limb([(x+4,s*9.5+k*2.9,8,.35),(x+10.5,s*9.5+k*2.95,4,.35)],.8,cut=True)
for s in(1,-1): side(s)
F.D=np.maximum(F.D,(.7-F.ax[2])[None,None,:]); body=F.object('Koerper','L_Fell',26000)
# narrower islands than usual: the folds of the eye sockets must not share texels with the brow
active(body); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(38),island_margin=.0015); bpy.ops.object.mode_set(mode='OBJECT')
# ---------------------------------------------------------------- coat
SP=np.array([[-150,0,56],[-128,0,45],[-109,0,41],[-89,0,45],[-70,0,54],[-52,0,63],[-36,0,64]],float)
def flow(P):
    x,y,z=np.asarray(P,float).T; f=np.array([-1,0,-.18])*np.ones((len(x),1)); w=lambda f,m,d:mix(f,np.broadcast_to(np.array(d,float),f.shape),m); f=w(f,ss(48,34,z)*(x>-60),(-.10,0,-1)); t=ss(-50,-60,x); f=mix(f,np.stack([-np.ones_like(x),0*x,np.interp(x,[-148,-128,-109,-89,-70,-52],[.6,.4,-.05,-.35,-.5,-.45])],1),t); f=w(f,ss(33,42,x)*ss(56,64,z),(-.75,0,-.65)); f=w(f,ss(48,56,x)*(z>70),(-1,0,.25)); return nz(f)
def rosettes(P):
    """slate rings with a paler middle, bands on the tail, solid spots on the legs and head"""
    x,y,z=P.T; sg=np.where(y>0,0,41.7); big=(x>-56)&(x<40); cell=np.where(big,8.6,4.6); q=np.stack([x/cell+sg,(z+.55*np.abs(y))/cell*1.12],1); g=np.floor(q); ring=np.zeros(len(P)); mid=ring.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            c=g+[a,b]; k=np.stack([c[:,0],c[:,1],0*c[:,0]],1); h=[lattice(k,sd) for sd in(31,32,33)]; dx=q[:,0]-c[:,0]-.2-.6*h[0]; dy=q[:,1]-c[:,1]-.2-.6*h[1]; an=np.arctan2(dy,dx); r=np.hypot(dx*.85,dy); R=(.30+.10*h[2])*(1+.10*np.sin(an*3+h[0]*9)); hole=.55+.45*np.sin(an*2+h[1]*20); ring=np.maximum(ring,np.where(big,ss(.115,.05,np.abs(r-R))*ss(.05,.35,hole),ss(R*.95,R*.65,r))); mid=np.maximum(mid,big*ss(R,R*.7,r))
    return ring,mid
def coat(P):
    P=np.asarray(P,float); x,y,z=P.T; a=np.abs(y); n1=lattice(P*.12,3); n2=lattice(P*.5,5); c=mix(const(rgb(196,194,212),P),rgb(230,228,240),ss(.2,.85,n1)); c=mix(c,rgb(160,154,184),ss(66,74,z)*(x>-50)*(x<40)*.6); body_=(x>-54)*(x<44); under=ss(50,44,z)*body_*ss(9.5,6.0,a)*ss(33,40,z); c=mix(c,rgb(246,244,250),np.maximum(under,ss(6,2,z)*.6)); ring,mid=rosettes(P); keep=(1-under)*(1-ss(63,65,x))*(1-ss(10,4,z)); c=mix(c,rgb(170,160,192),mid*keep*.55*(x>-54)); c=mix(c,rgb(58,52,78),ring*keep*np.where(x>44,.55,.88)*np.where(x<-54,0,1)); band=.5+.5*np.sin(x*.62); t=ss(-54,-62,x); c=mix(c,rgb(66,58,92),t*ss(.62,.80,band+.10*(n2-.5))*.9)
    hd=ss(47,53,x)*(z>70); c=mix(c,rgb(246,244,250),hd*(ss(79,75,z)*.9+ss(62,66,x)*ss(82,79,z)*.7)); c=mix(c,rgb(88,78,112),hd*ss(1.2,.4,np.abs(a-3.1-.10*(z-86)))*ss(85,88,z)*.75); e=np.sqrt(((x-61.6)/3.5)**2+((z-83.3)/2.7)**2); eye=(a>2.8)*hd; c=mix(c,rgb(250,248,252),eye*ss(1.75,1.2,e)*.75); c=mix(c,rgb(34,26,44),eye*ss(1.12,.85,e)*ss(85.4,84.4,z)); tear=eye*np.exp(-((z-83+(x-63)*-1.1)/.9)**2)*0; c=mix(c,rgb(180,118,146),ss(69.0,69.8,x)*ss(78.0,78.7,z)*ss(2.4,1.8,a)); line=ss(.55,.2,np.abs(y))*(x>67.5)*(z<78)*(z>75.5); return np.clip(mix(c,rgb(70,54,78),line*.7),0,1)
srf=Surface(body); x,y,z=srf.mid.T; a=np.abs(y); nn=srf.mn; hair=Part(); eyed=np.linalg.norm(np.stack([x,a,z],1)-[62,5,83.3],axis=1); lit=lambda P:np.clip(coat(P)*1.08,0,1); trunk=(x>-54)*(x<42)*(z>36)+0.
fur(hair,srf,trunk+1e-9,4300,8.0,3.0,.26,.35,0,flow,lit); fur(hair,srf,trunk*(nn[:,2]<-.1)*(z<56)*(a<10)+1e-9,760,14,3.8,.14,.9,1,flow,lit); fur(hair,srf,(z<38)*(z>7)*(x>-60)+1e-9,1100,3.6,2.1,.20,.4,0,flow,lit); fur(hair,srf,(x>47)*(x<66)*(z>70)*ss(4.6,5.8,eyed)+1e-9,700,2.8,1.6,.20,.1,0,flow,lit); fur(hair,srf,ss(58,46,z)*(z>38)*np.clip(-nn[:,0]+.2,0,1)*(x>-60)*(x<44)*(a>5)+1e-9,320,7,2.8,.22,.7,1,flow,lit)
for s in(1,-1): # whiskers, chin
    for i in range(9): p0=np.array([66+rng.uniform(-1.4,1.4),s*4.6,76.8+rng.uniform(-1,1)]); d=nz(np.array([rng.uniform(-.2,.5),s*1.,rng.uniform(-.35,.25)])); L=rng.uniform(8,13); lock(hair,[p0-d*.8,p0+d*L*.5+[0,0,.4],p0+d*L+[0,0,-.8]],.42,['head']*3,rgb(248,246,252),(0,0,1),rng)
hairs=hair.make('Haar','L_Haar',True)
# ---------------------------------------------------------------- feathers: ruff round the face, mantle over the shoulders, tail
fe=Part()
def ring_ruff(xc,zc,ry,rz,back,count,L,w,col,bone,tilt,tone):
    for i in range(count):
        t=2*np.pi*(i+rng.uniform(-.3,.3))/count; o=np.array([0,np.sin(t),np.cos(t)]); rt=np.array([xc-.10*rz*(np.cos(t)),0,zc])+o*[0,ry,rz]; d=nz(o*[0,1,1]*back+np.array([-1,0,-.10])); up=nz(o+np.array([back,0,0])*1.); sd=nz(np.cross(up,d)); l=L*rng.uniform(.85,1.18)*(1.12-.22*np.cos(t)); feather(fe,rt,d,sd,up,l,w*rng.uniform(.85,1.15),col,bone,np.array(tone)*rng.uniform(.86,1.08),camber=.12,bend=tilt)
ring_ruff(53.2,81.2,8.2,7.6,.50,36,8.0,3.0,0,'head',.16,(1.,1.,1.)); ring_ruff(51.0,81.4,8.4,8.2,.80,36,10.5,3.4,0,'head',.10,(1.,1.,1.)); ring_ruff(48.6,80.8,8.4,8.6,.85,34,12.5,4.0,0,'head',.06,(.94,.93,.98)); ring_ruff(45.8,78,8.6,9.0,.62,32,14,4.4,1,'neck_2',.04,(.95,.94,1.)); ring_ruff(41,73,9.6,10.2,.45,32,15.5,4.8,1,'neck_1',.02,(.92,.91,.98))
size=lambda P,n:np.interp(P[:,0],[-30,0,24,40],[8,10.5,11.5,9]); w=lambda P,n:ss(.10,.40,n[:,2])*ss(-32,-22,P[:,0])*ss(42,38,P[:,0])*ss(58,63,P[:,2]); p,nrm,f,L=srf.spread(w,size,flow,16000,.34,.50); print('INFO mantle',len(p))
for i in np.argsort(p[:,0]): feather(fe,p[i]-nrm[i]*.4,nz(f[i]+nrm[i]*.13),np.cross(nrm[i],f[i]),nrm[i],L[i]*rng.uniform(.9,1.2),L[i]*.46,1 if rng.random()<.6 else 2,tuple(p[i]),np.array([1,1,1])*rng.uniform(.85,1.08),nu=5,camber=.14)
TB=curve([J['hips'],*[J[f'tail_{k}'] for k in range(1,6)],END],121); S0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(TB,axis=0),axis=1))]; TT=nz(np.gradient(TB,axis=0)); kn=np.array([S0[np.linalg.norm(TB-np.array(J[f'tail_{k}']),axis=1).argmin()] for k in range(1,6)]+[S0[-1]])
def tail_tag(s_): q=np.interp(s_,kn,np.arange(6))-.5; q=np.clip(q,0,3.999); j=int(q); return (f'tail_{j+1}',f'tail_{j+2}',round(float(1-(q-j)),2))
rows=30
for r_ in range(rows):
    u=r_/(rows-1.); s_=kn[0]-5+(kn[-1]-kn[0]+4)*u; i=int(np.searchsorted(S0,s_)); i=min(i,120); T=TT[i]; B=np.array([0,1.,0]); N_=np.cross(T,B); N_=N_ if N_[2]>0 else -N_; R0=np.interp(u,[0,.15,.8,1],[5.2,5.4,4.9,2.4]); m=13 if u<.93 else 10; band=(r_%4)<2
    for j in range(m):
        t=2*np.pi*(j+.5*(r_%2)+rng.uniform(-.2,.2))/m; o=np.cos(t)*N_+np.sin(t)*B; l=np.interp(u,[0,.3,.85,1],[11,15,20,24])*rng.uniform(.88,1.12); d=nz(T+o*np.interp(u,[0,.4,1],[.26,.36,.30])); feather(fe,TB[i]+o*R0*.85,d,nz(np.cross(o,d)),o,l,l*.31,3 if band else 0,[tail_tag(s_+l*v) for v in np.linspace(0,1,5)],np.array([1,1,1])*rng.uniform(.88,1.06),nu=5,camber=.14,bend=-.05)
fed=fe.make('Federn','L_Feder',True)
er=Part(); [ear(er,(49.5,s*6.0,87.0),(-.28,s*.50,.86),(.86,s*.42,.05),12,4.6,f'ear_{n}',s) for s,n in sides()]; ears=er.make('Ohren','L_Ohr')
tuft=Part()
for s,n in sides():
    d=nz(np.array([-.28,s*.50,.86])); tip=np.array([49.5,s*6.0,87.0])+d*10.2
    for i in range(3): q=nz(d+rng.normal(0,.12,3)+[-.15,0,0]); feather(tuft,tip,q,nz(np.cross(q,[1,s*.4,0])),nz(np.array([.8,s*.5,0])),rng.uniform(8,11),1.7,3,f'ear_{n}',(.62,.56,.80),nu=5,bend=-.08)
tufts=tuft.make('Pinsel','L_Feder',True)
claw=Part()
for s,n in sides():
    for x0,b in((34,'hoof_'+n),(-40.2,'toe_'+n)):
        for k in(-1.5,-.5,.5,1.5): e=np.array([x0+9.4-abs(k)*1.1,s*9.5+k*2.9,3.2]); tube(claw,curve([e-[1,0,-.4],e+[1.3,0,.2],e+[2.3,0,-1.2]],7),.62*(1-np.linspace(0,1,7)**1.6)+.04,7,b,rgb(74,60,96))
claws=claw.make('Krallen','L_Kralle')
eye=Part(); [ball(eye,(61.1,s*4.7,83.1),(.80,s*.60,.05),2.4,at='head') for s in(1,-1)]; eyes=eye.make('Augen','L_Auge')
# ---------------------------------------------------------------- textures
body_paint(body,tx,'Luchs',2048,furred(coat,flow,1.5,lambda P:np.clip(ss(68.8,69.6,P[:,0])+(np.hypot((P[:,0]-61.6)/3.2,(P[:,2]-83.3)/2.4)<1)*(np.abs(P[:,1])>2.8),0,1)),1.4); hair_sheet(tx,'T_LuchsHaar_M')
def plumes(N=1024):
    """four feathers side by side: white with slate tip, white with rosette bar, grey, banded slate violet"""
    u,v,_=noise_uv(N,1,1,1); col=np.floor(u*4).astype(int); q=np.clip((u*4%1-.5)/.46,-1,1); w=np.clip((.98-v)/.96,0,1); m=np.abs(q); P=np.stack([w*26-m*8,q*2.4+col*9,0*q],-1).reshape(-1,3); barb=lattice(P*[4.6,1,1],5).reshape(N,N); fine=lattice(P*[11,2,1],6).reshape(N,N); big=lattice(np.stack([u*20,v*18,0*u],-1).reshape(-1,3),2).reshape(N,N); sh=np.exp(-(q/(.05*(1.15-w)))**2); e=w+.06*(barb-.5)-.10*m; W_=np.broadcast_to(rgb(242,240,248),(N,N,3)); D_=rgb(64,56,88); c=np.zeros((N,N,3)); 
    def put(k,x): c[col==k]=np.broadcast_to(x,(N,N,3))[col==k]
    put(0,mix(mix(W_,rgb(206,200,222),ss(.3,.7,big)),D_,ss(.78,.90,e)*.55)); put(1,mix(mix(W_,rgb(200,194,218),.35+0*w),D_,np.maximum(ss(.10,.05,np.abs(e-.55))*.75,ss(.80,.92,e)*.85))); put(2,mix(np.broadcast_to(rgb(168,162,190),(N,N,3)),W_,ss(.62,.92,e))); put(3,mix(np.broadcast_to(rgb(84,74,116),(N,N,3)),rgb(236,212,168),ss(.86,.97,e)*.9))
    c=c*(.76+.30*barb+.14*fine)[...,None]; c=mix(c,rgb(214,204,224),sh*.45); split=lattice(np.stack([w*15,np.sign(q)*3+col*5,0*q],-1).reshape(-1,3),8).reshape(N,N); depth=.10+.20*ss(.6,.8,split); A=np.maximum(1-ss(-.02,.02,m-(1-depth*(.35+.65*fine))),sh>.4); save(tx,'T_LuchsFeder_C',np.concatenate([np.clip(c,0,1),A[...,None]],2)); save(tx,'T_LuchsFeder_N',bump(.5*barb+.4*fine+sh,1.4))
plumes(); eye_sheet(tx,'T_LuchsAuge_C',rgb(244,180,60),rgb(255,226,130),(.26,.30),.80); ear_sheet(tx,'T_LuchsOhr_C',rgb(196,150,176),rgb(240,236,246),rgb(76,68,98))
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg={}; rad={}
for a_,b_,r_ in(('hips','spine',12),('spine','chest',13),('chest','neck_1',14),('neck_1','neck_2',10),('neck_2','head',9),('tail_1','tail_2',6),('tail_2','tail_3',5.4),('tail_3','tail_4',5.2),('tail_4','tail_5',5)): seg[a_]=(J[a_],J[b_]); rad[a_]=r_
seg['head']=((53,0,82),(66,0,79)); rad['head']=9; seg['jaw']=((58,0,74.6),(65,0,73.4)); rad['jaw']=1.; seg['tail_5']=(J['tail_5'],END); rad['tail_5']=4
for s,n in sides():
    for a_,b_,r_ in(('scapula','fore',9),('fore','knee',5.4),('knee','cannon',4.2),('cannon','hoof',4),('femur','tibia',10),('tibia','hock',6),('hock','pastern',3.8),('pastern','toe',4)): seg[f'{a_}_{n}']=(J[f'{a_}_{n}'],J[f'{b_}_{n}']); rad[f'{a_}_{n}']=r_
    seg['hoof_'+n]=((36,s*9.5,4),(42,s*9.5,3)); seg['toe_'+n]=((-38.5,s*9.5,4),(-32,s*9.5,3)); rad['hoof_'+n]=rad['toe_'+n]=5
names,W=skin(srf.P,seg,rad,lambda P:np.where(P[:,0]<-54,3.4,np.interp(P[:,2],[5,28,60],[1.1,1.8,4.2])),side=2.5); W=relax(body,W,14); bind(rig,body,names,W)
for o,q in((hairs,hair),(fed,fe),(tufts,tuft),(ears,er),(claws,claw),(eyes,eye)): bind_part(rig,o,q,names,W,srf.P)
joints(out,J); preview('Schneeluchs',tx,dict(L_Fell=('T_Luchs_C',0,0,.8),L_Haar=('T_LuchsHaar_M','B',1,.8),L_Feder=('T_LuchsFeder_C','A',1,.6),L_Ohr=('T_LuchsOhr_C',0,0,.8),L_Kralle=(None,0,1,.35),L_Auge=('T_LuchsAuge_C',0,0,.05)))
material('L_Feder').use_backface_culling=True
slots('Schneeluchs',{'skeleton':'own, see Joints.json (Velis names without veil_, hoof_/toe_ are the paws, tail_1..5)','L_Fell':dict(kind='opaque',C='T_Luchs_C',N='T_Luchs_N',ORM='T_Luchs_ORM'),'L_Haar':dict(kind='hair card, masked, two sided',M='T_LuchsHaar_M',channels='R strand shade, G root to tip, B mask',vertex='Farbe=hair colour'),'L_Feder':dict(kind='masked, both sides are modelled, one sided',C='T_LuchsFeder_C',N='T_LuchsFeder_N',channels='C.A mask',roughness=.6,vertex='tint, multiply'),'L_Ohr':dict(kind='opaque, thin',C='T_LuchsOhr_C',uv='left half inside, right half back'),'L_Kralle':dict(kind='opaque',vertex='Farbe=colour',roughness=.35),'L_Auge':dict(kind='eye, opaque',C='T_LuchsAuge_C',roughness=.05,emissive=[.9,.6,.2],note='a faint glow at night suits it')})
turns=dict(hips=(3,0,0),chest=(-6,0,0),neck_1=(-24,0,0),neck_2=(-8,0,0),head=(20,18,0),scapula_l=(16,0,0),fore_l=(26,0,0),knee_l=(-20,0,0),scapula_r=(-18,0,0),fore_r=(-18,0,0),knee_r=(-30,0,0),cannon_r=(-20,0,0),femur_l=(-24,0,0),tibia_l=(6,0,0),femur_r=(26,0,0),tibia_r=(-26,0,0),hock_r=(20,0,0),tail_1=(-16,10,0),tail_2=(-8,14,0),tail_3=(10,14,0),tail_4=(14,10,0),tail_5=(14,6,0))
shots('Schneeluchs',dict(Seite=((-36,-500,85),(-36,0,48),50),Vorn=((270,-190,110),(-6,0,50),48),Kopf=((178,-92,100),(48,0,80),66)),rig,turns,((190,-440,130),(-30,0,44),46))
export(rig,'Schneeluchs',out,body); print('INFO fertig')
