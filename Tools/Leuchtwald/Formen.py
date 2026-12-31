"""Builds the playable wood of the map from Plan.py: walkways, walls, broken giants, gates, boughs, mushroom caps.
blender -b --factory-startup -P Tools/Leuchtwald/Formen.py [-- NAME ...] -> Art/Leuchtwald/Formen/*.fbx, Stuecke.json
What you see is what you touch: the visible mesh is also the collision. Pieces ending in _Z are ornament without collision."""
import bpy, sys, json, math, zlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from Plan import *
OUT=ROOT/'Art/Leuchtwald/Formen'; OUT.mkdir(parents=True,exist_ok=True)
only=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
A=lambda *v: np.array(v,float)
def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))
def hashed(i,seed):
    n=(i[...,0]*374761393+i[...,1]*668265263+i[...,2]*2147483647+seed*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffff)/32767.5-1.
def noise(p,size,seed=0):
    """Smooth value noise in -1..1 with the given feature size in cm (scalar or per axis)."""
    q=np.asarray(p,float)/size; i=np.floor(q).astype(np.int64); f=q-i; f=f*f*(3-2*f); out=0
    for c in range(8):
        o=np.array([c&1,c>>1&1,c>>2&1]); w=np.prod(np.where(o,f,1-f),axis=-1); out=out+w*hashed(i+o,seed)
    return out
class Shape:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[];s.n=0
    def grid(s,P,U,V,col,flip=False,wrap=True):
        """P: rings x segments x 3. The seam is doubled so that the texture can wrap."""
        r,k=P.shape[:2]
        if wrap:
            P=np.concatenate([P,P[:,:1]],1); col=np.concatenate([col,col[:,:1]],1); k+=1
        s.v.append(P.reshape(-1,3)); s.uv.append(np.stack(np.broadcast_arrays(U,V),-1).reshape(-1,2)); s.c.append(col.reshape(-1,3))
        i=np.arange(r-1)[:,None]*k+np.arange(k-1)[None,:]+s.n
        q=np.stack([i,i+1,i+k+1,i+k],-1).reshape(-1,4)
        # Orient by volume: traces only touch the outer side of a surface.
        v=P.reshape(-1,3)-P.reshape(-1,3).mean(0); a,b,c,d=(v[q[:,j]-s.n] for j in range(4)); vol=(np.cross(a,b)*c).sum()+(np.cross(a,c)*d).sum()
        s.f.append(q if vol>0 else q[:,::-1]); s.n+=r*k
    def tube(s,path,radius,seg=14,tile=260.,rough=.10,seed=0,moss=.55,shade=.8,cap=True):
        """Organic limb along a path with varying radius."""
        p=curve([tuple(x) for x in path],max(14.,min(radius)*.55)) if len(path)>2 or np.linalg.norm(A(*path[1])-A(*path[0]))>60 else np.array(path,float)
        n=len(p); t=np.linspace(0,1,n); r=np.interp(t,np.linspace(0,1,len(radius)),radius)
        d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9
        a=np.cross(d,A(0,0,1)); bad=np.linalg.norm(a,axis=1)<.2; a[bad]=np.cross(d[bad],A(1,0,0)); 
        for i in range(1,n):
            if a[i]@a[i-1]<0: a[i]*=-1
            a[i]=a[i]*.4+a[i-1]/np.linalg.norm(a[i-1])*.6; a[i]-=d[i]*(a[i]@d[i])
        a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(d,a)
        if cap:
            p=np.vstack([p[0],p,p[-1]]); r=np.r_[.01,r,.01]; a=np.vstack([a[0],a,a[-1]]); b=np.vstack([b[0],b,b[-1]]); d=np.vstack([d[0],d,d[-1]]); n+=2
        th=np.linspace(0,math.tau,seg,endpoint=False); o=a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]
        q=p[:,None]+o*r[:,None,None]
        q=q+o*(noise(q,max(18.,r.max()*1.1),seed)*r[:,None]*rough*1.6+noise(q,max(9.,r.max()*.4),seed+5)*r[:,None]*rough*.7)[...,None]
        along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        turns=max(1,round(math.tau*r.max()/tile)); U=np.linspace(0,turns,seg+1)[None,:]; V=(along/tile)[:,None]
        up=o[...,2]; m=np.clip(smooth(-.1,.75,up)*(moss+.5*noise(q,55.,seed+9)),0,1)
        s.grid(q,U,V,np.stack([m,shade*(.62+.38*smooth(-.8,.6,up)),np.full_like(m,.5)],-1),flip=True)
    def save(s,name,mats,solid=True):
        v=np.vstack(s.v); lo=v.min(0); hi=v.max(0); at=np.round(A((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]),1); w=(v-at)*A(.01,-.01,.01)
        f=np.vstack(s.f); a,b,c,d=(v[f[:,i]] for i in range(4)); area=np.linalg.norm(np.cross(c-a,d-b),axis=1); f=f[area>.02]
        me=bpy.data.meshes.new(name); me.from_pydata(w.tolist(),[],f[:,::-1].tolist()); uv=np.vstack(s.uv); col=np.clip(np.vstack(s.c),0,1)
        li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[li].astype(np.float32).ravel())
        ca=me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER'); ca.data.foreach_set('color_srgb',np.c_[col[li],np.ones(len(li))].astype(np.float32).ravel())
        me.materials.append(bpy.data.materials.get(mats) or bpy.data.materials.new(mats)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
        # Weld the doubled seam for smooth normals. UVs live on the corners and stay.
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0015); bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB',bake_anim=False)
        pieces[name]=dict(at=at.tolist(),solid=solid,mat=mats,size=(hi-lo).round().tolist(),tris=2*len(f)); print('FORM',name,pieces[name],flush=True)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
