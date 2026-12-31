"""Scarf: cloth simulation over the dressed body. Zwischen.blend -> Modell.blend"""
import bpy,bmesh,numpy as np,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent)); import Held as H
root=H.root; rng=np.random.default_rng(11); rig=bpy.data.objects['Ashen']; body=bpy.data.objects['Koerper']; head=bpy.data.objects['Kopf']; vest=bpy.data.objects['Weste']; sc=bpy.context.scene
def get(o): 
    P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); return P.reshape(-1,3).astype(float)
def put(o,P): o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.data.update()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mat(n,c):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
COL=dict(N_Koerper=(.42,.075,.05),N_Kopf=(.42,.075,.05),N_Auge=(.9,.5,.08),N_Zahn=(.7,.65,.55),N_Wimper=(.02,.01,.01),N_Haar=(.03,.02,.02),N_Weste=(.04,.04,.045),N_Leder=(.1,.06,.04),N_Tuch=(.55,.27,.03),N_Platte=(.6,.52,.4),N_Metall=(.55,.38,.17),N_Schoss=(.045,.045,.05),N_Wickel=(.06,.05,.05))
for n,c in COL.items(): mat(n,c)
def mesh(name,V,F,m,uv=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    me.materials.append(bpy.data.materials[m])
    if uv is not None:
        l=me.uv_layers.new(name='DiffuseUV'); 
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o.parent=rig; return o
def grid(nu,nv,closed=False):
    F=[]
    for i in range(nu-(0 if closed else 1)):
        for j in range(nv-1):
            a=i*nv+j;b=((i+1)%nu)*nv+j; F.append((a,b,b+1,a+1))
    return F
def weigh(o,fn): # fn(P)->{bone:array}
    o.vertex_groups.clear(); W=fn(get(o))
    for k,w in W.items():
        g=o.vertex_groups.new(name=k); w=np.broadcast_to(w,(len(o.data.vertices),))
        for i in np.nonzero(w>.003)[0]: g.add([int(i)],float(w[i]),'REPLACE')
def rigid(b): return lambda P:{b:np.ones(len(P))}
def table(o):
    W={g.name:np.zeros(len(o.data.vertices)) for g in o.vertex_groups}; n=[g.name for g in o.vertex_groups]
    for v in o.data.vertices:
        for g in v.groups: W[n[g.group]][v.index]=g.weight
    return W
def smooth(o,n,f=.5,border=True):
    m=o.modifiers.new('s','SMOOTH'); m.iterations=n; m.factor=f; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s')
def nearest_weights(objs):
    tabs=[(o,table(o)) for o in objs]; pts=np.concatenate([get(o) for o in objs]); keys=set().union(*[t.keys() for _,t in tabs])
    from mathutils.kdtree import KDTree
    kd=KDTree(len(pts)); [kd.insert(p,i) for i,p in enumerate(pts)]; kd.balance()
    full={k:np.concatenate([t.get(k,np.zeros(len(o.data.vertices))) for o,t in tabs]) for k in keys}
    ks=sorted(keys); M=np.stack([full[k] for k in ks],1)
    def f(P):
        I=np.zeros((len(P),5),int); D=np.zeros((len(P),5))
        for i,p in enumerate(P):
            for a,(c,j,d) in enumerate(kd.find_n(p,5)): I[i,a]=j; D[i,a]=1/(d+.002)
        D/=D.sum(1)[:,None]; R=(M[I]*D[:,:,None]).sum(1); return {k:R[:,i] for i,k in enumerate(ks) if R[:,i].max()>.003}
    return f

skinw=nearest_weights([body,head])
def tree(objs,zmax=9):
    V=[];F=[]
    for o in objs:
        n=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(n+i for i in p.vertices) for p in o.data.polygons if max(o.data.vertices[i].co.z for i in p.vertices)<zmax+(.075 if min(o.data.vertices[i].co.y for i in p.vertices)>-.085 else 0)]
    return BVHTree.FromPolygons(V,F)
