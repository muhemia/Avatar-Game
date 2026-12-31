"""Assembles /Game/Maps/Leuchtwald from Art/Leuchtwald/Karte.json. Tools/Leuchtwald/Unreal.ps1 Karte
Replaces the map. After manual edits in the editor use -Extra '-nurlicht', which only sets light and fog again."""
import unreal as u, json
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge')
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); V=u.Vector; D='/Game/Leuchtwald'; MAP='/Game/Maps/Leuchtwald'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
data=json.loads((root/'Art/Leuchtwald/Karte.json').read_text()); only='-nurlicht' in u.SystemLibrary.get_command_line().lower()
A=u.get_editor_subsystem(u.EditorActorSubsystem); L=u.get_editor_subsystem(u.LandscapeEditorSubsystem); W=u.EditorLoadingAndSavingUtils; S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def rot(yaw=0,pitch=0,roll=0): return u.Rotator(roll=roll,pitch=pitch,yaw=yaw)
def spawn(cls,label,loc,r=None,group='Licht'):
    a=A.spawn_actor_from_class(cls,V(*loc),r or rot()); assert a,label; a.set_actor_label(label); a.set_folder_path(group); return a
def stoff(n): 
    for p in (D+'/Stoffe/M_'+n,'/Game/Mondhain/Stoffe/M_'+n):
        if E.does_asset_exist(p): return E.load_asset(p)
    raise Exception(n)
def form(n): return E.load_asset('/Engine/BasicShapes/Plane' if n=='PLANE' else n if n.startswith('/') else '/Game/Mondhain/Formen/'+n)
def setup():
    """Mesh settings of the copied plants: Nanite for everything that repeats, no collision on leaves."""
    for n in ['Kelch','Schlinge']+['fern_02%d'%i for i in range(3)]+['nettle_plant%d'%i for i in range(3)]+['dry_branches_medium_01%d'%i for i in range(3)]:
        m=form(n); ns=m.get_editor_property('nanite_settings')
        if not ns.enabled: put(ns,enabled=True); m.set_editor_property('nanite_settings',ns); assert E.save_loaded_asset(m,False)
def lighting():
    for a in A.get_all_level_actors():
        if str(a.get_folder_path())=='Licht': A.destroy_actor(a)
    moon=spawn(u.DirectionalLight,'Mond',(0,0,4000),rot(128,-39)).light_component; moon.set_mobility(u.ComponentMobility.MOVABLE)
    put(moon,intensity=9.5,forward_shading_priority=1,light_color=u.Color(r=188,g=214,b=255,a=255),atmosphere_sun_light=True,light_source_angle=1.4,volumetric_scattering_intensity=1.5,dynamic_shadow_distance_movable_light=14000.,cast_cloud_shadows=False)
    spawn(u.SkyAtmosphere,'Himmel',(0,0,0)); sky=spawn(u.SkyLight,'Himmelslicht',(0,0,3000)).light_component; sky.set_mobility(u.ComponentMobility.MOVABLE); put(sky,real_time_capture=True,intensity=8.6,light_color=u.Color(r=222,g=226,b=240,a=255))
    # Shadowless counter light: keeps the shaded side of trunks and walkways readable without lifting the ground much.
    fill=spawn(u.DirectionalLight,'Gegenlicht',(0,0,3600),rot(-38,-14)).light_component; fill.set_mobility(u.ComponentMobility.MOVABLE); put(fill,intensity=1.9,light_color=u.Color(r=170,g=195,b=255,a=255),atmosphere_sun_light=False,cast_shadows=False,volumetric_scattering_intensity=0.)
    fog=spawn(u.ExponentialHeightFog,'Talnebel',(0,0,-40)).get_component_by_class(u.ExponentialHeightFogComponent)
    put(fog,fog_density=.042,fog_height_falloff=.22,enable_volumetric_fog=True,volumetric_fog_distance=14000.,volumetric_fog_scattering_distribution=.55,volumetric_fog_extinction_scale=1.0)
    for i,(x,y,z,p,r,c,f) in enumerate(data['light']):
        l=spawn(u.PointLight,'Schein %d'%i,(x,y,z)).light_component; l.set_mobility(u.ComponentMobility.MOVABLE); put(l,use_inverse_squared_falloff=False,intensity=p,attenuation_radius=r,light_falloff_exponent=2.3,cast_shadows=False,light_color=u.Color(r=c[0],g=c[1],b=c[2],a=255),volumetric_scattering_intensity=f,max_draw_distance=9000.,max_distance_fade_range=1800.)
    pp=spawn(u.PostProcessVolume,'Mondnacht',(0,0,400)); s=pp.get_editor_property('settings'); k={}
    for a,b in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN,bloom_intensity=.45,auto_exposure_bias=.55,vignette_intensity=.28,lumen_scene_lighting_quality=1.,lumen_final_gather_quality=1.,color_saturation=u.Vector4(1.,1.,1.,1.),white_temp=6500.).items(): k['override_'+a]=True; k[a]=b
    put(s,**k); put(pp,unbound=True,settings=s); spawn(u.GroveTageslauf,'Tageslauf',(0,0,600)); P('LICHT',len(data['light']))
