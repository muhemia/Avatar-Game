"""Quick look at finished pieces in Blender. blender -b --factory-startup -P Tools/Berge/Vorschau.py -- OUT.png az el dist x y z NAME ..."""
import bpy, sys, math, json
from pathlib import Path
R=Path(__file__).resolve().parents[2]; a=sys.argv[sys.argv.index('--')+1:]; out,az,el,dist,x,y,z=a[0],*map(float,a[1:7]); names=a[7:]; P=json.loads((R/'Art/Berge/Stuecke.json').read_text())
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if names==['ALLE']: names=list(P)
for n in names:
    bpy.ops.import_scene.fbx(filepath=str(R/'Art/Berge/Formen'/(n+'.fbx'))); o=bpy.context.selected_objects[0]; q=P.get(n,{'at':[0,0,0]})['at']; o.location=(q[0]/100,-q[1]/100,q[2]/100); m=bpy.data.materials.new(n); m.diffuse_color=(.42,.42,.5,1); o.data.materials.clear(); o.data.materials.append(m)
s=bpy.context.scene; c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.clip_end=2000; c.data.lens=30; t=(x/100,-y/100,z/100); az,el=math.radians(az),math.radians(el); d=dist/100
c.location=(t[0]+d*math.cos(az)*math.cos(el),t[1]+d*math.sin(az)*math.cos(el),t[2]+d*math.sin(el)); from mathutils import Vector; c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.show_cavity=True; s.display.shading.show_shadows=True; s.render.resolution_x=1400; s.render.resolution_y=800; s.render.filepath=str(R/'Art/Berge'/out); bpy.ops.render.render(write_still=True)
