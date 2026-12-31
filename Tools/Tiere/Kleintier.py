"""Small forest animals after the concept picture "Vier geheimnisvolle Waldtiere im Bestiarium-8".
blender -b --factory-startup -P Tools/Tiere/Kleintier.py -- form=Hase [bilder=<folder>] [schnell] -> Art/Kleintier/<form>
Hase: feathered hare with pheasant tail and feather ears. Fuchs: dusk fox with glowing leaf ears and two leaf tails. Both share the bone names, see GroveWaldtiere.cpp."""
import sys, json; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Kern import *
arg=lambda k,d=None: next((a[len(k)+1:] for a in sys.argv if a.startswith(k+'=')),d); form=arg('form','Hase'); shots=arg('bilder'); fast='schnell' in sys.argv; hare=form=='Hase'
out=ROOT/'Art/Kleintier'/form; tx=out/'Textures'; tx.mkdir(parents=True,exist_ok=True); rng=np.random.default_rng(23)
if hare:
    J=dict(root=(0,0,0),hips=(-17,0,32),spine=(-3,0,36),chest=(13,0,33),neck=(22,0,38),head=(28,0,45),jaw=(31,0,42),tail=(-28,0,35)); EAR=(25,3,50.5); ED=(-.62,.20,.78); EL=33; PLUMES=4; PL=64
    LEG=dict(fore=(14,5.6,27),elbow=(10,6.6,17),wrist=(13,6.6,6.5),toe=(15,6.6,2.3),femur=(-17,6.6,29),tibia=(-6,8.6,18),hock=(-23,8.,9),heel=(-13,8.,2.4))
else:
    J=dict(root=(0,0,0),hips=(-26,0,45),spine=(-4,0,47),chest=(19,0,44),neck=(30,0,50),head=(41,0,57),jaw=(46,0,53),tail=(-37,0,46)); EAR=(37,4.6,62.5); ED=(-.16,.46,.90); EL=30; PLUMES=1; PL=112
    LEG=dict(fore=(20,6.2,39),elbow=(15.5,7.2,26),wrist=(20,7.2,8.5),toe=(22.5,7.2,2.6),femur=(-26,6.8,41),tibia=(-15,8.4,27),hock=(-32,7.8,15),heel=(-26,7.8,2.8))
par=dict(hips='root',spine='hips',chest='spine',neck='chest',head='neck',jaw='head',tail='hips'); LINK=dict(fore='chest',elbow='fore',wrist='elbow',toe='wrist',femur='hips',tibia='femur',hock='tibia',heel='hock'); M=lambda s:np.array([1,s,1.]); HD=np.array(J['head'],float)
for s,n in((1,'l'),(-1,'r')):
    J.update({f'{k}_{n}':np.array(v)*M(s) for k,v in LEG.items()}); par.update({f'{k}_{n}':v if v in('chest','hips') else f'{v}_{n}' for k,v in LINK.items()}); d=nz(np.array(ED)*M(s)); J['ear0_'+n]=np.array(EAR)*M(s); J['ear1_'+n]=np.array(EAR)*M(s)+d*EL*.45; par['ear0_'+n]='head'; par['ear1_'+n]='ear0_'+n
    for i in range(PLUMES):
        a=(i+.5)/PLUMES; b=np.array([-29-1.5*a if hare else -38,s*(1+3.4*a) if hare else s*2.2,36-2*a if hare else 46.5]); d=nz(np.array([-1,s*(.05+.40*a),.62-.62*a])) if hare else nz(np.array([-1,s*.24,.10]))
        for k in range(4): t=k*.27; J[f't{i}{k}_{n}']=b+d*PL*t+np.array([0,0,-1])*PL*(.42 if hare else .34)*t**2; par[f't{i}{k}_{n}']='tail' if k==0 else f't{i}{k-1}_{n}'
clear()
# ---------------------------------------------------------------- body
F=Field((-46,-20,-1),(68,20,76),.30 if not fast else .42)
if hare:
    F.ball((-14,0,31),(16,9.4,12),k=1); F.ball((2,0,33),(17,8.8,10.6),7); F.ball((14,0,31),(10.5,8,10.4),6); F.limb([(14,0,34,8.2),(22,0,39,6.4),(27,0,44,5.6)],5); F.ball((29.5,0,45.6),(7.6,5.1,5.7),4,rot=-12); F.limb([(32,0,44.6,4.6),(37.4,0,42.6,3.3),(38.6,0,42.2,2.7)],3); F.limb([(30,0,41.6,3.4),(36.2,0,40.4,2.0)],2); F.limb([(-26,0,34,5.4),(-31,0,36,2.6)],4)
