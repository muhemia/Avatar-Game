"""Shared Blender tools for Keiler.py and Vogel.py: distance fields, plates, feathers, fur cards, painting, skeleton, export.
Centimetres, +X forward, +Z up. Own work, no third-party meshes or images."""
import bpy, numpy as np, math
import openvdb as vdb
from pathlib import Path
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]
D=bpy.data.objects
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rgb(*c): return np.array(c,float)/255.
def mix(a,b,w): w=np.asarray(w)[...,None]; return a*(1-w)+b*w
def lattice(P,seed=0):
    """value noise, 0..1"""
    P=np.asarray(P,np.float32); i=np.floor(P).astype(np.int64); f=P-i; f=f*f*(3-2*f); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                h=((i[...,0]+a)*73856093)^((i[...,1]+b)*19349663)^((i[...,2]+c)*83492791)^(seed*2654435761); h=(h^(h>>13))*1274126177; h=((h^(h>>16))&0xffff)/65535.
                r=r+h.astype(np.float32)*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r
def curve(P,n):
    """Catmull-Rom through control points"""
    P=np.array(P,float); E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); t=np.linspace(0,len(P)-1-1e-6,n); i=t.astype(int); f=(t-i)[:,None]
    a,b,c,d=E[i],E[i+1],E[i+2],E[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def grid(nu,nv,base=0): return [(base+i*nv+j,base+(i+1)*nv+j,base+(i+1)*nv+j+1,base+i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]

class Field:
    """Smoothly blended distance field"""
    def __init__(s,lo,hi,h): s.h=h; s.lo=np.array(lo,float); s.ax=[np.arange(l,u+h,h,dtype=np.float32) for l,u in zip(lo,hi)]; s.D=np.full([len(a) for a in s.ax],99.,np.float32)
    def sub(s,lo,hi):
        r=[]
        for a,l,u in zip(s.ax,lo,hi): i=np.searchsorted(a,l); j=np.searchsorted(a,u); r.append(slice(max(i-1,0),j+1))
        r=tuple(r); return r,np.meshgrid(*[a[q] for a,q in zip(s.ax,r)],indexing='ij',sparse=True)
    def mix(s,r,d,k,cut=False):
        o=s.D[r]
        if cut: h=np.maximum(k-np.abs(-d-o),0)/k; s.D[r]=np.maximum(o,-d)+h*h*k*.25
        else: h=np.maximum(k-np.abs(d-o),0)/k; s.D[r]=np.minimum(o,d)-h*h*k*.25
    def ball(s,c,r,k=6,cut=False,rot=0,yaw=0):
        """ellipsoid, rot pitches the nose up in degrees"""
        c=np.array(c,float); r=np.array(r,float); R=r.max()+k+4; q,(X,Y,Z)=s.sub(c-R,c+R); x,y,z=X-c[0],Y-c[1],Z-c[2]
        if yaw: a=np.radians(yaw); x,y=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a)
        if rot: a=np.radians(rot); x,z=x*np.cos(a)+z*np.sin(a),-x*np.sin(a)+z*np.cos(a)
        k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; s.mix(q,(k0*(k0-1)/k1).astype(np.float32),k,cut)
    def limb(s,pts,k=4,flat=None,cut=False):
        """chain of (x,y,z,r) round cones, joined first and blended once. flat squeezes the width"""
        A=np.array(pts,float); R=A[:,3].max()+k+3; q,(X,Y,Z)=s.sub(A[:,:3].min(0)-R,A[:,:3].max(0)+R); f=flat or 1.; Dm=None
        for a,b in zip(A[:-1],A[1:]):
            ba=(b-a)[:3]; ba2=(ba**2).sum()+1e-9; px,py,pz=X-a[0],Y-a[1],Z-a[2]; t=np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/ba2,0,1)
            d=np.sqrt((px-t*ba[0])**2+((py-t*ba[1])/f)**2+(pz-t*ba[2])**2)-(a[3]+t*(b[3]-a[3])); Dm=d if Dm is None else np.minimum(Dm,d)
        s.mix(q,(Dm*min(1.,.5+.5*f)).astype(np.float32),k,cut)
    def object(s,name,mat,tris,smooth=3):
        g=vdb.FloatGrid(10.); g.copyFromArray(s.D); P,T,Q=g.convertToPolygons(isovalue=0.,adaptivity=0.); P=P*s.h+s.lo
        me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],[tuple(t) for t in T[:,::-1].tolist()]+[tuple(t) for t in Q[:,::-1].tolist()]); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
        Vt=P[Q[:,::-1]]; vol=(np.cross(Vt[:,1]-Vt[:,0],Vt[:,2]-Vt[:,0])*(Vt[:,0]-P.mean(0))).sum()   # faces must look outwards
        if vol<0: me.flip_normals()
        modify(o,'SMOOTH',iterations=smooth,factor=.4); n=sum(len(p.vertices)-2 for p in me.polygons); modify(o,'DECIMATE',ratio=min(1.,tris/n),use_symmetry=True,symmetry_axis='Y')
        me.materials.append(material(mat)); active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0025); bpy.ops.object.mode_set(mode='OBJECT')
        me.uv_layers[0].name='UV'; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
