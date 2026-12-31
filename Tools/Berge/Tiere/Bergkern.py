"""Shared tools for the mountain animals. Builds on Tools/Tiere/Kern.py and adds crystals, feathers, hooves, long locks, test poses and the slot list.
Centimetres, +X forward, +Z up. Own work, no third-party meshes or images."""
import sys, json
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[1]/'Tiere'))
from Kern import *
import ctypes
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)   # below normal, other work runs beside this
except Exception: pass
ART=ROOT/'Art/Berge/Tiere'; VIEW=ART/'Vorschau'; VIEW.mkdir(parents=True,exist_ok=True)
def folder(name): p=ART/name; (p/'Textures').mkdir(parents=True,exist_ok=True); return p,p/'Textures'
SLATE=rgb(74,76,92); SNOW=rgb(226,226,236); AMETHYST=rgb(116,76,214); PALE=rgb(190,172,250); GOLD=rgb(226,178,92)
def const(c,P): return np.broadcast_to(np.asarray(c,float),(len(P),3))
def sides(): return ((1,'l'),(-1,'r'))

# ---------------------------------------------------------------- crystals: every face owns its vertices, so it shades flat
def facets(part,rings,uv,glow,at,color):
    """rings: k x m x 3 closed rings. glow per ring goes into UV2.x"""
    k,m=rings.shape[:2]; at=at if isinstance(at,list) else [at]*k
    for i in range(k-1):
        for j in range(m):
            q=(j+1)%m; V=[rings[i,j],rings[i,q],rings[i+1,q],rings[i+1,j]]; c=np.asarray(color)*(.84+.26*((j*2)%m)/m); b=part.n
            part.add(V,[(0,1,2,3)],[(j/m,uv[i]),((j+1)/m,uv[i]),((j+1)/m,uv[i+1]),(j/m,uv[i+1])],np.clip(c,0,1),[(glow[i],0),(glow[i],0),(glow[i+1],0),(glow[i+1],0)]); part.at[b:]=[at[i],at[i],at[i+1],at[i+1]]
def frame(d):
    d=nz(np.asarray(d,float)); a=nz(np.cross(d,[.13,.31,.94])); return d,a,np.cross(d,a)
def crystal(part,base,d,L,r,at,rng,color=AMETHYST,m=6):
    """six sided prism with a slanted point"""
    d,a,b=frame(d); t=np.arange(m)*2*np.pi/m+rng.uniform(0,1); irr=rng.uniform(.82,1.15,m); ring=lambda h,s:np.asarray(base)+d*h+((np.cos(t)*irr*s)[:,None]*a+(np.sin(t)*irr*s)[:,None]*b); top=ring(L*.72,r*.86)+d*(rng.uniform(-.07,.05,m)*L)[:,None]; tip=np.repeat((np.asarray(base)+d*L+(a*rng.uniform(-.3,.3)+b*rng.uniform(-.3,.3))*r)[None],m,0)
    facets(part,np.stack([ring(-L*.18,r*.80),ring(L*.25,r),top,tip+(top-tip)*.03]),[0,.3,.75,1],[0,.25,.7,1],at,color)
def cluster(part,p,n,L,r,count,at,rng,spread=.55,color=AMETHYST):
    d,a,b=frame(n)
    for i in range(count):
        w=0 if i==0 else rng.uniform(.5,1); an=i*2.4+rng.uniform(-.3,.3); o=np.cos(an)*a+np.sin(an)*b; s=1. if i==0 else rng.uniform(.38,.72); crystal(part,np.asarray(p)+o*r*1.25*w,d+o*spread*w+rng.normal(0,.06,3),L*s,r*(.55+.45*s),at,rng,mix(color,PALE,rng.uniform(0,.35)))
def crystal_horn(part,P,r,at,rng,glow0=0.,m=6,color=AMETHYST):
    """facetted sweep along a curve. r per point"""
    P=np.asarray(P,float); T=nz(np.gradient(P,axis=0)); a=nz(np.cross(T,[0,1.,.1])); b=np.cross(T,a); t=np.arange(m)*2*np.pi/m; irr=1+.10*np.sin(np.arange(len(P))*2.1)[:,None]*np.cos(t*2+1)[None]; R=P[:,None]+(np.asarray(r)[:,None]*irr)[...,None]*(np.cos(t)[None,:,None]*a[:,None]+np.sin(t)[None,:,None]*b[:,None]); g=np.linspace(glow0,1,len(P)); facets(part,R,g,g,at,color)

