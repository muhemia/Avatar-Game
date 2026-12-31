"""Run in Blender after Tests/Replay.ps1 TraverseTest 30 -Film."""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
src = root / 'Saved/Screenshots/WindowsEditor'
dest = root / 'Aufnahmen'
dest.mkdir(exist_ok=True, parents=True)
frames = [src / f'Traverse{i:05}.png' for i in range(1,232)]
for frame in frames:
    if not frame.is_file():
        raise FileNotFoundError(frame)

scene = bpy.context.scene
render = scene.render
render.resolution_x = 1280
render.resolution_y = 720
render.resolution_percentage = 100
render.fps = 30
scene.view_settings.view_transform = 'Standard'
editor = scene.sequence_editor_create()
clip = editor.strips.new_image("Traverse", filepath=str(frames[0]), channel=1, frame_start=1)
for frame in frames[1:]:
    clip.elements.append(frame.name)
clip.frame_final_duration = len(frames)
scene.frame_start = 1
scene.frame_end = len(frames)
if hasattr(render.image_settings, 'media_type'):
    render.image_settings.media_type = 'VIDEO'
render.image_settings.file_format = 'FFMPEG'
render.ffmpeg.format = 'MPEG4'
render.ffmpeg.codec = 'H264'
render.ffmpeg.constant_rate_factor = 'HIGH'
render.ffmpeg.audio_codec = 'NONE'
render.filepath = str(dest / 'Traverse.mp4')
bpy.ops.render.render(animation=True)
movie = editor.strips.new_movie("Check", filepath=render.filepath, channel=2, frame_start=1)
assert movie.frame_duration == len(frames), movie.frame_duration
print("PASS", movie.frame_duration, "frames", render.filepath)