if only: assert W.load_map(MAP); lighting()
else:
    setup(); old=W.load_map('/Game/Maps/Traverse'); src=next(a for a in A.get_all_level_actors() if isinstance(a,u.GroveHabitat)); keep={k:src.get_editor_property(k) for k in ('hunter','rules','velis','keiler','vogel')}; keep['rules']=keep['rules'].copy(); keep.update({k:keep[k].copy() for k in ('velis','keiler','vogel')}); P('REGELN',keep['hunter'].get_name(),keep['velis'].get_editor_property('speed'))
    world=W.new_blank_map(False)
    n=(data['size']-1)//63; land=L.create_landscape(V(),rot(),V(data['cell'],data['cell'],100),u.IntPoint(n,n),1,63,stoff('Waldgrund')); land.set_actor_label('Waldboden'); L.set_heightmap_data(land,land.get_edit_layers()[0].get_layer_name(),data['heights']); land.force_layers_full_update()
    area=spawn(u.GroveHabitat,'Leuchtwald | Start und Jagd',(0,0,0),group='Gameplay'); put(area,prototype_lighting=False,radius=11000.,trail=[V(*p) for p in data['route']],den_offset=V(*data['den']),flight_start=V(-1500,900,2050),**keep)
    x,y,z=data['start']; area.set_editor_property('player_offset',V(x,y,z+122)); stops=[]
    for p in [(2400,900,1950),(6400,2600,1700),(2600,5600,1500),(-2600,5400,1650),(-6800,2600,1500),(-7600,-1800,1600),(-1800,-3000,1550),(3000,-2900,1650)]: s=u.FlightStop(); s.set_editor_property('destination',V(*p)); stops.append(s)
    area.set_editor_property('airway',stops)
    for name,(x,y,z,_) in data['vines'].items(): spawn(u.GroveMount,'Griff '+name,(x,y,z),group='Gameplay')
    def mesh(m,label,loc,r,scale,group,solid,mat=None,shadow=True):
        a=spawn(u.StaticMeshActor,label,loc,r,group); c=a.static_mesh_component; c.set_static_mesh(m); a.set_actor_scale3d(V(*scale)); c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); mat and c.set_material(0,mat); c.set_cast_shadow(shadow); return a
    for name,p in data['pieces'].items():
        if name!='Kappe': mesh(form(D+'/Formen/'+name),name,p['at'],rot(),(1,1,1),'Wege',p['solid'])
    for m,x,y,z,s,yaw,pitch,roll,mat,solid,group in data['stat']:
        hidden=mat=='HIDDEN'; a=mesh(form(m),m.split('/')[-1],(x,y,z),rot(yaw,pitch,roll),s,group,solid,None if hidden or not mat else stoff(mat),not hidden and mat!='Kaskade'); c=a.static_mesh_component
        if hidden: a.set_actor_hidden_in_game(True); c.set_visibility(False)
        if m in ('Kelch',): c.set_cast_shadow(False); c.set_cull_distance(9000)
        if m in ('tree_Urwald','jacaranda_tree0','island_tree_010','island_tree_020'): put(c,shadow_cache_invalidation_behavior=u.ShadowCacheInvalidationBehavior.RIGID,world_position_offset_disable_distance=3500)
    water=mesh(form('PLANE'),'Bach',(-200,0,-14),rot(),(246,28,1),'Wasser',False,stoff('Silberbach'),False); px,py,pa,pb=data['pond']; mesh(form('PLANE'),'Weiher',(px,py,-14),rot(),(pa/50+16,pb/50+16,1),'Wasser',False,stoff('Silberbach'),False)
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    for x,y,yaw,lang in data['fence']:
        a=mesh(cube,'Waldrand',(x,y,2500),rot(yaw),(lang/100+1.5,1.5,70),'Grenze',True,None,False); c=a.static_mesh_component; c.set_collision_profile_name('InvisibleWall'); c.set_visibility(False); a.set_actor_hidden_in_game(True); put(c,component_tags=['NoClimb','NoWallRun','NoMantle'])
    total=0
    for i,(key,rows) in enumerate(sorted(data['inst'].items())):
        m,mat,cull,_=key.split('|'); name='FT_%s_%s'%(m.replace('PLANE','Sporen').split('/')[-1],mat or 'eigen'); path=D+'/Bewuchs/'+name+'_'+cull; ft=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name+'_'+cull,D+'/Bewuchs',u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory())
        put(ft,mesh=form(m),override_materials=[stoff(mat)] if mat else [],cast_shadow=m.startswith('rock'),cull_distance=u.Int32Interval(int(int(cull)*.8),int(cull)),world_position_offset_disable_distance=2200); assert E.save_loaded_asset(ft,False)
        u.InstancedFoliageActor.add_instances(world,ft,[u.Transform(location=V(x,y,z),rotation=rot(yaw,pi,ro),scale=V(s,s,s)) for x,y,z,s,yaw,pi,ro in rows]); total+=len(rows)
    for n,loc,level,radius in [('Strom',(-4000,0,120),.30,2600),('Strom',(3500,0,120),.30,2600),('Strom',(*data['fall'],400),.62,2400),('Vogelrufe',(-1740,660,1520),.34,9000)]:
        c=spawn(u.AmbientSound,n,loc,group='Klang').audio_component; c.set_sound(E.load_asset('/Game/Mondhain/Klang/'+n)); put(c,volume_multiplier=level,override_attenuation=True,attenuation_overrides=put(u.SoundAttenuationSettings(),attenuation_shape_extents=V(radius,0,0),falloff_distance=4200.,spatialize=True))
    lighting(); P('KARTE actors',len(A.get_all_level_actors()),'instances',total)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(); bad=[]
for x,y,z in data['route'][::3]+[data['start']]:
    h=u.SystemLibrary.line_trace_single(world,V(x,y,z+250),V(x,y,z-900),u.TraceTypeQuery.ECC_VISIBILITY,False,[],u.DrawDebugTrace.NONE,True); q=h.to_tuple()[4].z if h else None; bad.append(None if q is None else round(q-z,1))
P('BODEN Abweichung',bad); assert W.save_map(world,MAP); P('GESPEICHERT',MAP)
