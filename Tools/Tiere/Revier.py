"""Puts the hunting grounds into the forest: perch trees with the flight route, wallow and rubbing trunks for the boar.
Tools/Tiere/Unreal.ps1 Revier [-Extra '-formen'] Only touches the folder "Tiere" and the habitat settings, so it is safe after manual edits.
Run it again after Tools/Leuchtwald/Neu.ps1. Heights come from Plan.py, like the map itself."""
import unreal as u, json, math, sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge')
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; V=u.Vector; D='/Game/Tiere'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def rot(yaw): return u.Rotator(roll=0,pitch=0,yaw=yaw)
src=root/'Art/Tiere'; names=['Sitzbaum','Reibestamm','Suhle']; bark=E.load_asset('/Game/Leuchtwald/Stoffe/M_Kronenholz')
if '-formen' in u.SystemLibrary.get_command_line().lower() or not E.does_asset_exist(D+'/Suhle'):
    u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'Interchange.FeatureFlags.Import.FBX 0'); tasks=[]
    for n in names:
        ui=put(u.FbxImportUI(),import_materials=False,import_textures=False,import_as_skeletal=False,import_mesh=True,import_animations=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH); put(ui.static_mesh_import_data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS,generate_lightmap_u_vs=False,auto_generate_collision=False,combine_meshes=True)
        tasks.append(put(u.AssetImportTask(),filename=str(src/(n+'.fbx')),destination_path=D,replace_existing=True,replace_existing_settings=True,automated=True,save=False,factory=u.FbxFactory(),options=ui))
    T.import_asset_tasks(tasks); p=D+'/M_Suhle'; m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('M_Suhle',D,u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(m); e=lambda c,**k:put(M.create_material_expression(m,getattr(u,'MaterialExpression'+c),0,0),**k); L=lambda a,b,pin='',o='':M.connect_material_expressions(a,o,b,pin); vc=e('VertexColor'); tx=e('TextureSample',texture=E.load_asset('/Game/Mondhain/Texturen/forest_leaves_02_diffuse_1k')); nt=e('TextureSample',texture=E.load_asset('/Game/Mondhain/Texturen/river_small_rocks_nor_gl_1k'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    dry=e('Multiply'); L(tx,dry,'A'); L(e('Constant3Vector',constant=u.LinearColor(.50,.36,.27,1)),dry,'B'); mixc=e('LinearInterpolate'); L(dry,mixc,'A'); L(e('Constant3Vector',constant=u.LinearColor(.020,.013,.009,1)),mixc,'B'); L(vc,mixc,'Alpha','R'); ro=e('LinearInterpolate',const_a=.85,const_b=.10); L(vc,ro,'Alpha','R'); no=e('LinearInterpolate'); L(nt,no,'A'); L(e('Constant3Vector',constant=u.LinearColor(0,0,1,1)),no,'B'); L(vc,no,'Alpha','R'); MP=u.MaterialProperty
    for a,b in((mixc,MP.MP_BASE_COLOR),(ro,MP.MP_ROUGHNESS),(no,MP.MP_NORMAL)): assert M.connect_material_property(a,'',b)
    M.recompile_material(m); E.save_loaded_asset(m,False)
    for n in names:
        x=E.load_asset(D+'/'+n); x.set_material(0,m if n=='Suhle' else bark); put(x.get_editor_property('body_setup'),collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); E.save_loaded_asset(x,False); b=x.get_bounding_box(); P('FORM',n,b.min,b.max)
sys.path.insert(0,str(root/'Tools/Leuchtwald'))
heights=json.loads((root/'Art/Leuchtwald/Karte.json').read_text()); N=heights['size']; H=heights['heights']; cell=heights['cell']
def hz(x,y):
    """height of the landscape grid"""
    fx=x/cell+(N-1)/2; fy=y/cell+(N-1)/2; i,j=int(fx),int(fy); a,b=fx-i,fy-j; h=lambda i,j:H[j*N+i]; return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
sx,sy,sz=json.loads((src/'Sitz.json').read_text())
# perch: trunk x, y, height of the resting branch, the walkway point it faces, seconds of rest
PERCH=[((3150,1500),1480,(3100,190),15.),((6450,-900),1420,(4680,-1300),13.),((900,-4850),800,(700,-3950),14.),((-1500,1350),1650,(-1900,560),16.)]
VIA=[[(4800,1500,1950)],[(5600,-3400,1750),(3300,-5200,1500)],[(-1400,-3700,1650),(-3300,-1800,1800),(-3000,700,1950)],[(300,2700,2000),(1900,2700,1950)]]
WALLOW=(-7600,-6000); TERRITORY=[WALLOW,(-6500,-5400),(-6900,-4600),(-8250,-5350),(-8800,-5250)]; RUB=[(-7050,-5150,1.05,30),(-7000,-6250,.95,200),(-7900,-5500,.9,110),(-6250,-4850,1.1,300)]
W=u.EditorLoadingAndSavingUtils; assert W.load_map('/Game/Maps/Leuchtwald'); A=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in A.get_all_level_actors():
    if str(a.get_folder_path())=='Tiere': A.destroy_actor(a)
def mesh(n,label,x,y,z,yaw,s,solid=True):
    a=A.spawn_actor_from_class(u.StaticMeshActor,V(x,y,z),rot(yaw)); a.set_actor_label(label); a.set_folder_path('Tiere'); c=a.static_mesh_component; c.set_static_mesh(E.load_asset(D+'/'+n)); a.set_actor_scale3d(V(s,s,s)); c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); return a
stops=[]
def stop(x,y,z,rest=0.): stops.append(put(u.FlightStop(),destination=V(x,y,z),rest=rest))
for k,((x,y),top,(tx,ty),rest) in enumerate(PERCH):
    g=hz(x,y); s=(top-g)/sz; yaw=math.degrees(math.atan2(ty-y,tx-x)); c,q=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); mesh('Sitzbaum','Sitzbaum %d'%(k+1),x,y,g,yaw,s); px,py=x+(sx*c-sy*q)*s,y+(sx*q+sy*c)*s
    # comes in along the branch, leaves over it; the claws reach 25 cm below the body
    stop(px+c*900,py+q*900,top+330); stop(px+c*330,py+q*330,top+120); stop(px,py,top+25,rest); stop(px+c*420,py+q*420,top+210); P('SITZ',k+1,round(px),round(py),top,'scale %.2f'%s)
    for v in VIA[k]: stop(*v)
mesh('Suhle','Suhle',*WALLOW,hz(*WALLOW)+1,35,1.,False)
for k,(x,y,s,yaw) in enumerate(RUB): mesh('Reibestamm','Reibestamm %d'%(k+1),x,y,hz(x,y),yaw,s)
def glow(x,y,up,power,radius,c,fog=.10):
    l=A.spawn_actor_from_class(u.PointLight,V(x,y,hz(x,y)+up)); l.set_folder_path('Tiere'); l.set_actor_label('Schein Revier'); q=l.light_component; q.set_mobility(u.ComponentMobility.MOVABLE); put(q,use_inverse_squared_falloff=False,intensity=power,attenuation_radius=radius,light_falloff_exponent=2.,cast_shadows=False,light_color=u.Color(r=c[0],g=c[1],b=c[2],a=255),volumetric_scattering_intensity=fog,max_draw_distance=9000.,max_distance_fade_range=1800.)
# the fight needs light: moonlit fill over the territory, warm calyx flowers round the wallow and at the trunks
for x,y in((-7600,-5500),(-6700,-5000),(-8500,-5200),(-6900,-6000),(-7500,-4600),(-6700,-7000),(-7700,-6900)): glow(x,y,620,2.7,1900,(150,185,255),.04)
kelch=E.load_asset('/Game/Mondhain/Formen/Kelch')
for k,(x,y,a0) in enumerate([(-7600,-6000,20),(-7050,-5150,200),(-7900,-5500,120),(-6250,-4850,300)]):
    for j in range(5 if k==0 else 3):
        a=math.radians(a0+j*61); r=440 if k==0 else 300; px,py=x+math.cos(a)*r,y+math.sin(a)*r; o=A.spawn_actor_from_class(u.StaticMeshActor,V(px,py,hz(px,py)-5),rot(j*77)); o.set_folder_path('Tiere'); o.set_actor_label('Kelch'); q=o.static_mesh_component; q.set_static_mesh(kelch); o.set_actor_scale3d(V(.8+.13*j,.8+.13*j,.9+.2*j)); q.set_collision_profile_name('NoCollision'); q.set_cast_shadow(False)
    glow(x+math.cos(math.radians(a0+60))*(440 if k==0 else 300),y+math.sin(math.radians(a0+60))*(440 if k==0 else 300),130,2.8,1000,(255,158,112))
last=stops[-1].get_editor_property('destination')
far=[round((stops[i].get_editor_property('destination')-stops[i-1].get_editor_property('destination')).length()) for i in range(len(stops))]; P('STRECKEN',far); assert max(far)<5000
area=next(a for a in A.get_all_level_actors() if isinstance(a,u.GroveHabitat)); put(area,living_animals=True,airway=stops,flight_start=last,den_offset=V(*WALLOW,hz(*WALLOW)),territory=[V(x,y,hz(x,y)) for x,y in TERRITORY])
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(); assert W.save_map(world,'/Game/Maps/Leuchtwald'); P('GESPEICHERT')
