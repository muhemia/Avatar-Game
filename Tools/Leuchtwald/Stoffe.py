"""Imports the own textures and wood pieces and builds their materials. Tools/Leuchtwald/Unreal.ps1 Stoffe [-Extra '-nurstoffe' or '-teile=M1+M2']"""
import unreal as u, json
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge')
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; D='/Game/Leuchtwald'; src=root/'Art/Leuchtwald'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def save(o): assert E.save_loaded_asset(o,False),o
def texture(n,kind):
    t=put(u.AssetImportTask(),filename=str(src/'Texturen'/(n+'.png')),destination_path=D+'/Texturen',automated=True,save=False,replace_existing=True); T.import_asset_tasks([t]); x=E.load_asset(D+'/Texturen/'+n); C=u.TextureCompressionSettings
    put(x,srgb=kind=='C',compression_settings={'C':C.TC_DEFAULT,'N':C.TC_NORMALMAP,'M':C.TC_MASKS}[kind]); put(x,srgb=kind=='C'); save(x); return x
old=lambda n: E.load_asset('/Game/Mondhain/Texturen/'+n)
class Stoff:
    def __init__(s,name,**kw):
        p=D+'/Stoffe/'+name; s.m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D+'/Stoffe',u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0; put(s.m,used_with_nanite=True,used_with_instanced_static_meshes=True,**kw)
    def e(s,c,**k): s.i+=1; return put(M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-2200+220*(s.i%9),230*(s.i//9)),**k)
    def link(s,a,b,pin='',o=''): assert M.connect_material_expressions(a,o,b,pin),(pin,o); return b
    def k(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else s.e('Constant3Vector',constant=u.LinearColor(*v,1)) if isinstance(v,tuple) else v
    def op(s,c,a,b,oa='',ob=''): n=s.e(c); s.link(s.k(a),n,'A',oa); s.link(s.k(b),n,'B',ob); return n
    def mul(s,a,b,oa='',ob=''): return s.op('Multiply',a,b,oa,ob)
    def add(s,a,b,oa='',ob=''): return s.op('Add',a,b,oa,ob)
    def sub(s,a,b,oa='',ob=''): return s.op('Subtract',a,b,oa,ob)
    def sat(s,a): return s.link(a,s.e('Saturate'))
    def inv(s,a): return s.link(a,s.e('OneMinus'))
    def mix(s,a,b,t): n=s.e('LinearInterpolate'); s.link(s.k(a),n,'A'); s.link(s.k(b),n,'B'); s.link(s.k(t),n,'Alpha'); return n
    def ch(s,a,c): return s.link(a,s.e('ComponentMask',r='r' in c,g='g' in c,b='b' in c,a=False))
    def uv(s,x,y=None): return s.e('TextureCoordinate',u_tiling=x,v_tiling=y or x)
    def tex(s,t,kind,uv=None):
        S=u.MaterialSamplerType; n=s.e('TextureSample',texture=t,sampler_type={'C':S.SAMPLERTYPE_COLOR,'N':S.SAMPLERTYPE_NORMAL,'M':S.SAMPLERTYPE_MASKS}[kind]); uv and s.link(uv,n,'UVs'); return n
    def out(s,n,prop,o=''): assert M.connect_material_property(n,o,getattr(u.MaterialProperty,'MP_'+prop)),prop
    def done(s): M.layout_material_expressions(s.m); M.recompile_material(s.m); save(s.m); P('STOFF',s.m.get_name()); return s.m
moos={k:texture('T_Moos_'+k,'N' if k=='N' else 'C' if k=='C' else 'M') for k in ('C','N','ORM')}; boden=texture('T_Boden_M','M')
# ---- wood of all playable pieces: bark, moss where the vertex colour asks for it
g=Stoff('M_Kronenholz'); vc=g.e('VertexColor'); a=g.tex(old('metasequoia_bark_diff_2k'),'C',g.uv(1.)); b=g.tex(old('jacaranda_tree_trunk_diff_2k'),'C',g.uv(.5)); gross=g.tex(old('metasequoia_bark_diff_2k'),'C',g.uv(.23)); lum=g.ch(a,'g')
bark=g.mul(g.mix(a,b,.35),g.mul(g.add(.45,g.mul(gross,1.9)),(1.85,1.62,1.5))); bark=g.mul(bark,g.add(.72,g.mul(vc,.5,'B')))
mc=g.tex(moos['C'],'C',g.uv(2.3)); mm=g.tex(moos['ORM'],'M',g.uv(2.3)); mask=g.sat(g.mul(g.add(g.sub(g.add(g.mul(vc,1.35,'R'),g.mul(mm,.55,'B')),.78),g.mul(lum,-.35)),3.2))
# fine bark up close, deep furrows, pale lichen in patches
fein=g.tex(old('metasequoia_bark_diff_2k'),'C',g.uv(3.7,2.9)); furche=g.sat(g.mul(g.add(lum,-.015),9.)); flechte=g.sat(g.mul(g.sub(g.mul(g.tex(moos['ORM'],'M',g.uv(.37)),g.tex(moos['ORM'],'M',g.uv(1.9)),'B','B'),.30),5.))
bark=g.mul(g.mul(bark,g.add(.72,g.mul(g.ch(fein,'g'),4.4))),g.add(.60,g.mul(furche,.70))); bark=g.mix(bark,(.17,.20,.19),g.mul(flechte,.42))
mg=g.tex(moos['ORM'],'M',g.uv(.31)); mc=g.mul(mc,g.add(.35,g.mul(mg,1.75,'B'))); col=g.mix(bark,g.mul(mc,(1.35,1.22,1.22)),mask); g.out(g.mul(g.mul(col,(.7,.85,1.0)),.030),'EMISSIVE_COLOR'); g.out(g.mul(col,g.add(.25,g.mul(vc,.75,'G'))),'BASE_COLOR'); nb=g.tex(old('metasequoia_bark_nor_gl_2k'),'N',g.uv(1.)); nm=g.tex(moos['N'],'N',g.uv(2.3)); nf=g.tex(old('metasequoia_bark_nor_gl_2k'),'N',g.uv(3.7,2.9)); nb=g.link(g.add(g.mul(nb,(1.5,1.5,1.)),g.mul(nf,(.8,.8,0.))),g.e('Normalize'),'VectorInput'); g.out(g.mix(nb,nm,mask),'NORMAL')
g.out(g.mix(g.add(.42,g.mul(g.tex(old('metasequoia_bark_rough_2k'),'M',g.uv(1.)),.5,'R')),g.ch(mm,'g'),mask),'ROUGHNESS'); g.out(g.ch(vc,'g'),'AMBIENT_OCCLUSION'); g.out(g.k(.3),'SPECULAR'); holz=g.done()
# ---- forest floor: leaves, moss, worn path and wet shore from the mask of the map
g=Stoff('M_Waldgrund'); wp=g.ch(g.e('WorldPosition'),'rg'); uv=lambda cm: g.mul(wp,1./cm); ms=g.tex(boden,'M',g.add(g.mul(wp,1./60480.),.5)); laub=g.tex(old('forest_leaves_02_diffuse_1k'),'C',uv(230)); laub2=g.tex(old('forest_leaves_02_diffuse_1k'),'C',uv(910)); kies=g.tex(old('river_small_rocks_diff_1k'),'C',uv(260)); mc=g.tex(moos['C'],'C',uv(150)); mm=g.tex(moos['ORM'],'M',uv(150)); mc2=g.tex(moos['ORM'],'M',uv(1370))
moosig=g.sat(g.mul(g.add(g.sub(g.add(g.mul(ms,1.1,'G'),g.mul(mm,.6,'B')),.80),g.mul(mc2,.25,'B')),3.)); erde=g.mul(g.mul(laub,g.add(.35,g.mul(laub2,1.3))),(.56,.56,.66)); weg=g.sat(g.mul(g.sub(g.add(g.ch(ms,'r'),g.mul(g.ch(laub,'g'),.7)),.55),2.2))
c=g.mix(g.mix(erde,g.mul(mc,(.95,1.0,1.02)),moosig),g.mul(laub,(.50,.43,.42)),weg); nass=g.ch(ms,'b'); c=g.mix(c,g.mul(kies,(.34,.38,.46)),g.sat(g.mul(nass,1.25))); g.out(c,'BASE_COLOR')
n=g.mix(g.tex(old('forest_leaves_02_nor_gl_1k'),'N',uv(230)),g.tex(moos['N'],'N',uv(150)),moosig); g.out(g.mix(n,g.tex(old('river_small_rocks_nor_gl_1k'),'N',uv(260)),g.sat(g.mul(nass,1.25))),'NORMAL'); g.out(g.mix(g.mix(.82,.9,moosig),.24,nass),'ROUGHNESS'); g.out(g.k(.3),'SPECULAR'); g.done()
# ---- upper side of the steps readable in the dark: violet top, golden gills and rim
g=Stoff('M_Kappe',two_sided=False); t=g.uv(1.); v=g.inv(g.ch(t,'g')); w=g.ch(t,'r'); fleck=g.tex(old('metasequoia_bark_diff_2k'),'C',g.uv(6.,1.)); fold=g.add(.62,g.mul(g.link(g.mul(w,96.),g.e('Cosine')),.36)); rand=lambda c,b: g.sat(g.inv(g.mul(g.link(g.sub(v,c),g.e('Abs')),1./b))); oben=g.sat(g.mul(g.sub(v,.5),22.))
c=g.mix((.62,.30,.10),g.mix((.30,.12,.22),(.13,.05,.17),g.sat(g.mul(g.sub(v,.55),2.6))),oben); g.out(g.mul(c,g.add(.55,g.mul(fleck,1.6))),'BASE_COLOR'); glow=g.add(g.mul(g.mul(g.mul(fold,rand(.27,.25)),g.inv(oben)),(1.15,.40,.07)),g.mul(rand(.495,.045),(1.7,.72,.14))); g.out(g.mul(glow,g.e('ScalarParameter',parameter_name='Glut',default_value=1.)),'EMISSIVE_COLOR'); g.out(g.k(.55),'ROUGHNESS'); kappe=g.done()
# ---- meadow grass: colour from root to tip, waves in the wind
g=Stoff('M_Gras',two_sided=True,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); vc=g.e('VertexColor'); wp=g.ch(g.e('WorldPosition'),'rg'); gross=g.tex(moos['ORM'],'M',g.mul(wp,1./2300.))
spitze=g.mix((.30,.34,.10),(.52,.40,.15),g.sat(g.mul(g.add(g.mul(vc,.6,'B'),g.mul(gross,.9,'B')),.8))); c=g.mul(g.mix((.035,.070,.030),spitze,g.ch(vc,'r')),g.add(.35,g.mul(vc,.65,'G'))); g.out(c,'BASE_COLOR'); g.out(g.mul(c,.75),'SUBSURFACE_COLOR'); g.out(g.k(.72),'ROUGHNESS'); g.out(g.k(.2),'SPECULAR')
zeit=g.e('Time'); lauf=g.add(g.mul(g.ch(wp,'r'),.0031),g.mul(g.ch(wp,'g'),.0021)); welle=g.link(g.add(g.mul(zeit,.22),g.mul(lauf,.4)),g.e('Sine')); klein=g.link(g.add(g.mul(zeit,.9),g.mul(lauf,2.6)),g.e('Sine')); hub=g.mul(g.mul(vc,vc,'R','R'),g.add(g.mul(welle,11.),g.mul(klein,3.5))); g.out(g.mul((.85,.5,-.12),hub),'WORLD_POSITION_OFFSET'); gras=g.done()
if '-nurstoffe' not in u.SystemLibrary.get_command_line().lower():
    u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0'); tasks=[]; names=[p.stem for p in sorted((src/'Formen').glob('*.fbx'))]; cl=u.SystemLibrary.get_command_line(); part=cl.split('-teile=')[1].split()[0].strip('"').split('+') if '-teile=' in cl else None; names=[n for n in names if part is None or n in part]
    for n in names:
        ui=put(u.FbxImportUI(),import_materials=False,import_textures=False,import_as_skeletal=False,import_mesh=True,import_animations=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH); put(ui.static_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,generate_lightmap_u_vs=False,auto_generate_collision=False,combine_meshes=True,import_uniform_scale=100.,build_nanite=n!='Stammhuelle')
        tasks.append(put(u.AssetImportTask(),filename=str(src/'Formen'/(n+'.fbx')),destination_path=D+'/Formen',replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui))
    T.import_asset_tasks(tasks)
    for n in names:
        m=E.load_asset(D+'/Formen/'+n); assert m,n; ns=m.get_editor_property('nanite_settings')
        # The collision is taken from the fallback mesh. Keep it complete for everything that can be touched.
        soll=.12 if n.endswith('_Z') else .35 if n=='Gras' else 1.; stoff=kappe if n=='Kappe' else gras if n=='Gras' else holz
        if abs(ns.get_editor_property('fallback_percent_triangles')-soll)>.001 or ns.enabled!=(n!='Stammhuelle') or ns.get_editor_property('fallback_target')!=u.NaniteFallbackTarget.PERCENT_TRIANGLES: put(ns,enabled=n!='Stammhuelle',fallback_target=u.NaniteFallbackTarget.PERCENT_TRIANGLES,fallback_percent_triangles=soll,fallback_relative_error=0.); m.set_editor_property('nanite_settings',ns)
        if m.get_material(0)!=stoff: m.set_material(0,stoff)
        put(m.get_editor_property('body_setup'),collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); save(m)
        b=m.get_bounding_box(); P('FORM',n,m.get_num_triangles(0),'(%.0f %.0f %.0f) (%.0f %.0f %.0f)'%(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z))
P('DONE')
