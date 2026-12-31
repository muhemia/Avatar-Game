from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[2]
assert Path(u.Paths.get_project_file_path()).resolve()==root/'Mondhain_V1.uproject'
art=root/'Art/Wayfarer'
E=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
D='/Game/Wayfarer'
S=D+'/Studio'
A=D+'/Motion'
def prop(o,**values):
 for k,v in values.items():o.set_editor_property(k,v)
 return o
def save(o):
 assert E.save_loaded_asset(o,False),o
 return o
def asset(path):
 o=E.load_asset(path)
 assert o,path
 return o
def create(folder,name,cls,factory):
 path=folder+'/'+name
 return asset(path) if E.does_asset_exist(path) else T.create_asset(name,folder,cls,factory)
def ingest(name,folder=S,skeleton=None,physics=False):
 if E.does_asset_exist(folder+'/'+name):return asset(folder+'/'+name)
 mesh=skeleton is None
 t=prop(u.AssetImportTask(),filename=str(art/(name+'.fbx')),destination_path=folder,destination_name=name,automated=True,save=False,replace_existing=False)
 t.factory=u.FbxFactory()
 t.options=prop(u.FbxImportUI(),import_materials=False,import_textures=False,import_as_skeletal=True,import_mesh=mesh,import_animations=not mesh,create_physics_asset=physics,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH if mesh else u.FBXImportType.FBXIT_ANIMATION)
 if not mesh:t.options.skeleton=skeleton
 T.import_asset_tasks([t])
 objs=t.get_objects()
 print('NEW',name,[x.get_name() for x in objs])
 for x in objs:
  if isinstance(x,u.SkeletalMesh):
   save(x.get_editor_property('skeleton'))
   if physics:save(x.get_editor_property('physics_asset'))
  save(x)
 return next(o for o in objs if isinstance(o,u.SkeletalMesh if mesh else u.AnimSequence))
trial=ingest('SK_Trial')
performer=ingest('SK_Performer')
for o in (trial,performer):
 print('NEW bounds',o.get_bounds().box_extent)
 assert 84<o.get_bounds().box_extent.z<103
for p in sorted(art.glob('Take_*.fbx')):
 seq=ingest(p.stem,S,performer.get_editor_property('skeleton'))
 print('NEW duration',seq.get_editor_property('sequence_length'))
def rig(tag,mesh,epic=False):
 r=create(S,'IK_'+tag,u.IKRigDefinition,u.IKRigDefinitionFactory())
 c=u.IKRigController.get_controller(r)
 c.set_skeletal_mesh(mesh)
 if not c.get_retarget_chains():
  c.set_retarget_root('pelvis')
  c.set_root_motion_bone('root')
  pairs={'Spine':('spine_01','spine_05' if epic else 'spine_03'),'Neck':('neck_01','neck_02' if epic else 'neck_01'),'Head':('head','head')}
  for s in ('l','r'):
   for n,a,b in [('Arm','upperarm','hand'),('Collar','clavicle','clavicle'),('Leg','thigh','foot'),('Toe','ball','ball')]+[(n,n+'_01',n+'_03') for n in ('index','middle','pinky','ring','thumb')]:
    pairs[n+'_'+s]=(a+'_'+s,b+'_'+s)
  for n,(a,b) in pairs.items():
   assert str(c.add_retarget_chain(n,a,b,'None'))!='None',n
 print('NEW',tag,len(c.get_retarget_chains()),c.get_retarget_root())
 return save(r)
def transfer(tag,src,dst,seqs,epic=False):
 source=rig(tag,src,epic)
 target=rig('Nomad',dst)
 rt=create(S,'RTG_'+tag,u.IKRetargeter,u.IKRetargetFactory())
 c=u.IKRetargeterController.get_controller(rt)
 st=u.RetargetSourceOrTarget
 c.set_ik_rig(st.SOURCE,source)
 c.set_ik_rig(st.TARGET,target)
 c.set_preview_mesh(st.SOURCE,src)
 c.set_preview_mesh(st.TARGET,dst)
 c.remove_all_ops()
 c.add_default_ops()
 c.auto_map_chains(u.AutoMapChainType.EXACT,True)
 if epic:c.auto_align_all_bones(st.TARGET)
 print('NEW',c.get_num_retarget_ops(),c.get_source_chain('Leg_l'))
 save(rt)
 data=[E.find_asset_data(x) for x in seqs]
 assets=u.IKRetargetBatchOperation.duplicate_and_retarget(data,src,dst,rt,'Take_','','Run_','',A,False,False,True)
 print('NEW transferred',len(assets))
 for ad in assets:
  item=ad.get_asset()
  assert item.get_editor_property('skeleton')==dst.get_editor_property('skeleton')
  prop(item,enable_root_motion=False,force_root_lock=True)
  save(item)
 assert len(assets)==len(seqs)
transfer('Library',performer,trial,[S+'/'+p.stem for p in sorted(art.glob('Take_*.fbx'))])
m='/Game/Characters/Mannequins'
an=m+'/Anims/Unarmed/'
transfer('Epic',asset(m+'/Meshes/SKM_Manny_Simple'),trial,[an+p for p in ['MM_Idle','Jump/MM_Jump','Jump/MM_Land','Jump/MM_Fall_Loop','Jump/MM_WallJump']+[g+'/MF_Unarmed_'+g+'_'+d for g in ['Jog','Walk'] for d in ['Fwd','Left','Right','Bwd','Bwd_Left','Bwd_Right','Fwd_Left','Fwd_Right']]],True)
