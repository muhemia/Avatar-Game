"""Blender finishing pass on the local, rigged, CC0-based Ashen 02. Only run on the original."""
import bpy as b, json, math, sys
from math import sin,cos,pi,exp
from mathutils import Vector as V, Matrix
from pathlib import Path
base=Path(__file__).resolve().parents[2]
src=base/'Vorlagen/Spiel_v_alpha/Charakter/Ashen/Modell02'
assert Path(b.data.filepath).resolve()==(src/'Ashen.blend').resolve()
out=base/'Art/Ashen'
out.mkdir(parents=True,exist_ok=True)
assert not (out/'Ashen.blend').exists(), 'Preserve the editable master'
sc=b.context.scene
sc.frame_set(1)
rig=b.data.objects['Ashen']
arm=rig.data
body=b.data.objects['01 | Ashen']
def ramp(t):return max(0,min(1,t))
def wash(o):
 return o.data.color_attributes.get('Pigment') or o.data.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
def tint(key,col):
 m=b.data.materials[key]
 m.diffuse_color=(*col,1)
 for n in m.node_tree.nodes:
  if n.type=='MIX_RGB':n.inputs[2].default_value=(*col,1)
  if n.type=='BSDF_PRINCIPLED':n.inputs['Base Color'].default_value=(*col,1)
