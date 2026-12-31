"""Paint and bake all maps. blender -b --factory-startup Modell.blend -P Paint.py -- [size]  -> Textures/*.png, Fertig.blend"""
import bpy,sys,numpy as np,math
from pathlib import Path
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent)); import Held as H
root=H.root; tex=H.art/'Textures'; tex.mkdir(exist_ok=True)
SZ=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 2048
sc=bpy.context.scene; rig=bpy.data.objects['Ashen']; body=bpy.data.objects['Koerper']; head=bpy.data.objects['Kopf']; rng=np.random.default_rng(5)
def get(o): P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); return P.reshape(-1,3).astype(float)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def attr(o,n,v): a=o.data.attributes.new(n,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def bvh(objs):
    V=[];F=[]
    for o in objs: n=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
T=bvh([body,head]); J={b.name:np.array(b.head_local) for b in rig.data.bones}
_l=body.data.uv_layers[0].data; _a=np.empty(len(_l)*2,np.float32); _l.foreach_get('uv',_a); _a[::2]-=np.floor(_a[::2].min()); _l.foreach_set('uv',_a)
# --- gold lines: polylines on the skin surface, stored as a distance field ----
lines=[]
def ray(o,d): h,_,_,_=T.ray_cast(Vector(o),Vector(d)); return None if h is None else np.array(h)
def face(pts,n=60):
    pts=np.array(pts,float); t=np.linspace(0,1,len(pts)); q=np.linspace(0,1,n); L=[]
    for a in q:
        x,z=np.interp(a,t,pts[:,0]),np.interp(a,t,pts[:,1]); x+=.0011*math.sin(a*9+pts[0,0]*300); h=ray((x,-.6,z),(0,1,0)); 
        if h is not None: L.append(h)
    lines.append(np.array(L))
for s in(1,-1):
    face([(s*.010,1.997),(s*.014,2.016),(s*.008,2.040)]); face([(s*.030,2.001),(s*.036,2.020),(s*.046,2.038)]); face([(s*.044,1.948),(s*.054,1.928),(s*.057,1.902),(s*.050,1.878)]); face([(s*.030,1.80),(s*.045,1.76)])
def limb(a,b,turn,ph,t0,t1,wob,n=170):
    A,B=J[a],J[b]; ax=B-A; X=np.cross(ax,[0,1,0]); X/=np.linalg.norm(X); Y=np.cross(ax,X); Y/=np.linalg.norm(Y); L=[]
    for t in np.linspace(t0,t1,n):
        an=ph+turn*(t-t0)+wob*math.sin(t*7+ph); o=A+ax*t; d=X*math.cos(an)+Y*math.sin(an); h=ray(o,d)
        if h is not None and np.linalg.norm(h-o)<.16: L.append(h)
    lines.append(np.array(L))
weite=[]
if not H.ROT: # broad pointed stripes that wind around the limbs, bordered in gold
    lines.clear()
    def band(fn,w,*a,**k):
        n0=len(lines); fn(*a,**k); L=lines[-1]; t=np.linspace(0,1,len(L)); weite.append(w*np.clip(np.sin(np.pi*t),0,1)**.55*(1+.18*np.sin(7*t+len(lines))))
    for s in(1,-1):
        f=1. if H.GELB else .72
        band(face,.0065*f,[(s*.010,2.000),(s*.017,2.022),(s*.012,2.050)]); band(face,.0060*f,[(s*.034,2.003),(s*.044,2.022),(s*.058,2.036)]); band(face,.0055*f,[(s*.050,1.950),(s*.060,1.930),(s*.060,1.905),(s*.050,1.882)])
        if H.GELB: band(face,.010,[(s*.050,1.835),(s*.052,1.80),(s*.036,1.76)])
        else: band(face,.007,[(s*.070,1.975),(s*.076,1.955),(s*.078,1.935)]); band(face,.008,[(s*.040,1.83),(s*.046,1.80),(s*.040,1.76)])
for s in('_l','_r'):
    k=1 if s=='_l' else -1
    if not H.ROT:
        u=1. if H.GELB else .82
        band(limb,.030*u,'upperarm'+s,'lowerarm'+s,k*3.4,k*.2,.02,.72,.12); band(limb,.024*u,'upperarm'+s,'lowerarm'+s,k*3.2,k*3.0,.30,1.04,.12); band(limb,.017*u,'lowerarm'+s,'hand'+s,k*2.8,k*1.2,.02,.42,.1)
        band(limb,.040*u,'thigh'+s,'calf'+s,k*3.0,k*.5,.10,.80,.12); band(limb,.033*u,'thigh'+s,'calf'+s,k*2.9,k*3.4,.25,1.02,.12); band(limb,.028*u,'calf'+s,'foot'+s,k*3.1,k*.6,.05,.72,.1); band(limb,.022*u,'calf'+s,'foot'+s,k*2.9,k*3.7,-.02,.55,.1)
        continue
    for ph,tu,t0,t1 in((.4,1.7,.02,1.0),(2.4,1.6,.02,1.0),(4.5,1.7,.05,1.0)): limb('upperarm'+s,'lowerarm'+s,k*tu,k*ph,t0,t1,.18)
    for ph,tu in((1.0,1.2),(3.3,1.3)): limb('lowerarm'+s,'hand'+s,k*tu,k*ph,0,.5,.15)
    for ph,tu,t0,t1 in((.6,1.5,.08,1.0),(2.4,1.4,.08,1.0),(4.3,1.6,.10,1.0)): limb('thigh'+s,'calf'+s,k*tu,k*ph,t0,t1,.15)
    for ph,tu in((.9,1.9),(2.9,1.7),(4.9,1.8)): limb('calf'+s,'foot'+s,k*tu,k*ph,.03,.75,.16)
pts=np.concatenate(lines); pts=np.concatenate([np.concatenate([a[:-1]+(a[1:]-a[:-1])*f for f in(0,.25,.5,.75)]) for a in lines if len(a)>2])
from mathutils.kdtree import KDTree
kd=KDTree(len(pts)); [kd.insert(p,i) for i,p in enumerate(pts)]; kd.balance()
tang=np.concatenate([np.tile(np.gradient(a,axis=0)[:-1],(4,1)) for a in lines if len(a)>2])
breit=np.concatenate([np.tile(w[:-1],4) for a,w in zip(lines,weite) if len(a)>2]) if weite else None
hose=np.zeros(len(body.data.vertices))
if H.VIOLETT: # dark legging on the left leg
    P=get(body); hose=(P[:,0]>.004)*ss(1.19,1.15,P[:,2])*(P[:,2]>.02)*(P[:,0]<.40)
attr(body,'hose',hose)
for o in(body,head):
    # signed distance crosses zero between vertices, so lines stay continuous on a coarse mesh
    P=get(o); Nv=np.array([v.normal for v in o.data.vertices]); f=[kd.find(p) for p in P]; ix=np.array([q[1] for q in f]); dist=np.array([q[2] for q in f]); side=np.einsum('ij,ij->i',np.cross(Nv,tang[ix]),P-pts[ix]); sg=np.where(side>=0,1.,-1.)
    if not H.ROT: dist=dist-breit[ix]; sg=1.
    attr(o,'gold',sg*np.minimum(dist,.05)); attr(o,'nah',np.minimum(np.abs(dist),.05))
P=get(head); x=np.abs(P[:,0]); y,z=P[:,1],P[:,2]
hairline=np.where(y<-.09,z-np.interp(x,[0,.012,.03,.048,.064,.078],[2.036,2.043,2.057,2.062,2.040,1.995]),z-np.interp(y,[-.09,-.078,-.062,-.045,-.01,.015,.05],[1.992,1.950,1.955,1.992,1.985,1.93,1.875]))
earish=(x>.092)&(y>-.09); attr(head,'scalp',ss(-.006,.010,hairline)*~earish)
mat=np.zeros(len(P)); 
lipz=np.median([0]); eye=np.array([.0367,-.1629,1.9703]); d=np.sqrt((x-eye[0])**2+((z-eye[2])*1.35)**2+((y-eye[1])*.35)**2)
attr(head,'lid',ss(.034,.014,d)*(y<-.10)); attr(head,'ear',ss(.092,.108,x)*(z>1.86)*(y>-.10))
# lips from the profile: between nose base and chin crease around the mouth line
mid=P[(x<.002)&(y<-.15)&(z<1.93)&(z>1.83)]; mid=mid[mid[:,2].argsort()]; zz=np.linspace(1.84,1.925,80); prof=np.array([mid[np.abs(mid[:,2]-q)<.003][:,1].min() if (np.abs(mid[:,2]-q)<.003).any() else 0 for q in zz])
print('INFO_PROFIL',[(round(float(a),4),round(float(b),4)) for a,b in zip(zz[::4],prof[::4])])
ZM=1.8832
lx=np.clip(x/.0285,0,1); up=.0125*(1-lx**1.8)+.0012*np.exp(-((x-.006)/.004)**2); lo=.0145*(1-lx**1.9); dz=z-(ZM-.0015*lx)
attr(head,'lip',np.where(dz>0,ss(up+.002,up-.0015,dz),ss(lo+.002,lo-.0015,-dz))*(x<.030)*(y<-.13))
def nodes(m):
    m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return nt
class N: # tiny node expression helper
    def __init__(s,nt): s.nt=nt
    def new(s,t,**k): n=s.nt.nodes.new(t); [setattr(n,a,b) for a,b in k.items()]; return n
    def sock(s,n,i,v):
        if hasattr(v,'is_output'): s.nt.links.new(v,n.inputs[i])
        elif isinstance(v,(tuple,list)) and len(v)==3 and n.inputs[i].type=='RGBA': n.inputs[i].default_value=(*v,1)
        else: n.inputs[i].default_value=v
    def m(s,op,a,b=0.,c=0.): n=s.new('ShaderNodeMath',operation=op); s.sock(n,0,a); s.sock(n,1,b); (op in('MULTIPLY_ADD','SMOOTH_MIN')) and s.sock(n,2,c); return n.outputs[0]
    def ramp(s,x,a,b,c=0.,d=1.): n=s.new('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.sock(n,0,x); [s.sock(n,i+1,v) for i,v in enumerate((a,b,c,d))]; return n.outputs[0]
    def mix(s,f,a,b): n=s.new('ShaderNodeMix',data_type='RGBA'); s.sock(n,0,f); s.sock(n,6,a); s.sock(n,7,b); return n.outputs[2]
    def attr(s,k): return s.new('ShaderNodeAttribute',attribute_name=k).outputs['Fac']
    def co(s): return s.new('ShaderNodeTexCoord').outputs['Object']
    def noise(s,sc_,det=4,r=.55,dist=0.,v=None): n=s.new('ShaderNodeTexNoise'); s.sock(n,'Vector',v or s.co()); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=r; n.inputs['Distortion'].default_value=dist; return n.outputs[0]
    def vor(s,sc_,f='F1',v=None): n=s.new('ShaderNodeTexVoronoi',feature=f); s.sock(n,'Vector',v or s.co()); n.inputs['Scale'].default_value=sc_; return n.outputs['Distance']
    def bump(s,h,dist,st=1.,nrm=None): n=s.new('ShaderNodeBump'); n.inputs['Strength'].default_value=st; n.inputs['Distance'].default_value=dist; s.sock(n,'Height',h); nrm and s.sock(n,'Normal',nrm); return n.outputs[0]
    def ao(s,d): n=s.new('ShaderNodeAmbientOcclusion',samples=8); n.inputs['Distance'].default_value=d; return n.outputs['AO']
    def point(s): return s.new('ShaderNodeNewGeometry').outputs['Pointiness']
    def comb(s,a,b,c): n=s.new('ShaderNodeCombineColor'); [s.sock(n,i,v) for i,v in enumerate((a,b,c))]; return n.outputs[0]
OUT={}
def register(m,nt,col,orm,nrm):
    e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); p=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(nrm,p.inputs['Normal']); OUT[m.name]=(nt,e,o,p,col,orm)
def skin(name,ishead):
    m=bpy.data.materials[name]; nt=nodes(m); n=N(nt); big=n.noise(7,5,.6,.4); mid_=n.noise(34,5,.62,.7); fine=n.noise(150,4,.6,.5); cell=n.vor(260); cell2=n.vor(95,'DISTANCE_TO_EDGE')
    c=n.mix(n.ramp(big,.38,.64),H.ton((.105,.0095,.0085)),H.ton((.225,.024,.0145))); c=n.mix(n.m('MULTIPLY',n.ramp(mid_,.48,.68),.72),c,H.ton((.060,.0065,.0072))); c=n.mix(n.m('MULTIPLY',n.ramp(fine,.54,.72),.55),c,H.ton((.34,.050,.024))); c=n.mix(n.m('MULTIPLY',n.ramp(cell2,.05,.0),.22),c,H.ton((.13,.012,.010)))
    pt=n.point(); c=n.mix(n.m('MULTIPLY',n.ramp(pt,.52,.60),.35),c,H.ton((.37,.065,.030))); c=n.mix(n.m('MULTIPLY',n.ramp(pt,.49,.42),.55),c,H.ton((.085,.008,.009))); ao=n.ao(.05); c=n.mix(n.m('MULTIPLY',n.ramp(ao,.85,.30),.6),c,H.ton((.075,.007,.008)))
    rough=n.m('ADD',n.ramp(mid_,.3,.7,.52,.66),n.m('MULTIPLY',fine,.08))
    if ishead:
        c=n.mix(n.m('MULTIPLY',n.attr('lid'),.62),c,H.ton((.085,.010,.011))); c=n.mix(n.m('MULTIPLY',n.attr('ear'),.45),c,H.OHR); c=n.mix(n.m('MULTIPLY',n.attr('lip'),.70),c,(.20,.028,.13) if H.VIOLETT else H.ton((.150,.021,.020))); rough=n.mix(n.attr('lip'),rough,(.36,)*3)
        sn=n.m('MULTIPLY',n.attr('scalp'),n.ramp(n.noise(420,2),.30,.62,.55,1.)); c=n.mix(sn,c,(.012,.008,.008))
    g=n.m('ADD',n.m('ABSOLUTE',n.attr('gold')),n.m('MULTIPLY',n.ramp(n.attr('nah'),.011,.017),.05)); wob=n.m('MULTIPLY',n.noise(60,3),.0020); w=n.m('ADD',g,wob); br=n.ramp(n.noise(18 if ishead else 9,3),.27 if ishead else .16,.42 if ishead else .28); line=n.m('MULTIPLY',n.m('MULTIPLY',n.ramp(w,.0019 if ishead else .0040,.0009 if ishead else .0022),br),.78 if ishead else .92); halo=n.m('MULTIPLY',n.ramp(w,.006,.001),.20)
    if not H.ROT: # inside of a stripe
        inn=n.ramp(n.m('ADD',n.attr('gold'),n.m('MULTIPLY',n.m('ADD',n.noise(26,4),-.5),.004)),.0008,-.0012); c=n.mix(n.m('MULTIPLY',inn,.93),c,n.mix(n.ramp(mid_,.35,.7),H.BAND,tuple(v*2.1 for v in H.BAND)))
    c=n.mix(halo,c,(.60,.155,.040)); c=n.mix(line,c,(.62,.235,.036) if ishead else (.78,.32,.050))
    if H.VIOLETT and not ishead:
        ho=n.ramp(n.attr('hose'),.45,.55); weave=n.new('ShaderNodeTexWave',bands_direction='Z',wave_profile='SIN'); n.sock(weave,'Vector',n.co()); weave.inputs['Scale'].default_value=62; weave.inputs['Distortion'].default_value=2.2; weave.inputs['Detail'].default_value=2; wv=weave.outputs['Fac']; sto=n.mix(n.m('MULTIPLY',wv,.6),(.0105,.0090,.0120),(.030,.026,.034)); sto=n.mix(n.m('MULTIPLY',n.ramp(ao,.85,.3),.6),sto,(.003,.003,.004)); c=n.mix(ho,c,sto); rough=n.mix(ho,rough,(.86,)*3); line=n.mix(ho,line,(0,0,0))
    h=n.m('ADD',n.m('MULTIPLY',n.ramp(cell,.0,.55),.55),n.m('MULTIPLY',fine,.7)); h=n.m('ADD',h,n.m('MULTIPLY',mid_,.35)); h=n.m('ADD',h,n.m('MULTIPLY',n.ramp(cell2,.0,.10),.35)); nr=n.bump(h,.0011 if ishead else .0014,.55); nr=n.bump(line,.0012,.5,nr)
    if ishead: nr=n.bump(n.m('MULTIPLY',n.attr('lip'),n.noise(240,2,.5,0)),.0009,.7,nr)
    register(m,nt,c,n.comb(ao,rough,line),nr)
skin('N_Koerper',False); skin('N_Kopf',True)
def cloth(name,a,b,edge,scale,rough,metal=0.,kind='weave',bumpd=.0012,trim=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); nt=nodes(m); n=N(nt); uv=n.new('ShaderNodeUVMap',uv_map='DiffuseUV').outputs[0]; big=n.noise(11,5,.62,.4); mid_=n.noise(55,5,.62); fine=n.noise(260,3)
    if kind=='weave':
        def wave(d): w=n.new('ShaderNodeTexWave',bands_direction=d,wave_profile='SIN'); n.sock(w,'Vector',uv); w.inputs['Scale'].default_value=scale; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail'].default_value=2; w.inputs['Detail Scale'].default_value=2.; return w.outputs['Fac']
        h=n.m('ADD',n.m('MULTIPLY',n.m('MAXIMUM',wave('X'),wave('Y')),.65),n.m('MULTIPLY',mid_,.8))
    elif kind=='leather': h=n.m('ADD',n.m('MULTIPLY',n.ramp(n.vor(210,'DISTANCE_TO_EDGE'),0,.12),.5),n.m('ADD',n.m('MULTIPLY',mid_,.9),n.m('MULTIPLY',big,.6)))
    elif kind=='bone': h=n.m('ADD',n.m('MULTIPLY',n.ramp(n.noise(38,6,.7,1.6),.40,.60),.8),n.m('ADD',n.m('MULTIPLY',fine,.5),n.m('MULTIPLY',n.ramp(n.vor(30,'DISTANCE_TO_EDGE'),0,.03),.35)))
    else: h=n.m('ADD',mid_,n.m('MULTIPLY',fine,.4))
    c=n.mix(n.ramp(big,.33,.68),a,b); c=n.mix(n.m('MULTIPLY',n.ramp(h,.9 if kind!='bone' else 1.0,.35),.55),c,tuple(v*.35 for v in a)); pt=n.point(); c=n.mix(n.m('MULTIPLY',n.ramp(pt,.52,.60),.75),c,edge); ao=n.ao(.045); c=n.mix(n.m('MULTIPLY',n.ramp(ao,.85,.2),.72),c,tuple(v*.22 for v in a)); mt=metal; r=n.m('ADD',n.m('MULTIPLY',mid_,.22),rough-.11)
    if trim: # painted border from the piece's own UV
        se=n.new('ShaderNodeSeparateXYZ'); n.sock(se,0,uv); ed=n.attr('rand'); f=n.m('MULTIPLY',n.ramp(ed,.0062,.0052),n.ramp(n.noise(40,3),.22,.34)); c=n.mix(f,c,trim); r=n.mix(f,r,(.42,)*3); mt=n.m('MULTIPLY',f,.45); h=n.m('ADD',h,n.m('MULTIPLY',f,1.6))
        v=n.m('MULTIPLY',n.ramp(n.attr('ader'),.0024,.0014),n.ramp(n.noise(23,3),.30,.45)); c=n.mix(v,c,tuple(q*.75 for q in trim)); h=n.m('ADD',h,v)
    register(m,nt,c,n.comb(ao,r,mt),n.bump(h,bumpd,.75))
cloth('N_Weste',(.0125,.0118,.0125),(.030,.028,.028),(.070,.064,.060),84,.82,bumpd=.0009); cloth('N_Schoss',(.0125,.0118,.012),(.029,.027,.027),(.10,.09,.085),11.0,.78,trim=(.50,.235,.050))
H.GELB and cloth('N_Schoss',(.020,.0125,.0085),(.052,.032,.020),(.13,.085,.052),11.0,.80,trim=(.42,.200,.040))
cloth('N_Leder',(.052,.027,.016),(.105,.056,.033),(.215,.135,.085),1,.62,kind='leather',bumpd=.0013); cloth('N_Tuch',(.165,.066,.006),(.270,.115,.010),(.37,.180,.026),46,.88,bumpd=.0009); H.GELB and cloth('N_Tuch',(.050,.0235,.0085),(.115,.056,.020),(.23,.130,.050),30,.90,bumpd=.0014)
cloth('N_Wickel',(.028,.024,.023),(.062,.052,.047),(.135,.110,.092),26,.84,bumpd=.0014)
cloth('N_Platte',(.25,.185,.120),(.43,.340,.235),(.60,.50,.36),1,.56,kind='bone',bumpd=.0016); cloth('N_Metall',(.40,.24,.095),(.60,.41,.19),(.86,.66,.38),1,.38,metal=.85,kind='metal',bumpd=.0005)
def wood():
    m=bpy.data.materials.get('N_Holz') or bpy.data.materials.new('N_Holz'); nt=nodes(m); n=N(nt); pc=n.new('ShaderNodeVertexColor',layer_name='Pigment').outputs[0]; big=n.noise(16,5,.6,.5); mid_=n.noise(90,5,.65,1.5); fine=n.noise(300,3); c=n.mix(n.m('MULTIPLY',n.ramp(mid_,.45,.75),.30),pc,(.018,.010,.008)); g=n.new('ShaderNodeHueSaturation'); g.inputs['Saturation'].default_value=.80; g.inputs['Value'].default_value=.62; n.sock(g,'Color',c); c=g.outputs[0]
    ao=n.ao(.04); c=n.mix(n.m('MULTIPLY',n.ramp(ao,.85,.2),.75),c,(.010,.006,.005)); h=n.m('ADD',mid_,n.m('MULTIPLY',fine,.5)); register(m,nt,c,n.comb(ao,n.m('ADD',n.m('MULTIPLY',big,.25),.40),0.),n.bump(h,.0010,.7))
wood()
for o in rig.children:
    if o.type=='MESH' and o.name.startswith(('Briar','Quiver','Thornbow')): o.data.materials.clear(); o.data.materials.append(bpy.data.materials['N_Holz']); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
# --- clothing atlas ---------------------------------------------------------
for o in list(rig.children):
    if o.type=='MESH' and o.name.startswith(('Laufschuh','Schuhband')): o.data.materials.clear(); o.data.materials.append(bpy.data.materials['N_Leder']); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons)); [o.modifiers.remove(m) for m in list(o.modifiers) if m.type!='ARMATURE']