listing=OUT.parent/'Stuecke.json'; pieces=json.loads(listing.read_text()) if listing.exists() and only else {}
def want(n): return not only or n in only

def frames(c):
    d=np.gradient(c,axis=0); flat=d*A(1,1,0); flat/=np.linalg.norm(flat,axis=1)[:,None]; side=np.stack([-flat[:,1],flat[:,0],np.zeros(len(c))],1)
    return flat,side
def walkway(name):
    c,w,t=deck(name,14.); R=rng(name); seed=int(R.integers(1000)); flat,side=frames(c); n=len(c); s=np.linspace(0,1,n)
    along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    k=96; th=np.linspace(0,math.tau,k,endpoint=False); co,si=np.cos(th),np.sin(th)
    # A fallen trunk: level in the middle, rounded shoulders, a steep flank to grab, a heavy belly.
    X=np.sign(co)*np.abs(co)**.60; Z=np.where(si>0,np.abs(si)**.55*40,-np.abs(si)**.95*(t-40))-40
    a1=lambda size,sd: noise(np.c_[along,along*0,along*0],size,sd)
    width=w/2*(1+.05*a1(260.,seed)); left=1.02+.10*a1(330.,seed+31)+.05*a1(120.,seed+32); right=1.02+.10*a1(330.,seed+33)+.05*a1(120.,seed+34)
    bow=1+.12*a1(420.,seed+1)+{'K1':.18,'M1':.0,'S3':.05,'A3':.05}.get(name,.42)*np.sin(np.pi*s)   # M1 and S3 stay slim: a standing runner fits underneath
    wide=np.where(X[None]>0,right[:,None],left[:,None])*width[:,None]
    P=c[:,None]+side[:,None]*(X[None]*wide)[...,None]+A(0,0,1)*(np.where(Z<-40,(Z+40)*bow[:,None]-40,Z))[...,None]
    out=side[:,None]*co[None,:,None]+A(0,0,1)*si[None,:,None]
    wall=smooth(.35,-.25,np.sin(th))[None,:]          # 0 on the walking surface, 1 on flank and underside
    q=P*1.; lump=noise(q,A(130,130,70),seed+2)*11+noise(q,48.,seed+3)*5
    ridge=np.abs(np.sin(th*9+along[:,None]/170+1.6*noise(q,180.,seed+4)))**1.5*7
    P=P+out*((lump-ridge)*wall)[...,None]
    P[...,2]+=(noise(q,95.,seed+6)*1.6+noise(q,240.,seed+7)*1.6)*(1-wall)
    # Broken ends: fibres of different length, the face stays steep enough to grab.
    for e,sign in ((0,-1),(n-1,1)):
        P[e]+=flat[e]*(sign*(noise(P[e],34.,seed+8)*13+noise(P[e],90.,seed+9)*10))[:,None]
    ends=[]
    for e,sign in ((0,-1),(n-1,1)):
        rings=[]; mid=c[e]+A(0,0,-t*.46)
        for f in (.93,.75,.5,.25,.02):
            r=mid+(P[e]-mid)*f; r=r+flat[e]*(sign*((1-f)*6+noise(r,26.,seed+11)*7))[:,None]; rings.append(r)
        ends.append(np.stack(rings))
    P=np.concatenate([ends[0][::-1],P,ends[1]]); cap=5
    v=np.r_[along[0]-np.linspace(150,30,cap),along,along[-1]+np.linspace(30,150,cap)]/300.
    mid=P[len(P)//2]; arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([mid,mid[:1]]),axis=0),axis=1))]; U=(arc/arc[-1]*max(2,round(arc[-1]/300)))[None,:]
    top=np.r_[np.zeros(cap),np.ones(n),np.zeros(cap)][:,None]*smooth(-.35,.35,si)[None,:]
    m=np.clip(top*(.80+.55*noise(P,120.,seed+12)+.25*noise(P,40.,seed+13)),0,1)
    ao=(.40+.60*smooth(-.75,.45,si))[None,:]*(.88+.12*noise(P,60.,seed+14))
    S=Shape(); S.grid(P,U,v[:,None],np.stack([m,ao,np.full_like(m,R.random())],-1),flip=True); S.save(name,'Holz')
    # ornament: braided roots along flank and belly, short hanging rootlets
    S=Shape()
    for j in range(13):
        a0=R.uniform(-2.95,-.2); tw=R.uniform(-1.4,1.4); i0=int(n*R.uniform(0,.28)); i1=int(n*R.uniform(.62,.98)); idx=np.linspace(i0,i1,9).astype(int); path=[]
        for u,i in zip(np.linspace(0,1,9),idx):
            a=np.clip(a0+tw*(u-.5)+.25*math.sin(5*u+j),-2.95,-.20); x=math.copysign(abs(math.cos(a))**.60,math.cos(a)); z=-40-abs(math.sin(a))**.95*(t-40)*bow[i]
            path.append(c[i]+side[i]*x*((right if x>0 else left)[i]*width[i]+5)+A(0,0,z-2))
        r=R.uniform(8,24); S.tube(path,[r*.35,r,r*1.1,r*.8,r*.25],9,110.,.14,seed+20+j,.45,.7)
    for j in range(int(along[-1]/95)):
        i=int(R.integers(3,n-3)); x=R.uniform(-.92,.92); base=c[i]+side[i]*x*width[i]+A(0,0,-t*(.82 if abs(x)<.7 else .5)); L=R.uniform(35,190)*(1 if c[i][2]-ground(*c[i][:2])>260 else .3); sw=R.uniform(-14,14,2)
        S.tube([base,base+A(sw[0],sw[1],-L*.5),base+A(-sw[0]*.4,sw[1]*1.3,-L)],[R.uniform(2.2,4.5),2.2,.7],5,60.,.1,j,.1,.55)
    S.save(name+'_Z','Holz',False)
def legs(name,at):
    """Roots that carry a walkway down to the ground beside the lane: bundles that leave the flank, bend and spread."""
    c,w,t=deck(name); flat,side=frames(c); R=rng(name+'L'); S=Shape(); k=0
    for f in at:
        i=int(f*(len(c)-1))
        for sg in (-1,1):
            q=c[i]+side[i]*sg*(w*.52+R.uniform(20,70))+flat[i]*R.uniform(-60,60); g=ground(q[0],q[1])
            if distance(ROUTE,q[0],q[1])<400 or c[i][2]-t-g<60: continue
            for e in range(4):
                o=(e-1.5)*R.uniform(55,85); start=c[i]+flat[i]*o*1.7+side[i]*sg*w*R.uniform(.16,.34)+A(0,0,-t*R.uniform(.75,.95)); foot_=q+flat[i]*o*1.3+side[i]*sg*R.uniform(-40,60); gf=ground(foot_[0],foot_[1]); tip=foot_+flat[i]*o*R.uniform(.8,1.8)+side[i]*sg*R.uniform(80,190); gt=ground(tip[0],tip[1])
                knee=start*.45+A(foot_[0],foot_[1],gf)*.55+side[i]*sg*R.uniform(15,45); r0=R.uniform(24,40)
                S.tube([start,knee,A(foot_[0],foot_[1],gf+18),A(tip[0],tip[1],gt-18)],[r0*1.5,r0*.95,r0*1.1,r0*.35],14,220.,.15,k,.55,.8); k+=1
    if S.n: S.save(name+'_B','Holz')
def slab(name):
    x0,x1,y,sg,lo,hi=WALLS[name]; R=rng(name); seed=int(R.integers(999)); L=x1-x0; T=175.; rad=62.
    per=[]
    step=17.
    for x in np.arange(rad,L-rad,step): per.append((x0+x,0.,0))
    for a in np.linspace(0,math.pi/2,7)[:-1]: per.append((x1-rad+rad*math.sin(a),rad-rad*math.cos(a),1))
    for z in np.arange(rad,T-rad,step): per.append((x1,z,1))
    for a in np.linspace(0,math.pi/2,7)[:-1]: per.append((x1-rad+rad*math.cos(a),T-rad+rad*math.sin(a),1))
    for x in np.arange(rad,L-rad,step): per.append((x1-x,T,2))
    for a in np.linspace(0,math.pi/2,7)[:-1]: per.append((x0+rad-rad*math.sin(a),T-rad+rad*math.cos(a),1))
    for z in np.arange(rad,T-rad,step): per.append((x0,T-z,1))
    for a in np.linspace(0,math.pi/2,7)[:-1]: per.append((x0+rad-rad*math.cos(a),rad-rad*math.sin(a),1))
    per=np.array(per); base=min(ground(x,y+sg*80) for x in np.linspace(x0,x1,9))-60; k=len(per)
    u=(per[:,0]-x0)/L; top=hi-230*u**1.6*(1 if name!='W2' else 0)-(230*(1-u)**1.6 if name=='W2' else 0)+26*np.sin(per[:,0]/140+seed)+17*np.sin(per[:,0]/61+2*seed)
    rows=np.linspace(0,1,70); P=np.empty((len(rows),k,3)); P[...,0]=per[:,0]; P[...,1]=per[:,1]; P[...,2]=base+rows[:,None]*(top-base)
    n=np.zeros((k,3)); nxt=np.roll(per[:,:2],-1,0)-np.roll(per[:,:2],1,0); n[:,0]=nxt[:,1]; n[:,1]=-nxt[:,0]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    face=(per[:,2]==0)[None,:]; q=P*1.
    lift=np.where(face,noise(q,A(620,620,640),seed)*4.,noise(q,A(170,170,420),seed+1)*20+noise(q,A(60,60,200),seed+2)*8)
    foot=np.where(face,16,55)*np.exp(-(P[...,2]-base-60)/75); P=P+n[None]*(lift+foot)[...,None]
    rings=[P]; mid=np.stack([per[:,0],np.full(k,T/2),top],1)
    for f,z in ((.8,9),(.5,14),(.2,16),(.0,17)):
        r=mid*1.; r[:,0]=np.clip(per[:,0],x0+rad,x1-rad)*(1-f)+per[:,0]*f; r[:,1]=T/2+(per[:,1]-T/2)*f; r[:,2]=np.interp(r[:,0],np.sort(per[:,0]),top[np.argsort(per[:,0])])+z*.35; rings.append(r[None])
    P=np.concatenate(rings); rr=len(P); P[...,1]=y+sg*P[...,1]
    lenp=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([per[:,:2],per[:1,:2]]),axis=0).T))]; U=np.round(lenp[-1]/300)*lenp/lenp[-1]
    m=np.zeros((rr,k)); m[70:]=.85; m[:70]=np.clip(smooth(top-90,top+20,P[:70,:,2])*.8+.35*smooth(base+200,base+40,P[:70,:,2])+.22*noise(P[:70],110.,seed+4),0,1)*np.where(face,.75,1); ao=.5+.5*smooth(base,base+330,P[...,2])
    S=Shape(); S.grid(P,U[None,:],P[...,2][:,:1]/300.,np.stack([m,ao,np.full_like(m,.4)],-1),flip=sg<0); S.save(name,'Holz')
    S=Shape()
    zt=lambda x: float(np.interp(x,np.sort(per[:,0]),top[np.argsort(per[:,0])])); W=lambda x,d,z: A(x,y+sg*d,z)
    for j in range(5):       # heavy roots riding on the crest
        n=9; xs=np.linspace(x0-R.uniform(-30,40),x1+R.uniform(-30,40),n); ph=R.uniform(0,6); d0=30+27*j; r=R.uniform(20,36)
        S.tube([W(x,np.clip(d0+26*math.sin(ph+i*1.1),r+6,190),zt(np.clip(x,x0+5,x1-5))+10+16*math.sin(ph*2+i*1.3)) for i,x in enumerate(xs)],[r*.6,r,r*1.15,r,r*1.1,r*.9,r*.6],13,200.,.14,seed+20+j,.8,.9)
    for j in range(13):      # and down the far side and both ends, the running face stays clean
        x=x0+L*(j+.5)/13+R.uniform(-50,50); r=R.uniform(16,42); dx=R.uniform(-160,160); x2=np.clip(x+dx*.5,x0+10,x1-10); g=ground(x+dx,y+sg*(T+120)); z=zt(np.clip(x,x0+5,x1-5))
        S.tube([W(x-dx*.2,95,z+6),W(x,T+2,z-60),W(x2,T+14,(z+g)*.5),W(x+dx*.8,T+50,g+70),W(x+dx*1.2,T+R.uniform(120,230),g-25)],[r*.7,r,r*1.1,r*1.3,r*.6],13,190.,.14,seed+40+j,.55,.8)
    for e,sx in ((x0,-1),(x1,1)):
        for j in range(4):
            r=R.uniform(20,40); d=35+R.uniform(0,125); g=ground(e+sx*120,y+sg*d); z=zt(np.clip(e,x0+5,x1-5)); S.tube([W(e-sx*70,d,z+4),W(e+sx*2,d+8,z-90),W(e+sx*(12+8*j),d+R.uniform(-15,25),(z+g)*.5),W(e+sx*55,d+R.uniform(-5,40),g+60),W(e+sx*R.uniform(110,190),d+R.uniform(0,80),g-22)],[r*.7,r,r*1.05,r*1.3,r*.6],13,190.,.14,seed+70+j,.55,.8)
    S.save(name+'_Z','Holz',False)
