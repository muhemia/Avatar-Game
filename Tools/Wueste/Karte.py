"""Assembles /Game/Maps/Wueste from Art/Wueste/Karte.json. Tools/Wueste/Unreal.ps1 Karte
Replaces the map. After manual edits in the editor use -Extra '-nurlicht', which only sets sun, sky and fog again."""
import unreal as u, json, math
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert (root/'Tools/Wueste').exists()
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); V=u.Vector; D='/Game/Wueste'; MAP='/Game/Maps/Wueste'; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
data=json.loads((root/'Art/Wueste/Karte.json').read_text()); only='-nurlicht' in u.SystemLibrary.get_command_line().lower()
A=u.get_editor_subsystem(u.EditorActorSubsystem); L=u.get_editor_subsystem(u.LandscapeEditorSubsystem); W=u.EditorLoadingAndSavingUtils
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def rot(yaw=0,pitch=0,roll=0): return u.Rotator(roll=roll,pitch=pitch,yaw=yaw)
def spawn(cls,label,loc,r=None,group='Licht'): a=A.spawn_actor_from_class(cls,V(*loc),r or rot()); assert a,label; a.set_actor_label(label); a.set_folder_path(group); return a
def form(n): return E.load_asset(D+'/Formen/'+n)
def stoff(n): return E.load_asset(D+'/Stoffe/M_'+n)
TAG=[(4.,2.2,(140,170,255),3.3,(140,168,255),.5,(130,158,255),.006,1.,.55,5800,.82),(5.4,5.,(255,206,176),5.,(226,214,240),1.4,(200,190,255),.012,.8,.3,6200,1.),(7.,13.,(255,226,200),4.,(255,236,222),1.4,(255,214,190),.012,.4,.35,6200,1.),(9.,12.,(255,236,212),1.9,(255,246,234),.8,(255,218,180),.010,.2,.2,6300,1.),
 (12.5,12.,(255,244,226),1.5,(255,248,238),.7,(255,220,180),.008,.15,.1,6400,1.),(16.5,12.,(255,234,206),1.9,(255,244,230),.9,(255,212,170),.011,.2,.2,6200,1.),(18.3,14.,(255,218,184),4.,(255,228,208),1.6,(255,200,180),.014,.5,.4,6100,1.02),(19.5,5.,(255,186,150),5.,(230,206,232),1.4,(206,180,240),.012,.8,.3,6200,1.),(21.,2.2,(140,170,255),3.3,(140,168,255),.5,(130,158,255),.006,1.,.55,5800,.82)]
def lighting():
    for a in A.get_all_level_actors():
        if str(a.get_folder_path())=='Licht': A.destroy_actor(a)
    sun=spawn(u.DirectionalLight,'Sonne',(0,0,4000),rot(-32,-41)).light_component; sun.set_mobility(u.ComponentMobility.MOVABLE); put(sun,intensity=11.,forward_shading_priority=1,light_color=u.Color(r=255,g=236,b=208,a=255),atmosphere_sun_light=True,light_source_angle=.6,volumetric_scattering_intensity=.8,dynamic_shadow_distance_movable_light=20000.,cast_cloud_shadows=False)
    spawn(u.SkyAtmosphere,'Himmel',(0,0,0)); sky=spawn(u.SkyLight,'Himmelslicht',(0,0,3000)).light_component; sky.set_mobility(u.ComponentMobility.MOVABLE); put(sky,real_time_capture=True,intensity=1.5,light_color=u.Color(r=255,g=246,b=232,a=255))
    fill=spawn(u.DirectionalLight,'Gegenlicht',(0,0,3600),rot(150,-18)).light_component; fill.set_mobility(u.ComponentMobility.MOVABLE); put(fill,intensity=.7,light_color=u.Color(r=255,g=214,b=170,a=255),atmosphere_sun_light=False,cast_shadows=False,volumetric_scattering_intensity=0.)
    fog=spawn(u.ExponentialHeightFog,'Dunst',(0,0,-40)).get_component_by_class(u.ExponentialHeightFogComponent); put(fog,fog_density=.012,fog_height_falloff=.12,enable_volumetric_fog=False)
    pp=spawn(u.PostProcessVolume,'Sonnentag',(0,0,400)); s=pp.get_editor_property('settings'); k={}
    for a,b in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN,bloom_intensity=.4,auto_exposure_bias=.2,vignette_intensity=.22,lumen_scene_lighting_quality=1.,lumen_final_gather_quality=1.,white_temp=6300.).items(): k['override_'+a]=True; k[a]=b
    put(s,**k); put(pp,unbound=True,settings=s)
    if hasattr(u,'GroveTageslauf'):
        # hour, light, its colour, sky, its colour, counter light, its colour, haze, glow, exposure, white, saturation. Clear cold nights, long red evenings.
        C_=lambda r,g,b: u.Color(r=r,g=g,b=b,a=255).to_linear_color() if hasattr(u.Color,'to_linear_color') else u.LinearColor((r/255)**2.2,(g/255)**2.2,(b/255)**2.2,1.); day=[]
        for h,l,lc,sk,sc,f,fc,n,gl,ex,w,sa in TAG: day.append(put(u.Tagesbild(),stunde=h,licht=l,licht_farbe=C_(*lc),himmel=sk,himmel_farbe=C_(*sc),gegenlicht=f,gegen_farbe=C_(*fc),nebel=n,leuchten=gl,belichtung=ex,weiss=w,saettigung=sa))
        uhr=spawn(u.GroveTageslauf,'Tageslauf',(0,0,0)); put(uhr,bilder=day,beginn=10.5,neues_spiel=9.,mittagshoehe=68.,mittagsrichtung=-60.)
    P('LICHT')
