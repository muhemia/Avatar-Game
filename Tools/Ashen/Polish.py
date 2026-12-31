"""Second pass over our saved skinned character. Keep the same bones and skin binding."""
import bpy as b,math
from math import sin,exp,cos,pi
from pathlib import Path
from mathutils import Vector
master=Path(__file__).resolve().parents[2]/'Art/Ashen/Ashen.blend'
assert b.app.background and Path(b.data.filepath).resolve()==master
rig=b.data.objects['Ashen']
assert not rig.get('costume_revision')
rig['costume_revision']=2
sc=b.context.scene;sc.frame_set(1)
def clamp(t):return max(min(t,1),0)
for o in rig.children:
 if o.name.startswith(('Randhaar','Deckhaar')):
  for v in o.data.vertices:
   x,y,z=v.co
   f=clamp((-y-.111)/.079)*clamp((z-1.947)/.038)
   v.co.y-=.013*f
   v.co.z-=.009*f
   v.co.x+=.006*sin(x*95)*f
 if o.name.startswith(('Kreuzriemen','Paspel','Steppstich')):
  for v in o.data.vertices:
   x,y,z=v.co
   s=1 if y>-.02 else -1
   v.co.y+=s*(.006+.008*clamp((1.6-z)*9))
   v.co.z-=.091*clamp((1.41-z)*8)
 if o.name.startswith(('Blattschoss','Blattader')):
  for v in o.data.vertices:
   f=clamp((1.17-v.co.z)/.15)
   v.co.x*=1-.09*f
   v.co.y=(v.co.y+.035)*(1-.065*f)-.035
   v.co.z-=.053*f
 if o.name.startswith(('Blattschoss','Schal | Ende')):
  for p in o.data.polygons:
   u,v=divmod(p.index,12)
   if v not in (0,11):p.material_index=0
 if o.name.startswith('Schulter | shell'):
  for p in o.data.polygons:
   u,v=divmod(p.index,24)
   p.material_index=int(u in (0,18) or v in (0,23))
 if o.name.startswith(('Wickel | calf','Einfassung','Riemen')):
  for v in o.data.vertices:
   x,y,z=v.co
   if z<.4:
    s=1 if x>0 else -1
    v.co.x+=(x-s*(.246-.10*(z-.087)))*.15
    v.co.y+=(y+.024)*.15
 if o.name=='01 | Ashen':
  for p in o.data.polygons:
   if p.center.z<.254:p.material_index=2
  for v in o.data.vertices:
   x,y,z=v.co
   if z<.269:
    s=1 if x>0 else -1
    f=clamp((.274-z)/.067)*clamp((z-.103)/.042)
    v.co.x-=(x-s*(.246-.10*(z-.087)))*.15*f
    v.co.y-=(y+.024)*.15*f
   # Narrow the concealed waist under the layered tunic
   if .98<z<1.38 and abs(x)<.23:
    v.co.x*=.967
    v.co.y=(v.co.y+.035)*.95-.035
 if o.name.startswith('Briar'):
  # Narrow the arrowhead and fletching about the shaft without shortening it.
  for v in o.data.vertices:
   if o.name=='Briar':
    v.co.x=-.18+(v.co.x+.18)*.62
    v.co.y=.24+(v.co.y-.24)*.62
for key,c in {'Sable':(.026,.012,.014),'Safran':(.69,.245,.017),'Honig':(.44,.116,.005),'Bernstein':(2.1,1.14,.28),'Kohle | Leinen':(.027,.024,.031),'Schiefer':(.055,.041,.046),'Haut':(.50,.093,.069)}.items():
 mat=b.data.materials[key]
 mat.diffuse_color=(*c,1)
 for n in mat.node_tree.nodes:
  if n.type=='MIX_RGB' and not n.inputs[2].is_linked:n.inputs[2].default_value=(*c,1)
  if n.type=='BSDF_PRINCIPLED':n.inputs['Base Color'].default_value=(*c,1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
