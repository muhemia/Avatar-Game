import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==(root/'Mondhain_V1.uproject').resolve()
editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')

E=u.EditorAssetLibrary
dest='/Game/Characters/Ashen/'
A=u.get_editor_subsystem(u.EditorActorSubsystem)
h,=[a for a in A.get_all_level_actors() if isinstance(a,u.GroveHabitat)]
bp=h.get_editor_property('hunter')
assert bp==E.load_asset(dest+'BP_Ashen').generated_class()
o=A.spawn_actor_from_class(bp,u.Vector(0,0,500),u.Rotator(),transient=True)
m=o.get_component_by_class(u.SkeletalMeshComponent)
print('ASHEN mesh',m.get_skeletal_mesh_asset(),m.get_editor_property('anim_class'),m.get_num_bones(),m.get_editor_property('relative_location'))
assert m.get_skeletal_mesh_asset()==E.load_asset(dest+'SK_Ashen')
assert m.get_editor_property('anim_class')==E.load_asset(dest+'ABP_Ashen').generated_class()
assert m.get_num_bones()==77
for tag in ['HandL','HandR','FootL','FootR','Bow','Quiver','Head','Arrow','Vine']:
 assert m.does_socket_exist(tag),tag
for i in range(17):assert isinstance(m.get_material(i),u.MaterialInstanceConstant),i
assert E.does_asset_exist(dest+'CR_Ashen') and E.does_asset_exist(dest+'IK_Ashen')
exec((Path(__file__).with_name('Rig.py')).read_text(encoding='utf-8-sig'),{})
print('ASHEN verified')

sk=m.get_skeletal_mesh_asset()
assert {'Blink','Focus'} <= {str(k) for k in sk.get_all_morph_target_names()}
assert u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem).get_lod_count(sk)==3
for mat in sk.get_editor_property('materials'):
 inst=mat.material_interface
 if any(n in inst.get_name() for n in ('Haut','eyebrows','eyelashes')):
  assert inst.get_editor_property('parent').get_editor_property('used_with_morph_targets')
print('ASHEN verified 3 LODs, Blink and Focus')
for name in ['Idle','Run','Jog','Climb','WallRun','Swing','AirShot','LandSlide','BowDraw','Release']:
 seq=E.load_asset(dest+'Motion/AS_Ashen_'+name)
 assert seq.get_skeleton()==m.get_skeletal_mesh_asset().get_editor_property('skeleton') if hasattr(seq,'get_skeleton') else seq.get_editor_property('skeleton')==m.get_skeletal_mesh_asset().get_editor_property('skeleton')
 assert seq.get_play_length()>.1
print('ASHEN verified 10 clips')
