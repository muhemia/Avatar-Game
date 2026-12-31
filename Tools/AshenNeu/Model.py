"""Ears, vest, straps, scarf, shoulder plate, hair, wraps and skirt on the fitted base.
blender -b --factory-startup Art/AshenNeu/Basis.blend -P Tools/AshenNeu/Model.py -> Art/AshenNeu/Modell.blend"""
import bpy,bmesh,numpy as np,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent)); import Held as H
root=H.root; rng=np.random.default_rng(7)
rig=bpy.data.objects['Ashen']; body=bpy.data.objects['Koerper']; head=bpy.data.objects['Kopf']; sc=bpy.context.scene
rig.data.pose_position='REST'
for o in list(bpy.data.objects):
    if o.type=='MESH' and not o.name.startswith(('Koerper','Kopf','Briar','Quiver','Thornbow','SM_Sehne','Laufschuh','Schuhband')): bpy.data.objects.remove(o)
q=bpy.data.objects['Quiver']; Q=np.array([v.co for v in q.data.vertices]); cq=Q.mean(0); axq=np.linalg.svd(Q-cq,full_matrices=False)[2][0]
for v in q.data.vertices: r=np.array(v.co)-cq; al=(r@axq)*axq; v.co=cq+al+(r-al)*.74
if not H.ROT:
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name.startswith(('Briar','Quiver','SM_Sehne')): bpy.data.objects.remove(o)
print('LEFT',[o.name for o in bpy.data.objects if o.type=='MESH'])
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
# --- new recurve bow: same grip, same string anchors, new limbs ------------
old=bpy.data.objects['Thornbow']; bpy.data.objects.remove(old); C0=np.array([.22,.27,1.34]); V=[];F=[];COLR=[]; zs=np.linspace(-.955,.955,150); na=16
prof=lambda z:np.interp(abs(z),[0,.10,.20,.34,.50,.66,.80,.86,.92,.955],[0,-.004,-.022,-.030,-.004,.052,.118,.122,.098,.070])
yy=np.array([prof(z) for z in zs])
for _ in range(3): yy[1:-1]=(yy[:-2]+2*yy[1:-1]+yy[2:])/4
for i,z in enumerate(zs):
    q=abs(z); ty=np.gradient(yy,zs)[i]; tn=np.array([0,ty,1])/np.hypot(1,ty); nb=np.array([0,tn[2],-tn[1]])
    wx=np.interp(q,[0,.10,.13,.30,.60,.84,.955],[.0155,.0155,.019,.023,.016,.0095,.004]); wy=np.interp(q,[0,.10,.13,.22,.50,.84,.955],[.0185,.0185,.022,.016,.0105,.0085,.004])
    ring=.0022*abs(math.sin(z*np.pi/.0125)) if q<.105 else .0; band=.003*(ss(.112,.118,q)-ss(.132,.138,q))+.0025*(ss(.80,.806,q)-ss(.836,.842,q)); tip=q>.865
    for j in range(na):
        a=2*np.pi*j/na; ca,sa=np.cos(a),np.sin(a); V.append(C0+np.array([ca*(wx+ring+band),yy[i],z])+nb*sa*(wy+ring+band))
        col=(.105,.060,.038) if q<.105 else (.62,.40,.16) if band>.0012 else (.66,.58,.44) if tip else (.085,.046,.030)
        if not tip and q>.15 and abs(sa)<.42 and abs(math.sin(q*26))>.90: col=(.60,.36,.12)
        COLR.append((*col,1))
F=grid(len(zs),na)+[(i*na+na-1,(i+1)*na+na-1,(i+1)*na,i*na) for i in range(len(zs)-1)]
def leaf(z0,sgn,xs,ln,out): # carved bone leaves hugging the limb
    b0=len(V); zz=np.linspace(0,1,12)
    for t in zz:
        zc=z0+sgn*ln*t; y0=np.interp(zc,zs,yy)-.016-out*math.sin(t*np.pi*.6); w=.011*math.sin(min(1,t*1.15+.12)*np.pi)**.8
        for k in(-1,0,1): V.append(C0+np.array([xs*(.008+.020*t)+k*w,y0-.004*(k==0),zc])); COLR.append((.60,.52,.38,1) if k else (.72,.52,.24,1))
    F.extend([(b0+i*3+k,b0+i*3+k+1,b0+i*3+k+4,b0+i*3+k+3) for i in range(11) for k in(0,1)])
