"""Laufvogel after the concept picture "Vier wilde Hybriden im Nebelwald-3": horse head on a feathered runner with hooves, burning mane, long tail plumes.
blender -b --factory-startup -P Tools/Tiere/Laufvogel.py -- form=Flamme [bilder=<folder>] [schnell] -> Art/Laufvogel/<form>
Four forms share the bone names, so GroveLaufvogel.cpp moves them all: Flamme (the picture), Hengst (heavy), Nebel (tall and slender), Kueken (chick)."""
import sys, json; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Kern import *
arg=lambda k,d=None: next((a[len(k)+1:] for a in sys.argv if a.startswith(k+'=')),d); form=arg('form','Flamme'); shots=arg('bilder'); fast='schnell' in sys.argv
# legs, neck, neck girth, body girth, head: factors. tail: plumes per side, length. mane: strand length, count. pal: body, belly/face, legs, hoof, mane root, mane tip, plume, muzzle
F_=dict(
 Flamme=dict(leg=1.18,neck=1.04,thick=.94,body=.93,head=1.,tail=(5,128),mane=(44,620),ear=1.,band=0,pal=((232,224,210),(246,241,232),(176,140,112),(44,36,34),(196,46,14),(255,142,34),(26,25,31),(206,160,148))),
 Hengst=dict(leg=1.12,neck=.94,thick=1.32,body=1.12,head=1.10,tail=(7,100),mane=(34,860),ear=.85,band=1,pal=((70,50,40),(120,88,62),(58,46,42),(24,21,21),(222,178,98),(255,232,170),(196,150,92),(74,58,54))),
 Nebel=dict(leg=1.34,neck=1.24,thick=.80,body=.82,head=.92,tail=(4,152),mane=(30,520),ear=1.75,band=1,pal=((104,124,142),(186,204,212),(84,88,100),(36,40,50),(40,150,158),(170,240,226),(64,92,124),(120,118,132))),
 Kueken=dict(leg=.80,neck=.60,thick=1.0,body=.80,head=1.02,tail=(2,26),mane=(13,420),ear=1.05,band=0,pal=((204,166,112),(240,218,180),(170,130,100),(62,50,44),(206,104,44),(244,168,84),(120,86,58),(190,146,130))))
f=F_[form]; out=ROOT/'Art/Laufvogel'/form; tx=out/'Textures'; tx.mkdir(parents=True,exist_ok=True); rng=np.random.default_rng(17); PAL=[rgb(*c) for c in f['pal']]; BODY,PALE,LEG,HOOF,MA,MB,PLUME,NOSE=PAL
kl,kn,kt,kb,kh=[f[k] for k in('leg','neck','thick','body','head')]; H=124*kl; dz=H-124
# ---------------------------------------------------------------- joints
N0=np.array([48,0,140+dz+4*(kb-1)]); NP=[N0+np.array([a,0,b])*kn for a,b in((0,0),(15,21),(24,44),(30,66),(40,83))]; HD=NP[4]; h=lambda x,y,z:tuple(HD+np.array([x,y,z],float)*kh)
J=dict(root=(0,0,0),hips=(-22,0,130+dz),spine=(6,0,129+dz),chest=(32,0,132+dz),neck_1=NP[0],neck_2=NP[1],neck_3=NP[2],neck_4=NP[3],head=HD,jaw=h(9,0,-9),tail=(-52,0,134+dz))
par=dict(hips='root',spine='hips',chest='spine',neck_1='chest',neck_2='neck_1',neck_3='neck_2',neck_4='neck_3',head='neck_4',jaw='head',tail='hips'); nt,LT=f['tail']
LEGS={}
for s,n in((1,'l'),(-1,'r')):
    w=17*(.55+.45*kb); L=dict(femur=(-10,s*w,H),tibia=(9,s*(w+3.5),H*.735),hock=(-13,s*(w+1.5),H*.415),hoof=(-1,s*(w+.5),11*(.5+.5*kl))); LEGS[s]=L; J.update({k+'_'+n:v for k,v in L.items()}); par.update({'femur_'+n:'hips','tibia_'+n:'femur_'+n,'hock_'+n:'tibia_'+n,'hoof_'+n:'hock_'+n})
    J['ear_'+n]=h(1,s*6,11.5); par['ear_'+n]='head'; J['wing_'+n]=(30,s*25*kb,141+dz); par['wing_'+n]='chest'
    for i in range(nt):
        a=(i+.5)/nt; root=np.array([-58-2*a,s*(2+7*a),137+dz-5*a]); d=nz(np.array([-1,s*(.05+.34*a),.42-.5*a])); C=[root+d*(LT*(1-.12*a)*t)+np.array([0,0,-1])*(LT*.62*t**2.1) for t in(0,.33,.66)]
        for k in range(3): J[f'p{i}{k}_{n}']=C[k]; par[f'p{i}{k}_{n}']='tail' if k==0 else f'p{i}{k-1}_{n}'