gear=[o for o in rig.children if o.type=='MESH' and not o.name.startswith(('Koerper','Kopf','Haar','Ohr','SM_Sehne'))]
for o in gear:
    if not o.data.uv_layers: o.data.uv_layers.new(name='DiffuseUV')
    o.data.uv_layers[0].name='DiffuseUV'; [o.data.uv_layers.remove(l) for l in list(o.data.uv_layers)[1:]]
    P=get(o)
    if o.name.startswith(('Laufschuh','Schuhband','Briar','Quiver','Thornbow')): attr(o,'neu',np.ones(len(P)))
    else:
        l=o.data.uv_layers[0].data; U=np.empty(len(l)*2,np.float32); l.foreach_get('uv',U); U=U.reshape(-1,2); vi=np.empty(len(l),int); o.data.loops.foreach_get('vertex_index',vi); half=len(P)//2; solid=o.name.startswith(('Blatt','Tuch','Weste')); per={'Tuch_Kragen':5.,'Tuch_Umhang':4.,'Wickel_Arm':2.,'Wickel_Bein':2.}.get(o.name.rsplit('_',1)[0] if o.name.startswith('Wickel') else o.name,0)
        W=np.ptp(U[:,0])+.2
        for f in o.data.polygons:
            q=slice(f.loop_start,f.loop_start+f.loop_total)
            if per and np.ptp(U[q,0])>per/2: U[q,0]=np.where(U[q,0]<per/2,U[q,0]+per,U[q,0])
            if solid and (vi[q]>=half).all(): U[q,0]+=W+per
        n2=o.data.uv_layers.new(name='Atlas'); n2.data.foreach_set('uv',U.ravel()); attr(o,'neu',np.zeros(len(P)))
    if 'Atlas' not in o.data.uv_layers: o.data.uv_layers.new(name='Atlas')
    if o.name.startswith('Blatt'): # distance to border and mid rib from the grid layout 31x13, both solidify sides
        nu,nv=31,13; n=len(P)//2; ix=np.arange(len(P))%n; g=P[:n].reshape(nu,nv,3) if n==nu*nv else None; rim=np.concatenate([g[:,0],g[:,-1],g[-1:, nv//2]]); f=np.concatenate([(rim[i:i+1]+(rim[i+1:i+2]-rim[i:i+1])*np.linspace(0,1,8)[:,None]) for i in list(range(nu-1))+list(range(nu,2*nu-1))]); attr(o,'rand',np.min(np.linalg.norm(P[:,None]-f[None],axis=2),1)); r=np.concatenate([g[i:i+1,nv//2]+(g[i+1:i+2,nv//2]-g[i:i+1,nv//2])*np.linspace(0,1,6)[:,None] for i in range(4,nu-1)]); attr(o,'ader',np.min(np.linalg.norm(P[:,None]-r[None],axis=2),1))
    else: attr(o,'rand',np.ones(len(P))*.05); attr(o,'ader',np.ones(len(P))*.05)
