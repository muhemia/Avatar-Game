"""Places the herds, hares and foxes. Tools/Tiere/Unreal.ps1 Herden. Only touches the folder "Herden" of the map, safe after manual edits.
Must run without -TiereImport in effect for the meshes, they are only named by the classes and load in the game."""
import unreal as u, json, math, random
from pathlib import Path
root=Path(__file__).resolve().parents[2]; assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge'); P=lambda *a:u.log('PROBE '+' '.join(map(str,a))); V=u.Vector
K=json.loads((root/'Art/Leuchtwald/Karte.json').read_text()); N=K['size']; H=K['heights']; cell=K['cell']
def hz(x,y):
    fx=x/cell+(N-1)/2; fy=y/cell+(N-1)/2; i,j=int(fx),int(fy); a,b=fx-i,fy-j; h=lambda i,j:H[j*N+i]; return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
solid=[(s[1],s[2],{'Riesen':620,'Bäume':170,'Felsen':150*s[4][0],'Totholz':160*s[4][0],'Wurzeln':120}.get(s[10],0)) for s in K['stat'] if s[9] or s[10]=='Riesen']
def free(x,y,room): return all(math.hypot(x-a,y-b)>r+room for a,b,r in solid)
D=random.Random(77)
def spot(cx,cy,radius,room,taken):
    for k in range(400):
        a=D.uniform(0,math.tau); r=radius*math.sqrt(D.random())*(1+k/200); x,y=cx+math.cos(a)*r,cy+math.sin(a)*r
        if free(x,y,room) and hz(x,y)>4 and all(math.hypot(x-p,y-q)>room*1.6 for p,q in taken): taken.append((x,y)); return x,y
    raise Exception(('kein Platz',cx,cy))
# herds: name, centre, radius, animals. One stallion leads, chicks stay with their parents.
B=u.LaufvogelForm; F,S,G,C=B.FLAMME,B.HENGST,B.NEBEL,B.KUEKEN
HERDS=[('Auenherde',-2500,21800,1500,[S,F,F,F,F,C,C]),('Weiherherde',7400,18600,1300,[S,F,F,C]),('Nebelherde',11200,20400,1200,[G,G,G,C]),('Westherde',-11000,19600,1100,[G,G,F]),('Talherde',-9700,2700,700,[F,F,C]),('Passherde',-3400,11200,500,[S])]
A_=u.KleintierForm; HARES=[(-9900,-2100),(-6300,3400),(6300,3300),(1500,-6400),(-9000,16500),(-5200,23800),(1500,23500),(4900,24600),(12300,18200),(9400,24500),(-3200,17400),(-13500,20000)]; FOXES=[(8200,-4200),(-8600,-15500),(-5600,-18300),(-900,-15200),(1900,-19300),(4700,-17000),(8900,-17300),(10800,-15000)]
if __name__=='__main__':
    W=u.EditorLoadingAndSavingUtils; assert W.load_map('/Game/Maps/Leuchtwald'); A=u.get_editor_subsystem(u.EditorActorSubsystem); taken=[]
    for a in A.get_all_level_actors():
        if str(a.get_folder_path())=='Herden': A.destroy_actor(a)
    def put(cls,form,x,y,label,**k):
        a=A.spawn_actor_from_class(cls,V(x,y,hz(x,y)),u.Rotator(roll=0,pitch=0,yaw=D.uniform(-180,180))); assert a,label; a.set_actor_label(label); a.set_folder_path('Herden'); a.set_editor_property('form',form); [a.set_editor_property(p,v) for p,v in k.items()]; return a
    n=0
    for name,x,y,r,kinds in HERDS:
        for i,f in enumerate(kinds): px,py=spot(x,y,r,190 if f!=C else 120,taken); put(u.Laufvogel,f,px,py,'%s %d'%(name,i+1),herd=name,groesse=D.uniform(.93,1.06)); n+=1
    for i,(x,y) in enumerate(HARES):
        for j in range(1+(i%3==0)): px,py=spot(x,y,260,60,taken); put(u.Kleintier,A_.FEDERHASE,px,py,'Federhase %d.%d'%(i+1,j+1),groesse=D.uniform(.88,1.12)); n+=1
    for i,(x,y) in enumerate(FOXES): px,py=spot(x,y,300,80,taken); put(u.Kleintier,A_.SCHLEIERFUCHS,px,py,'Schleierfuchs %d'%(i+1),groesse=D.uniform(.9,1.1)); n+=1
    assert W.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/Maps/Leuchtwald'); P('HERDEN',n,'GESPEICHERT')
