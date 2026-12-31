"""Imports Saved/Klang as Sound Waves. Tools/Klang/Unreal.ps1. Strom and Vogelrufe keep their old place, the map refers to them."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge')
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); import os; files=[f for f in sorted((root/'Saved/Klang').glob('*.wav')) if f.stem.startswith(tuple(os.environ.get('KLANG_NUR','').split(',')))]; # KLANG_NUR=Speer,Sichel imports only these
LOOP={'Rutschen','Fahrtwind','Nachtwald','Strom','Vogelrufe','Musik_Thema','Musik_Jagd_Puls','Musik_Jagd_Trommel'}
tasks=[]
for f in files:
    t=u.AssetImportTask(); place='/Game/Mondhain/Klang' if f.stem in('Strom','Vogelrufe') else '/Game/Klang'
    for k,v in dict(filename=str(f),destination_path=place,destination_name=f.stem,automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
    tasks.append((t,place+'/'+f.stem))
T.import_asset_tasks([t for t,_ in tasks]); bad=0
for (t,path),f in zip(tasks,files):
    w=E.load_asset(path)
    if not isinstance(w,u.SoundWave): bad+=1; u.log('PROBE FEHLT '+path); continue
    w.set_editor_property('looping',f.stem in LOOP); long=f.stem.startswith('Musik') or f.stem in('Nachtwald','Strom','Vogelrufe')
    w.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD if not long else u.SoundWaveLoadingBehavior.PRIME_ON_LOAD); w.set_editor_property('sound_asset_compression_type',u.SoundAssetCompressionType.BINK_AUDIO)
    if not E.save_loaded_asset(w,False): bad+=1
u.log('PROBE KLANG importiert %d fehler %d'%(len(files),bad))