MR=[np.array(p)+q for p,q in((h(2,0,12),0),(NP[3],[-9*kt,0,7*kt]),(NP[2],[-12*kt,0,6*kt]),(NP[1],[-15*kt,0,8*kt]),(NP[0],[-14,0,17*kt]))]; ML=f['mane'][0]; OWN=('head','neck_4','neck_3','neck_2','neck_1')
for i in range(5):
    for k in(0,1): J[f'mane{i}{k}']=MR[i]+np.array([-.93,0,.30-.5*k])*ML*.42*k; par[f'mane{i}{k}']=OWN[i] if k==0 else f'mane{i}0'
clear()
# ---------------------------------------------------------------- body
top=HD[2]+40*kh; F=Field((-84,-48,-2),(HD[0]+66*kh,48,top),.62 if not fast else .95); zc=130+dz; b=kb
F.ball((26,0,zc),(33*b**.5,25.5*b,31*b),k=1); F.ball((-2,0,zc-1),(40,27*b,29.5*b),12); F.ball((-28,0,zc+2),(29,23.5*b,25*b),12); F.limb([(-44,0,zc+5,15*b),(-64,0,zc+8,7*b)],9)
r=[27*kt,18*kt,13.4*kt,11.6*kt,11.4*kt**.7]; F.limb([(28,0,zc+4,29*b)]+[(*p,q) for p,q in zip(NP,r)],10)
F.ball(h(7,0,1.5),np.array((15.5,9.6,12.2))*kh,8); F.limb([(*h(8,0,2),9.4*kh),(*h(24,0,-4.6),7.2*kh),(*h(40,0,-12),5.9*kh),(*h(48,0,-15.6),6.3*kh)],5*kh,flat=.80); F.limb([(*h(5,0,-10),7.4*kh),(*h(22,0,-13.4),4.4*kh),(*h(38,0,-19.4),3.4*kh),(*h(46,0,-22.6),3.7*kh)],4*kh,flat=.86); F.ball(h(24,0,0),np.array((14,4.2,4.6))*kh,5,rot=-24)
for s in(1,-1):
    F.ball(h(7,s*5.4,-7.4),np.array((11.5,4.6,10))*kh,5,rot=-16); F.ball(h(15.5,s*7.2,5.6),np.array((6.4,2.6,2.8))*kh,2.6,rot=-22,yaw=-s*13); F.ball(h(16.8,s*8.9,2.7),np.array((3.5,2.5,2.5))*kh,.9,cut=True,rot=-20); F.limb([(*h(24,s*6.6,-5),1.3*kh),(*h(38,s*4.7,-9.5),.9*kh)],2.4,cut=True)
    F.ball(h(48.6,s*4.9,-12.2),np.array((3.0,2.2,1.6))*kh,2.2); F.ball(h(49.8,s*5.4,-12.8),np.array((2.6,1.9,1.5))*kh,.8,cut=True,rot=-48); F.limb([(*h(54,s*2.0,-20.6),.7*kh),(*h(44,s*5.2,-19.0),.8*kh),(*h(33,s*6.0,-15.2),.5*kh)],1.0,cut=True)
    L=LEGS[s]; fe,ti,ho,hf=[np.array(L[k],float) for k in('femur','tibia','hock','hoof')]; m=.62+.38*b
    F.ball(fe+[3,-s*1,-9],np.array((23,13.5,27))*m,9,rot=12); F.limb([(*(fe+[2,0,-8]),16.5*m),(*ti,11.4*m),(*(ti*.55+ho*.45),7.2*m),(*(ti*.18+ho*.82),4.7*m)],7); F.limb([(*ho,5.3*m),(*(ho*.72+hf*.28),4.1*m),(*(ho*.25+hf*.75),4.0*m),(*(hf+[0,0,3]),5.0*m)],2.6); F.ball(ho+[-3.4,0,1.5],np.array((4.4,3.6,5.6))*m,2.4)
    for k in(-1,1):
        y=hf[1]+k*3.7*m; F.limb([(hf[0]+1,y,9*m,4.1*m),(hf[0]+6.5*m,y+k*.3,4.4*m,4.7*m),(hf[0]+11*m,y+k*.2,1.6*m,3.0*m)],1.3); F.limb([(hf[0]-5.5*m,y,14.5*m,1.9*m),(hf[0]-8.5*m,y+k*.6,10.*m,1.3*m)],1.4)
