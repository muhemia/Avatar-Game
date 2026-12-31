"""Inspect the persisted level in a fresh UE process. Does not save."""
import unreal as u
from pathlib import Path
assert Path(u.Paths.get_project_file_path()).name == 'Mondhain_V1.uproject'
editor = u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
def count(cls):
    return sum(isinstance(a,cls) for a in actors)
assert count(u.GroveHabitat)==1 and count(u.GroveMount)==4
assert count(u.StaticMeshActor)>100 and count(u.TextRenderActor)>=8
assert count(u.SkyLight)==1 and count(u.DirectionalLight)==1
for actor in actors:
    if isinstance(actor,u.StaticMeshActor):
        assert actor.static_mesh_component.get_material(0).get_path_name().startswith('/Game/Materials/')
    if isinstance(actor,u.GroveHabitat):
        assert len(actor.get_editor_property('trail'))==8
        assert not actor.get_editor_property('prototype_lighting')
u.log('TRAVERSE VERIFIED %s static=%s mounts=%s signs=%s'%(world.get_path_name(),count(u.StaticMeshActor),count(u.GroveMount),count(u.TextRenderActor)))