# ---------------------------------------------------------------- leaves of hair and feathers
CELLS=4
def feather(part,root,t,s,n,L,w,col,at,color=(1,1,1),back=None,nu=6,nv=3,bend=0.,camber=.14,tip=.5,row=0,rows=1,round_=2.4,lay=0.):
    """one feather, atlas column col of 4. t along, s sideways, n upper side"""
    u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); U,V=np.meshgrid(u,v,indexing='ij'); half=.5*w*np.minimum(1,.32+2.4*u)*np.where(u>tip,np.sqrt(np.clip(1-((u-tip)/(1-tip+1e-3))**round_,0,1)),1); half[-1]=.04*w
    P=np.asarray(root)+t*(U*L)[...,None]+s*(half[:,None]*V)[...,None]+n*(bend*L*U**2+camber*w*(1-V**2)*(1-.5*U)+lay)[...,None]; uv=np.stack([(col+.5+.46*V)/CELLS,(row+.98-.96*U)/rows],-1); G=grid(nu,nv); B=[q[::-1] for q in G]; up=np.dot(np.cross(t,s),n)>0; A,B=(G,B) if up else (B,G)
    b=part.n; part.add(P,A,uv,color,normal=nz(n),at=None); part.add(P-nz(n)*.05,B,uv,np.asarray(color)*.62 if back is None else back,normal=-nz(n),at=None); a=[x for x in at for _ in range(nv)] if isinstance(at,list) else [at]*(nu*nv); part.at[b:]=a+a
def lock(part,P,width,at,color,side,rng,row=1,tone=None):
    """long strand card along a curve with a bone tag per point"""
    P=np.asarray(P,float); k=len(P); u=np.linspace(0,1,k); T=nz(np.gradient(P,axis=0)); s=np.asarray(side,float); s=nz(s-(T*s).sum(1,keepdims=True)*T); w=width*np.interp(u,[0,.3,.75,1],[.8,1.05,.8,.35])*.5; V=np.stack([P-s*w[:,None],P+s*w[:,None]],1); c=rng.integers(4)*.25; b=part.n
    U=np.stack([np.stack([np.full(k,c+.004),row*.5+.5*(1-u)],1),np.stack([np.full(k,c+.246),row*.5+.5*(1-u)],1)],1); n=np.cross(T,s); n=np.where((n[:,2:]<0),-n,n); part.add(V,grid(k,2),U,color,normal=np.repeat(nz(n+[0,0,.4]),2,0)); part.at[b:]=[x for x in at for _ in(0,1)]
def ear(part,base,d,front,L,w,at,mirror,droop=0.,nu=12,nv=7,cup=1.2):
    """cupped leaf, inside in the left half of the sheet, back in the right half"""
    d=nz(np.asarray(d,float)); sd=nz(np.cross(d,front)); fr=np.cross(sd,d); u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); U,V=np.meshgrid(u,v,indexing='ij'); W=(w*np.sin(np.pi*np.clip(u,0,1)**.62*.985+.02)**.8*(1-.15*u)+.25*w*np.exp(-u*7))[:,None]
    P=np.asarray(base)+d*(L*U)[...,None]+sd*(W*np.sin(V*cup)/np.sin(cup))[...,None]+fr*(W*.9*(1-np.cos(V*cup))-.07*L*np.sin(np.pi*U))[...,None]+np.array([0,0,-droop])*(U**2)[...,None]; F=grid(nu,nv); G=[q[::-1] for q in F]; UV=np.stack([.25+.23*V,U],-1); th=(.04*L*(1-V**2)*(1-U)+.12)[...,None]
    part.add(P,F if mirror<0 else G,UV,at=at); part.add(P-fr*th,G if mirror<0 else F,UV+[.5,0],at=at)

# ---------------------------------------------------------------- painting
def strands(P,F,across,along,seed):
    a=(P*F).sum(1,keepdims=True); return lattice(P*across-F*a*(across-along),seed)
def furred(colour,flow,scale=1.,gloss=None):
    """body_paint function: colour(P) with fine strands along the coat. gloss(P)=wet parts 0..1"""
    def fn(P,n):
        F=flow(P); a=strands(P,F,3.0*scale,.40*scale,1); b=strands(P,F,6.5*scale,.8*scale,2); h=.55*a+.45*b; c=colour(P)*(.66+.42*a+.24*b)[:,None]; w=gloss(P) if gloss else 0*h
        return np.clip(c,0,1),h*(1-w)+.5*w,.80-.10*h-.5*w
    return fn
def noise_uv(N,su,sv,seed): v,u=np.mgrid[0:N,0:N]/N; return u,v,lattice(np.stack([u*su,v*sv,0*u],-1).reshape(-1,3),seed).reshape(N,N)
def ear_sheet(tx,name,inside,rim,back,N=512):
    u,v,k=noise_uv(N,90,12,7); e=np.abs((u*2%1)-.5)*2; e=np.clip(e,0,1); c=np.where((u>=.5)[...,None],np.asarray(back)[None,None],mix(np.broadcast_to(inside,(N,N,3)),np.asarray(rim),ss(.35,.9,e+.3*(k-.5)))); save(tx,name,c*(.68+.55*k)[...,None])
def eye_sheet(tx,name,inner,outer,pupil=(.30,.30),iris=.62,N=512):
    v,u=(np.mgrid[0:N,0:N]/N-.5)*2; r=np.hypot(u,v); an=np.arctan2(v,u); k=lattice(np.stack([an*14,r*3,0*r],-1).reshape(-1,3),2).reshape(N,N); c=mix(np.broadcast_to(rgb(20,16,22),(N,N,3)),mix(np.broadcast_to(inner,(N,N,3)),np.asarray(outer),ss(.2,iris,r))*(.55+.7*k)[...,None],ss(iris+.03,iris-.02,r)); c=mix(c,rgb(3,3,5),ss(1.1,.9,np.hypot(u/pupil[0],v/pupil[1]))); save(tx,name,c*(1-.8*np.exp(-((r-iris)/.05)**2))[...,None])
