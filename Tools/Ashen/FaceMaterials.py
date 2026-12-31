"""Enable shape animation support. Unreal builds the material permutations when the mesh is rendered."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('Guard.py').read_text(encoding='utf-8-sig'))
E=u.EditorAssetLibrary
dest='/Game/Characters/Ashen/'
sk=E.load_asset(dest+'SK_Ashen')
slots=sk.get_editor_property('materials')
for slot in slots:
 inst=slot.material_interface
 if any(n in inst.get_name() for n in ('Haut','eyebrows','eyelashes')):
  material=inst.get_editor_property('parent')
  material.set_editor_property('used_with_morph_targets',True)
  assert material.get_editor_property('used_with_morph_targets')
  assert E.save_loaded_asset(material,False)
  print('ASHEN morph material',material.get_name())
