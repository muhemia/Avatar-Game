"""Türkisvogel after the concept pictures: white speckled raptor, teal wings with golden quills, two golden ribbons.
blender -b --factory-startup -P Tools/Tiere/Vogel.py [-- bilder=<folder>] -> Art/Vogel/Vogel.blend, SK_Vogel.fbx, Textures
Every quill has its own bone, so the wing folds like a real one. Angles are repeated in GroveTiere.cpp (WING_ constants)."""
import sys, json; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Kern import *
out=ROOT/'Art/Vogel'; tx=out/'Textures'; tx.mkdir(parents=True,exist_ok=True); shots=next((a[7:] for a in sys.argv if a.startswith('bilder=')),None); rng=np.random.default_rng(4)
SH,EL,WR,TI=[np.array(v,float) for v in((9,9,6),(-3,34,8.5),(15,67,12),(8,97,13))]
PRIM,SEC,TER=10,11,4
def place(i):
    """root, plane angle from +X towards the outside, length, width of quill i counted from the wing tip inwards"""
    if i<PRIM: t=i/(PRIM-1.); return TI+(WR-TI)*t+[-.8,0,0],101+62*t**.86,np.interp(t,[0,.12,.35,1],[52,58,54,43]),np.interp(t,[0,.3,1],[7.4,8.6,9.6]),'hand'
    i-=PRIM
    if i<SEC: t=(i+.5)/SEC; return WR+(EL-WR)*t+[-1.2,0,0],166+11*t,43-6*t,10.4,'ulna'
    i-=SEC; t=(i+.6)/TER; return EL+(SH-EL)*t+[-1,0,0],179+3*t,36-8*t,10.6,'arm'
J=dict(root=(0,0,0),body=(0,0,1),neck=(17,0,4),head=(27,0,10.5),beak=(37,0,8.4),tail=(-34,0,2)); par=dict(body='root',neck='body',head='neck',beak='head',tail='body')
feathers=[]
for s,n in((1,'l'),(-1,'r')):
    M=np.array([1,s,1.]); J.update({'arm_'+n:SH*M,'ulna_'+n:EL*M,'hand_'+n:WR*M,'leg_'+n:(-10,s*6.5,-9),'foot_'+n:(-6,s*7,-22)}); par.update({'arm_'+n:'body','ulna_'+n:'arm_'+n,'hand_'+n:'ulna_'+n,'leg_'+n:'body','foot_'+n:'leg_'+n})
    for i in range(PRIM+SEC+TER): r,a,L,w,b=place(i); J[f'q{i:02}_{n}']=r*M; par[f'q{i:02}_{n}']=f'{b}_{n}'
    for k in range(3): J[f'fan{k}_{n}']=np.array([-37,s*(1.2+1.8*k),2]); par[f'fan{k}_{n}']='tail'
    for k in range(7): J[f'band{k}_{n}']=np.array([-38-k*24.,s*(2+k*1.5),1-k*.8]); par[f'band{k}_{n}']='tail' if k==0 else f'band{k-1}_{n}'
clear()
# ---------------------------------------------------------------- body, head, legs
F=Field((-52,-20,-30),(46,20,26),.24)
F.ball((5,0,-.5),(22,12.8,12.6),k=1); F.ball((-17,0,1.2),(21,9.6,8.8),7); F.limb([(14,0,2,11),(22,0,6.5,8.6),(28,0,10.2,7.4)],5); F.ball((29.5,0,11.2),(9.2,7,6.9),4); F.limb([(33,0,10.8,5.2),(37.5,0,10.2,3.6)],3); F.limb([(-32,0,2,6.2),(-42,0,2,3.2)],4)
for s in(1,-1): F.ball((31.5,s*5.1,13.4),(5.2,1.8,1.5),1.6,rot=-16,yaw=-s*14); F.ball((33.2,s*6.1,11.3),(2.6,1.7,2.0),.8,cut=True); F.ball((-9,s*6.6,-8),(9.5,5.2,8),4,rot=20); F.limb([(-10,s*6.6,-12,3.8),(-8,s*6.9,-17.5,1.9)],2.5); F.ball((8,s*10,5),(12,5,6),5)
body=F.object('Koerper','V_Balg',15000,2)
horn=Part(); HORN=rgb(58,50,46); YEL=rgb(222,164,52)
def beak(pts,rad,flat,bone,tint):
    P=curve(pts,16); part=Part(); tube(part,P,rad(np.linspace(0,1,16)),12); V=part.V[0]; c=np.repeat(P,12,0); V=c+(V-c)*[1,flat,1]; t=np.repeat(np.linspace(0,1,16),12); horn.add(V,part.F,part.U[0],mix(np.broadcast_to(YEL,(len(t),3)),tint,ss(.10,.42,t)),at=bone)
