"""Panzerkeiler after the concept picture "Vier wilde Hybriden im Nebelwald-3": leaf plates with golden rims, moss, rust-red beard, tusks, clawed paws.
blender -b --factory-startup -P Tools/Tiere/Keiler.py [-- bilder=<folder>] [schnell] -> Art/Keiler/Keiler.blend, SK_Keiler.fbx, Textures
Joints match the hit volumes of GroveBow.cpp and GroveWild.cpp (Tusker, legs at x 59, y 32)."""
import sys, json; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Kern import *
out=ROOT/'Art/Keiler'; tx=out/'Textures'; tx.mkdir(parents=True,exist_ok=True); fast='schnell' in sys.argv; shots=next((a[7:] for a in sys.argv if a.startswith('bilder=')),None)
J=dict(root=(0,0,0),hips=(-56,0,94),spine=(-14,0,100),chest=(34,0,100),neck=(72,0,97),head=(90,0,94),jaw=(98,0,76),tail_1=(-94,0,97),tail_2=(-113,0,92),tail_3=(-132,0,85),tail_4=(-151,0,79),tail_5=(-169,0,75))
par=dict(hips='root',spine='hips',chest='spine',neck='chest',head='neck',jaw='head',tail_1='hips',tail_2='tail_1',tail_3='tail_2',tail_4='tail_3',tail_5='tail_4')
for s,n in((1,'l'),(-1,'r')):
    J.update({'ear_'+n:(84,s*17,113),'scapula_'+n:(50,s*20,112),'fore_'+n:(55,s*27,92),'elbow_'+n:(45,s*31,62),'wrist_'+n:(58,s*32,27),'toe_'+n:(62,s*33,11),'femur_'+n:(-58,s*22,92),'tibia_'+n:(-43,s*31,62),'hock_'+n:(-68,s*32,34),'heel_'+n:(-60,s*33,11)})
    par.update({'ear_'+n:'head','scapula_'+n:'chest','fore_'+n:'scapula_'+n,'elbow_'+n:'fore_'+n,'wrist_'+n:'elbow_'+n,'toe_'+n:'wrist_'+n,'femur_'+n:'hips','tibia_'+n:'femur_'+n,'hock_'+n:'tibia_'+n,'heel_'+n:'hock_'+n})
clear()
# ---------------------------------------------------------------- body
F=Field((-196,-56,1),(162,56,160),.62)
F.ball((30,0,94),(44,39,44),k=1); F.ball((-10,0,92),(50,40.5,42),14); F.ball((-52,0,91),(42,37,41),14); F.ball((36,0,118),(36,27,23),14)
F.limb([(74,0,114,16),(38,0,126,17),(-10,0,121,16),(-54,0,113,16),(-88,0,100,13)],12); F.limb([(56,0,98,36),(78,0,95,31),(92,0,92,25)],12)
F.limb([(-86,0,99,15),(-113,0,92,10.5),(-132,0,85,8),(-151,0,79,6),(-170,0,75,3.6)],8)
F.ball((92,0,93),(25,25,25),9); F.limb([(94,0,98,20),(112,0,88,16),(130,0,78,13),(145,0,71.5,11)],8); F.limb([(94,0,76,15),(116,0,65,9.5),(136,0,60,6.6)],7); F.ball((147.5,0,71),(4.6,12.8,11.2),2.5,rot=-10); F.ball((86,0,110),(16,18,11),8)
def side(s):
    F.ball((100,s*17,82),(17,10.5,16),8); F.ball((124,s*11.5,68.5),(11,7.5,7.5),6); F.ball((107,s*14.5,101.5),(10,5.2,4.2),4,rot=-26,yaw=-s*12); F.ball((111,s*18.2,94.6),(5.0,4.2,2.9),1.4,cut=True,rot=-20); F.limb([(116,s*15,91,1.),(126,s*11.5,86,.6)],2.4,cut=True)
    F.ball((150.5,s*5.2,72.5),(3.4,2.5,3.4),1.8,cut=True); F.limb([(149,s*3,62.2,.6),(136,s*8.5,64.6,.8),(121,s*13.5,70,.7),(110,s*16,71,.4)],1.6,cut=True); F.limb([(140,s*9.8,79,.7),(130,s*12.2,79,.5)],2.2,cut=True); F.limb([(143,s*10,73,.6),(135,s*12.4,72.5,.4)],2.2,cut=True)
    F.ball((50,s*24,96),(24,17,30),10,rot=12); F.limb([(55,s*27,90,20),(45,s*31,62,14.5),(52,s*31.6,44,11.5),(58,s*32,27,9.6),(60,s*33,14,10.5)],7); F.ball((64,s*33,8.6),(14,11.5,7.4),5); F.ball((41,s*32,62),(8,8,9),6)
    F.ball((-56,s*22,82),(27,18,32),10,rot=-14); F.limb([(-50,s*28,76,19),(-43,s*31,60,14),(-56,s*32,45,10.5),(-68,s*32,33,8),(-62,s*33,14,9.2)],7); F.ball((-56.5,s*33,8.4),(13.5,11,7.2),5); F.ball((-70,s*32,36),(5,6,6),4)
    for x in(64,-56.5):
        for k in(-1,0,1): F.ball((x+10.5-abs(k)*2,s*33+k*6.6,7),(7,3.6,5),2.4); F.limb([(x+6,s*33+k*6.6+3.3,11,.9),(x+17,s*33+k*6.6+3.5,5,.9)],1.6,cut=True) if k<1 else None