F.D=np.maximum(F.D,(0-F.ax[2])[None,None,:]); body=F.object('Koerper','L_Haut',26000 if not fast else 12000,3); srf=Surface(body)
# ---------------------------------------------------------------- feathers and strands: one card, both sides visible
CELL=dict(down=0,plume=1,band=2,covert=3); feathers=Part(); hair=Part()
def blade(part,C,side,w,col,at,cell=None,strand=None,cup=.16,normal=None,nv=3):
    """C centre line, side vectors, half widths w along it. cell: feather atlas, strand: column of the hair sheet"""
    nu=len(C); v=np.linspace(-1,1,nv); T=nz(np.gradient(C,axis=0)); up=nz(np.cross(T,side)); up=up*np.sign((up*(normal if normal is not None else [0,0,1])).sum(1).mean() or 1); V=C[:,None]+side[:,None]*(w[:,None]*v)[...,None]+up[:,None]*(cup*w[:,None]*(1-v**2))[...,None]; u=np.linspace(0,1,nu)[:,None]; U=np.stack(np.broadcast_arrays((CELL[cell]+.5+.46*v[None])*.25,.98-.96*u) if cell else np.broadcast_arrays((strand+.5+.5*v[None])*.25,.5+.5*(1-u)),-1)
    n=part.n; part.add(V,grid(nu,nv),U,np.repeat(np.broadcast_to(col,(nu,3)),nv,0),normal=nz((normal if normal is not None else up.mean(0))+0.),at=None if isinstance(at,list) else at)
    if isinstance(at,list): part.at[n:]=[a for a in at for _ in range(nv)]
legz=lambda P:np.interp(P[:,2],[H*.50,H*.66],[0,1])
# place along neck and head: below zero on the neck, 0 at the poll, 49 at the nostrils
SP=np.vstack([curve([NP[0]-[26,0,16]]+NP,60),HD+(np.array(h(47,0,-16.5))-HD)*np.linspace(.03,1,34)[:,None]]); SA=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(SP,axis=0),axis=1))]); SA=(SA-SA[59])/kh
def hx(P):
    P=np.asarray(P,float); r=np.empty(len(P))
    for i in range(0,len(P),100000): r[i:i+100000]=SA[((P[i:i+100000,None]-SP[None])**2).sum(2).argmin(1)]
    return r
neckw=lambda P:ss(N0[2]-6,N0[2]+16*kn,P[:,2])*ss(30,48,P[:,0])
def flow(P):
    x,y,z=P.T; w=neckw(P)[:,None]; g=np.stack([-np.ones_like(x),.10*np.sign(y),-.34*np.ones_like(x)],1); g=g*(1-w)+w*np.stack([-.45+0*x,.08*np.sign(y),-1.+0*x],1); l=(ss(H*.95,H*.68,z)*(np.abs(y)>7))[:,None]; g=g*(1-l)+l*np.stack([-.35+0*x,0*x,-1.+0*x],1); return nz(g)
