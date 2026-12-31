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
def export(name,objects,action=None):
 b.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 rig=next(o for o in objects if o.type=='ARMATURE')
 b.context.view_layer.objects.active=rig
 if action:
  rig.animation_data_create().action=action
  rig.animation_data.action_slot=action.slots[0]
  b.context.scene.frame_start=round(action.frame_range[0])
  b.context.scene.frame_end=round(action.frame_range[1])
  b.context.scene.frame_set(b.context.scene.frame_start)
 b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,add_leaf_bones=False,axis_forward='-Y',axis_up='Z',bake_anim=bool(action),bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,mesh_smooth_type='FACE',use_mesh_modifiers=True)
def cm(objs):
 b.context.scene.unit_settings.scale_length=.01
 b.ops.object.select_all(action='DESELECT')
 for o in objs:
  if o.type=='ARMATURE':
   b.context.view_layer.objects.active=o
   if o.animation_data:o.animation_data_clear()
   for pb in o.pose.bones:pb.matrix_basis.identity()
   o.scale=(100,100,100)
  o.select_set(True)
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for a in b.data.actions:
  for lay in a.layers:
   for strip in lay.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      if fc.data_path.endswith('location'):
       for kp in fc.keyframe_points:kp.co[1]*=100
       fc.update()
 b.context.view_layer.update()
def clean(name):
 b.ops.wm.read_factory_settings(use_empty=True)
 objs=[o for o in load(name) if o.type=='ARMATURE' or (o.parent and 'Horns' not in o.name)]
 cm(objs)
 inspect(objs)
 return objs
export('SK_Trial',clean('Elf_Male.glb'))
for pack,choices in [(1,'Idle_Loop Walk_Loop Jog_Fwd_Loop Sprint_Loop Jump_Land Jump_Loop Jump_Start Crouch_Fwd_Loop Crouch_Idle_Loop Roll Push_Loop'),(2,'ClimbUp_1m Slide_Start Slide_Loop Slide_Exit NinjaJump_Start NinjaJump_Idle_Loop NinjaJump_Land')]:
 objects=clean('UAL%d_Standard.glb'%pack)
 if pack==1:export('SK_Performer',objects)
 for n in choices.split():
  export('Take_'+n,[o for o in objects if o.type=='ARMATURE'],b.data.actions[n])