for s in(1,-1): side(s)
F.D=np.maximum(F.D,(1.8-F.ax[2])[None,None,:]); body=F.object('Koerper','K_Haut',36000)
# ---------------------------------------------------------------- where plates, hair and hide are
def flow(P):
    x,y,z=np.asarray(P,float).T; f=np.stack([-np.ones_like(x),0*x,-.62*ss(118,84,z)],1); w=lambda a,m,d:mix(a,np.broadcast_to(np.array(d,float),a.shape),m); f=w(f,ss(66,46,z)*(np.abs(y)>14)*(x>-90),(-.25,0,-1)); f=w(f,ss(-86,-96,x),(-1,0,-.28)); return nz(w(f,ss(90,100,x),(-1,0,.45)))
def eyegap(P): return np.linalg.norm(np.asarray(P)*[1,0,1]+[0,1,0]*np.abs(P[:,1:2])-[111,17,95],axis=1)
def armour(P,n):
    x,y,z=P.T; a=np.abs(y); out_=n[:,1]*np.sign(y); leg=(z<64)&(a>13)&(x>-88); w=ss(-.50,-.18,n[:,2]); w=w*(1-ss(.35,.62,n[:,0])*ss(112,100,z)*(x>40)); w=np.where(leg,(out_>.02)|(np.abs(n[:,0])>.62),w)*(z>19)
    head=x>90; w=np.where(head,ss(.25,.5,n[:,2])*ss(128,120,x)*(z>84),w); cheek=(x>74)&(x<=90)&(z<101); return w*(1-.97*cheek)*(eyegap(P)>8.5)*(np.linalg.norm(P*[1,0,1]+[0,1,0]*a[:,None]-[84,17,113],axis=1)>8)
def size(P,n):
    x,y,z=P.T; a=np.abs(y); L=np.interp(x,[-172,-150,-120,-95,-70,-40,20,60,80,92,120],[9,10,14,19,26,31,33,30,22,14,9]); leg=ss(76,50,z)*(a>13)*(x>-88); return L*(1-leg)+leg*np.interp(z,[18,40,60],[9.5,13,18])