if only: assert W.load_map(MAP); lighting()
else:
    W.load_map('/Game/Maps/Traverse'); src=next(a for a in A.get_all_level_actors() if isinstance(a,u.GroveHabitat)); keep={k:src.get_editor_property(k) for k in ('hunter','rules','velis','keiler','vogel')}; keep.update({k:keep[k].copy() for k in ('rules','velis','keiler','vogel')})
    world=W.new_blank_map(False); n=[(k-1)//63 for k in data['size']]; land=L.create_landscape(V(),rot(),V(data['cell'],data['cell'],100),u.IntPoint(n[0],n[1]),1,63,stoff('Wuestensand')); land.set_actor_label('Wuestenboden'); L.set_heightmap_data(land,land.get_edit_layers()[0].get_layer_name(),data['heights']); land.force_layers_full_update()
    area=spawn(u.GroveHabitat,'Savanne | Start und Jagd',(0,0,0),group='Gameplay'); put(area,prototype_lighting=False,living_animals=True,raubtier=True,flight_height=1650.,radius=34000.,trail=[V(*p) for p in data['route']],den_offset=V(*data['den']),territory=[V(*p) for p in data['territory']],**keep); 
    # quarry of this map: Sahir runs laps, the Glutmaehne sees, hears and above all smells far
    velis=area.get_editor_property('velis').copy(); put(velis,speed=2150.,fatigue_rate=.8); k=velis.get_editor_property('senses').copy(); put(k,sight=3400.,safe=6000.); put(velis,senses=k); put(area,velis=velis)
    katze=area.get_editor_property('keiler').copy(); put(katze,speed=2880.,scale=1.62,damage=.36,fatigue_rate=1.,memory=5.); k=katze.get_editor_property('senses').copy(); put(k,sight=4200.,focus=70.,edge=125.,hearing=1.25,smell=6000.,nerve=1.35,patience=5.,safe=7000.,look_back=6.); put(katze,senses=k); put(area,keiler=katze)
    x,y,z=data['start']; area.set_editor_property('player_offset',V(x,y,z+122))
    # the great bird rests on four needles, comes in along a slope and leaves over open ground
    stops=[]; seats=data['seats']; stop=lambda x,y,z,rest=0.: stops.append(put(u.FlightStop(),destination=V(x,y,z),rest=rest))
    for i,(x,y,z,rest) in enumerate(seats):
        a=seats[(i+1)%4]; d=math.atan2(y-0.,x-1200.); c,s=math.cos(d),math.sin(d); stop(x+c*900,y+s*900,z+420); stop(x+c*330,y+s*330,z+140); stop(x,y,z+25,rest); stop(x-c*420,y-s*420,z+260)
        L_=math.dist((x,y),(a[0],a[1])); k=max(1,int(L_/3300)); [stop(x+(a[0]-x)*(j+1)/(k+1),y+(a[1]-y)*(j+1)/(k+1),1900+130*((i+j)%3)) for j in range(k)]
    put(area,airway=stops,flight_start=stops[-1].get_editor_property('destination')); q=[s.get_editor_property('destination') for s in stops]; P('STRECKEN',[round((q[i]-q[i-1]).length()) for i in range(len(q))])
    skins=[E.load_asset('/Game/Characters/%s/SK_%s'%(n,n)) if n and E.does_asset_exist('/Game/Characters/%s/SK_%s'%(n,n)) else None for n in ('Sahir','','Glutgeier')]; area.set_editor_property('skins',skins); P('TIERE',[bool(s) for s in skins]); W_='/Game/Wueste/Klang/Wuestenwind'; E.does_asset_exist(W_) and area.set_editor_property('ambience',E.load_asset(W_))
    for name,(x,y,z,_) in data['vines'].items(): spawn(u.GroveMount,'Griff '+name,(x,y,z),group='Gameplay')
    cyl=u.load_asset('/Engine/BasicShapes/Cylinder'); cube=u.load_asset('/Engine/BasicShapes/Cube')
    def mesh(m,label,loc,r,scale,group,solid,shadow=True):
        a=spawn(u.StaticMeshActor,label,loc,r,group); c=a.static_mesh_component; c.set_static_mesh(m); a.set_actor_scale3d(V(*scale)); c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); c.set_cast_shadow(shadow); return a
    for name,p in data['pieces'].items(): mesh(form(name),name,p['at'],rot(),(1,1,1),'Wege',p['solid'])
    for m,x,y,z,s,yaw,pitch,roll,solid,group in data['stat']:
        if m=='HUELLE': a=mesh(cyl,'Stamm',(x,y,z),rot(),s,group,True,False); a.set_actor_hidden_in_game(True); a.static_mesh_component.set_visibility(False); continue
        a=mesh(form(m),m,(x,y,z),rot(yaw,pitch,roll),s,group,solid)
        if data['forms'][m][0]=='Gewaechs': put(a.static_mesh_component,shadow_cache_invalidation_behavior=u.ShadowCacheInvalidationBehavior.RIGID,world_position_offset_disable_distance=5000)
    ox,oy,ax,ay=data['pond']; w=mesh(u.load_asset('/Engine/BasicShapes/Plane'),'Oase',(ox,oy,data['water']),rot(),(ax*2.7/100,ay*2.7/100,1),'Wasser',False,False); w.static_mesh_component.set_material(0,stoff('Oase'))
    for x,y,yaw in data['fence']: a=mesh(cube,'Wuestenrand',(x,y,2500),rot(yaw),(27,1.5,70),'Grenze',True,False); c=a.static_mesh_component; c.set_collision_profile_name('InvisibleWall'); c.set_visibility(False); a.set_actor_hidden_in_game(True); put(c,component_tags=['NoClimb','NoWallRun','NoMantle'])
    total=0
    for key,rows in sorted(data['inst'].items()):
        m,cull=key.split('|'); name='FT_%s_%s'%(m,cull); path=D+'/Bewuchs/'+name; ft=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,D+'/Bewuchs',u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory())
        put(ft,mesh=form(m),cast_shadow=m in ('Busch_Dorn','Gras_Schilf','Agave','Kugelkaktus') or m.startswith('Brocken'),cull_distance=u.Int32Interval(int(int(cull)*.8),int(cull)),world_position_offset_disable_distance=2600); assert E.save_loaded_asset(ft,False)
        u.InstancedFoliageActor.add_instances(world,ft,[u.Transform(location=V(x,y,z),rotation=rot(yaw,pi,ro),scale=V(s,s,s)) for x,y,z,s,yaw,pi,ro in rows]); total+=len(rows)
    if hasattr(u,'Sandlaeufer'):
        for i,(kind,name,x,y,z,size) in enumerate(data['herden']): a=spawn(getattr(u,kind),'%s %d'%(name,i+1) if kind!='Sandfuchs' else name,(x,y,z),rot((i*137)%360),'Herden'); a.set_editor_property('groesse',size); kind in ('Sandlaeufer','Kronengnu') and a.set_editor_property('herd',name)
        P('HERDEN',len(data['herden']))
    lighting(); P('KARTE actors',len(A.get_all_level_actors()),'instances',total)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(); bad=[]
for x,y,z in data['route']+[data['start']]:
    h=u.SystemLibrary.line_trace_single(world,V(x,y,z+250),V(x,y,z-900),u.TraceTypeQuery.ECC_VISIBILITY,False,[],u.DrawDebugTrace.NONE,True); q=h.to_tuple()[4].z if h else None; bad.append(None if q is None else round(q-z,1))
P('BODEN Abweichung',bad); assert W.save_map(world,MAP); P('GESPEICHERT',MAP)
