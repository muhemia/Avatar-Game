"""Fit the sculpted MetaHuman head and body to Ashen's unchanged 77-bone rest skeleton.
blender -b --factory-startup Art/Ashen/Ashen.blend -P Tools/AshenNeu/Fit.py   -> Art/AshenNeu/Basis.blend"""
import bpy,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent)); import Held as H
root=H.root; src=H.src
rig=bpy.data.objects['Ashen']
def load(f):
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=str(src/f)); new=set(bpy.data.objects)-old
    return [o for o in new if o.type=='MESH'][0],[o for o in new if o.type=='ARMATURE'][0],new
body,ba,g1=load(H.KOERPER); head,ha,g2=load(H.KOPF)
M={b.name:np.array(ba.matrix_world@b.head_local) for b in ba.data.bones}
if not H.ROT: print('INFO_MH',M['upperarm_l'].round(3),M['thigh_l'].round(3),M['neck_01'].round(3),M['head'].round(3)); H.reshape(rig,M['upperarm_l'][0]*1.13,M['thigh_l'][0]*1.13)
A={b.name:np.array(b.head_local) for b in rig.data.bones}; tail={b.name:np.array(b.tail_local) for b in rig.data.bones}
def ancestors(arm):
    out={}
    for b in arm.data.bones:
        p=b
        while p and p.name.split('.')[0] not in A: p=p.parent
        out[b.name]=p.name if p else 'pelvis'
        n=b.name
        if n in('spine_04','spine_05'): out[n]='spine_03'
        if n=='neck_02': out[n]='neck_01'
    return out
def norm(v): return v/np.linalg.norm(v)
def frame(a,b): # orthonormal columns from main axis a and hint b
    x=norm(a); z=norm(np.cross(x,b)); return np.stack([x,np.cross(z,x),z],1)
s_all=1.09
T={}
def seg(name,mh,mt,ah,at,mhint,ahint,wide):
    F=frame(mt-mh,mhint); G=frame(at-ah,ahint); L=np.linalg.norm(at-ah)/np.linalg.norm(mt-mh)
    T[name]=(G@np.diag([L,wide,wide])@F.T,mh,ah)
for s in('_l','_r'):
    up=np.array([0,0,1.])
    seg('clavicle'+s,M['clavicle'+s],M['upperarm'+s],A['clavicle'+s],A['upperarm'+s],up,up,1.12)
    be=lambda J:np.cross(J['lowerarm'+s]-J['upperarm'+s],J['hand'+s]-J['lowerarm'+s])
    seg('upperarm'+s,M['upperarm'+s],M['lowerarm'+s],A['upperarm'+s],A['lowerarm'+s],be(M),be(A),1.12)
    seg('lowerarm'+s,M['lowerarm'+s],M['hand'+s],A['lowerarm'+s],A['hand'+s],be(M),be(A),1.12)
    ac=lambda J:J['index_01'+s]-J['pinky_01'+s]
    seg('hand'+s,M['hand'+s],M['middle_01'+s],A['hand'+s],A['middle_01'+s],ac(M),ac(A),1.12)
    for d in('index','middle','ring','pinky','thumb'):
        for j in(1,2,3):
            n='%s_0%d%s'%(d,j,s); 
            if j<3: m2,a2=M['%s_0%d%s'%(d,j+1,s)],A['%s_0%d%s'%(d,j+1,s)]
            else:
                p='%s_02%s'%(d,s); m2=M[n]+(M[n]-M[p])*.9; a2=tail[n]
            seg(n,M[n],m2,A[n],a2,ac(M),ac(A),1.1)
            if j==3: # keep a natural fingertip length
                R,mh,ah=T[n]; F=frame(m2-M[n],ac(M)); G=frame(a2-A[n],ac(A)); T[n]=(G@np.diag([1.12,1.1,1.1])@F.T,mh,ah)
    fw=np.array([0,-1.,0])
    seg('thigh'+s,M['thigh'+s],M['calf'+s],A['thigh'+s],A['calf'+s],fw,fw,1.1)
    seg('calf'+s,M['calf'+s],M['foot'+s],A['calf'+s],A['foot'+s],fw,fw,1.1)
    seg('foot'+s,M['foot'+s],M['ball'+s],A['foot'+s],A['ball'+s],up,up,1.12)
    seg('ball'+s,M['ball'+s],M['ball'+s]+norm(M['ball'+s]-M['foot'+s])*np.array([1,1,0]),A['ball'+s],A['ball'+s]+np.array([0,-1.,0]),up,up,1.12)
