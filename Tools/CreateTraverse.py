"""One-time UE editor construction. Never regenerate over a saved map."""
import unreal as u
from pathlib import Path
assert Path(u.Paths.get_project_file_path()).name == "Mondhain_V1.uproject"
editor = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
def level():
    return u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()
path = '/Game/Maps/Traverse'
u.log("MONDHAIN initial "+level())
assert not u.EditorAssetLibrary.does_asset_exist(path)
assert editor.new_level(path)
assert level().startswith(path+'.')
V=u.Vector
R=u.Rotator
def place(cls,name,x,y,z,folder='Strecke',rot=None):
    a=actors.spawn_actor_from_class(cls,V(x,y,z),rot or R())
    a.set_actor_label(name)
    a.set_folder_path(folder)
    return a
area=place(u.GroveHabitat,'Traverse | Start und Jagd',0,0,0,'Gameplay')
area.set_editor_property('prototype_lighting',False)
area.set_editor_property('trail',[V(x,y,0) for x,y in [(1570,1040),(4500,1120),(8400,1370),(10700,2540),(10400,4500),(4500,4800),(-800,3750),(-800,1750)]])
area.set_editor_property('den_offset',V(8200,3200,0))
area.set_editor_property('flight_start',V(1500,-1200,1100))
stops=[]
for x,y,z in [(4800,-1500,1400),(8400,-500,1700),(9400,2800,1100),(3000,3500,1000),(-1000,0,1550)]:
    stop=u.FlightStop()
    stop.set_editor_property("destination",V(x,y,z))
    stops.append(stop)
area.set_editor_property('airway',stops)
area.set_editor_property('radius',12000)
def light(cls,label,loc,rot=None):
    a=place(cls,label,*loc,'Licht',rot)
    c=a.get_component_by_class(u.LightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    return c
place(u.SkyAtmosphere,'Himmel',0,0,0,'Licht')
sun=light(u.DirectionalLight,'Sonne',(0,0,3000),R(roll=0,pitch=-39,yaw=43))
sun.set_editor_property('atmosphere_sun_light',True)
sun.set_intensity(5.5)
sky=place(u.SkyLight,'Himmelslicht',0,0,2600,'Licht').get_component_by_class(u.SkyLightComponent)
sky.set_mobility(u.ComponentMobility.MOVABLE)
sky.set_intensity(0.82)
fog=place(u.ExponentialHeightFog,'Horizont',0,0,-80,'Licht').get_component_by_class(u.ExponentialHeightFogComponent)
fog.set_editor_property('fog_density',0.023)
lib=u.MaterialEditingLibrary
def paint(name,c):
    package='/Game/Materials/M_'+name
    if u.EditorAssetLibrary.does_asset_exist(package):
        return u.load_asset(package)
    m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_'+name,'/Game/Materials',u.Material,u.MaterialFactoryNew())
    vec=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector,-320,-100)
    vec.set_editor_property('constant',u.LinearColor(*c,1))
    lib.connect_material_property(vec,'',u.MaterialProperty.MP_BASE_COLOR)
    lib.recompile_material(m)
    assert u.EditorAssetLibrary.save_loaded_asset(m)
    return m
palette={n:paint(n,c) for n,c in {
    'Graphit':(.035,.058,.084),'Schiefer':(.11,.18,.23),'Porzellan':(.68,.75,.73),
    'Lagune':(.012,.33,.36),'Safran':(1,.41,.026),'Eis':(.22,.74,.72)}.items()}
cube=u.load_asset('/Engine/BasicShapes/Cube')
def block(name,x,y,z,w,d,h,col='Schiefer',solid=True,yaw=0):
    a=place(u.StaticMeshActor,name,x,y,z,'Strecke' if solid else 'Markierungen',R(yaw=yaw))
    c=a.static_mesh_component
    c.set_static_mesh(cube)
    a.set_actor_scale3d(V(w*.01,d*.01,h*.01))
    c.set_material(0,palette[col])
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    if not solid: c.set_cast_shadow(False)
    return a