srf=Surface(body); p,n,f,L=srf.spread(armour,size,flow,34000 if not fast else 12000,.36,.55); print('INFO plates',len(p))
plates=Part(); rng=np.random.default_rng(8); nu,nv=7,5; u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); wide=np.sin(np.pi*np.clip(.10+.90*u,0,1)**.86)**.72*(1-.16*u); wide[-1]=.035; FT=grid(nu,nv); FB=[q[::-1] for q in FT]
order=np.argsort(p[:,0])
for i in order:
    l=L[i]*rng.uniform(.92,1.18); w=l*rng.uniform(.36,.44); t=nz(f[i]+.16*rng.normal(0,1,3)); t=nz(t-(t@n[i])*n[i]); sd=np.cross(n[i],t); back=ss(105,135,p[i,2]); up=rng.uniform(.13,.24)+.08*back; q=p[i]-n[i]*(.03*l+.6)-t*l*.12; U,Vv=np.meshgrid(u,v,indexing='ij'); W=wide[:,None]*w
    rag=1+.05*np.sin(U*19+i)*np.abs(Vv); h=l*(up*U+.10*U**2*(1-U)-.02)+w*(.30*(1-Vv**2)*np.sqrt(wide)[:,None]+.10*np.exp(-(Vv/.25)**2)*(1-U)); V=q+t*(U*l)[...,None]+sd*(W*Vv*rag)[...,None]+n[i]*h[...,None]; thick=(l*.030*(1-Vv**4)*(1-.7*U)+.10)[...,None]
    k=rng.integers(4)*.25; moss=np.clip(rng.normal(.25+.5*back*(np.abs(p[i,0])<70),.25),0,1); age=rng.uniform(.80,1.10); col=np.array([1,1,1])*age*np.array([1-.10*rng.random(),1,1-.12*rng.random()]); UV=np.stack([k+.012+.226*(Vv*.5+.5),1-U],-1); lift=np.stack([U*l/40.,0*U+moss],-1)
    plates.add(V,FT,UV,col,lift.reshape(-1,2),at=tuple(p[i])); low=np.stack([-U*l/40.,0*U],-1); plates.add(V-n[i]*thick,FB,UV,col*.42,low.reshape(-1,2),at=tuple(p[i]))
plate=plates.make('Platten','K_Platte')
# ---------------------------------------------------------------- tusks, claws, eyes, ears
horn=Part()
for s in(1,-1):
    M=np.array([1,s,1.]); P=curve(np.array([(119,11,66),(123,20,62),(129,30.5,64),(134.5,37,74),(136,38,87),(132.5,34.5,99)])*M,26); q=np.linspace(0,1,26); tube(horn,P,5.0*(1-q**2.1)+.18+.10*np.sin(q*60)*(1-q),12,'head'); P=curve(np.array([(128,9,71),(131,15.5,71),(135,19.5,77),(136,20,85)])*M,14); q=np.linspace(0,1,14); tube(horn,P,2.9*(1-q**1.8)+.12,9,'head')
    for bone,x in((f'toe_{"l" if s>0 else "r"}',64),(f'heel_{"l" if s>0 else "r"}',-56.5)):
        for k in(-1,0,1): a=x+15-abs(k)*2; y=33+k*6.9; P=curve(np.array([(a-3,y,8.4),(a+3.5,y,7.8),(a+9,y+k*.6,4.4),(a+11.5,y+k*.8,.6)])*M,10); q=np.linspace(0,1,10); tube(horn,P,2.7*(1-q**1.7)+.12,8,bone,(.20,.17,.15))
horns=horn.make('Horn','K_Horn')
eye=Part(); [ball(eye,(108.9,s*14.9,94.8),(.46,s*.88,.06),3.9,at='head') for s in(1,-1)]; eyes=eye.make('Augen','K_Auge')
ear=Part(); eu,ev=np.linspace(0,1,14),np.linspace(-1,1,9)
for s in(1,-1):
    d=nz(np.array([-.36,s*.66,.86])); front=nz(np.array([.72,s*.62,-.10])); sd=nz(np.cross(d,front)); front=np.cross(sd,d); U,Vv=np.meshgrid(eu,ev,indexing='ij'); w=9.4*np.sin(np.pi*np.clip(eu,0,1)**.62*.985+.02)**.8*(1-.15*eu)+2.6*np.exp(-eu*7); W=w[:,None]; b=np.array([84,s*17,112]); c=b+d*(34*U[...,None])+sd*(W*np.sin(Vv*1.2)/np.sin(1.2))[...,None]+front*(W*.9*(1-np.cos(Vv*1.2))-2.4*np.sin(np.pi*U))[...,None]; F_=grid(14,9); G_=[q[::-1] for q in F_]; UV=np.stack([.25+.24*Vv*W/11,U],-1); bone='ear_l' if s>0 else 'ear_r'
    ear.add(c,F_ if s<0 else G_,UV,at=bone); ear.add(c-front*(1.3*(1-Vv**2)*(1-U)+.25)[...,None],G_ if s<0 else F_,UV+[.5,0],at=bone)