def size(P,n): return np.interp(hx(P),[-46,-16,2,14],[1,.62,.36,.26])*np.where(neckw(P)>0,1-.34*neckw(P),1)*np.interp(P[:,2],[H*.42,H*.62],[.52,1])*(15.5*(.6+.4*kb))
want=lambda P,n:legz(P)*ss(3,15,18-hx(P)-3*lattice(P*.5,6))*(P[:,0]>-70)
p,nn,fl,Ls=srf.spread(want,size,flow,34000 if not fast else 16000,.30,.52); print('INFO feathers',len(p))
belly=lambda P,n:ss(.0,-.75,n[:,2])*(P[:,2]>H*.7)
for i in range(len(p)):
    l=Ls[i]*rng.uniform(.95,1.25); up=nn[i]; t=nz(fl[i]+up*.12+.10*rng.normal(0,1,3)); u=np.linspace(0,1,5)[:,None]; C=p[i]-up*.6+t*l*u+up*(l*(.12*u-.16*u**2)); sd=np.repeat(nz(np.cross(up,t))[None],5,0); w=l*.36*np.array([.45,.9,1,.92,.45]); k=lattice(p[i:i+1]*.05,4)[0]
    c=mix(BODY,PALE,float(belly(p[i:i+1],nn[i:i+1])[0]*.8+.5*neckw(p[i:i+1])[0]*(form!='Hengst')+.25*rng.random()))
    if form=='Kueken': c=mix(c,rgb(112,78,50),float(ss(.62,.9,np.sin(p[i,2]*.42+4*k))*ss(.1,.6,up[2]+.4)*(p[i,0]<48))*.8)
    if form=='Nebel': c=mix(c,rgb(40,58,78),float(ss(.45,.8,k)*ss(-.1,.5,up[2]))*.75)
    if form=='Hengst': c=mix(c,rgb(150,108,66),float(ss(.55,.8,k))*.45)
    blade(feathers,C,sd,w,np.outer(np.interp(u[:,0],[0,1],[.80,1.16]),c)*rng.uniform(.92,1.10),tuple(p[i]),'down' if form=='Kueken' or rng.random()<.7 else 'covert',normal=up)
# ---- small folded wings: three rows of quills
for s,n in((1,'l'),(-1,'r')):
    for row,(cnt,l0,l1,z0) in enumerate(((9,46,34,-7),(8,33,25,0),(7,22,17,6))):
        for i in range(cnt):
            a=(i+.5)/cnt; l=(l0+(l1-l0)*a)*(.55+.45*kb)*(.55 if form=='Kueken' else 1)*rng.uniform(.95,1.05); x=30-36*a*(1-.12*row); z=zc+z0+13*a*(1 if row==0 else .6); q=np.array([x,0,z]); i0=np.argmin(np.linalg.norm(srf.P*[1,.12,1]-q,axis=1)+99*(srf.P[:,1]*s<6)); root=srf.P[i0]+srf.N[i0]*(1.2+1.5*(2-row)*.4+row*1.3); t=nz(np.array([-1,s*.10,-.20+.10*row])); u=np.linspace(0,1,8)[:,None]; C=root+t*l*u+np.array([0,-s*.10,.10])*l*u**2; sd=np.repeat(nz(np.cross(srf.N[i0],t))[None],8,0); w=l*.135*np.array([.5,.85,1,1.04,1.02,.94,.72,.2]); c=mix(mix(BODY,PALE,.35),PLUME,(.55 if form!='Flamme' else .10)*(1-row*.35))
            blade(feathers,C,sd,w,np.outer(np.interp(u[:,0],[0,.6,1],[.78,1.10,1.14]),c)*rng.uniform(.93,1.08),f'wing_{n}','covert',normal=srf.N[i0])
