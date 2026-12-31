from pathlib import Path
import bpy as b
root=Path(__file__).resolve().parents[2]
src=root/'Saved/Sourcing'
out=root/'Art/Wayfarer'
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
def load(name):
 f=next(src.rglob(name))
 before=set(b.data.objects)
 b.ops.import_scene.gltf(filepath=str(f))
 return list(set(b.data.objects)-before)
def inspect(obs):
 for o in obs:
  print('OBS',o.name,o.type,tuple(round(x,3) for x in o.dimensions),tuple(round(x,3) for x in o.scale),tuple(round(x,3) for x in o.location),o.parent and o.parent.name)
  if o.type=='MESH':print(len(o.data.vertices),[x.name for x in o.data.materials],list(o.data.shape_keys.key_blocks.keys())[:8] if o.data.shape_keys else '')
  if o.type=='ARMATURE':
   print([(n.name,tuple(round(x,3) for x in (o.matrix_world@n.head_local))) for n in o.data.bones if n.name in ('root','Head','head','pelvis','hand_l','foot_l','spine_03','upperarm_l')])
from mathutils import Vector
def islands(o):
 import bmesh
 bm=bmesh.new()
 bm.from_mesh(o.data)
 def split():
  for v in bm.verts:
   if v.tag:continue
   region=[]
   q=[v]
   while q:
    w=q.pop()
    if w.tag:continue
    w.tag=True
    region.append(w.index)
    q.extend([e.other_vert(w) for e in w.link_edges])
   yield region
 parts=sorted(split(),key=len,reverse=True)
 bm.free()
 return parts
def bounds(o,ids):
 vs=[o.matrix_world@o.data.vertices[i].co for i in ids]
 return [tuple(round(fn(v[n] for v in vs)*100,1) for n in range(3)) for fn in (min,max)]
for name in ['Elf_Male.glb']+['Male_Ranger_'+s+'.gltf' for s in ['Arms_Bracer','Body','Legs','Acc_Pauldron','Head_Hood','Body_Belts','Feet_Boots']]+['quiver.gltf','arrow.gltf','arrow_bundle.gltf']:
 objs=load(name)
 for o in objs:
  if o.type!='MESH' or o.name.startswith('Icosphere'):continue
  p=islands(o)
  print('NEW',name,o.name,len(p),[x.name for x in o.data.materials],o.data.shape_keys and list(o.data.shape_keys.key_blocks.keys())[:3],bounds(o,range(len(o.data.vertices))),[(len(v),bounds(o,v)) for v in p[:3]])
