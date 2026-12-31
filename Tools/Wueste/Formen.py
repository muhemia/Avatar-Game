"""Builds the playable stone of the desert from Plan.py: rock ledges, the ruined aqueduct, running walls, needles, gates, vine supports.
blender -b --factory-startup -P Tools/Wueste/Formen.py [-- NAME ...] -> Art/Wueste/Formen/*.fbx, Stuecke.json. What you see is what you touch."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Gestalt import *
clear(); only={a for a in sys.argv[sys.argv.index('--')+1:] if a[0]!='-'} if '--' in sys.argv else set(); listing=OUT.parent/'Stuecke.json'; pieces=json.loads(listing.read_text()) if listing.exists() and only else {}
def keep(name,shape,mat,solid=True): pieces[name]=shape.save(name,mat,solid)
def ledge(name):
    """Natural rock bridge: level top with rounded shoulders, layered flanks steep enough to grab, a hollow belly."""
    c,w,t=deck(name,14.); R=rng(name); seed=int(R.integers(1000)); flat,side=frames(c); n=len(c); s=np.linspace(0,1,n); along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    k=112; th=np.linspace(0,math.tau,k,endpoint=False); co,si=np.cos(th),np.sin(th); X=np.sign(co)*np.abs(co)**.42; Z=np.where(si>0,np.abs(si)**.42*30,-np.abs(si)**.72*(t-30))-30
    a1=lambda size,sd: noise(np.c_[along,along*0,along*0],size,sd); left=1.02+.10*a1(330.,seed+31)+.05*a1(120.,seed+32); right=1.02+.10*a1(330.,seed+33)+.05*a1(120.,seed+34)
    slim=name in ('N1','S1','S3','A1','A3'); bow=1+.14*a1(420.,seed+1)+(0 if slim else .9 if name[0]=='K' else .3)*np.abs(np.cos(np.pi*s*(2 if name[0]=='K' else 1)))**1.5
    wide=np.where(X[None]>0,right[:,None],left[:,None])*w/2; P=c[:,None]+side[:,None]*(X[None]*wide)[...,None]+UP*np.where(Z<-30,(Z+30)*bow[:,None]-30,Z)[...,None]
    out=side[:,None]*co[None,:,None]+UP*si[None,:,None]; wall=smooth(.35,-.15,si)[None,:]; q=P*1.
    P=P+out*((noise(q,A(150,150,70),seed+2)*10+noise(q,46.,seed+3)*5+strata(q[...,2]+9*noise(q,300.,seed+5))*8)*wall)[...,None]; P[...,2]+=(noise(q,95.,seed+6)*1.6+noise(q,240.,seed+7)*1.6)*(1-wall)
    for e,sg in ((0,-1),(n-1,1)): P[e]+=flat[e]*(sg*(noise(P[e],34.,seed+8)*10+noise(P[e],90.,seed+9)*9))[:,None]
    ends=[]
    for e,sg in ((0,-1),(n-1,1)):
        mid=c[e]+A(0,0,-t*.46); ends.append(np.stack([mid+(P[e]-mid)*f+flat[e]*(sg*((1-f)*6+noise(P[e]*f,26.,seed+11)*6))[:,None] for f in (.93,.75,.5,.25,.02)]))
    P=np.concatenate([ends[0][::-1],P,ends[1]]); v=np.r_[along[0]-np.linspace(150,30,5),along,along[-1]+np.linspace(30,150,5)]/300.; mid=P[len(P)//2]; arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([mid,mid[:1]]),axis=0),axis=1))]
    top=np.r_[np.zeros(5),np.ones(n),np.zeros(5)][:,None]*smooth(-.1,.5,si)[None,:]; m=np.clip(top*(.45+.7*noise(P,150.,seed+12)+.25*noise(P,40.,seed+13)),0,1); ao=(.45+.55*smooth(-.75,.45,si))[None,:]*(.9+.1*noise(P,60.,seed+14))
    S=Shape(); S.grid(P,(arc/arc[-1]*max(2,round(arc[-1]/300)))[None,:],v[:,None],np.stack([m,ao,np.full_like(m,R.random())],-1)); keep(name,S,'Fels')
def causeway(name):
    """Ruined aqueduct: paved top on a masonry beam, a projecting cornice, broken ends."""
    c,w,t=deck(name,20.); R=rng(name); seed=int(R.integers(1000)); flat,side=frames(c); n=len(c); along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; h=w/2
    prof=np.array([(-h+7,0),(-h*.5,1),(0,1.5),(h*.5,1),(h-7,0),(h,-6),(h,-24),(h-5,-29),(h-17,-32),(h-19,-t*.62),(h-24,-t+4),(h-34,-t),(0,-t-2),(-h+34,-t),(-h+24,-t+4),(-h+19,-t*.62),(-h+17,-32),(-h+5,-29),(-h,-24),(-h,-6)],float); k=len(prof)
    P=c[:,None]+side[:,None]*prof[None,:,:1]+UP*prof[None,:,1:]; q=P*1.; rim=np.array([0,0,0,0,1,1,1,1,.5,.4,.5,.3,0,.3,.5,.4,.5,1,1,1]); chip=np.clip(noise(q,70.,seed)-.25,0,1)*26+noise(q,24.,seed+1)*1.5
    P=P-side[:,None]*(np.sign(prof[:,0])*rim*chip)[...,None]; P[...,2]+=noise(q,130.,seed+2)*1.6*(prof[:,1]>-3)
    for e,sg in ((0,-1),(n-1,1)): P[e]+=flat[e]*(sg*(np.round(noise(P[e],60.,seed+8)*1.4)*11+noise(P[e],30.,seed+9)*4))[:,None]
    ends=[]
    for e in (0,n-1): mid=c[e]+A(0,0,-t*.5); ends.append(np.stack([mid+(P[e]-mid)*f for f in (.98,.6,.02)]))
    P=np.concatenate([ends[0][::-1],P,ends[1]]); arc=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([prof,prof[:1]]),axis=0).T))]; v=np.r_[along[0]-np.array([90,50,4]),along,along[-1]+np.array([4,50,90])]/300.
    m=np.zeros(P.shape[:2]); m[3:-3]=np.clip((prof[:,1]>-3)*(.32+.75*noise(P[3:-3],190.,seed+4)+.3*np.abs(prof[:,0])/h),0,1); ao=np.where(prof[:,1]>-30,1,.72)[None,:]*np.ones_like(m); S=Shape(); S.grid(P,(arc/arc[-1]*round(arc[-1]/300))[None,:],v[:,None],np.stack([m,ao,np.full_like(m,R.random())],-1)); keep(name,S,'Quader')
def piers(name,every,width=150.):
    """Masonry piers and round arches below a causeway. A pier that would stand in a lane is left out and the arch spans further."""
    c,w,t=deck(name,20.); flat,side=frames(c); along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; at=np.linspace(130,along[-1]-130,max(2,round(along[-1]/every)+1)); S=Shape(); R=rng(name+'P'); good=[]
    for a in at:
        i=int(np.argmin(np.abs(along-a))); x,y,z=c[i]; g=ground(x,y)
        if z-t-g<110 or not free(x,y,name,120): continue
        good.append(i); d=h=w/2-24; rows=max(2,round((z-t-g+60)/62)); hh=(z-t+4-g+60)/rows/2
        for r in range(rows):
            zz=g-60+hh*(2*r+1); f=1+.10*(1-r/rows)+(.10 if r in (rows-1,) else 0); S.box(A(x,y,zz),flat[i],side[i],UP,(width/2*f,d*f,hh+.6),7.,int(R.integers(999)),3.,R.uniform(.2,.8),.25,.6+.4*min(1,r/4))
    for i,j in zip(good,good[1:]):
        span=np.linalg.norm(c[j]-c[i])-width*1.1; rise=min(span*.42,(min(c[i][2],c[j][2])-t-ground(*c[(i+j)//2][:2]))*.55); stones=max(7,int(span/62))
        if span>1900 or rise<60: continue
        mid=(c[i]+c[j])/2; e=(c[j]-c[i])*A(1,1,0); e/=np.linalg.norm(e); s=np.cross(UP,e); base=min(c[i][2],c[j][2])-t-rise-26
        for q in range(stones):   # voussoirs, one row
            an=math.pi*(q+.5)/stones; p=A(*mid[:2],base)+e*(-math.cos(an)*span/2)+UP*math.sin(an)*rise; nrm=-e*math.cos(an)/span*2+UP*math.sin(an)/rise; nrm/=np.linalg.norm(nrm); tan=np.cross(s,nrm); step=np.hypot(math.sin(an)*span/2,math.cos(an)*rise)*math.pi/stones; S.box(p+nrm*18,tan,s,nrm,(step/2+1,w/2-30,24),5.,int(R.integers(999)),2.,R.uniform(.25,.75),0,.8)
            top=(c[i]*(1-(q+.5)/stones)+c[j]*(q+.5)/stones)[2]-t+4; lo=(p+nrm*36)[2]
            if top-lo>14: S.box(A(*p[:2],(top+lo)/2),e,s,UP,(math.sin(an)*span/2*math.pi/stones/2+4,w/2-36,(top-lo)/2+2),3.,int(R.integers(999)),1.5,R.uniform(.3,.7),0,.72)
    if S.n: keep(name+'_B',S,'Quader')
def legs(name,at,r0):
    """Layered rock feet that carry a natural bridge."""
    c,w,t=deck(name); flat,side=frames(c); R=rng(name+'L'); S=Shape(); k=0
    for f in at:
        i=int(f*(len(c)-1)); x,y,z=c[i]; g=ground(x,y)
        if z-t-g<40 or not free(x,y,name,r0*.8+60): print('INFO skip',name,f); continue
        top=z-t*.55; j=R.uniform(-1,1,(2,3))*r0*.28; S.tube([A(x,y,g-90),A(x+j[0][0],y+j[0][1],g+(top-g)*.3),A(x+j[1][0],y+j[1][1],g+(top-g)*.68),A(x,y,top)],[r0*1.5,r0*1.02,r0*.85,min(w*.48,r0*1.25)],46,300.,.10,int(R.integers(999)),.4,.92,.5,min(11.,r0*.06)); k+=1
    if k: keep(name+'_B',S,'Fels')
def slab(name):
    x,y,yaw,sg,L,lo,hi=WALLS[name]; stone=name=='WA'; R=rng(name); seed=int(R.integers(999)); T=190.; rad=40. if stone else 62.; per=[]; step=17.; x0,x1=-L/2,L/2; qa=np.linspace(0,math.pi/2,7)[:-1]; base=min(ground(*p) for p in wall_line(name))-60
    for a in np.arange(x0+rad,x1-rad,step): per.append((a,0.,0))
    for a in qa: per.append((x1-rad+rad*math.sin(a),rad-rad*math.cos(a),1))
    for z in np.arange(rad,T-rad,step): per.append((x1,z,1))
    for a in qa: per.append((x1-rad+rad*math.cos(a),T-rad+rad*math.sin(a),1))
    for a in np.arange(rad,L-rad,step): per.append((x1-a,T,2))
    for a in qa: per.append((x0+rad-rad*math.sin(a),T-rad+rad*math.cos(a),1))
    for z in np.arange(rad,T-rad,step): per.append((x0,T-z,1))
    for a in qa: per.append((x0+rad-rad*math.cos(a),rad-rad*math.sin(a),1))
    per=np.array(per); k=len(per); u=(per[:,0]-x0)/L; crest=hi-200*u**1.6+(np.round(1.6*np.sin(per[:,0]/170+seed))*31 if stone else 26*np.sin(per[:,0]/140+seed)+17*np.sin(per[:,0]/61+2*seed)); rows=np.linspace(0,1,74); P=np.empty((74,k,3)); P[...,0]=per[:,0]; P[...,1]=per[:,1]; P[...,2]=base+rows[:,None]*(crest-base)
    nxt=np.roll(per[:,:2],-1,0)-np.roll(per[:,:2],1,0); n=np.stack([nxt[:,1],-nxt[:,0],np.zeros(k)],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; face=(per[:,2]==0)[None,:]; q=P*1.
    lift=np.where(face,noise(q,A(620,620,640),seed)*3.5+strata(q[...,2])*(0 if stone else 1.6),noise(q,A(170,170,220),seed+1)*(5 if stone else 18)+strata(q[...,2])*(0 if stone else 12)); P=P+n[None]*(lift+np.where(face,14,50)*np.exp(-(P[...,2]-base-60)/75))[...,None]
    rings=[P]; order=np.argsort(per[:,0]); mid=np.stack([per[:,0],np.full(k,T/2),crest],1)
    for f,z in ((.8,9),(.5,14),(.2,16),(.0,17)): r=mid*1.; r[:,0]=np.clip(per[:,0],x0+rad,x1-rad)*(1-f)+per[:,0]*f; r[:,1]=T/2+(per[:,1]-T/2)*f; r[:,2]=np.interp(r[:,0],per[order,0],crest[order])+z*.35; rings.append(r[None])
    P=np.concatenate(rings); a=math.radians(yaw); ex=A(math.cos(a),math.sin(a),0); ey=A(-math.sin(a),math.cos(a),0)*sg; Q=A(x,y,0)+ex*P[...,:1]+ey*P[...,1:2]+UP*P[...,2:]
    ln=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([per[:,:2],per[:1,:2]]),axis=0).T))]; m=np.zeros(P.shape[:2]); m[74:]=.7; m[:74]=np.clip(.6*smooth(base+170,base+50,P[:74,:,2])+.15*noise(P[:74],110.,seed+4),0,1); ao=.55+.45*smooth(base,base+330,P[...,2]); S=Shape(); S.grid(Q,(np.round(ln[-1]/300)*ln/ln[-1])[None,:],P[:,:1,2]/300.,np.stack([m,ao,np.full_like(m,.4)],-1)); keep(name,S,'Quader' if stone else 'Fels')
def needle(name):
    """Flat-topped rock tower to climb. Its layers are shallow, hands and feet always meet steep stone."""
    x,y,r,top=STUMPS[name]; R=rng(name); seed=int(R.integers(999)); k=176; th=np.linspace(0,math.tau,k,endpoint=False); g=min(ground(x+math.cos(a)*r,y+math.sin(a)*r) for a in th[::12])-50; z=np.linspace(g,top-12,int((top-g)/13)); lob=1+.055*np.sin(3*th+seed)+.035*np.sin(5*th+2*seed)+.018*np.sin(9*th+3*seed); d=np.stack([np.cos(th),np.sin(th),th*0],1)
    P=A(x,y,0)+d[None]*((r*lob)[None,:]*(1+.10*((top-z)/(top-g))**1.4)[:,None])[...,None]+UP*z[:,None,None]; q=P*1.; crack=np.abs(noise(q,A(120,120,900),seed+2)); P=P+d[None]*(noise(q,A(260,260,200),seed)*7+strata(q[...,2]+10*noise(q,400.,seed+3))*6-9*smooth(.10,0,crack)+46*np.exp(-(z-g-50)/95)[:,None])[...,None]; rings=[P]
    for f,h in ((.988,4),(.955,10),(.86,12),(.7,12),(.5,12),(.3,12),(.12,12),(.005,12)): c=A(x,y,0)+d*(r*lob*f)[:,None]+A(0,0,top-12+h); c[:,2]+=noise(c,110.,seed+3)*2.*(f<.9); rings.append(c[None])
    P=np.concatenate(rings); n=len(z); m=np.zeros(P.shape[:2]); m[n:]=np.clip(.55+.7*noise(P[n:],150.,seed+5),0,1); m[:n]=.5*smooth(g+190,g+70,z)[:,None]; ao=np.r_[.55+.45*smooth(g,g+350,z),np.ones(8)][:,None]*np.ones((1,k)); S=Shape(); S.grid(P,np.linspace(0,round(math.tau*r/300),k+1)[None,:],np.r_[z/300.,z[-1]/300.+np.array([.02,.06,.14,.3,.5,.75,.95,1.1])][:,None],np.stack([m,ao,np.full_like(m,.6)],-1)); keep(name,S,'Fels')
def gate(name):
    """Low stone arch, clear height 118 as on Traverse. Cut blocks follow the same rim as in the forest."""
    x,y,yaw,z,half=GATES[name]; a=math.radians(yaw); s=A(-math.sin(a),math.cos(a),0); f=A(math.cos(a),math.sin(a),0); c=A(x,y,z); S=Shape(); R=rng(name)
    rim=curve([(-half-30,-85),(-half-46,40),(-half+4,150),(-half*.62,198),(0,207),(half*.62,198),(half-4,150),(half+46,40),(half+30,-85)],20.); L=np.r_[0,np.cumsum(np.hypot(*np.diff(rim,axis=0).T))]; n=15
    for j in range(n):
        q=[np.interp((j+e)/n*L[-1],L,rim[:,i]) for e in (.5,) for i in (0,1)]; p=[np.interp(np.clip((j+e)/n,0,1)*L[-1],L,rim[:,i]) for e in (0,1) for i in (0,1)]; t=s*(p[2]-p[0])+UP*(p[3]-p[1]); t/=np.linalg.norm(t); o=np.cross(f,t); S.box(c+s*q[0]+UP*q[1],t,f,o,(L[-1]/n/2+1.5,58+R.uniform(-4,5),46+R.uniform(-1.5,1.5)),7.,int(R.integers(999)),3.,R.uniform(.2,.8),.3)
    keep(name,S,'Quader')
def support(name):
    """Rock needle beside the lane with a weathered beam, the vine hangs from its end."""
    x,y,z,yaw,(px,py,pt)=VINES[name]; R=rng(name); g=ground(px,py); S=Shape(); r=165 if z<2000 else 215; S.tube([A(px,py,g-80),A(px+14,py-10,g+(pt-g)*.4),A(px-10,py+8,g+(pt-g)*.8),A(px,py,pt+70)],[r*1.35,r,r*.86,r*.72],52,300.,.09,int(R.integers(999)),.4,.95,.5,8.); keep('Saeule_'+name,S,'Fels')
    p=A(px,py,pt+10); o=A(x,y,z+26); d=(o-p)*A(1,1,0); d/=np.linalg.norm(d); e=np.cross(UP,d); S=Shape(); S.tube([p-d*190+A(0,0,16),p*.5+o*.5+A(0,0,34),o,o+d*150+A(0,0,-4)],[27,26,22,15],16,190.,.10,3,.15,.95); 
    for j in range(5): q=o+d*(j-2)*7; S.tube([q+e*math.cos(a)*25+UP*math.sin(a)*25 for a in np.linspace(0,math.tau,9)],[4,4,4],7,40.,.05,j,0,.8,step=8.)
    keep('Balken_'+name,S,'Holz')
jobs=[(n,(ledge if STYLE[n]=='fels' else causeway),(n,)) for n in DECKS]+[(n,slab,(n,)) for n in WALLS]+[(n,needle,(n,)) for n in STUMPS]+[(n,gate,(n,)) for n in GATES]+[('Balken_'+n,support,(n,)) for n in VINES]
jobs+=[(n+'_B',piers,(n,e)) for n,e in (('A1',560.),('A2',560.),('A3',560.),('A4',560.),('K5',1150.))]+[(n+'_B',legs,(n,f,r)) for n,f,r in (('N1',(.62,.93),95),('N2',(.1,.9),110),('N3',(.1,.9),110),('N4',(.06,.42),105),('S1',(.62,.93),95),('S2',(.1,.9),110),('S3',(.1,.9),110),('S4',(.1,.62),110),('K1',(.36,.93),230),('K2',(.07,.52),230))]
for n,f,a in jobs:
    if not only or n in only: f(*a)
listing.write_text(json.dumps(pieces,indent=0)); print('FORMEN',len(pieces),'pieces',sum(p['tris'] for p in pieces.values()),'triangles')