# ---- tail: coverts on the stump, long plumes on their bone chains
for i in range(34):
    a=rng.uniform(0,math.tau); y,z=math.cos(a),math.sin(a); root=np.array([-56-5*rng.random(),y*6.*b,zc+6+z*6*b]); t=nz(np.array([-1,y*.42,z*.34+.10])); l=rng.uniform(26,40)*(.5 if form=='Kueken' else 1); u=np.linspace(0,1,7)[:,None]; C=root+t*l*u+np.array([0,0,-1])*l*.34*u**2; sd=np.repeat(nz(np.cross(np.array([0,y,z+.01]),t))[None],7,0); blade(feathers,C,sd,l*.13*np.array([.5,.9,1,1,.9,.65,.15]),np.outer(np.interp(u[:,0],[0,1],[.7,1.05]),mix(BODY,PALE,rng.random()*.8))*rng.uniform(.88,1.06),'tail','covert')
for s,n in((1,'l'),(-1,'r')):
    for i in range(nt):
        for twin in range(2):
            K=np.array([J[f'p{i}{k}_{n}'] for k in range(3)]); K=np.vstack([K,2*K[2]-K[1]+[0,0,-.16*LT]]); N=18; C=curve(K,N)+np.array([0,s*(1.8 if twin else -1.2),1.6 if twin else 0])*np.linspace(0,1,N)[:,None]*2.2; t=np.linspace(0,1,N); C=K[0]+(C-K[0])*(1 if not twin else .86); T=nz(np.gradient(C,axis=0)); sd=nz(np.cross(T,np.array([0,-s*.55*(1-2*twin*.35),1.]))); w=(1.6+(5.6 if nt>2 else 3.)*ss(.05,.62,t))*np.sqrt(np.clip(1-((t-.62)/.385).clip(0)**2.2,0,1))+.15; q=t*3; at=[(f'p{i}{min(int(k),2)}_{n}',f'p{i}{min(int(k)+1,2)}_{n}',round(1-float(ss(.1,.9,k-int(k))),2)) for k in np.minimum(q,2.6)]
            at[0]=('tail',f'p{i}0_{n}',.6); sheen=mix(PLUME,PLUME*1.5+rgb(8,14,34),ss(.2,.9,t)); blade(feathers,C,sd,w,sheen*rng.uniform(.85,1.12),at,'band' if f['band'] else 'plume',cup=.10,nv=5)
# ---- mane: long strands from the poll to the withers
line=curve(MR,60); own=np.linspace(0,4,60); count=f['mane'][1] if not fast else f['mane'][1]//2
for i in range(count):
    g=rng.random()**.92; j=int(g*59); c0=line[j]; o=own[j]; q=c0+[2,0,-4*kt]; i0=np.argmin(np.linalg.norm(srf.P-(q+[0,rng.normal(0,2.6*kt),0]),axis=1)); root=srf.P[i0]-srf.N[i0]*.8; l=ML*rng.uniform(.55,1.2)*np.interp(g,[0,.12,.8,1],[.62,1,1,.6]); lift=rng.uniform(.05,.75); d=nz(np.array([-1,rng.normal(0,.22),lift])); u=np.linspace(0,1,7)[:,None]; wave=np.array([.25,.0,1.])*np.sin(u*rng.uniform(3,6)+rng.uniform(0,6))*l*.055*u; C=root+d*l*u+wave+np.array([-.15,0,-.62])*l*u**1.9; sd=nz(np.cross(np.gradient(C,axis=0),np.array([0,1.,.25*rng.normal()]))); w=np.array([.7,1,1.1,1.05,.9,.65,.3])*rng.uniform(1.9,3.4)*(.6+.4*ML/44); m=int(round(o)); at=[(OWN[m],f'mane{m}0',1.),(OWN[m],f'mane{m}0',.55),(f'mane{m}0',f'mane{m}1',.95),(f'mane{m}0',f'mane{m}1',.7),(f'mane{m}0',f'mane{m}1',.4),(f'mane{m}0',f'mane{m}1',.12),(f'mane{m}0',f'mane{m}1',.0)]
    tone=rng.random(); col=mix(MA,MB,ss(0,1.05,u[:,0]*.75+.45*tone-.12))*rng.uniform(.75,1.12); blade(hair,C,sd,w,col,at,None,rng.integers(4),cup=.3,normal=nz(srf.N[i0]*.6+[0,0,.5]))
