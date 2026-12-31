"""Shared mesh builder of the desert: noise, tubes, lofted shapes, FBX export. Same conventions as Tools/Leuchtwald/Formen.py.
Vertex colour: R sand lying on the surface, G ambient occlusion, B own tone of the piece. Pieces ending in _Z are ornament without collision."""
import bpy, sys, json, math, zlib
import numpy as np
from Plan import *
OUT=ROOT/'Art/Wueste/Formen'; OUT.mkdir(parents=True,exist_ok=True)
A=lambda *v: np.array(v,float)
UP=A(0,0,1)
def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))
def hashed(i,seed):
    n=(i[...,0]*374761393+i[...,1]*668265263+i[...,2]*2147483647+seed*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffff)/32767.5-1.
def noise(p,size,seed=0):
    """Smooth value noise in -1..1 with the given feature size in cm (scalar or per axis)."""
    q=np.asarray(p,float)/size; i=np.floor(q).astype(np.int64); f=q-i; f=f*f*(3-2*f); out=0
    for c in range(8): o=np.array([c&1,c>>1&1,c>>2&1]); w=np.prod(np.where(o,f,1-f),axis=-1); out=out+w*hashed(i+o,seed)
    return out
def strata(z,seed=0,size=1.):
    """Hard and soft layers of the sandstone, -1..1. The same at every place of the map, slightly bent."""
    z=np.asarray(z,float)/size; return np.clip(.55*np.sin(z/23.+1.7*np.sin(z/71.))+.45*np.sin(z/61.+.8)+.3*np.sin(z/9.5+seed),-1,1)
