"""Import SK_Velis, build its materials and assign it to the habitat of Traverse. Commandlet: -run=pythonscript -script=Tools/Velis/Import.py -VelisImport [-stoffe]
-VelisImport is required, otherwise the game mode holds the assets and the editor aborts."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Berge') and '-velisimport' in u.SystemLibrary.get_command_line().lower()
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; D='/Game/Characters/Velis'; src=root/'Art/Velis'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
save=lambda o:E.save_loaded_asset(o,False)
def tex(n,kind):
    t=u.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=str(src/'Textures'/(n+'.png')),destination_path=D,automated=True,save=False,replace_existing=True).items()]; T.import_asset_tasks([t]); x=E.load_asset(D+'/'+n); C=u.TextureCompressionSettings; x.set_editor_property('srgb',kind=='C'); x.set_editor_property('compression_settings',{'C':C.TC_DEFAULT,'N':C.TC_NORMALMAP,'M':C.TC_MASKS}[kind]); x.set_editor_property('flip_green_channel',kind=='N'); x.set_editor_property('srgb',kind=='C'); save(x); P('TEX',n,x.get_editor_property('srgb'),x.get_editor_property('compression_settings')); return x
class G:
    def __init__(s,name,**kw):
        p=D+'/'+name; s.m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D,u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0
        for k,v in dict(used_with_skeletal_mesh=True,**kw).items(): s.m.set_editor_property(k,v)
        s.vis=s.e('ScalarParameter',parameter_name='Aufloesen',default_value=0.)
    def e(s,c,**k): s.i+=1; x=M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-1800+220*(s.i%8),240*(s.i//8)); [x.set_editor_property(a,b) for a,b in k.items()]; return x
    def l(s,a,b,pin='',o=''): assert M.connect_material_expressions(a,o,b,pin),(pin,o); return b
    def t(s,x,kind,uv=None):
        S=u.MaterialSamplerType; n=s.e('TextureSample',texture=x,sampler_type={'C':S.SAMPLERTYPE_COLOR,'N':S.SAMPLERTYPE_NORMAL,'M':S.SAMPLERTYPE_MASKS}[kind]); uv and s.l(uv,n,'UVs'); return n
    def k(s,v): return s.e('Constant',r=v)
    def v(s,*c): return s.e('Constant3Vector',constant=u.LinearColor(*c,1))
    def op(s,c,a,b,oa='',ob=''): n=s.e(c); s.l(a,n,'A',oa); s.l(b,n,'B',ob); return n
    def mul(s,a,b,oa='',ob=''): return s.op('Multiply',a if not isinstance(a,(int,float)) else s.k(a),b if not isinstance(b,(int,float)) else s.k(b),oa,ob)
    def add(s,a,b,oa='',ob=''): return s.op('Add',a,b if not isinstance(b,(int,float)) else s.k(b),oa,ob)
    def p(s,n,prop,o=''): assert M.connect_material_property(n,o,getattr(u.MaterialProperty,'MP_'+prop)),prop
    def fade(s,emis,mask=None,mo=''):
        """Recovery: the body dissolves upwards into gold. Aufloesen runs 0..1, 0 leaves the look untouched."""
        wp=s.e('WorldPosition'); xz=s.e('ComponentMask',r=True,g=False,b=True,a=False); s.l(wp,xz); uv=s.mul(xz,.0062); n=s.t(s.wolke,'M',uv)
        d=s.op('Subtract',n,s.mul(s.vis,1.2),'G'); keep=s.add(d,.03); edge=s.e('OneMinus'); s.l(s.sat(s.mul(d,9.)),edge); glow=s.mul(s.mul(edge,s.sat(s.mul(s.vis,30.))),s.v(9.,4.6,1.1))
        s.p(s.add(emis,glow) if emis else glow,'EMISSIVE_COLOR'); cut=s.e('If'); s.l(s.vis,cut,'A'); s.l(s.k(.001),cut,'B'); s.l(s.k(1.),cut,'A < B'); s.l(s.k(1.),cut,'A == B'); s.l(s.sat(s.mul(keep,80.)),cut,'A > B')
        return s.mul(mask,cut,mo) if mask else cut
    def sat(s,a): n=s.e('Saturate'); s.l(a,n); return n
    def done(s): M.layout_material_expressions(s.m); M.recompile_material(s.m); save(s.m); return s.m
G.wolke=tex('T_Flosse_G','M'); B=u.BlendMode; mats={}
g=G('M_V_Fell',blend_mode=B.BLEND_MASKED,opacity_mask_clip_value=.4); c=g.t(tex('T_Fell_C','C'),'C'); o=g.t(tex('T_Fell_ORM','M'),'M'); n=g.t(tex('T_Fell_N','N'),'N')
fr=g.e('Fresnel',exponent=3.2,base_reflect_fraction=.0); sheen=g.mul(g.mul(fr,g.v(.10,.11,.26)),o,'','R'); g.p(g.add(g.mul(c,1.),sheen),'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(g.k(.22),'SPECULAR'); g.p(n,'NORMAL'); g.p(g.fade(g.add(g.mul(c,.10),g.mul(sheen,.25))),'OPACITY_MASK'); mats['V_Fell']=g.done()
g=G('M_V_Ohr',blend_mode=B.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.4,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); c=g.t(tex('T_Ohr_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(g.k(.75),'ROUGHNESS'); g.p(g.mul(c,g.v(.5,.22,.22)),'SUBSURFACE_COLOR'); g.p(g.fade(g.mul(c,.10)),'OPACITY_MASK'); mats['V_Ohr']=g.done()
g=G('M_V_Huf',blend_mode=B.BLEND_MASKED,opacity_mask_clip_value=.4); g.p(g.v(.018,.015,.024),'BASE_COLOR'); g.p(g.k(.38),'ROUGHNESS'); g.p(g.fade(None),'OPACITY_MASK'); mats['V_Huf']=g.done()
g=G('M_V_Auge',blend_mode=B.BLEND_MASKED,opacity_mask_clip_value=.4); c=g.t(tex('T_VelisAuge_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(g.k(.06),'ROUGHNESS'); g.p(g.k(.6),'SPECULAR'); g.p(g.fade(g.mul(c,.45)),'OPACITY_MASK'); mats['V_Auge']=g.done()
g=G('M_V_Horn',blend_mode=B.BLEND_MASKED,opacity_mask_clip_value=.4); n=g.e('Noise',scale=.6,levels=3,output_min=.55,output_max=1.); col=g.mul(g.v(.60,.50,.56),n); g.p(col,'BASE_COLOR'); g.p(g.k(.5),'ROUGHNESS'); g.p(g.fade(g.mul(col,.10)),'OPACITY_MASK'); mats['V_Horn']=g.done()
ca=tex('T_Fellkarte_M','M')
g=G('M_V_Haar',shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,blend_mode=B.BLEND_MASKED,two_sided=True,dither_opacity_mask=False,opacity_mask_clip_value=.36); a=g.t(ca,'M'); vc=g.t(E.load_asset(D+'/T_Fell_C'),'C',g.e('TextureCoordinate',coordinate_index=1)); sh=g.add(g.mul(a,.40,'R'),g.add(g.mul(a,.22,'G'),.66)); col=g.mul(vc,sh,'RGB'); g.p(col,'BASE_COLOR'); g.p(g.k(.72),'ROUGHNESS'); g.p(g.k(.18),'SPECULAR'); g.p(g.mul(col,.85),'SUBSURFACE_COLOR'); g.p(g.fade(g.mul(col,.10),a,'B'),'OPACITY_MASK'); mats['V_Haar']=g.done()
# fins: lit translucent film, veins glow softly, hue shifts with the view angle
g=G('M_V_Flosse',blend_mode=B.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,screen_space_reflections=False); fc=tex('T_Flosse_C','C'); c=g.t(fc,'C'); gl=g.t(G.wolke,'M'); fr=g.e('Fresnel',exponent=1.6,base_reflect_fraction=.05); film=g.e('LinearInterpolate'); g.l(g.v(.72,1.05,1.1),film,'A'); g.l(g.v(1.15,.72,1.35),film,'B'); g.l(fr,film,'Alpha'); col=g.mul(c,film,'RGB'); pul=g.e('ScalarParameter',parameter_name='Glut',default_value=1.); g.p(col,'BASE_COLOR'); g.p(g.k(.28),'ROUGHNESS'); g.p(g.k(.5),'SPECULAR'); em=g.mul(g.mul(col,g.add(g.mul(gl,.85,'R'),.08)),pul)
fv=g.fade(em); g.p(g.mul(g.sat(g.add(g.mul(c,.88,'A'),g.mul(fr,.18))),fv),'OPACITY'); mats['V_Flosse']=g.done()
if '-stoffe' not in u.SystemLibrary.get_command_line():
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(); u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0'); t=u.AssetImportTask(); ui=u.FbxImportUI()
    for k,v in dict(import_materials=False,import_textures=False,import_as_skeletal=True,import_mesh=True,import_animations=False,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH).items(): ui.set_editor_property(k,v)
    if E.does_asset_exist(D+'/SK_Velis'): ui.set_editor_property('skeleton',E.load_asset(D+'/SK_Velis').get_editor_property('skeleton'))
    dd=ui.skeletal_mesh_import_data; [dd.set_editor_property(k,v) for k,v in dict(vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,update_skeleton_reference_pose=True).items()]
    [t.set_editor_property(k,v) for k,v in dict(filename=str(src/'SK_Velis.fbx'),destination_path=D,replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui).items()]; T.import_asset_tasks([t])
    sk=next(o for o in t.get_objects() if isinstance(o,u.SkeletalMesh)); sl=sk.get_editor_property('materials')
    for i,s in enumerate(sl): s.set_editor_property('material_interface',mats[str(s.material_slot_name)]); sl[i]=s
    sk.set_editor_property('materials',sl); sub=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem); assert sub.regenerate_lod(sk,3,False,False) and u.AshenSetup.tune_detail(sk) and sub.regenerate_lod(sk,3,True,False); save(sk); save(sk.get_editor_property('skeleton'))
    P('MESH',sk.get_bounds().origin,sk.get_bounds().box_extent,[str(s.material_slot_name) for s in sl],[sub.get_num_verts(sk,i) for i in range(sub.get_lod_count(sk))])
P('DONE')
