"""Assembles /Game/Maps/Violettgrat from Art/Berge/Karte.json. Tools/Berge/Unreal.ps1 Karte
Replaces the map. After manual edits in the editor use -Extra '-nurlicht', which only sets light and fog again."""
import unreal as u, json, math
from pathlib import Path
root=Path(__file__).resolve().parents[2]; D='/Game/Berge'; MAP='/Game/Maps/Violettgrat'; CL=u.SystemLibrary.get_command_line().lower()
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); V=u.Vector; P=lambda *a:u.log('PROBE '+' '.join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True); data=json.loads((root/'Art/Berge/Karte.json').read_text()); only='-nurlicht' in CL
A=u.get_editor_subsystem(u.EditorActorSubsystem); L=u.get_editor_subsystem(u.LandscapeEditorSubsystem); W=u.EditorLoadingAndSavingUtils
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
def rot(yaw=0,pitch=0,roll=0): return u.Rotator(roll=roll,pitch=pitch,yaw=yaw)
def spawn(cls,label,loc,r=None,group='Licht'): a=A.spawn_actor_from_class(cls,V(*loc),r or rot()); assert a,label; a.set_actor_label(label); a.set_folder_path(group); return a
def stoff(n):
    for p in (D+'/Stoffe/M_'+n,'/Game/Mondhain/Stoffe/M_'+n):
        if E.does_asset_exist(p): return E.load_asset(p)
    raise Exception(n)
def form(n):
    for p in (D+'/Formen/'+n,'/Game/Mondhain/Formen/'+n):
        if E.does_asset_exist(p): return E.load_asset(p)
    raise Exception(n)
