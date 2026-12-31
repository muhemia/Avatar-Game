"""Kristallbueffel: musk ox with slate plates and amethyst along the back, long hair skirt, downswept horns.
Skeleton names and joints of the Keiler, so PoseKeiler in GroveTiere.cpp can pose it. Plates keep the second UV set for Spreizen.
blender -b --factory-startup -P Tools/Berge/Tiere/Kristallbueffel.py -> Art/Berge/Tiere/Kristallbueffel"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Bergkern import *
out,tx=folder('Kristallbueffel'); rng=np.random.default_rng(8)
J=dict(root=(0,0,0),hips=(-56,0,94),spine=(-14,0,100),chest=(34,0,100),neck=(72,0,97),head=(90,0,94),jaw=(98,0,76),tail_1=(-92,0,101),tail_2=(-99,0,92),tail_3=(-103,0,81),tail_4=(-105,0,70),tail_5=(-106,0,60))
par=dict(hips='root',spine='hips',chest='spine',neck='chest',head='neck',jaw='head',tail_1='hips',tail_2='tail_1',tail_3='tail_2',tail_4='tail_3',tail_5='tail_4')
for s,n in sides():
    J.update({'ear_'+n:(82,s*19,99),'scapula_'+n:(50,s*20,112),'fore_'+n:(55,s*27,92),'elbow_'+n:(45,s*31,62),'wrist_'+n:(58,s*32,27),'toe_'+n:(62,s*33,11),'femur_'+n:(-58,s*22,92),'tibia_'+n:(-43,s*31,62),'hock_'+n:(-68,s*32,34),'heel_'+n:(-60,s*33,11)})
    par.update({'ear_'+n:'head','scapula_'+n:'chest','fore_'+n:'scapula_'+n,'elbow_'+n:'fore_'+n,'wrist_'+n:'elbow_'+n,'toe_'+n:'wrist_'+n,'femur_'+n:'hips','tibia_'+n:'femur_'+n,'hock_'+n:'tibia_'+n,'heel_'+n:'hock_'+n})
clear()
F=Field((-112,-56,1),(150,56,172),.66)
F.ball((32,0,96),(44,38,44),k=1); F.ball((-10,0,92),(50,39,40),14); F.ball((-52,0,91),(42,36,40),14); F.ball((38,0,128),(34,22,26),16)
F.limb([(72,0,118,16),(44,0,138,14),(10,0,132,15),(-20,0,120,16),(-54,0,115,16),(-86,0,102,12)],14); F.limb([(56,0,100,35),(76,0,98,29),(90,0,95,23)],12); F.limb([(-86,0,102,8),(-96,0,95,5),(-101,0,84,3.5)],6)
F.ball((92,0,94),(22,21,24),9); F.limb([(94,0,97,19),(108,0,87,16),(122,0,75,13.5),(132,0,67.5,12)],8,.92); F.limb([(94,0,78,14),(112,0,66,10),(126,0,59,7.5)],7); F.ball((134,0,67),(7.5,12.5,10),5,rot=-20); F.ball((84,0,110),(16,20,12),8)
def side(s):
    F.ball((100,s*15,84),(16,8,15),8); F.ball((106.5,s*17.2,96),(4.6,4.0,2.9),1.4,cut=True,rot=-24); F.ball((106,s*14.5,102),(9,5,4),4,rot=-30,yaw=-s*12)
    F.ball((139,s*6.2,69.5),(3.2,2.7,3.4),1.6,cut=True,rot=-20); F.limb([(136,s*3,58.8,.6),(126,s*8.5,61.4,.8),(113,s*13,68,.7)],1.6,cut=True)
    F.ball((50,s*22,98),(24,17,30),10,rot=12); F.limb([(55,s*27,90,20),(45,s*31,62,13.5),(52,s*31.6,44,10),(58,s*32,27,8.4),(60,s*33,15,8.8)],7); F.ball((41,s*32,62),(8,8,9),6)
    F.ball((-56,s*21,82),(27,18,32),10,rot=-14); F.limb([(-50,s*28,76,19),(-43,s*31,60,13.5),(-56,s*32,45,9.8),(-68,s*32,33,7.4),(-62,s*33,15,8.2)],7); F.ball((-70,s*32,36),(5,6,6),4)
for s in(1,-1): side(s)
F.D=np.maximum(F.D,(9.-F.ax[2])[None,None,:]); body=F.object('Koerper','U_Haut',30000)
G=Field((-80,-50,0),(86,50,19),.5)
for s in(1,-1):
    for x in(64,-58):
        for d in(1,-1): G.limb([(x-3,s*33+d*4.2,13,5.4),(x+3,s*33+d*4.8,5.2,6.4),(x+8,s*33+d*4,2.8,4)],2,.84); G.limb([(x-6,s*33+d*4.6,5,5),(x+2,s*33+d*4.8,4.6,5.4)],2.5,.84)
G.D=np.maximum(G.D,(.2-G.ax[2])[None,None,:]); hoof=G.object('Hufe','U_Huf',3200,1)
# ---------------------------------------------------------------- plates
def flow(P):
    x,y,z=np.asarray(P,float).T; f=np.stack([-np.ones_like(x),0*x,-.62*ss(118,84,z)],1); w=lambda a,m,d:mix(a,np.broadcast_to(np.array(d,float),a.shape),m); f=w(f,ss(104,84,z)*(np.abs(y)>14)*(x>-96)*(x<92),(-.22,0,-1)); f=w(f,ss(66,46,z)*(x<92),(-.10,0,-1)); f=w(f,ss(-86,-94,x),(-.2,0,-1)); f=w(f,ss(60,78,x)*(x<92)*(z<112),(-.15,0,-1)); return nz(w(f,ss(90,100,x),(-.7,0,.7)))
def armour(P,n):
    x,y,z=P.T; return ss(.12,.42,n[:,2])*ss(86,102,z)*ss(68,56,x)*ss(-92,-82,x)
def size(P,n): x,y,z=P.T; return np.interp(x,[-90,-60,-20,20,50,68],[17,26,32,34,30,20])*(.80+.20*ss(100,130,z))
srf=Surface(body); p,n,f,L=srf.spread(armour,size,flow,26000,.36,.56); print('INFO plates',len(p)); plates=Part(); nu,nv=6,5; u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); FT=grid(nu,nv); FB=[q[::-1] for q in FT]
for i in np.argsort(p[:,0]):
    # slabs of slate: broad, blunt, broken at the rim
    l=L[i]*rng.uniform(.92,1.18); w=l*rng.uniform(.40,.50); t=nz(f[i]+.20*rng.normal(0,1,3)); t=nz(t-(t@n[i])*n[i]); sd=np.cross(n[i],t); back=ss(112,140,p[i,2]); up=rng.uniform(.12,.22)+.10*back; q=p[i]-n[i]*(.03*l+.6)-t*l*.12; U,Vv=np.meshgrid(u,v,indexing='ij'); wide=np.interp(u,[0,.2,.7,.92,1],[.62,.95,1,.80,.48]); W=wide[:,None]*w; ends=1+np.array([0,0,0,0,.4,1])[:,None]*rng.uniform(-.16,.06,nv)[None]
    h=l*(up*U+.05*U*(1-U))+w*.10*(1-Vv**2)+rng.normal(0,.010*l,(nu,nv))*(U>.2); V=q+t*(U*l*ends)[...,None]+sd*(W*Vv*(1+rng.uniform(-.06,.06,(nu,1))))[...,None]+n[i]*h[...,None]; thick=(l*.055*(1-.35*U)*(1-.45*np.abs(Vv)**4)+.25)[...,None]; k=rng.integers(4)*.25; snow=np.clip(rng.normal(.20+.65*back,.22),0,1); age=rng.uniform(.78,1.14); col=np.array([1,1,1+.10*rng.random()])*age; UV=np.stack([k+.012+.226*(Vv*.5+.5),1-U],-1); lift=np.stack([U*l/40.,0*U+snow],-1)
    plates.add(V,FT,UV,col,lift.reshape(-1,2),at=tuple(p[i])); low=np.stack([U*l/40.,0*U],-1); D_=V-n[i]*thick; plates.add(D_,FB,UV,col*.45,low.reshape(-1,2),at=tuple(p[i]))
    rim=[(a,0) for a in range(nu)]+[(nu-1,b) for b in range(1,nv)]+[(a,nv-1) for a in range(nu-2,-1,-1)]; A=np.array([V[r] for r in rim]); B=np.array([D_[r] for r in rim]); m=len(rim); UU=np.array([UV[r] for r in rim]); LL=np.array([low[r] for r in rim]); R=[(j,j+1,m+j+1,m+j) for j in range(m-1)]; o=np.cross(A[1]-A[0],B[0]-A[0])@(-sd); R=R if o>0 else [r[::-1] for r in R]; plates.add(np.concatenate([A,B]),R,np.concatenate([UU,UU]),col*.85,np.concatenate([LL,LL]),at=tuple(p[i]))
plate=plates.make('Platten','U_Platte')
# ---------------------------------------------------------------- crystals along the spine
kris=Part(); tree=KDTree(len(srf.P)); [tree.insert(q,i) for i,q in enumerate(srf.P)]; tree.balance(); up=lambda x,y:srf.P[tree.find((x,y,165))[1]]
for x,y,L_,r,m in((46,0,30,5.2,6),(30,-4,25,4.6,6),(57,4,20,3.8,5),(14,3,27,4.8,6),(-3,-3,20,3.8,5),(-20,2,17,3.3,5),(-37,-1,13,2.7,4),(-54,1,10,2.2,4),(-70,0,8,1.8,3),(34,15,15,3.0,4),(38,-16,16,3.1,4),(10,17,13,2.7,4),(12,-17,12,2.6,4),(-18,16,10,2.2,3),(-22,-16,10,2.2,3)):
    q=up(x,y); cluster(kris,q-[0,0,2.5],(-.40+.12*rng.normal(),y*.030,1),L_*1.35,r*1.3,m,tuple(q),rng,.6)
# ---------------------------------------------------------------- horns: boss over the brow, sweeping down beside the cheeks and up again
horn=Part()
for s,n_ in sides():
    M=np.array([1,s,1.]); N_=90; P=curve(np.array([(95,-1,117),(95.5,9,119),(95.5,20,113.5),(98,29,99),(102,34.5,83),(110,38,74),(120,40,78),(126,40.5,90)])*M,N_); q=np.linspace(0,1,N_); r=np.interp(q,[0,.10,.25,.5,.75,.97,1],[7.5,8.6,7.6,5.8,3.7,.5,.12]); T=nz(np.gradient(P,axis=0)); b1=nz(np.cross(T,[1.,0,0.1])); b2=np.cross(T,b1); a=np.linspace(0,2*np.pi,15); flat=np.interp(q,[0,.22,.5],[.62,.75,1.]); ru=1+.035*np.sin(q*170)*(q<.55)
    V=P[:,None]+(r*ru)[:,None,None]*(np.cos(a)[None,:,None]*b1[:,None]*flat[:,None,None]+np.sin(a)[None,:,None]*b2[:,None]*np.interp(q,[0,.25,.5],[1.35,1.15,1.])[:,None,None]); G_=grid(N_,15); ok=np.dot(np.cross(V[41,0]-V[40,0],V[40,1]-V[40,0]),V[40,0]-P[40])>0; U=np.stack(np.broadcast_arrays(np.linspace(0,1,15)[None],q[:,None]),-1); horn.add(V,G_ if ok else [g[::-1] for g in G_],U,mix(const((1,1,1),V.reshape(-1,3)),rgb(214,190,255),np.repeat(ss(.70,.95,q),15)),at='head')
horns=horn.make('Horn','U_Horn')
for s in(1,-1):
    for c,d,l_ in(((95,s*13,121),(.1,s*.3,1),7),((96,s*20,116.5),(.35,s*.6,1),6),((95,s*4,122.5),(0,0,1),9)): cluster(kris,c,d,l_,1.5,4,'head',rng,.6)
crys=kris.make('Kristall','U_Kristall')
eye=Part(); [ball(eye,(105.6,s*15.9,96.4),(.50,s*.86,.06),3.7,at='head') for s in(1,-1)]; eyes=eye.make('Augen','U_Auge')
er=Part(); [ear(er,(81,s*18.5,97),(-.50,s*.80,-.20),(.75,s*.5,.2),19,5.5,f'ear_{n_}',s,3) for s,n_ in sides()]; ears=er.make('Ohren','U_Ohr')
# ---------------------------------------------------------------- hair
def haircol(P):
    x,y,z=P.T; k=lattice(P*.10,4); c=mix(const(rgb(72,58,70),P),rgb(120,98,108),k); c=mix(c,rgb(150,134,152),ss(100,116,z)*.55*(x<70)); c=mix(c,rgb(122,96,92),ss(70,90,x)*ss(100,70,z)*.45); c=mix(c,rgb(196,188,204),ss(40,24,z)*.75); return mix(c,rgb(188,176,196),ss(-64,-86,x)*ss(76,100,z)*.45)
hair=Part(); x,y,z=srf.mid.T; a=np.abs(y); nn=srf.mn; far=np.linalg.norm(np.stack([x,a,z],1)-[106.5,17.2,96],axis=1); bare=1-armour(srf.mid,nn); t0=(x<92)*(x>-94)*(z>52)+1e-7
skirt=(a>16)*ss(112,96,z)*(z>54)*(x<90)*(x>-92)*(nn[:,2]<.5)
def drape(w,count,length,width,out_,seg=6):
    """long hair of the skirt: falls straight down, a little off the flank, ends above the hooves"""
    pos,nrm,_=srf.sample(w,count)
    for i in range(count):
        L_=min(length*rng.uniform(.7,1.2),pos[i,2]-rng.uniform(15,24)); t=np.linspace(0,1,seg); o=nz(nrm[i]*[.5,1,0]+[0,1e-6,0]); P=pos[i]-nrm[i]*.4+o*(out_*L_*(np.minimum(t*2.2,1)*.9-.35*t**2))[:,None]+np.array([-.10,0,-1])*(L_*t)[:,None]+np.array([1,0,0])*(rng.normal(0,.05)*L_*t**2)[:,None]; c=mix(haircol(P),haircol(P)*1.55,t); lock(hair,P,width*rng.uniform(.75,1.3),[tuple(pos[i])]*seg,np.repeat(np.clip(c*rng.uniform(.8,1.2),0,1),2,0),nz(np.cross(o,[0,0,1.])+rng.normal(0,.18,3)),rng)
drape(skirt+1e-9,1500,44,8.5,.13); drape(skirt*(z<78)+1e-9,700,36,8.,.10); drape(ss(66,80,x)*(x<112)*(z<92)*(z>54)*(nn[:,2]<.3)*(far>10)+1e-9,520,30,6.5,.10); drape(ss(50,66,x)*(a<26)*(z<80)*(z>52)*(x<92)+1e-9,380,34,7.5,.08); drape(ss(-74,-88,x)*(z>58)+1e-9,320,38,7.5,.12)
fur(hair,srf,bare*(z>84)*(x<90)*(x>-92)+t0*1e-3,1800,21,6.2,.26,.9,1,flow,haircol); fur(hair,srf,ss(52,64,x)*(x<92)*(z>98)+1e-9,850,19,5.4,.42,.7,1,flow,haircol)
fur(hair,srf,(x>90)*(x<131)*(far>5.6)*(z>58)+1e-9,1300,5.2,2.8,.24,.1,0,flow,haircol); fur(hair,srf,(z<54)*(z>14)+1e-9,900,8,3.4,.20,.6,0,flow,haircol)
for i in range(130): # tail tuft
    B=np.array([J[f'tail_{k}'] for k in range(1,6)]+[(-106.5,0,48)],float); t=np.linspace(rng.uniform(0,.5),rng.uniform(.75,1.),6); C=curve(B,31); P=np.stack([np.interp(t,np.linspace(0,1,31),C[:,k]) for k in range(3)],1)+rng.normal(0,2.1,3)+[-1,0,0]; tag=[]
    for w_ in t: q=np.clip(w_*5-.5,0,3.999); j=int(q); tag.append((f'tail_{j+1}',f'tail_{j+2}',round(float(1-(q-j)),2)))
    lock(hair,P,rng.uniform(3.5,6),tag,np.clip(haircol(P[:1])[0]*rng.uniform(.8,1.15),0,1),(rng.normal(),1,0),rng)
hairs=hair.make('Haar','U_Haar',True)
# ---------------------------------------------------------------- textures
def hide(P):
    x,y,z=P.T; a=np.abs(y); c=haircol(P)*.75; c=mix(c,rgb(86,72,82),ss(88,104,x)*.7); c=mix(c,rgb(204,194,206),ss(118,130,x)*.75); c=mix(c,rgb(46,36,44),ss(131,137,x+.4*(z-66))*ss(60,64,z)*.9); e=np.sqrt(((x-106.5)/6.4)**2+((z-96)/4.8)**2); return mix(c,rgb(26,20,28),(a>9)*(x>95)*ss(.95,.7,e))
body_paint(body,tx,'Bueffel',2048,furred(hide,flow,.7,lambda P:ss(132,137,P[:,0]+.4*(P[:,2]-66))*.8),1.8)
def slate(N):
    u,v,_=noise_uv(N,1,1,1); k=np.floor(u*4); q=np.clip((u*4%1-.048)/.904,0,1)*2-1; w=1-v; P=np.stack([u*46,v*15,k*7],-1).reshape(-1,3); La=lambda m,s:lattice(P*m,s).reshape(N,N); n1,n2,n3=La(.35,1),La(1.3,2),La(5,3); layer=La(np.array([.5,3.2,1.]),6); fine=La(np.array([2.,11.,1.]),7); m=np.abs(q); step=np.floor(layer*6)/6.; rim=np.maximum(ss(.90,.98,m+.06*(n2-.5)),ss(.93,.99,w+.03*(n2-.5))); c=np.zeros((N,N,3)); base=[rgb(78,80,100),rgb(92,92,112),rgb(66,70,90),rgb(88,82,108)]
    for j in range(4): c[k==j]=base[j]
    c=c*(.60+.55*step+.22*fine)[...,None]; c=mix(c,rgb(40,40,56),ss(.6,.2,n1)*.5); lichen=ss(.66,.80,n2)*ss(.5,.7,n1); c=mix(c,rgb(172,166,150),lichen*.55); vein=np.exp(-(np.abs(La(.9,9)-.5)/.022)**2)*ss(.4,.6,n1); c=mix(c,rgb(150,104,232),vein*.8); c=mix(c,rgb(176,172,196),rim*.6); c=c*(1-.55*ss(.22,0,w))[...,None]
    H=.9*step+.35*fine+.25*n2-.3*vein+.3*rim; save(tx,'T_BueffelPlatte_C',c); save(tx,'T_BueffelPlatte_N',bump(H,3.)); save(tx,'T_BueffelPlatte_ORM',np.stack([1-.4*ss(.3,0,w),np.clip(.74-.12*rim+.12*n2,0,1),vein],2))
slate(2048); hair_sheet(tx,'T_BueffelHaar_M'); horn_sheet(tx,'T_BueffelHorn',rgb(156,144,148),rgb(118,100,104),rgb(54,42,60)); crystal_sheet(tx,'T_BueffelKristall_M'); eye_sheet(tx,'T_BueffelAuge_C',rgb(120,60,190),rgb(210,160,255),(.40,.22)); ear_sheet(tx,'T_BueffelOhr_C',rgb(120,86,102),rgb(96,80,96),rgb(70,58,74))
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg={}; rad={}
for a_,b_,r_ in(('hips','spine',34),('spine','chest',38),('chest','neck',36),('neck','head',26),('tail_1','tail_2',6),('tail_2','tail_3',4),('tail_3','tail_4',3),('tail_4','tail_5',3)): seg[a_]=(J[a_],J[b_]); rad[a_]=r_
seg['head']=(J['head'],(134,0,68)); rad['head']=16; seg['jaw']=(np.add(J['jaw'],[6,0,-6]),(126,0,57)); rad['jaw']=5; seg['tail_5']=(J['tail_5'],(-106,0,50)); rad['tail_5']=3
for s,n in sides():
    for a_,b_,r_ in(('scapula','fore',15),('fore','elbow',16),('elbow','wrist',10),('wrist','toe',9),('femur','tibia',20),('tibia','hock',10),('hock','heel',8)): seg[f'{a_}_{n}']=(J[f'{a_}_{n}'],J[f'{b_}_{n}']); rad[f'{a_}_{n}']=r_
    seg['toe_'+n]=(J['toe_'+n],(72,s*33,5)); seg['heel_'+n]=(J['heel_'+n],(-50,s*33,5)); rad['toe_'+n]=rad['heel_'+n]=8
names,W=skin(srf.P,seg,rad,lambda P:np.interp(P[:,2],[10,40,90],[1.6,3.,6.5])); W=relax(body,W,16); bind(rig,body,names,W)
hp=Surface(hoof).P; bind(rig,hoof,['toe_l','toe_r','heel_l','heel_r'],np.stack([(hp[:,0]>0)&(hp[:,1]>0),(hp[:,0]>0)&(hp[:,1]<0),(hp[:,0]<0)&(hp[:,1]>0),(hp[:,0]<0)&(hp[:,1]<0)],1).astype(float))
for o,q in((plate,plates),(hairs,hair),(horns,horn),(crys,kris),(eyes,eye),(ears,er)): bind_part(rig,o,q,names,W,srf.P)
joints(out,J); preview('Kristallbueffel',tx,dict(U_Haut=('T_Bueffel_C',0,0,.8),U_Huf=(None,0,0,.5),U_Platte=('T_BueffelPlatte_C',0,1,.6),U_Haar=('T_BueffelHaar_M','B',1,.8),U_Horn=('T_BueffelHorn_C',0,1,.4),U_Kristall=('T_BueffelKristall_M',0,1,.15),U_Auge=('T_BueffelAuge_C',0,0,.06),U_Ohr=('T_BueffelOhr_C',0,0,.8)))
material('U_Huf').node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.030,.024,.034,1); nodes_crystal('U_Kristall',tx,None)
slots('Kristallbueffel',{'skeleton':'Keiler (32 bones)','U_Haut':dict(kind='opaque',C='T_Bueffel_C',N='T_Bueffel_N',ORM='T_Bueffel_ORM'),'U_Huf':dict(kind='opaque',colour=[.030,.024,.034],roughness=.45),'U_Platte':dict(kind='opaque, role of K_Platte (Spreizen, Zorn)',C='T_BueffelPlatte_C',N='T_BueffelPlatte_N',ORM='T_BueffelPlatte_ORM',ormnote='B is NOT metal but the amethyst veins, let them glow with Zorn',vertex='tint, multiply',uv2='x distance from the plate root in units of 40 cm (positive on every side of the slab, unlike the Keiler where the lower side is negative), y snow amount: blend to snow where the normal looks up'),'U_Haar':dict(kind='hair card, masked, two sided',M='T_BueffelHaar_M',channels='R strand shade, G root to tip, B mask',vertex='Farbe=hair colour'),'U_Horn':dict(kind='opaque',C='T_BueffelHorn_C',N='T_BueffelHorn_N',roughness=.4,vertex='tint, multiply'),'U_Kristall':dict(kind='crystal, opaque, let it glow with Zorn',M='T_BueffelKristall_M',channels='R inner structure, G crack lines, B fine noise',vertex='Farbe=crystal colour',uv2='x 0 at the root to 1 at the tip',emissive=[.42,.16,.95],roughness=.12),'U_Auge':dict(kind='eye, opaque, role of K_Auge (Zorn)',C='T_BueffelAuge_C',roughness=.05),'U_Ohr':dict(kind='opaque, thin',C='T_BueffelOhr_C',uv='left half inside, right half back')})
turns=dict(chest=(-4,0,0),neck=(-22,0,0),head=(-16,14,0),jaw=(-8,0,0),fore_l=(26,0,0),elbow_l=(-52,0,0),wrist_l=(20,0,0),fore_r=(-22,0,0),elbow_r=(-6,0,0),femur_l=(-24,0,0),tibia_l=(10,0,0),femur_r=(20,0,0),tibia_r=(-34,0,0),hock_r=(30,0,0),tail_1=(-24,0,0))
shots('Kristallbueffel',dict(Seite=((30,-640,140),(8,0,84),46),Vorn=((470,-260,150),(40,0,84),50),Kopf=((330,-190,130),(96,0,90),66)),rig,turns,((260,-560,150),(10,0,80),44))
export(rig,'Kristallbueffel',out,body); print('INFO fertig')