def material(n,c=(.5,.5,.5)):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
def active(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def modify(o,kind,**k):
    m=o.modifiers.new(kind,kind); [setattr(m,a,b) for a,b in k.items()]; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name)
def clear():
    for o in list(D): D.remove(o)
    bpy.context.scene.unit_settings.scale_length=.01

class Part:
    """Collects many small pieces into one mesh with colour, two UV sets and the bone weights of each piece"""
    def __init__(s): s.V=[];s.F=[];s.U=[];s.C=[];s.E=[];s.N=[];s.at=[];s.n=0
    def add(s,V,F,U,color=(1,1,1),extra=(0,0),normal=None,at=None):
        """extra goes into the second UV set. at: (n) tag per vertex, a bone name or a skin position"""
        V=np.asarray(V,float).reshape(-1,3); k=len(V); s.F+=[tuple(s.n+i for i in f) for f in F]; s.V.append(V); s.U.append(np.asarray(U,float).reshape(-1,2)); s.C.append(np.broadcast_to(np.asarray(color,float),(k,3))); s.E.append(np.broadcast_to(np.asarray(extra,float),(k,2)))
        s.N.append(np.broadcast_to(np.asarray(normal if normal is not None else (0,0,0),float),(k,3))); s.at+=[at]*k; s.n+=k
    def make(s,name,mat,normals=False):
        V=np.vstack(s.V); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],s.F); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(material(mat)); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
        me.uv_layers.new(name='UV').data.foreach_set('uv',np.vstack(s.U)[vi].astype(np.float32).ravel()); me.uv_layers.new(name='UV2').data.foreach_set('uv',np.vstack(s.E)[vi].astype(np.float32).ravel()); me.uv_layers.active=me.uv_layers['UV']
        c=me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER'); c.data.foreach_set('color',np.concatenate([np.clip(np.vstack(s.C),0,1)**2.2,np.ones((s.n,1))],1)[vi].astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        if normals: me.normals_split_custom_set(nz(np.vstack(s.N))[vi].tolist())
        return o
def tube(part,P,r,n=9,at=None,color=(1,1,1),uv0=0.):
    P=np.asarray(P,float); r=np.asarray(r,float); T=nz(np.gradient(P,axis=0)); N=nz(np.cross(T,np.array([.2,.1,1.]))); B=np.cross(T,N); a=np.linspace(0,2*np.pi,n); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    V=P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None]); U=np.stack(np.broadcast_arrays(np.linspace(0,1,n)[None],(uv0+L/max(L[-1],1e-6))[:,None]),-1); part.add(V,grid(len(P),n),U,color,at=at)
