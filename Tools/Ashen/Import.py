import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==(root/'Mondhain_V1.uproject').resolve()
editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.load_level('/Game/Maps/Traverse')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Maps/Traverse.')
import json
import unreal as u,pathlib
root=pathlib.Path(__file__).resolve().parents[2]
E=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
M=u.MaterialEditingLibrary
D='/Game/Characters/'
def prop(obj,**kw):
 for k,v in kw.items():obj.set_editor_property(k,v)
 return obj
def save(o):
 if not E.save_loaded_asset(o,False): raise ValueError(o)
def create(folder,name,cls,factory):
 path=D+folder+'/'+name
 return E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,D+folder,cls,factory())
def form(n):return E.load_asset(D+'Formen/'+n)
def material(n):return E.load_asset(D+'Stoffe/M_'+n)

def node(c,**kw):
 global idx
 idx+=1
 return prop(M.create_material_expression(mat,getattr(u,'MaterialExpression'+c),-1500+250*(idx%5),idx//5*320),**kw)
def link(src,to,key='',out=''):
 assert M.connect_material_expressions(src,out,to,key),(src,to,key,out)
 return to
def put(n,p,out=''):
 assert M.connect_material_property(n,out,getattr(u.MaterialProperty,'MP_'+p)),p
def num(x):return node('Constant',r=x)
def col(r,g,b):return node('Constant3Vector',constant=u.LinearColor(r,g,b,1))
def op(a,b,kind='Multiply'):
 c=node(kind);link(a,c,'A');link(b,c,'B');return c
def scale(a,x):return op(a,num(x))

dest='Ashen'
folder=D+dest
out=root/'Art/Ashen'
def ingest(path,mesh=False):
 target=folder+'/'+path.stem
 if E.does_asset_exist(target) and not mesh:return E.load_asset(target)
 task=prop(u.AssetImportTask(),filename=str(path),destination_path=folder,automated=True,save=False,replace_existing=mesh)
 if mesh:
  task.options=prop(u.FbxImportUI(),import_materials=False,import_textures=False,import_as_skeletal=True,import_mesh=True,import_animations=False,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
  task.factory=u.FbxFactory()
  task.options.skeletal_mesh_import_data.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
 T.import_asset_tasks([task])
 objs=task.get_objects()
 print('IMPORT',objs)
 for o in objs:
  if isinstance(o,u.Skeleton):save(o)
 return next(o for o in objs if isinstance(o,u.SkeletalMesh if mesh else u.Texture2D))
assert not E.does_asset_exist(folder+'/SK_Ashen'), 'Protect existing character'
sk=ingest(out/'SK_Ashen.fbx',True)
slots=sk.get_editor_property('materials')
print('ASHEN',sk.get_bounds(),[str(s.material_slot_name) for s in slots])
assert 95<sk.get_bounds().box_extent.z<122,sk.get_bounds()
data=json.loads((out/'Slots.json').read_text())
for ix,s in enumerate(slots):
 key=str(s.material_slot_name).split('.')[0]
 name,c,r,m,path=data[key]
 mat=create(dest,'M_'+key+'_'+name.split()[0],u.Material,u.MaterialFactoryNew)
 idx=0
 M.delete_all_material_expressions(mat)
 prop(mat,two_sided=True,used_with_skeletal_mesh=True)
 color=node('VectorParameter',parameter_name='Farbe',default_value=u.LinearColor(*c,1))
 if name in ('Atelier','Haut'):color=op(color,node('VertexColor'))
 if path:
  tx=ingest(out/'Textures'/path)
  save(tx)
  t=node('TextureSample',texture=tx,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
  color=op(t,color)
  if name!='Haut':
   prop(mat,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.27)
   put(t,'OPACITY_MASK','A')
  if name=='Bernstein':put(scale(color,.16),'EMISSIVE_COLOR')
 if name=='Atelier':color=op(color,color)
 if name=='Glutadern':
  put(scale(color,.29),'EMISSIVE_COLOR')
 if name=='Sable':
  prop(mat,opacity_mask_clip_value=.46)
 if name in ('Haut','Kastanie','Umbra','Kohle | Leinen','Schiefer','Safran','Honig','Elfenbein'):
  family='Hide' if name=='Haut' else 'Twill' if name in ('Safran','Honig','Kohle | Leinen','Schiefer') else 'Suede'
  tiles={'Hide':9,'Twill':2.8,'Suede':2}[family]
  uv=node('TextureCoordinate',u_tiling=tiles,v_tiling=tiles)
  def sample(suffix,normal):
   texture=ingest(out/'Textures'/(family+suffix+'.png'))
   compression=u.TextureCompressionSettings.TC_NORMALMAP if normal else u.TextureCompressionSettings.TC_MASKS
   prop(texture,srgb=False,compression_settings=compression,flip_green_channel=normal)
   save(texture)
   kind=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_MASKS
   return link(uv,node('TextureSample',texture=texture,sampler_type=kind),'UVs')
  put(sample('_N',True),'NORMAL')
  detail=sample('_Detail',False)
  value=link(detail,node('ComponentMask',r=True,g=False,b=False,a=False))
  factor=op(num(.54),scale(value,.54),'Add') if name=='Haut' else scale(value,1.14)
  color=op(color,factor)
  rough=link(detail,node('ComponentMask',r=False,g=True,b=False,a=False))
  put(op(num(r*.42),scale(rough,.65),'Add'),'ROUGHNESS')
 else:
  put(num(r),'ROUGHNESS')
 if name!='Bernstein' and not m:put(num(.19),'SPECULAR')
 put(color,'BASE_COLOR');put(num(m),'METALLIC')
 M.layout_material_expressions(mat);save(mat)
 inst=create(dest,'MI_'+key+'_'+name.split()[0],u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
 M.set_material_instance_parent(inst,mat);save(inst)
 prop(s,material_interface=inst);slots[ix]=s
prop(sk,materials=slots)
assert all(s.material_interface for s in sk.get_editor_property('materials'))
save(sk.get_editor_property('skeleton'));save(sk)
print('ASHEN_DONE',sk.get_path_name())

exec((Path(__file__).with_name('Rig.py')).read_text(encoding='utf-8-sig'),{})
