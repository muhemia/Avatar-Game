"""Mesh helper of the mountain scripts, taken over from Tools/Leuchtwald/Formen.py: grids, tubes, export. Needs Blender."""
import bpy, math, zlib, json
import numpy as np
from Plan import ROOT, ART, A, curve, smooth, lerp
OUT=ART/'Formen'; OUT.mkdir(parents=True,exist_ok=True); pieces={}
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
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0015); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(34))
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB',bake_anim=False)
        pieces[name]=dict(at=at.tolist(),solid=solid,mat=mats,size=(hi-lo).round().tolist(),tris=2*len(f)); print('FORM',name,pieces[name],flush=True)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)

def blocks(q,size,seed):
    """Broken rock: every cell keeps one offset, cracks run between the cells. Returns offset -1..1 and crack 0..1."""
    p=np.asarray(q,float)/size; shape=p.shape[:-1]; p=p.reshape(-1,3); i=np.floor(p).astype(np.int64); f1=np.full(len(p),9.); f2=f1.copy(); val=np.zeros(len(p))
    for c in range(27):
        j=i+np.array([c%3-1,c//3%3-1,c//9-1]); o=np.stack([hashed(j,seed+k)*.42+.5 for k in (1,2,3)],-1); d=np.linalg.norm(p-j-o,axis=1); n=d<f1; f2=np.where(n,f1,np.minimum(f2,d)); val=np.where(n,hashed(j,seed+4),val); f1=np.where(n,d,f1)
    return val.reshape(shape),np.clip(1-(f2-f1)*9,0,1).reshape(shape)
def rock(q,seed,size=(150,150,78)):
    a,ca=blocks(q+noise(q,120.,seed+30)[...,None]*16,A(*size),seed); b,cb=blocks(q,A(*size)*.42,seed+7); return a*.72+b*.24-ca*.30-cb*.10+noise(q,40.,seed+2)*.08
def stone(S,path,radius,seg,seed,amp,keep=None,snow=.5,shade=.88,size=(150,150,78)):
    """Tube with broken rock on it. keep(P): 0..1, where the surface may move."""
    S.tube(path,radius,seg,300.,.05,seed,snow,shade); G=S.v[-1].reshape(-1,seg+1,3)[:,:-1]; u=np.roll(G,-1,1)-np.roll(G,1,1); v=np.gradient(G,axis=0); N=np.cross(u,v); N/=np.linalg.norm(N,axis=-1)[...,None]+1e-9; c=G.mean(1,keepdims=True); N*=np.sign(((G-c)*N).sum(-1).mean()); k=rock(G,seed,size)*amp; 
    if keep is not None: k=k*keep(G)
    G=G+N*k[...,None]; S.v[-1]=np.concatenate([G,G[:,:1]],1).reshape(-1,3)
