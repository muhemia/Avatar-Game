"""Imports textures and shapes of the desert and builds the materials. Tools/Wueste/Unreal.ps1 Stoffe [-Extra '-nurstoffe' or '-teile=A1+A2']"""
import unreal as u, json
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert (root/'Tools/Wueste').exists()
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; D='/Game/Wueste'; src=root/'Art/Wueste'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a))); cl=u.SystemLibrary.get_command_line()
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def save(o): assert E.save_loaded_asset(o,False),o
def texture(n,kind):
    p=D+'/Texturen/'+n
    if '-neuebilder' in cl or n=='T_Wueste_M' or not E.does_asset_exist(p): T.import_asset_tasks([put(u.AssetImportTask(),filename=str(src/'Texturen'/(n+'.png')),destination_path=D+'/Texturen',automated=True,save=False,replace_existing=True)])
    x=E.load_asset(p); C=u.TextureCompressionSettings; put(x,srgb=kind=='C',compression_settings={'C':C.TC_DEFAULT,'N':C.TC_NORMALMAP,'M':C.TC_MASKS}[kind]); put(x,srgb=kind=='C'); save(x); return x
class Stoff:
    def __init__(s,name,**kw):
        p=D+'/Stoffe/'+name; s.m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D+'/Stoffe',u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0; put(s.m,**kw)
    def e(s,c,**k): s.i+=1; return put(M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-2400+220*(s.i%9),230*(s.i//9)),**k)
    def link(s,a,b,pin='',o=''): assert M.connect_material_expressions(a,o,b,pin),(pin,o); return b
    def k(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else s.e('Constant3Vector',constant=u.LinearColor(*v,1)) if isinstance(v,tuple) else v
    def op(s,c,a,b,oa='',ob=''): n=s.e(c); s.link(s.k(a),n,'A',oa); s.link(s.k(b),n,'B',ob); return n
    def mul(s,a,b,oa='',ob=''): return s.op('Multiply',a,b,oa,ob)
    def add(s,a,b,oa='',ob=''): return s.op('Add',a,b,oa,ob)
    def sub(s,a,b,oa='',ob=''): return s.op('Subtract',a,b,oa,ob)
    def sat(s,a): return s.link(a,s.e('Saturate'))
    def inv(s,a): return s.link(a,s.e('OneMinus'))
    def abs(s,a): return s.link(a,s.e('Abs'))
    def unit(s,a): return s.link(a,s.e('Normalize'),'VectorInput')
    def pow(s,a,x): n=s.e('Power',const_exponent=float(x)); return s.link(a,n,'Base')
    def join(s,a,b): return s.op('AppendVector',a,b)
    def mix(s,a,b,t): n=s.e('LinearInterpolate'); s.link(s.k(a),n,'A'); s.link(s.k(b),n,'B'); s.link(s.k(t),n,'Alpha'); return n
    def ch(s,a,c): return s.link(a,s.e('ComponentMask',r='r' in c,g='g' in c,b='b' in c,a='a' in c))
    def uv(s,x,y=None): return s.e('TextureCoordinate',u_tiling=x,v_tiling=y or x)
    def tex(s,t,kind,uv=None):
        S=u.MaterialSamplerType; n=s.e('TextureSample',texture=t,sampler_source=u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS,sampler_type={'C':S.SAMPLERTYPE_COLOR,'N':S.SAMPLERTYPE_NORMAL,'M':S.SAMPLERTYPE_MASKS}[kind]); uv and s.link(uv,n,'UVs'); return n
    def out(s,n,prop,o=''): assert M.connect_material_property(s.k(n),o,getattr(u.MaterialProperty,'MP_'+prop)),prop
    def done(s): M.layout_material_expressions(s.m); M.recompile_material(s.m); save(s.m); P('STOFF',s.m.get_name()); return s.m
tx={n:{k:texture('T_%s_%s'%(n,k),'N' if k=='N' else 'C' if k=='C' else 'M') for k in ('C','N','ORM')} for n in ('Sand','Lehm','Fels','Quader')}; karte=texture('T_Wueste_M','M')
FEST=dict(used_with_nanite=True,used_with_instanced_static_meshes=True)
def cliff(g,wp,n,wide=520.,high=430.):
    """Layered rock projected along the world axes, the strata run level through every stone. Returns colour, normal offset, orm."""
    X,Y,Z=(g.ch(wp,c) for c in 'rgb'); w=g.sat(g.mul(g.sub(g.abs(g.ch(n,'r')),g.abs(g.ch(n,'g'))),2.)); w=g.sat(g.add(g.mul(g.sub(g.abs(g.ch(n,'r')),g.abs(g.ch(n,'g'))),2.2),.5)); z=g.mul(Z,1/high); a=g.join(g.mul(X,1/wide),z); b=g.join(g.mul(Y,1/wide),z); t=tx['Fels']
    col=g.mix(g.tex(t['C'],'C',a),g.tex(t['C'],'C',b),w); na=g.tex(t['N'],'N',a); nb=g.tex(t['N'],'N',b); off=g.mix(g.join(g.join(g.ch(na,'r'),0.) if False else g.join(g.ch(na,'r'),g.k(0.)),g.ch(na,'g')),g.join(g.join(g.k(0.),g.ch(nb,'r')),g.ch(nb,'g')),w); orm=g.mix(g.tex(t['ORM'],'M',a),g.tex(t['ORM'],'M',b),w)
    macro=g.tex(tx['Sand']['ORM'],'M',g.mul(g.ch(wp,'rg'),1/3100.)); return g.mul(col,g.add(.72,g.mul(g.ch(macro,'b'),.55))),off,orm
def dunes(g,wp,near=290.):
    """Wind ripples in two sizes. Returns colour, normal offset, orm."""
    q=g.ch(wp,'rg'); t=tx['Sand']; a=g.mul(q,1/near); b=g.mul(q,1/1730.); col=g.mul(g.tex(t['C'],'C',a),g.add(.62,g.mul(g.tex(t['C'],'C',b),.62))); off=g.add(g.mul(g.join(g.ch(g.tex(t['N'],'N',a),'rg'),g.k(0.)),.55),g.mul(g.join(g.ch(g.tex(t['N'],'N',b),'rg'),g.k(0.)),.40)); return g.mul(col,(.98,.94,.90)),off,g.tex(t['ORM'],'M',a)
# ---- natural rock of all walkways, needles and boulders
g=Stoff('M_Fels',tangent_space_normal=False,**FEST); wp=g.e('WorldPosition'); n=g.e('VertexNormalWS'); vc=g.e('VertexColor'); fc,fo,form=cliff(g,wp,n); sc,so,sorm=dunes(g,wp); mask=g.sat(g.mul(g.add(g.add(g.mul(g.ch(n,'b'),1.6),g.mul(g.ch(vc,'r'),.9)),g.add(g.mul(g.ch(form,'b'),-.5),-1.42)),3.2)); fc=g.mul(fc,g.add(.82,g.mul(g.ch(vc,'b'),.34)))
g.out(g.mul(g.mix(fc,sc,mask),g.add(.45,g.mul(g.ch(vc,'g'),.55))),'BASE_COLOR'); g.out(g.unit(g.add(n,g.mix(g.mul(fo,.95),so,mask))),'NORMAL'); g.out(g.mix(g.ch(form,'g'),.88,mask),'ROUGHNESS'); g.out(g.mul(g.ch(vc,'g'),g.ch(form,'r')),'AMBIENT_OCCLUSION'); g.out(.22,'SPECULAR'); fels=g.done()
# ---- masonry of the aqueduct, sand drifts on top
g=Stoff('M_Quader',**FEST); wp=g.e('WorldPosition'); n=g.e('VertexNormalWS'); vc=g.e('VertexColor'); t=tx['Quader']; qc=g.tex(t['C'],'C',g.uv(1.)); qo=g.tex(t['ORM'],'M',g.uv(1.)); sc,so,_=dunes(g,wp); macro=g.tex(tx['Sand']['ORM'],'M',g.mul(g.ch(wp,'rg'),1/2100.)); mask=g.sat(g.mul(g.add(g.add(g.mul(g.ch(n,'b'),1.2),g.mul(g.ch(vc,'r'),1.1)),g.add(g.mul(g.ch(qo,'b'),-.7),-1.02)),3.)); qc=g.mul(qc,g.mul(g.add(.70,g.mul(g.ch(vc,'b'),.45)),g.add(.70,g.mul(g.ch(macro,'b'),.6))))
g.out(g.mul(g.mix(qc,sc,mask),g.add(.4,g.mul(g.ch(vc,'g'),.6))),'BASE_COLOR'); g.out(g.mix(g.tex(t['N'],'N',g.uv(1.)),(0.,0.,1.),g.mul(mask,.8)),'NORMAL'); g.out(g.mix(g.ch(qo,'g'),.88,mask),'ROUGHNESS'); g.out(g.mul(g.ch(vc,'g'),g.ch(qo,'r')),'AMBIENT_OCCLUSION'); g.out(.22,'SPECULAR'); quader=g.done()
# ---- plants: the vertex colour is the colour, UV.y the freedom to sway
g=Stoff('M_Gewaechs',two_sided=True,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,**FEST); c=g.pow(g.e('VertexColor'),2.2); wp=g.e('WorldPosition'); fleck=g.tex(tx['Sand']['ORM'],'M',g.mul(g.ch(wp,'rg'),1/900.)); c=g.mul(c,g.add(.78,g.mul(g.ch(fleck,'b'),.42))); g.out(c,'BASE_COLOR'); g.out(g.mul(c,g.mul(g.ch(g.e('TextureCoordinate'),'g'),.75)),'SUBSURFACE_COLOR'); g.out(.68,'ROUGHNESS'); g.out(.2,'SPECULAR')
sway=g.ch(g.e('TextureCoordinate'),'g'); ph=g.add(g.mul(g.e('Time'),.23),g.mul(g.add(g.ch(wp,'r'),g.ch(wp,'g')),1/2600.)); w1=g.link(ph,g.e('Sine')); w2=g.link(g.add(g.mul(g.e('Time'),.71),g.mul(g.sub(g.ch(wp,'r'),g.ch(wp,'b')),1/310.)),g.e('Sine')); g.out(g.mul(g.mul(g.mul(sway,sway),g.add(g.mul(g.add(w1,.6),7.),g.mul(w2,2.6))),(1.,.45,-.12)),'WORLD_POSITION_OFFSET'); pflanze=g.done()
# ---- ground: ripples, trodden lane, baked clay, green ring, cliffs where it gets steep
g=Stoff('M_Wuestensand',tangent_space_normal=False); wp=g.e('WorldPosition'); q=g.ch(wp,'rg'); n=g.e('VertexNormalWS'); ms=g.tex(karte,'M',g.add(g.mul(q,g.e('Constant2Vector',r=1/(1009*90.),g=1/(505*90.))),.5)); sc,so,sorm=dunes(g,wp); lc=g.tex(tx['Lehm']['C'],'C',g.mul(q,1/360.)); ln=g.tex(tx['Lehm']['N'],'N',g.mul(q,1/360.)); lo=g.tex(tx['Lehm']['ORM'],'M',g.mul(q,1/360.)); fc,fo,form=cliff(g,wp,n,900.,760.)
steil=g.sat(g.mul(g.sub(.83,g.ch(n,'b')),7.)); clay=g.sat(g.mul(g.sub(g.add(g.link(ms,g.e('ComponentMask',r=False,g=False,b=False,a=True),'','RGBA') if False else g.mul(ms,1.,'A'),g.mul(g.ch(sorm,'b'),-.45)),.18),2.6)); lane=g.ch(ms,'r'); grass=g.ch(ms,'g'); wet=g.ch(ms,'b')
boden=g.mix(sc,g.mul(lc,(1.12,.84,.68)),clay); boden=g.mix(boden,g.mul(boden,(.74,.47,.37)),g.mul(lane,.95)); boden=g.mix(boden,g.mul(sc,(.60,.62,.29)),g.mul(grass,.95)); nah=g.sat(g.mul(g.sub(1.5,g.link(g.mul(g.sub(q,g.e('Constant2Vector',r=-4000.,g=0.)),g.e('Constant2Vector',r=1/2400.,g=1/1450.)),g.e('Length'))),2.2)); boden=g.mix(boden,g.mul(sc,(.42,.52,.26)),g.mul(nah,.85)); boden=g.mix(boden,g.mul(sc,(.34,.33,.30)),wet)
g.out(g.mix(boden,fc,steil),'BASE_COLOR'); off=g.mix(so,g.mul(g.join(g.ch(ln,'rg'),g.k(0.)),.9),clay); off=g.mul(off,g.sub(1.,g.mul(g.ch(ms,'r'),.55))); g.out(g.unit(g.add(n,g.mix(off,g.mul(fo,1.1),steil))),'NORMAL'); g.out(g.mix(g.mix(g.mix(.86,g.ch(lo,'g'),clay),.35,wet),g.ch(form,'g'),steil),'ROUGHNESS'); g.out(.2,'SPECULAR'); g.done()
# ---- water of the pond
g=Stoff('M_Oase',blend_mode=u.BlendMode.BLEND_TRANSLUCENT,translucency_lighting_mode=u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,screen_space_reflections=True); q=g.ch(g.e('WorldPosition'),'rg'); tm=g.e('Time'); mv=lambda cm,x,y: g.tex(tx['Sand']['N'],'N',g.add(g.mul(q,1./cm),g.mul(g.join(g.k(x),g.k(y)),tm))); nn=g.add(mv(620.,.011,.006),mv(410.,-.008,.013)); g.out(g.unit(g.mul(nn,(.16,.16,1.))),'NORMAL'); tief=g.e('DepthFade',fade_distance_default=95.,opacity_default=1.); g.out(g.mix((.10,.22,.17),(.006,.075,.085),tief),'BASE_COLOR'); g.out(g.mix(.12,.90,tief),'OPACITY'); g.out(.05,'ROUGHNESS'); g.out(.6,'SPECULAR'); g.done()
holz=E.load_asset('/Game/Leuchtwald/Stoffe/M_Kronenholz'); mats=dict(Fels=fels,Quader=quader,Gewaechs=pflanze,Holz=holz)
if '-nurstoffe' not in cl.lower():
    info={k:(v['mat'],v['solid']) for f in ('Stuecke','Gewaechs') for k,v in json.loads((src/(f+'.json')).read_text()).items()}; part=cl.split('-teile=')[1].split()[0].strip('"').split('+') if '-teile=' in cl else None; names=[n for n in info if part is None or n in part]
    u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0'); tasks=[]
    for n in names:
        ui=put(u.FbxImportUI(),import_materials=False,import_textures=False,import_as_skeletal=False,import_mesh=True,import_animations=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH); put(ui.static_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,generate_lightmap_u_vs=False,auto_generate_collision=False,combine_meshes=True,import_uniform_scale=100.,build_nanite=True)
        tasks.append(put(u.AssetImportTask(),filename=str(src/'Formen'/(n+'.fbx')),destination_path=D+'/Formen',replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui))
    T.import_asset_tasks(tasks)
    for n in names:
        m=E.load_asset(D+'/Formen/'+n); assert m,n; mat,solid=info[n]; ns=m.get_editor_property('nanite_settings'); leaf=mat=='Gewaechs' and not solid
        put(ns,enabled=True,fallback_target=u.NaniteFallbackTarget.PERCENT_TRIANGLES,fallback_percent_triangles=1. if solid and mat!='Gewaechs' else .25 if solid else .08,fallback_relative_error=0.)
        if mat=='Gewaechs': put(ns,shape_preservation=u.NaniteShapePreservation.PRESERVE_AREA)
        m.set_editor_property('nanite_settings',ns); m.set_material(0,mats[mat]); put(m.get_editor_property('body_setup'),collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); save(m); b=m.get_bounding_box(); P('FORM',n,m.get_num_triangles(0),'(%.0f %.0f %.0f) (%.0f %.0f %.0f)'%(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z))
P('DONE')
