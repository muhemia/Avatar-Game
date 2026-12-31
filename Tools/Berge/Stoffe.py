"""Imports textures and pieces of the mountain world and builds their materials. Tools/Berge/Unreal.ps1 Stoffe [-Extra '-nurstoffe' or '-teile=Ga1+Arve_0' or '-nurbilder']"""
import unreal as u, json
from pathlib import Path
root=Path(__file__).resolve().parents[2]; src=root/'Art/Berge'; D='/Game/Berge'; CL=u.SystemLibrary.get_command_line().lower()
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; P=lambda *a:u.log('PROBE '+' '.join(map(str,a))); C=u.TextureCompressionSettings; S=u.MaterialSamplerType
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def save(o): assert E.save_loaded_asset(o,False),o
def texture(n,kind,alpha=False):
    p=D+'/Texturen/'+n
    if '-teile=' in CL and n.lower() not in CL and E.does_asset_exist(p): return E.load_asset(p)
    t=put(u.AssetImportTask(),filename=str(src/'Texturen'/(n+'.png')),destination_path=D+'/Texturen',automated=True,save=False,replace_existing=True); T.import_asset_tasks([t]); x=E.load_asset(p); put(x,srgb=kind=='C',compression_settings={'C':C.TC_DEFAULT,'N':C.TC_NORMALMAP,'M':C.TC_MASKS}[kind]); put(x,srgb=kind=='C')
    if alpha: put(x,do_scale_mips_for_alpha_coverage=True,alpha_coverage_thresholds=u.Vector4(0,0,0,.4))
    save(x); return x