def stump(name):
    x,y,r,top=STUMPS[name]; R=rng(name); seed=int(R.integers(999)); k=168; th=np.linspace(0,math.tau,k,endpoint=False); g=min(ground(x+math.cos(a)*r,y+math.sin(a)*r) for a in th[::12])-50
    z=np.linspace(g,top-14,int((top-g)/16)); lob=1+.060*np.sin(3*th+seed)+.040*np.sin(5*th+2*seed)+.022*np.sin(8*th+3*seed)
    d=np.stack([np.cos(th),np.sin(th),th*0],1)
    P=A(x,y,0)+d[None]*((r*lob)[None,:]*(1+.10*((top-z)/(top-g))**1.4)[:,None])[...,None]+A(0,0,1)*z[:,None,None]; q=P*1.   # wider towards the foot
    rough=noise(q,A(260,260,520),seed)*7+noise(q,A(60,60,260),seed+1)*3.2-np.abs(np.sin(th*11+noise(q,A(300,300,700),seed+2)*2.2))**2*11
    P=P+d[None]*(rough+46*np.exp(-(z-g-50)/95)[:,None])[...,None]
    rings=[P]
    for f,h in ((.985,4),(.95,11),(.86,14),(.7,14),(.5,14),(.3,14),(.12,14),(.005,14)):
        c=A(x,y,0)+d*(r*lob*f)[:,None]+A(0,0,top-14+h); c[:,2]+=noise(c,110.,seed+3)*2.2*(f<.9); rings.append(c[None])
    P=np.concatenate(rings); n=len(z); U=np.linspace(0,round(math.tau*r/300),k+1)[None,:]; V=np.r_[z/300.,z[-1]/300.+np.array([.02,.06,.14,.3,.5,.75,.95,1.1])][:,None]
    m=np.zeros(P.shape[:2]); m[n:]=np.clip(.85+.5*noise(P[n:],130.,seed+5),0,1); m[:n]=np.clip(smooth(top-130,top,z)[:,None]*(.6+.6*noise(q,70.,seed+6))+.4*smooth(g+260,g+60,z)[:,None]+.2*noise(q,150.,seed+7),0,1)
    ao=np.r_[.5+.5*smooth(g,g+350,z),np.ones(8)][:,None]*np.ones((1,k))
    S=Shape(); S.grid(P,U,V,np.stack([m,ao,np.full_like(m,.6)],-1),flip=True); S.save(name,'Holz')
    S=Shape()
    for j in range(9):       # buttress roots at the foot, low enough not to spoil the climb
        a=j*math.tau/9+R.uniform(-.2,.2); e=A(math.cos(a),math.sin(a),0); L=R.uniform(150,330); tip=A(x,y,0)+e*(r+L); r0=R.uniform(26,42)
        if distance(ROUTE,tip[0],tip[1])<330: continue
        S.tube([A(x,y,g+105)+e*(r*.9),A(x,y,g+72)+e*(r+L*.35),A(tip[0],tip[1],ground(tip[0],tip[1])-16)],[r0,r0*.85,r0*.3],12,180.,.13,seed+40+j,.7,.85)
    def skin(a,h,off):
        """Point on the side of the stump at angle a and height h above the foot."""
        q=1+.060*math.sin(3*a+seed)+.040*math.sin(5*a+2*seed)+.022*math.sin(8*a+3*seed); rr=r*q*(1+.10*((top-h)/(top-g))**1.4)+46*math.exp(-(h-g-50)/95)
        return A(x+math.cos(a)*(rr+off),y+math.sin(a)*(rr+off),h)
    for j in range(13):      # climbing roots, half sunk into the bark so that hands still meet wood
        a=j*math.tau/13+R.uniform(-.2,.2); tw=R.uniform(-.55,.55); ph=R.uniform(0,6); hi=top-R.uniform(18,(top-g)*.35); r0=R.uniform(9,19)
        S.tube([skin(a+tw*t+.05*math.sin(ph+7*t),hi*(1-t)+(g+70)*t,-r0*.35) for t in np.linspace(0,1,12)],[r0*.35,r0*.7,r0,r0*1.15,r0*1.35],8,120.,.14,seed+60+j,.55,.85)
    for j in range(34):      # torn bark under the broken edge
        a=j*math.tau/34+R.uniform(-.07,.07); L=R.uniform(60,190); r0=R.uniform(10,20)
        S.tube([skin(a,top-L,-r0*.8),skin(a+R.uniform(-.03,.03),top-L*.45,-r0*.35),skin(a+R.uniform(-.04,.04),top-R.uniform(6,26),R.uniform(0,9))],[r0*.5,r0,r0*.3],7,90.,.16,seed+90+j,.75,.9)
    S.save(name+'_Z','Holz',False)
