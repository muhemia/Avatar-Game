"""Reimport only the matching skinned mesh and preserve this project's assigned materials and skeleton."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('Guard.py').read_text(encoding='utf-8-sig'))
E=u.EditorAssetLibrary
dest='/Game/Characters/Ashen/'
sk=E.load_asset(dest+'SK_Ashen')
skeleton=sk.get_editor_property('skeleton')
mats={str(s.material_slot_name):s.material_interface for s in sk.get_editor_property('materials')}
assert len(mats)==17
t=u.AssetImportTask()
t.filename=str(root/'Art/Ashen/SK_Ashen.fbx')
t.destination_path=dest.rstrip('/')
t.replace_existing=True
t.replace_existing_settings=True
t.automated=True
t.save=False
t.factory=u.FbxFactory()
ui=u.FbxImportUI()
for k,v in dict(import_materials=False,import_textures=False,import_as_skeletal=True,import_mesh=True,import_animations=False,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,skeleton=skeleton).items():ui.set_editor_property(k,v)
ui.skeletal_mesh_import_data.set_editor_property('import_morph_targets',True)
ui.skeletal_mesh_import_data.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
config=u.FbxSkeletalMeshImportData(outer=sk)
config.set_editor_property('import_morph_targets',True)
config.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
config.scripted_add_filename(t.filename,0,'Geometry and Skinning')
sk.set_editor_property('asset_import_data',config)
t.options=ui
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
print('ASHEN imported',t.get_objects())
sk=next(o for o in t.get_objects() if isinstance(o,u.SkeletalMesh))
assert sk.get_editor_property('skeleton')==skeleton
slots=sk.get_editor_property('materials')
for i,s in enumerate(slots):
 s.set_editor_property('material_interface',mats[str(s.material_slot_name)])
 slots[i]=s
sk.set_editor_property('materials',slots)
sub=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
print('ASHEN morphs',sk.get_all_morph_target_names())
assert len(sk.get_all_morph_target_names())>=2
assert E.save_loaded_asset(sk,False)
assert E.save_loaded_asset(skeleton,False)
exec(Path(__file__).with_name('FaceMaterials.py').read_text(encoding='utf-8-sig'))
if sub.get_lod_count(sk)<3:assert sub.regenerate_lod(sk,3,False,False)
print('ASHEN lods',sub.get_lod_count(sk),sub.get_lod_properties(sk,1))
assert E.save_loaded_asset(sk,False)