# ---- forelock, cheek and hoof tufts
for i in range(46 if form!='Kueken' else 26): x=rng.uniform(1,8); root=np.array(h(x,rng.normal(0,1.8),12.2-.25*x)); d=nz(np.array([.85,rng.normal(0,.16),.16])); l=ML*rng.uniform(.25,.42); u=np.linspace(0,1,7)[:,None]; C=root+d*l*u+np.array([.1,0,-.8])*l*u**2; blade(hair,C,np.repeat([[0.,1,0]],7,0),np.array([.7,1,1.1,1,.9,.6,.2])*1.7,mix(MA,MB,.2+.6*u[:,0])*rng.uniform(.8,1.1),'head',None,rng.integers(4),cup=.3)
if form in('Hengst','Flamme'):
    for s,n in((1,'l'),(-1,'r')):
        for i in range(60 if form=='Hengst' else 22): a=rng.uniform(0,math.tau); hf=np.array(LEGS[s]['hoof']); root=hf+[3.4*math.cos(a),3.4*math.sin(a),rng.uniform(4,9)]; l=rng.uniform(7,12); u=np.linspace(0,1,5)[:,None]; C=root+np.array([math.cos(a)*.35-.15,math.sin(a)*.35,-.85])*l*u; blade(hair,C,np.repeat([[-math.sin(a),math.cos(a),0]],5,0),np.array([.9,1.1,1.1,.9,.5])*1.4,(MB if form=='Hengst' else PALE)*rng.uniform(.5,.8),f'hock_{n}',None,rng.integers(4),cup=.2)
# ---------------------------------------------------------------- ears and eyes
ear=Part(); eu,ev=np.linspace(0,1,12),np.linspace(-1,1,7)
for s,n in((1,'l'),(-1,'r')):
    d=nz(np.array([-.10,s*.34,1.])); front=nz(np.array([.80,s*.60,0])); sd=nz(np.cross(d,front)); front=np.cross(sd,d); U,Vv=np.meshgrid(eu,ev,indexing='ij'); W=(3.5*kh*np.sin(np.pi*np.clip(eu,0,1)**.7*.97+.05)**.85+1.1*np.exp(-eu*7))[:,None]; q=np.array(h(1,s*5.8,10.)); c=q+d*(16*kh*f['ear']**.8*U[...,None])+sd*(W*np.sin(Vv*1.3)/np.sin(1.3))[...,None]+front*(W*(1-np.cos(Vv*1.3))-1.2*np.sin(np.pi*U))[...,None]
    inner=mix(NOSE*.8,PALE*.8,ss(.4,1,np.abs(Vv).ravel())); ear.add(c,grid(12,7),np.stack([U,Vv],-1),inner,at='ear_'+n); ear.add(c-front*(.7*(1-Vv**2)*(1-U)+.12)[...,None],[k[::-1] for k in grid(12,7)],np.stack([U,Vv],-1),mix(BODY,PALE,.5),at='ear_'+n)
    if f['ear']>1.3:
        for k in range(5): l=rng.uniform(24,36); u=np.linspace(0,1,8)[:,None]; C=q+d*9+nz(np.array([-.75,s*.25,.9+.2*rng.normal()]))*l*u+np.array([-.5,0,-.3])*l*u**2; blade(feathers,C,np.repeat([[0.,1.,0.]],8,0)*1.,np.array([.3,.7,1,1.1,1.1,1.,.7,.2])*2.1,np.outer(.7+.4*u[:,0],mix(MA,MB,.6)),'ear_'+n,'plume')
