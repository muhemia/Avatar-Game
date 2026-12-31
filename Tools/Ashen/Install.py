import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==(root/'Mondhain_V1.uproject').resolve()
editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')

E=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/Characters/Ashen'
mesh=E.load_asset(dest+'/SK_Ashen')
habitats=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.GroveHabitat)]
assert len(habitats)==1
h=habitats[0]
assert not h.get_editor_property('hunter')
assert not E.does_asset_exist(dest+'/ABP_Ashen') and not E.does_asset_exist(dest+'/BP_Ashen')
af=u.AnimBlueprintFactory()
af.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton'))
af.set_editor_property('preview_skeletal_mesh',mesh)
af.set_editor_property('parent_class',u.AnimInstance)
ab=T.create_asset('ABP_Ashen',dest,u.AnimBlueprint,af)
print('ASHEN anim',ab)
assert u.AshenSetup.connect_pose(ab,mesh)
bf=u.BlueprintFactory()
bf.set_editor_property('parent_class',u.GroveRunner)
bp=T.create_asset('BP_Ashen',dest,u.Blueprint,bf)
assert u.AshenSetup.fit_runner(bp,ab,mesh)
for obj in [mesh,ab,bp]:assert E.save_loaded_asset(obj,False)
h.set_editor_property('hunter',bp.generated_class())
h.set_editor_property('proxy_hunter',False)
assert editor.save_current_level()
print('ASHEN INSTALLED',bp,ab,h.get_editor_property('hunter'))
