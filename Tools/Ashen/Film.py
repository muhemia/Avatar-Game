"""Blender 5.3, background. Combine the two verified runs without interpolating frames."""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[2]
assert bpy.app.background
src=root/'Saved/Screenshots/WindowsEditor'
out=root/'Aufnahmen/Ashen'
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
vse=scene.sequence_editor_create()
import sys
lane='--lane' in sys.argv
start=1
runs=[('Run',396)] if lane else [('Traverse',231),('Side',470)]
for prefix,n in runs:
    frames=[src/f'{prefix}{idx:05}.png' for idx in range(1,n+1)]
    for f in frames:
        if not f.exists():raise FileNotFoundError(f)
    clip=vse.strips.new_image(prefix,filepath=str(frames[0]),channel=1,frame_start=start)
    for f in frames[1:]:clip.elements.append(f.name)
    clip.frame_final_duration=n
    start+=n
scene.frame_start=1
scene.frame_end=start-1
render=scene.render
render.resolution_x=1280
render.resolution_y=720
render.resolution_percentage=100
render.fps=60 if lane else 30
scene.view_settings.view_transform='Standard'
render.image_settings.media_type='VIDEO'
render.image_settings.file_format='FFMPEG'
render.ffmpeg.format='MPEG4'
render.ffmpeg.codec='H264'
render.ffmpeg.constant_rate_factor='HIGH'
render.ffmpeg.audio_codec='NONE'
render.filepath=str(out/('Laufprobe.mp4' if lane else 'Ashen.mp4'))
bpy.ops.render.render(animation=True)
movie=vse.strips.new_movie("Check",filepath=render.filepath,channel=2,frame_start=1)
assert movie.frame_duration==sum(n for _,n in runs)
print("PASS",movie.frame_duration,"frames", render.filepath)