ears=ear.make('Ohren','L_Horn'); eye=Part(); [ball(eye,h(15.9,s*6.9,2.7),(.36,s*.93,.06),3.15*kh,at='head') for s in(1,-1)]; eyes=eye.make('Augen','L_Auge')
fe_=feathers.make('Federn','L_Feder',True); ha_=hair.make('Haar','L_Haar',True)
# ---------------------------------------------------------------- textures
def hide(P,n):
    x,y,z=P.T; q=hx(P); k1=lattice(P*.12,1); k2=lattice(P*.6,2); k3=lattice(P*2.2,3); c=mix(np.broadcast_to(BODY*.9,P.shape),PALE,ss(-14,4,q)*(.95 if form!='Hengst' else .35)); c=mix(c,BODY*.72,.35*k1)
    leg=ss(H*.55,H*.42,z)*(z<H*.6); scale=np.abs(np.sin(z*1.15+1.2*np.sin(np.arctan2(y-np.sign(y)*17,x)*2)))**.5; c=mix(c,LEG*(.70+.42*scale[:,None]*(.6+.6*k2[:,None])),leg); hoofz=12.5*(.62+.38*b)*.86; hf=ss(hoofz+1.2,hoofz-1.2,z+1.4*(k2-.5)); c=mix(c,HOOF*(.75+.6*lattice(P*[1,1,3.4],5))[:,None],hf)
    snout=ss(31,43,q); c=mix(c,NOSE,snout*.9); hp=(P-HD)/kh; no=ss(1.25,.7,np.sqrt(((hp[:,0]-50)/2.7)**2+((np.abs(hp[:,1])-5.2)/2.2)**2+((hp[:,2]+12.9)/1.7)**2)); c=mix(c,rgb(38,22,22),no); e=np.sqrt(((hp[:,0]-16.8)/5.4)**2+((hp[:,2]-2.7)/3.2)**2)+np.where(np.abs(hp[:,1])<4.5,9,0)+np.where(q<-4,9,0); c=mix(c,rgb(26,20,20),ss(1.15,.62,e)*.95)
    if form=='Hengst': c=mix(c,rgb(232,220,200),ss(2.6,1.4,np.abs(hp[:,1]))*ss(8,14,q)*ss(40,30,q)*(n[:,2]>.2)*.9)
    if form=='Nebel': c=mix(c,rgb(52,74,96),ss(.5,.72,k1)*ss(-2,8,q)*ss(34,22,q)*.7)
    hgt=.10*k3+.12*k2+.35*lattice(np.stack([P[:,0]*1.1,P[:,1]*5,P[:,2]*5],1),8)+.6*leg*scale*(1-hf); return np.clip(c*(.94+.10*k3)[:,None],0,1),hgt,np.clip(.72-.30*snout-.22*hf,.2,1)
body_paint(body,tx,'Laufvogel',2048 if not fast else 1024,hide,1.7)
def atlas(N=1024):
    v,u=np.mgrid[0:N,0:N]/N; cu=u*4; col=np.floor(cu).astype(int); q=np.clip((cu%1-.5)/.46,-1,1); w=np.clip((.98-v)/.96,0,1); m=np.abs(q); P=lambda a,b,k:lattice(np.stack([a,b,0*a+k],-1).reshape(-1,3),7).reshape(N,N); slope=w*34-m*np.choose(col,[7,9,9,8]); barb=P(slope*4.4,q*2+col*9,1.); fine=P(slope*12,q*5+col*9,3.); shaft=np.exp(-(q/(.05*(1.1-w)+.008))**2)
    s=.80+.22*barb+.10*fine; s=np.where(col==0,s*(.86+.18*ss(.2,.9,w)),s); s=np.where(col==2,s*(1-.68*ss(.35,.6,.5+.5*np.sin(w*30+2.2*m+1.2*P(w*9,q*2,5.)))*ss(.12,.3,w)),s); s=np.where(col==3,s*(1-.40*np.exp(-((m-.80)/.12)**2)),s); s=s+shaft*.22*(col!=0)
    split=P(w*15,np.sign(q)*3+col*5.,8.); depth=np.choose(col,[.42,.16,.14,.16]); A=1-ss(-.03,.03,m-(1-(depth+.30*ss(.60,.82,split))*(.30+.7*fine))); A=np.maximum(A,(shaft>.45)*1.); A=np.where((col==0)&(w>.72),A*ss(1.02,.86,w+.34*fine),A); C=np.repeat(np.clip(s,0,1)[...,None],3,2); save(tx,'T_LaufvogelFeder_C',np.concatenate([C,A[...,None]],2)); save(tx,'T_LaufvogelFeder_N',bump(.5*barb+.3*fine+.8*shaft,1.3))