beak([(35.3,0,11),(39,0,11),(42.6,0,9.7),(44.4,0,7),(44.2,0,4.6)],lambda t:3.35*(1-t**2.3)**.8+.10,.74,'head',HORN); beak([(35.3,0,8.7),(38.6,0,8.4),(41.6,0,7.8)],lambda t:1.9*(1-t**2)**.7+.1,.8,'beak',HORN)
for s,n in((1,'l'),(-1,'r')):
    M=np.array([1,s,1.]); tube(horn,curve(np.array([(-8,6.9,-16),(-7,7,-19.5),(-6,7,-23)])*M,8),np.linspace(1.6,1.35,8),9,f'leg_{n}',YEL)
    for a,L in((0,8.2),(34,7),(-34,7),(180,5.6)):
        d=np.array([math.cos(math.radians(a)),math.sin(math.radians(a)),0]); b=np.array([-6,s*7,-23.2]); t=np.linspace(0,1,9); tube(horn,b+d*(L*t)[:,None]+np.array([0,0,1])*(-1.8*t+1.1*np.sin(np.pi*t))[:,None],1.2-.35*t+.14*np.sin(t*22),8,f'foot_{n}',YEL); e=b+d*L+[0,0,-1.8]; P=curve([e-d*.5,e+d*1.6+[0,0,.4],e+d*3.2+[0,0,-.9],e+d*3.7+[0,0,-2.8]],9); t=np.linspace(0,1,9); tube(horn,P,.95*(1-t**1.7)+.05,7,f'foot_{n}',HORN*.6)
horns=horn.make('Horn','V_Horn')
eye=Part(); [ball(eye,(32.6,s*4.7,11.5),(.50,s*.86,.04),2.15,at='head') for s in(1,-1)]; eyes=eye.make('Augen','V_Auge')
# ---------------------------------------------------------------- feathers. Atlas cells: column 0..3, row 0 lower, 1 upper
CELL=dict(quill=(0,1),quill_low=(1,1),arm=(2,1),arm_low=(3,1),cover=(0,0),cover_low=(1,0),down=(2,0),band=(3,0)); quills=Part()
def feather(root,t,s,n,L,w,cell,bone,color=(1,1,1),low=None,nu=9,nv=5,bend=0.,camber=.10,tip=.55,slim=1.,sweep=0.,lay=0.,low_color=None):
    """t along, s sideways (leading edge positive), n upper side. bend lifts the tip, sweep curves it backwards"""
    u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); U,Vv=np.meshgrid(u,v,indexing='ij'); half=.5*w*np.minimum(1,.30+2.6*u)*np.where(u>tip,np.sqrt(np.clip(1-((u-tip)/(1-tip+1e-3))**2.4,0,1))*(1-.25*slim*(u-tip)),1); half[-1]=.03*w; W=half[:,None]*Vv
    P=np.asarray(root)+t*(U*L)[...,None]+s*(W-sweep*L*U**2)[...,None]+n*(bend*L*U**2+camber*w*(1-Vv**2)*(1-.5*U)+lay)[...,None]; c,r=CELL[cell]; f=lambda c,r:np.stack([(c+.5+.46*Vv)*.25,(r+.98-.96*U)*.5],-1); G=grid(nu,nv); up=np.dot(np.cross(t,s),n)>0; A,B=(G,[q[::-1] for q in G]); A,B=(A,B) if up else (B,A); nn=nz(n+s*0)
    quills.add(P,A,f(c,r),color,at=bone,normal=nn)
    if low: c,r=CELL[low]; quills.add(P-n*.07,B,f(c,r),low_color if low_color is not None else color,at=bone,normal=-nn)