ears=ear.make('Ohren','K_Ohr')
# ---------------------------------------------------------------- hair
RUST=rgb(176,78,30); DARK=rgb(58,44,38)
def haircol(P):
    x,y,z=P.T; k=lattice(P*.16,4); beard=ss(56,82,x)*ss(98,80,z+8*(k-.5))*ss(36,50,z); c=mix(np.broadcast_to(DARK,P.shape),RUST,beard*.95); c=mix(c,rgb(214,122,52),beard*ss(.55,.8,k)*.6); return mix(c,rgb(96,78,60),ss(100,118,z)*.6)
hair=Part(); x,y,z=srf.mid.T; a=np.abs(y); nn=srf.mn; far=eyegap(srf.mid); bare=1-armour(srf.mid,nn); n_=lambda k:int(k*(.4 if fast else 1))
jowl=(z>34)*ss(70,82,x)*ss(134,118,x)*ss(92,82,z)*(far>9); chest=ss(48,60,x)*ss(96,84,x)*ss(104,92,z)*ss(40,56,z)*(nn[:,0]>-.2)*bare
fur(hair,srf,jowl*(z<84)*(z>36)+(z>36)*1e-6,n_(1700),27,5.2,.34,1.3,1,flow,haircol); fur(hair,srf,jowl+1e-6,n_(1900),13,3.4,.26,.6,1,flow,haircol); fur(hair,srf,chest+(z>40)*1e-6,n_(1700),25,4.8,.30,1.2,1,flow,haircol)
face=ss(88,96,x)*ss(143,132,x)*(z>70)*(far>5.6)*bare; fur(hair,srf,face+1e-5,n_(1500),4.6,2.4,.24,.1,0,flow,haircol)
leg=(z<66)*(z>15)*(a>13)*(x>-88)*bare; belly=(nn[:,2]<-.2)*(z<70)*(a<30)*(x<60); fur(hair,srf,leg+1e-5,n_(900),8,3,.22,.6,0,flow,haircol); fur(hair,srf,belly+1e-5,n_(900),12,3.6,.18,.6,1,flow,haircol); fur(hair,srf,armour(srf.mid,nn)*(z>70)*(x>-90)+1e-6,n_(420),17,2.6,.55,0,1,flow,lambda P:np.broadcast_to(rgb(70,58,46),P.shape)); fur(hair,srf,ss(-146,-160,x)+1e-7,n_(300),24,3.8,.22,.2,1,flow,lambda P:np.broadcast_to(rgb(84,58,42),P.shape)); fur(hair,srf,(np.hypot(x-85,a-17)<8)*(z>104)+1e-7,n_(120),9,2.6,.5,-.4,1,flow,haircol)
# moss cushions on the back take the same card, short and dense
fur(hair,srf,ss(.62,.9,nn[:,2])*(x<70)*(x>-80)*(z>96)*ss(.44,.56,lattice(srf.mid*.055,9))+1e-7,n_(2600),8.5,4.6,.75,-.3,0,flow,lambda P:mix(np.broadcast_to(rgb(72,92,30),P.shape),rgb(126,140,50),lattice(P*.4,2)),base=-3.2)
hairs=hair.make('Haar','K_Haar',True)
# ---------------------------------------------------------------- textures
def hide(P,n):
    x,y,z=P.T; a=np.abs(y); k1=lattice(P*.10,1); k2=lattice(P*.45,2); k3=lattice(P*1.6,3); cr=np.abs(lattice(P*[.34,.5,.5],5)-.5)*2; c=mix(np.broadcast_to(rgb(56,43,37),P.shape),rgb(88,70,58),k1*.8); head=ss(88,104,x); cr=cr+.35*head; c=mix(c,rgb(34,27,25),ss(.22,.05,cr)*.55); c=mix(c,rgb(40,31,28),ss(.55,.25,k3)*.35*head); c=mix(c,RUST*.62,ss(66,88,x)*ss(94,78,z)*ss(140,126,x)*.8)
    c=mix(c,rgb(78,63,55),head*.6); snout=ss(137,146,x+.6*(k2-.5)); c=mix(c,rgb(146,96,84),snout*.85); disc=ss(148.5,150.5,x); c=mix(c,rgb(120,74,68),disc*.7); nost=ss(1.5,.75,np.sqrt(((a-5.2)/2.6)**2+((z-72.5)/3.5)**2))*(x>146); c=mix(c,rgb(20,12,12),nost)
    e=np.sqrt(((x-111)/7)**2+((z-95)/5.4)**2); c=mix(c,rgb(24,18,18),(a>9)*(x>98)*(x<122)*ss(1.35,.75,e)); c=mix(c,rgb(48,38,34),ss(20,8,z)*.7); h=.30*k3+.42*k2+.45*ss(0,.25,cr); wr=np.sin((x-.5*z)*1.7+5*k1)*ss(112,124,x)*ss(146,138,x); h=h+.10*wr; return np.clip(c*(.62+.55*h)[:,None],0,1),h,np.clip(.80-.38*snout-.1*h,.2,1)
