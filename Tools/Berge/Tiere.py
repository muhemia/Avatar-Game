"""Puts the animals into the mountain map: herds, lynx, marmots, and the skins of the three quarries. Tools/Berge/Unreal.ps1 Tiere
Only touches the folder "Tiere" and the habitat settings, so it is safe after manual edits. Run it again after Karte.py."""
import unreal as u, json, math, random
from pathlib import Path
root=Path(__file__).resolve().parents[2]; E=u.EditorAssetLibrary; V=u.Vector; P=lambda *a:u.log('PROBE '+' '.join(map(str,a))); u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True)
K=json.loads((root/'Art/Berge/Karte.json').read_text()); N=K['size']; H=K['heights']; cell=K['cell']
def hz(x,y): fx=x/cell+(N-1)/2; fy=y/cell+(N-1)/2; i,j=int(fx),int(fy); a,b=fx-i,fy-j; h=lambda i,j:H[j*N+i]; return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
assert u.EditorLoadingAndSavingUtils.load_map('/Game/Maps/Violettgrat'); A=u.get_editor_subsystem(u.EditorActorSubsystem); R=random.Random(5)
for a in A.get_all_level_actors():
    if str(a.get_folder_path())=='Tiere': A.destroy_actor(a)
total={}
def put(cls,x,y,size,**k):
    a=A.spawn_actor_from_class(cls,V(x,y,hz(x,y)),u.Rotator(yaw=R.uniform(0,360))); a.set_folder_path('Tiere'); n=cls.__name__; total[n]=total.get(n,0)+1; a.set_actor_label('%s %d'%(n,total[n])); a.set_editor_property('groesse',size); [a.set_editor_property(q,w) for q,w in k.items()]
def polar(deg,r): return math.cos(math.radians(deg))*r,math.sin(math.radians(deg))*r
# herds: one old buck, does, one or two kids
for deg,r,m in ((-52,11300,6),(78,11200,5),(20,11600,5),(60,11500,4)):
    x,y=polar(deg,r)
    for i in range(m): put(u.Gratbock,x+R.uniform(-480,480),y+R.uniform(-480,480),1.16 if i==0 else R.uniform(.66,.74) if i==m-1 else R.uniform(.92,1.05))
# herds up on the flank and the way of the hunted buck over the mountain, see Gams.py
G=json.loads((root/'Art/Berge/Gemsweg.json').read_text())
for j,(x,y) in enumerate(G['herds']):
    for i in range(4): put(u.Gratbock,x+R.uniform(-260,260),y+R.uniform(-260,260),1.14 if i==0 else .7 if i==3 else R.uniform(.92,1.04))
for deg,r in ((112,12900),(-20,13300)): put(u.Schneeluchs,*polar(deg,r),R.uniform(1.0,1.15))
for (x,y),m in (((-13000,2300),4),((-7300,-10200),4),((8800,-9700),4),((2300,12700),3)):
    for i in range(m): put(u.Pfeifmurmel,x+R.uniform(-330,330),y+R.uniform(-330,330),R.uniform(1.15,1.5))
def rock(label,x,y,s):
    a=A.spawn_actor_from_class(u.StaticMeshActor,V(x,y,hz(x,y)-80*s[2]),u.Rotator(yaw=R.uniform(0,360))); a.set_actor_label(label); a.set_folder_path('Tiere'); c=a.static_mesh_component; c.set_static_mesh(E.load_asset('/Game/Berge/Formen/Horst')); a.set_actor_scale3d(V(*s)); c.set_collision_profile_name('BlockAll'); return hz(x,y)+900*s[2]
BAU=K['den']; stops=[]
for i,(dx,dy,s) in enumerate(((620,260,.62),(-560,520,.55),(260,-760,.66),(-420,-520,.5),(1050,-300,.58))): rock('Reibefels %d'%(i+1),BAU[0]+dx,BAU[1]+dy,(s*1.25,s*1.25,s*.62))
# perches with the flight between them: comes in against the view of the walkway, leaves over it
def stop(x,y,z,rest=0.): q=u.FlightStop(); q.set_editor_property('destination',V(x,y,z)); q.set_editor_property('rest',rest); stops.append(q)
PERCH=[((-10430,-3667),1.35,(-9779,-3438),15.),((607, -10293),1.6,(566, -9605),13.),((8578, 770),1.35,(7891, 708),14.),((-1624, 6344),1.3,(-1453, 5676),15.)]; VIA=[[(-6200,-10600,2700)],[(4200,-10400,3300)],[(8600,3000,3700)],[(-3500,9800,3500),(-9800,4800,3000)]]
for i,((x,y),s,(tx,ty),rest) in enumerate(PERCH):
    top=rock('Horst %d'%(i+1),x,y,(.55,.55,s*.7)); d=math.hypot(tx-x,ty-y); c,q=(tx-x)/d,(ty-y)/d; stop(x+c*900,y+q*900,top+330); stop(x+c*330,y+q*330,top+120); stop(x,y,top+25,rest); stop(x+c*420,y+q*420,top+210); [stop(*v) for v in VIA[i]]; P('HORST',i+1,round(x),round(y),round(top))
area=next(a for a in A.get_all_level_actors() if isinstance(a,u.GroveHabitat)); area.set_editor_property('skins',[E.load_asset('/Game/Characters/%s/SK_%s'%(n,n)) for n in ('Gratbock','Kristallbueffel','Gratgeier')]); area.set_editor_property('ambience',E.load_asset('/Game/Berge/Klang/Bergwind'))
o=area.get_actor_location(); area.set_editor_property('trail',[V(x-o.x,y-o.y,hz(x,y)-o.z) for x,y,z in G['trail']]); area.set_editor_property('flight_height',1250.); area.set_editor_property('flight_ring',11900.); area.set_editor_property('airway',stops); area.set_editor_property('flight_start',stops[-1].get_editor_property('destination')); P('TIERE',total); assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/Maps/Violettgrat'); P('GESPEICHERT')
