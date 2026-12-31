"""Film with sound from numbered pictures and Saved/Klang/Tonspur/Film.wav.
Tests\\Lauf.ps1 ReiseLauf 'REISE FILM' -Hz 30 -Width 1280 -Height 720 -Map /Game/Maps/Leuchtwald -Extra '-Reise -MoonFilm'
Tonspur.py with the Python of Blender, then blender -b --factory-startup -P Tools/Klang/Film.py -- <picture prefix> <film name>"""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; src=root/'Saved/Screenshots/WindowsEditor'; out=root/'Aufnahmen/Reise'; out.mkdir(parents=True,exist_ok=True); prefix,name=sys.argv[-2:]
files=sorted(f for f in src.glob(prefix+'*.png') if f.stem[len(prefix):].isdigit() and len(f.stem)==len(prefix)+5); n=len(files); assert n>30,n
first=int(files[0].stem[len(prefix):]); assert [int(f.stem[len(prefix):]) for f in files]==list(range(first,first+n)),'Bilder fehlen'
sc=bpy.context.scene; v=sc.sequence_editor_create(); c=v.strips.new_image('Film',filepath=str(files[0]),channel=1,frame_start=1)
for f in files[1:]: c.elements.append(f.name)
c.frame_final_duration=n; sc.frame_start=1; sc.frame_end=n; r=sc.render; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=100; r.fps=30; sc.view_settings.view_transform='Standard'
v.strips.new_sound('Ton',filepath=str(root/'Saved/Klang/Tonspur/Film.wav'),channel=2,frame_start=1)
r.image_settings.media_type='VIDEO'; r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='LOW'; r.ffmpeg.audio_codec='AAC'; r.ffmpeg.audio_bitrate=192; r.filepath=str(out/(name+'.mp4')); bpy.ops.render.render(animation=True); print('INFO_FILM',name,round(n/30,1))