atlas(); hair_sheet(tx,'T_LaufvogelHaar_M',512 if fast else 1024)
N=256; v,u=np.mgrid[0:N,0:N]/N; r=np.hypot(u-.5,v-.5)*2; k=lattice(np.stack([np.arctan2(v-.5,u-.5)*12,r*3,0*r],-1).reshape(-1,3),2).reshape(N,N); iris=dict(Flamme=(120,62,24),Hengst=(196,120,30),Nebel=(90,200,190),Kueken=(74,44,26))[form]; c=mix(np.broadcast_to(rgb(24,16,14),(N,N,3)),rgb(*iris)*(.5+.8*k)[...,None],ss(.74,.66,r)); c=mix(c,rgb(3,3,4),ss(1.05,.9,np.hypot((u-.5)/.21,(v-.5)/.13))); save(tx,'T_LaufvogelAuge_C',c)
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg={}; rad={}
for a_,b_,r_ in(('hips','spine',26*b),('spine','chest',28*b),('chest','neck_1',27*b),('neck_1','neck_2',20*kt),('neck_2','neck_3',14*kt),('neck_3','neck_4',12*kt),('neck_4','head',11*kt)): seg[a_]=(J[a_],J[b_]); rad[a_]=r_
seg['tail']=((-50,0,zc+5),(-64,0,zc+8)); rad['tail']=9; seg['head']=(h(4,0,2),h(45,0,-14)); rad['head']=9*kh; seg['jaw']=(h(16,0,-14),h(41,0,-21)); rad['jaw']=3.4*kh
for s,n in((1,'l'),(-1,'r')):
    L=LEGS[s]; m=.62+.38*b; seg['femur_'+n]=(L['femur'],L['tibia']); rad['femur_'+n]=15*m; seg['tibia_'+n]=(L['tibia'],L['hock']); rad['tibia_'+n]=9*m; seg['hock_'+n]=(L['hock'],np.add(L['hoof'],[0,0,3])); rad['hock_'+n]=4.6*m; seg['hoof_'+n]=(np.add(L['hoof'],[1,0,-2]),np.add(L['hoof'],[9*m,0,-7])); rad['hoof_'+n]=5*m
names,W=skin(srf.P,seg,rad,lambda P:np.interp(P[:,2],[8,H*.45,H*.8],[1.3,2.6,6.])); W=relax(body,W,14); bind(rig,body,names,W)
for o,q in((fe_,feathers),(ha_,hair),(ears,ear),(eyes,eye)): bind_part(rig,o,q,names,W,srf.P)
(out/'Joints.json').write_text(json.dumps({k:list(map(float,v)) for k,v in J.items()},indent=1),encoding='utf8')
preview('Laufvogel',tx,dict(L_Haut=('T_Laufvogel_C',0,0,.7),L_Feder=('T_LaufvogelFeder_C','A',1,.7),L_Haar=('T_LaufvogelHaar_M','B',1,.6),L_Horn=(None,0,1,.6),L_Auge=('T_LaufvogelAuge_C',0,0,.06)))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Laufvogel.blend'),compress=True)
if shots: c=np.array([-5,0,(HD[2]+20)*.5]); D_=HD[2]*2.6; views(Path(shots),'Laufvogel_'+form,dict(Seite=(tuple(c+[30,-D_,10]),tuple(c),45),Vorn=(tuple(c+[D_*.8,-D_*.55,30]),tuple(c+[10,0,0]),45),Kopf=(tuple(HD+np.array([95,-120,20])*kh),tuple(HD+np.array([8,0,-6])*kh),60)),size=(1000,800))
export(rig,'Laufvogel_'+form,out,body); print('INFO fertig',form)