body_paint(body,tx,'Keiler',1024 if fast else 4096,hide,2.2)
def plate_sheet(N):
    v,u=np.mgrid[0:N,0:N]/N; k=np.floor(u*4); q=np.clip((u*4%1-.048)/.904,0,1)*2-1; w=1-v; P=np.stack([u*46,v*15,k*7],-1).reshape(-1,3); L=lambda m,s:lattice(P*m,s).reshape(N,N); n1,n2,n3=L(.35,1),L(1.3,2),L(5,3); fine=L(np.array([7.,.55,1.]),6); m=np.abs(q); ln=lambda d,s:np.exp(-(d/s)**2)
    vein=np.zeros((N,N))
    for j in range(11): vein=np.maximum(vein,ln((w-j/11.)-m*(.20+.05*np.sin(j*3+k))-.02*(n1-.5),.0060)*ss(1.,.8,m))
    rib=ln(q,.045)*ss(1.,.7,w); rim=np.maximum(ss(.865,.955,m+.05*(n2-.5)),ss(.945,.985,w+.012*(n2-.5))); base=[rgb(52,74,72),rgb(60,78,62),rgb(48,66,76),rgb(72,78,58)]; c=np.zeros((N,N,3)); 
    for j in range(4): c[k==j]=base[j]
    c=mix(c,rgb(26,36,38),ss(.62,.25,n1)*.65); c=mix(c,rgb(104,120,98),ss(.55,.85,n2)*.35); c=mix(c,rgb(108,82,48),ss(.62,.9,L(.7,8))*.45*ss(.2,.7,w)); c=c*(.72+.5*fine)[...,None]; c=mix(c,rgb(128,140,108),vein*.42+rib*.45); gold=mix(np.broadcast_to(rgb(196,142,66),(N,N,3)),rgb(236,190,108),n3); chip=ss(.20,.34,n2); c=mix(c,gold,rim*chip*.92); c=c*(1-.55*ss(.24,0,w))[...,None]
    H=.30*fine+.30*n2+.55*vein+.8*rib+.75*rim+.2*n3; save(tx,'T_KeilerPlatte_C',c); save(tx,'T_KeilerPlatte_N',bump(H,3.2 if N>1024 else 1.8)); save(tx,'T_KeilerPlatte_ORM',np.stack([1-.4*ss(.3,0,w),np.clip(.62-.22*rim*chip-.10*vein+.16*n2,0,1),rim*chip],2))