for s in(1,-1):
    for x_ in(1,-1): leaf(s*.145,s,x_,.17,.012); leaf(s*.24,s,x_,.13,.008)
    b0=len(V); gz=.150*s; gy=np.interp(gz,zs,yy)-.020 # moonstone
    for i in range(10):
        for j in range(12): p=np.pi*i/9; a=2*np.pi*j/12; V.append(C0+np.array([.011*np.sin(p)*np.cos(a),gy-.009*np.sin(p)*np.sin(a),gz+.017*np.cos(p)])); COLR.append((.12,.62,.66,1))
    F+= [tuple(b0+q for q in f) for f in grid(12,10,True)] if False else [(b0+i*12+j,b0+i*12+(j+1)%12,b0+(i+1)*12+(j+1)%12,b0+(i+1)*12+j) for i in range(9) for j in range(12)]
if not H.ROT:
    import Waffen; V,F,COLR=Waffen.bau(H.NAME,C0,rig)
mat('N_Holz',(.1,.06,.04)); bow=mesh('Thornbow',V,F,'N_Holz'); ca=bow.data.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
for i,c in enumerate(COLR): ca.data[i].color=c
weigh(bow,(lambda P:{'bow_grip':(P[:,0]<=C0[0]+.2)*1.,'bow_top':(P[:,0]>C0[0]+.2)*1.}) if H.VIOLETT else (lambda P:{'bow_grip':(P[:,1]<=C0[1]+.5)*1.,'quiver_base':(P[:,1]>C0[1]+.5)*1.}) if H.GELB else lambda P:{'bow_grip':ss(.17,.10,np.abs(P[:,2]-1.34)),'bow_top':(1-ss(.17,.10,np.abs(P[:,2]-1.34)))*(P[:,2]>1.34),'bow_bottom':(1-ss(.17,.10,np.abs(P[:,2]-1.34)))*(P[:,2]<=1.34)})
if not H.ROT: # both weapons were built apart to tell their weights, now they go to their bones
    P=get(bow); P[:,0]-=.4*(P[:,0]>C0[0]+.2)*H.VIOLETT; P[:,1]-=1.*(P[:,1]>C0[1]+.5)*H.GELB; put(bow,P)
# --- ears: long, pointed, swept back ---------------------------------------
P=get(head)
for s in(1,-1):
    x=P[:,0]*s; near=(x>.075)&(P[:,2]>1.885)&(P[:,2]<2.0)&(P[:,1]>-.09)&(P[:,1]<.035)
    e=near*ss(.088,.099,x); q=P[near&(x>.1)]; c=(q.min(0)+q.max(0))/2; print('EAR',s,q.min(0).round(4),q.max(0).round(4))
    d=np.array([.55*s,.72,.42]); d/=np.linalg.norm(d)
    r=P-c; up=np.array([0,-.45,.9]); up/=np.linalg.norm(up)
    t=r@d; h=ss(-.012,.034,t+.35*(r@up)); 
    P+=(e*h**1.6)[:,None]*d*.022
    r=P-c; t=r@d; side=np.cross(d,[s,0,0]); side/=np.linalg.norm(side); k=r@side
    pass
put(head,P)
# --- drop overlay shells that need translucent materials, assign slots ------
hm=[m.name for m in head.data.materials]
b=bmesh.new(); b.from_mesh(head.data); bmesh.ops.delete(b,geom=[f for f in b.faces if hm[f.material_index].startswith(('saliva','eyeshell','eyeEdge'))],context='FACES'); b.to_mesh(head.data); b.free()
def slot(n):
    return 'N_Zahn' if n.startswith('teeth') else 'N_Auge' if n.startswith(('eyeLeft','eyeRight')) else 'N_Wimper' if n.startswith('eyelashes') else 'N_Kopf'
