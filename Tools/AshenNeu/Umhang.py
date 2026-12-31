"""Short hunter's cape of the yellow Ashen: a cut piece of cloth dropped onto neck and shoulders with Blender's cloth solver, long at the back."""
import numpy as np
def bau(g):
    bpy,ss,mesh,grid,finish,weigh,skinw,get,put,sc,smooth=[g[k] for k in('bpy','ss','mesh','grid','finish','weigh','skinw','get','put','sc','smooth')]
    nu,nv=132,50; V=[];uv=[]; r0=.098
    for i in range(nu):
        a=2*np.pi*i/nu; bk=.5-.5*np.cos(a); side=abs(np.sin(a)); R=.35+.10*side**2*(1-ss(.5,.7,bk))+.82*ss(.62,.93,bk)
        R+=.035*abs(np.sin(a*8+1.3*np.sin(3*a)))*(1+ss(.6,.9,bk))
        for j in range(nv):
            t=j/(nv-1); r=r0+(R-r0)*t; V.append((np.sin(a)*r,-np.cos(a)*r-.020,1.805-.10*max(0,r-.10)*(bk<.7)+.010*np.sin(11*a)*min(1,t*4))); uv.append((i/nu*4,r*2.6))
    o=mesh('Tuch_Umhang',V,grid(nu,nv,True),'N_Tuch',uv); pin=o.vertex_groups.new(name='pin'); pin.add([i*nv+j for i in range(nu) for j in range(2)],1.,'REPLACE')
    # one light stand-in for body and vest is enough to fall on
    from mathutils import Matrix
    Vb=[];Fb=[]
    for n in('Koerper','Kopf','Weste'):
        q=bpy.data.objects[n]; n0=len(Vb); Vb+=[tuple(v.co) for v in q.data.vertices]; Fb+=[tuple(n0+i for i in f.vertices) for f in q.data.polygons if min(q.data.vertices[i].co.z for i in f.vertices)>.85 and max(q.data.vertices[i].co.z for i in f.vertices)<1.86]
    me=bpy.data.meshes.new('puppe'); me.from_pydata(Vb,[],Fb); doll=bpy.data.objects.new('puppe',me); sc.collection.objects.link(doll); bpy.context.view_layer.objects.active=doll; m=doll.modifiers.new('d','DECIMATE'); m.ratio=.09; bpy.ops.object.modifier_apply(modifier='d')
    doll.modifiers.new('stoss','COLLISION'); doll.collision.thickness_outer=.022; doll.collision.cloth_friction=9
    c=o.modifiers.new('stoff','CLOTH'); s=c.settings; s.quality=6; s.mass=.35; s.air_damping=2.2; s.tension_stiffness=22; s.compression_stiffness=22; s.shear_stiffness=8; s.bending_stiffness=.35; s.vertex_group_mass=''; s.time_scale=1.
    c.collision_settings.collision_quality=2; c.collision_settings.distance_min=.006; c.collision_settings.use_self_collision=False; c.point_cache.frame_start=1; c.point_cache.frame_end=70
    for f in range(1,71): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q=np.empty(len(V)*3,np.float32); e.data.vertices.foreach_get('co',Q); Q=Q.reshape(-1,3).astype(float)
    o.modifiers.remove(c); sc.frame_set(1); bpy.data.objects.remove(doll); o.vertex_groups.clear(); put(o,Q); 
    from mathutils import Vector
    full=g['tree']([bpy.data.objects[n] for n in('Koerper','Kopf','Weste')]+[q for q in bpy.data.objects if q.name.startswith('Riemen_')],1.80)
    for _ in range(3):
        for i,p in enumerate(Q): # nothing of the body may look through the cloth
            if abs(p[0])<.20 and p[2]<1.74:
                s_=1 if p[1]>-.02 else -1; h=full.ray_cast(Vector((p[0],s_*.6,p[2])),Vector((0,-s_,0)))[0]
                gap=.016+(.026*ss(1.62,1.34,p[2]) if s_>0 else 0)
                if h is not None and (h.y+s_*gap-p[1])*s_>0: Q[i,1]=h.y+s_*gap
            if abs(p[0])>.07 or p[1]>.03:
                h=full.ray_cast(Vector((p[0],p[1],1.86)),Vector((0,0,-1)))[0]
                if h is not None and p[2]<h.z+.012 and h.z-p[2]<.09: Q[i,2]=h.z+.012
        put(o,Q); smooth(o,2,.4); Q=get(o)
    print('INFO_UMHANG',Q.min(0).round(3),Q.max(0).round(3))
    m=o.modifiers.new('f','SUBSURF'); m.levels=1; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='f'); smooth(o,2); finish(o,th=.005)
    def w(P):
        W=skinw(P); z=np.zeros(len(P)); h=W.pop('head',z); n=W.pop('neck_01',z); W['spine_03']=W.get('spine_03',z)+h+n*.8; W['neck_01']=n*.2
        for s in 'lr':
            for b in('lowerarm_','hand_'): W['upperarm_'+s]=W.get('upperarm_'+s,z)+W.pop(b+s,z)
            u_=W.get('upperarm_'+s,z); W['clavicle_'+s]=W.get('clavicle_'+s,z)+u_*.45; W['upperarm_'+s]=u_*.55
        low=ss(1.66,1.44,P[:,2])*ss(.05,.13,P[:,1])
        for b in list(W): W[b]=W[b]*(1-.68*low)
        W['scarf']=.68*low; return W
    weigh(o,w); return o