def gate(name):
    x,y,yaw,z,half=GATES[name]; a=math.radians(yaw); s=A(-math.sin(a),math.cos(a),0); f=A(math.cos(a),math.sin(a),0); c=A(x,y,z); S=Shape(); R=rng(name)
    rim=[(-half-20,-85),(-half-44,40),(-half+6,150),(-half*.62,196),(0,203),(half*.62,196),(half-6,150),(half+44,40),(half+20,-85)]
    S.tube([c+s*u+A(0,0,v) for u,v in rim],[62,56,52,50,50,50,52,56,62],20,220.,.05,int(R.integers(99)),.8,.9); S.save(name,'Holz')
    # Wild roots over the arch. They grow out of the ground beside the walkway and leave the passage free.
    S=Shape(); pts=np.array(rim,float); mid=A(0,60)
    def arch(t,out,fwd):
        i=t*(len(pts)-1); k=min(int(i),len(pts)-2); q=pts[k]*(1-i+k)+pts[k+1]*(i-k); d=q-mid; q=q+d/np.linalg.norm(d)*out; return c+s*q[0]+f*fwd+A(0,0,q[1])
    def soil(u,fwd):
        if z-ground(x,y)>500: u=math.copysign(half+14,u); q=c+s*u+f*fwd; return A(q[0],q[1],z-150)   # high walkway: rooted in its flank
        q=c+s*u+f*fwd; return A(q[0],q[1],ground(q[0],q[1])-25)
    for j in range(11):
        sg=1 if j%2 else -1; ph=R.uniform(0,6); r0=R.uniform(11,27); reach=R.uniform(.55,1.) if j>3 else 1.; o0=R.uniform(18,44); side0=R.uniform(-70,70); foot_=sg*(half+R.uniform(120,330)); ts=np.linspace(.12,reach,9); path=[]
        for t in ts: path.append(arch(t if sg<0 else 1-t,o0+16*math.sin(ph+6*t),side0*(1-t*.7)+46*math.sin(ph*2+5*t)))
        low=soil(foot_,side0*1.8); S.tube([low,(low*.5+path[0]*.5)+s*sg*R.uniform(20,60),*path],[r0*1.25,r0*1.2,r0,r0*.95,r0*.8,r0*.55,r0*.2],10,130.,.15,20+j,.7,.82)
    for j in range(5):       # a few side shoots, bent along the arch
        t=R.uniform(.16,.84); w=R.uniform(-45,45); p=arch(t,34,w); d=p-(c+A(0,0,70)); d/=np.linalg.norm(d); L=R.uniform(70,190); r0=R.uniform(7,13); lean=s*R.uniform(-1,1)*L
        S.tube([p-d*20,p+d*L*.30+lean*.35+f*R.uniform(-20,20),p+d*L*.42+lean*.85+f*R.uniform(-40,40),p+d*L*.38+lean*1.3+f*R.uniform(-50,50)],[r0,r0*.8,r0*.5,.8],7,90.,.14,60+j,.6,.8)
    for j in range(16):      # short threads under the crown, above the head of a sliding runner
        t=R.uniform(.34,.66); p=arch(t,-48,R.uniform(-38,38)); L=R.uniform(12,42); S.tube([p,p+A(R.uniform(-5,5),R.uniform(-5,5),-L*.6),p+A(R.uniform(-8,8),R.uniform(-8,8),-L)],[2.4,1.8,.6],5,60.,.1,j,.1,.55)
    S.save(name+'_Z','Holz',False)
