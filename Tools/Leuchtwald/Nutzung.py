"""Sets the usage flags that the finished Windows version needs. The editor adds them silently at every start, a packaged game shows the grey default material instead.
Run with Tools/Leuchtwald/Unreal.ps1 Nutzung"""
import unreal as u
E=u.EditorAssetLibrary; u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True); n=0
for p in E.list_assets('/Game/Mondhain/Stoffe',True)+E.list_assets('/Game/Leuchtwald/Stoffe',True)+E.list_assets('/Game/Tiere',True)+E.list_assets('/Game/Wueste/Stoffe',True)+E.list_assets('/Game/Berge/Stoffe',True):
    m=E.load_asset(p)
    if not isinstance(m,u.Material): continue
    if m.get_editor_property('blend_mode') in (u.BlendMode.BLEND_TRANSLUCENT,u.BlendMode.BLEND_ADDITIVE): want=('used_with_instanced_static_meshes',)
    else: want=('used_with_nanite','used_with_instanced_static_meshes')
    miss=[k for k in want if not m.get_editor_property(k)]
    if miss:
        for k in miss: m.set_editor_property(k,True)
        u.MaterialEditingLibrary.recompile_material(m); assert E.save_loaded_asset(m,False),p; n+=1
    u.log('PROBE NUTZUNG %s %s'%(m.get_name(),'+'.join(miss) or 'ok'))
u.log('PROBE NUTZUNG fertig %d'%n)
# Animals and hunters: the packaged game needs the skeletal mesh flag.
for p in E.list_assets('/Game/Characters',True)+E.list_assets('/Game/Mondhain/Spuersinn',True):
    m=E.load_asset(p)
    if isinstance(m,u.Material) and not m.get_editor_property('used_with_skeletal_mesh'): u.log('PROBE NUTZUNG ohne Skelett '+p)
u.log('PROBE NUTZUNG Figuren geprueft')
