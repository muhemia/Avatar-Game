"""Imports the desert ambience. Tools/Wueste/Unreal.ps1 Klangimport"""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; E=u.EditorAssetLibrary; t=u.AssetImportTask(); D='/Game/Wueste/Klang'
for k,v in dict(filename=str(root/'Saved/Klang/Wuestenwind.wav'),destination_path=D,destination_name='Wuestenwind',automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); w=E.load_asset(D+'/Wuestenwind')
for k,v in dict(looping=True,loading_behavior=u.SoundWaveLoadingBehavior.PRIME_ON_LOAD,sound_asset_compression_type=u.SoundAssetCompressionType.BINK_AUDIO).items(): w.set_editor_property(k,v)
assert E.save_loaded_asset(w,False); u.log('PROBE KLANG ok')
