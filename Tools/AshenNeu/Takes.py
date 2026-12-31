"""Connect the retargeted takes to the Ashen node inside ABP_Ashen."""
import unreal as u
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
E=u.EditorAssetLibrary; D='/Game/Characters/Ashen/Neu/Motion/AS_'
ab=E.load_asset('/Game/Characters/Ashen/ABP_Ashen')
takes={'Idle':'Idle_Loop','Jog':'Jog_Fwd_Loop','Walk':'Walk_Loop','Sprint':'Sprint_Loop','JumpStart':'Jump_Start','JumpLoop':'Jump_Loop','Slide':'Slide_Loop','Mantle':'ClimbUp_1m','Roll':'Roll','Kneel':'Crouch_Idle_Loop'}
assert u.AshenSetup.apply_takes(ab,{u.Name(k):E.load_asset(D+v) for k,v in takes.items()}); assert E.save_loaded_asset(ab,False); u.log('PROBE TAKES DONE')