for n,c in {'Sable':(.037,.016,.018),'Kohle | Leinen':(.023,.026,.043),'Schiefer':(.055,.058,.082),'Blattgold':(.86,.456,.136),'Naht':(.48,.219,.059),'Safran':(.91,.343,.009),'Honig':(.53,.139,.008),'Elfenbein':(.85,.692,.486),'Haut':(.59,.105,.076),'Glutadern':(1,.41,.095)}.items():tint(n,c)
# Lower the widow's peak, reduce the fan and sweep the temple locks back.
for o in rig.children:
 if o.name.startswith(('Deckhaar','Randhaar')):
  for v in o.data.vertices:
   x,y,z=v.co
   crown=ramp((z-1.955)/.11)
   edge=ramp((.015-y)/.13)*ramp((z-1.972)/.04)
   v.co.x=x*(1-.18*crown)+.014*crown
   v.co.y+=.032*crown-.012*edge
   v.co.z+=edge*(.012-.038*exp(-(x/.029)**2))-.013*crown
 if o.name.startswith(('Blattschoss','Blattader')):
  for v in o.data.vertices:
   f=ramp((1.16-v.co.z)/.23)
   v.co.x*=1-.106*f
   v.co.y=(v.co.y+.035)*(1-.14*f)-.035
   v.co.z+=.038*f*(1-abs(v.co.x)/.32)
 if o.name.startswith('Schal | Ende'):
  for v in o.data.vertices:
   f=ramp((1.75-v.co.z)/.21)
   v.co.x+=.058*f
   v.co.z-=.078*f
   v.co.y+=.018*f
 if o.name.startswith('Schulter | shell'):
  # etched double chevron in the pauldron's existing panel topology
  for p in o.data.polygons:
   u,v=divmod(p.index,24)
   if (u==13-abs(v-11)//2 and 4<=v<=19) or (u==16-abs(v-11)//2 and 7<=v<=16):p.material_index=1
 if o.name.startswith(('Blattschoss','Schal | Ende')):
  for p in o.data.polygons:
   u,v=divmod(p.index,12)
   if (u==10-abs(v-5)//2 and 2<=v<=9) or (u==6 and v in [5,6]):p.material_index=1
# Sculpt the outer pinna, cheek plane and jaw. Painted shading follows the face.
pig=wash(body)
for v in body.data.vertices:
 x,y,z=v.co
 a=abs(x)
 s=1 if x>0 else -1
 if z>1.82 and a>.103:
  e=ramp((a-.103)/.05)
  v.co+=V((s*.032*e,.017*e,.017*e*e))
 if z>1.785 and y<-.10:
  v.co.x+=s*.004*exp(-((a-.046)/.04)**2-((z-1.815)/.045)**2)
  v.co.y-=.005*exp(-((a-.057)/.024)**2-((z-1.90)/.017)**2)
 shadow=ramp((-y-.09)*20)*exp(-((a-.041)/.038)**2-((z-1.935)/.022)**2)
 mark=ramp((-y-.108)*30)*ramp((a-.032)*70)*exp(-((z-1.85-a*.91)/.009)**2)
 deep=ramp((-y-.115)*32)*exp(-((z-1.849)/.009)**2-(a/.039)**2)
 pigment=1-.58*shadow-.39*deep
 pig.data[v.index].color=(pigment*(1-.6*mark),pigment*(1-.8*mark),pigment*(1-.68*mark),1)
m=b.data.materials['Haut']
tree=m.node_tree
attr=tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Pigment'
bs=tree.nodes.get('Principled BSDF')
mul=tree.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
tree.links.new(bs.inputs[0].links[0].from_socket,mul.inputs[1]);tree.links.new(attr.outputs[0],mul.inputs[2]);tree.links.new(mul.outputs[0],bs.inputs[0])
# Reuse the game's actual gallery meshes. Bind the bow limbs, arrow and string separately.
with b.data.libraries.load(str(base/'Vorlagen/SpielPrototyp_1.0/Blender/Mondhain.blend')) as (srcLib,dst):
 dst.objects=['Thornbow','Quiver','Briar']
bow,quiver,arrow=dst.objects
b.ops.object.select_all(action='DESELECT')
b.ops.import_scene.fbx(filepath=str(src/'SM_Sehne.fbx'))
cord=next(o for o in b.context.selected_objects if o.type=='MESH')
print('CORD',cord.dimensions)
cord.data.transform(Matrix.Scale(1/cord.data.vertices[-1].co.z,4))
cord.data.materials.clear();cord.data.materials.append(b.data.materials['Naht'])
cord.matrix_world=Matrix.Identity(4)
b.context.view_layer.objects.active=rig
b.ops.object.mode_set(mode='EDIT')
def bone(name,loc,parent='Root'):
 e=arm.edit_bones.new(name);e.head=loc;e.tail=V(loc)+V((0,0,.045));e.parent=arm.edit_bones[parent]
bone('bow_grip',(.22,.27,1.34))
bone('bow_top',(.22,.27,1.34),'bow_grip')
bone('bow_bottom',(.22,.27,1.34),'bow_grip')
bone('quiver_base',(.15,.21,1.11))
bone('arrow_nock',(-.18,.24,1.79))
for k in ['string_top','string_bottom']:bone(k,(.22,.40,1.34))
for s in ('l','r'):
 w=arm.edit_bones['hand_'+s];m=arm.edit_bones['middle_01_'+s]
 bone('palm_'+s,w.head.lerp(m.head,.72),'hand_'+s)
bone('tip_marker',(-.18,.24,.62),'arrow_nock')
b.ops.object.mode_set(mode='OBJECT')
def attach(o,k,loc,rot,scale):
 if not o.users_collection:sc.collection.objects.link(o)
 for mod in list(o.modifiers):o.modifiers.remove(mod)
 o.vertex_groups.clear()
 o.parent=rig;o.matrix_parent_inverse=Matrix.Identity(4)
 o.matrix_basis=Matrix.Identity(4)
 if not o.data.uv_layers:o.data.uv_layers.new(name='UVMap')
 g=o.vertex_groups.new(name=k)
 if k=='bow_grip':groups=[o.vertex_groups.new(name='bow_'+s) for s in ('bottom','top')]
 for v in o.data.vertices:
  w=ramp((abs(v.co.z)-12)/70)**1.35 if k=='bow_grip' else 0
  g.add([v.index],1-w,'REPLACE')
  if w:groups[int(v.co.z>0)].add([v.index],w,'REPLACE')
 o.data.transform(Matrix.Translation(loc)@rot.to_4x4()@Matrix.Diagonal((*scale,1)))
 o.modifiers.new('Bind','ARMATURE').object=rig
def align(axis):return V((0,0,1)).rotation_difference(V(axis)).to_matrix()
attach(bow,'bow_grip',(.22,.27,1.34),Matrix.Rotation(-pi/2,3,'Z'),(.01,)*3)
attach(quiver,'quiver_base',(.15,.21,1.11),align((-.54,0,.84)),(.01,)*3)
for j in range(4):
 ob=arrow.copy();ob.data=arrow.data.copy()
 d=V((-.54+(j-1.5)*.043,.044*sin(j*4),.84)).normalized()
 attach(ob,'quiver_base',V((.15,.21,1.11))+d*(.756+.034*cos(j*2.7)),V((1,0,0)).rotation_difference(-d).to_matrix(),(.005,.007,.007))
attach(arrow,'arrow_nock',(-.18,.24,1.79),Matrix.Rotation(pi/2,3,'Y'),(.01,)*3)
second=cord.copy();second.data=cord.data.copy()
for i,ob in enumerate((cord,second)):
 attach(ob,['string_top','string_bottom'][i],(.22,.40,1.34),Matrix.Rotation(i*pi,3,'X'),(1,1,.82))
for o in rig.children:
 if not o.data.color_attributes:
  attr=wash(o);attr.data.foreach_set('color',[1.]*(len(o.data.vertices)*4))
sc.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=body;body.select_set(True)
b.ops.wm.save_as_mainfile(filepath=str(out/'Ashen.blend'),compress=True)
print('MASTER',len(rig.children),len(arm.bones))