def sign(text,x,y,z,size):
    actor=place(u.TextRenderActor,text,x,y,z,'Hinweise',R(yaw=180))
    t=actor.get_component_by_class(u.TextRenderComponent)
    t.set_text(text)
    t.set_world_size(size)
    t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    t.set_text_render_color(u.Color(255,255,255,255))
def arch(x,y,z,index):
    place(u.GroveMount,'Griff '+str(index),x,y,z,'Gameplay')
    for s in (-1,1):
        block('Tor',x,y+s*520,z/2,80,74,z,'Graphit')
        block('Signal',x-41,y+s*520,z-145,4,76,250,'Safran',False)
    block('Traverse',x,y,z+47,85,1120,90,'Safran')
    sign('E    /    '+str(index),x-44,y,z+48,48)
def arrow(x,y,z):
    for s in (-1,1):
        block('Laufrichtung',x,y+s*34,z+1,95,16,1,'Safran',False,-s*44)
block('Grund',7200,0,-110,19600,12600,220,'Schiefer')
for y in range(-6000,6001,500):
    block('Raster',7200,y,.35,19590,3,.4,'Graphit',False)
for x in range(-2500,17001,500):
    block('Raster',x,0,.4,3,12590,.4,'Graphit',False)
for y in (-235,235):
    block('Startlinie',275,y,1,1450,10,1,'Eis',False)
for x in (350,550,750): arrow(x,0,0)
block('Aufstieg',2475,0,165,2950,800,330,'Lagune')
block('Griffkante',998,0,316,5,800,26,'Safran',False)
sign('01    /    KLETTERN',996,0,211,61)
sign('Q   +   W',995,0,114,49)
for y in (-335,335):
    block('Pfeiler',996,y,150,9,38,300,'Graphit',False)
block('Wandlauf',2960,-149,700,1400,200,740,'Porzellan')
block('Laufband',2960,-47,570,1400,5,66,'Lagune',False)
block('Wandkante',2960,-149,1071,1400,200,6,'Safran',False)
block('Index',2258,-149,685,6,202,738,'Graphit',False)
sign('02',2253,-149,760,85)
for x in (1890,2040,2190): arrow(x,0,330)
block('Absprung',2390,165,331,30,426,1,'Safran',False)
arch(4230,0,1300,3)
block('Landung',6630,0,165,2970,820,330,'Lagune')
for y in (-390,390):
    block('Kante',6630,y,331,2960,17,1,'Eis',False)
for x in (6050,6200,6350):arrow(x,0,330)
block('Slide',7130,0,531,125,810,130,'Graphit')
sign('04    /    C',7065,0,540,58)
for y in (-374,374):
    block('Tor',7130,y,405,125,46,160,'Safran')
block('Ziel',7970,0,331,90,814,1,'Safran',False)
# Additional lanes for momentum, missed grips and re-entry
for x in range(0,16500,1000):
    block('Distanz',x,-4000,1,12,480,1,'Eis',False)
for y in (-4380,-3620):block('Sprint',7800,y,.8,17300,14,.7,'Eis',False)
for i,x in enumerate((2200,3820,5440)):arch(x,-2200,970,5+i)
for x in (750,950,1150):arrow(x,-2200,0)
for i in range(4):block('Stufe',5650,1050-i*180,41*(i+1),640,180,82*(i+1),'Schiefer' if i%2 else 'Porzellan')
for i in range(4):
    block('Bremszone',12800+240*i,-4000,1,64,740,1,'Safran',False)
for y in (-5500,5650):
    for x in range(-2000,16500,1600):
        h=350+(x//400%7)*150
        block('Rand',x,y,h/2,1170,160,h,'Graphit')
        block('Randabschluss',x,y,h+4,1170,160,8,'Eis',False)
place(u.CameraActor,'Startansicht',-630,200,420,'Ansichten',R(pitch=-9,yaw=-6))
assert editor.save_current_level()
u.log("TRAVERSE SAVED "+level()+" objects="+str(len(actors.get_all_level_actors())))