# head: match the eye centres so the drawn arrow keeps its distance to the face
idx={m.name:i for i,m in enumerate(head.data.materials)}
def ids(prefix): return [i for n,i in idx.items() if n.startswith(prefix) and 'LOD' not in n]
co=np.array([head.matrix_world@v.co for v in head.data.vertices])
vs=sorted({v for p in head.data.polygons if p.material_index in ids('eyeLeft') for v in p.vertices}); q=co[vs]; eL=(q.min(0)+q.max(0))/2
eye=np.array([.0367,-.1629,1.9703]); sh=eye[0]/abs(eL[0]); print('EYE',eL,'scale',sh)
eL[0]=0; eye[0]=0
Th=(np.eye(3)*sh,eL,eye)
# torso: one smooth function, heights through hip, shoulder and neck joints
zk=[0,M['thigh_l'][2],M['upperarm_l'][2],M['neck_01'][2],3]; za=[0,A['thigh_l'][2],A['upperarm_l'][2],A['neck_01'][2]]
za.append(za[3]+(3-zk[3])*1.09)
def torso(p):
    z=np.interp(p[:,2],zk,za); y=p[:,1]*s_all
    oy=np.interp(z,[A['thigh_l'][2],A['upperarm_l'][2],A['neck_01'][2]],[A['thigh_l'][1]-M['thigh_l'][1]*s_all,A['upperarm_l'][1]-M['upperarm_l'][1]*s_all,A['neck_01'][1]-M['neck_01'][1]*s_all])
    return np.stack([p[:,0]*1.12,y+oy,z],1)
def neck(p): # torso at the collar, head transform at the skull
    a=torso(p); R,m,b=Th; h=(p-m)@R.T+b; t=np.clip((p[:,2]-M['neck_01'][2])/(M['head'][2]-M['neck_01'][2]),0,1); t=(t*t*(3-2*t))[:,None]
    return a*(1-t)+h*t
spine=[('pelvis',1.10),('spine_01',1.235),('spine_02',1.35),('spine_03',1.47)]
def fit(o,arm):
    anc=ancestors(arm); P=np.array([o.matrix_world@v.co for v in o.data.vertices]); names=[anc.get(g.name,'pelvis') for g in o.vertex_groups]
    W={}
    for v in o.data.vertices:
        for g in v.groups:
            if g.weight>1e-4: W.setdefault(names[g.group],np.zeros(len(P)))[v.index]+=g.weight
    tot=sum(W.values()); tot[tot==0]=1
    for k in W: W[k]/=tot
    N=np.zeros_like(P)
    for k,w in W.items():
        i=np.nonzero(w)[0]; p=P[i]
        if k in T: R,m,b=T[k]; r=(p-m)@R.T+b
        elif k=='head': R,m,b=Th; r=(p-m)@R.T+b
        elif k=='neck_01': r=neck(p)
        else: r=torso(p)
        N[i]+=r*w[i,None]
    # spread the trunk weight over Ashen's own vertebra heights
    tr=np.zeros(len(P))
    for k in('pelvis','spine_01','spine_02','spine_03'): tr+=W.pop(k,0)
    hs=[h for _,h in spine]
    for i,(k,h) in enumerate(spine):
        e=np.zeros(4); e[i]=1; W[k]=tr*np.interp(N[:,2],hs,e)
    o.vertex_groups.clear(); o.parent=None; o.matrix_world=Matrix.Identity(4)
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.data.vertices.foreach_set('co',N.astype(np.float32).ravel())
    for k,w in W.items():
        g=o.vertex_groups.new(name=k)
        for i in np.nonzero(w>.002)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    if o.data.has_custom_normals: 
        bpy.context.view_layer.objects.active=o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update()
import bmesh
def keep(o,prefixes):
    ok=[i for p in prefixes for i in ids(p)]; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index not in ok],context='FACES'); b.to_mesh(o.data); b.free()
keep(head,['head_shader','teeth','saliva','eyeLeft','eyeRight','eyeshell','eyelashes_shader','eyeEdge','cartilage'])
fit(body,ba); fit(head,ha)
if H.VIOLETT: # finer face: narrow jaw and nose, fuller lips, slim neck
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    P=np.array([v.co for v in head.data.vertices]); x,y,z=P.T; X=np.abs(x); X0=X.copy()
    jaw=ss(1.955,1.875,z)*ss(1.775,1.835,z)*(y<.02); f=1-.135*jaw; nose=np.exp(-((z-1.922)/.017)**2)*ss(.034,.020,X)*ss(-.150,-.168,y); f*=1-.17*nose
    neck=ss(1.85,1.80,z)*ss(1.725,1.765,z); f*=1-.09*neck; P[:,0]=x*f; P[:,1]+=.0045*nose+(-.030-y)*.07*neck
    lip=np.exp(-((z-1.8835)/.0105)**2)*ss(.027,.010,X)*(y<-.15); P[:,1]-=.0042*lip; P[:,2]+=(z-1.8835)*.22*lip+.0055*np.exp(-((z-1.835)/.02)**2)*(y<-.10)*ss(.05,.02,X)
    cheek=np.exp(-((z-1.933)/.016)**2-((X-.062)/.018)**2)*(y<-.08); P[:,0]+=np.sign(x)*.0035*cheek; P[:,1]-=.0035*cheek
    head.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); head.data.update()
body.name='Koerper'; head.name='Kopf'
for o in(g1|g2)-{body,head}: bpy.data.objects.remove(o)
for o in(body,head):
    o.parent=rig; o.modifiers.new('Skin','ARMATURE').object=rig
    P=np.array([v.co for v in o.data.vertices]); print('FIT',o.name,len(P),P.min(0).round(3),P.max(0).round(3),[g.name for g in o.vertex_groups][:80])
sl=[m.name for m in head.data.materials]; print('SLOTS',sl)
bpy.ops.wm.save_as_mainfile(filepath=str(H.art/'Basis.blend'))
