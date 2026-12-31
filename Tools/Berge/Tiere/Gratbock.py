"""Gratbock: ibex with horns that grow into amethyst. Skeleton names and joints of Velis, so GroveVelis.cpp can pose it.
blender -b --factory-startup -P Tools/Berge/Tiere/Gratbock.py -> Art/Berge/Tiere/Gratbock"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Bergkern import *
out,tx=folder('Gratbock'); rng=np.random.default_rng(21)
J=dict(root=(0,0,0),hips=(-44,0,118),spine=(-12,0,119),chest=(24,0,119),neck_1=(55,0,126),neck_2=(66,0,143),head=(77,0,161),jaw=(83,0,158),tail=(-66,0,120))
par=dict(hips='root',spine='hips',chest='spine',neck_1='chest',neck_2='neck_1',head='neck_2',jaw='head',tail='hips')
VEIL=dict(c=[(-70,0,121),(-76,0,122),(-82,0,121),(-87,0,118),(-92,0,113)],l=[(-66,7,116),(-71,10,103),(-73.5,12,90),(-75,13,77),(-76,13.5,64)]); VEIL['r']=[(x,-y,z) for x,y,z in VEIL['l']]
for s,n in sides():
    J.update({'ear_'+n:(75.5,s*7.5,167),'scapula_'+n:(45,s*10,128),'fore_'+n:(45,s*13,97),'knee_'+n:(53,s*13,54),'cannon_'+n:(51.5,s*13,17),'hoof_'+n:(56,s*13,9),'femur_'+n:(-45,s*9,117),'tibia_'+n:(-33,s*14,91),'hock_'+n:(-63,s*13,56),'pastern_'+n:(-55,s*13,17),'toe_'+n:(-50.5,s*13,9)})
    par.update({f'ear_{n}':'head',f'scapula_{n}':'chest',f'fore_{n}':f'scapula_{n}',f'knee_{n}':f'fore_{n}',f'cannon_{n}':f'knee_{n}',f'hoof_{n}':f'cannon_{n}',f'femur_{n}':'hips',f'tibia_{n}':f'femur_{n}',f'hock_{n}':f'tibia_{n}',f'pastern_{n}':f'hock_{n}',f'toe_{n}':f'pastern_{n}'})
for c in 'clr':
    for i in range(4): J[f'veil_{c}{i+1}']=VEIL[c][i]; par[f'veil_{c}{i+1}']='tail' if i==0 else f'veil_{c}{i}'
clear()
# ---------------------------------------------------------------- body
F=Field((-86,-28,8),(116,28,184),.5)
F.ball((36,0,109),(28,16.5,25),k=1); F.ball((6,0,110),(37,17.5,21),12,rot=3); F.ball((-22,0,114),(28,15.5,17.5),12); F.ball((-46,0,116),(20,15,17.5),10); F.ball((30,0,131),(24,8.5,8),12)
F.limb([(52,0,133,8),(24,0,134,8),(-12,0,130.5,7),(-42,0,131,7),(-61,0,124,6)],10); F.ball((58,0,108),(13,11.5,18),10); F.ball((43,0,97),(20,10,11),9); F.limb([(-62,0,124,5),(-71,0,122,3.4),(-80,0,122,2.4)],4)
F.limb([(48,0,122,17),(57,0,132,14.5),(65,0,145,11.2),(72.5,0,156,9),(77,0,161,8)],8,.80); F.limb([(60,0,115,9),(67,0,132,7),(75,0,150,5.4)],7,.85)
F.ball((80.5,0,163.4),(10.4,8.3,8.6),6); F.ball((80,0,157.5),(8.6,6.4,6.8),6)
F.limb([(85.5,0,163.2,7.1),(93,0,160.4,6.0),(100,0,156.4,5.0),(104.6,0,153.0,4.2)],5,.80); F.limb([(83,0,155.8,4.6),(92,0,153.2,3.6),(101,0,150.0,2.9)],3.4,.9); F.ball((105.8,0,152.6),(3.6,4.1,3.5),2.8,rot=-28)
def face(s):
    F.ball((87.4,s*5.9,165.4),(5.8,2.9,3.6),3.4,rot=-24); F.ball((85,s*5.6,158.6),(7,2.5,4.6),4.5,rot=-26); F.limb([(80,s*4.2,169.5,4.2),(78,s*4.8,173,3.7)],3)
    F.ball((88.9,s*8.2,163.6),(3.3,2.5,2.6),1.3,cut=True,rot=-18); F.limb([(92.4,s*6.4,161.6,.5),(95.5,s*5.4,159.4,.4)],1.2,cut=True)
    F.ball((108,s*2.7,153.6),(1.5,1.1,.8),.9,cut=True,rot=38,yaw=s*30); F.limb([(107,s*1.6,150,.38),(100.5,s*3.6,151.8,.38),(94.5,s*4.8,154.2,.3)],.8,cut=True)
def side(s):
    F.ball((45,s*10.6,118),(12,7,18.5),8,rot=14); F.ball((40,s*12,104),(11,6,10),7)
    F.limb([(45,s*12.6,103,8.4),(46.5,s*13,92,6.6),(50,s*13,74,4.9),(52.4,s*13,59,3.9)],5,.86); F.ball((53.2,s*13,55),(4.2,3.7,5.2),2.6); F.limb([(52.6,s*13,50,3.3),(52,s*13,34,2.8),(51.4,s*13,20,3.0)],2.4); F.ball((51.2,s*13,17.4),(3.7,3.5,3.8),2.4); F.limb([(51.6,s*13,17,3.0),(55.2,s*13,10,3.2)],2.2)
    F.ball((-46,s*9.4,111),(17,8,20),9,rot=-22); F.ball((-39,s*12,99),(13,6.8,15.5),8,rot=-38); F.ball((-55,s*9.6,106),(10,6.4,17),8,rot=20)
    F.limb([(-35,s*13.4,96,8.4),(-42,s*13.4,83,7.4),(-52.5,s*13.2,68,5.2),(-60.5,s*13,58.5,3.8)],6,.78); F.limb([(-54,s*12.8,86,5.4),(-60,s*12.9,71,3.3),(-65.4,s*13,60,2.3)],5,.7); F.ball((-64,s*13,58.5),(4.4,3.2,5),2.6,rot=25); F.limb([(-63,s*13,55,3.4),(-59.5,s*13,37,2.8),(-55.8,s*13,20,3.1)],2.6); F.ball((-55.3,s*13,17.4),(3.8,3.5,3.9),2.4); F.limb([(-55,s*13,17,3.0),(-51.4,s*13,10,3.2)],2.2)
for s in(1,-1): side(s); face(s)
F.D=np.maximum(F.D,(9.-F.ax[2])[None,None,:]); body=F.object('Koerper','B_Fell',26000)
G=Field((-62,-20,0),(68,20,13.4),.33)
for s in(1,-1):
    for x in(55.6,-50.9):
        for d in(1,-1): G.limb([(x-.6,s*13+d*1.4,10.6,2.2),(x+3.0,s*13+d*2.0,2.9,2.7),(x+5.6,s*13+d*1.6,1.4,1.5)],1.2,.76); G.limb([(x-2,s*13+d*1.8,2.9,2.4),(x+3,s*13+d*2.0,2.4,2.4)],1.6,.74); G.limb([(x-5.4,s*13+d*2.,13,.9),(x-6,s*13+d*2.1,11,.7)],.5)
G.D=np.maximum(G.D,(.15-G.ax[2])[None,None,:]); hoof=G.object('Hufe','B_Huf',3600,1)
# ---------------------------------------------------------------- horns: ridged beam, then crystal
horn=Part(); kris=Part()
for s,n in sides():
    M=np.array([1,s,1.]); P=curve(np.array([(81.5,3.9,163.5),(79.6,5.2,180),(72.5,8.4,198),(59,12.8,212),(41,18,219),(21,23,217),(5,27.5,206),(-5,31,192)])*M,150); k=int(150*.60); q=np.linspace(0,1,150); rad=np.interp(q,[0,.05,.3,.6,.85,1],[5.3,5.3,4.6,3.5,2.0,.25]); saw=(q[:k]*19)%1
    # knobs on the front of the beam, as on a real ibex
    ridge=np.exp(-((saw-.5)/.20)**2); A=P[:k]; T=nz(np.gradient(A,axis=0)); up=nz(np.cross(T,np.array([0,1.,0]))*1.); up=np.where(up[:,2:]<0,-up,up); sd=np.cross(T,up); a=np.linspace(0,2*np.pi,15); fr=np.clip(np.cos(a),0,1)**.7
    V=A[:,None]+(rad[:k,None]*(1.05+.0*fr[None]+.34*ridge[:,None]*fr[None]+.06*ridge[:,None]))[...,None]*np.cos(a)[None,:,None]*up[:,None]+(rad[:k,None]*(.78+.10*ridge[:,None]))[...,None]*np.sin(a)[None,:,None]*sd[:,None]
    U=np.stack(np.broadcast_arrays(np.linspace(0,1,15)[None],q[:k,None]/.60),-1); c=mix(const(rgb(196,180,180),A),rgb(170,150,226),ss(.42,.60,q[:k])); G_=grid(k,15); t0=(V[1,1]-V[0,0]); outward=np.dot(np.cross(V[1,0]-V[0,0],V[0,1]-V[0,0]),V[0,0]-A[0])>0; horn.add(V,G_ if outward else [f[::-1] for f in G_],U,np.repeat(c,15,0)*np.repeat(.78+.30*ridge,15)[:,None],at='head')
    idx=np.linspace(k-9,149,13).astype(int); crystal_horn(kris,P[idx],rad[idx]*1.10,'head',rng,.15)
    for j in range(11): i=int(rng.integers(k-22,k+14)); T1=nz(P[i+1]-P[i]); o=nz(np.cross(T1,rng.normal(0,1,3))); crystal(kris,P[i]+o*rad[i]*.55,T1*1.1+o*.8,rng.uniform(6,13),rng.uniform(1.,1.7),'head',rng,mix(AMETHYST,PALE,rng.random()*.5))
horns=horn.make('Horn','B_Horn')
# ---------------------------------------------------------------- coat
def flow(P):
    x,y,z=np.asarray(P,float).T; leg=1-ss(62,96,z); head=ss(74,84,x)*(z>146); neck=ss(48,62,x)*ss(112,130,z)*(1-head); flank=ss(4,13,np.abs(y))*ss(132,118,z); f=np.array([-1,0,-.25])*np.ones((len(x),1)); w=lambda f,m,d:mix(f,np.broadcast_to(np.array(d,float),f.shape),m); f=w(f,flank,(-.45,0,-1)); f=w(f,leg,(-.12,0,-1)); f=w(f,neck,(-.45,0,-.95)); return nz(w(f,head,(-.93,0,.30)))
def coat(P):
    x,y,z=np.asarray(P,float).T; a=np.abs(y); n1=lattice(P*.09,3); n2=lattice(P*.35,5); c=mix(const(rgb(186,184,200),P),rgb(232,230,240),ss(.25,.8,n1)); c=mix(c,rgb(120,116,140),ss(6,1.5,a)*ss(120,128,z)*(x<62)*.75); c=mix(c,rgb(146,142,166),ss(112,98,z+8*(n2-.5))*.45)
    leg=ss(88,66,z+8*(n1-.5)); c=mix(c,rgb(62,56,76),leg*.92); c=mix(c,rgb(206,202,216),leg*ss(1.,-2.,a-12.6)*ss(26,40,z)*.6); c=mix(c,rgb(34,30,44),ss(22,13,z)*.8)
    hd=ss(72,79,x)*(z>146); c=mix(c,rgb(168,162,184),hd*.6); br=hd*ss(4.6,1.4,a)*(z>160.5-(x-86)*.56); c=mix(c,rgb(88,78,104),br*.85); c=mix(c,rgb(238,234,242),hd*ss(98,103,x)*.7); c=mix(c,rgb(112,100,134),hd*np.exp(-(((x-94)*.5+(z-160)+.0)/2.4)**2)*(a>3.4)*.75)
    e=np.sqrt(((x-88.8)/4.8)**2+((z-163.6)/3.7)**2); eye=(a>4.5)*hd; c=mix(c,rgb(242,238,246),eye*ss(1.6,1.05,e)*.6); c=mix(c,rgb(40,32,48),eye*ss(.86,.72,e)); return mix(c,rgb(40,32,44),ss(105.6,107.2,x+.25*(z-152)))
srf=Surface(body); x,y,z=srf.mid.T; a=np.abs(y); nn=srf.mn; hair=Part(); eyed=np.linalg.norm(np.stack([x,a,z],1)-[88.8,7.6,163.6],axis=1)
light=lambda P:np.clip(coat(P)*1.08,0,1)
trunk=(z>84)*(x<74)*(x>-70)*np.where(a>10.5,1.,.8)
fur(hair,srf,trunk*(nn[:,2]<.75)*ss(88,98,z)+1e-6*trunk,2300,18,4.6,.20,.9,1,flow,light)                       # shaggy flanks
fur(hair,srf,ss(-52,-34,x)*ss(60,46,x)*(nn[:,2]<-.05)*(z>86)*(a>3)+1e-7*trunk,700,31,5.0,.12,1.2,1,flow,light)    # skirt below the belly
fur(hair,srf,ss(46,56,x)*ss(158,146,z)*ss(90,100,z)*(x<78)*np.clip(nn[:,0]+.45,0,1)+1e-7*trunk,900,21,4.2,.26,1.2,1,flow,lambda P:mix(light(P),rgb(240,238,246),.5)) # chest mane
fur(hair,srf,ss(.5,.9,nn[:,2])*(a<6)*(z>122)*(x>-60)*(x<74)+1e-7*trunk,620,11,3.4,.50,.0,1,flow,lambda P:mix(light(P),rgb(116,108,142),.6)) # crest on the spine
fur(hair,srf,ss(62,72,z)*ss(104,90,z)*(a>8)*np.where(x>0,np.clip(-nn[:,0]+.2,0,1),np.clip(-nn[:,0]+.1,0,1))+1e-7*trunk,560,15,4.0,.20,1.,1,flow,light) # breeches
fur(hair,srf,ss(66,73,x)*ss(84,77,x)*(z>142)*(z<171)*(a>3)*ss(5,7,eyed)+1e-9,420,9.5,3.2,.24,.7,1,flow,light)
fur(hair,srf,ss(-66,-72,x)*(z>112)+1e-9,120,7,2.6,.3,.2,1,flow,light); fur(hair,srf,(z<66)*(z>21)+1e-9,560,5.0,2.4,.16,.4,0,flow,light); fur(hair,srf,((x>74)&(x<101)&(z>148))*ss(3.6,5.6,eyed)+1e-9,620,3.2,1.9,.16,.1,0,flow,light)
fur(hair,srf,trunk*ss(.2,.6,nn[:,2])+1e-9,1300,8,3.4,.20,.2,0,flow,light)
for i in range(80): # beard, hangs from the chin on the jaw bone
    s0=rng.uniform(0,1); p=np.array([88+10*s0,rng.normal(0,1.7),152.4-2*s0]); L=rng.uniform(13,27)*(1-.35*abs(s0-.5)); e=p+[-L*.24,rng.normal(0,1.2),-L]; lock(hair,curve([p,p*.5+e*.5+[1.6,0,0],e],5),rng.uniform(2.2,3.6),['jaw']*5,np.clip(rgb(206,200,218)*rng.uniform(.8,1.12),0,1),(rng.normal(0,.6),1,0),rng)
def along(c,t):
    """bone tags of a rump strand"""
    q=np.clip(t*4-.5,0,2.999); i=int(q); return (f'veil_{c}{i+1}',f'veil_{c}{i+2}',round(float(1-(q-i)),2))
for c,num,spr,wd in(('c',90,2.6,3.0),('l',130,6.,4.0),('r',130,6.,4.0)):
    B=curve(VEIL[c],21); sg=dict(c=0,l=1,r=-1)[c]
    for i in range(num):
        t0=rng.uniform(0,.55 if c=='c' else .60); t1=min(1.,t0+rng.uniform(.32,.55)) if c!='c' else min(1.,t0+rng.uniform(.35,.6)); t=np.linspace(t0,t1,6); base=np.stack([np.interp(t,np.linspace(0,1,21),B[:,k]) for k in range(3)],1)
        if c=='c': o=rng.normal(0,1,2)*spr*.55; P=base+np.stack([0*t,o[0]*(1-.3*t),o[1]*np.ones(6)-4*(t-t0)],1); tag=['tail' if t0<.04 else along(c,v) for v in t]
        else: o=rng.uniform(-1,1); P=base+np.stack([o*spr+0*t-2.5*(t-t0),sg*(rng.uniform(-1.6,1.8)-.5*o*o)+0*t,rng.uniform(-3,3)+0*t],1); tag=[along(c,v) for v in t]
        lock(hair,P,wd*rng.uniform(.8,1.3),tag,np.clip(light(P[:1])[0]*rng.uniform(.86,1.12)*(.95 if c!='c' else .75),0,1),(.9,.2*sg,.2) if c!='c' else (rng.normal(0,.5),1,rng.normal(0,.5)),rng)
hairs=hair.make('Haar','B_Haar',True)
# crystals out of the withers and along the back
tree=KDTree(len(srf.P)); [tree.insert(p,i) for i,p in enumerate(srf.P)]; tree.balance()
for px,py,L,r,m in((40,0,13,2.3,5),(28,2.5,17,2.8,6),(14,-1.5,13,2.2,5),(0,1.5,10,1.8,4),(-15,-1,8.5,1.6,4),(-30,1,7,1.4,3),(34,6.5,8,1.5,3),(20,-6.5,8,1.6,3),(48,-3,8,1.5,3)):
    q=srf.P[tree.find((px,py,142))[1]]; cluster(kris,q-[0,0,1.4],(-.42,py*.05,1),L,r,m,tuple(q),rng)
crys=kris.make('Kristall','B_Kristall')
eye=Part(); [ball(eye,(87.6,s*5.75,163.5),(.34,s*.93,.12),3.05,at='head') for s in(1,-1)]; eyes=eye.make('Augen','B_Auge')
er=Part(); [ear(er,(75.5,s*6.8,166.4),(-.42,s*.92,.12),(.80,s*.35,-.30),15.5,4.2,f'ear_{n}',s,2.5) for s,n in sides()]; ears=er.make('Ohren','B_Ohr')
# ---------------------------------------------------------------- textures
gloss=lambda P:np.clip(ss(105.6,107.,P[:,0]+.25*(P[:,2]-152))+(np.hypot((P[:,0]-88.8)/4.4,(P[:,2]-163.6)/3.3)<1)*(np.abs(P[:,1])>5),0,1)
body_paint(body,tx,'Bock',2048,furred(coat,flow,1.,gloss),1.5); hair_sheet(tx,'T_BockHaar_M'); horn_sheet(tx,'T_BockHorn',rgb(120,104,104),rgb(164,148,146),rgb(186,168,206)); crystal_sheet(tx,'T_BockKristall_M'); eye_sheet(tx,'T_BockAuge_C',rgb(206,140,40),rgb(250,206,104),(.42,.18)); ear_sheet(tx,'T_BockOhr_C',rgb(176,128,150),rgb(228,222,234),rgb(142,136,160))
# ---------------------------------------------------------------- skeleton and weights
rig=skeleton(J,par); seg={}; rad={}
for n_,t_,r_ in(('hips','spine',16),('spine','chest',19),('chest','neck_1',22),('neck_1','neck_2',14),('neck_2','head',10)): seg[n_]=(J[n_],J[t_]); rad[n_]=r_
seg['head']=(J['head'],(104,0,155)); rad['head']=9; seg['jaw']=((86,0,155),(103,0,149.5)); rad['jaw']=1.; seg['tail']=(J['tail'],(-80,0,122)); rad['tail']=4
for s,n in sides():
    for a_,b_,r_ in(('scapula','fore',12),('fore','knee',7),('knee','cannon',3.4),('cannon','hoof',3.4),('femur','tibia',14),('tibia','hock',8),('hock','pastern',3.6),('pastern','toe',3.4)): seg[f'{a_}_{n}']=(J[f'{a_}_{n}'],J[f'{b_}_{n}']); rad[f'{a_}_{n}']=r_
    seg['hoof_'+n]=(J['hoof_'+n],np.add(J['hoof_'+n],[4,0,-7])); seg['toe_'+n]=(J['toe_'+n],np.add(J['toe_'+n],[4,0,-7])); rad['hoof_'+n]=rad['toe_'+n]=3
names,W=skin(srf.P,seg,rad,lambda P:np.interp(P[:,2],[8,55,100],[1.,1.8,5.4]),side=2.); W=relax(body,W,14); bind(rig,body,names,W)
hp=Surface(hoof).P; bind(rig,hoof,['hoof_l','hoof_r','toe_l','toe_r'],np.stack([(hp[:,0]>0)&(hp[:,1]>0),(hp[:,0]>0)&(hp[:,1]<0),(hp[:,0]<0)&(hp[:,1]>0),(hp[:,0]<0)&(hp[:,1]<0)],1).astype(float))
for o,q in((horns,horn),(hairs,hair),(crys,kris),(eyes,eye),(ears,er)): bind_part(rig,o,q,names,W,srf.P)
joints(out,J); preview('Gratbock',tx,dict(B_Fell=('T_Bock_C',0,0,.8),B_Huf=(None,0,0,.5),B_Horn=('T_BockHorn_C',0,1,.5),B_Haar=('T_BockHaar_M','B',1,.8),B_Kristall=('T_BockKristall_M',0,1,.15),B_Auge=('T_BockAuge_C',0,0,.06),B_Ohr=('T_BockOhr_C',0,0,.8)))
material('B_Huf').node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.030,.024,.038,1); nodes_crystal('B_Kristall',tx,None)
hairnote='Farbe=root colour (sRGB, already final hair colour), UV=card sheet'
slots('Gratbock',{'skeleton':'Velis (43 bones)','B_Fell':dict(kind='opaque',C='T_Bock_C',N='T_Bock_N',ORM='T_Bock_ORM'),'B_Huf':dict(kind='opaque',colour=[.030,.024,.038],roughness=.45),'B_Horn':dict(kind='opaque',C='T_BockHorn_C',N='T_BockHorn_N',roughness=.5,vertex='multiply with texture, times about 1.7'),'B_Haar':dict(kind='hair card, masked, two sided',M='T_BockHaar_M',channels='R strand shade, G root to tip, B mask',vertex=hairnote),'B_Kristall':dict(kind='crystal, opaque',M='T_BockKristall_M',channels='R inner structure, G crack lines, B fine noise',vertex='Farbe=crystal colour',uv2='x 0 at the root to 1 at the tip, use for the glow',emissive=[.42,.16,.95],roughness=.12),'B_Auge':dict(kind='eye, opaque',C='T_BockAuge_C',roughness=.05),'B_Ohr':dict(kind='opaque, thin',C='T_BockOhr_C',uv='left half inside, right half back')})
turns=dict(hips=(-5,0,0),chest=(4,0,0),neck_1=(-48,0,0),neck_2=(-30,0,0),head=(18,12,0),scapula_l=(-14,0,0),fore_l=(52,0,0),knee_l=(-92,0,0),cannon_l=(-30,0,0),scapula_r=(8,0,0),fore_r=(-26,0,0),femur_l=(-22,0,0),tibia_l=(14,0,0),femur_r=(24,0,0),tibia_r=(-44,0,0),hock_r=(48,0,0),veil_c1=(12,0,0),veil_l1=(-26,0,0),veil_r1=(-20,0,0),veil_l2=(-14,0,0),veil_l3=(-14,0,0))
shots('Gratbock',dict(Seite=((0,-640,135),(0,0,105),48),Vorn=((440,-330,170),(16,0,115),46),Kopf=((270,-180,190),(56,0,178),54)),rig,turns,((190,-560,140),(0,0,95),46))
export(rig,'Gratbock',out,body); print('INFO fertig')