bpy.ops.object.select_all(action='DESELECT')
for o in gear: o.select_set(True); [o.modifiers.remove(m) for m in list(o.modifiers)]
bpy.context.view_layer.objects.active=bpy.data.objects['Weste']; bpy.ops.object.join(); G=bpy.context.object; G.name='Gewand'; G.modifiers.new('Skin','ARMATURE').object=rig
G.data.uv_layers.active=G.data.uv_layers['Atlas']; at=np.empty(len(G.data.vertices),np.float32); G.data.attributes['neu'].data.foreach_get('value',at)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
sel=np.array([at[list(f.vertices)].min()>.5 for f in G.data.polygons]); G.data.polygons.foreach_set('select',sel); bpy.context.tool_settings.mesh_select_mode=(False,False,True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0015); bpy.ops.object.mode_set(mode='OBJECT')
# --- bake -------------------------------------------------------------------
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences
for t in('OPTIX','CUDA'):
    try: pr.compute_device_type=t; pr.get_devices(); [setattr(d,'use',d.type==t) for d in pr.devices]; sc.cycles.device='GPU'; break
    except TypeError: pass
sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.render.bake.margin=12
def bake(o,tag,uvn):
    o.data.uv_layers.active=o.data.uv_layers[uvn]; o.data.uv_layers[uvn].active_render=True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    dummy=bpy.data.images.new('dummy',8,8)
    for k in('C','ORM','N'):
        im=bpy.data.images.new('%s_%s'%(tag,k),SZ,SZ,alpha=False); im.colorspace_settings.name='sRGB' if k=='C' else 'Non-Color'
        for m in o.data.materials:
            nt=m.node_tree if m and m.use_nodes else None
            if m.name in OUT:
                nt,e,out,p,col,orm=OUT[m.name]; t=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); t.name='ziel'; t.image=im
                if k=='N': nt.links.new(p.outputs[0],out.inputs[0])
                else: nt.links.new(col if k=='C' else orm,e.inputs[0]); nt.links.new(e.outputs[0],out.inputs[0])
            else:
                m.use_nodes=True; nt=m.node_tree; t=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); t.name='ziel'; t.image=dummy
            [setattr(q,'select',False) for q in nt.nodes]; t.select=True; nt.nodes.active=t
        if k=='N': bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT',normal_g='NEG_Y')
        else: bpy.ops.object.bake(type='EMIT')
        im.filepath_raw=str(tex/('T_%s_%s.png'%(tag,k))); im.file_format='PNG'; im.save(); print('INFO_BAKE',tag,k,SZ)