def inplane(a,s): a=math.radians(a); return np.array([math.cos(a),s*math.sin(a),0.])
UP=np.array([0,0,1.]); roots=np.array([place(i)[0] for i in range(PRIM+SEC+TER)]); angles=np.array([place(i)[1] for i in range(len(roots))])
lead=curve([SH+[4,0,0],(14,30,9.5),WR+[2.6,0,.4],TI+[1.5,2,0]],80)
for s,n in((1,'l'),(-1,'r')):
    M=np.array([1,s,1.])
    for i in range(len(roots)):
        r,a,L,w,b=place(i); t=inplane(a,s); side=inplane(a-90,s); prim=i<PRIM; shade=rng.uniform(.88,1.08); o=1-min(i,PRIM)/PRIM
        feather(r*M,t,side,UP,L,w,'quill' if prim else 'arm',f'q{i:02}_{n}',(shade,)*3,'quill_low' if prim else 'arm_low',nu=13,bend=.05+.17*o,camber=.09,tip=.42 if prim else .62,slim=1.,sweep=.02+.10*o,lay=.10*i,low_color=(1,)*3)
    # coverts: rows from the trailing to the leading edge, each on the bone of the quill next to it
    for upper in(True,False):
        for row,(back,L,w,step) in enumerate(((3.2,21,7.6,3.0),(5.6,14.5,6.4,2.7),(8.2,10,5.2,2.4),(11,8,4.6,2.2),(14,7,4.2,2.0)) if upper else ((2.4,19,7.4,3.2),(5.8,12.5,6.,2.9),(9.6,9,5.,2.6))):
            y=11.
            while y<96:
                y+=step*rng.uniform(.85,1.15); k=np.argmin(np.abs(lead[:,1]-y)); q=np.argmin(np.abs(roots[:,1]-y)); a=np.interp(-y,-roots[:,1],angles); edge=lead[k]; base=np.array([np.interp(-y,-roots[:,1],roots[:,0]),y,edge[2]]); depth=max(edge[0]-base[0],2.); p=edge+(base-edge)*np.clip(1.10-back/15.,-.02,1.1)+[0,0,(1 if upper else -1)*(2.1*math.sin(math.pi*min(1,.25+back/18.))+.15)]
                if not upper: p[0]-=2.6
                scale=np.interp(y,[10,60,97],[1.,1.,.72]); t=inplane(a+rng.uniform(-5,5),s); side=inplane(a-90,s); nn=UP if upper else -UP; dotted=row>=2 and rng.random()<.5
                feather(p*M,nz(t+nn*(.03+.03*row)),side,nn,L*scale,w*scale,'cover' if upper else 'cover_low',f'q{q:02}_{n}',np.array([1,1,1])*rng.uniform(.82,1.12)*(1.25 if dotted else 1),nu=5,nv=3,camber=.16,tip=.35,lay=.12*(5-row))
    arm=Part(); q=np.linspace(0,79,34).astype(int); A=lead[q]*M; tube(quills,A+[-1.6,0,0],np.interp(np.linspace(0,1,34),[0,.3,.7,1],[3.2,2.3,1.7,.5]),9,'x',(.75,.8,.85)); b=quills.n-34*9; quills.U[-1]=np.stack([(.5+.3*(quills.U[-1][:,0]*2-1))*.25,(.98-.96*np.clip(quills.U[-1][:,1],.1,.5))*.5],-1); cen=np.repeat(A+[-1.6,0,0],9,0); quills.N[-1]=nz(quills.V[-1]-cen); quills.at[b:]=[f'q{np.argmin(np.abs(roots[:,1]-y)):02}_{n}' for y in lead[q][:,1] for _ in range(9)]
    for k in range(3):
        for e,(a,L) in enumerate(((3+8*k,34-2*k),(7+8*k,33-2*k))): t=np.array([-math.cos(math.radians(a)),s*math.sin(math.radians(a)),-.02]); feather(J[f'fan{k}_{n}'],nz(t),np.array([t[1]*s,-t[0]*s*s,0])*[1,1,1],UP,L,8,'arm',f'fan{k}_{n}',(1.,)*3,'arm_low',nu=9,tip=.6,camber=.08,lay=-.12*(2*k+e))
# golden ribbons along the bone chains
for s,n in((1,'l'),(-1,'r')):
    N=57; t=np.linspace(0,1,N); X=-38-150*t; Y=s*(2+9.4*t); Z=1-5*t; w=(1.0+3.1*ss(.03,.5,t))*np.where(t>.62,np.sqrt(np.clip(1-((t-.62)/.385)**2.2,0,1)),1)+.12; v=np.linspace(-1,1,4); V=np.stack([np.stack([X,Y+w*k,Z+.35*w*k*k],-1) for k in v],1); at=[(f'band{min(int(k),6)}_{n}',f'band{min(int(k)+1,6)}_{n}',round(1-ss(.1,.9,k-int(k)).item(),2)) for k in np.clip(t*150/24.,0,6.4)]
    for sign in(1,-1):
        G=grid(N,4); G=G if (s*0+1)*sign>0 else [q[::-1] for q in G]; b=quills.n; quills.add(V+[0,0,.03*sign],G,np.stack(np.broadcast_arrays((3.5+.44*v[None])*.25,(.98-.96*t[:,None])*.5),-1),normal=(0,0,sign),at='x'); quills.at[b:]=[a for a in at for _ in range(4)]
    