from mathutils import Vector
from mathutils.bvhtree import BVHTree
clad=tree([body,vest,head]+[o for o in bpy.data.objects if o.name.startswith('Riemen_')],1.80)
def finish(o,sub=0,th=.004):
    bpy.context.view_layer.objects.active=o; m=o.modifiers.new('d','SOLIDIFY'); m.thickness=th; m.offset=0; bpy.ops.object.modifier_apply(modifier='d'); return o
ridge=lambda x:np.abs(np.sin(np.pi*x))**.62
if H.ROT:
    # cowl: overlapping bands that spiral once around the neck and lie on the shoulders
    nu,nv=220,84; V=np.zeros((nu,nv,3)); uv=[]
    for i in range(nu):
        a=2*np.pi*i/nu; fr=.5+.5*np.cos(a); bk=.5-.5*np.cos(a)
        r1=.158-.036*fr**2+.010*np.sin(a)-.056*bk**2
        for j in range(nv):
            t=j/(nv-1); r=.070+(r1-.070)*t; d=np.array([np.sin(a)*1.06,-np.cos(a),0]); c=np.array([0,-.028,0])+d*r
            h,_,_,_=clad.ray_cast(Vector((c[0],c[1],1.95)),Vector((0,0,-1))); V[i,j]=(c[0],c[1],min(h.z,1.762+.075*np.sin(a)**2) if h else 1.70); uv.append((i/nu*5,t*1.2))
    Z=V[:,:,2].copy()
    for _ in range(16): Z=(np.roll(Z,1,0)+np.roll(Z,-1,0)+2*Z)/4; Z[:,1:-1]=(Z[:,:-2]+2*Z[:,1:-1]+Z[:,2:])/4
    Z=np.maximum(Z,V[:,:,2]-.002)
    for _ in range(10): Z=(np.roll(Z,1,0)+np.roll(Z,-1,0)+2*Z)/4; Z[:,1:-1]=(Z[:,:-2]+2*Z[:,1:-1]+Z[:,2:])/4
    Z+=.004
    A=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]; Tt=np.linspace(0,1,nv)[None]; fr=.5+.5*np.cos(A)
    body_h=(.060-.016*fr)*np.sin(np.pi*np.clip(Tt*.93+.05,0,1))**.75
    ph=2.6*Tt**.9+A/(2*np.pi)+.16*np.sin(2*A+1.3)+.10*np.sin(3*A+4*Tt)
    fold=.029*ridge(ph)*(.75+.25*np.sin(A*2+3*Tt))*np.sin(np.pi*np.clip(Tt*.9+.1,0,1))**.5
    fine=.0060*ridge(ph*2.7+.6*np.sin(A*3)+A/np.pi)+.0022*np.sin(23*A/2*2+9*Tt)*np.sin(6*Tt+2*A)
    lift=body_h+fold+fine
    out=np.stack([np.sin(A[:,0]),-np.cos(A[:,0]),0*A[:,0]],1)[:,None,:]
    V[:,:,2]=Z+.006+lift; V+=out*(.35*(fold+fine)*ss(.35,1,Tt))[:,:,None]
    cowl=finish(mesh('Tuch_Kragen',V.reshape(-1,3),grid(nu,nv,True),'N_Tuch',uv))
    def tail_strip(name,pts,w0,w1,back,seed):
        nu,nv=70,21; pts=np.array(pts,float); T=np.linspace(0,1,nu); C=np.stack([np.interp(T,np.linspace(0,1,len(pts)),pts[:,k]) for k in range(3)],1); V=[];uv=[]
        for _ in range(8): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
        for i,t in enumerate(T):
            w=w0+(w1-w0)*t
            for j in range(nv):
                q=j/(nv-1)*2-1; x=C[i,0]+q*w/2; zz=C[i,2]+.012*q*t; s=1 if back else -1
                h,_,_,_=clad.ray_cast(Vector((x,s*.6,zz)),Vector((0,-s,0))); y=h.y if h else C[i,1]; f=.012*ridge(q*1.6+seed+.35*np.sin(3*t))+.004*np.sin(q*11+4*t); V.append((x,y+s*(.005+f*(.35+.5*t)),zz)); uv.append((q*.4+.5,t*2))
        V=np.array(V).reshape(nu,nv,3)
        for _ in range(3): V[1:-1,:,1]=(V[:-2,:,1]+2*V[1:-1,:,1]+V[2:,:,1])/4
        return finish(mesh(name,V.reshape(-1,3),grid(nu,nv),'N_Tuch',uv))
    tail_strip('Tuch_vorn',[(.088,0,1.765),(.108,0,1.66),(.122,0,1.55),(.127,0,1.47),(.126,0,1.41)],.066,.074,False,.3)
    tail_strip('Tuch_hinten',[(.050,0,1.735),(.075,0,1.67),(.090,0,1.58),(.095,0,1.45)],.075,.095,True,.8)
