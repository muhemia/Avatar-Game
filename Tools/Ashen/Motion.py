import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==(root/'Mondhain_V1.uproject').resolve()
editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')

import struct
E=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/Characters/Ashen'
mesh=E.load_asset(dest+'/SK_Ashen')
ab=E.load_asset(dest+'/ABP_Ashen')
# Refresh only when the editor commandlet explicitly requests it.
refresh='-RefreshAshenClips' in u.SystemLibrary.get_command_line()
lane=(root/'Saved/AshenRun.keys').read_bytes()
assert len(lane)==396*771*4
phase=lambda f:struct.unpack_from('<f',lane,(f-1)*771*4)[0]
def cycle(a,b):
 starts=[i for i in range(a,b) if phase(i)<phase(i-1)]
 assert len(starts)>=2,starts
 return starts[0],starts[1]
jog=cycle(61,148)
sprint=cycle(251,323)
print('ASHEN cycle',jog,sprint)
items=[
 ('Idle',True,14,174,True),('Run',False,*sprint,True),('Jog',False,*jog,True),
 ('Climb',False,120,164,False),('WallRun',False,220,281,False),
 ('Swing',False,279,310,False),('AirShot',False,309,378,False),
 ('LandSlide',False,380,475,False),('BowDraw',True,177,315,False),
 ('Release',True,314,325,False)]
motions={}
for label,study,begin,end,cycle in items:
 name='AS_Ashen_'+label
 path=dest+'/Motion/'+name
 assert refresh or not E.does_asset_exist(path),name
 factory=u.AnimSequenceFactory()
 factory.set_editor_property('target_skeleton',mesh.get_editor_property('skeleton'))
 factory.set_editor_property('preview_skeletal_mesh',mesh)
 seq=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,dest+'/Motion',u.AnimSequence,factory)
 assert u.AshenSetup.bake_motion(seq,mesh,study,begin,end,cycle),name
 assert E.save_loaded_asset(seq,False)
 print('ASHEN motion',name,seq.get_play_length())
 motions[label]=seq
assert u.AshenSetup.apply_cycles(ab,motions['Idle'],motions['Run'],motions['Jog'])
assert E.save_loaded_asset(ab,False)
print('ASHEN animations ready')
