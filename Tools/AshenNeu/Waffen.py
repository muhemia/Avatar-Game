"""Spear of the yellow and sickles of the violet Ashen. Vertices around the rest place of the bone bow_grip, handle along Z."""
import numpy as np,math
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
SCHNEIDE=(.66,.60,.50);HOLZ=(.085,.046,.030);LEDER=(.150,.085,.050);GOLD=(.40,.205,.045);BEIN=(.46,.37,.24);STAHL=(.30,.285,.29)
def bau(name,C0,rig):
    V=[];F=[];K=[]
    def tube(P,rx,ry,col,na=14,cap=True,side=None):
        P=np.array(P,float); b0=len(V); D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; X0=np.array(side if side is not None else [1.,0,0])
        for i,p in enumerate(P):
            X=X0-D[i]*(X0@D[i]); X/=np.linalg.norm(X); Y=np.cross(D[i],X)
            for j in range(na): a=2*np.pi*j/na; V.append(p+X*np.cos(a)*rx[i]+Y*np.sin(a)*ry[i]); K.append((*(col(i,a) if callable(col) else col),1))
        n=len(P)
        for i in range(n-1):
            for j in range(na): F.append((b0+i*na+j,b0+i*na+(j+1)%na,b0+(i+1)*na+(j+1)%na,b0+(i+1)*na+j))
        if cap: F.append(tuple(b0+j for j in range(na))[::-1]); F.append(tuple(b0+(n-1)*na+j for j in range(na)))
    def spear(O,k=1.):
        z=np.linspace(-1.16,.92,150); r=np.full(150,.0145); col=[]
        for i,q in enumerate(z):
            wrap=(-.16<q<.16) or (.50<q<.62) or (-.62<q<-.52); r[i]*=.86+.14*ss(-1.16,-.9,q); r[i]+=.0030*abs(math.sin(q*np.pi/.022))*wrap+.0030*wrap+.004*(ss(.80,.84,q)-ss(.90,.92,q)); r[i]+=.0010*math.sin(q*23)
            col.append(LEDER if wrap else GOLD if (abs(math.sin(q*17+.6))>.97 or q>.86) else HOLZ)
        tube([O+np.array([.003*math.sin(q*5),.003*math.cos(q*4),q])*[1,1,1] for q in z],r*k,r*k,lambda i,a:col[i])
        # leaf blade with a mid rib, gold edge
        n=40; b0=len(V); 
        for i in range(n):
            t=i/(n-1); q=.90+.40*t; w=.047*math.sin(min(1,t*1.9+.10)*np.pi/2)*(1-t**2.2)**.8+.0006; h=.0105*(1-t)**.6+.0008
            for x_,y_,c in((-w,0,GOLD),(-w*.72,h*.42,STAHL),(-w*.16,h*.72,STAHL),(0,h*1.1,BEIN),(w*.16,h*.72,STAHL),(w*.72,h*.42,STAHL),(w,0,GOLD),(w*.72,-h*.42,STAHL),(w*.16,-h*.72,STAHL),(0,-h*1.1,BEIN),(-w*.16,-h*.72,STAHL),(-w*.72,-h*.42,STAHL)):
                V.append(O+np.array([x_*k,y_*k,q])); K.append((*c,1))
        for i in range(n-1):
            for j in range(12): F.append((b0+i*12+j,b0+i*12+(j+1)%12,b0+(i+1)*12+(j+1)%12,b0+(i+1)*12+j))
        for s in(1,-1): # two barbs below the blade
            P=[O+np.array([s*(.012+.030*math.sin(t*1.5))*k,0,.94-.085*t]) for t in np.linspace(0,1,10)]; tube(P,np.linspace(.008,.001,10)*k,np.linspace(.006,.001,10)*k,BEIN,8)
    def sickle(O,s):
        z=np.linspace(-.075,.20,60); r=[]; col=[]
        for q in z: wrap=q<.075; r.append(.0125+.0022*abs(math.sin(q*np.pi/.012))*wrap+.0035*ss(.17,.19,q)-.0015*ss(.08,.12,q)); col.append(LEDER if wrap else GOLD if abs(math.sin(q*60))>.93 else HOLZ)
        tube([O+np.array([0,-.10*max(0,q-.05)**1.4,q]) for q in z],np.array(r),np.array(r)*1.15,lambda i,a:col[i]); tube([O+np.array([0,0,-.075-.018*t]) for t in np.linspace(0,1,6)],.014*np.sqrt(1-np.linspace(0,.98,6)**2)+.001,.014*np.sqrt(1-np.linspace(0,.98,6)**2)+.001,GOLD)
        # crescent blade that hooks forward (-Y in Blender)
        n=44; b0=len(V); R=.118; c=O+np.array([0,-.115,.205])
        for i in range(n):
            t=i/(n-1); a=math.pi*(.02+1.02*t); mid=c+np.array([0,math.cos(a)*R,math.sin(a)*R*1.12]); e=np.array([0,math.cos(a),math.sin(a)*1.05]); e/=np.linalg.norm(e); w=.021*(1-t**1.7)+.0018; h=.0052*(1-t)**.5+.0006
            for u_,x_,q in((w,.0,HOLZ),(w*.45,h,STAHL),(-w*.45,h*.55,SCHNEIDE),(-w*1.15,0,SCHNEIDE),(-w*.45,-h*.55,STAHL),(w*.45,-h,STAHL)): V.append(mid+e*u_+np.array([x_,0,0])); K.append((*q,1))
        for i in range(n-1):
            for j in range(6): F.append((b0+i*6+j,b0+i*6+(j+1)%6,b0+(i+1)*6+(j+1)%6,b0+(i+1)*6+j))
        F.append(tuple(b0+j for j in range(6))); F.append(tuple(b0+(n-1)*6+j for j in range(6))[::-1])
    if name=='Gelb':
        spear(C0); q=np.array([.15,.21,1.11]) # two spare spears live at quiver_base, moved apart so the weights can tell them
        for x,y in((-.035,0),(.030,.02)): 
            n0=len(V); spear(np.array([0,0,0.]),.80)
            for i in range(n0,len(V)): V[i]=np.array(V[i])*[1,1,.80]+q+[x,y+1.,0]
    else: sickle(C0,-1); sickle(C0+np.array([.4,0,0]),1)
    return V,F,K
