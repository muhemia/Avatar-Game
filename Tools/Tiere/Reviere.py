"""Dead perch tree, rubbing trunk and wallow for the hunting grounds, own work.
blender -b --factory-startup -P Tools/Tiere/Reviere.py [-- bilder=<folder>] -> Art/Tiere/*.fbx
Perch: at scale 1 the resting branch lies at PERCH, 1000 cm above the root."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Kern import *
out=ROOT/'Art/Tiere'; out.mkdir(exist_ok=True); shots=next((a[7:] for a in sys.argv if a.startswith('bilder=')),None); clear(); made=[]
def drop_loose(me):
    """thin tips break into crumbs in the grid, keep the largest piece only"""
    import bmesh
    b=bmesh.new(); b.from_mesh(me); seen=set(); best=[]
    for v in b.verts:
        if v in seen: continue
        part=[]; todo=[v]; seen.add(v)
        while todo:
            q=todo.pop(); part.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen: seen.add(w); todo.append(w)
        if len(part)>len(best): best=part
    keep=set(best); bmesh.ops.delete(b,geom=[v for v in b.verts if v not in keep],context='VERTS'); b.to_mesh(me); b.free()
def wood(name,limbs,lo,hi,h,tris,rough=5.,moss=.55,unit=230.):
    F=Field(lo,hi,h)
    for i,(pts,k) in enumerate(limbs): P=curve(np.array(pts)[:,:3],22); r=np.interp(np.linspace(0,1,22),np.linspace(0,1,len(pts)),np.array(pts)[:,3]); F.limb([(*p,q) for p,q in zip(P,r)],k)
    X,Y,Z=np.meshgrid(*F.ax,indexing='ij'); near=np.abs(F.D)<rough*3; P=np.stack([X[near],Y[near],Z[near]],-1); a=np.arctan2(P[:,1],P[:,0]); ridge=lattice(np.stack([np.cos(a)*5,np.sin(a)*5,P[:,2]*.012],-1),3); F.D[near]+=((ridge-.5)*rough*2+(lattice(P*.05,5)-.5)*rough).astype(np.float32)
    g=vdb.FloatGrid(10.); g.copyFromArray(F.D); V,_,Q=g.convertToPolygons(isovalue=0.,adaptivity=0.); V=V*F.h+F.lo; f=Q[:,::-1]; t=V[f]; f=f[:,::-1] if (np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t[:,0]-V.mean(0))).sum()<0 else f
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],f.tolist()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); drop_loose(me); modify(o,'DECIMATE',ratio=min(1,tris/(2*len(f)))); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(material('Holz',(.3,.22,.16)))
    P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.empty(len(P)*3,np.float32); me.vertex_normals.foreach_get('vector',N); N=N.reshape(-1,3)
    # bark runs along the nearest limb, the angle around it gives the other direction
    U=np.zeros((len(P),2)); best=np.full(len(P),1e9)
    for pts,k in limbs:
        C=curve(np.array(pts)[:,:3],40); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; T=nz(np.gradient(C,axis=0)); r=np.interp(np.linspace(0,1,40),np.linspace(0,1,len(pts)),np.array(pts)[:,3]); d=np.linalg.norm(P[:,None]-C[None],axis=2)-r; j=d.argmin(1); m=d.min(1)<best; best[m]=d.min(1)[m]; e=nz(np.cross(T[j],[.3,1.,.1])); b=np.cross(T[j],e); q=P-C[j]; an=np.arctan2((q*b).sum(1),(q*e).sum(1)); turns=max(1,round(2*np.pi*np.mean(r)/unit)); U[m]=np.stack([an/(2*np.pi)*turns+.5*turns,(L[j]+(q*T[j]).sum(1))/unit],1)[m]; me['t']=turns
    vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); lu=U[vi]; ls=np.array([p.loop_start for p in me.polygons]); lt=np.array([p.loop_total for p in me.polygons]); top=np.maximum.reduceat(lu[:,0],ls); lu[:,0]+=(np.repeat(top,lt)-lu[:,0]>.5*max(1,me['t'])*.999)*me['t']; me.uv_layers.new(name='UV').data.foreach_set('uv',lu.astype(np.float32).ravel())
    c=np.stack([np.clip(moss*ss(.25,.85,N[:,2])+.45*ss(160,0,P[:,2]),0,1),.55+.45*np.clip(.6+.4*N[:,2],0,1),lattice(P*.012,8),np.ones(len(P))],1); me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',c[vi].astype(np.float32).ravel()); made.append(o); return o
wood('Sitzbaum',[
 ([(0,0,-60,92),(6,4,120,66),(-8,10,420,52),(10,-6,760,41),(26,8,1040,30),(44,20,1290,17),(70,28,1420,5)],14),
 ([(4,0,930,30),(70,-6,962,23),(160,-14,972,17),(290,-6,983,14.5),(370,8,1004,9),(430,30,1052,3)],16),
 ([(8,0,1100,22),(-60,40,1170,14),(-130,60,1270,8),(-170,66,1360,3)],12),([(0,0,640,30),(-50,-60,700,17),(-90,-130,800,9),(-100,-170,890,3)],12),([(210,-10,976,9),(240,-60,1010,5),(262,-100,1070,2)],7),
 ([(0,0,40,66),(120,50,-10,30),(230,90,-50,14)],26),([(0,0,40,66),(-90,100,-5,32),(-170,190,-50,12)],26),([(0,0,40,66),(-60,-130,-10,30),(-90,-240,-50,12)],26)],(-280,-280,-70),(470,280,1460),5.,30000,5.)
P=np.array([v.co for v in made[0].data.vertices]); q=np.hypot(P[:,0]-285,P[:,1]+6)<11; (out/'Sitz.json').write_text('[285, 6, %.1f]'%P[q,2].max()); print('INFO Sitz',P[q,2].max())
wood('Reibestamm',[([(0,0,-60,118),(4,2,90,98),(-6,8,260,92),(8,-4,430,84),(18,6,540,52)],16),([(20,30,380,40),(50,60,520,26),(60,70,610,6)],18),([(0,0,30,100),(150,60,-10,40),(290,100,-60,14)],34),([(0,0,30,100),(-120,130,-5,42),(-220,250,-60,14)],34),([(0,0,30,100),(-80,-170,-10,40),(-120,-310,-60,14)],34)],(-330,-370,-70),(360,310,640),4.6,20000,7.,.7)
# wallow: dark wet bowl with a churned rim. R wetness
n,m=26,72; r=np.linspace(0,1,n); a=np.linspace(0,2*np.pi,m,endpoint=False); R,Al=np.meshgrid(r,a,indexing='ij'); wob=1+.16*np.sin(2*Al+.6)+.09*np.sin(5*Al); X=R*np.cos(Al)*330*wob; Y=R*np.sin(Al)*250*wob; k=lattice(np.stack([X.ravel()*.03,Y.ravel()*.03,0*X.ravel()],-1),2).reshape(X.shape); rim=np.exp(-((R-.72)/.13)**2); Z=3+rim*(13+16*k)+9*ss(.5,.8,R)*(k-.4)-26*ss(.82,1.,R); V=np.stack([X,Y,Z],-1).reshape(-1,3); f=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n-1) for j in range(m)]
me=bpy.data.meshes.new('Suhle'); me.from_pydata(V.tolist(),[],f); o=bpy.data.objects.new('Suhle',me); bpy.context.scene.collection.objects.link(o); me.materials.append(material('Schlamm',(.1,.07,.05))); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); me.uv_layers.new(name='UV').data.foreach_set('uv',(V[vi,:2]/180).astype(np.float32).ravel()); w=ss(.62,.45,R).ravel(); me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',np.stack([w,0*w+1,k.ravel(),0*w+1],1)[vi].astype(np.float32).ravel()); made.append(o)
for o in made:
    active(o); print('INFO',o.name,sum(len(p.vertices)-2 for p in o.data.polygons)); bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',colors_type='LINEAR')
if shots:
    made[1].location=(700,0,0); made[2].location=(1300,-300,0); views(Path(shots),'Reviere',dict(Alle=((500,-2600,900),(560,0,560),40)))