tgt=[slot(n) for n in hm]; order=['N_Kopf','N_Auge','N_Zahn','N_Wimper']; ix=[order.index(tgt[p.material_index]) for p in head.data.polygons]
isleft=[hm[p.material_index].startswith('eye') and not hm[p.material_index].startswith('eyelash') for p in head.data.polygons]
head.data.materials.clear(); [head.data.materials.append(bpy.data.materials[n]) for n in order]; head.data.polygons.foreach_set('material_index',ix)
body.data.materials.clear(); body.data.materials.append(bpy.data.materials['N_Koerper'])
# --- ear fins: membrane between three ribs, scalloped trailing edge -----------
P=get(head); uvl=head.data.uv_layers[0].data; uvv=np.zeros((len(P),2))
for l_ in head.data.loops: uvv[l_.vertex_index]=uvl[l_.index].uv
for s in(1,-1):
    x=P[:,0]*s; E_=np.nonzero((x>.0945)&(P[:,2]>1.915)&(P[:,2]<1.988)&(P[:,1]>-.08)&(P[:,1]<.01))[0]; Q=P[E_]; zt,zb=1.977,1.932; print('INFO_OHR',s,len(Q),Q.min(0).round(3),Q.max(0).round(3)); rt=[]
    for z_ in np.linspace(zt,zb,12): b_=np.abs(Q[:,2]-z_)<.005; q_=Q[b_]; rt.append(q_[np.argmax(q_[:,0]*s*.55+q_[:,1]*.85)])
    rt=np.array(rt)
    for _ in range(4): rt[1:-1]=(rt[:-2]+2*rt[1:-1]+rt[2:])/4
    nu,nv=61,22; V=[];uv=[]; c0=uvv[E_[np.argmin(np.linalg.norm(Q-rt[8],axis=1))]]; d0=np.array([.74*s,.56,.46]); d1=np.array([.62*s,.76,-.30])
    for i in range(nu):
        u=i/(nu-1); r0=np.array([np.interp(u*11,range(12),rt[:,k]) for k in range(3)]); d_=d0*(1-u)+d1*u; d_/=np.linalg.norm(d_); rib=abs(math.cos(u*np.pi*3)); L=(.088*(1-u)**.95+.014)*(.70+.30*rib**2.2); ot=np.array([.80*s,-.60,.05])
        for j in range(nv):
            v=j/(nv-1); cup=.0075*math.sin(v*np.pi*.8)*(1-.35*u)-.0016*rib**6*(1-v*.6); V.append(r0-d_*.006+d_*(L+.006)*v-ot*cup+np.array([0,0,.010])*v*v*(1-u)); uv.append(c0+np.array([(u-.5)*.022,(v-.5)*.022]))
    o=mesh('Ohr'+('_l' if s>0 else '_r'),V,grid(nu,nv),'N_Kopf',uv); m=o.modifiers.new('d','SOLIDIFY'); m.thickness=.0030; m.offset=0; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
    T0=get(o); weigh(o,rigid('head'))
# --- vest from the trunk surface --------------------------------------------
B=get(body); W=table(body); zero=np.zeros(len(B)); g=lambda k:W.get(k,zero)
body.data.calc_loop_triangles(); Nn=np.array([v.normal for v in body.data.vertices])
arm=g('upperarm_l')+g('upperarm_r')+g('lowerarm_l')+g('lowerarm_r'); leg=g('calf_l')+g('calf_r')
shoulder=np.abs(B[:,0])-(.168+.02*ss(1.45,1.35,B[:,2]))-.03*ss(1.6,1.45,B[:,2])
def field(P): # >0 keeps cloth: armhole, neck opening, hem
    X=np.interp(P[:,2],[1.02,1.40,1.47,1.53,1.62,1.70,1.76],[.245,.245,.225,.190,.160,.142,.135]); f1=X-np.abs(P[:,0])
    X=X*(.80 if H.VIOLETT else 1.0); f1=X-np.abs(P[:,0]); f2=np.where(P[:,2]>1.6,np.hypot(P[:,0],P[:,1]+.02)-(.066 if H.VIOLETT else .088),1.); return np.minimum(np.minimum(f1,f2),P[:,2]-1.05)
