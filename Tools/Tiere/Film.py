"""Film of one hunt from Saved/Film1 or Film2, the frames of JagdTier with -MoonFilm at 30 Hz.
blender -b --factory-startup -P Tools/Tiere/Film.py -- Keiler <first> <last>"""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; name,first,last=sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1]); src=root/'Saved'/('Film1' if name=='Keiler' else 'Film2'); out=root/'Aufnahmen/Tiere'; out.mkdir(exist_ok=True); n=last-first+1
files=[src/f'Tierjagd{i:05}.png' for i in range(first,last+1)]; assert all(f.exists() for f in files)
sc=bpy.context.scene; v=sc.sequence_editor_create(); c=v.strips.new_image('Jagd',filepath=str(files[0]),channel=1,frame_start=1)
for f in files[1:]: c.elements.append(f.name)
c.frame_final_duration=n; sc.frame_start=1; sc.frame_end=n; r=sc.render; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=100; r.fps=30; sc.view_settings.view_transform='Standard'
r.image_settings.media_type='VIDEO'; r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='MEDIUM'; r.ffmpeg.audio_codec='NONE'; r.filepath=str(out/(name+'jagd.mp4')); bpy.ops.render.render(animation=True); print('INFO_FILM',n/30)
