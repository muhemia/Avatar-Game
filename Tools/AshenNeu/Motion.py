"""Retarget the CC0 Quaternius takes from SK_Performer to Ashen's skeleton. In place, no root motion."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Berge')
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); W='/Game/Wayfarer/Studio'; D='/Game/Characters/Ashen/Neu/Motion'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
src=E.load_asset(W+'/SK_Performer'); dst=E.load_asset('/Game/Characters/Ashen/Neu/SK_AshenNeu')
def rig(tag,mesh,rootbone):
    p=D+'/IK_'+tag
    if E.does_asset_exist(p): E.delete_asset(p)
    r=T.create_asset('IK_'+tag,D,u.IKRigDefinition,u.IKRigDefinitionFactory()); c=u.IKRigController.get_controller(r); c.set_skeletal_mesh(mesh); c.set_retarget_root('pelvis'); c.set_root_motion_bone(rootbone)
    pairs={'Spine':('spine_01','spine_03'),'Neck':('neck_01','neck_01'),'Head':('head','head')}
    for s in('l','r'):
        for n,a,b in[('Arm','upperarm','hand'),('Collar','clavicle','clavicle'),('Leg','thigh','foot'),('Toe','ball','ball')]+[(n,n+'_01',n+'_03') for n in('index','middle','pinky','ring','thumb')]: pairs[n+'_'+s]=(a+'_'+s,b+'_'+s)
    for n,(a,b) in pairs.items(): assert str(c.add_retarget_chain(n,a,b,'None'))!='None',n
    E.save_loaded_asset(r,False); return r
for a in E.list_assets(D,False): E.delete_asset(a)
A=rig('Quelle',src,'root'); B=rig('Ziel',dst,'Root')
rt=T.create_asset('RTG_Ashen',D,u.IKRetargeter,u.IKRetargetFactory()); c=u.IKRetargeterController.get_controller(rt); st=u.RetargetSourceOrTarget
c.set_ik_rig(st.SOURCE,A); c.set_ik_rig(st.TARGET,B); c.set_preview_mesh(st.SOURCE,src); c.set_preview_mesh(st.TARGET,dst); c.remove_all_ops(); c.add_default_ops(); c.auto_map_chains(u.AutoMapChainType.EXACT,True); c.auto_align_all_bones(st.TARGET); E.save_loaded_asset(rt,False)
names='Idle_Loop Walk_Loop Jog_Fwd_Loop Sprint_Loop Jump_Start Jump_Loop Jump_Land NinjaJump_Start NinjaJump_Idle_Loop NinjaJump_Land Roll Slide_Start Slide_Loop Slide_Exit ClimbUp_1m Crouch_Idle_Loop'.split()
out=u.IKRetargetBatchOperation.duplicate_and_retarget([E.find_asset_data(W+'/Take_'+n) for n in names],src,dst,rt,'Take_','','AS_','',D,False,False,True)
for ad in out:
    s=ad.get_asset(); s.set_editor_property('enable_root_motion',False); s.set_editor_property('force_root_lock',True); assert s.get_editor_property('skeleton')==dst.get_editor_property('skeleton'); E.save_loaded_asset(s,False); P(s.get_path_name(),round(s.get_play_length(),3))
P('DONE',len(out))
