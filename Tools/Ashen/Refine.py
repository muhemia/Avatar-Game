"""Scoped revision of the existing Ashen bind mesh, in Blender's modelling coordinates."""
from pathlib import Path
import math
import bpy as b
from mathutils import Vector
master=Path(__file__).resolve().parents[2]/'Art/Ashen/Ashen.blend'
assert b.app.background and Path(b.data.filepath).resolve()==master
rig=b.data.objects['Ashen']
assert not rig.get('revision_2')
rig['revision_2']=True
def smooth(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)
body=b.data.objects['01 | Ashen']
for v in body.data.vertices:
 x,y,z=v.co*100
 a=abs(x)
 if z>190 and a>8.35 and y>-9.9:
  r=smooth((a-8.35)/2.2)*smooth((y+9.9)/2)
  u=(a-8.35)/10.8
  # Short sweep, round lobe and a small lifted point. Preserve the inner helix relief.
  v.co.x=math.copysign(a-r*(a-8.35)*(.55+.045*u),x)/100
  v.co.y=(y-r*(y+6.25)*.46)/100
  v.co.z=(z+r*((195.6-z)*.28+1.12*u*u-.2))/100
# Narrow the grip to fit the thumb web. The upper leather winding forms a small arrow shelf.
bow=b.data.objects['Thornbow']
for v in bow.data.vertices:
 x,y,z=v.co*100
 h=z-134
 s=.74+.26*smooth((abs(h)-8.5)/6.)
 if abs(h)<15:
  shelf=smooth((x-22.1)/1.2) if 5.85<h<7.3 else 0
  v.co.x=(22+(x-22)*s+shelf*1.84)/100
  v.co.y=(27+(y-27)*s)/100
# Give the string fingers a clear section of shaft behind the vanes.
a=b.data.objects['Briar']
for v in a.data.vertices:
 x,y,z=v.co*100
 d=179-z
 if d<30 and math.hypot(x+18,y-24)>.85:
  v.co.x=(-18+.72*(x+18))/100
  v.co.y=(24+.72*(y-24))/100
  v.co.z=(179-6.1-.80*d)/100
# Editable facial shapes. Eyelids, brows and lashes are individual surfaces in the master.
for ob in [body,b.data.objects['eyelashes'],b.data.objects['eyebrows']]:
 assert not ob.data.shape_keys
 ob.shape_key_add(name='Basis')
 shut=ob.shape_key_add(name='Blink')
 focus=ob.shape_key_add(name='Focus')
 for i,v in enumerate(ob.data.vertices):
  x,y,z=v.co*100
  a=abs(x)
  if ob.name=='eyebrows':
   focus.data[i].co.z-=.0042*(1-smooth((a-1)/5))-.001
   shut.data[i].co.z-=.001
   continue
  if 1.05<a<6.7 and 195<z<198.35 and y< -14.4:
   w=smooth((a-1.05)/1.)*smooth((6.7-a)/1.25)*smooth((-y-14.4)/1.7)
   seam=196.48+.05*(a-3.85)
   upper=z>196.59+.074*(a-3.85)
   up=smooth((198.35-z)/1.18) if upper else smooth((z-195)/1.09)
   if ob.name=='eyelashes':
    up=1
    dz=-.74 if upper else .17
   else:
    dz=seam-z+(-.09 if upper else .065)
   shut.data[i].co.z+=w*up*dz*.01
   shut.data[i].co.y-=w*up*(.0038 if upper else .003)
   focus.data[i].co.z+=w*up*dz*.0026
   focus.data[i].co.y-=w*up*.00065
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
print('ASHEN revised')