def ball(part,c,axis,R,span=.62,at=None,rows=12,cols=21):
    """Eye: dome whose pole looks along axis, the UV centre is the pupil"""
    ax=nz(np.array(axis,float)); u=nz(np.cross([0,0,1.],ax)); w=np.cross(ax,u); th=np.linspace(0,np.pi*span,rows); ph=np.linspace(0,2*np.pi,cols)
    V=np.array(c)+R*(np.cos(th)[:,None,None]*ax+np.sin(th)[:,None,None]*(np.cos(ph)[None,:,None]*u+np.sin(ph)[None,:,None]*w)); q=(th/np.pi/span)[:,None]; U=np.stack([.5+.5*q*np.cos(ph)[None],.5+.5*q*np.sin(ph)[None]],-1); F=grid(rows,cols); part.add(V,F,U,at=at)

class Surface:
    """Triangle samples of a mesh for planting plates, feathers and hair"""
    def __init__(s,o,seed=3):
        me=o.data; s.rng=np.random.default_rng(seed); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); s.P=P.reshape(-1,3).astype(float); N=np.empty(len(me.vertices)*3,np.float32); me.vertex_normals.foreach_get('vector',N); s.N=N.reshape(-1,3).astype(float)
        me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); s.T=T.reshape(-1,3); p=s.P[s.T]; s.A=.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1); s.mid=p.mean(1); s.mn=nz(s.N[s.T].mean(1))
    def sample(s,w,n):
        p=s.A*np.clip(w,0,None); pick=s.rng.choice(len(p),n,p=p/p.sum()); r=s.rng.random((n,2)); f=r.sum(1)>1; r[f]=1-r[f]; t=s.T[pick]; b=np.stack([1-r.sum(1),r[:,0],r[:,1]],1)[...,None]; return (s.P[t]*b).sum(1),nz((s.N[t]*b).sum(1)),pick
    def spread(s,weight,size,flow,n=40000,along=.40,across=.62):
        """Points with an even distance that depends on the local plate length. Closer along the flow, so rows overlap like shingles"""
        p,nn,_=s.sample(weight(s.mid,s.mn),n); L=size(p,nn); F=flow(p); F=nz(F-(F*nn).sum(1,keepdims=True)*nn); order=np.argsort(-L+s.rng.random(n)*L*.15); keep=[]; K=np.zeros((0,3)); KF=K.copy(); KL=np.zeros(0)
        K=np.zeros((n,3)); KF=np.zeros((n,3)); KL=np.zeros(n); m=0
        for i in order:
            d=K[:m]-p[i]; a=(d*F[i]).sum(1); c=np.sqrt(np.maximum((d*d).sum(1)-a*a,0)); l=.5*(KL[:m]+L[i])
            if m and ((a/(l*along))**2+(c/(l*across))**2).min()<1: continue
            K[m]=p[i]; KL[m]=L[i]; m+=1; keep.append(i)
        k=np.array(keep); return p[k],nn[k],F[k],L[k]
def fur(part,srf,w,count,length,width,lift,down,row,flow,color,mats=4,base=.25):
    """Hair cards. row 0 short coat, 1 long strands in the card texture. color(points) gives sRGB"""
    pos,n,pick=srf.sample(w,count); rng=srf.rng; fl=nz(flow(pos)+np.array([0,0,-down])); fl=nz(fl-(fl*n).sum(1,keepdims=True)*n); sd=np.cross(n,fl); L=length*rng.uniform(.65,1.25,count)*(.45+.55*np.clip(w[pick]/w.max(),0,1)); wd=width*rng.uniform(.7,1.3,count); fl=nz(fl+sd*rng.uniform(-.38,.38,count)[:,None]); col=color(pos)
    t=np.array([0,.36,.72,1.])[:,None]
    for i in range(count):
        q=pos[i]-n[i]*base+fl[i]*L[i]*t+n[i]*(lift*L[i]*(t*1.15-t**2*.75))+np.array([0,0,-down*.18])*L[i]*t**2; sdv=nz(sd[i]+rng.normal(0,.22,3)); wv=wd[i]*np.array([1,1.05,.85,.42])[:,None]*.5; V=np.concatenate([q-sdv*wv,q+sdv*wv])[[0,4,1,5,2,6,3,7]]; k=rng.integers(4)*.25
        part.add(V,grid(4,2),[(k+.25*e,row*.5+.5*(1-g)) for g in(0,.36,.72,1) for e in(0,1)],col[i]*rng.uniform(.82,1.15),normal=n[i]*.75+fl[i]*.25,at=tuple(pos[i]))