else:
    F.ball((-22,0,44),(15,8.6,10.4),k=1); F.ball((-3,0,45.5),(20,8.2,9.6),8); F.ball((17,0,44),(12,8.6,11.6),7); F.limb([(19,0,46,9),(30,0,51,7),(38,0,56,6.3)],6); F.ball((43.5,0,57.8),(8,6.4,6.5),4,rot=-10); F.limb([(47,0,56,5.2),(54.5,0,52.8,3.0),(61,0,50.6,1.9)],3); F.limb([(44,0,53.2,4),(57,0,49.4,1.5)],2.4); F.ball((61.6,0,51.4),(1.7,1.6,1.4),.8); F.limb([(-34,0,46,5),(-41,0,46.5,2.6)],4)
EYE=np.array([31.8,4.6,46.8]) if hare else np.array([48.4,4.5,58.6]); ER=1.6 if hare else 1.7
for s in(1,-1):
    e=EYE*M(s); F.ball(e+[.2,-.2*s,1.5],(3.0,1.4,1.2),1.2,rot=-12); F.ball(e+[.4,s*.8,0],(2.1,1.3,1.6),.5,cut=True)
    if hare: F.ball((-13,s*6.6,27),(13,5.6,11.4),5,rot=-24)
    else: F.ball((-22,s*5.6,37),(9.5,4.8,11),5,rot=-18); F.ball((18,s*5.6,38),(7,4,9.5),4)
    g=1. if hare else 1.08; L={k:np.array(v)*M(s) for k,v in LEG.items()}; F.limb([(*L['fore'],5.0*g),(*L['elbow'],3.3*g),(*L['wrist'],2.0*g),(*(L['toe']+[-.6,0,.8]),2.1*g)],3); F.limb([(*(L['femur']+[3,s*.5,-4]),6.2*g),(*L['tibia'],4.4*g),(*(L['tibia']*.4+L['hock']*.6),2.6*g),(*L['hock'],2.2*g),(*(L['heel']+[0,0,1.2]),2.1*g)],3.2)
    for x,y,z in(L['toe'],L['heel']):
        for k in(-1,0,1): F.ball((x+2.4-abs(k)*.7,y+k*1.35,1.9),(2.7,1.0,1.6),.7)
F.D=np.maximum(F.D,(.2-F.ax[2])[None,None,:]); body=F.object('Koerper','S_Haut',10000 if not fast else 8000,3); srf=Surface(body); eyegap=lambda P:np.linalg.norm(P*[1,0,1]+[0,1,0]*np.abs(P[:,1:2])-EYE-[.4,.6,0],axis=1)
CELL=dict(down=0,plume=1,band=2,covert=3); feathers=Part(); hair=Part(); glow=Part()
def blade(part,C,side,w,col,at,cell=None,cup=.16,normal=None,nv=3,cols=4):
    nu=len(C); v=np.linspace(-1,1,nv); T=nz(np.gradient(C,axis=0)); up=nz(np.cross(T,side)); up=up*np.sign((up*(normal if normal is not None else [0,0,1])).sum(1).mean() or 1); V=C[:,None]+side[:,None]*(w[:,None]*v)[...,None]+up[:,None]*(cup*w[:,None]*(1-v**2))[...,None]; u=np.linspace(0,1,nu)[:,None]; U=np.stack(np.broadcast_arrays((CELL.get(cell,cell)+.5+.46*v[None])/cols,.98-.96*u),-1)
    n=part.n; part.add(V,grid(nu,nv),U,np.repeat(np.broadcast_to(col,(nu,3)),nv,0),normal=nz((normal if normal is not None else up.mean(0))+0.),at=None if isinstance(at,list) else at)
    if isinstance(at,list): part.at[n:]=[a for a in at for _ in range(nv)]