# small feathers on the body
srf=Surface(body); flow=lambda P:nz(np.stack([-np.ones(len(P)),.05*P[:,1],-.10*np.ones(len(P))],1)); size=lambda P,n:np.interp(P[:,0],[-42,-30,-5,12,24,30,37],[11,10,8.6,7,4.6,3.4,2.4]); eyes_=lambda P:np.linalg.norm(P*[1,0,1]+[0,1,0]*np.abs(P[:,1:2])-[33.2,6.1,11.3],axis=1); w=lambda P,n:ss(37.6,36.4,P[:,0])*(eyes_(P)>2.9)*(eyes_(P-[2.2,0,0])>2.9)*(eyes_(P-[1.1,0,0])>2.9)*ss(-19,-17,P[:,2]); p,nn,f,L=srf.spread(w,size,flow,30000,.26,.44); print('INFO down',len(p))
for i in np.argsort(p[:,0]):
    x,y,z=p[i]; back=float(ss(.05,.45,nn[i,2]-.03*(z<2))*ss(19,11,x)); side=np.cross(nn[i],f[i]); up=nn[i]; dark=back>rng.uniform(.3,.7)
    if dark: feather(p[i]-up*.5,nz(f[i]+up*.10),side,up,L[i]*1.25,L[i]*.78,'cover',tuple(p[i]),np.array([1,1,1])*rng.uniform(.8,1.1),nu=5,nv=3,camber=.16,tip=.35)
    else: feather(p[i]-up*.5,nz(f[i]+up*.10),side,up,L[i]*1.2,L[i]*.74,'down',tuple(p[i]),mix(np.array([1.,.99,.96]),rgb(196,190,186),float(ss(.0,1.,rng.random())*.35+.25*ss(-4,-12,z))),nu=5,nv=3,camber=.16,tip=.35)
qu=quills.make('Federn','V_Feder',True)
# ---------------------------------------------------------------- textures
def balg(P,n):
    x,y,z=P.T; k=lattice(P*.9,3); back=ss(.05,.45,n[:,2])*ss(19,11,x); c=mix(np.broadcast_to(rgb(222,216,206),P.shape),rgb(24,48,60),back); c=mix(c,rgb(218,160,54),ss(36.6,37.8,x)); e=np.sqrt(((x-33)/4.4)**2+((z-11.6)/2.8)**2); c=mix(c,rgb(34,26,24),(np.abs(y)>3.4)*(x>27)*ss(1.1,.75,e)); return c*(.8+.3*k)[:,None],k,.7+0*k