# ---------------------------------------------------------------- painting
def save(folder,name,A):
    h,w=A.shape[:2]; A=np.concatenate([A,np.ones((h,w,1))],2) if A.shape[2]==3 else A; im=bpy.data.images.new(name,w,h,alpha=True); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(np.clip(A,0,1).astype(np.float32).ravel()); im.filepath_raw=str(folder/(name+'.png')); im.file_format='PNG'; im.save(); return im
def raster(o,N):
    """rest position and normal per texel, rasterised from the triangles, plus gutter"""
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); L=np.empty(n*3,int); me.loop_triangles.foreach_get('loops',L); Vx=np.empty(n*3,int); me.loop_triangles.foreach_get('vertices',Vx); U=np.empty(len(me.loops)*2,np.float32); me.uv_layers['UV'].data.foreach_get('uv',U); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); Nn=np.empty(len(P)*3,np.float32); me.vertex_normals.foreach_get('vector',Nn); Nn=Nn.reshape(-1,3); T=U.reshape(-1,2)[L].reshape(-1,3,2)*N-.5; Vx=Vx.reshape(-1,3)
    pos=np.zeros((N,N,3),np.float32); nor=pos.copy(); hit=np.zeros((N,N),bool); lo=np.floor(T.min(1)).astype(int)-1; hi=np.ceil(T.max(1)).astype(int)+1
    for k in range(n):
        (x0,y0),(x1,y1)=lo[k],hi[k]; x0=max(x0,0);y0=max(y0,0);x1=min(x1,N-1);y1=min(y1,N-1); a,b,c=T[k]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        X=np.arange(x0,x1+1)[None]; Y=np.arange(y0,y1+1)[:,None]; w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; w2=1-w0-w1; m=(w0>-.02)&(w1>-.02)&(w2>-.02)
        if not m.any(): continue
        yy,xx=np.nonzero(m); W=np.stack([w0[m],w1[m],w2[m]],1); pos[yy+y0,xx+x0]=W@P[Vx[k]]; nor[yy+y0,xx+x0]=W@Nn[Vx[k]]; hit[yy+y0,xx+x0]=1
    for _ in range(6):
        g=np.zeros_like(hit)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): s=np.roll(hit,(dy,dx),(0,1))&~hit&~g; pos[s]=np.roll(pos,(dy,dx),(0,1))[s]; nor[s]=np.roll(nor,(dy,dx),(0,1))[s]; g|=s
        hit|=g
    return pos,nor,hit
def bump(H,k,hit=None):
    """height to normal map"""
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*k; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*k
    if hit is not None: bad=~(np.roll(hit,1,0)&np.roll(hit,-1,0)&np.roll(hit,1,1)&np.roll(hit,-1,1)); gx[bad]=0; gy[bad]=0
    n=np.stack([-gx,-gy,np.ones_like(H)],2); return n/np.linalg.norm(n,axis=2,keepdims=True)*.5+.5
def body_paint(o,folder,name,N,fn,strength=1.6):
    """fn(P,n) returns sRGB colour, height 0..1, roughness"""
    pos,nor,hit=raster(o,N); P=pos[hit].astype(float); Q=nor[hit].astype(float); C=np.zeros((N,N,3)); H=np.zeros((N,N)); R=np.full((N,N),.8); c=np.zeros((len(P),3)); h=np.zeros(len(P)); r=np.zeros(len(P))
    for i in range(0,len(P),400000): q=slice(i,i+400000); c[q],h[q],r[q]=fn(P[q],Q[q])
    C[hit]=c; H[hit]=h; R[hit]=r; ao=np.where(hit,.68+.32*np.clip(.55+.45*nor[...,2]+.25*np.clip((pos[...,2]-20)/90,0,1),0,1),1.); save(folder,'T_'+name+'_C',C); save(folder,'T_'+name+'_N',bump(H,strength,hit)); save(folder,'T_'+name+'_ORM',np.stack([ao,R,0*R],2))