def horn_sheet(tx,name,dark,mid,light,N=1024,rings=0):
    u,v,k=noise_uv(N,60,5,3); _,_,k2=noise_uv(N,9,44,4); c=mix(np.broadcast_to(dark,(N,N,3)),np.asarray(mid),ss(.02,.45,v)); c=mix(c,np.asarray(light),ss(.6,1.,v)); c=c*(.66+.42*k+.16*k2)[...,None]; save(tx,name+'_C',c); save(tx,name+'_N',bump(.6*k+.5*k2,2.2))
def crystal_sheet(tx,name,N=512):
    """grey inner structure: R cloud and cracks, multiplied with the vertex colour. G crack lines for the glow"""
    u,v,k=noise_uv(N,7,9,3); _,_,k2=noise_uv(N,26,14,5); _,_,k3=noise_uv(N,60,70,6); crack=np.exp(-(np.abs(k-.5)/.018)**2)*ss(.35,.6,k2)+.6*np.exp(-(np.abs(k2-.5)/.03)**2); s=np.clip(.55+.38*k+.18*k2+.10*k3,0,1); save(tx,name,np.stack([s,np.clip(crack,0,1),k3],2))

def body_paint(o,folder,name,N,fn,strength=1.6):
    """as in Kern.py, but texels of slivers that no triangle covers take the colour of the nearest covered texel instead of black"""
    pos,nor,hit=raster(o,N)
    for _ in range(24):
        g=np.zeros_like(hit)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): q=np.roll(hit,(dy,dx),(0,1))&~hit&~g; pos[q]=np.roll(pos,(dy,dx),(0,1))[q]; nor[q]=np.roll(nor,(dy,dx),(0,1))[q]; g|=q
        if not g.any(): break
        hit|=g
    P=pos[hit].astype(float); Q=nor[hit].astype(float); c=np.zeros((len(P),3)); h=np.zeros(len(P)); r=np.zeros(len(P))
    for i in range(0,len(P),400000): q=slice(i,i+400000); c[q],h[q],r[q]=fn(P[q],Q[q])
    C=np.broadcast_to(c.mean(0),(N,N,3)).copy(); H=np.full((N,N),h.mean()); R=np.full((N,N),.8); C[hit]=c; H[hit]=h; R[hit]=r; ao=np.where(hit,.68+.32*np.clip(.55+.45*nor[...,2]+.25*np.clip(pos[...,2]/90,0,1),0,1),1.); save(folder,'T_'+name+'_C',C); save(folder,'T_'+name+'_N',bump(H,strength,hit)); save(folder,'T_'+name+'_ORM',np.stack([ao,R,0*R],2))

# ---------------------------------------------------------------- assembly
def nodes_crystal(slot,tx,img,strength=1.4):
    m=material(slot); t=m.node_tree; b=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='Farbe'; uv=t.nodes.new('ShaderNodeUVMap'); uv.uv_map='UV2'; sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(uv.outputs[0],sp.inputs[0]); ma=t.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=strength; t.links.new(sp.outputs[0],ma.inputs[0]); t.links.new(a.outputs[0],b.inputs['Emission Color']); t.links.new(ma.outputs[0],b.inputs['Emission Strength']); b.inputs['Roughness'].default_value=.12
def slots(name,entries):
    p=ART/'Slots.json'; d=json.loads(p.read_text(encoding='utf8')) if p.exists() else {}; d[name]=entries; p.write_text(json.dumps(d,indent=1,ensure_ascii=False),encoding='utf8')
def joints(out,J): (out/'Joints.json').write_text(json.dumps({k:[round(float(x),3) for x in v] for k,v in J.items()},indent=1),encoding='utf8')
def pose(rig,turns,shift={}):
    """turns: bone -> (pitch nose up, yaw, roll) degrees in model axes, about the joint, children follow"""
    from mathutils import Matrix, Vector
    for n,a in turns.items():
        b=rig.pose.bones[n]; R=b.bone.matrix_local.to_3x3(); M=Matrix.Rotation(math.radians(a[1]),3,'Z')@Matrix.Rotation(math.radians(-a[0]),3,'Y')@Matrix.Rotation(math.radians(a[2]),3,'X'); b.matrix_basis=(R.inverted()@M@R).to_4x4()
    for n,v in shift.items(): b=rig.pose.bones[n]; m=b.matrix_basis.copy(); m.translation=b.bone.matrix_local.to_3x3().inverted()@Vector(v); b.matrix_basis=m
    bpy.context.view_layer.update()
def unpose(rig):
    from mathutils import Matrix
    for b in rig.pose.bones: b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
def shots(name,cams,rig,turns,pose_cam,shift={}):
    views(VIEW,name,cams); pose(rig,turns,shift); views(VIEW,name,dict(Pose=pose_cam)); unpose(rig)