def bole(i,toward,z):
    """Start of a bough inside the living trunk, in the direction that still has wood at this height."""
    x,y,s,yaw=GIANTS[i]; want_=math.degrees(math.atan2(toward[1]-y,toward[0]-x)); best=None
    for d in range(0,181,15):
        for sg in (1,-1):
            r=girth(i,z,want_+sg*d)
            if r and r>120 and best is None: best=(want_+sg*d,r)
    a=math.radians(best[0]); return A(x+math.cos(a)*best[1]*.55,y+math.sin(a)*best[1]*.55,z)
def bough(name,start,over,end,r0,r1,r2,seed=1):
    S=Shape(); p,o,e=A(*start),A(*over),A(*end); m=p*.5+o*.5+A(0,0,np.linalg.norm(o-p)*.055)
    S.tube([p,m,o,e],[r0,(r0+r1)/2*1.04,r1,r2],22,280.,.075,seed,.9,.85); S.save(name,'Holz')
    S=Shape(); R=rng(name)
    for j in range(16):
        t=R.uniform(.12,.95); q=p*(1-t)**2+m*2*t*(1-t)+o*t*t; L=R.uniform(60,330); S.tube([q-A(0,0,r1*.6),q+A(R.uniform(-15,15),R.uniform(-15,15),-L*.55),q+A(R.uniform(-22,22),R.uniform(-22,22),-L)],[3.4,2.6,.8],5,70.,.1,j,.1,.6)
    for j in range(3):
        ph=j*2.1; S.tube([p*(1-t)**2+m*2*t*(1-t)+o*t*t+A(0,0,math.sin(ph+5*t)*r1*.9)+np.cross((o-p)/np.linalg.norm(o-p),A(0,0,1))*math.cos(ph+5*t)*(r0*(1-t)+r1*t) for t in np.linspace(.05,1,8)],[11,14,12,9,5],9,120.,.12,j+50,.6,.8)
    S.save(name+'_Z','Holz',False)
