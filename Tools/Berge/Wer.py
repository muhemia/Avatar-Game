"""Names one actor of the mountain map. Run with Tools/Berge/Unreal.ps1 Wer -Extra '-wer=StaticMeshActor_42'"""
import unreal as u,re
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Maps/Violettgrat')
want=re.search(r'-wer=(\S+)',u.SystemLibrary.get_command_line()).group(1).strip('"').split('+')
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if a.get_name() in want:
        c=a.static_mesh_component; o,e=a.get_actor_bounds(False); t=a.get_actor_transform()
        u.log('PROBE WER %s label=%s mesh=%s pos=%s rot=%s scale=%s mitte=%s halb=%s'%(a.get_name(),a.get_actor_label(),c.static_mesh.get_name(),t.translation,t.rotation.rotator(),t.scale3d,o,e))