if H.GELB: import Umhang; cape=Umhang.bau(globals())
# --- hair: tapered clumps, swept back, on the scalp ------------------------
P=get(head); hc=np.array([0,-.055,2.0]); ht=BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[tuple(f.vertices) for f in head.data.polygons if max(abs(head.data.vertices[i].co.x) for i in f.vertices)<.0895]) # skull only, strands pass behind the ears
def on_scalp(p):
    x,y,z=abs(p[0]),p[1],p[2]
    if x>.092 or z<1.86 or (x>.072 and -.088<y<.030 and z<2.008): return False
    if y<-.09: return z>np.interp(x,[0,.012,.03,.048,.064,.078],[2.036,2.043,2.057,2.062,2.040,1.995])
    return z>np.interp(y,[-.09,-.078,-.062,-.045,-.01,.015,.05],[1.992,1.950,1.955,1.992,1.985,1.93,1.875])
faces=[p for p in head.data.polygons if p.material_index==0 and p.normal@Vector(np.array(p.center)-hc)>0 and on_scalp(p.center)]
ar=np.array([f.area for f in faces]); roots=[]; tries=0
while len(roots)<(520 if H.ROT else 430 if H.GELB else 600) and tries<60000:
    tries+=1; f=faces[rng.choice(len(faces),p=ar/ar.sum())] if tries%1==0 else None
    vs=[np.array(head.data.vertices[i].co) for i in f.vertices]; w=rng.dirichlet(np.ones(len(vs))); r=sum(a*b for a,b in zip(w,vs)); front=r[1]<-.085
    if all(np.sum((r-q[0])**2)>(.0066 if front else .0082)**2 for q in roots): roots.append((r,np.array(f.normal)))
print('INFO_ROOTS',len(roots),tries)
HV=[];HF=[];HU=[];HN=[];HW=[];HS=[]
def card(C,Nn,wid,col,roll):
    n=len(C); D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; b0=len(HV)
    for i in range(n):
        t=i/(n-1); X=np.cross(D[i],Nn[i]); X/=np.linalg.norm(X)+1e-9; Y=np.cross(X,D[i]); X2=X*np.cos(roll)+Y*np.sin(roll); Y2=np.cross(X2,D[i]); w=wid*(.62+.55*np.sin(min(t*2.2,1)*np.pi/2))*(1-t**2.6)**.75+.0004
        for j,q in enumerate((-1,0,1)):
            p=C[i]+X2*q*w/2-Y2*(.22*w*abs(q)); HV.append(p); HU.append((col*.25+.125+q*.118,1-t)); nn=(p-hc)/np.linalg.norm(p-hc); nn=nn*.55+Y2*.45*np.sign(Y2@nn+1e-9); HN.append(nn/np.linalg.norm(nn)); HW.append(ss(.25,1,t)*ss(-.03,.05,C[0][1])*.55 if H.ROT else ss(.2,1,t)*.35 if H.GELB else ss(.04,.30,t)); HS.append(ss(.42,.95,t)*.85 if H.VIOLETT else 0.)
    for i in range(n-1):
        for j in range(2): a=b0+i*3+j; HF.append((a,a+1,a+4,a+3))