def hair_sheet(folder,name,N=1024):
    """four card variants, lower half short coat, upper half long strands. R strand shade, G root to tip, B mask"""
    M=np.zeros((N,N)); S=np.full((N,N),.68); T=np.zeros((N,N)); rng=np.random.default_rng(5); y=np.arange(N//2)/(N//2)
    for half in(0,1):
        T[(N//2*half):(N//2*(half+1))]=y[::-1][:,None]
        for k in range(4):
            for i in range(34 if half else 30):
                x0=rng.uniform(.10,.90); top=rng.uniform(.50,1.) if half else rng.uniform(.30,1.); bend=rng.normal(0,.10); wv=rng.uniform(0,.02); ph=rng.uniform(0,6); xs=x0+(.5-x0)*.35*y**1.6+bend*y**2+wv*np.sin(y*7+ph); wd=rng.uniform(1.7,3.4)*np.clip(1-(y/top)**2.2,0,1); sh=rng.uniform(.35,1)
                for j in np.nonzero(y<top)[0]:
                    cx=(k+np.clip(xs[j],.02,.98))*N/4; r=max(wd[j],.3); i0=int(max(cx-4,k*N//4)); i1=int(min(cx+5,(k+1)*N//4-1)); X=np.arange(i0,i1+1); al=np.clip(r-np.abs(X-cx)+.5,0,1); row=N//2-1-j+(N//2 if half else 0); o1=al>M[row,i0:i1+1]; M[row,i0:i1+1]=np.maximum(M[row,i0:i1+1],al); S[row,i0:i1+1]=np.where(o1|(al>.8),sh,S[row,i0:i1+1])
    save(folder,name,np.stack([S,T,M,M],2))

# ---------------------------------------------------------------- skeleton
def skeleton(J,parent):
    arm=bpy.data.armatures.new('Armature'); rig=bpy.data.objects.new('Armature',arm); bpy.context.scene.collection.objects.link(rig); active(rig); bpy.ops.object.mode_set(mode='EDIT'); kid={}
    for k,p in parent.items(): kid.setdefault(p,k)
    for n in ['root']+list(parent):
        e=arm.edit_bones.new(n); e.head=J[n]; k=kid.get(n); d=np.subtract(J[k],J[n]) if k and n!='root' else None; e.tail=np.add(J[n],d if d is not None and np.linalg.norm(d)>1 else [0,0,5.])
    for n,p in parent.items(): arm.edit_bones[n].parent=arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return rig
def skin(P,seg,rad,soft=3.,keep=4,side=6.):
    """distance to bone segments, softened. seg name -> (a,b)"""
    names=list(seg); Dm=np.zeros((len(P),len(names)))
    for i,n in enumerate(names):
        a,b=np.array(seg[n][0],float),np.array(seg[n][1],float); ba=b-a; t=np.clip(((P-a)@ba)/(ba@ba+1e-9),0,1); d=np.linalg.norm(P-(a+t[:,None]*ba),axis=1)-rad[n]*.6
        if n[-2:] in('_l','_r'): sg=1 if n.endswith('_l') else -1; d=d+np.where(P[:,1]*sg<-1.,80,0)+np.maximum(0,4-np.abs(P[:,1]))*side
        Dm[:,i]=d
    S=np.broadcast_to(np.asarray(soft(P) if callable(soft) else soft,float),(len(P),)); W=np.exp(-(Dm-Dm.min(1,keepdims=True))/S[:,None]); return names,prune(W,keep)
def prune(W,keep=4):
    k=np.argsort(-W,1)[:,keep:]; W=W.copy(); np.put_along_axis(W,k,0,1); W[W<.02]=0; return W/W.sum(1,keepdims=True)
def relax(o,W,steps=14):
    e=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); deg=np.bincount(e.ravel(),minlength=len(W))[:,None]
    for _ in range(steps): S=np.zeros_like(W); np.add.at(S,e[:,0],W[e[:,1]]); np.add.at(S,e[:,1],W[e[:,0]]); W=.5*W+.5*S/np.maximum(deg,1)
    return prune(W)
def bind(rig,o,names,W):
    for i,n in enumerate(names):
        w=W[:,i]; idx=np.nonzero(w>0)[0]
        if len(idx):
            g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            for v in idx: g.add([int(v)],float(w[v]),'REPLACE')
    o.parent=rig; o.modifiers.new('Skin','ARMATURE').object=rig
def bind_part(rig,o,part,names,W,P):
    """pieces follow the skin below their root, or one named bone"""
    tree=KDTree(len(P)); [tree.insert(p,i) for i,p in enumerate(P)]; tree.balance(); known={}; all_=list(names)+sorted({b for a in set(part.at) for b in((a,) if isinstance(a,str) else a[:2] if isinstance(a[0],str) else ())}-set(names)); R=np.zeros((part.n,len(all_)))
    for i,a in enumerate(part.at):
        if a not in known:
            r=np.zeros(len(all_))
            if isinstance(a,str): r[all_.index(a)]=1
            elif isinstance(a[0],str): r[all_.index(a[0])]=a[2]; r[all_.index(a[1])]+=1-a[2]
            else: r[:len(names)]=W[tree.find(a)[1]]
            known[a]=r
        R[i]=known[a]
    bind(rig,o,all_,R)
def preview(name,folder,parts):
    """simple materials so that the model can be judged in Blender. parts: material -> (image, alpha channel use, vertex colour)"""
    for mn,(img,alpha,vc,rough) in parts.items():
        m=material(mn); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; last=None
        if img: i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(str(folder/(img+'.png'))); last=i.outputs[0]
        if alpha: sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(i.outputs[0],sp.inputs[0]); t.links.new(sp.outputs[2] if alpha=='B' else i.outputs[1],b.inputs['Alpha'])
        if vc:
            a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='Farbe'
            if alpha=='B': last=a.outputs[0]
            else: x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1.; t.links.new(last,x.inputs[6]) if last else None; t.links.new(a.outputs[0],x.inputs[7]); last=x.outputs[2] if last else a.outputs[0]
        if last: t.links.new(last,b.inputs[0])
def views(folder,name,cams,size=(1100,700),samples=24):
    """cams: name -> (from, to, lens)"""
    from mathutils import Vector
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in sc.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.38,.48,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
    made=[]
    for d,e in(((.5,.6,-1),4.),((-.8,-.5,-.35),1.6)): l=bpy.data.lights.new('S','SUN'); l.energy=e; o=bpy.data.objects.new('S',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); made.append(o)
    c=bpy.data.cameras.new('K'); c.clip_end=5000; k=bpy.data.objects.new('K',c); sc.collection.objects.link(k); sc.camera=k; made.append(k); sc.render.resolution_x,sc.render.resolution_y=size; sc.view_settings.view_transform='Standard'
    for n,(a,b,lens) in cams.items(): k.location=a; k.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; sc.render.filepath=str(folder/f'{name}_{n}.png'); bpy.ops.render.render(write_still=True)
    for o in made: D.remove(o)
def export(rig,name,folder,main):
    parts=[o for o in rig.children if o.type=='MESH']
    for o in parts:
        me=o.data
        if 'UV2' not in me.uv_layers: me.uv_layers.new(name='UV2').data.foreach_set('uv',np.zeros(len(me.loops)*2,np.float32)); me.uv_layers.active=me.uv_layers['UV']
        if not me.color_attributes: me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',np.ones(len(me.loops)*4,np.float32))
        n=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); me.normals_split_custom_set(n.reshape(-1,3).tolist())
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active=main; bpy.ops.object.join(); main.name=name; main.select_set(True); rig.select_set(True)
    print('INFO',name,'verts',len(main.data.vertices),'tris',sum(len(p.vertices)-2 for p in main.data.polygons),[m.name for m in main.data.materials],'bones',len(rig.data.bones))
    bpy.ops.export_scene.fbx(filepath=str(folder/f'SK_{name}.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=False,mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB')