trunk=(field(B)>.0)&((arm<.55)|(B[:,2]>1.40)|(np.abs(B[:,0])<.2))&~((arm>.3)&(B[:,2]<1.42)&(np.abs(B[:,0])>.235))
b=bmesh.new(); b.from_mesh(body.data); n0=len(b.verts); b.from_mesh(head.data); b.verts.ensure_lookup_table(); b.verts.index_update()
hb=set(range(n0,len(b.verts))); layer=b.verts.layers.deform.active
bmesh.ops.delete(b,geom=[f for f in b.faces if all(v.index>=n0 for v in f.verts) and (f.material_index!=0 or max(v.co.z for v in f.verts)>1.80)],context='FACES')
bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=.0006)
hand=[v for v in b.verts if v.co.z<1.42 and abs(v.co.x)>.245]; bmesh.ops.delete(b,geom=hand,context='VERTS')
fv=lambda v:float(field(np.array([v.co]))[0])
F={v:fv(v) for v in b.verts}
for e in list(b.edges):
    u,v=e.verts; x,y=F[u],F[v]
    if x*y<0:
        ne,nv_=bmesh.utils.edge_split(e,u,abs(x)/(abs(x)+abs(y))); F[nv_]=0.
for f in list(b.faces):
    zz=[v for v in f.verts if F.get(v,1)==0.]
    if len(zz)==2 and not b.edges.get(zz): 
        try: bmesh.utils.face_split(f,zz[0],zz[1])
        except ValueError: pass
bmesh.ops.delete(b,geom=[f for f in b.faces if any(F[v]<0 for v in f.verts)],context='FACES')
bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
for _ in range(14):
    mv={}
    for v in b.verts:
        n=[e.other_vert(v) for e in v.link_edges if e.is_boundary]
        if len(n)==2: mv[v]=(n[0].co+n[1].co)*.25+v.co*.5
    for v,c in mv.items(): v.co=c
if layer: 
    for v in b.verts: v[b.verts.layers.deform.active].clear()
me=bpy.data.meshes.new('Weste'); b.to_mesh(me); b.free(); vest=bpy.data.objects.new('Weste',me); sc.collection.objects.link(vest); vest.parent=rig
me.materials.clear(); me.materials.append(bpy.data.materials['N_Weste']); me.polygons.foreach_set('material_index',[0]*len(me.polygons)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
def smooth(o,n,f=.5,border=True):
    m=o.modifiers.new('s','SMOOTH'); m.iterations=n; m.factor=f; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s')
smooth(vest,10); me.update(); V=get(vest); N=np.array([v.normal for v in me.vertices])
fold=.0022*np.sin(70*V[:,2]+9*V[:,0]+3*np.sin(14*V[:,0]))*ss(1.45,1.25,V[:,2])+.0016*np.sin(48*(V[:,2]+.6*np.abs(V[:,0])))*ss(1.3,1.5,V[:,2])
put(vest,V+N*(.0085+fold)[:,None]); m=vest.modifiers.new('d','SOLIDIFY'); m.thickness=.006; m.offset=-1; bpy.context.view_layer.objects.active=vest; bpy.ops.object.modifier_apply(modifier='d')
# remove skin that lies well under the vest
inner=trunk.copy(); b=bmesh.new(); b.from_mesh(body.data); b.verts.ensure_lookup_table()
for _ in range(5):
    inner=np.array([inner[v.index] and all(inner[e.other_vert(v).index] for e in v.link_edges) for v in b.verts])
b.free()
def tree(objs):
    V=[];F=[]
    for o in objs:
        n=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
skin=tree([body,head]); clad=tree([vest,body,head])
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
skinw=nearest_weights([body,head]); weigh(vest,skinw)
# --- ribbon helper: a strap that follows the clad surface --------------------
def strap(name,pts,width,m,thick=.005,lift=.004,n=70,trim=0,surface=None):
    surface=surface or clad; pts=np.array(pts,float); t=np.linspace(0,1,len(pts)); T=np.linspace(0,1,n); C=np.stack([np.interp(T,t,pts[:,i]) for i in range(3)],1)
    for _ in range(6): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    prof=[(-1,0),(-1,.7),(-.88,1),(-.5,1.06),(0,1.1),(.5,1.06),(.88,1),(1,.7),(1,0)]
    S=[];NN=[]
    for c in C:
        ax=Vector((c[0]*.92*float(ss(1.52,1.70,c[2])),-.015,min(c[2],1.62))); d=(Vector(c)-ax).normalized(); p,no,_,_=surface.ray_cast(ax+d*.45,-d); p=p or Vector(c); S.append(p); NN.append(d)
    S=np.array(S);NN=np.array(NN)
    for _ in range(4): S[1:-1]=(S[:-2]+2*S[1:-1]+S[2:])/4; NN[1:-1]=(NN[:-2]+2*NN[1:-1]+NN[2:])/4
    NN/=np.linalg.norm(NN,axis=1)[:,None]; D=np.gradient(S,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; X=np.cross(D,NN); X/=np.linalg.norm(X,axis=1)[:,None]
    V=[];uv=[]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))])
    for i in range(n):
        for a,h in prof:
            q=S[i]+X[i]*a*width/2; hit,no,_,_=surface.ray_cast(Vector(q+NN[i]*.12),Vector(-NN[i]),.2); base=(np.array(hit) if hit else q)+NN[i]*lift
            q=q+NN[i]*max(0,(base-q)@NN[i]); V.append(q+NN[i]*h*thick); uv.append((L[i]/.4,(a+1)/2))
    o=mesh(name,V,grid(n,len(prof)),m,uv); weigh(o,skinw); return o