def lighting():
    """Late afternoon: low warm sun over violet shadows. The day module takes over from here once it is merged."""
    for a in A.get_all_level_actors():
        if str(a.get_folder_path())=='Licht': A.destroy_actor(a)
    sun=spawn(u.DirectionalLight,'Sonne',(0,0,9000),rot(52,-27)).light_component; sun.set_mobility(u.ComponentMobility.MOVABLE)
    put(sun,intensity=11.,forward_shading_priority=1,light_color=u.Color(r=255,g=222,b=190,a=255),atmosphere_sun_light=True,light_source_angle=.8,volumetric_scattering_intensity=.8,dynamic_shadow_distance_movable_light=24000.,cast_cloud_shadows=False)
    spawn(u.SkyAtmosphere,'Himmel',(0,0,0)); sky=spawn(u.SkyLight,'Himmelslicht',(0,0,6000)).light_component; sky.set_mobility(u.ComponentMobility.MOVABLE); put(sky,real_time_capture=True,intensity=2.1,light_color=u.Color(r=214,g=208,b=255,a=255))
    fill=spawn(u.DirectionalLight,'Gegenlicht',(0,0,8600),rot(-120,-20)).light_component; fill.set_mobility(u.ComponentMobility.MOVABLE); put(fill,intensity=.55,light_color=u.Color(r=170,g=160,b=255,a=255),atmosphere_sun_light=False,cast_shadows=False,volumetric_scattering_intensity=0.)
    fog=spawn(u.ExponentialHeightFog,'Bergdunst',(0,0,-60)).get_component_by_class(u.ExponentialHeightFogComponent); put(fog,fog_density=.010,fog_height_falloff=.055,fog_inscattering_luminance=u.LinearColor(.05,.045,.09,1),fog_max_opacity=.86,start_distance=1500.,enable_volumetric_fog=True,volumetric_fog_distance=16000.,volumetric_fog_scattering_distribution=.5,volumetric_fog_extinction_scale=.7)
    for i,(x,y,z,p,r,c,f) in enumerate(data['light']):
        l=spawn(u.PointLight,'Schein %d'%i,(x,y,z)).light_component; l.set_mobility(u.ComponentMobility.MOVABLE); put(l,use_inverse_squared_falloff=False,intensity=p,attenuation_radius=r,light_falloff_exponent=2.3,cast_shadows=False,light_color=u.Color(r=c[0],g=c[1],b=c[2],a=255),volumetric_scattering_intensity=f,max_draw_distance=9000.,max_distance_fade_range=1800.)
    pp=spawn(u.PostProcessVolume,'Bergluft',(0,0,400)); s=pp.get_editor_property('settings'); k={}
    for a,b in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN,bloom_intensity=.40,auto_exposure_bias=.2,vignette_intensity=.25,lumen_scene_lighting_quality=1.,lumen_final_gather_quality=1.,color_saturation=u.Vector4(1.04,1.02,1.06,1.),white_temp=6400.).items(): k['override_'+a]=True; k[a]=b
    put(s,**k); put(pp,unbound=True,settings=s); P('LICHT',len(data['light']))
    if not hasattr(u,'GroveTageslauf'): return
    # Day over the snow: cold clear noon, violet dusk, bright moon. Order: hour, light, colour, sky, colour, counter light, colour, fog, glow, exposure, white, saturation
    ton=lambda c: u.LinearColor(*[(q/255.)**2.2 for q in c],1.); bilder=[]
    for h,l,lc,hi,hc,ge,gc,ne,le,be,we,sa in [
        (4.,8.0,(190,204,255),5.2,(206,200,255),1.2,(166,160,255),.013,1.,.55,6500,1.),(5.3,6.5,(255,206,190),6.2,(222,208,255),1.5,(190,176,255),.015,.85,.55,6400,1.03),(6.8,13.,(255,224,204),6.4,(248,228,255),1.3,(196,180,255),.013,.5,.35,6250,1.05),(8.5,12.,(255,238,220),5.0,(236,234,255),1.6,(196,190,255),.009,.3,.45,6500,1.04),(12.5,12.,(255,248,238),4.0,(230,236,255),1.1,(200,208,255),.006,.2,.30,6600,1.03),
        (16.,12.,(255,234,210),5.2,(240,232,255),1.7,(196,186,255),.009,.35,.45,6400,1.05),(18.2,13.,(255,214,190),6.6,(244,216,255),1.4,(196,172,255),.013,.7,.38,6150,1.07),(19.4,5.5,(255,190,176),6.2,(216,196,255),1.5,(180,166,255),.016,.95,.55,6500,1.04),(21.,8.0,(190,204,255),5.2,(206,200,255),1.2,(166,160,255),.013,1.,.55,6500,1.)]:
        b=u.Tagesbild(); put(b,stunde=h,licht=l,licht_farbe=ton(lc),himmel=hi,himmel_farbe=ton(hc),gegenlicht=ge,gegen_farbe=ton(gc),nebel=ne,leuchten=le,belichtung=be,weiss=we,saettigung=sa); bilder.append(b)
    put(spawn(u.GroveTageslauf,'Tageslauf',(0,0,0)),bilder=bilder,beginn=16.4,neues_spiel=15.5,mittagshoehe=48.,mittagsrichtung=60.); P('TAGESLAUF')
