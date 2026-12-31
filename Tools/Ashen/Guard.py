import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==(root/'Mondhain_V1.uproject').resolve()
editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')
