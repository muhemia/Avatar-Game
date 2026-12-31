"""Imports the sounds of the mountains. Tools/Berge/Unreal.ps1 Klangimport -Extra '-KlangImport'"""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; E=u.EditorAssetLibrary
for n,D in (('Bergwind','/Game/Berge/Klang'),('Murmel_Pfiff1','/Game/Klang'),('Murmel_Pfiff2','/Game/Klang')):
    t=u.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=str(root/('Saved/Klang/%s.wav'%n)),destination_path=D,destination_name=n,automated=True,replace_existing=True,save=False).items()]; u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); w=E.load_asset(D+'/'+n)
    [w.set_editor_property(k,v) for k,v in dict(looping=n=='Bergwind',loading_behavior=u.SoundWaveLoadingBehavior.PRIME_ON_LOAD,sound_asset_compression_type=u.SoundAssetCompressionType.BINK_AUDIO).items()]; assert E.save_loaded_asset(w,False); u.log('PROBE KLANG '+n)