def chain(names,q):
    """bone pair and share for every place 0..len-1 along a chain"""
    k=np.clip(q,0,len(names)-1.001).astype(int); return [(names[a],names[a+1],round(1-float(ss(.1,.9,b-a)),2)) for a,b in zip(k,np.clip(q,0,len(names)-1.001))]
def flow(P):
    x,y,z=P.T; low=ss(HD[2]*.62,HD[2]*.36,z)[:,None]; g=np.stack([-np.ones_like(x),.05*np.sign(y),-.22*np.ones_like(x)],1); return nz(g*(1-low)+low*np.stack([-.3+0*x,0*x,-1.+0*x],1))
if hare: BACK,SIDE,PALE=rgb(150,92,50),rgb(190,132,78),rgb(236,212,176)
else: BACK,SIDE,PALE=rgb(66,60,86),rgb(98,92,120),rgb(172,166,186)
def coat(P,n=None):
    x,y,z=np.asarray(P,float).T; mid=J['spine'][2]; k=lattice(np.asarray(P)*.35,3); w=ss(mid+5,mid-6,z+3*(k-.5))*(x<HD[0]-4)+ss(HD[2]+2,HD[2]-5,z+2*(k-.5))*(x>=HD[0]-4); c=mix(np.broadcast_to(BACK,P.shape),SIDE,ss(mid+9,mid+1,z)*.8+.2*k); c=mix(c,PALE,w*.85*(np.abs(y)<7)); leg=ss(20,8,z)*(np.abs(y)>4); return mix(c,SIDE if hare else BACK*.75,leg*.8)
far=eyegap(srf.mid); X,Y,Z=srf.mid.T; bodyw=ss(HD[0]-1,HD[0]-9,X)*ss(HD[2]*.42,HD[2]*.60,Z)*(X>-34); q_=.52
if hare:
    p,nn,fl,Ls=srf.spread(lambda P,n:ss(HD[0]-1,HD[0]-9,P[:,0])*ss(15,20,P[:,2]+4*(np.abs(P[:,1])<5))*(P[:,0]>-30)*ss(-.55,-.2,n[:,2]),lambda P,n:np.interp(P[:,0],[-28,-10,12,27],[8.4,7.6,6.0,3.6]),flow,16000 if not fast else 8000,.32,.54); print('INFO feathers',len(p))
    for i in range(len(p)): l=Ls[i]*rng.uniform(.95,1.2); up=nn[i]; t=nz(fl[i]+up*.12+.08*rng.normal(0,1,3)); u=np.linspace(0,1,5)[:,None]; C=p[i]-up*.3+t*l*u+up*(l*(.10*u-.14*u**2)); c=coat(p[i:i+1])[0]; blade(feathers,C,np.repeat(nz(np.cross(up,t))[None],5,0),l*.34*np.array([.45,.9,1,.92,.4]),np.outer(np.interp(u[:,0],[0,1],[.72,1.18]),c)*rng.uniform(.85,1.15),tuple(p[i]),'covert',normal=up)
    fur(hair,srf,(1-bodyw)*(far>2.4)*(Z>3)+1e-5,int(5200*q_),3.4,1.5,.24,.25,0,flow,coat,base=.1); fur(hair,srf,ss(-.2,-.6,srf.mn[:,2])*(Z>18)*(X<20)+1e-6,int(1200*q_),5.2,1.9,.2,.3,0,flow,coat,base=.1)
else:
    fur(hair,srf,(far>2.2)*(Z>4)*(X<60)*(1-.6*(X>44))+1e-5,int(8200*q_),5.4,2.0,.26,.25,0,flow,coat,base=.1); fur(hair,srf,bodyw*ss(.0,.5,srf.mn[:,2]+.3)+1e-6,int(2600*q_),9.5,2.6,.26,.25,1,flow,coat,base=.2); fur(hair,srf,ss(14,24,X)*ss(40,30,X)*ss(52,44,Z)*(Z>34)+1e-6,int(900*q_),11,2.6,.3,.7,1,flow,lambda P:np.broadcast_to(PALE,P.shape),base=.2)