z=lambda s:s
# crossing chest straps, front and back
for s,nm,l in(((1,'Riemen_L',.0045),) if H.GELB else ((1,'Riemen_L',.0045),(-1,'Riemen_R',.0085))):
    strap(nm+'_v',[(s*.105,-.02,1.735),(s*.10,-.11,1.66),(s*.05,-.16,1.55),(0,-.17,1.475),(-s*.07,-.16,1.38),(-s*.125,-.12,1.28),(-s*.15,-.07,1.2)],.040,'N_Leder',lift=l)
    strap(nm+'_h',[(s*.105,-.02,1.735),(s*.10,.08,1.68),(s*.05,.14,1.57),(0,.14,1.475),(-s*.07,.12,1.36),(-s*.13,.07,1.26),(-s*.15,.02,1.19)],.040,'N_Leder',lift=l)
def belt(name,z0,w,l,tilt=0,m='N_Leder'):
    pts=[]
    for a in np.linspace(0,2*np.pi,49):
        d=Vector((math.sin(a),-math.cos(a),0)); o=Vector((0,-.01,z0+tilt*math.sin(a)))+d*.6; h,no,_,_=clad.ray_cast(o,-d); pts.append(np.array(h) if h else np.array(o-d*.42))
    return strap(name,pts,w,m,thick=.006,lift=l,n=120)
belt('Gurt_1',1.215,.050,.006); belt('Gurt_2',1.195,.026,.013,.014)
# bone clasps: three ribbed petals
def clasp(name,z0,k=1.):
    h,no,_,_=clad.ray_cast(Vector((0,-1,z0)),Vector((0,1,0))); c=np.array(h)+np.array([0,-.017,0]); V=[];F=[];uv=[]
    for x0,rx,rz,ry in((0,.010,.032,.011),(-.013,.008,.025,.008),(.013,.008,.025,.008)):
        b0=len(V); nu,nv=20,13
        for i in range(nu):
            for j in range(nv):
                a=2*np.pi*i/nu; p=np.pi*j/(nv-1); r=np.sin(p)**.8*(1+.10*np.cos(6*a)); V.append(c+k*np.array([x0+rx*r*np.cos(a),-ry*r*np.sin(a)+.3*abs(x0),rz*np.cos(p)])); uv.append((i/nu,j/nv))
        F+=[tuple(b0+q for q in f) for f in grid(nu,nv,True)]
    o=mesh(name,V,F,'N_Metall',uv); weigh(o,skinw)
