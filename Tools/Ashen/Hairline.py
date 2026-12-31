from pathlib import Path
import bpy as b,math
from math import exp
base=Path(__file__).resolve().parents[2]
assert b.app.background and Path(b.data.filepath).resolve()==base/'Art/Ashen/Ashen.blend'
rig=b.data.objects['Ashen']
assert rig.get('costume_revision')==2
rig['costume_revision']=3
hair={ob.name:ob for ob in rig.children if ob.name.startswith(('Randhaar','Deckhaar'))}
with b.data.libraries.load(str(base/'Vorlagen/Spiel_v_alpha/Charakter/Ashen/Modell02/Ashen.blend')) as (src,dst):
 names=list(hair.keys());dst.objects=names.copy()
def clamp(v):return max(0,min(1,v))
for name,source in zip(names,dst.objects):
 dstMesh=hair[name].data
 for v,w in zip(dstMesh.vertices,source.data.vertices):
  x,y,z=w.co
  f=clamp((z-2.02)/.11)
  peak=clamp((-y-.12)/.07)*clamp((z-1.955)/.046)
  v.co=(x*(1-.18*f)+.008*f,y+.024*f-.007*peak,z-.012*f-.012*peak*exp(-(x/.045)**2))
 b.data.objects.remove(source)
eye=b.data.materials['Bernstein']
eye.diffuse_color=(1.03,.54,.155,1)
for n in eye.node_tree.nodes:
 if n.type=='MIX_RGB':n.inputs[2].default_value=eye.diffuse_color
 if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=.16
for o in rig.children:
 if o.name=='01 | Ashen':
  for p in o.data.polygons:
   if p.center.z<1.005 and p.center.z>.842 and abs(p.center.x)<.235 and p.center.y>.018:p.material_index=1
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