# whiskers
for s in(1,-1):
    for k in range(7): b=(np.array([36.8,1.9,42.6]) if hare else np.array([57,1.5,51.2]))*M(s); d=nz(np.array([-.15+.1*k*.4,s*1.,.25-.12*k])); u=np.linspace(0,1,5)[:,None]; blade(hair,b+d*rng.uniform(7,10)*u+np.array([0,0,-1.4])*u**2,np.repeat([[0,0,1.]],5,0),np.array([.10,.09,.08,.06,.02])*1.3,rgb(230,226,220),'head',0)
# ---------------------------------------------------------------- ears and tail
for s,n in((1,'l'),(-1,'r')):
    d=nz(np.array(ED)*M(s)); front=nz(np.array([.86,s*.50,.12])); sd=nz(np.cross(d,front)); front=np.cross(sd,d); b=np.array(EAR)*M(s); N=14; u=np.linspace(0,1,N)[:,None]; names=[f'ear0_{n}',f'ear1_{n}']; at=chain(names,u[:,0]*1.3)
    if hare:
        for k,(l,o,w0) in enumerate(((EL,0,3.7),(EL*.80,.45,2.9),(EL*.62,-.45,2.5))): blade(feathers,b+d*l*u+np.array([-.42,0,-.05])*l*.55*u**2+sd*o*3*u-front*.25*k,np.repeat(sd[None],N,0),w0*np.sin(np.pi*np.clip(.10+.88*u[:,0],0,1)**.8)**.7+.1,mix(rgb(226,132,66),rgb(250,196,128),u[:,0])*(1-.12*k),at,'band',cup=.42,normal=front,nv=5)
    else:
        for k in(0,1): blade(glow,b+d*EL*u+np.array([-.1,s*.10,0])*EL*u**2-front*.35*k,np.repeat(sd[None],N,0),(6.9 if k==0 else 6.6)*np.sin(np.pi*np.clip(.13+.85*u[:,0],0,1)**.82)**.75+.2,(1,1,1) if k==0 else (.55,.52,.7),at,0,cup=.55,normal=front*(1-2*k),nv=7,cols=2)
        for k in range(26): a=rng.uniform(-1,1); r0=b+sd*a*4.6+d*rng.uniform(0,5)-front*.4; uu=np.linspace(0,1,4)[:,None]; blade(hair,r0+(d+sd*a*.35)*rng.uniform(5,9)*uu,np.repeat(sd[None],4,0),np.array([.9,.9,.7,.3]),mix(BACK,SIDE,rng.random()),'ear0_'+n,0)
    for i in range(PLUMES):
        K=np.array([J[f't{i}{k}_{n}'] for k in range(4)]); K=np.vstack([K,2*K[3]-K[2]+[0,0,-.05*PL]]); N=20 if hare else 26; t=np.linspace(0,1,N); names=[f't{i}{k}_{n}' for k in range(4)]; at=chain(names,t*4); at[0]=('tail',names[0],.6)
        for twin in range(2 if hare else 1):
            C=curve(K,N); C=C[0]+(C-C[0])*(1-.18*twin)+np.array([0,s*1.6,1.0])*twin*t[:,None]; T=nz(np.gradient(C,axis=0)); sd=nz(np.cross(T,np.array([0,-s*.5,1.])))
            if hare: blade(feathers,C,sd,(.8+2.7*ss(.02,.5,t))*np.sqrt(np.clip(1-((t-.6)/.405).clip(0)**2.,0,1))+.08,mix(rgb(206,118,58),rgb(246,180,108),t)*rng.uniform(.88,1.1),at,'band',cup=.12,nv=5)
            else: blade(glow,C,sd,(1.6+8.2*ss(.22,.72,t))*np.sqrt(np.clip(1-((t-.66)/.345).clip(0)**2.1,0,1))+.1,(1,1,1),at,1,cup=.14,nv=7,cols=2)
        if not hare:
            C=curve(K,40)[:22]
            for k in range(120): j=rng.integers(0,20); a=rng.uniform(0,math.tau); T=nz(C[j+1]-C[j]); o=nz(np.cross(T,[math.cos(a),math.sin(a),.3])); r0=C[j]+o*rng.uniform(.4,2.0); uu=np.linspace(0,1,4)[:,None]; blade(hair,r0+nz(T+o*.32)*rng.uniform(8,15)*uu,np.repeat(nz(np.cross(o,T))[None],4,0),np.array([1.1,1.2,.9,.4]),mix(BACK,SIDE,rng.random())*rng.uniform(.8,1.2),names[min(3,j*4//40)],0)
eye=Part(); [ball(eye,EYE*M(s)-[.1,s*.9,0],(.42,s*.9,.06),ER,at='head') for s in(1,-1)]; eyes=eye.make('Augen','S_Auge'); parts=[(eyes,eye),(hair.make('Haar','S_Haar',True),hair)]
if hare: parts.append((feathers.make('Federn','S_Feder',True),feathers))
else: parts.append((glow.make('Leuchte','S_Leuchte',True),glow))
# ---------------------------------------------------------------- textures
def hide(P,n):
    c=coat(P); k=lattice(P*1.4,2); k2=lattice(np.stack([P[:,0]*1.2,P[:,1]*7,P[:,2]*7],1),5); nose=np.linalg.norm(P*[1,.8,1]-([39.8,0,42.9] if hare else [62.2,0,51.6]),axis=1); c=mix(c,rgb(150,92,84) if hare else rgb(28,24,32),ss(2.3,1.5,nose)); c=mix(c,rgb(30,20,18),ss(2.4,1.7,eyegap(P))); return np.clip(c*(.70+.35*k2)[:,None],0,1),.3*k+.6*k2,.78-.35*ss(2.3,1.5,nose)
body_paint(body,tx,'Kleintier',1024,hide,1.4); hair_sheet(tx,'T_KleintierHaar_M',512)
if hare:
    N=1024; v,u=np.mgrid[0:N,0:N]/N; cu=u*4; col=np.floor(cu).astype(int); q=np.clip((cu%1-.5)/.46,-1,1); w=np.clip((.98-v)/.96,0,1); m=np.abs(q); P=lambda a,b,k:lattice(np.stack([a,b,0*a+k],-1).reshape(-1,3),7).reshape(N,N); slope=w*34-m*8; barb=P(slope*4.4,q*2+col*9,1.); fine=P(slope*12,q*5+col*9,3.); shaft=np.exp(-(q/(.05*(1.1-w)+.008))**2); s=.78+.24*barb+.10*fine
    s=np.where(col==2,s*(1-.80*ss(.52,.66,.5+.5*np.sin(w*44-2.4*m+1.6*P(w*9,q*2,5.)))*ss(.06,.2,w)),s); s=np.where(col==3,s*(1-.62*np.exp(-((m-.55-.3*w)/.13)**2)*ss(.2,.5,w)),s); A=1-ss(-.03,.03,m-(1-.20*(.3+.7*fine))); A=np.maximum(A,(shaft>.45)*1.); save(tx,'T_KleintierFeder_C',np.concatenate([np.repeat(np.clip(s+shaft*.18,0,1)[...,None],3,2),A[...,None]],2)); save(tx,'T_KleintierFeder_N',bump(.5*barb+.3*fine+.8*shaft,1.3))
else:
    # translucent leaves: veins, rim and the bright eye spot. B of the mask sheet is the glow
    N=1024; v,u=np.mgrid[0:N,0:N]/N; cu=u*2; tail=cu>=1; q=np.clip((cu%1-.5)/.46,-1,1); w=np.clip((.98-v)/.96,0,1); m=np.abs(q); P=lambda a,b,k:lattice(np.stack([a,b,0*a+k],-1).reshape(-1,3),7).reshape(N,N); wob=P(q*4,w*9,2.)-.5; vein=np.exp(-(q/.022)**2)
    for j in range(15): vein=np.maximum(vein,np.exp(-((w-j/14.+m*.0-.30*m**1.3-.03*wob)/.0050)**2)*ss(1.02,.75,m)*.8)
    cw=np.where(tail,.76,.60); rr=np.sqrt((q/.46)**2+((w-cw)/np.where(tail,.085,.15))**2)+.10*wob; spot=ss(1.,.86,rr); pupil=ss(.44,.36,np.hypot(q/.46+.10,(w-cw)/np.where(tail,.085,.15))); ring=np.exp(-((rr-.70)/.13)**2); rim=ss(.80,.97,m); base=mix(np.broadcast_to(rgb(70,86,104),(N,N,3)),rgb(150,206,176),ss(.15,.75,w)*np.where(tail,ss(.35,.65,w),1)); base=mix(base,rgb(74,66,96),ss(.42,.16,w)*tail); base=mix(base,rgb(214,232,190),vein*.55+rim*.45); base=mix(base,rgb(60,150,128),spot*.8); base=mix(base,rgb(186,255,196),ring*.95); base=mix(base,rgb(26,30,48),pupil)
    G=np.clip((.16+.55*vein+.35*rim+.95*ring+.30*spot)*(1-pupil)*np.where(tail,ss(.30,.60,w),ss(.04,.3,w)),0,1); fine=P(w*60,q*9,4.); A=1-ss(-.03,.03,m-(1-.09*fine-.02)); save(tx,'T_KleintierLeuchte_C',np.concatenate([np.clip(base,0,1),A[...,None]],2)); save(tx,'T_KleintierLeuchte_G',np.stack([G,G,G],2))
N=256; v,u=np.mgrid[0:N,0:N]/N; r=np.hypot(u-.5,v-.5)*2; k=lattice(np.stack([np.arctan2(v-.5,u-.5)*12,r*3,0*r],-1).reshape(-1,3),2).reshape(N,N); c=mix(np.broadcast_to(rgb(24,16,14),(N,N,3)),rgb(*((236,140,44) if hare else (255,166,40)))*(.6+.7*k)[...,None],ss(.84,.76,r)); c=mix(c,rgb(3,3,4),ss(1.05,.9,np.hypot((u-.5)/(.17 if hare else .10),(v-.5)/.22))); save(tx,'T_KleintierAuge_C',c)
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg={}; rad={}
for a_,b_,r_ in(('hips','spine',10),('spine','chest',9.4),('chest','neck',8.4),('neck','head',6.4)): seg[a_]=(J[a_],J[b_]); rad[a_]=r_
seg['head']=(HD+[2,0,1],(38,0,43) if hare else (60,0,51)); rad['head']=5; seg['jaw']=((33,0,41),(36.6,0,40)) if hare else ((48,0,52),(57,0,49)); rad['jaw']=1.6; seg['tail']=(J['tail'],np.add(J['tail'],[-5,0,1])); rad['tail']=3.4
for s,n in((1,'l'),(-1,'r')):
    for a_,b_,r_ in(('fore','elbow',4.4),('elbow','wrist',2.7),('wrist','toe',2.1),('femur','tibia',6.4),('tibia','hock',3.4),('hock','heel',2.2)): seg[f'{a_}_{n}']=(J[f'{a_}_{n}'],J[f'{b_}_{n}']); rad[f'{a_}_{n}']=r_
    for a_ in('toe','heel'): seg[f'{a_}_{n}']=(np.add(J[f'{a_}_{n}'],[.8,0,-.6]),np.add(J[f'{a_}_{n}'],[4,0,-.8])); rad[f'{a_}_{n}']=1.8
names,W=skin(srf.P,seg,rad,lambda P:np.interp(P[:,2],[3,18,34],[.6,1.5,2.8]),side=2.); W=relax(body,W,12); bind(rig,body,names,W)
for o,q in parts: bind_part(rig,o,q,names,W,srf.P)
(out/'Joints.json').write_text(json.dumps({k:list(map(float,v)) for k,v in J.items()},indent=1),encoding='utf8')
preview('Kleintier',tx,dict(S_Haut=('T_Kleintier_C',0,0,.7),S_Haar=('T_KleintierHaar_M','B',1,.6),S_Auge=('T_KleintierAuge_C',0,0,.06),**(dict(S_Feder=('T_KleintierFeder_C','A',1,.6)) if hare else dict(S_Leuchte=('T_KleintierLeuchte_C','A',1,.4)))))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Kleintier.blend'),compress=True)
if shots: c=np.array([-14 if hare else -24,0,34 if hare else 44.]); D_=170 if hare else 260; views(Path(shots),'Kleintier_'+form,dict(Seite=(tuple(c+[20,-D_,14]),tuple(c),45),Vorn=(tuple(c+[D_*.85,-D_*.45,20]),tuple(c+[8,0,2]),45),Kopf=(tuple(HD+[46,-52,10]),tuple(HD+[4,0,4]),50)),size=(1000,800))
export(rig,'Kleintier_'+form,out,body); print('INFO fertig',form)