class Shape:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[];s.n=0
    def grid(s,P,U,V,col,wrap=True):
        r,k=P.shape[:2]
        if wrap: P=np.concatenate([P,P[:,:1]],1); col=np.concatenate([col,col[:,:1]],1); k+=1
        s.v.append(P.reshape(-1,3)); s.uv.append(np.stack(np.broadcast_arrays(U,V),-1).reshape(-1,2)); s.c.append(col.reshape(-1,3))
        i=np.arange(r-1)[:,None]*k+np.arange(k-1)[None,:]+s.n; q=np.stack([i,i+1,i+k+1,i+k],-1).reshape(-1,4)
        v=P.reshape(-1,3)-P.reshape(-1,3).mean(0); a,b,c,d=(v[q[:,j]-s.n] for j in range(4)); vol=(np.cross(a,b)*c).sum()+(np.cross(a,c)*d).sum()   # traces only touch the outer side
        s.f.append(q if vol>0 else q[:,::-1]); s.n+=r*k
    def sheet(s,P,U,V,col):
        """Open leaf, seen from both sides through the material."""
        r,k=P.shape[:2]; s.v.append(P.reshape(-1,3)); s.uv.append(np.stack(np.broadcast_arrays(U,V),-1).reshape(-1,2)); s.c.append(np.broadcast_to(col,P.shape).reshape(-1,3)); i=np.arange(r-1)[:,None]*k+np.arange(k-1)[None,:]+s.n; s.f.append(np.stack([i,i+1,i+k+1,i+k],-1).reshape(-1,4)); s.n+=r*k
    def tube(s,path,radius,seg=14,tile=260.,rough=.10,seed=0,sand=.3,shade=.9,tone=.5,layers=0.,flat=None,step=None):
        p=curve([tuple(x) for x in path],step or max(14.,min(radius)*.55)) if len(path)>2 or np.linalg.norm(A(*path[1])-A(*path[0]))>60 else np.array(path,float)
        n=len(p); r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(radius)),radius); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9
        a=np.cross(d,UP); bad=np.linalg.norm(a,axis=1)<.2; a[bad]=np.cross(d[bad],A(1,0,0))
        for i in range(1,n):
            if a[i]@a[i-1]<0: a[i]*=-1
            a[i]=a[i]*.4+a[i-1]/np.linalg.norm(a[i-1])*.6; a[i]-=d[i]*(a[i]@d[i])
        a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(d,a); p=np.vstack([p[0],p,p[-1]]); r=np.r_[.01,r,.01]; a=np.vstack([a[0],a,a[-1]]); b=np.vstack([b[0],b,b[-1]]); d=np.vstack([d[0],d,d[-1]])
        th=np.linspace(0,math.tau,seg,endpoint=False); o=a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]*(flat or 1.); q=p[:,None]+o*r[:,None,None]
        q=q+o*(noise(q,max(18.,r.max()*1.1),seed)*r[:,None]*rough*1.6+noise(q,max(9.,r.max()*.4),seed+5)*r[:,None]*rough*.7+layers*strata(q[...,2]))[...,None]
        along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; turns=max(1,round(math.tau*r.max()/tile)); up=o[...,2]; m=np.clip(smooth(.25,.85,up)*(sand+.5*noise(q,55.,seed+9)),0,1)
        s.grid(q,np.linspace(0,turns,seg+1)[None,:],(along/tile)[:,None],np.stack([m,shade*(.62+.38*smooth(-.8,.6,up)),np.full_like(m,tone)],-1))
    def box(s,c,x,y,z,size,bevel=5.,seed=0,rag=1.5,tone=.5,sand=.2,shade=1.):
        """One cut stone block: rounded box with worn edges. c centre, x y z axes, size half extents."""
        n=7; u=np.linspace(0,1,n); h=A(*size); prof=[]
        for e,zz in ((0,-1),(1,-1),(1,1),(0,1)): prof.append((e,zz))
        th=np.linspace(0,math.tau,20,endpoint=False); X=np.sign(np.cos(th))*np.minimum(1,np.abs(np.cos(th))*1.42); Y=np.sign(np.sin(th))*np.minimum(1,np.abs(np.sin(th))*1.42)
        rings=[(.02,-1),(1-bevel/h[:2].min(),-1),(1,-1+bevel/h[2]),(1,-.33),(1,.33),(1,1-bevel/h[2]),(1-bevel/h[:2].min(),1),(.02,1)]; P=np.stack([c+x*(X*h[0]*f)[:,None]+y*(Y*h[1]*f)[:,None]+z*(zz*h[2]) for f,zz in rings]); P=P+noise(P,38.,seed)[...,None]*rag*(P-c)/np.linalg.norm(h)
        V=np.array([0,.5,.55,.8,1.2,1.45,1.5,2.])[:,None]*h[2]/150; m=np.zeros(P.shape[:2]); m[-2:]=sand; s.grid(P,np.linspace(0,round(max(1,h[:2].sum()*4/300)),21)[None,:],V,np.stack([m,np.full_like(m,shade),np.full_like(m,tone)],-1))
    def save(s,name,mats,solid=True,weld=True,at=None):
        v=np.vstack(s.v); lo=v.min(0); hi=v.max(0); at=np.round(A((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]),1) if at is None else A(*at); w=(v-at)*A(.01,-.01,.01)
        f=np.vstack(s.f); a,b,c,d=(v[f[:,i]] for i in range(4)); area=np.linalg.norm(np.cross(c-a,d-b),axis=1); f=f[area>.02]; me=bpy.data.meshes.new(name); me.from_pydata(w.tolist(),[],f[:,::-1].tolist()); uv=np.vstack(s.uv); col=np.clip(np.vstack(s.c),0,1)
        li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[li].astype(np.float32).ravel()); ca=me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER'); ca.data.foreach_set('color_srgb',np.c_[col[li],np.ones(len(li))].astype(np.float32).ravel())
        me.materials.append(bpy.data.materials.get(mats) or bpy.data.materials.new(mats)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True)
        if weld: bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0015); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        if mats in ('Quader',): me.set_sharp_from_angle(angle=math.radians(38))
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB',bake_anim=False)
        info=dict(at=at.tolist(),solid=solid,mat=mats,size=(hi-lo).round().tolist(),tris=2*len(f)); print('FORM',name,info,flush=True)
        if '--behalten' not in sys.argv: bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        else: o.location=(at*A(.01,-.01,.01)).tolist()
        return info
def frames(c):
    d=np.gradient(c,axis=0); flat=d*A(1,1,0); flat/=np.linalg.norm(flat,axis=1)[:,None]; return flat,np.stack([-flat[:,1],flat[:,0],np.zeros(len(c))],1)
def clear(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def free(x,y,own,room):
    """True where a support below a walkway stands clear of the escape route and of every other walkway. Walls and vines belong to the walkway above."""
    return distance(ROUTE,x,y)>420+room and all(n==own or np.hypot(deck(n)[0][:,0]-x,deck(n)[0][:,1]-y).min()>DECKS[n][1]/2+room for n in DECKS)
