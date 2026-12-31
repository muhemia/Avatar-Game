"""Imports the portraits for the choice of the hunter. Tools/AshenNeu/Bilder.ps1"""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; T=u.AssetToolsHelpers.get_asset_tools(); E=u.EditorAssetLibrary
for f in sorted((root/'Art/Helden/Bilder').glob('T_Bild_*.png')):
    t=u.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=str(f),destination_path='/Game/Held',automated=True,save=False,replace_existing=True).items()]; T.import_asset_tasks([t]); x=E.load_asset('/Game/Held/'+f.stem)
    x.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON); x.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI); x.set_editor_property('never_stream',True); assert E.save_loaded_asset(x,False); u.log('PROBE BILD '+f.stem)
