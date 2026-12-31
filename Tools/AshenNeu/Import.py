"""Import SK_AshenNeu on the existing skeleton, build its materials and assign it to BP_Ashen. The former SK_Ashen stays available."""
import unreal as u,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(Path(__file__).parent))
import importlib,Held as H; importlib.reload(H) # HELD=Gelb or Violett builds the other two, needs -HeldImport
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.get_project_file_path())).resolve()==(root/'Mondhain_V1.uproject').resolve() and root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Berge')
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; D='/Game/Characters/Ashen/'+('Neu' if H.ROT else H.NAME); O='/Game/Characters/Ashen/'; src=H.art
P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
def save(o): assert E.save_loaded_asset(o,False),o
def tex(n,kind):
    t=u.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=str(src/'Textures'/(n+'.png')),destination_path=D,automated=True,save=False,replace_existing=True).items()]; T.import_asset_tasks([t]); x=E.load_asset(D+'/'+n)
    C=u.TextureCompressionSettings; x.set_editor_property('srgb',kind=='C'); x.set_editor_property('compression_settings',{'C':C.TC_DEFAULT,'N':C.TC_NORMALMAP,'M':C.TC_MASKS}[kind]); x.set_editor_property('flip_green_channel',False); save(x); return x
def make(name,cls,fac): p=D+'/'+name; return E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D,cls,fac)
class G:
    def __init__(s,name,**kw):
        s.m=make(name,u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0
        for k,v in dict(used_with_skeletal_mesh=True,used_with_morph_targets=True,**kw).items(): s.m.set_editor_property(k,v)
    def e(s,c,**k): s.i+=1; x=M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-1600+220*(s.i%7),260*(s.i//7)); [x.set_editor_property(a,b) for a,b in k.items()]; return x
    def l(s,a,b,pin='',out=''): assert M.connect_material_expressions(a,out,b,pin),(pin,out); return b
    def t(s,x,kind,tile=None):
        S=u.MaterialSamplerType; n=s.e('TextureSample',texture=x,sampler_type={'C':S.SAMPLERTYPE_COLOR,'N':S.SAMPLERTYPE_NORMAL,'M':S.SAMPLERTYPE_MASKS}[kind])
        if tile: s.l(s.e('TextureCoordinate',u_tiling=tile,v_tiling=tile),n,'UVs')
        return n
    def k(s,v): return s.e('Constant',r=v)
    def v(s,*c): return s.e('Constant3Vector',constant=u.LinearColor(*c,1))
    def op(s,c,a,b,oa='',ob=''): n=s.e(c); s.l(a,n,'A',oa); s.l(b,n,'B',ob); return n
    def p(s,n,prop,out=''): assert M.connect_material_property(n,out,getattr(u.MaterialProperty,'MP_'+prop)),prop
    def done(s): M.layout_material_expressions(s.m); save(s.m); return s.m
SM=u.MaterialShadingModel
prof=make('SSP_Haut',u.SubsurfaceProfile,u.SubsurfaceProfileFactory()); st=prof.get_editor_property('settings')
for k,v in dict(mean_free_path_color=u.LinearColor(*dict(Ashen=(1.,.20,.11),Gelb=(1.,.42,.10),Violett=(.80,.24,.62))[H.NAME],1),mean_free_path_distance=1.6,surface_albedo=u.LinearColor(*dict(Ashen=(.62,.11,.07),Gelb=(.72,.40,.08),Violett=(.45,.22,.60))[H.NAME],1),enable_burley=True).items():
    try: st.set_editor_property(k,v)
    except Exception as x: P('SSP',k,x)
prof.set_editor_property('settings',st); save(prof); mats={}
hideN=E.load_asset(O+'Hide_N')
for part in('Kopf','Koerper'):
    g=G('M_N_'+part,shading_model=SM.MSM_SUBSURFACE_PROFILE,subsurface_profile=prof); c=g.t(tex('T_%s_C'%part,'C'),'C'); o=g.t(tex('T_%s_ORM'%part,'M'),'M'); n=g.t(tex('T_%s_N'%part,'N'),'N'); d=g.t(hideN,'N',26 if part=='Kopf' else 34)
    g.p(c,'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(g.k(.28),'SPECULAR'); g.p(g.k(.45),'OPACITY')
    flat=g.op('Multiply',d,g.v(.22,.22,0),'RGB'); g.p(g.e('Normalize') if False else g.op('Add',n,flat,'RGB'),'NORMAL'); fill=g.op('Multiply',g.op('Multiply',c,o,'RGB','R'),g.v(*dict(Ashen=(.17,.060,.050),Gelb=(.085,.060,.030),Violett=(.13,.10,.15))[H.NAME])); g.p(g.op('Add',fill,g.op('Multiply',g.op('Multiply',c,o,'RGB','B'),g.k(.06))),'EMISSIVE_COLOR'); mats['N_'+part]=g.done()
g=G('M_N_Gewand',two_sided=True); c=g.t(tex('T_Gewand_C','C'),'C'); o=g.t(tex('T_Gewand_ORM','M'),'M'); n=g.t(tex('T_Gewand_N','N'),'N'); g.p(c,'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(o,'METALLIC','B'); g.p(n,'NORMAL'); g.p(g.k(.32),'SPECULAR'); g.p(g.op('Multiply',g.op('Multiply',c,o,'RGB','R'),g.k(.17)),'EMISSIVE_COLOR'); w=g.done()
for k in('Weste','Leder','Metall','Wickel','Schoss','Platte','Tuch','Holz'): mats['N_'+k]=w
g=G('M_N_Auge'); c=g.t(tex('T_Auge_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(g.k(.07),'ROUGHNESS'); g.p(g.k(.6),'SPECULAR'); g.p(g.op('Multiply',c,g.k(.05),'RGB'),'EMISSIVE_COLOR'); mats['N_Auge']=g.done()
g=G('M_N_Zahn'); g.p(g.v(.42,.36,.28),'BASE_COLOR'); g.p(g.k(.35),'ROUGHNESS'); mats['N_Zahn']=g.done()
hm=tex('T_Haar_M','M'); 
g=G('M_N_Haar',blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,dither_opacity_mask=True,opacity_mask_clip_value=.38); a=g.t(hm,'M'); lo=g.v(*dict(Ashen=(.024,.0140,.0110),Gelb=(.022,.0120,.0080),Violett=(.105,.095,.110))[H.NAME]); hi=g.v(*dict(Ashen=(.135,.083,.064),Gelb=(.115,.058,.032),Violett=(.37,.345,.385))[H.NAME]); mx=g.e('LinearInterpolate'); g.l(lo,mx,'A'); g.l(hi,mx,'B'); g.l(a,mx,'Alpha','R')
if not H.ROT: # tips of another colour, green runs from 0 at the tip to 1 at the root
    m2=g.e('LinearInterpolate'); g.l(g.v(*dict(Gelb=(.23,.085,.016),Violett=(.47,.445,.49))[H.NAME]),m2,'A'); g.l(mx,m2,'B'); s2=g.e('SmoothStep',const_min=.10,const_max=.50 if H.GELB else .8); g.l(a,s2,'Value','G'); g.l(s2,m2,'Alpha'); mx=m2
g.p(mx,'BASE_COLOR'); g.p(g.op('Multiply',mx,g.k(.15)),'EMISSIVE_COLOR'); g.p(g.k(.60),'ROUGHNESS'); g.p(g.k(.16),'SPECULAR'); g.p(g.t(tex('T_Haar_N','N'),'N'),'NORMAL'); g.p(a,'OPACITY_MASK','A'); mats['N_Haar']=g.done()
import shutil; shutil.copy(root/'Art/AshenNeu/Quellen/Wimpern_MetaHuman.png',src/'Textures/T_Wimper_M.png')
g=G('M_N_Wimper',blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.25,dither_opacity_mask=True); a=g.t(tex('T_Wimper_M','M'),'M'); g.p(g.v(.010,.006,.006),'BASE_COLOR'); g.p(g.k(.6),'ROUGHNESS'); g.p(a,'OPACITY_MASK','R'); mats['N_Wimper']=g.done()
old=E.load_asset(O+'SK_Ashen'); skel=old.get_editor_property('skeleton'); mats.update({str(s.material_slot_name).split('.')[0]:s.material_interface for s in old.get_editor_property('materials') if not str(s.material_slot_name).startswith('N_')})
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(); u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
t=u.AssetImportTask(); ui=u.FbxImportUI()
for k,v in dict(import_materials=False,import_textures=False,import_as_skeletal=True,import_mesh=True,import_animations=False,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,skeleton=skel).items(): ui.set_editor_property(k,v)
dd=ui.skeletal_mesh_import_data; [dd.set_editor_property(k,v) for k,v in dict(import_morph_targets=True,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,update_skeleton_reference_pose=False).items()]
[t.set_editor_property(k,v) for k,v in dict(filename=str(src/(H.FBX+'.fbx')),destination_path=D,replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui).items()]
T.import_asset_tasks([t]); sk=next(o for o in t.get_objects() if isinstance(o,u.SkeletalMesh)); assert sk.get_editor_property('skeleton')==skel
sl=sk.get_editor_property('materials'); 
for i,s in enumerate(sl): s.set_editor_property('material_interface',mats[str(s.material_slot_name)]); sl[i]=s
sk.set_editor_property('materials',sl); sub=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem); assert {'Blink','Focus'}<={str(n) for n in sk.get_all_morph_target_names()}
# Hair, bow and quiver are made of many small islands. Keep far more triangles than the default and switch late.
if sub.get_lod_count(sk)<3: assert sub.regenerate_lod(sk,3,False,False)
assert u.AshenSetup.tune_detail(sk)
assert sub.regenerate_lod(sk,3,True,False)
assert u.AshenSetup.add_sockets(sk); save(sk); P('MESH',sk.get_path_name(),sk.get_bounds().box_extent,[str(s.material_slot_name) for s in sl],'LOD',sub.get_lod_count(sk),[sub.get_num_verts(sk,i) for i in range(sub.get_lod_count(sk))],'phys',old.get_editor_property('physics_asset'))
if H.ROT:
    bp=E.load_asset(O+'BP_Ashen'); cdo=u.get_default_object(bp.generated_class()); c=cdo.get_component_by_class(u.SkeletalMeshComponent) or cdo.get_editor_property('mesh'); P('VORHER',c.get_skeletal_mesh_asset()); c.set_skeletal_mesh_asset(sk); c.modify(); bp.modify(); u.BlueprintEditorLibrary.compile_blueprint(bp); save(bp)
    P('NACHHER',u.get_default_object(E.load_asset(O+'BP_Ashen').generated_class()).get_editor_property('mesh').get_skeletal_mesh_asset(),'DONE')
else: P('DONE',H.NAME)
