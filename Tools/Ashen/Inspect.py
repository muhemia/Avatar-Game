import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==(root/'Mondhain_V1.uproject').resolve()
editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')

dest='/Game/Characters/Ashen/'
E=u.EditorAssetLibrary
mesh=E.load_asset(dest+'SK_Ashen')
A=u.get_editor_subsystem(u.EditorActorSubsystem)
o=A.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector(),u.Rotator(),transient=True)
c=o.skeletal_mesh_component
c.set_skeletal_mesh_asset(mesh)
for k in ['Root','pelvis','hand_l','palm_l','middle_01_l','spine_03','upperarm_l','head','bow_grip','tip_marker','arrow_nock','ball_r','foot_r']:
 print('ASHEN',k,c.get_socket_location(k),c.get_socket_rotation(k))
print('ASHEN sk',mesh.get_editor_property('skeleton').get_path_name(),c.get_num_bones())
print('ASHEN factory',dir(u.AnimBlueprintFactory()))
print('ASHEN sub', [k for k in dir(u.SubobjectDataBlueprintFunctionLibrary) if 'object' in k])
print('ASHEN sub2',[k for k in dir(u.SubobjectDataSubsystem) if 'gather' in k])
