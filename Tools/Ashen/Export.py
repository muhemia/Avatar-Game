"""Export a static bind pose from a background session. Does not resave the master."""
import bpy as b,json,sys
from pathlib import Path
from mathutils import Matrix
assert b.app.background
out=Path(__file__).resolve().parents[2]/'Art/Ashen'
assert Path(b.data.filepath).resolve()==(out/'Ashen.blend').resolve()
rig=b.data.objects['Ashen'];arm=rig.data;body=b.data.objects['01 | Ashen']
sc=b.context.scene;sc.frame_set(1)
rig.animation_data_clear();arm.pose_position='REST'
b.ops.object.select_all(action='DESELECT')
data=json.loads((out/'Slots.json').read_text(encoding='utf8'))
for key,(name,c,r,m,path) in data.items():
 mat=b.data.materials[name]
 data[key][1]=list(mat.diffuse_color)[:3]
 mat.name=key
(out/'Slots.json').write_text(json.dumps(data,indent=2))
for item in rig.children:
 item.select_set(True)
 for mod in list(item.modifiers):
  if mod.type=='ARMATURE' or (mod.type=='SUBSURF' and not item.name.startswith(('01','02','Wams','Schulter','Schal','Blattschoss'))):item.modifiers.remove(mod)
b.context.view_layer.objects.active=body
# Resolve subdivision and shell modifiers for each facial key before joining the character.
# Preserve vertex correspondence across the join via two temporary point attributes.
shapes=('Blink','Focus')
face={}
for item in rig.children:
 if not item.data.shape_keys:continue
 face[item.name]={}
 for name in shapes:
  key=item.data.shape_keys.key_blocks[name]
  key.value=1.
  b.context.view_layer.update()
  deps=b.context.evaluated_depsgraph_get()
  face[item.name][name]=[v.co.copy() for v in item.evaluated_get(deps).data.vertices]
  key.value=0.
 b.context.view_layer.update()
b.ops.object.convert(target='MESH')
for obj,values in face.items():
 mesh=b.data.objects[obj].data
 for name,points in values.items():
  assert len(points)==len(mesh.vertices)
  attr=mesh.attributes.new('key_'+name,'FLOAT_VECTOR','POINT')
  for v in mesh.vertices:attr.data[v.index].vector=points[v.index]-v.co
b.ops.object.join()
assert len(body.vertex_groups)>=70
body.modifiers.new('Skin','ARMATURE').object=rig
rig.name='Armature';rig.select_set(True)
sc.unit_settings.scale_length=.01
cm=Matrix.Scale(100,4)
body.data.transform(cm);arm.transform(cm);b.context.view_layer.update()
body.shape_key_add(name='Basis')
for name in shapes:
 key=body.shape_key_add(name=name,from_mix=False)
 attr=body.data.attributes['key_'+name]
 for v in body.data.vertices:key.data[v.index].co+=attr.data[v.index].vector*100
 body.data.attributes.remove(attr)
 key.value=0.
 delta=max((a.co-v.co).length for a,v in zip(key.data,body.data.vertices))
 print('FACE',name,delta)
 assert delta < (1.45 if name=='Blink' else .6)
print('EXPORT',len(body.data.vertices),len(body.data.polygons),len(body.vertex_groups),[m.name for m in body.data.materials])
b.ops.export_scene.fbx(filepath=str(out/'SK_Ashen.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB')