bt=tree([body,vest]) if H.VIOLETT else None
if H.GELB: # pointed locks combed back from the brow, fanning out a little above the ears. Every strand runs into the lock nearest to its root.
    def lock(r,nrm):
        s=np.sign(r[0]); side=ss(.035,.080,abs(r[0])); front=ss(-.075,-.140,r[1]); low=ss(1.97,1.90,r[2]); back=ss(.0,.07,r[1]); n=12
        ln=(.108+.016*front+.020*side*(1-low)-.034*low-.018*back)*rng.uniform(.80,1.18)
        flow=np.array([s*(.10+.62*side*(1-.6*back)),1.,.10+.06*side-.75*low-.75*back])+rng.normal(0,.09,3); flow/=np.linalg.norm(flow)
        v=nrm*(.36+.30*front+.10*side)+flow*.8; v/=np.linalg.norm(v); C=[r-nrm*.002]; up=rng.uniform(.0,.09)*(1-low)
        for i in range(1,n):
            t=i/(n-1); v=v*.80+flow*.20+np.array([0,0,up*(t>.5)-.012]); v/=np.linalg.norm(v); q=C[-1]+v*ln/(n-1); h,no,_,_=ht.find_nearest(Vector(q)); o=(q-np.array(h))@np.array(no); m=.005+.012*min(t*3,1)
            C.append(q+np.array(no)*max(0,m-o))
        return np.array(C)
    seeds=[]
    for r,nrm in roots:
        if all(np.linalg.norm(r-q[0])>.0185 for q in seeds): seeds.append((r,nrm,lock(r,nrm)))
    sr=np.array([q[0] for q in seeds]); T=np.linspace(0,1,12)[:,None]; print('INFO_LOCKS',len(seeds))
    for r,nrm in roots:
        k=int(np.argmin(np.linalg.norm(sr-r,axis=1))); G=seeds[k][2]; reach=rng.uniform(.80,1.03); f=np.linspace(0,11*min(reach,1),12); L=np.stack([np.interp(f,np.arange(12),G[:,c]) for c in range(3)],1)
        C=L+(r-sr[k])*(1-.86*ss(0,.95,T))+nrm*.004*np.sin(T*np.pi)*rng.uniform(-.3,1); Nn=C-hc; Nn/=np.linalg.norm(Nn,axis=1)[:,None]; w=rng.uniform(.017,.026); col=rng.integers(0,4)
        card(C,Nn,w,col,rng.normal(0,.22)); card(C+rng.normal(0,.001,3),Nn,w*.8,(col+1)%4,.9+rng.normal(0,.2))
        if rng.random()<.5: card(C,Nn,w*.7,(col+2)%4,-.9+rng.normal(0,.2))
for r,nrm in ([] if H.GELB else roots):
    s=np.sign(r[0]); top=ss(2.03,2.085,r[2]); front=ss(-.085,-.150,r[1]); low=ss(1.96,1.89,r[2]); sidew=ss(.05,.085,abs(r[0]))
    ln=(.146+.040*top+.022*front-.022*sidew*(1-low)-.012*low)*rng.uniform(.62,1.25)
    flow=np.array([s*(.10+.16*sidew)*rng.uniform(.4,1.5),1.,.20*front+.05*top-.16*sidew-1.0*low]); flow+=rng.normal(0,.13,3); flow/=np.linalg.norm(flow)
    lift=.40*front+.26*top+.13; n=11
    if H.VIOLETT: # long silver mane, off the face, over the shoulders and down the back
        ln=(.60+.16*top+.10*front-.10*low)*rng.uniform(.70,1.16); n=24; lift=.22*front+.13*top+.05; flow=np.array([s*(.10+.10*sidew)*rng.uniform(.3,1.5),1.,.34*front+.12*top-.55*low]); flow+=rng.normal(0,.10,3); flow/=np.linalg.norm(flow)
    C=[r-nrm*.002]; v=nrm*lift+flow*.75; v/=np.linalg.norm(v); st=ln/(n-1); tipup=rng.uniform(-.25,.42)*(1-low)
    for i in range(1,n):
        t=i/(n-1); v=v*(1-.22)+flow*.22+np.array([0,0,1])*tipup*.10*(t>.55)-np.array([0,0,1])*.018
        if H.VIOLETT: g=ss(.06,.50,t); flow=flow*(1-.10*g)+np.array([s*.02,.10-.10*g,-1.])*.13*g; v=v*(1-.10*g)+flow*.10*g+rng.normal(0,.018,3)
        v/=np.linalg.norm(v); p=C[-1]+v*st
        h,no,_,dist=ht.find_nearest(Vector(p)); 
        if h is not None:
            o=(p-np.array(h))@np.array(no); m=.004+.010*min(t*3,1)
            if o<m: p=p+np.array(no)*(m-o)
        if H.VIOLETT and p[2]<1.90:
            h,no,_,dist=bt.find_nearest(Vector(p)); o=(p-np.array(h))@np.array(no); m=.020+.03*t
            if o<m: p=p+np.array(no)*(m-o)
        C.append(p)
    C=np.array(C); Nn=C-hc; Nn/=np.linalg.norm(Nn,axis=1)[:,None]; w=rng.uniform(.019,.033); col=rng.integers(0,4)
    card(C,Nn,w,col,rng.normal(0,.25)); card(C+rng.normal(0,.0012,3),Nn,w*.8,(col+1)%4,.95+rng.normal(0,.2)); 
    if rng.random()<.6: card(C,Nn,w*.75,(col+2)%4,-.95+rng.normal(0,.2))