X={n:texture(n,'N' if n.endswith('_N') else 'C' if n.endswith('_C') else 'M',n in('T_Arve_C','T_Kraut_C')) for n in ('T_Fels_C','T_Fels_N','T_Fels_ORM','T_Schnee_N','T_Schnee_M','T_Matte_C','T_Matte_N','T_Matte_ORM','T_Geroell_C','T_Geroell_N','T_Geroell_ORM','T_Berg_M','T_Arve_C','T_Kraut_C')}
class Stoff:
    def __init__(s,name,**kw):
        p=D+'/Stoffe/'+name; s.m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D+'/Stoffe',u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0; put(s.m,**{**dict(used_with_nanite=True,used_with_instanced_static_meshes=True),**kw})
    def e(s,c,**k): s.i+=1; return put(M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-2400+220*(s.i%10),230*(s.i//10)),**k)
    def link(s,a,b,pin='',o=''): assert M.connect_material_expressions(a,o,b,pin),(pin,o); return b
    def k(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else s.e('Constant3Vector',constant=u.LinearColor(*v,1)) if isinstance(v,tuple) else v
    def op(s,c,a,b,oa='',ob=''): n=s.e(c); s.link(s.k(a),n,'A',oa); s.link(s.k(b),n,'B',ob); return n
    def mul(s,a,b,oa='',ob=''): return s.op('Multiply',a,b,oa,ob)
    def add(s,a,b,oa='',ob=''): return s.op('Add',a,b,oa,ob)
    def sub(s,a,b,oa='',ob=''): return s.op('Subtract',a,b,oa,ob)
    def sat(s,a): return s.link(a,s.e('Saturate'))
    def inv(s,a): return s.link(a,s.e('OneMinus'))
    def mix(s,a,b,t): n=s.e('LinearInterpolate'); s.link(s.k(a),n,'A'); s.link(s.k(b),n,'B'); s.link(s.k(t),n,'Alpha'); return n
    def ch(s,a,c): return s.link(a,s.e('ComponentMask',r='r' in c,g='g' in c,b='b' in c,a='a' in c))
    def join(s,a,b): n=s.e('AppendVector'); s.link(a,n,'A'); s.link(b,n,'B'); return n
    def ramp(s,x,a,b): return s.sat(s.mul(s.add(x,-float(a)),1./(b-a)))
    def tex(s,t,uv=None):
        kind='N' if t.endswith('_N') else 'C' if t.endswith('_C') else 'M'; n=s.e('TextureSample',texture=X[t],sampler_type={'C':S.SAMPLERTYPE_COLOR,'N':S.SAMPLERTYPE_NORMAL,'M':S.SAMPLERTYPE_MASKS}[kind],sampler_source=u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); uv and s.link(uv,n,'UVs'); return n
    def out(s,n,prop,o=''): assert M.connect_material_property(s.k(n),o,getattr(u.MaterialProperty,'MP_'+prop)),prop
    def done(s): M.layout_material_expressions(s.m); M.recompile_material(s.m); save(s.m); P('STOFF',s.m.get_name()); return s.m
class Gestein:
    """World space rock, snow, meadow and scree, shared by terrain and pieces, so that no seam shows where they meet."""
    def __init__(q,g):
        q.g=g; q.wp=g.e('WorldPosition'); q.n=g.e('VertexNormalWS'); q.x,q.y,q.z=(g.ch(q.wp,c) for c in 'rgb'); a=g.link(q.n,g.e('Abs')); ax,ay=g.ch(a,'r'),g.ch(a,'g'); q.up=g.ch(q.n,'b'); q.side=g.sat(g.add(g.mul(g.sub(ax,ay),2.6),.5)); q.flat=g.ramp(q.up,.70,.88); q.xy=g.ch(q.wp,'rg'); q.a=g.join(q.y,q.z); q.b=g.join(q.x,q.z)
    def top(q,t,cm): return q.g.tex(t,q.g.mul(q.xy,1./cm))
    def wall(q,t,cm): g=q.g; return g.mix(g.tex(t,g.mul(q.b,1./cm)),g.tex(t,g.mul(q.a,1./cm)),q.side)
    def bump(q,t,cm,wall):
        """Detail of a normal map as an offset in world space."""
        g=q.g
        if not wall: n=q.top(t,cm); return g.join(g.ch(n,'rg'),g.k(0.))
        a=g.tex(t,g.mul(q.a,1./cm)); b=g.tex(t,g.mul(q.b,1./cm)); va=g.join(g.k(0.),g.ch(a,'rg')); vb=g.join(g.join(g.ch(b,'r'),g.k(0.)),g.ch(b,'g')); return g.mix(vb,va,q.side)
    def rock(q):
        g=q.g; depth=g.ramp(g.e('PixelDepth'),1800.,6500.); c=g.mix(q.wall('T_Fels_C',420),q.wall('T_Fels_C',1730),depth); far=g.ch(q.wall('T_Fels_C',2300),'g'); c=g.mul(c,g.add(.42,g.mul(far,1.35))); orm=q.wall('T_Fels_ORM',420); band=g.link(g.mul(g.add(q.z,g.mul(g.ch(q.top('T_Schnee_M',3100),'b'),420.)),.0052),g.e('Sine')); c=g.mul(c,g.mix((.80,.80,.90),(1.12,1.04,1.02),g.add(.5,g.mul(band,.5)))); return c,g.add(g.mul(q.bump('T_Fels_N',420,True),g.mix(1.25,.25,depth)),g.mul(q.bump('T_Fels_N',1730,True),1.0)),orm
    def snowline(q): g=q.g; return g.ramp(g.add(q.z,g.mul(g.add(g.ch(q.top('T_Schnee_M',2700),'b'),-.5),1900.)),1500.,2500.)
SNOW=(.80,.83,.93)
# ---- terrain
g=Stoff('M_Berggrund',tangent_space_normal=False); q=Gestein(g); c,b,orm=q.rock(); ms=g.tex('T_Berg_M',g.add(g.mul(q.xy,1./45360.),.5)); big=g.ch(q.top('T_Schnee_M',1900),'b'); ger=q.top('T_Geroell_C',260); gm=q.top('T_Geroell_ORM',260); mat=g.mul(q.top('T_Matte_C',210),g.add(.62,g.mul(g.ch(q.top('T_Matte_ORM',1170),'b'),.9))); mm=q.top('T_Matte_ORM',210)
wiese=g.sat(g.mul(g.add(g.add(g.mul(ms,1.3,'G'),g.mul(mm,.55,'B')),-.72),2.8)); boden=g.mix(g.mul(ger,(.74,.72,.78)),mat,wiese); weg=g.sat(g.mul(g.add(g.add(g.ch(ms,'r'),g.mul(g.ch(gm,'b'),.6)),-.62),2.4)); boden=g.mix(boden,g.mul(ger,(.96,.88,.84)),weg); nass=g.ch(ms,'b'); boden=g.mul(boden,g.mix(1.,.42,nass)); fl=g.sat(g.add(q.flat,g.mul(g.add(big,-.5),.35))); col=g.mix(c,boden,fl)
schnee=g.sat(g.mul(g.add(g.mul(q.snowline(),g.add(.02,g.mul(g.ramp(q.up,.55,.80),1.35))),g.mul(g.add(g.ch(orm,'b'),-.75),.55)),1.5)); schnee=g.mul(schnee,g.sub(1.,g.mul(weg,.55))); g.out(g.mix(col,SNOW,schnee),'BASE_COLOR')
bb=g.mix(g.mul(q.bump('T_Geroell_N',260,False),.9),g.mul(q.bump('T_Matte_N',210,False),.8),g.mul(wiese,g.inv(weg))); bump=g.mix(g.mix(b,bb,fl),g.mul(q.bump('T_Schnee_N',540,False),.55),schnee); g.out(g.link(g.add(q.n,bump),g.e('Normalize'),'VectorInput'),'NORMAL'); g.out(g.mix(g.mix(.84,.28,nass),.52,schnee),'ROUGHNESS'); g.out(.3,'SPECULAR'); g.done()
# ---- pieces: red vertex colour asks for growth on top, moss in the valley and snow above
g=Stoff('M_Fels',tangent_space_normal=False); q=Gestein(g); c,b,orm=q.rock(); vc=g.e('VertexColor'); mm=q.top('T_Matte_ORM',190); mat=g.mul(q.top('T_Matte_C',190),(.92,.95,.98)); auf=g.sat(g.mul(g.add(g.add(g.mul(g.mul(vc,g.ramp(q.up,.45,.80),'R'),1.25),g.mul(g.ch(mm,'b'),.45)),-.70),3.)); sn=q.snowline(); schnee=g.sat(g.mul(g.add(g.mul(g.mul(sn,g.ramp(q.up,.42,.75)),1.5),g.mul(g.add(g.ch(orm,'b'),-.8),.4)),1.6)); col=g.mix(c,g.mix(g.mul(q.top('T_Geroell_C',240),(.9,.86,.92)),mat,g.ramp(g.ch(vc,'r'),.35,.7)),auf); col=g.mix(col,SNOW,schnee); g.out(g.mul(col,g.add(.35,g.mul(vc,.65,'G'))),'BASE_COLOR'); g.out(g.mul(col,(.012,.011,.018)),'EMISSIVE_COLOR')
bump=g.mix(g.mix(b,g.mul(q.bump('T_Matte_N',190,False),.7),auf),g.mul(q.bump('T_Schnee_N',540,False),.5),schnee); g.out(g.link(g.add(q.n,bump),g.e('Normalize'),'VectorInput'),'NORMAL'); g.out(g.mix(g.mix(g.ch(orm,'g'),.9,auf),.5,schnee),'ROUGHNESS'); g.out(g.mul(g.ch(vc,'g'),g.ch(orm,'r')),'AMBIENT_OCCLUSION'); g.out(.32,'SPECULAR'); fels=g.done()
# ---- the far range: same colours, few samples
g=Stoff('M_Ferne',tangent_space_normal=False); q=Gestein(g); n=g.mul(q.bump('T_Fels_N',9000,True),1.6); nn=g.link(g.add(q.n,n),g.e('Normalize'),'VectorInput'); c=g.mul(q.wall('T_Fels_C',7000),(.62,.62,.74)); s=g.mul(g.ramp(g.add(q.z,g.mul(g.ch(q.top('T_Schnee_M',14000),'b'),5000.)),2500.,9500.),g.ramp(g.ch(nn,'b'),.24,.50)); g.out(g.mix(c,SNOW,s),'BASE_COLOR'); g.out(nn,'NORMAL'); g.out(.8,'ROUGHNESS'); g.out(.2,'SPECULAR'); ferne=g.done()
# ---- plants
LAUB=dict(blend_mode=u.BlendMode.BLEND_MASKED,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,two_sided=True,opacity_mask_clip_value=.38)
def wind(g,strength,vc):
    t=g.e('Time'); wp=g.e('WorldPosition'); s=g.link(g.add(g.mul(g.add(g.ch(wp,'r'),g.ch(wp,'g')),.0042),g.mul(t,.23)),g.e('Sine')); s2=g.link(g.add(g.mul(g.ch(wp,'r'),.021),g.mul(t,.61)),g.e('Sine')); return g.mul(g.mul(g.add(s,g.mul(s2,.35)),strength),(1.,.55,.05))
g=Stoff('M_Arve',**LAUB); vc=g.e('VertexColor'); a=g.tex('T_Arve_C',g.e('TextureCoordinate')); z=g.ch(g.e('WorldPosition'),'b'); up=g.ch(g.e('PixelNormalWS'),'b'); c=g.mul(a,g.add(.50,g.mul(vc,1.05,'G'))); c=g.mul(c,g.mix((1.55,2.05,1.75),(1.95,1.75,2.05),g.ch(vc,'b'))); s=g.mul(g.ramp(z,900.,2300.),g.ramp(g.ch(vc,'g'),.55,.95)); c=g.mix(c,SNOW,g.mul(s,.62)); g.out(c,'BASE_COLOR'); g.out(g.mul(c,.38),'SUBSURFACE_COLOR'); g.out(a,'OPACITY_MASK','A'); g.out(.78,'ROUGHNESS'); g.out(.15,'SPECULAR'); g.out(wind(g,g.mul(g.ch(vc,'g'),3.2),vc),'WORLD_POSITION_OFFSET'); arve=g.done()
g=Stoff('M_Kraut',**LAUB); vc=g.e('VertexColor'); a=g.tex('T_Kraut_C',g.e('TextureCoordinate')); c=g.mul(a,g.mul(g.add(.45,g.mul(vc,.75,'G')),g.mix((.82,.98,1.06),(1.18,1.04,.86),g.ch(vc,'b')))); g.out(c,'BASE_COLOR'); g.out(g.mul(c,.55),'SUBSURFACE_COLOR'); g.out(a,'OPACITY_MASK','A'); g.out(.8,'ROUGHNESS'); g.out(.12,'SPECULAR'); g.out(wind(g,g.mul(g.sat(g.mul(g.add(g.ch(vc,'g'),-.55),2.2)),5.),vc),'WORLD_POSITION_OFFSET'); kraut=g.done()
# ---- crystals
def kristall(name,tief,hell,glut,power):
    g=Stoff(name); vc=g.e('VertexColor'); q=Gestein(g); fr=g.e('Fresnel',exponent=2.6,base_reflect_fraction=.05); t=g.ch(vc,'g'); wolke=g.ch(q.wall('T_Schnee_M',130),'b'); c=g.mix(g.k(tief),g.k(hell),g.sat(g.add(g.mul(t,.8),g.mul(g.add(wolke,-.5),.9)))); g.out(c,'BASE_COLOR'); e=g.mul(g.mul(g.k(glut),g.add(g.mul(g.mul(t,t),.75),g.mul(fr,.9))),g.add(.45,g.mul(wolke,1.1))); g.out(g.mul(e,g.e('ScalarParameter',parameter_name='Glut',default_value=power)),'EMISSIVE_COLOR'); g.out(g.mix(.10,.30,wolke),'ROUGHNESS'); g.out(.75,'SPECULAR'); return g.done()
krist=kristall('M_Kristall',(.030,.008,.09),(.24,.10,.55),(.42,.13,1.25),.75); kristall('M_KristallGold',(.22,.10,.02),(.80,.52,.18),(1.3,.62,.14),.9)
WAHL=dict(Fels=fels,Arve=arve,Kraut=kraut,Kristall=krist,Ferne=ferne)
if '-nurstoffe' not in CL and '-nurbilder' not in CL:
    alle={**json.loads((src/'Stuecke.json').read_text()),**json.loads((src/'Natur.json').read_text())}; part=CL.split('-teile=')[1].split()[0].strip('"').split('+') if '-teile=' in CL else None; names=[n for n in alle if part is None or n.lower() in part]
    u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0'); tasks=[]
    for n in names:
        ui=put(u.FbxImportUI(),import_materials=False,import_textures=False,import_as_skeletal=False,import_mesh=True,import_animations=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH); put(ui.static_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,generate_lightmap_u_vs=False,auto_generate_collision=False,combine_meshes=True,import_uniform_scale=100.,build_nanite=True)
        tasks.append(put(u.AssetImportTask(),filename=str(src/'Formen'/(n+'.fbx')),destination_path=D+'/Formen',replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui))
    T.import_asset_tasks(tasks)
    for n in names:
        m=E.load_asset(D+'/Formen/'+n); assert m,n; mat=alle[n]['mat']; ns=m.get_editor_property('nanite_settings')
        # The collision comes from the fallback mesh: complete for everything that is run or climbed on.
        soll=1. if mat=='Fels' and n not in('Schrofen_0','Schrofen_1','Schrofen_2') else .45 if mat=='Fels' else 1. if mat in('Kristall','Kraut') else .3; keep=dict(shape_preservation=u.NaniteShapePreservation.PRESERVE_AREA) if mat in('Arve','Kraut') and hasattr(u,'NaniteShapePreservation') else {}
        try: put(ns,enabled=True,fallback_target=u.NaniteFallbackTarget.PERCENT_TRIANGLES,fallback_percent_triangles=soll,fallback_relative_error=0.,**keep)
        except Exception as x: put(ns,enabled=True,fallback_target=u.NaniteFallbackTarget.PERCENT_TRIANGLES,fallback_percent_triangles=soll,fallback_relative_error=0.); P('OHNE FORMERHALT',n)
        m.set_editor_property('nanite_settings',ns); m.set_material(0,WAHL[mat]); put(m.get_editor_property('body_setup'),collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); save(m); b=m.get_bounding_box(); P('FORM',n,m.get_num_triangles(0),'(%.0f %.0f %.0f) (%.0f %.0f %.0f)'%(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z))
P('DONE')
