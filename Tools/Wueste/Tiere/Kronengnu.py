"""Kronengnu, the herd of the savanna: gnu and crowned crane. Heavy shoulders, low head, wide horns, a golden crown, a feathered mane, petrol stripes.
Runs the model of the Gratbock with own proportions, horns, coat and feathers. blender -b --factory-startup -P Tools/Wueste/Tiere/Kronengnu.py -> Art/Wueste/Tiere/Kronengnu"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Bergform import run,T
s=(T/'Schneeluchs.py').read_text(encoding='utf8'); i=s.index('def plumes('); PLUMES=s[i:s.index("plumes(); eye_sheet")]
for a,b in (('Luchs','Gnu'),("rgb(242,240,248)","rgb(248,196,84)"),("D_=rgb(64,56,88)","D_=rgb(150,66,20)"),("rgb(206,200,222)","rgb(255,226,140)"),("rgb(200,194,218)","rgb(255,214,120)"),("rgb(168,162,190)","rgb(64,86,110)"),("rgb(84,74,116)","rgb(30,34,48)"),("rgb(236,212,168)","rgb(244,186,84)"),("rgb(214,204,224)","rgb(255,226,150)")): assert a in PLUMES,a; PLUMES=PLUMES.replace(a,b)
FORM=PLUMES+'''
def warp(P):
    """low hanging head, a hump over the shoulders, sloping back, longer face"""
    P=np.array(P,float); x,y,z=P[:,0].copy(),P[:,1].copy(),P[:,2].copy(); f=ss(60,96,z); P[:,2]-=np.clip(x-50,0,70)*.60*f; P[:,2]+=9.5*np.exp(-((x-37)/21)**2)*ss(104,130,z); P[:,2]-=np.clip(-14-x,0,60)*.13*f
    m=ss(88,104,x)*(z>140); P[:,2]-=m*4.5; P[:,1]=y*(1+.22*m+.10*np.exp(-((x-36)/24)**2)*ss(80,110,z)); return P
'''
HORNS='''horn=Part(); kris=Part()
for s,n in sides():
    P=curve(np.array([(80,s*1.2,167.5),(79.5,s*10,169.5),(79.5,s*21,165.5),(82,s*31,165),(84.5,s*36,173),(84,s*34,184),(81,s*28,193),(78.5,s*23.5,198)],float),70); q=np.linspace(0,1,70); tube(horn,P,np.interp(q,[0,.12,.35,.7,1],[6.6,6.4,4.7,3.0,.25])*(1+.05*np.sin(q*85)*(1-ss(.35,.6,q))),15,'head',rgb(210,196,188))
'''
COAT='''
def coat(P):
    x,y,z=np.asarray(P,float).T; a=np.abs(y); n1=lattice(P*.09,3); n2=lattice(P*.35,5); c=mix(const(rgb(84,98,118),P),rgb(132,146,158),ss(.25,.85,n1)); c=mix(c,rgb(196,150,92),ss(-20,-58,x)*ss(92,112,z)*.55); c=mix(c,rgb(46,50,66),ss(6,1.5,a)*ss(120,128,z)*(x<66)*.8); c=mix(c,rgb(60,66,84),ss(108,94,z+8*(n2-.5))*.6)
    st=.5+.5*np.sin(x*.62+z*.10+3.2*(n1-.5)); c=mix(c,rgb(26,30,46),ss(.66,.86,st)*ss(-30,-6,x)*ss(88,100,z)*(1-ss(70,78,x))*.92); c=mix(c,rgb(236,178,84),ss(.52,.60,st)*ss(.68,.62,st)*ss(-30,-6,x)*ss(88,100,z)*(1-ss(70,78,x))*.45)
    leg=ss(92,70,z+8*(n1-.5)); c=mix(c,rgb(186,136,84),leg*.9); c=mix(c,rgb(232,194,140),leg*ss(1.,-2.,a-12.6)*ss(26,40,z)*.5); c=mix(c,rgb(40,32,34),ss(24,13,z)*.85)
    hd=ss(70,78,x)*(z>146); c=mix(c,rgb(34,34,46),hd*.88); c=mix(c,rgb(230,170,80),hd*np.exp(-((a-2.6)/1.1)**2)*(z>160.5-(x-86)*.56)*ss(102,92,x)*.65); c=mix(c,rgb(214,180,132),hd*ss(101,105,x)*.5)
    e=np.sqrt(((x-88.8)/4.8)**2+((z-163.6)/3.7)**2); eye=(a>4.5)*hd; c=mix(c,rgb(236,184,96),eye*ss(1.6,1.05,e)*.75); c=mix(c,rgb(20,16,20),eye*ss(.86,.72,e)); return mix(c,rgb(24,20,24),ss(105.6,107.2,x+.25*(z-152)))
'''
FEATHERS='''tree=KDTree(len(srf.P)); [tree.insert(p,i) for i,p in enumerate(srf.P)]; tree.balance()
def plant(p,d,s_,L,w,col,sink=.8,bend=0.,tone=1.):
    q=srf.P[tree.find(p)[1]]; d=nz(np.array(d,float)); s_=nz(np.array(s_,float)-d*np.dot(d,s_)); feather(kris,q-d*sink,d,s_,nz(np.cross(d,s_)),L,w,col,tuple(q),np.array([1,1,1])*tone*rng.uniform(.88,1.06),nu=5,bend=bend)
for i in range(44):   # crown: stiff golden rays between the horns
    a=rng.uniform(-1,1); b=rng.uniform(0,1); d=(-.75+.55*b,a*.75,.95); plant((79-3*b,a*3.2,171),d,(0,1,0) if i%2 else (1,0,.6),rng.uniform(17,25)*(1-.25*abs(a)),1.9,1)
RIDGE=curve([(72,0,166),(66,0,155),(57,0,144),(46,0,139),(30,0,138),(12,0,134),(-8,0,132)],64)
for i,p in enumerate(RIDGE):   # mane over neck and hump, stands up and falls to both sides
    u=i/63.; L=np.interp(u,[0,.2,.55,1],[13,19,20,8])
    for a in (-1,0,1): plant(p+[0,a*2.4,0],(-.9,a*.62+rng.normal(0,.12),.75-.25*u),(-.4,0,1.),L*rng.uniform(.85,1.15),L*.30,3 if (i+a)%3 else 2)
for i in range(70):   # beard down the throat to the chest
    u=i/69.; p=curve([(93,0,151),(84,0,149),(74,0,136),(66,0,120),(60,0,104)],70)[i]; a=rng.uniform(-1,1); plant(p+[0,a*3.,0],(-.35,a*.25,-1.),(1.,a*.3,-.3),rng.uniform(17,26)*(1-.25*u),5.2,2 if i%4 else 0,tone=1.05)
crys=kris.make('Federn','B_Feder',True)
'''
run('Gratbock',FORM,("'Gratbock'","'Kronengnu'"),("'Bock'","'Gnu'"),("T_Bock","T_Gnu"),("horn=Part(); kris=Part()","horns=horn.make(",HORNS),("srf=Surface(body); x,y,z=srf.mid.T",COAT+"srf=Surface(body); x,y,z=srf.mid.T"),("# crystals out of the withers","eye=Part();",FEATHERS),
 ("rgb(240,238,246),.5)","rgb(236,200,140),.55)"),("rgb(116,108,142),.6)","rgb(30,34,50),.7)"),("rgb(206,200,218)*rng","rgb(232,196,140)*rng"),("crystal_sheet(tx,'T_GnuKristall_M')","plumes()"),("rgb(120,104,104),rgb(164,148,146),rgb(186,168,206)","rgb(60,46,42),rgb(112,84,66),rgb(236,184,104)"),("rgb(176,128,150),rgb(228,222,234),rgb(142,136,160)","rgb(150,104,90),rgb(220,196,160),rgb(66,72,90)"),
 ("B_Kristall=('T_GnuKristall_M',0,1,.15)","B_Feder=('T_GnuFeder_C','A',1,.6)"),("; nodes_crystal('B_Kristall',tx,None)","; material('B_Feder').use_backface_culling=True"),("'B_Kristall':dict(","'B_Auge'","'B_Feder':dict(kind='masked, both sides are modelled, one sided',C='T_GnuFeder_C',N='T_GnuFeder_N',channels='C.A mask',roughness=.6,vertex='tint, multiply'),"))
