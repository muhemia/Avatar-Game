import unreal as u
E=u.EditorAssetLibrary; u.load_module('StaticMeshEditor') if hasattr(u,'load_module') else None
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem); u.log('PROBE subsystem %s'%S)
for n in ('LandscapeEditorSubsystem','EditorActorSubsystem','LevelEditorSubsystem','UnrealEditorSubsystem','StaticMeshEditorSubsystem'): u.log('PROBE %s %s'%(n,u.get_editor_subsystem(getattr(u,n)) if hasattr(u,n) else 'missing'))
u.log('PROBE lib %s'%[x for x in dir(u.EditorStaticMeshLibrary) if 'colli' in x or 'nanite' in x])
u.log('PROBE sm %s'%[x for x in dir(u.StaticMesh) if 'nanite' in x or 'section' in x or 'colli' in x or 'body' in x])
u.log('PROBE land %s'%[x for x in dir(u.LandscapeEditorSubsystem) if not x.startswith('_')])
for p in sorted(E.list_assets('/Game/Mondhain/Formen')):
    m=E.load_asset(p); b=m.get_bounding_box(); n=m.get_editor_property('nanite_settings')
    u.log('PROBE %s tris=%d lods=%d nanite=%s min=(%.0f %.0f %.0f) max=(%.0f %.0f %.0f) mats=%s'%(m.get_name(),m.get_num_triangles(0),m.get_num_lods(),n.enabled,b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z,[str(s.material_slot_name) for s in m.static_materials]))
