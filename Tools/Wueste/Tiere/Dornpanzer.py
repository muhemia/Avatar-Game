"""Dornpanzer, the heavy beast of the salt pan: rhinoceros and thorny devil. Nose horn, brow horns, raised sandstone thorns, a spiked tail.
Skeleton and hit volumes of the Panzerkeiler. blender -b --factory-startup -P Tools/Wueste/Tiere/Dornpanzer.py [-- bilder=<folder>] [schnell] -> Art/Dornpanzer"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Anpassen import run
R=lambda a,b: ('rgb(%s)'%a,'rgb(%s)'%b)
HORN='''for a,b,r in (([(136,0,80),(147,0,93),(158,0,112),(160,0,140)],[1,1,1],9.2),([(121,0,92),(126,0,100),(130,0,109),(130,0,120)],[1,1,1],4.6)):
    P=curve(np.array(a,float),26); q=np.linspace(0,1,26); tube(horn,P,r*(1-q**1.5)+.15+.12*np.sin(q*50)*(1-q),13,'head')
for x,z,L,bone in ((-150,82,20,'tail_4'),(-163,79,24,'tail_5'),(-176,77,20,'tail_5')):
    for s in(1,-1): P=curve(np.array([(x+4,s*3,z),(x-3,s*(5+L*.45),z+L*.25),(x-12,s*(6+L*.95),z+L*.55)]),12); q=np.linspace(0,1,12); tube(horn,P,4.2*(1-q**1.4)+.15,9,bone)
for x,y,z,L in ((62,0,139,24),(36,0,146,30),(8,0,145,30),(-20,0,141,27),(-46,0,134,23)):
    for s in(1,-1): P=curve(np.array([(x+5,s*9,z-9),(x-2,s*11,z+L*.4),(x-15,s*13,z+L)]),14); q=np.linspace(0,1,14); tube(horn,P,6.2*(1-q**1.35)+.15,10,'chest' if x>20 else 'spine' if x>-30 else 'hips')
horns=horn.make('Horn','K_Horn')'''
run('Keiler',("'Art/Keiler'","'Art/Dornpanzer'"),("horns=horn.make('Horn','K_Horn')",HORN),
 ("[(119,11,66),(123,20,62),(129,30.5,64),(134.5,37,74),(136,38,87),(132.5,34.5,99)]","[(98,13,104),(95,22,110),(90,32,119),(84,38,131),(76,40,143),(66,39,152)]"),("5.0*(1-q**2.1)","5.6*(1-q**1.6)"),("[(128,9,71),(131,15.5,71),(135,19.5,77),(136,20,85)]","[(120,12,66),(124,18,66),(129,22,70),(131,23,77)]"),
 ("up=rng.uniform(.13,.24)+.08*back","up=rng.uniform(.16,.30)+.26*back"),("moss=np.clip(rng.normal(.25+.5*back*(np.abs(p[i,0])<70),.25),0,1)","moss=0."),
 ("fur(hair,srf,ss(.62,.9,nn[:,2])*(x<70)","0 and fur(hair,srf,ss(.62,.9,nn[:,2])*(x<70)"),("n_(1700),27,5.2","n_(500),17,4.2"),("n_(1900),13","n_(700),9"),("n_(1700),25,4.8","n_(500),14,4.0"),
 R('176,78,30','186,104,50'),R('58,44,38','120,82,54'),R('214,122,52','230,160,88'),R('96,78,60','170,126,82'),R('70,58,46','140,98,62'),R('84,58,42','150,98,60'),
 ("rgb(56,43,37),P.shape),rgb(88,70,58)","rgb(148,104,70),P.shape),rgb(200,154,108)"),R('34,27,25','86,54,38'),R('40,31,28','104,68,46'),R('78,63,55','172,126,88'),R('146,96,84','150,104,72'),("disc=ss(148.5,150.5,x)","disc=0*x"),("F.ball((147.5,0,71),(4.6,12.8,11.2),2.5,rot=-10)","F.ball((141,0,73),(11,11,13),7,rot=-24); F.limb([(112,0,96,11),(130,0,86,10.5),(142,0,79,8)],8)"),("F.ball((150.5,s*5.2,72.5),(3.4,2.5,3.4)","F.ball((147.5,s*7.2,74.5),(3.4,2.3,2.4)"),("((a-5.2)/2.6)**2+((z-72.5)/3.5)**2))*(x>146)","((a-7.2)/2.6)**2+((z-74.5)/2.6)**2))*(x>143)"),R('24,18,18','60,34,26'),R('48,38,34','116,78,54'),
 ("[rgb(52,74,72),rgb(60,78,62),rgb(48,66,76),rgb(72,78,58)]","[rgb(168,104,62),rgb(190,130,80),rgb(150,84,52),rgb(206,152,98)]"),R('26,36,38','92,48,32'),R('104,120,98','226,184,128'),R('108,82,48','120,58,34'),R('128,140,108','232,190,134'),
 ("preview('Keiler'","preview('Dornpanzer'"),("views(Path(shots),'Keiler'","views(Path(shots),'Dornpanzer'"),("export(rig,'Keiler'","export(rig,'Dornpanzer'"),("'Keiler.blend'","'Dornpanzer.blend'"))
