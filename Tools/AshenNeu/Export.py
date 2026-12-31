"""Join the finished parts, add Blink and Focus, export FBX in centimetres. Fertig.blend stays untouched."""
import bpy,bmesh,json,numpy as np
from pathlib import Path
from mathutils import Matrix
import sys; sys.path.insert(0,str(Path(__file__).resolve().parent)); import Held as H
root=H.root; out=H.art; rig=bpy.data.objects['Ashen']; sc=bpy.context.scene
rig.animation_data_clear(); rig.data.pose_position='REST'
D=bpy.data.objects; parts=[o for o in rig.children if o.type=='MESH']; old=json.loads((root/'Art/Ashen/Slots.json').read_text(encoding='utf8')); key={v[0]:k for k,v in old.items()}
for m in bpy.data.materials:
    if m.name in key: m.name=key[m.name]
for o in parts:
    bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers): o.modifiers.remove(m)
    if o.data.uv_layers: o.data.uv_layers.active=o.data.uv_layers[0]; o.data.uv_layers[0].name='UV'
    else: o.data.uv_layers.new(name='UV')
    for l in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(l)
    a=o.data.attributes.new('haar','FLOAT','POINT'); a.data.foreach_set('value',np.full(len(o.data.vertices),float(o.name=='Haar'),np.float32))
hair=D['Haar']; hn=np.empty(len(hair.data.loops)*3,np.float32); hair.data.corner_normals.foreach_get('vector',hn); hn=hn.reshape(-1,3)
a=hair.data.attributes.new('hn','FLOAT_VECTOR','CORNER'); a.data.foreach_set('vector',hn.ravel()); 
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; body=D['Koerper']; bpy.context.view_layer.objects.active=body; bpy.ops.object.join(); me=body.data
# weld the neck seam so skin shading runs across it
nm=[m.name for m in me.materials]; b=bmesh.new(); b.from_mesh(me); sk={nm.index('N_Koerper'),nm.index('N_Kopf')}; ring=[v for v in b.verts if any(e.is_boundary for e in v.link_edges) and all(f.material_index in sk for f in v.link_faces)]; n0=len(b.verts); bmesh.ops.remove_doubles(b,verts=ring,dist=.0008); print('INFO_NAHT',n0-len(b.verts)); b.to_mesh(me); b.free()
P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float)
face=np.zeros(len(P),bool); lash=face.copy(); hr=np.empty(len(P),np.float32); me.attributes['haar'].data.foreach_get('value',hr)
for f in me.polygons:
    if nm[f.material_index]=='N_Kopf': face[list(f.vertices)]=1
    if nm[f.material_index]=='N_Wimper': lash[list(f.vertices)]=1
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
blink=np.zeros_like(P); focus=np.zeros_like(P)
for s in(1,-1):
    E=np.array([s*.0354,-.1628,1.9703]); r=P-E; dx=np.abs(r[:,0]); rad=np.hypot(r[:,1],r[:,2]); el=np.arctan2(r[:,2],-r[:,1]); near=(face|lash)&(np.linalg.norm(r,axis=1)<.036)&(r[:,1]<.004)
    up=near&(el>-9); lidm=np.sort(el[near&face&(dx<.0045)&(rad<.0190)&(np.abs(el)<.75)]); gp=np.diff(lidm); q=int(np.argmax(gp)); bot,top=lidm[q],lidm[q+1]; print('INFO_LID',s,round(float(top),3),round(float(bot),3))
    close=(top-bot-.03)*np.sqrt(np.clip(1-(dx/.0185)**2,0,1)); up=near&(el>(top+bot)/2); w=np.where(lash,1.,ss(1.15,top+.02,el))*up*ss(.030,.020,rad); an=el-close*w; R=np.maximum(rad,.0168+.0006*lash); N=np.stack([P[:,0],E[1]-R*np.cos(an),E[2]+R*np.sin(an)],1); blink+=np.where((w>0)[:,None],N-P,0)
    g=np.exp(-((np.abs(P[:,0])-.020)/.017)**2-((P[:,2]-1.988)/.012)**2)*(P[:,0]*s>=0)*(P[:,1]<-.12); br=(face|((hr>.5)&(P[:,1]<-.15)&(P[:,2]<2.004))); focus+=(g*br)[:,None]*np.array([-s*.0014,0,-.0040]); focus+=.22*np.where((w>0)[:,None],N-P,0)
me.shape_key_add if False else None
body.shape_key_add(name='Basis')
for n,d in(('Blink',blink),('Focus',focus)):
    k=body.shape_key_add(name=n,from_mix=False); k.data.foreach_set('co',(P+d).astype(np.float32).ravel()); print('INFO_FORM',n,round(float(np.linalg.norm(d,axis=1).max()*100),2),'cm')
body.modifiers.new('Skin','ARMATURE').object=rig; rig.name='Armature'
if len(sc.view_layers): pass
sc.unit_settings.scale_length=.01; cm=Matrix.Scale(100,4); me.transform(cm,shape_keys=True); rig.data.transform(cm); bpy.context.view_layer.update()
# own normals for the hair cards, regular vertex normals elsewhere
vn=np.empty(len(me.vertices)*3,np.float32); me.vertex_normals.foreach_get('vector',vn); vn=vn.reshape(-1,3); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); cn=vn[vi]; h=np.empty(len(me.loops)*3,np.float32); me.attributes['hn'].data.foreach_get('vector',h); h=h.reshape(-1,3); q=hr[vi]>.5; cn[q]=h[q]
me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set([tuple(v) for v in cn])
for a in list(me.attributes):
    if a.name in('haar','hn','gold','nah','scalp','lid','ear','lip','rand','ader','neu'): me.attributes.remove(a)
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=body
print('INFO_EXPORT',len(me.vertices),sum(len(p.vertices)-2 for p in me.polygons),[m.name for m in me.materials],len(body.vertex_groups),len(rig.data.bones),[l.name for l in me.uv_layers],[c.name for c in me.color_attributes])
bpy.ops.export_scene.fbx(filepath=str(out/(H.FBX+'.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=False,mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB')
