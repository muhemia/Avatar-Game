"""Glutgeier, the great bird of the desert: bald red head, pale ruff, umber wings whose quills end like glowing coals.
Skeleton, wing joints and hit volumes of the Tuerkisvogel. blender -b --factory-startup -P Tools/Wueste/Tiere/Glutgeier.py [-- bilder=<folder>] -> Art/Glutgeier"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Anpassen import run
R=lambda a,b: ('rgb(%s)'%a,'rgb(%s)'%b)
run('Vogel',("'Art/Vogel'","'Art/Glutgeier'"),
 ("ss(37.6,36.4,P[:,0])*(eyes_(P)","ss(23.5,21.,P[:,0]+.35*(P[:,2]-6))*(eyes_(P)"),("[11,10,8.6,7,4.6,3.4,2.4]","[11,10,8.8,9.,11.,11.,11.]"),
 ("c=mix(c,rgb(218,160,54),ss(36.6,37.8,x));","skin_=ss(17,22,x+.35*(z-6)); fold=.5+.5*np.sin(x*3.1+4*k+.6*np.abs(y)); c=mix(c,mix(np.broadcast_to(rgb(196,72,50),P.shape),rgb(232,128,84),fold*.55+.3*k),skin_); c=mix(c,rgb(96,40,48),skin_*ss(14.2,17.,z)*.7); c=mix(c,rgb(64,48,42),ss(36.6,37.8,x));"),
 ("rgb(222,216,206),P.shape),rgb(24,48,60)","rgb(214,184,146),P.shape),rgb(60,38,30)"),("(.75,.8,.85)","(.9,.75,.65)"),("mix(np.array([1.,.99,.96]),rgb(196,190,186)","mix(np.array([1.,.95,.86]),rgb(170,130,100)"),
 R('16,36,46','46,28,24'),R('32,104,112','112,62,38'),R('206,124,30','208,66,20'),R('255,206,104','255,176,70'),R('70,60,50','84,54,40'),R('96,88,78','120,82,58'),R('74,158,158','186,120,72'),R('214,196,160','206,160,112'),R('150,112,66','140,84,48'),R('236,232,224','240,222,192'),R('255,190,48','255,150,40'),R('222,164,52','150,120,96'),
 ("preview('Vogel'","preview('Glutgeier'"),("views(Path(shots),'Vogel'","views(Path(shots),'Glutgeier'"),("export(rig,'Vogel'","export(rig,'Glutgeier'"),("'Vogel.blend'","'Glutgeier.blend'"))
