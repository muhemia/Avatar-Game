"""blender -b Art/Velis/Fertig.blend -P Tools/Velis/Export.py -> Art/Velis/SK_Velis.fbx"""
import bpy,numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[2]/'Art/Velis'; rig=bpy.data.objects['Armature']; parts=[o for o in rig.children if o.type=='MESH']; vl=bpy.context.view_layer
for o in parts:
    me=o.data
    if not me.color_attributes: me.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',np.ones(len(me.loops)*4,np.float32))
    if o.name!='Fell': # keep own shading normals through the join
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); n=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); me.normals_split_custom_set(n.reshape(-1,3).tolist())
    for a in list(me.attributes):
        if a.name=='ohr': me.attributes.remove(a)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; vl.objects.active=bpy.data.objects['Koerper']; bpy.ops.object.join(); b=bpy.data.objects['Koerper']; b.name='Velis'; b.select_set(True); rig.select_set(True)
print('INFO',len(b.data.vertices),sum(len(p.vertices)-2 for p in b.data.polygons),[m.name for m in b.data.materials],[g.name for g in b.vertex_groups if g.name not in rig.data.bones])
bpy.ops.export_scene.fbx(filepath=str(out/'SK_Velis.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=False,mesh_smooth_type='OFF',axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',colors_type='SRGB')
