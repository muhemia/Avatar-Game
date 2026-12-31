"""Imports Keiler and Vogel with their materials. Tools/Tiere/Unreal.ps1 Import [-Extra '-stoffe -nur=Vogel']
Needs -TiereImport, otherwise the game mode holds the assets and the editor aborts."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; cl=u.SystemLibrary.get_command_line().lower(); assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge') and '-tiereimport' in cl
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; B=u.BlendMode; P=lambda *a:u.log('PROBE '+' '.join(map(str,a))); save=lambda o:E.save_loaded_asset(o,False)
def tex(D,src,n,kind):
    t=u.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=str(src/'Textures'/(n+'.png')),destination_path=D,automated=True,save=False,replace_existing=True).items()]; T.import_asset_tasks([t]); x=E.load_asset(D+'/'+n); C=u.TextureCompressionSettings
    x.set_editor_property('compression_settings',{'C':C.TC_DEFAULT,'N':C.TC_NORMALMAP,'M':C.TC_MASKS}[kind]); x.set_editor_property('flip_green_channel',kind=='N'); x.set_editor_property('srgb',kind=='C'); 'Haar_M' in n and x.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_SHARPEN10); save(x); return x
class G:
    """small helper for material graphs"""
    def __init__(s,D,name,**kw):
        p=D+'/'+name; s.m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D,u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0
        for k,v in dict(dict(used_with_skeletal_mesh=True,blend_mode=B.BLEND_MASKED,opacity_mask_clip_value=.4),**kw).items(): s.m.set_editor_property(k,v)
        s.vis=s.par('Aufloesen',0.)
    def e(s,c,**k): s.i+=1; x=M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-1800+220*(s.i%8),240*(s.i//8)); [x.set_editor_property(a,b) for a,b in k.items()]; return x
    def par(s,n,v): return s.e('ScalarParameter',parameter_name=n,default_value=v)
    def l(s,a,b,pin='',o=''): assert M.connect_material_expressions(a,o,b,pin),(pin,o); return b
    def t(s,x,kind,uv=None):
        S=u.MaterialSamplerType; n=s.e('TextureSample',texture=x,sampler_type={'C':S.SAMPLERTYPE_COLOR,'N':S.SAMPLERTYPE_NORMAL,'M':S.SAMPLERTYPE_MASKS}[kind]); uv and s.l(uv,n,'UVs'); return n
    def c(s,v): return v if not isinstance(v,(int,float)) else s.e('Constant',r=float(v))
    def v(s,*c): return s.e('Constant3Vector',constant=u.LinearColor(*c,1))
    def op(s,c,a,b,oa='',ob=''): n=s.e(c); s.l(s.c(a),n,'A',oa); s.l(s.c(b),n,'B',ob); return n
    def mul(s,a,b,oa='',ob=''): return s.op('Multiply',a,b,oa,ob)
    def add(s,a,b,oa='',ob=''): return s.op('Add',a,b,oa,ob)
    def sat(s,a): n=s.e('Saturate'); s.l(a,n); return n
    def one(s,a,o=''): n=s.e('OneMinus'); s.l(a,n,'',o); return n
    def lerp(s,a,b,w,oa='',ob='',ow=''): n=s.e('LinearInterpolate'); s.l(a,n,'A',oa); s.l(b,n,'B',ob); s.l(w,n,'Alpha',ow); return n
    def ch(s,a,k,o=''): n=s.e('ComponentMask',**{c:c==k for c in'rgba'}); s.l(a,n,'',o); return n
    def p(s,n,prop,o=''): assert M.connect_material_property(s.c(n),o,getattr(u.MaterialProperty,'MP_'+prop)),prop
    def fade(s,emis,mask=None,mo=''):
        """Recovery: the body dissolves upwards into gold. Aufloesen runs 0..1, 0 leaves the look untouched."""
        wp=s.e('WorldPosition'); xz=s.e('ComponentMask',r=True,g=False,b=True,a=False); s.l(wp,xz); n=s.t(CLOUD,'M',s.mul(xz,.0062)); d=s.op('Subtract',n,s.mul(s.vis,1.2),'G'); edge=s.one(s.sat(s.mul(d,9.))); s.p(s.add(emis,s.mul(s.mul(edge,s.sat(s.mul(s.vis,30.))),s.v(9.,4.6,1.1))),'EMISSIVE_COLOR')
        cut=s.e('If'); s.l(s.vis,cut,'A'); s.l(s.c(.001),cut,'B'); s.l(s.c(1.),cut,'A < B'); s.l(s.c(1.),cut,'A == B'); s.l(s.sat(s.mul(s.add(d,.03),80.)),cut,'A > B'); s.p(s.mul(mask,cut,mo) if mask else cut,'OPACITY_MASK')
    def vc(s): n=s.e('Power',const_exponent=2.2); s.l(s.e('VertexColor'),n,'Base'); return n   # stored as sRGB bytes
    def done(s): M.layout_material_expressions(s.m); M.recompile_material(s.m); save(s.m); return s.m
CLOUD=E.load_asset('/Game/Characters/Velis/T_Flosse_G'); FOL=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE
def keiler():
    D='/Game/Characters/Keiler'; src=root/'Art/Keiler'; t=lambda n,k:tex(D,src,n,k); m={}
    g=G(D,'M_K_Haut'); c=g.t(t('T_Keiler_C','C'),'C'); o=g.t(t('T_Keiler_ORM','M'),'M'); g.p(c,'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(.35,'SPECULAR'); g.p(g.t(t('T_Keiler_N','N'),'N'),'NORMAL'); g.fade(g.mul(c,.05)); m['K_Haut']=g.done()
    # plates: second UV set holds the distance from the root (negative on the lower side) and the moss
    g=G(D,'M_K_Platte'); c=g.t(t('T_KeilerPlatte_C','C'),'C'); o=g.t(t('T_KeilerPlatte_ORM','M'),'M'); vc=g.vc(); two=g.e('TextureCoordinate',coordinate_index=1); lift=g.ch(two,'r'); moss=g.one(g.ch(two,'g')); base=g.mul(g.mul(c,vc),1.55)
    wn=g.e('VertexNormalWS'); up=g.sat(g.add(g.mul(g.ch(wn,'b'),1.7),-.45)); uv=g.e('TextureCoordinate')
    cov=g.sat(g.mul(g.add(g.mul(g.mul(moss,up),g.t(CLOUD,'M',g.mul(uv,g.e('Constant2Vector',r=3.,g=.8))),'','B'),-.20),5.)); base=g.lerp(base,g.v(.055,.085,.014),cov); g.p(base,'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(g.lerp(o,g.c(.95),cov,'G'),'ROUGHNESS'); g.p(g.mul(g.mul(o,g.one(cov),'B'),.55),'METALLIC'); g.p(.45,'SPECULAR'); g.p(g.t(t('T_KeilerPlatte_N','N'),'N'),'NORMAL')
    g.p(g.mul(g.mul(wn,lift),g.mul(g.par('Spreizen',0.),22.)),'WORLD_POSITION_OFFSET'); gold=g.mul(g.mul(c,o,'','B'),g.add(g.mul(g.par('Zorn',0.),.22),.08)); g.fade(g.add(g.mul(base,.13),gold)); m['K_Platte']=g.done()
    g=G(D,'M_K_Haar',shading_model=FOL,two_sided=True,opacity_mask_clip_value=.36); a=g.t(t('T_KeilerHaar_M','M'),'M'); c=g.mul(g.vc(),g.add(g.mul(a,.45,'R'),g.add(g.mul(a,.30,'G'),.45))); g.p(c,'BASE_COLOR'); g.p(.72,'ROUGHNESS'); g.p(.18,'SPECULAR'); g.p(g.mul(c,.7),'SUBSURFACE_COLOR'); g.fade(g.mul(c,.06),a,'B'); m['K_Haar']=g.done()
    g=G(D,'M_K_Horn'); c=g.mul(g.t(t('T_KeilerHorn_C','C'),'C'),g.vc()); g.p(c,'BASE_COLOR'); g.p(.34,'ROUGHNESS'); g.fade(g.mul(c,.05)); m['K_Horn']=g.done()
    g=G(D,'M_K_Auge'); c=g.t(t('T_KeilerAuge_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(.06,'ROUGHNESS'); g.p(.6,'SPECULAR'); g.fade(g.mul(c,g.add(g.mul(g.par('Zorn',0.),7.),.35))); m['K_Auge']=g.done()
    g=G(D,'M_K_Ohr',shading_model=FOL); c=g.t(t('T_KeilerOhr_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(.8,'ROUGHNESS'); g.p(g.mul(c,g.v(.5,.2,.15)),'SUBSURFACE_COLOR'); g.fade(g.mul(c,.05)); m['K_Ohr']=g.done(); return D,src,m
def vogel():
    D='/Game/Characters/Vogel'; src=root/'Art/Vogel'; t=lambda n,k:tex(D,src,n,k); m={}
    g=G(D,'M_V_Balg'); c=g.t(t('T_Vogel_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(.8,'ROUGHNESS'); g.p(.2,'SPECULAR'); g.fade(g.mul(c,.08)); m['V_Balg']=g.done()
    g=G(D,'M_V_Feder',shading_model=FOL,opacity_mask_clip_value=.42); a=g.t(t('T_VogelFeder_C','C'),'C'); o=g.t(t('T_VogelFeder_ORM','M'),'M'); c=g.mul(a,g.vc()); fr=g.e('Fresnel',exponent=3.,base_reflect_fraction=.02); g.p(g.add(c,g.mul(g.mul(fr,g.v(.02,.10,.11)),g.one(o,'B'))),'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(.35,'SPECULAR'); g.p(g.t(t('T_VogelFeder_N','N'),'N'),'NORMAL')
    g.p(g.mul(c,g.add(g.mul(o,.9,'B'),.15)),'SUBSURFACE_COLOR'); g.fade(g.mul(c,g.add(g.mul(g.mul(o,g.par('Glut',1.),'B'),.38),.07)),a,'A'); m['V_Feder']=g.done()
    g=G(D,'M_V_Schnabel'); c=g.vc(); g.p(c,'BASE_COLOR'); g.p(.32,'ROUGHNESS'); g.fade(g.mul(c,.05)); m['V_Horn']=g.done()
    g=G(D,'M_V_Vogelauge'); c=g.t(t('T_VogelAuge_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(.05,'ROUGHNESS'); g.p(.6,'SPECULAR'); g.fade(g.mul(c,.4)); m['V_Auge']=g.done(); return D,src,m
def waldtier(art,form,feder,haar):
    """Laufvogel and Kleintier, see Laufvogel.py and Kleintier.py. Skin and eye belong to the form, feathers and hair are shared."""
    D='/Game/Characters/'+art; src=root/'Art'/art/form; F=D+'/'+form; t=lambda n,k,d=F:tex(d,src,n,k); m={}; V='L' if art=='Laufvogel' else 'S'; first=form in('Flamme','Hase')
    g=G(F,f'M_{art}_{form}_Haut'); c=g.t(t(f'T_{art}_C','C'),'C'); o=g.t(t(f'T_{art}_ORM','M'),'M'); g.p(c,'BASE_COLOR'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(.3,'SPECULAR'); g.p(g.t(t(f'T_{art}_N','N'),'N'),'NORMAL'); g.fade(g.mul(c,.05)); m[V+'_Haut']=g.done()
    g=G(F,f'M_{art}_{form}_Auge'); c=g.t(t(f'T_{art}Auge_C','C'),'C'); g.p(c,'BASE_COLOR'); g.p(.06,'ROUGHNESS'); g.p(.6,'SPECULAR'); g.fade(g.mul(c,.5 if form=='Fuchs' else .18)); m[V+'_Auge']=g.done()
    if feder:
        n=f'M_{art}_Feder'
        if first:
            g=G(D,n,shading_model=FOL,two_sided=True,opacity_mask_clip_value=.42); a=g.t(t(f'T_{art}Feder_C','C',D),'C'); c=g.mul(a,g.vc()); g.p(c,'BASE_COLOR'); g.p(.62,'ROUGHNESS'); g.p(.28,'SPECULAR'); g.p(g.t(t(f'T_{art}Feder_N','N',D),'N'),'NORMAL'); g.p(g.mul(c,.35),'SUBSURFACE_COLOR'); g.fade(g.mul(c,.05),a,'A'); g.done()
        m[V+'_Feder']=E.load_asset(D+'/'+n)
    n=f'M_{art}_Haar'
    if first: g=G(D,n,shading_model=FOL,two_sided=True,opacity_mask_clip_value=.34); a=g.t(t(f'T_{art}Haar_M','M',D),'M'); c=g.mul(g.vc(),g.add(g.mul(a,.45,'R'),g.add(g.mul(a,.30,'G'),.50))); g.p(c,'BASE_COLOR'); g.p(.66,'ROUGHNESS'); g.p(.22,'SPECULAR'); g.p(g.mul(c,.7),'SUBSURFACE_COLOR'); g.fade(g.mul(c,.06),a,'B'); g.done()
    m[V+'_Haar']=E.load_asset(D+'/'+n)
    if art=='Laufvogel':
        if first: g=G(D,'M_Laufvogel_Horn'); c=g.vc(); g.p(c,'BASE_COLOR'); g.p(.7,'ROUGHNESS'); g.fade(g.mul(c,.05)); g.done()
        m['L_Horn']=E.load_asset(D+'/M_Laufvogel_Horn')
    if form=='Fuchs':
        g=G(D,'M_Kleintier_Leuchte',shading_model=FOL,two_sided=True,opacity_mask_clip_value=.4); a=g.t(t('T_KleintierLeuchte_C','C',D),'C'); e=g.t(t('T_KleintierLeuchte_G','M',D),'M'); c=g.mul(a,g.vc()); g.p(c,'BASE_COLOR'); g.p(.4,'ROUGHNESS'); g.p(g.mul(c,.8),'SUBSURFACE_COLOR'); g.fade(g.mul(g.mul(c,e,'','R'),g.mul(g.par('Glut',1.),3.2)),a,'A'); m['S_Leuchte']=g.done()
    return D,src,m
def mesh(name,D,src,mats):
    u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0'); t=u.AssetImportTask(); ui=u.FbxImportUI(); sk='SK_'+name
    for k,v in dict(import_materials=False,import_textures=False,import_as_skeletal=True,import_mesh=True,import_animations=False,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH).items(): ui.set_editor_property(k,v)
    if E.does_asset_exist(f'{D}/{sk}'): ui.set_editor_property('skeleton',E.load_asset(f'{D}/{sk}').get_editor_property('skeleton'))
    dd=ui.skeletal_mesh_import_data; [dd.set_editor_property(k,v) for k,v in dict(vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,update_skeleton_reference_pose=True).items()]
    [t.set_editor_property(k,v) for k,v in dict(filename=str(src/(sk+'.fbx')),destination_path=D,replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui).items()]; T.import_asset_tasks([t]); o=next(x for x in t.get_objects() if isinstance(x,u.SkeletalMesh)); sl=o.get_editor_property('materials')
    for i,s in enumerate(sl): s.set_editor_property('material_interface',mats[str(s.material_slot_name)]); sl[i]=s
    o.set_editor_property('materials',sl); sub=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem); assert sub.regenerate_lod(o,3,False,False) and u.AshenSetup.tune_detail(o) and sub.regenerate_lod(o,3,True,False); save(o); save(o.get_editor_property('skeleton')); P('MESH',name,o.get_bounds().origin,o.get_bounds().box_extent,[sub.get_num_verts(o,i) for i in range(sub.get_lod_count(o))])
ALLE=[('Keiler',keiler),('Vogel',vogel)]+[('Laufvogel_'+f,lambda f=f:waldtier('Laufvogel',f,True,True)) for f in('Flamme','Hengst','Nebel','Kueken')]+[('Kleintier_'+f,lambda f=f:waldtier('Kleintier',f,f=='Hase',True)) for f in('Hase','Fuchs')]
for name,make in ALLE:
    if '-nur=' in cl and '-nur='+name.lower() not in cl: continue
    D,src,mats=make(); P('STOFFE',name,len(mats))
    if '-stoffe' not in cl: mesh(name,D,src,mats)
P('DONE')