bake(head,'Kopf','DiffuseUV'); bake(body,'Koerper','DiffuseUV'); SZ=min(4096,SZ*2); bake(G,'Gewand','Atlas')
G.data.uv_layers.remove(G.data.uv_layers['DiffuseUV'])
# --- eye and hair maps, painted directly ------------------------------------
def save(n,a,cs='sRGB'):
    h,w,_=a.shape; im=bpy.data.images.new(n,w,h,alpha=True); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; b=np.ones((h,w,4),np.float32); b[...,:a.shape[2]]=a; im.pixels.foreach_set(np.clip(b,0,1).ravel()); im.filepath_raw=str(tex/n); im.file_format='PNG'; im.save()
E=1024; Y,X=np.mgrid[0:E,0:E]/E; r=np.hypot(X-.4775,Y-.5145); a=np.arctan2(Y-.5145,X-.4775); R=.150; q=r/R
fib=sum(np.sin(a*k+rng.uniform(0,6)+q*rng.uniform(-3,3))*w for k,w in((37,.3),(61,.3),(97,.25),(149,.2),(23,.25))); fib=.5+.5*np.tanh(fib*1.3)
iris=np.array([.93,.50,.055])[None,None]*(.42+.70*fib[...,None]); inner=ss(.62,.36,q)[...,None]; iris=iris*(1-inner*.55)+np.array([.99,.78,.22])*inner*.62; iris*=(1-.80*ss(.80,1.0,q))[...,None]; iris*=(1-ss(.37,.31,q))[...,None]
scl=np.array([.80,.71,.62])[None,None]*(1-.42*ss(1.0,2.6,q))[...,None]; vein=ss(.985,1.0,np.sin(a*19+5*np.sin(r*37)+3*np.sin(a*7)))*ss(1.4,2.6,q); scl=scl*(1-.35*vein[...,None])+np.array([.55,.10,.07])*(.35*vein[...,None]); k=ss(.96,1.06,q)[...,None]; tex.mkdir(exist_ok=True); save('T_Auge_C.png',iris*(1-k)+scl*k)
if (tex/'T_Haar_M.png').exists(): bpy.ops.wm.save_as_mainfile(filepath=str(H.art/'Fertig.blend')); print('INFO_FERTIG'); sys.exit(0)
H=1024; hair=np.zeros((H,H,4),np.float32); t=1-np.arange(H)/H; val=np.zeros((H,H)); al=np.zeros((H,H)); nx=np.zeros((H,H)); xs=np.arange(H)+.5
tt=np.arange(H)/(H-1) # 0 tip at image bottom row (v=0), 1 root
for c in range(4):
    cx=(c+.5)*H/4
    for s_ in range(150):
        u=rng.uniform(-1,1); L=rng.uniform(.70,1.02) if abs(u)>.25 else rng.uniform(.88,1.05); conv=rng.uniform(.25,.8); b=rng.uniform(.55,1.); wd=rng.uniform(1.3,3.0); ph=rng.uniform(0,6); amp=rng.uniform(0,3)
        for row in range(H):
            g=1-tt[row]           # 0 root .. 1 tip
            if g>L: continue
            x0=cx+u*H/8*.93*(1-conv*g**1.7)+amp*math.sin(ph+g*5); w=wd*(1-(g/L)**3)+.35; i0=int(max(0,x0-w-1)); i1=int(min(H,x0+w+2)); d=(xs[i0:i1]-x0)/w; cov=np.clip(1.25-np.abs(d),0,1); up_=cov>al[row,i0:i1]*.999
            val[row,i0:i1]=np.where(cov>.3,b*(.72+.28*(1-d*d)),val[row,i0:i1]); nx[row,i0:i1]=np.where(cov>.3,np.clip(d,-1,1)*.55,nx[row,i0:i1]); al[row,i0:i1]=np.maximum(al[row,i0:i1],cov)
save('T_Haar_M.png',np.stack([val,np.repeat(tt[:,None],H,1),np.zeros((H,H)),al],2)); nz=np.sqrt(1-nx**2); save('T_Haar_N.png',np.stack([nx*.5+.5,np.full((H,H),.5),nz*.5+.5,np.ones((H,H))],2))
bpy.ops.wm.save_as_mainfile(filepath=str(H.art/'Fertig.blend')); print('INFO_FERTIG')