plate_sheet(1024 if fast else 2048); hair_sheet(tx,'T_KeilerHaar_M')
N=512; v,u=np.mgrid[0:N,0:N]/N; k=lattice(np.stack([u*60,v*4,0*u],-1).reshape(-1,3),3).reshape(N,N); k2=lattice(np.stack([u*9,v*40,0*u],-1).reshape(-1,3),4).reshape(N,N); c=mix(np.broadcast_to(rgb(112,84,60),(N,N,3)),rgb(224,198,150),ss(.02,.45,v)); c=mix(c,rgb(244,228,196),ss(.6,1.,v)); c=c*(.70+.36*k+.10*k2)[...,None]; save(tx,'T_KeilerHorn_C',c)
r=np.hypot(u-.5,v-.5)*2; an=np.arctan2(v-.5,u-.5); k=lattice(np.stack([an*14,r*3,0*r],-1).reshape(-1,3),2).reshape(N,N); iris=ss(.60,.55,r); c=mix(np.broadcast_to(rgb(30,18,14),(N,N,3)),mix(np.broadcast_to(rgb(228,120,24),(N,N,3)),rgb(255,196,70),ss(.2,.6,r))*(.5+.8*k)[...,None],iris); c=mix(c,rgb(4,3,3),ss(.27,.21,r)); c=c*(1-.85*np.exp(-((r-.6)/.05)**2))[...,None]; save(tx,'T_KeilerAuge_C',c)
back=u>=.5; e=np.abs((u*2%1)-.5)*2; k=lattice(np.stack([u*90,v*12,0*u],-1).reshape(-1,3),7).reshape(N,N); c=np.where(back[...,None],rgb(62,47,40),mix(np.broadcast_to(rgb(120,76,66),(N,N,3)),rgb(74,54,46),ss(.3,.9,e+.3*(k-.5)))); save(tx,'T_KeilerOhr_C',c*(.65+.6*k)[...,None])
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg={}; rad={}
for n_,t_,r_ in(('hips','spine',34),('spine','chest',38),('chest','neck',36),('neck','head',28),('tail_1','tail_2',12),('tail_2','tail_3',9),('tail_3','tail_4',7),('tail_4','tail_5',5)): seg[n_]=(J[n_],J[t_]); rad[n_]=r_
seg['head']=(J['head'],(146,0,72)); rad['head']=16; seg['jaw']=(np.add(J['jaw'],[8,0,-6]),(136,0,58)); rad['jaw']=6; seg['tail_5']=(J['tail_5'],(-188,0,72)); rad['tail_5']=4
for n in'lr':
    for a_,b_,r_ in(('scapula','fore',15),('fore','elbow',16),('elbow','wrist',10),('wrist','toe',9),('femur','tibia',20),('tibia','hock',10),('hock','heel',8)): seg[f'{a_}_{n}']=(J[f'{a_}_{n}'],J[f'{b_}_{n}']); rad[f'{a_}_{n}']=r_
    s=1 if n=='l' else -1; seg['toe_'+n]=(J['toe_'+n],(76,s*33,6)); seg['heel_'+n]=(J['heel_'+n],(-46,s*33,6)); rad['toe_'+n]=rad['heel_'+n]=8
names,W=skin(srf.P,seg,rad,lambda P:np.interp(P[:,2],[10,40,90],[1.6,3.,6.5])); W=relax(body,W,16); bind(rig,body,names,W)
for o,q in((plate,plates),(hairs,hair),(horns,horn),(eyes,eye),(ears,ear)): bind_part(rig,o,q,names,W,srf.P)
(out/'Joints.json').write_text(json.dumps(J,indent=1),encoding='utf8')
preview('Keiler',tx,dict(K_Haut=('T_Keiler_C',0,0,.8),K_Platte=('T_KeilerPlatte_C',0,1,.5),K_Haar=('T_KeilerHaar_M','B',1,.8),K_Horn=('T_KeilerHorn_C',0,1,.35),K_Auge=('T_KeilerAuge_C',0,0,.08),K_Ohr=('T_KeilerOhr_C',0,0,.8)))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Keiler.blend'),compress=True)
if shots: views(Path(shots),'Keiler',dict(Seite=((60,-560,150),(-12,0,78),50),Front=((420,-220,140),(60,0,78),55),Kopf=((260,-130,120),(108,0,84),70),Hinten=((-420,-300,210),(-30,0,80),50)))
export(rig,'Keiler',out,body); print('INFO fertig')
