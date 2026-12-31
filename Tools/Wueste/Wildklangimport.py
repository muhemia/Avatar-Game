"""Imports the voices of the savanna animals. Tools/Wueste/Unreal.ps1 Wildklangimport -Extra '-KlangImport'"""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; E=u.EditorAssetLibrary; D='/Game/Klang'
for f in sorted(list((root/'Saved/Klang').glob('Katze_*.wav'))+list((root/'Saved/Klang').glob('Gnu_*.wav'))):
    n=f.stem; t=u.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=str(f),destination_path=D,destination_name=n,automated=True,replace_existing=True,save=False).items()]; u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); w=E.load_asset(D+'/'+n)
    [w.set_editor_property(k,v) for k,v in dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.PRIME_ON_LOAD,sound_asset_compression_type=u.SoundAssetCompressionType.BINK_AUDIO).items()]; assert E.save_loaded_asset(w,False); u.log('PROBE KLANG '+n)