H.GELB or clasp('Spange_Brust',1.475,1.15); clasp('Spange_Gurt',1.21,1.1)
# --- cloth wraps on forearms and shins --------------------------------------
def wrap(name,a,c,bone,t0,t1,turns,nz=110,na=40,extra=.0,surf=None):
    A=np.array(a);C=np.array(c);ax=C-A;L=np.linalg.norm(ax);ax/=L; X=np.cross(ax,[0,1,0]);X/=np.linalg.norm(X);Y=np.cross(ax,X);V=[];uv=[]
    for i in range(nz):
        t=t0+(t1-t0)*i/(nz-1); o=A+ax*L*t
        rr=[]
        for j in range(na):
            an=2*np.pi*j/na; d=X*np.cos(an)+Y*np.sin(an); h,_,_,dist=(surf or skin).ray_cast(Vector(o),Vector(d),.14); rr.append(dist if h else .045)
        rr=np.array(rr); rr=np.minimum(rr,np.median(rr)*1.35)
        for _ in range(3): rr=(np.roll(rr,1)+2*rr+np.roll(rr,-1))/4
        for j in range(na):
            an=2*np.pi*j/na; f=(i/(nz-1)*turns+j/na)%1; f2=(i/(nz-1)*turns*.55-j/na)%1
            h=.0055+.0045*f**.55+(.0045*ss(.62,.68,f2)*ss(1,.94,f2)); e=min(i,nz-1-i)/5
            V.append(o+(X*np.cos(an)+Y*np.sin(an))*(rr[j]+h*min(1,.25+e)+.0008*np.sin(9*an+i*.7))); uv.append((j/na*2,i/(nz-1)*2))
    o=mesh(name,V,grid(nz,na)+[(i*na+na-1,(i+1)*na+na-1,(i+1)*na,i*na) for i in range(nz-1)],'N_Wickel',uv); weigh(o,skinw); return o
J={b.name:np.array(b.head_local) for b in rig.data.bones}
for o in list(bpy.data.objects):
    if o.type=='MESH' and (o.name.startswith(('Einfassung','Armwickel','Arm','Stulpe','Unterarm','Bandage','Wickel')) ): bpy.data.objects.remove(o)
for s in('_l','_r'): wrap('Wickel_Arm'+s,J['lowerarm'+s],J['hand'+s],'lowerarm'+s,.30,.97,7); wrap('Wickel_Bein'+s,J['calf'+s],J['foot'+s],'calf'+s,.64,1.02,7)
for s,shoe in(('_l','Laufschuh'),('_r','Laufschuh.001')):
    sh=bpy.data.objects[shoe]; c=np.mean([v.co for v in sh.data.vertices],0); s1=1 if c[0]>0 else -1
    if (s=='_l')!=(s1>0): sh=bpy.data.objects['Laufschuh.001' if shoe=='Laufschuh' else 'Laufschuh']
    a=J['foot'+s]*np.array([1,1,0])+np.array([0,.01,.052]); b=J['ball'+s]*np.array([1,1,0])+np.array([0,-.015,.034]); wrap('Wickel_Fuss'+s,a,b,'foot'+s,.12,1.02,4.5,nz=80,surf=tree([sh]))
# --- layered leaf skirt ------------------------------------------------------
AN=np.linspace(-np.pi,np.pi*3,145); RR=[]
for zq in(1.185,1.045):
    r=[]
    for a in AN:
        d=Vector((math.sin(a),-math.cos(a),0)); o=Vector((0,-.012,zq)); h,_,_,_=clad.ray_cast(o+d*.40,-d); r.append((h-o).length if h else .17)
    r=np.array(r)
    for _ in range(4): r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
    RR.append(r)
hip=lambda a,t:np.interp(a,AN,RR[0])*(1-ss(0,.45,t))+max(np.interp(a,AN,RR[1]),np.interp(a,AN,RR[0]))*ss(0,.45,t)
for layer in(1,0):
    for k in range(10):
        a=k*np.pi/5+(np.pi/10 if layer else 0); bone='leaf_%02d'%k; d=np.array([math.sin(a),-math.cos(a),0]); side=np.array([math.cos(a),math.sin(a),0])
        ln=(.36 if layer else .40)+.05*abs(math.cos(a))**3; wd=.062
        if H.GELB: ln*=1.16+.10*math.sin(k*2.4)
        if H.VIOLETT: ln*=.86+.16*math.sin(a+.6); wd*=.90
        nu,nv=31,13; V=[];uv=[]
        for i in range(nu):
            t=i/(nu-1); half=wd*(.86+.34*math.sin(min(t/.42,1)*np.pi*.5)) if t<.42 else wd*1.20*(1-((t-.42)/.58)**1.45)
            half=max(half,.0008)
            for j in range(nv):
                q=(j/(nv-1)*2-1); zz=1.200-ln*t; ang=a+q*half/.185; dd=Vector((math.sin(ang),-math.cos(ang),0)); 
                r=hip(ang,t)-.007*(t<.04)+.009+.012*float(ss(.12,.45,t))+.011*(1-layer)+.010*t+.010*(1-q*q)*math.sin(min(t*1.6,1)*np.pi*.5)+(.0045*(abs(q)<.09))
                V.append(np.array([0,-.012,zz])+np.array(dd)*r); uv.append((.5+q*.5*half/wd/1.25,1-t))
        o=mesh('Blatt_%d_%02d'%(layer,k),V,grid(nu,nv),'N_Schoss',uv); m=o.modifiers.new('d','SOLIDIFY'); m.thickness=.0035; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        weigh(o,lambda P:{bone:ss(1.21,1.15,P[:,2]),'pelvis':1-ss(1.21,1.15,P[:,2])})
