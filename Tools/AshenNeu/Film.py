"""Combine verified game frames into silent movies. blender -b --factory-startup -P Film.py -- spiel|lauf|parkour"""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; src=root/'Saved/Screenshots/WindowsEditor'; out=root/'Aufnahmen/AshenNeu'
kind=sys.argv[-1]; prefix,n,fps,name={'spiel':('Traverse',231,30,'Spielkamera'),'lauf':('Run',396,60,'Laufprobe'),'parkour':('Side',470,60,'Parkour_Seite')}[kind]
files=[src/f'{prefix}{i:05}.png' for i in range(1,n+1)]; assert all(f.exists() for f in files)
sc=bpy.context.scene; v=sc.sequence_editor_create(); c=v.strips.new_image(prefix,filepath=str(files[0]),channel=1,frame_start=1)
for f in files[1:]: c.elements.append(f.name)
c.frame_final_duration=n; sc.frame_start=1; sc.frame_end=n; r=sc.render; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=100; r.fps=fps; sc.view_settings.view_transform='Standard'
r.image_settings.media_type='VIDEO'; r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='HIGH'; r.ffmpeg.audio_codec='NONE'; r.filepath=str(out/(name+'.mp4')); bpy.ops.render.render(animation=True); print('INFO_FILM',r.filepath,n/fps)
