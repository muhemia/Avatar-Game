"""Pfeifmurmel: chubby marmot with a feather crest. It can sit upright and whistle.
blender -b --factory-startup -P Tools/Berge/Tiere/Pfeifmurmel.py -> Art/Berge/Tiere/Pfeifmurmel"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Bergkern import *
out,tx=folder('Pfeifmurmel'); rng=np.random.default_rng(6)
J=dict(root=(0,0,0),hips=(-13,0,10),spine=(-4,0,11.5),chest=(6,0,12),neck_1=(13,0,14),head=(17.5,0,17),jaw=(20,0,14.6),tail_1=(-21,0,8.5),tail_2=(-28,0,7.2)); END=(-36,0,7.5)
par=dict(hips='root',spine='hips',chest='spine',neck_1='chest',head='neck_1',jaw='head',tail_1='hips',tail_2='tail_1')
for s,n in sides():
    J.update({'ear_'+n:(16,s*4.6,20.6),'fore_'+n:(9,s*5.2,9),'knee_'+n:(9.5,s*5.8,4.4),'cannon_'+n:(11.5,s*5.8,1.6),'femur_'+n:(-13,s*5.6,9),'tibia_'+n:(-8,s*7.2,5.6),'hock_'+n:(-14,s*7,2.2)}); par.update({f'ear_{n}':'head',f'fore_{n}':'chest',f'knee_{n}':f'fore_{n}',f'cannon_{n}':f'knee_{n}',f'femur_{n}':'hips',f'tibia_{n}':f'femur_{n}',f'hock_{n}':f'tibia_{n}'})
clear()
F=Field((-42,-14,0),(32,14,28),.2)
F.ball((-10,0,10.5),(13,9.6,9),k=1); F.ball((3,0,11),(12,8.2,8),5); F.ball((13,0,14),(7.5,6.4,6.6),4); F.ball((18.4,0,17),(6.6,5.5,5.2),3); F.limb([(21,0,16.2,3.9),(25,0,15.0,2.9)],2.5); F.ball((22,0,13.8),(3.6,2.9,2.1),2); F.limb([(-19,0,9,4),(-28,0,7.2,2.8),(-35,0,7.4,1.8)],4); F.ball((27.6,0,15.9),(.9,1.2,.8),.7)
def side(s):
    F.ball((20.5,s*3.4,14.8),(3.6,2.4,2.6),2); F.ball((21.8,s*3.7,17.7),(1.35,1.1,1.15),.5,cut=True,yaw=s*35); F.limb([(27.4,0,14.0,.16),(25,s*1.9,13.4,.18),(22.5,s*3,13.6,.12)],.4,cut=True); F.ball((28.3,s*.6,15.8),(.5,.3,.3),.25,cut=True)
    F.limb([(9,s*5,9,3.6),(9.5,s*5.8,4.6,2.1),(10.6,s*5.8,2,1.6)],3); F.ball((12.2,s*5.8,1.4),(2.6,1.7,1.2),1.2); F.ball((-12,s*6.4,7),(6.6,3.8,6),4); F.limb([(-9,s*7.2,5,2.9),(-13.6,s*7,2.4,1.8)],2.5); F.limb([(-14,s*7,1.7,1.5),(-8,s*7.2,1.4,1.7)],1.5,.95)
    for x in(13.8,-6.6):
        for k in(-1.5,-.5,.5,1.5): F.ball((x+1.-abs(k)*.4,s*(5.8 if x>0 else 7.2)+k*.85,1.),(1.3,.5,.8),.4)
for s in(1,-1): side(s)
F.D=np.maximum(F.D,(.25-F.ax[2])[None,None,:]); body=F.object('Koerper','M_Fell',8000)
def flow(P):
    x,y,z=np.asarray(P,float).T; f=np.stack([-np.ones_like(x),.15*np.sign(y),-.35*np.ones_like(x)],1); w=lambda f,m,d:mix(f,np.broadcast_to(np.array(d,float),f.shape),m); f=w(f,ss(7,4,z)*(x>-18),(-.3,0,-1)); return nz(w(f,ss(15,19,x),(-1,0,.35)))
def coat(P):
    P=np.asarray(P,float); x,y,z=P.T; a=np.abs(y); n1=lattice(P*.35,3); n2=lattice(P*1.4,5); c=mix(const(rgb(142,130,152),P),rgb(196,186,204),ss(.3,.8,n1)); c=mix(c,rgb(92,80,112),ss(13,18,z)*(x<13)*.65); c=mix(c,rgb(232,206,172),np.maximum(ss(7.5,4.5,z)*(x>-17)*(x<14),ss(8,14,x)*ss(13.5,10.5,z))*.85); c=mix(c,rgb(74,62,88),ss(-20,-30,x)*.8); c=mix(c,rgb(62,52,74),ss(3.,1.6,z)*.75)
    hd=ss(14,17,x)*(z>12); c=mix(c,rgb(70,58,86),hd*ss(17.6,19.6,z)*.85); c=mix(c,rgb(236,226,234),hd*ss(22.5,25,x)*.85); c=mix(c,rgb(226,184,136),hd*(a>2.8)*ss(17.2,15.2,z)*ss(24,21,x)*.7); e=np.sqrt(((x-21.9)/1.7)**2+((z-17.7)/1.45)**2); c=mix(c,rgb(238,230,240),(a>2.2)*hd*ss(1.6,1.1,e)*.7); c=mix(c,rgb(26,20,32),(a>2.2)*hd*ss(.95,.78,e)); return mix(c,rgb(44,34,46),ss(27.7,28.1,x)*(z>15.1))
srf=Surface(body); x,y,z=srf.mid.T; a=np.abs(y); nn=srf.mn; hair=Part(); lit=lambda P:np.clip(coat(P)*1.1,0,1); eyed=np.linalg.norm(np.stack([x,a,z],1)-[21.9,3.6,17.7],axis=1)
fur(hair,srf,(x<17)*(z>3.5)*(x>-22)+1e-9,1250,4.0,2.0,.30,.35,0,flow,lit,base=.1); fur(hair,srf,(x<14)*(z>2.5)*(z<8)*(x>-20)*(nn[:,2]<.2)+1e-9,220,4.6,1.7,.20,.8,1,flow,lit,base=.1); fur(hair,srf,(x>=15)*(x<26)*ss(1.7,2.6,eyed)*(z>12)+1e-9,420,1.7,.95,.24,.1,0,flow,lit,base=.06); fur(hair,srf,ss(-19,-23,x)+1e-9,260,6.5,1.9,.34,.1,1,flow,lit,base=.1)
for s in(1,-1):
    for i in range(6): p0=np.array([25.8,s*2.4,14.8+rng.uniform(-.4,.4)]); d=nz(np.array([rng.uniform(-.2,.4),s,rng.uniform(-.3,.3)])); lock(hair,[p0-d*.3,p0+d*2.4,p0+d*4.6],.16,['head']*3,rgb(240,236,244),(0,0,1),rng)
hairs=hair.make('Haar','M_Haar',True)
fe=Part() # crest from the brow to the nape
for i in range(26):
    t=i/25.; root=np.array([19.6-9.*t,rng.normal(0,.5)+(.5 if i%2 else -.5),21.0-.8*t-1.4*t*t]); an=math.radians(30-10*t+rng.uniform(-6,8)); d=nz(np.array([-math.cos(an),(.14 if i%2 else -.14)+rng.normal(0,.05),math.sin(an)])); L=(2.6+2.4*math.sin(math.pi*min(1,.25+t*.75)))*rng.uniform(.85,1.15); side_=np.array([0,1. if i%2 else -1.,.0]); feather(fe,root,d,nz(np.cross(side_,d)),side_,L,L*.30,0,'head' if t<.65 else 'neck_1',np.array([.86,.84,.80])*rng.uniform(.8,1.1),nu=6,camber=.12,bend=-.03,tip=.45)
fed=fe.make('Federn','M_Feder',True)
er=Part(); [ear(er,(15.8,s*4.2,20.0),(-.25,s*.55,.75),(.85,s*.4,0),3.4,1.7,f'ear_{n}',s,nu=8,nv=5) for s,n in sides()]; ears=er.make('Ohren','M_Ohr')
horn=Part()
for s,n in sides():
    for x0,b,w_ in((14.6,'cannon_'+n,5.8),(-5.6,'hock_'+n,7.2)):
        for k in(-1.5,-.5,.5,1.5): e=np.array([x0+.7-abs(k)*.4,s*w_+k*.85,.95]); tube(horn,curve([e-[.3,0,0],e+[.7,0,.05],e+[1.3,0,-.55]],5),.26*(1-np.linspace(0,1,5)**1.6)+.03,6,b,rgb(60,50,72))
    v=np.array([[0,0,.5],[.8,0,.5],[.7,0,-.8],[.1,0,-.8]])*[1,s,1]; b0=np.array([27.0,s*.08,14.2]); V=np.concatenate([np.stack([b0[0]+v[:,1],b0[1]+s*v[:,0],b0[2]+v[:,2]],1)+[d_,0,0] for d_ in(0,.35)]); fc=[(4,5,6,7),(3,2,1,0),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; fc=[f if s>0 else f[::-1] for f in fc]; horn.add(V,fc,np.zeros((8,2)),rgb(244,232,204),at='head')
horns=horn.make('Krallen','M_Horn'); eye=Part(); [ball(eye,(21.6,s*3.35,17.7),(.66,s*.75,.10),1.22,at='head',rows=9,cols=15) for s in(1,-1)]; eyes=eye.make('Augen','M_Auge')
body_paint(body,tx,'Murmel',1024,furred(coat,flow,3.2,lambda P:ss(27.7,28.1,P[:,0])*(P[:,2]>15.1)),1.3); hair_sheet(tx,'T_MurmelHaar_M'); eye_sheet(tx,'T_MurmelAuge_C',rgb(70,40,60),rgb(130,80,120),(.42,.42),.80,256); ear_sheet(tx,'T_MurmelOhr_C',rgb(190,150,164),rgb(190,176,196),rgb(92,80,108),256)
def plumes(N=512):
    u,v,_=noise_uv(N,1,1,1); col=np.floor(u*4).astype(int); q=np.clip((u*4%1-.5)/.46,-1,1); w=np.clip((.98-v)/.96,0,1); m=np.abs(q); barb=lattice(np.stack([w*110-m*36,q*2.4+col*9,0*q],-1).reshape(-1,3),5).reshape(N,N); sh=np.exp(-(q/(.07*(1.15-w)))**2); base=mix(np.broadcast_to(rgb(84,72,124),(N,N,3)),rgb(140,116,190),w); a_=mix(base,rgb(250,214,140),ss(.74,.88,w+.06*(barb-.5))); b_=mix(np.broadcast_to(rgb(236,230,246),(N,N,3)),rgb(120,84,204),ss(.55,.80,w)); c=np.where((col%2==0)[...,None],a_,b_)*(.76+.38*barb)[...,None]; c=mix(c,rgb(236,226,246),sh*.5); A=np.maximum(1-ss(-.03,.03,m-(.90-.12*barb)),sh>.4); save(tx,'T_MurmelFeder_C',np.concatenate([np.clip(c,0,1),A[...,None]],2))
plumes()
rig=skeleton(J,par); seg={}; rad={}
for a_,b_,r_ in(('hips','spine',9),('spine','chest',8.5),('chest','neck_1',7.5),('neck_1','head',5.8),('tail_1','tail_2',3.2)): seg[a_]=(J[a_],J[b_]); rad[a_]=r_
seg['head']=((18.5,0,17.2),(25,0,15.6)); rad['head']=5; seg['jaw']=((20.5,0,13.4),(25,0,13.0)); rad['jaw']=.8; seg['tail_2']=(J['tail_2'],END); rad['tail_2']=2.4
for s,n in sides():
    for a_,b_,r_ in(('fore','knee',2.6),('knee','cannon',1.8),('femur','tibia',4),('tibia','hock',2.4)): seg[f'{a_}_{n}']=(J[f'{a_}_{n}'],J[f'{b_}_{n}']); rad[f'{a_}_{n}']=r_
    seg['cannon_'+n]=((11.6,s*5.8,1.4),(15,s*5.8,1.)); seg['hock_'+n]=((-14,s*7,1.6),(-5.5,s*7.2,1.2)); rad['cannon_'+n]=rad['hock_'+n]=1.7
names,W=skin(srf.P,seg,rad,lambda P:np.interp(P[:,2],[1,6,12],[.45,.9,1.9]),side=2.); W=relax(body,W,10); bind(rig,body,names,W)
for o,q in((hairs,hair),(fed,fe),(ears,er),(horns,horn),(eyes,eye)): bind_part(rig,o,q,names,W,srf.P)
joints(out,J); preview('Pfeifmurmel',tx,dict(M_Fell=('T_Murmel_C',0,0,.8),M_Haar=('T_MurmelHaar_M','B',1,.8),M_Feder=('T_MurmelFeder_C','A',1,.6),M_Ohr=('T_MurmelOhr_C',0,0,.8),M_Horn=(None,0,1,.35),M_Auge=('T_MurmelAuge_C',0,0,.05))); material('M_Feder').use_backface_culling=True
SIT=dict(hips=(62,0,0),spine=(6,0,0),chest=(4,0,0),neck_1=(-22,0,0),head=(-44,0,0)); FEET={}
for s,n in sides(): FEET.update({'femur_'+n:(-40,0,0),'tibia_'+n:(-22,0,0),'hock_'+n:(0,0,0),'fore_'+n:(-30,0,0),'knee_'+n:(40,0,0),'cannon_'+n:(-50,0,0)})
SIT.update(FEET); SIT['tail_1']=(-56,0,0); SIT['tail_2']=(6,0,0)
slots('Pfeifmurmel',{'skeleton':'own, see Joints.json','M_Fell':dict(kind='opaque',C='T_Murmel_C',N='T_Murmel_N',ORM='T_Murmel_ORM'),'M_Haar':dict(kind='hair card, masked, two sided',M='T_MurmelHaar_M',channels='R strand shade, G root to tip, B mask',vertex='Farbe=hair colour'),'M_Feder':dict(kind='masked, both sides are modelled, one sided',C='T_MurmelFeder_C',channels='C.A mask',roughness=.6,vertex='tint, multiply'),'M_Ohr':dict(kind='opaque, thin',C='T_MurmelOhr_C',uv='left half inside, right half back'),'M_Horn':dict(kind='opaque (claws, teeth)',vertex='Farbe=colour',roughness=.35),'M_Auge':dict(kind='eye, opaque',C='T_MurmelAuge_C',roughness=.05),'sit_pose_degrees':dict(note='pitch nose up about the joint, added to the parent, hips lifted by 1 cm',**{k:v[0] for k,v in SIT.items()})})
shots('Pfeifmurmel',dict(Seite=((-4,-150,26),(-4,0,11),52),Vorn=((96,-66,38),(2,0,11),52),Kopf=((62,-38,26),(17,0,17),66)),rig,SIT,((100,-120,36),(-10,0,19),46),dict(hips=(0,0,1)))
export(rig,'Pfeifmurmel',out,body); print('INFO fertig')