# --- shoulder plate, two bone shells ----------------------------------------
def shell(name,bone,u0,u1,v0,v1,out,shape,nu=40,nv=36):
    # u runs from the neck over the shoulder down the arm, v runs front to back
    A=J['clavicle_r']*np.array([1,1,1])+np.array([-.055,0,.0]); C=J['upperarm_r']; E=J['lowerarm_r']; path=np.array([A,(A+C)/2+[0,0,.004],C+[.012,0,.0],C+(E-C)*.28,C+(E-C)*.62]); tt=np.linspace(0,1,5); V=[];uv=[]
    for i in range(nu):
        for j in range(nv):
            fu,fv=i/(nu-1),j/(nv-1); u,v=shape(fu,fv,u0,u1,v0,v1)
            o=np.array([np.interp(u,tt,path[:,k]) for k in range(3)]); ax=np.array([np.interp(min(u+.05,1),tt,path[:,k])-np.interp(max(u-.05,0),tt,path[:,k]) for k in range(3)]); ax/=np.linalg.norm(ax)
            Y=np.array([0,-1.,0]); Z=np.cross(ax,Y); Z=Z*np.sign(Z[2]+1e-9) if abs(Z[2])>.05 else np.array([-1.,0,0]); Z/=np.linalg.norm(Z); d=Z*math.cos(v)+Y*math.sin(v)
            h,_,_,dist=clad.ray_cast(Vector(o),Vector(d),.3); V.append((o,d,dist if h else .1)); uv.append((fu,fv))
    R=np.array([v[2] for v in V]).reshape(nu,nv); lo=R.copy()
    for _ in range(14):
        p=np.pad(R,1,'edge'); R=np.maximum((p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+R*2)/6,lo*.985)
    R=R.ravel()+out; V=[v[0]+v[1]*r for v,r in zip(V,R)]
    o=mesh(name,V,grid(nu,nv),'N_Platte',uv); m=o.modifiers.new('d','SOLIDIFY'); m.thickness=.009; m.offset=1; b_=o.modifiers.new('b','BEVEL'); b_.width=.0025; b_.segments=2; b_.limit_method='ANGLE'; b_.angle_limit=.9
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.modifier_apply(modifier='b'); weigh(o,rigid(bone)); return o
def big(fu,fv,u0,u1,v0,v1):
    w=.80+.20*math.sin(min(fu*1.5,1)*np.pi/2); k=(fv*2-1); end=u1-(.10*abs(k)**1.6)+.05*math.cos(k*np.pi*1.5)*(fu**4); return u0+(end-u0)*fu, (v0+v1)/2+k*(v1-v0)/2*w*(1-.10*fu**3)
def small(fu,fv,u0,u1,v0,v1):
    k=(fv*2-1); return u0+(u1-u0-.12*abs(k)**1.5)*fu, (v0+v1)/2+k*(v1-v0)/2*(.74+.26*math.sin(min(fu*1.35,1)*np.pi/2))*(1-.22*fu**4)
if H.ROT: shell('Platte_gross','shell_r',.10,.80,-1.30,1.25,.024,big); shell('Platte_klein','wing_r',.46,.93,-.35,1.55,.013,small)
np.save(H.art/'inner.npy',inner)
for o in rig.children:
    if o.type=='MESH' and not any(m.type=='ARMATURE' for m in o.modifiers): o.modifiers.new('Skin','ARMATURE').object=rig
bpy.ops.wm.save_as_mainfile(filepath=str(H.art/'Zwischen.blend'))