if only: assert W.load_map(MAP); lighting()
else:
    assert W.load_map('/Game/Maps/Traverse'); src=next(a for a in A.get_all_level_actors() if isinstance(a,u.GroveHabitat)); keep={k:src.get_editor_property(k) for k in ('hunter','rules','velis','keiler','vogel')}; keep['rules']=keep['rules'].copy(); keep.update({k:keep[k].copy() for k in ('velis','keiler','vogel')})
    world=W.new_blank_map(False); n=(data['size']-1)//63; land=L.create_landscape(V(),rot(),V(data['cell'],data['cell'],100),u.IntPoint(n,n),1,63,stoff('Berggrund')); land.set_actor_label('Berg'); L.set_heightmap_data(land,land.get_edit_layers()[0].get_layer_name(),data['heights']); land.force_layers_full_update()
    x,y,z=data['start']; area=spawn(u.GroveHabitat,'Violettgrat | Start und Jagd',(0,0,0),group='Gameplay'); put(area,prototype_lighting=False,radius=13500.,trail=[V(*p) for p in data['route']],den_offset=V(*data['den']),flight_start=V(-6000,2500,3900),living_animals=True,player_offset=V(x,y,z+122),**keep)
    stops=[]
    for k in range(9): a=math.tau*k/9+.4; r=8200+1500*math.sin(3*a); stops.append(put(u.FlightStop(),destination=V(math.cos(a)*r,math.sin(a)*r,3300+650*math.sin(2*a+1))))
    dx,dy,dz=data['den']; put(area,airway=stops,territory=[V(dx,dy,dz),V(dx+1300,dy+900,dz),V(dx+300,dy-1500,dz),V(dx-1500,dy-700,dz),V(dx-900,dy+1100,dz)])
    for name,p in data['vines'].items(): spawn(u.GroveMount,'Griff '+name,p,group='Gameplay')
    def mesh(m,label,loc,r,scale,group,solid,mat=None,shadow=True):
        a=spawn(u.StaticMeshActor,label,loc,r,group); c=a.static_mesh_component; c.set_static_mesh(m); a.set_actor_scale3d(V(*scale)); c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); mat and c.set_material(0,mat); c.set_cast_shadow(shadow); return a
    for name,p in data['pieces'].items(): mesh(form(name),name,p['at'],rot(),(1,1,1),'Wege',True)
    for m,x,y,z,s,yaw,pitch,roll,mat,solid,group in data['stat']: mesh(form(m),m,(x,y,z),rot(yaw,pitch,roll),s,group,solid,stoff(mat) if mat else None,mat!='Kaskade')
    k=mesh(form('Bergkranz'),'Ferne Berge',json.loads((root/'Art/Berge/Natur.json').read_text())['Bergkranz']['at'],rot(),(1,1,1),'Ferne',False,None,False); plane=u.load_asset('/Engine/BasicShapes/Plane'); lx,ly,lr,lz=data['lake']; mesh(plane,'Bergsee',(lx,ly,lz),rot(),(lr/50*1.35,lr/50*1.1,1),'Wasser',False,stoff('Silberbach'),False)
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    for x,y,yaw,w in data['fence']:
        a=mesh(cube,'Kartenrand',(x,y,3500),rot(yaw),(w/100+1.5,1.5,130),'Grenze',True,None,False); c=a.static_mesh_component; c.set_collision_profile_name('InvisibleWall'); c.set_visibility(False); a.set_actor_hidden_in_game(True); put(c,component_tags=['NoClimb','NoWallRun','NoMantle'])
    total=0
    for key,rows in sorted(data['inst'].items()):
        m,mat,cull,solid=key.split('|'); name='FT_%s_%s_%s'%(m,mat,cull); path=D+'/Bewuchs/'+name; ft=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,D+'/Bewuchs',u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory()); far=int(cull)
        put(ft,mesh=form(m),override_materials=[stoff(mat)],cast_shadow=mat in('Arve','Fels'),cull_distance=u.Int32Interval(0,0) if far>=60000 else u.Int32Interval(int(far*.8),far),world_position_offset_disable_distance=3000); 
        if solid=='1': b=ft.get_editor_property('body_instance'); b.set_editor_property('collision_profile_name','BlockAll') if hasattr(b,'collision_profile_name') else None; put(ft,body_instance=b)
        assert E.save_loaded_asset(ft,False); u.InstancedFoliageActor.add_instances(world,ft,[u.Transform(location=V(x,y,z),rotation=rot(yaw,pi,ro),scale=V(s,s,s)) for x,y,z,s,yaw,pi,ro in rows]); total+=len(rows)
    for n,loc,level,radius in [('Strom',tuple(p),.5,2400) for p in data['falls'][:1]]+[('Strom',(lx,ly,60),.18,2200)]:
        c=spawn(u.AmbientSound,n,loc,group='Klang').audio_component; c.set_sound(E.load_asset('/Game/Mondhain/Klang/'+n)); put(c,volume_multiplier=level,override_attenuation=True,attenuation_overrides=put(u.SoundAttenuationSettings(),attenuation_shape_extents=V(radius,0,0),falloff_distance=4200.,spatialize=True))
    lighting(); P('KARTE actors',len(A.get_all_level_actors()),'instances',total)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(); bad=[]
for x,y,z in data['route'][::3]+[data['start']]:
    h=u.SystemLibrary.line_trace_single(world,V(x,y,z+250),V(x,y,z-900),u.TraceTypeQuery.ECC_VISIBILITY,False,[],u.DrawDebugTrace.NONE,True); q=h.to_tuple()[4].z if h else None; bad.append(None if q is None else round(q-z,1))
P('BODEN Abweichung',bad); assert W.save_map(world,MAP); P('GESPEICHERT',MAP)
