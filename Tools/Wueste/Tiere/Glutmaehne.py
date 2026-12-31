"""Glutmaehne, the fast hunter of the savanna: cheetah, lion and firebird. Lean spotted body on long legs, a mane of ember feathers, a crest down the spine,
two swept horns, tear lines. Runs the model of the Schneeluchs with own proportions, coat and feathers.
blender -b --factory-startup -P Tools/Wueste/Tiere/Glutmaehne.py -> Art/Wueste/Tiere/Glutmaehne"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Bergform import run
FORM='''
def warp(P):
    """longer legs, a tucked waist, a heavier muzzle"""
    P=np.array(P,float); x,y,z=P[:,0].copy(),P[:,1].copy(),P[:,2].copy(); up=np.clip((z-9)/36,0,1)*17; leg=np.where(x>-54,1.,ss(-90,-54,x)); P[:,2]=z+up*leg+(1-leg)*11
    waist=np.exp(-((x+16)/15)**2)*ss(70,46,z)*ss(34,44,z); P[:,2]+=waist*6.; P[:,1]=y*(1-.12*waist); m=ss(59,67,x)*(z>70); P[:,0]=x+m*2.6; P[:,2]-=m*.9; return P
'''
COAT='''
def coat(P):
    P=np.asarray(P,float); x,y,z=P.T; a=np.abs(y); n1=lattice(P*.12,3); n2=lattice(P*.5,5); c=mix(const(rgb(222,160,84),P),rgb(240,190,118),ss(.2,.85,n1)); c=mix(c,rgb(188,112,50),ss(63,72,z)*(x>-54)*(x<44)*.7)
    body_=(x>-54)*(x<44); under=ss(51,44,z)*body_*ss(10,6.0,a)*ss(33,40,z); c=mix(c,rgb(252,238,212),np.maximum(under,ss(6,2,z)*.4)); ring,mid=rosettes(P); keep=(1-under)*(1-ss(61,63,x))*(1-ss(9,4,z)); c=mix(c,rgb(46,24,18),ring*keep*np.where(x>44,.45,.95)*np.where(x<-54,0,1))
    flame=np.abs((((x*.7+z*.6+7*(n1-.5))/9.)%1)-.5)*2; where=ss(-50,-44,x)*ss(-22,-32,x)*ss(30,38,z)*ss(58,50,z)*(a>4); c=mix(c,rgb(150,52,22),where*ss(.55,.68,flame)*.85)
    t=ss(-54,-62,x); band=.5+.5*np.sin(x*.62); c=mix(c,rgb(52,26,20),t*ss(.62,.80,band+.10*(n2-.5))*.9)
    hd=ss(47,53,x)*(z>70); c=mix(c,rgb(253,242,222),hd*(ss(78.5,75,z)*.9+ss(62,66,x)*ss(81,78,z)*.6)); e=np.sqrt(((x-61.6)/3.5)**2+((z-83.3)/2.7)**2); eye=(a>2.8)*hd; c=mix(c,rgb(253,240,214),eye*ss(1.75,1.2,e)*.6); c=mix(c,rgb(30,16,14),eye*ss(1.12,.85,e)*ss(85.4,84.4,z))
    u=np.clip((x-63.2)/3.6,0,1); line=(z-(82.-6.6*u**1.3)); tear=hd*(x>62.6)*(x<67.4)*ss(1.25,.6,np.abs(line))*(a>1.6)*(z>74.6); c=mix(c,rgb(30,16,14),tear*.95); brow=hd*ss(1.1,.4,np.abs(a-2.2-.12*(z-86)))*ss(85,88,z); c=mix(c,rgb(120,48,20),brow*.7)
    c=mix(c,rgb(64,34,30),ss(69.0,69.8,x)*ss(78.0,78.7,z)*ss(2.4,1.8,a)); mouth=ss(.55,.2,a)*(x>67.5)*(z<78)*(z>75.5); return np.clip(mix(c,rgb(56,28,24),mouth*.7),0,1)
'''
MANE='''for q_ in ((54.0,81.4,8.0,7.6,1.5,36,8.5,3.6,1,'head',-.04,(1.,1.,1.)),(51.4,81.4,8.8,8.6,1.45,40,14.0,4.8,0,'head',-.03,(1.,1.,1.)),(48.4,80,9.4,9.6,1.25,42,19.0,5.6,0,'head',-.02,(1.,.96,.92)),(44.6,76.4,9.9,10.8,1.0,42,22.0,6.2,2,'neck_2',0.,(1.,1.,1.)),(40,72,10.6,11.8,.80,44,24.0,6.6,2,'neck_1',.02,(1.,.94,.9)),(35,67.5,11.6,12.8,.55,44,17.0,6.0,3,'neck_1',.02,(1.,1.,1.))): ring_ruff(*q_)
top_=srf.P[np.abs(srf.P[:,1])<1.6]
for i_,x_ in enumerate(np.linspace(31,-49,46)):   # crest down the spine, highest over the shoulders
    q_=top_[np.abs(top_[:,0]-x_)<2.5]; z_=q_[:,2].max(); u_=i_/45.; l_=np.interp(u_,[0,.15,.6,1],[17,15,9.5,6.5]); d_=nz(np.array([-1,rng.normal(0,.10),.62-.30*u_])); r_=np.array([x_,rng.uniform(-.7,.7),z_-.9])
    feather(fe,r_,d_,nz(np.cross(d_,[0.,1.,0.])),np.array([0.,1.,0.]),l_*rng.uniform(.88,1.12),l_*.34,3 if i_%3 else 1,tuple(r_),np.array([1,1,1])*rng.uniform(.9,1.05),nu=5,bend=.05)
'''
HORN='''for s,n in sides():
    P_=curve(np.array([(56.5,s*3.2,87.5),(53,s*4.4,94.5),(46.5,s*6.2,101),(37.5,s*7.8,104.5),(29,s*8.6,104)],float),46); q_=np.linspace(0,1,46); tube(claw,P_,1.95*(1-q_**1.7)+.10+.16*np.sin(q_*72)*(1-q_),11,'head',rgb(58,30,24))
claws=claw.make('''
run('Schneeluchs',FORM,("'Schneeluchs'","'Glutmaehne'"),("'Luchs'","'Glut'"),("T_Luchs","T_Glut"),("'L_","'S_"),("L_Fell=(","S_Fell=("),("L_Haar=(","S_Haar=("),("L_Feder=(","S_Feder=("),("L_Ohr=(","S_Ohr=("),("L_Kralle=(","S_Kralle=("),("L_Auge=(","S_Auge=("),
 ("big=(x>-56)&(x<40); cell=np.where(big,8.6,4.6)","big=(x>900); cell=np.where(x<-54,4.6,np.where(z<36,3.6,4.9))"),("srf=Surface(body); x,y,z=srf.mid.T",COAT+"srf=Surface(body); x,y,z=srf.mid.T"),
 ("ring_ruff(53.2,","size=lambda",MANE),("ss(-32,-22,P[:,0])","ss(16,25,P[:,0])"),("[0,.3,.85,1],[11,15,20,24]","[0,.3,.72,1],[5,5.5,9,30]"),("uniform(8,11)","uniform(2.5,3.5)"),("claws=claw.make(",HORN),
 ("rgb(242,240,248)","rgb(244,156,56)"),("D_=rgb(64,56,88)","D_=rgb(120,28,14)"),("rgb(206,200,222)","rgb(255,206,108)"),("rgb(200,194,218)","rgb(250,190,92)"),("rgb(168,162,190)","rgb(186,70,28)"),("rgb(84,74,116)","rgb(70,28,20)"),("rgb(236,212,168)","rgb(255,150,46)"),("rgb(214,204,224)","rgb(255,214,140)"),
 ("rgb(74,60,96)","rgb(46,28,24)"),("(.62,.56,.80)","(.9,.7,.6)"),("rgb(196,150,176),rgb(240,236,246),rgb(76,68,98)","rgb(196,130,104),rgb(250,226,184),rgb(96,48,30)"),("rgb(244,180,60),rgb(255,226,130),(.26,.30)","rgb(236,120,24),rgb(255,214,90),(.15,.20)"),("(.80,s*.60,.05),2.4","(.80,s*.60,.05),2.25"),("rgb(248,246,252),(0,0,1)","rgb(255,244,226),(0,0,1)"),
 ("emissive=[.9,.6,.2]","emissive=[1.,.5,.1]"),("Seite=((-36,-500,85),(-36,0,48),50)","Seite=((-30,-560,95),(-30,0,62),50)"),("Kopf=((178,-92,100),(48,0,80),66)","Kopf=((196,-120,120),(46,0,96),58)"),("((190,-440,130),(-30,0,44),46)","((210,-480,140),(-30,0,58),46)"),("Vorn=((270,-190,110),(-6,0,50),48)","Vorn=((300,-200,125),(-6,0,66),46)"))
