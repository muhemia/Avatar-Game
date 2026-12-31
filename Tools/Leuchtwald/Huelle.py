"""Collision of the living giants: the real bole of tree_Urwald up to 46 m, reduced. Read-only use of Spiel_v_alpha.
blender -b --factory-startup -P Tools/Leuchtwald/Huelle.py -> Art/Leuchtwald/Formen/Stammhuelle.fbx"""
import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[2]; bpy.ops.wm.open_mainfile(filepath=str(R/'Vorlagen/Spiel_v_alpha/Import/Lichtwald/Urwald.blend'))
o=bpy.data.objects['tree_Urwald']; k=[s.name for s in o.material_slots].index('jacaranda_tree_trunk'); M=o.matrix_world; v=[M@x.co for x in o.data.vertices]
f=[tuple(p.vertices) for p in o.data.polygons if p.material_index==k and v[p.vertices[0]].z<46]; use={i:n for n,i in enumerate(sorted({i for q in f for i in q}))}
me=bpy.data.meshes.new('Stammhuelle'); me.from_pydata([v[i] for i in use],[],[[use[i] for i in q] for q in f]); h=bpy.data.objects.new('Stammhuelle',me); bpy.context.collection.objects.link(h)
bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); bpy.context.view_layer.objects.active=h
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.004); bpy.ops.object.mode_set(mode='OBJECT')
d=h.modifiers.new('d','DECIMATE'); d.ratio=min(1,14000/len(me.polygons)/2); bpy.ops.object.modifier_apply(modifier='d'); me.materials.append(bpy.data.materials.new('Holz')); me.uv_layers.new(name='UVMap')
bpy.ops.export_scene.fbx(filepath=str(R/'Art/Leuchtwald/Formen/Stammhuelle.fbx'),use_selection=True,object_types={'MESH'},mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',bake_anim=False)
print('HUELLE',len(me.vertices),len(me.polygons))
