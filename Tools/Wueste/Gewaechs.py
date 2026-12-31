"""Plants and loose rocks of the desert, all modelled as real geometry for Nanite. Origin at the foot, true size in centimetres.
blender -b --factory-startup -P Tools/Wueste/Gewaechs.py [-- NAME ...] [--bild FILE] -> Art/Wueste/Formen/*.fbx, Gewaechs.json
On plants the vertex colour is the colour itself. UV.y runs from the still foot 0 to the moving tip 1."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Gestalt import *
clear(); args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; picture=args[args.index('--bild')+1] if '--bild' in args else None; only={a for a in args if a[0]!='-' and a!=picture}; picture and sys.argv.append('--behalten')
listing=OUT.parent/'Gewaechs.json'; pieces=json.loads(listing.read_text()) if listing.exists() and only else {}
c_=lambda *v: np.array(v,float)/255
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def keep(name,S,mat,solid=False,weld=False):
    v=np.vstack(S.v); near=v[np.hypot(v[:,0],v[:,1])<30]; pieces[name]=dict(S.save(name,mat,solid,weld,at=(0,0,0)),top=round(float(v[:,2].max()),1),axis=round(float(near[:,2].max()),1) if len(near) else 0)
def tint(a,b,t): return a+(b-a)*np.asarray(t)[...,None]
def stem(S,path,radius,seg,lo,hi,sway=0.,ring=0.,every=9.,seed=0,rough=.05,ribs=0,depth=0.):
    """Tube whose vertex colour is its real colour. ribs cut flutes as on a cactus, ring adds leaf scars."""
    p=curve([tuple(q) for q in path],max(3.5,min(9.,max(radius)*.5))); n=len(p); t=np.linspace(0,1,n); r=np.interp(t,np.linspace(0,1,len(radius)),radius); d=nz(np.gradient(p,axis=0)); a=nz(np.cross(d,A(.13,.99,.02))); b=np.cross(d,a); th=np.linspace(0,math.tau,seg,endpoint=False); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    f=1+(np.abs(np.cos(th*ribs/2))-.6)*depth if ribs else np.ones(seg); o=a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]; rr=r[:,None]*f[None]; rr=rr+ring*(np.abs(((L[:,None]/every+th[None]/math.tau*2)%1)-.5)*2-.5); q=p[:,None]+o*rr[...,None]; q=q+o*(noise(q,22.,seed)*r[:,None]*rough)[...,None]
    q=np.concatenate([np.repeat(p[:1,None],seg,1),q,np.repeat((p[-1]+d[-1]*r[-1]*.4)[None,None],seg,1)]); g=.5+.5*noise(q,17.,seed+1); shade=np.r_[f[None]*0+1] if not ribs else ((f-f.min())/(f.max()-f.min()+1e-9))[None]; col=tint(lo,hi,np.clip(.25+.5*g+(.45*(shade-.5) if ribs else 0),0,1)*np.ones(q.shape[:2])); S.grid(q,np.linspace(0,1,seg+1)[None],(sway*np.r_[0,t,1]**1.6)[:,None],col); return p
def blade(S,root,dirn,up,L,w,lo,hi,sway,droop=.25,n=5,fold=.25,base=.4,tip=.0,rim=None,m=3,thick=0.):
    """Leaf along dirn that bends down. rim colours the edge."""
    t=np.linspace(0,1,n); d=nz(np.asarray(dirn,float)); s=nz(np.cross(d,up)); u=np.cross(s,d); half=w/2*np.where(t<.3,base+(1-base)*np.sin(t/.3*math.pi/2),np.clip(1-((t-.3)/.7)**1.8,tip,1)); v=np.linspace(-1,1,m); P=root+d*(L*t)[:,None]-UP*(droop*L*t**2)[:,None]; Q=P[:,None]+s*(half[:,None]*v)[...,None]+u*(np.abs(v)[None]*half[:,None]*fold)[...,None]; col=tint(lo,hi,t)[:,None]*np.ones((1,m,1))
    if rim is not None: e=(np.abs(v)>.99)[None,:,None]|(t>.9)[:,None,None]; col=np.where(e,rim,col)
    S.sheet(Q,v[None]*.5+.5,sway[0]+(sway[1]-sway[0])*t[:,None],col)
def palm(name,H,lean,fronds,seed):
    R=np.random.default_rng(seed); S=Shape(); T=A(lean,lean*.25,H); path=[A(0,0,-30),A(lean*.10,0,H*.25),A(lean*.42,lean*.05,H*.62),T]; stem(S,path,[31,23,19,17,19],26,c_(92,66,46),c_(164,124,84),.08,2.6,13.,seed)
    for j in range(46):      # old leaf bases
        a=j*2.4; h=H-R.uniform(-8,95); q=T*(1-(H-h)/H*.55)+A(math.cos(a),math.sin(a),0)*15; q[2]=h; blade(S,q,A(math.cos(a),math.sin(a),.9),UP,R.uniform(22,40),9,c_(112,78,50),c_(176,136,88),(.08,.1),.1,3,.5)
    for j in range(fronds):
        a=j*2.39996+R.uniform(-.2,.2); u=j/fronds; el=math.radians(78-104*u+R.uniform(-6,6)); L=R.uniform(255,330)*(.82+.18*math.sin(math.pi*min(1,u+.2))); h=A(math.cos(a),math.sin(a),0); d0=h*math.cos(el)+UP*math.sin(el); t=np.linspace(0,1,13); bend=.30+.42*u; P=T+A(0,0,14)+d0*(L*t)[:,None]-UP*(bend*L*t**2.1)[:,None]; dry=u>.86; lo,hi=(c_(150,112,62),c_(196,160,98)) if dry else (c_(54,82,38),c_(134,158,70)); stem(S,P[::2],[3.4,2.4,.7],6,lo*.9,c_(170,150,80),.0,0,9,j,.0)
        for i in range(8): pass
        k=38; tt=np.linspace(.13,.995,k); q=np.stack([np.interp(tt,t,P[:,e]) for e in range(3)],1); d=nz(np.gradient(q,axis=0)); side=nz(np.cross(d,UP)); nrm=np.cross(side,d)
        for i in range(k):
            for sg in (-1,1): l=(74*math.sin(math.pi*min(1,.18+tt[i]*.86))**.7+8)*R.uniform(.88,1.1); blade(S,q[i],d[i]*(.55+.5*tt[i])+side[i]*sg+nrm[i]*(.42-.3*tt[i]),nrm[i],l,5.2,lo*R.uniform(.85,1.1),hi,(.10+.55*tt[i],.25+.75*tt[i]),.20+.25*u,3,.35,.6)
    for j in range(5):       # dates
        a=j*1.3+.4; q=T+A(math.cos(a)*24,math.sin(a)*24,-6); stem(S,[T,q+A(0,0,8),q+A(math.cos(a)*12,math.sin(a)*12,-34)],[2.4,1.6,1.],5,c_(196,130,40),c_(226,160,60),.1)
        for i in range(34): p=q+A(math.cos(a)*12,math.sin(a)*12,-34)+R.normal(0,1,3)*A(8,8,15); stem(S,[p,p+A(0,0,-2.4),p+A(0,0,-5)],[1.1,2.1,1.],5,c_(150,62,24),c_(206,104,40),.12)
    keep(name,S,'Gewaechs')
def cactus(name,H,arms,r,seed):
    R=np.random.default_rng(seed); S=Shape(); lo,hi=c_(46,76,48),c_(126,154,88); spine=c_(236,214,160); limbs=[([A(0,0,-20),A(3,0,H*.4),A(-2,2,H*.8),A(0,0,H)],r)]
    for j in range(arms): a=j*2.2+R.uniform(-.4,.4); h=H*R.uniform(.34,.58); e=A(math.cos(a),math.sin(a),0); o=r*R.uniform(2.6,3.3); up=H*R.uniform(.22,.42); limbs.append(([A(0,0,h),e*o*.75+A(0,0,h+2),e*o+A(0,0,h+r*1.5),e*o*1.04+A(0,0,h+up)],r*.66))
    for path,q in limbs:
        p=stem(S,path,[q*.92,q,q,q*.94,q*.5],56,lo,hi,.02,0,9,seed,.03,14,.30); d=nz(np.gradient(p,axis=0)); a=nz(np.cross(d,A(.13,.99,.02))); b=np.cross(d,a)
        for i in range(1,len(p)-1):
            for k in range(14):
                if (i+k)%2: continue
                th=k*math.tau/14; o=a[i]*math.cos(th)+b[i]*math.sin(th); base=p[i]+o*q*1.10
                for w in range(3): dd=nz(o+d[i]*R.uniform(-.7,.7)+np.cross(o,d[i])*R.uniform(-.7,.7)); blade(S,base,dd,d[i],R.uniform(4,8),.55,spine,spine,(.02,.02),0,2,0,1.,.1,m=2)
        for k in range(7): th=k*.9; e=p[-1]+a[-1]*math.cos(th)*q*.45+b[-1]*math.sin(th)*q*.45+d[-1]*2; [blade(S,e,d[-1]+(a[-1]*math.cos(f)+b[-1]*math.sin(f))*.8,d[-1]+A(.1,0,0),9,5,c_(214,58,70),c_(255,190,80),(.03,.05),0,3) for f in np.linspace(0,5.4,7)]
    keep(name,S,'Gewaechs',True)
def barrel():
    S=Shape(); R=np.random.default_rng(3)
    for x,y,r in ((0,0,34),(52,14,22),(-16,46,17)):
        t=np.linspace(0,1,14); prof=np.sin(np.pi*np.clip(.12+t*.88,0,1))**.62; seg=80; th=np.linspace(0,math.tau,seg,endpoint=False); f=1+(np.abs(np.cos(th*10))-.6)*.26; q=np.stack([A(x,y,-6)+np.stack([np.cos(th)*r*prof[i]*f,np.sin(th)*r*prof[i]*f,np.full(seg,t[i]*r*1.75)],1) for i in range(14)]); S.grid(q,np.linspace(0,1,seg+1)[None],np.zeros((14,1)),tint(c_(58,86,46),c_(150,166,84),np.clip((f-.85)*3,0,1)[None]*np.ones((14,1))))
        for i in range(1,13):
            for k in range(20): o=A(math.cos(k*math.tau/20),math.sin(k*math.tau/20),(t[i]-.5)*1.3); b=A(x,y,-6)+A(math.cos(k*math.tau/20)*r*prof[i]*1.1,math.sin(k*math.tau/20)*r*prof[i]*1.1,t[i]*r*1.75); [blade(S,b,nz(o+R.normal(0,.5,3)),UP+A(.1,0,0),R.uniform(4,8),.6,c_(240,200,96),c_(255,226,150),(0,0),0,2,0,1.,.1,m=2) for _ in range(3)]
        for k in range(16): a=k*2.4; blade(S,A(x+math.cos(a)*r*.2,y+math.sin(a)*r*.2,r*1.68),A(math.cos(a),math.sin(a),1.),UP+A(.1,0,0),r*.34,r*.16,c_(222,96,40),c_(255,204,90),(0,.03),.1,3)
    keep('Kugelkaktus',S,'Gewaechs')
def agave():
    """Blue-green rosette with the golden rim of the concept pictures."""
    S=Shape(); R=np.random.default_rng(5); n=44
    for j in range(n): u=j/n; a=j*2.39996; el=math.radians(82-74*u); d=A(math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)); blade(S,A(0,0,4)+d*4,d,UP+A(.01,0,0)-d*.2,R.uniform(62,84)*(.62+.38*math.sin(math.pi*min(1,.25+u*.75))),15,c_(58,92,84),c_(118,150,128),(0,.12),-.05+.24*u,9,.42,.62,rim=c_(236,176,66),m=5)
    keep('Agave',S,'Gewaechs')
def grass(name,n,H,seed,lo,hi,plume=0):
    S=Shape(); R=np.random.default_rng(seed)
    for j in range(n): a=R.uniform(0,math.tau); r=R.uniform(0,1)**.6*H*.16; el=math.radians(R.uniform(48,86)); d=A(math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)); blade(S,A(math.cos(a)*r,math.sin(a)*r,-3),d,UP+A(.02,.01,0),H*R.uniform(.55,1.),R.uniform(1.2,2.3)*H/90,lo*R.uniform(.8,1.1),hi*R.uniform(.85,1.1),(0,1),R.uniform(.12,.42),6,.3,.8,m=2)
    for j in range(plume):
        a=R.uniform(0,math.tau); d=A(math.cos(a)*.22,math.sin(a)*.22,1); top=d*H*R.uniform(1.0,1.3); stem(S,[A(0,0,0),top*.5,top],[.7,.6,.35],5,lo,hi,1.)
        for i in range(46): t=R.uniform(.70,1.); q=top*t; b=R.uniform(0,6.28); blade(S,q,A(math.cos(b)*.7,math.sin(b)*.7,1.),UP+A(.1,0,0),R.uniform(9,17)*(1.25-t*.5),2.4,c_(206,170,118),c_(246,224,184),(t,1.),.15,3,.2,m=2)
    keep(name,S,'Gewaechs')
def twigs(S,R,root,d,L,r,depth,ends,lo,hi):
    q=root+d*L+R.normal(0,.07,3)*L; stem(S,[root,(root+q)/2+R.normal(0,.05,3)*L,q],[r,r*.8,r*.62],max(5,int(r*1.2)),lo,hi,.0 if depth>2 else .15,0,9,int(R.integers(99)),.08)
    if depth==0: ends.append((q,d)); return
    for j in range(int(R.integers(2,4))): e=nz(d+R.normal(0,.52,3)+A(0,0,.10)); twigs(S,R,q if j else root+(q-root)*R.uniform(.6,.95),e,L*R.uniform(.62,.85),r*.6,depth-1,ends,lo,hi)
def bush():
    """Dense round shrub, high enough to hide a crouching hunter."""
    S=Shape(); R=np.random.default_rng(11); ends=[]
    for j in range(11): a=j*2.4; twigs(S,R,A(math.cos(a)*7,math.sin(a)*7,-5),nz(A(math.cos(a)*.8,math.sin(a)*.8,R.uniform(.6,1.3))),44,3.,3,ends,c_(96,72,52),c_(160,126,92))
    for q,d in ends:
        for k in range(9): e=nz(d+R.normal(0,.75,3)); p=q+R.normal(0,7,3); blade(S,p,e,UP+A(.1,.05,0),R.uniform(11,19),R.uniform(4.5,7),c_(92,104,58),c_(170,170,96)*R.uniform(.85,1.12),(.4,.9),.15,3,.25)
    keep('Busch_Dorn',S,'Gewaechs')
def acacia(name,H,seed):
    """Umbrella thorn: bent trunk, flat crown."""
    S=Shape(); R=np.random.default_rng(seed); lo,hi=c_(74,54,42),c_(142,110,82); fork=A(R.uniform(-50,50),R.uniform(-40,40),H*.42); stem(S,[A(0,0,-30),fork*.5+A(14,-10,0),fork],[34,23,20],22,lo,hi,0,1.2,17,seed,.16); 
    for j in range(7):
        a=j*math.tau/7+R.uniform(-.3,.3); reach=H*R.uniform(.46,.80); tip=A(fork[0]+math.cos(a)*reach,fork[1]+math.sin(a)*reach,H*R.uniform(.86,.98)); mid=fork*.45+tip*.55+A(0,0,-H*.05); p=stem(S,[fork,mid,tip],[13,8,3.5],10,lo,hi,.05,0,9,j,.12)
        for k in range(15):
            q=p[int(len(p)*R.uniform(.35,.99))]; b=R.uniform(0,6.28); l=H*R.uniform(.10,.24); e=q+A(math.cos(b)*l,math.sin(b)*l,H*R.uniform(.02,.09)); e[2]=min(e[2],H*1.03); stem(S,[q,(q+e)/2+A(0,0,6),e],[2.6,1.8,.8],5,lo,hi,.12)
            for m in range(150): g=e+R.normal(0,1,3)*A(H*.085,H*.085,H*.017); f=R.uniform(0,6.28); blade(S,g,A(math.cos(f),math.sin(f),R.uniform(-.1,.5)),UP+A(.03,0,0),R.uniform(16,27),R.uniform(8,13),c_(78,98,46),c_(158,168,84)*R.uniform(.85,1.12),(.3,.8),.1,3,.12)
    keep(name,S,'Gewaechs',True)
def reed():
    S=Shape(); R=np.random.default_rng(17)
    for j in range(46):
        a=R.uniform(0,6.28); r=R.uniform(0,48); q=A(math.cos(a)*r,math.sin(a)*r,-10); h=R.uniform(130,235); top=q+A(R.uniform(-18,18),R.uniform(-18,18),h); p=stem(S,[q,(q+top)/2,top],[1.5,1.3,.8],5,c_(82,100,44),c_(160,168,84),.8)
        if j%3==0: stem(S,[top+A(0,0,-4),top+A(0,0,9),top+A(0,0,24)],[1.6,3.,1.8],7,c_(92,56,34),c_(136,86,50),.9)
        for k in range(4): b=R.uniform(0,6.28); s=p[int(len(p)*R.uniform(.05,.75))]; blade(S,s,A(math.cos(b)*.45,math.sin(b)*.45,1),UP+A(.1,0,0),R.uniform(60,120),4.2,c_(74,104,44),c_(166,182,88),(.2,1.),.22,6,.3,.7,m=2)
    keep('Gras_Schilf',S,'Gewaechs')
def bloom():
    """Desert flower with a glowing throat, the bright counterpart of the calyx of the forest."""
    S=Shape(); R=np.random.default_rng(23)
    for j in range(9):
        a=j*2.4; q=A(math.cos(a)*(6+j*2.4),math.sin(a)*(6+j*2.4),0); h=R.uniform(26,58); top=q*1.5+A(0,0,h); stem(S,[q,(q+top)/2,top],[1.,.9,.8],5,c_(86,104,50),c_(140,150,74),.5)
        for k in range(12): b=k*math.tau/6+(k//6)*.5; o=.55 if k>5 else 1.; blade(S,top,A(math.cos(b)*o,math.sin(b)*o,.9),UP+A(.02,0,0),R.uniform(12,16),7.5,c_(255,196,70),c_(238,86,96) if k<6 else c_(255,150,90),(.5,.7),.25,5,.3,.5,rim=c_(255,226,150))
        for k in range(4): b=R.uniform(0,6.28); blade(S,q,A(math.cos(b),math.sin(b),.35),UP+A(.02,0,0),R.uniform(18,30),6,c_(76,104,62),c_(132,150,84),(0,.2),.25,5,.3)
    keep('Wuestenblume',S,'Gewaechs')
def rock(name,half,seed,power=.55,layers=.06,flat=.0,n=96):
    """Layered boulder from a rounded box, broken along the strata."""
    h=A(*half); v,u=np.meshgrid(np.linspace(0,math.pi,n),np.linspace(0,math.tau,2*n,endpoint=False),indexing='ij'); s=lambda x: np.sign(x)*np.abs(x)**power; q=np.stack([s(np.sin(v))*s(np.cos(u)),s(np.sin(v))*s(np.sin(u)),s(np.cos(v))],-1)*h; size=h.mean(); q[...,:2]*=(1.10-.26*q[...,2:]/h[2]) if h[2]>400 else 1.; o=nz(q/h/h); side=1-np.abs(o[...,2])**3
    q=q+o*(noise(q,size*1.1,seed)*size*.20+noise(q,size*.42,seed+1)*size*.10)[...,None]; z=q[...,2]+noise(q,size*1.5,seed+4)*size*.12; st=np.tanh(3.2*strata(z,seed,min(1.6,size/110.))); q=q+o*((st*layers*size*.8+np.round(1.7*noise(q,A(size*.42,size*.42,size*1.6),seed+2))*size*.07)*side)[...,None]; q=q+o*((noise(q,size*.11,seed+3)*.022+noise(q,size*.045,seed+7)*.010)*size)[...,None]; q[...,2]+=h[2]*.80
    m=np.clip(smooth(.55,.95,o[...,2])*(.45+.7*noise(q,size*.5,seed+6)),0,1); ao=.55+.45*smooth(-.1*h[2],.7*h[2],q[...,2]); S=Shape(); S.grid(q,np.linspace(0,max(1,round(math.tau*size/300)),2*n+1)[None],q[:,:1,2]/300.,np.stack([m,ao,np.full_like(m,(seed*.37)%1)],-1)); keep(name,S,'Fels',True,True)
def arch():
    """Landmark: natural rock arch, 26 m wide."""
    S=Shape(); S.tube([(-1350,40,-200),(-1240,20,500),(-900,-20,1150),(-250,0,1500),(480,20,1430),(980,30,1010),(1180,0,420),(1260,-20,-200)],[430,330,250,215,205,240,310,400],64,300.,.13,5,.6,.95,.5,16.,step=45.); keep('Felsbogen',S,'Fels',True,True)
jobs=dict(Palme_0=lambda:palm('Palme_0',760,120,34,1),Palme_1=lambda:palm('Palme_1',560,-60,30,2),Palme_2=lambda:palm('Palme_2',960,230,36,4),Saeulenkaktus_0=lambda:cactus('Saeulenkaktus_0',420,3,27,1),Saeulenkaktus_1=lambda:cactus('Saeulenkaktus_1',300,1,23,6),Kugelkaktus=barrel,Agave=agave,
 Gras_0=lambda:grass('Gras_0',150,78,1,c_(150,120,70),c_(224,196,130)),Gras_1=lambda:grass('Gras_1',190,135,2,c_(134,118,66),c_(214,190,118),9),Gras_2=lambda:grass('Gras_2',130,62,3,c_(84,108,48),c_(170,184,92)),Busch_Dorn=bush,Akazie_0=lambda:acacia('Akazie_0',640,1),Akazie_1=lambda:acacia('Akazie_1',820,5),Gras_Schilf=reed,Wuestenblume=bloom,
 Brocken_0=lambda:rock('Brocken_0',(130,100,78),1,.40),Brocken_1=lambda:rock('Brocken_1',(105,120,60),2,.48),Brocken_2=lambda:rock('Brocken_2',(150,90,110),3,.34),Brocken_3=lambda:rock('Brocken_3',(90,85,130),4,.42),Brocken_4=lambda:rock('Brocken_4',(170,150,55),5,.44,.10),Reibestein=lambda:rock('Reibestein',(78,72,210),9,.5,.05),Tafelfels=lambda:rock('Tafelfels',(560,430,300),6,.30,.05,n=150),Nadel_0=lambda:rock('Nadel_0',(170,150,760),7,.36,.05,n=150),Nadel_1=lambda:rock('Nadel_1',(230,190,520),8,.34,.06,n=150),Felsbogen=arch)
for n,f in jobs.items():
    if not only or n in only: f()
if not only: listing.write_text(json.dumps(pieces,indent=0))
else: old=json.loads(listing.read_text()) if listing.exists() else {}; old.update(pieces); listing.write_text(json.dumps(old,indent=0))
print('GEWAECHS',{k:v['tris'] for k,v in pieces.items()})
if picture:
    from mathutils import Vector
    x=0.; T=ROOT/'Art/Wueste/Texturen'
    for m in bpy.data.materials:
        m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.8; vc=t.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Farbe'
        if m.name=='Gewaechs': t.links.new(vc.outputs[0],b.inputs[0])
        else: i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(str(T/('T_%s_C.png'%('Fels' if m.name!='Quader' else 'Quader')))); t.links.new(i.outputs[0],b.inputs[0])
    for o in bpy.data.objects: w=o.dimensions.x; o.location=(x+w/2-(o.bound_box[0][0]+o.bound_box[6][0])/2,0,0); x+=w+.5
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.6,.85,1); l=bpy.data.lights.new('S','SUN'); l.energy=4; lo=bpy.data.objects.new('S',l); lo.rotation_euler=Vector((.5,.7,-1)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo); c=bpy.data.cameras.new('K'); c.type='ORTHO'; c.ortho_scale=x; c.clip_end=500; k=bpy.data.objects.new('K',c); sc.collection.objects.link(k); top=max(o.dimensions.z for o in bpy.data.objects if o.type=='MESH'); k.location=(x/2,-60,top/2+12); k.rotation_euler=Vector((0,60,-12)).to_track_quat('-Z','Y').to_euler(); sc.camera=k; sc.render.resolution_x=1800; sc.render.resolution_y=int(1800*(top*1.15)/x)+60; sc.view_settings.view_transform='Standard'; sc.render.filepath=picture; bpy.ops.render.render(write_still=True)
