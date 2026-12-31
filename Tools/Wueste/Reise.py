"""Writes the row of the savanna into Source/SpielPrototyp/GroveBiom.cpp: six short lessons on the track, blossom, title views, words. Plain Python, run it after Streuung.py."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
import json
from Plan import *
v=lambda x,y,up=0: '{%d,%d,%d}'%(x,y,round(ground(x,y)+up))
S0=START[0]+A-R_; t=lambda s,o=0: track(s,o)[:2]; q=lambda a,b: math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
gate=GATE_SPOTS['T1'][0]; wall=HURDLES['H1'][0]; stand=(-2300.,-9000.); FORM=json.loads((ROOT/'Art/Wueste/Gewaechs.json').read_text()); top=FORM['Brocken_4']['top']-14
# Art as in UGroveReise::Teach: 0 look, 8 run, 9 low arch, 10 jump, 11 full speed, 7 blossom
R=[('Maus','Sieh dich um','Unter der Sonne bleibt nichts lange verborgen','Gut',v(*START),0,'{}',0),
 ('W + Shift','Lauf durch den Felsbogen','Shift gedrückt halten, mit der Maus lenken','Schnell wie der Wind',v(*START),0,v(*t(ARCHES['B1'][0]+500),170),8),
 ('C','Rutsch unter dem Steinbogen durch','Im vollen Lauf kurz vor dem Bogen antippen','Sauber durch',v(*t(gate-2600)),0,v(*t(gate),90),9),
 ('Leertaste','Spring über die Mauer','Shift halten und kurz vor der Mauer abspringen','Guter Sprung',v(*t(wall-2300)),0,v(*t(wall),130),10),
 ('Shift halten','Lauf dich auf volles Tempo','Geradeaus durch das Aquädukt. Niemand rennt so schnell wie der Gelbe','Dich holt kaum einer ein',v(*t(wall+500)),0,v(*t(18200),170),11),
 ('Maus rechts, dann links','Triff die leuchtende Blüte','Rechts zielen, links gedrückt halten, bei voller Spannung loslassen','Ruhige Hand',v(*stand),q(stand,BLOSSOM),'{}',7)]
T=lambda s: 'TEXT("%s")'%s
L=['    {TEXT("Wueste"),TEXT("Glutsenke"),{%d,%d},0,'%START,'        {']+['        {%s,%s,%s,%s,%s,%.0f,%s,%d},'%(*map(T,r[:4]),*r[4:]) for r in R]
L[-1]=L[-1][:-1]+'},'; L+=['        %s,'%v(*BLOSSOM,top),'        {']
g=lambda x,y,z: '{%d,%d,%d}'%(x,y,ground(x,y)+z)
L+=['        {%s,%s,{-2,4,0},{-2,-3,0},74,17},'%(g(-24500,-10900,210),g(-23300,-10700,230)),'        {{-39000,-15500,6200},{-36500,-15000,5900},{-15,28,0},{-14,24,0},80,17},','        {%s,%s,{3,118,0},{4,112,0},76,15},'%(g(-6300,-3300,240),g(-5900,-3500,250)),'        {%s,%s,{2,150,0},{2,157,0},76,14}},'%(g(33200,2600,260),g(32700,3600,250)),
 '        {-38000,-17500,7000},{140,60,-150},{-3000,0,300},']
W_=['Wenn die Sonne hoch steht, flirrt die Glutsenke.','Die Glutsenke kennt jetzt deinen Schritt, Ashen.','Die Savanne gibt, wer ihr folgt, bekommt.']
L+=['        '+T(x)+',' for x in W_]
A_=[('Sahir','Sahir','Sahir läuft seine Runden um die Oase.','Sahir   ·   Läuft die große Runde. Ruhig nähern oder ihn einholen','Läuft die große Runde um die Oase. Nur ein sehr schneller Jäger holt ihn ein.'),
 ('Glutmähne','die Glutmähne','Die Glutmähne wittert jeden, der ihr zu nahe kommt.','Glutmähne   ·   Ruht im Osten. Sie jagt dich: Haken schlagen, werfen, wenn sie keucht','Ruht im Schatten der Felsen im Osten. Sie wittert weit und sprintet schneller als du, aber nur kurz.'),
 ('Glutgeier','der Glutgeier','Der Glutgeier kreist über den Felsnadeln.','Glutgeier   ·   Rastet auf den Felsnadeln der Insel. Langsam gehen, im Flug weit vorhalten','Rastet auf den hohen Felsnadeln der Insel und ruft nach der Landung. Verliert glühende Federn.')]
L+=['        {']+['            {%s},'%','.join(map(T,a)) for a in A_]; L[-1]=L[-1][:-1]+'},'
L+=['        '+T(x)+',' for x in ('Folge Sahir auf der Strecke   ·   Die Raute oben zeigt die Richtung','Er flieht   ·   Shift halten und einholen, die Pässe über die Insel kürzen ab','Sie jagt dich   ·   Haken schlagen, wenn sie springt   ·   Werfen, wenn sie keucht','Glutmähne   ·   Gleich springt sie','Auf der Felsnadel','Weitere Tiere der Savanne')]
L+=['        {{TEXT("Kronengnu"),TEXT("Kronengnus")},{TEXT("Sandlaeufer"),TEXT("Sandläufer")},{TEXT("Sandfuchs"),TEXT("Sandfüchse")}},{},%d},'%len(R)]
p=ROOT/'Source/SpielPrototyp/GroveBiom.cpp'; s=p.read_bytes().decode('utf8'); crlf='\r\n' in s; s=s.replace('\r\n','\n'); i=s.index('    {TEXT("Wueste")'); j=s.index('    {TEXT("Violettgrat")',i); s=s[:i]+'\n'.join(L)+'\n'+s[j:]
p.write_bytes((s.replace('\n','\r\n') if crlf else s).encode('utf8')); print('\n'.join(L))