brow0=len(HV)
# brows: short dense hairs along the ridge
for s in(1,-1):
    for k in range(110 if H.VIOLETT else 190):
        t=rng.random()**.9; x=.0110+.049*t; z=1.9752+.0145*min(t*1.35,1)-.007*max(0,t-.74)/.26+rng.normal(0,.0025*(1-.55*t)); h,no,_,_=ht.ray_cast(Vector((s*x,-.6,z)),Vector((0,1,0)))
        if h is None: continue
        d=np.array([s*1.,0,.42*(1-t)-.10]); no=np.array(no); d-=no*(d@no); d/=np.linalg.norm(d); L=rng.uniform(.009,.014); L*=.72 if H.VIOLETT else 1.; h=h+Vector((0,0,.0045+.0030*t))*H.VIOLETT; C=np.array([np.array(h)+no*(.0004+.0016*np.sin(q*np.pi*.8))+d*L*q for q in np.linspace(0,1,4)]); card(C,np.repeat(no[None],4,0),.0019 if H.VIOLETT else .0034,rng.integers(0,4),0)
nbrow=len(HV)
if H.VIOLETT: HW[brow0:]=[0.]*(len(HW)-brow0); HS[brow0:]=[0.]*(len(HS)-brow0)
hair=mesh('Haar',HV,HF,'N_Haar',np.array(HU)); hw=np.array(HW); hs=np.array(HS); weigh(hair,lambda P:{'mane':hw*(1-hs),'head':(1-hw)*(1-hs),'scarf':hs})
hair.data.normals_split_custom_set_from_vertices([tuple(n) for n in HN]); print('INFO_HAIR',len(HV),len(HF))
def calm(P):
    w=skinw(P); z=np.zeros(len(P)); h=w.pop('head',z); n=w.pop('neck_01',z); w['spine_03']=w.get('spine_03',z)+h*.7+n*.6; w['neck_01']=h*.3+n*.4
    for s in'lr':
        u=w.pop('upperarm_'+s,z); w['clavicle_'+s]=w.get('clavicle_'+s,z)+u
    return w
if H.ROT: weigh(cowl,calm); weigh(bpy.data.objects['Tuch_vorn'],calm)
if H.ROT: weigh(bpy.data.objects['Tuch_hinten'],lambda P:{'scarf':ss(1.735,1.64,P[:,2]),'spine_03':1-ss(1.735,1.64,P[:,2])})
inner=np.load(H.art/'inner.npy')
FT=get(body); inner=inner|(FT[:,2]<.105)
# hidden trunk skin is removed last, it was needed as collider
b=bmesh.new(); b.from_mesh(body.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(inner)[0]],context='VERTS'); b.to_mesh(body.data); b.free()
for o in rig.children:
    if o.type=='MESH' and not any(m.type=='ARMATURE' for m in o.modifiers): o.modifiers.new('Skin','ARMATURE').object=rig
print('MODEL',{o.name:len(o.data.vertices) for o in rig.children if o.type=='MESH'})
bpy.ops.wm.save_as_mainfile(filepath=str(H.art/'Modell.blend'))
