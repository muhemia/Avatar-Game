"""Writes the places of the first journey for the desert: Saved/WuestenReise.inl. Same steps as the forest, along line M of Plan.py."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
def floor(n,s):
    """Point of line A at local distance s, on its walkway."""
    x,y=place('A',s,0); c=deck(n)[0]; i=int(np.argmin(np.hypot(c[:,0]-x,c[:,1]-y))); return [round(float(v)) for v in c[i]]
v=lambda p,up=0: '{%d,%d,%d}'%(p[0],p[1],p[2]+up)
Y=LINES['A'][1]; W=WALLS['WA']; V_=VINES['VA']; S=[*map(round,START),round(ground(*START))]; H=STUMPS['H1']; edge_=place('A',11240,0); aim=place('A',8900,0); K=deck('K1')[0]; b=K[int(len(K)*.36)]; look=math.degrees(math.atan2(b[1]-H[1],b[0]-H[0])); first=floor('A1',1000); yaw0=math.degrees(math.atan2(first[1]-S[1],first[0]-S[0]))
R=[('Maus','Sieh dich um','Unter der Sonne bleibt nichts lange verborgen','Gut',v(S),yaw0,'{}'),
 ('W + Shift','Lauf die alte Rampe hinauf','Shift gedrückt halten, mit der Maus lenken','Schnell wie der Wind',v(S),yaw0,v(first)),
 ('C','Rutsch unter dem Steinbogen durch','Im vollen Lauf kurz vor dem Bogen antippen','Sauber durch',v(floor('A1',540)),Y,v(floor('A1',1980),40)),
 ('Leertaste','Spring an der Kante mit den Agaven','Shift halten. In der Luft geht ein zweiter Sprung','Guter Sprung',v(floor('A1',1900)),Y,v(floor('A2',3500),75)),
 ('Leertaste, dann W + Shift','Lauf an der Ziegelwand entlang','An der Kante abspringen und nah an der Wand bleiben','Die Wand trägt dich',v(floor('A2',4015)),Y,'{%d,%d,560}'%place('A',5800,0)),
 ('E halten','Greif im Sprung die Ranke','Im Aufschwung nach vorn mit der Leertaste abspringen','Weit geflogen',v(floor('A3',6665)),Y,'{%d,%d,650}'%(V_[0],V_[1])),
 ('Q, dann W','Kletter auf den Felsturm','Anlaufen, am Fels Q drücken und W halten','Jetzt bist du auf dem Hochweg',v(floor('A4',9860)),Y,'{%d,%d,1010}'%edge_),
 ('Maus rechts, dann links','Triff die leuchtende Blüte','Rechts zielen, links gedrückt halten, bei voller Spannung loslassen','Ruhige Hand','{%d,%d,%d}'%(H[0],H[1],H[3]),look,'{}')]
out=['// Written by Tools/Wueste/Reise.py. Lessons, blossom and title views of the desert.','static const FLesson WuesteLessons[]={']+['    {TEXT("%s"),TEXT("%s"),TEXT("%s"),TEXT("%s"),%s,%.0f,%s},'%r for r in R]+['};','static const V WuesteBlossom(%d,%d,%d);'%tuple(b)]
g=lambda x,y,z: '{%d,%d,%d}'%(x,y,ground(x,y)+z)
out+=['static const FShot WuesteTitles[]={','    {%s,%s,{-3,24,0},{-3,30,0},74,17},'%(g(-6200,2300,260),g(-5900,2500,290)),'    {%s,%s,{8,166,0},{9,172,0},78,15},'%(g(4600,-5200,220),g(4400,-4900,240)),'    {{-11500,-5200,2300},{-11000,-5000,2200},{-13,26,0},{-12,22,0},80,17},','    {%s,%s,{5,128,0},{6,134,0},76,14}};'%(g(-7300,6500,200),g(-7450,6700,220))]
(ROOT/'Saved/WuestenReise.inl').write_text('\n'.join(out)+'\n',encoding='utf8'); print('\n'.join(out))