def pillar(name,x,y,top):
    S=Shape(); g=ground(x,y); R=rng(name); S.tube([A(x,y,g-60),A(x+12,y-10,g+500),A(x-14,y+8,g+1300),A(x+20,y+4,top)],[150,118,108,88],36,300.,.05,7,.25,.85); S.save(name,'Holz')
    S=Shape()
    for j in range(7):
        a=j*math.tau/7+.3; e=A(math.cos(a),math.sin(a),0); L=R.uniform(130,260); tip=A(x,y,0)+e*(110+L); S.tube([A(x,y,g+130)+e*85,A(x,y,g+60)+e*(100+L*.4),A(tip[0],tip[1],ground(tip[0],tip[1])-15)],[32,26,9],11,160.,.13,j,.7,.85)
    S.save(name+'_Z','Holz',False)
def cap():
    """Mushroom step, 3.2 m wide with a level top. UV as in M_Pilz: 0 to .5 gills, .5 to 1 upper side."""
    k=144; th=np.linspace(0,math.tau,k,endpoint=False); wav=1+.055*np.sin(5*th+.4)+.03*np.sin(11*th)
    prof=[(24,-128,0),(30,-96,.05),(44,-72,.10),(75,-54,.18),(110,-40,.27),(140,-26,.37),(157,-13,.45),(161,-6,.49),(159,-1,.505),(150,2,.54),(130,4,.6),(95,6,.7),(55,7,.83),(20,7.5,.95),(1,7.5,1)]
    P=[];V=[]
    for r,z,v in prof:
        w=1+(wav-1)*smooth(40,160,r); q=np.stack([np.cos(th)*r*w,np.sin(th)*r*w,np.full(k,float(z))+3.2*np.sin(9*th+1)*smooth(120,160,r)],1); P.append(q); V.append(v)
    P=np.stack(P); S=Shape(); S.grid(P,np.linspace(0,1,k+1)[None,:],np.array(V)[:,None],np.ones(P.shape),flip=True)
    S.save('Kappe','Pilz')