body_paint(body,tx,'Vogel',1024,balg,1.)
def atlas(N=2048):
    v,u=np.mgrid[0:N,0:N]/N; cu=u*4; cv=v*2; col=np.floor(cu).astype(int); row=np.floor(cv).astype(int); q=np.clip((cu%1-.5)/.46,-1,1); w=np.clip((.98-(cv%1))/.96,0,1); m=np.abs(q); P=np.stack([u*60,v*60,0*u],-1).reshape(-1,3); L=lambda s,k:lattice(P*s,k).reshape(N,N); big=L(.35,1); mid=L(1.3,2)
    slope=w*26-m*9.5; barb=lattice(np.stack([slope*5.2,q*2.2+col*9,row*5+0*q],-1).reshape(-1,3),5).reshape(N,N); fine=lattice(np.stack([slope*13,q*4+col*9,row*5+0*q],-1).reshape(-1,3),6).reshape(N,N); sh=np.exp(-(q/(.045*(1.15-w)))**2); C=np.zeros((N,N,3)); A=np.ones((N,N)); G=np.zeros((N,N))
    teal=mix(np.broadcast_to(rgb(16,36,46),(N,N,3)),rgb(32,104,112),ss(.25,.85,w+.4*(big-.5))); gold=mix(np.broadcast_to(rgb(206,124,30),(N,N,3)),rgb(255,206,104),ss(.2,.95,w)); trail=ss(.15,-.55,q)
    is_=lambda c,r:(col==c)&(row==r); a=is_(0,1); g=ss(.58,1.02,w+.30*trail+.10*(barb-.5)); x=mix(teal,gold,g); C[a]=x[a]; G[a]=g[a]
    a=is_(1,1); g=ss(.10,.40,w+.2*trail+.12*(barb-.5)); x=mix(np.broadcast_to(rgb(70,60,50),(N,N,3)),gold,g); C[a]=x[a]; G[a]=g[a]
    a=is_(2,1); g=ss(.80,1.0,w+.08*m+.10*(barb-.5)); x=mix(teal,gold,g*.95); C[a]=x[a]; G[a]=g[a]
    a=is_(3,1); g=ss(.22,.60,w+.12*(barb-.5)); x=mix(np.broadcast_to(rgb(96,88,78),(N,N,3)),gold,g); C[a]=x[a]; G[a]=g[a]
    rim=ss(.55,.95,np.maximum(m,ss(.6,1.,w))); a=is_(0,0); x=mix(teal*.85,rgb(74,158,158),rim*.75); x=mix(x,rgb(236,226,204),np.exp(-((q/.20)**2+((w-.80)/.09)**2))*.75); C[a]=x[a]
    a=is_(1,0); x=mix(np.broadcast_to(rgb(214,196,160),(N,N,3)),rgb(150,112,66),ss(.4,.9,w)*(1-rim)*.8); C[a]=x[a]; G[a]=.15
    a=is_(2,0); d=np.exp(-((q/.26)**2+((w-.68)/.15)**2)**1.6); x=mix(np.broadcast_to(rgb(236,232,224),(N,N,3)),rgb(52,46,48),d*.72); C[a]=x[a]
    a=is_(3,0); x=mix(gold,rgb(255,232,160),ss(.5,1,m)); C[a]=x[a]; G[a]=1.
    C=C*(.74+.34*barb+.16*fine)[...,None]; C=mix(C,rgb(238,214,160)*.85,sh*.55*(row==1)); C=mix(C,C*1.35,sh*.4*(row==0))
    split=lattice(np.stack([w*17,np.sign(q)*3+col*5,row*7+0*q],-1).reshape(-1,3),8).reshape(N,N); depth=.10+.22*ss(.62,.80,split); A=1-ss(-.02,.02,(m-(1-depth*np.where(row==1,1,.7)*(.35+.65*fine)))); A=np.where((col==3)&(row==0),1,A); A=np.maximum(A,sh>.4)
    H=.5*barb+.4*fine+1.1*sh; save(tx,'T_VogelFeder_C',np.concatenate([np.clip(C,0,1),A[...,None]],2)); save(tx,'T_VogelFeder_N',bump(H,1.6)); save(tx,'T_VogelFeder_ORM',np.stack([.75+.25*ss(0,.3,w),.56-.16*G,G],2))
atlas()
N=512; v,u=np.mgrid[0:N,0:N]/N; r=np.hypot(u-.5,v-.5)*2; an=np.arctan2(v-.5,u-.5); k=lattice(np.stack([an*14,r*3,0*r],-1).reshape(-1,3),2).reshape(N,N); c=mix(np.broadcast_to(rgb(26,18,14),(N,N,3)),rgb(255,190,48)*(.6+.6*k)[...,None],ss(.80,.75,r)); c=mix(c,rgb(3,3,4),ss(.40,.35,r)); save(tx,'T_VogelAuge_C',c)
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg=dict(body=((-26,0,1),(12,0,1)),neck=((17,0,4),(25,0,8.8)),head=((28,0,10.8),(38,0,10)),tail=((-33,0,2),(-44,0,2))); rad=dict(body=13,neck=9,head=7,tail=5)
for s,n in((1,'l'),(-1,'r')): seg['leg_'+n]=((-9.4,s*6.7,-11),(-7,s*7,-19)); rad['leg_'+n]=3
names,W=skin(srf.P,seg,rad,2.2); W=relax(body,W,8); bind(rig,body,names,W)
for o,q in((horns,horn),(eyes,eye),(qu,quills)): bind_part(rig,o,q,names,W,srf.P)
(out/'Joints.json').write_text(json.dumps({k:list(map(float,v)) for k,v in J.items()},indent=1),encoding='utf8')
preview('Vogel',tx,dict(V_Balg=('T_Vogel_C',0,0,.8),V_Feder=('T_VogelFeder_C','A',1,.5),V_Horn=(None,0,1,.35),V_Auge=('T_VogelAuge_C',0,0,.08)))
for m in('V_Feder',): material(m).use_backface_culling=True
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Vogel.blend'),compress=True)
if shots: views(Path(shots),'Vogel',dict(Oben=((90,-150,230),(-20,0,0),32),Unten=((120,-170,-130),(-10,0,0),32),Kopf=((95,-70,40),(24,0,6),60),Seite=((10,-300,40),(-30,0,0),40)))
export(rig,'Vogel',out,body); print('INFO fertig')