def gras():
    """One clump of tall meadow grass, 1.1 m high and 1.5 m wide. Vertex colour R: height, G: shade, B: tone."""
    S=Shape(); R=rng('Gras')
    for j in range(74):
        a=R.uniform(0,math.tau); r=R.uniform(0,1)**.6*62; b=A(math.cos(a)*r,math.sin(a)*r,-6); L=R.uniform(62,122)*(1-.25*r/62); lean=A(math.cos(a+R.normal(0,.5)),math.sin(a+R.normal(0,.5)),0); bend=R.uniform(.12,.55); t=np.linspace(0,1,5); c=b+A(0,0,1)*(L*t*(1-.22*bend*t))[:,None]+lean*(L*bend*t**2)[:,None]; yaw=R.uniform(0,math.tau); s=A(math.cos(yaw),math.sin(yaw),0); w=np.array([1.5,1.7,1.35,.8,.06])*R.uniform(.8,1.3); P=np.stack([c-s*w[:,None],c+s*w[:,None]],1); S.v.append(P.reshape(-1,3)); S.uv.append(np.stack([np.tile([0.,1.],5),np.repeat(t,2)],1)); S.c.append(np.stack([np.repeat(t,2),np.repeat(.35+.65*t,2),np.full(10,R.random())],1)); i=np.arange(4)[:,None]*2+S.n; S.f.append(np.concatenate([i,i+1,i+3,i+2],1)); S.n+=10
        if j%6==0:   # seed heads
            e=c[-1]; q=c[-1]-c[-2]; q/=np.linalg.norm(q)
            for k in range(2): s2=A(-s[1],s[0],0) if k else s; P=np.stack([np.stack([e-q*13-s2*.2,e-q*13+s2*.2]),np.stack([e-q*7-s2*1.7,e-q*7+s2*1.7]),np.stack([e+q*2-s2*.2,e+q*2+s2*.2])]); S.v.append(P.reshape(-1,3)); S.uv.append(np.tile([0.,1.],(6,1))); S.c.append(np.tile([1.,1.,1.],(6,1))); i=np.arange(2)[:,None]*2+S.n; S.f.append(np.concatenate([i,i+1,i+3,i+2],1)); S.n+=6
    S.save('Gras','Gras')
jobs=[('Gras',gras,())]+[(n,walkway,(n,)) for n in DECKS]+[(n,slab,(n,)) for n in WALLS]+[(n,stump,(n,)) for n in STUMPS]+[(n,gate,(n,)) for n in GATES]+[('Kappe',cap,())]
for n,f in {'M1':(.55,.9),'M2':(.12,.5),'M3':(.12,.5,.9),'M4':(.1,.5),'M5':(.05,.4),'N1':(.6,.95),'N2':(.1,.55),'N3':(.12,.5,.9),'N4':(.05,.35),'S1':(.6,.95),'S2':(.1,.5),'S3':(.12,.5,.9),'S4':(.1,.5),'A1':(.6,.95),'A2':(.1,.5),'A3':(.12,.5,.9),'A4':(.1,.5)}.items(): jobs.append((n+'_B',legs,(n,f)))
for n,(x,y,z,dirn,sup) in VINES.items():
    if sup is None: continue
    if sup[0]=='giant': p=bole(sup[1],(x,y),z+190)
    else: p=A(*sup[1],z+90)
    o=A(x,y,z+26); d=(o-p)*A(1,1,0); d/=np.linalg.norm(d); jobs.append(('Ast_'+n,bough,('Ast_'+n,p,o,o+d*230+A(0,0,34),84,38,9)))
    if sup[0]=='pillar': jobs.append(('Saeule_'+n,pillar,('Saeule_'+n,*sup[1],2700)))
# Boughs that carry the high line.
for j,(i,n,f) in enumerate([(2,'K1',.70),(3,'K1',.42),(1,'K2',.05),(4,'K2',.72),(3,'K5',.62)]):
    c,w,t=deck(n); q=c[int(f*(len(c)-1))]+A(0,0,-t+4); p=bole(i,q,q[2]-150); d=(q-p)*A(1,1,0); d/=np.linalg.norm(d); jobs.append(('Trag_%d'%j,bough,('Trag_%d'%j,p,q,q+d*w*.42+A(0,0,22),98,64,30,j+3)))
for n,f,a in jobs:
    if want(n): f(*a)
listing.write_text(json.dumps(pieces,indent=0)); print('FORMEN',len(pieces),'pieces',sum(p['tris'] for p in pieces.values()),'triangles')
