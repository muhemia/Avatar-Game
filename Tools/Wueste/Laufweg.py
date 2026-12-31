"""Writes the input route of the test bot: Source/SpielPrototyp/Tests/Wuestenroute.inl. Plain Python, same marks as Tools/Leuchtwald/Laufweg.py."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
JUMP,GRIP,LOW,RISE,CLIMB=1,2,3,4,5
def along(n,first=0,last=0):
    c,w,t=deck(n,50.); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; L=s[-1]; u=np.linspace(first,L-last,max(2,int((L-first-last)/260)+1)); return [[*(float(np.interp(a,s,c[:,k])) for k in range(3)),0] for a in u]
def end(p,action): p[-1][3]=action; return p
def slide(p,g):
    """Press 5.6 m, release 3.6 m before the middle of the gate."""
    x,y,yaw,z,h=GATES[g]; a=math.radians(yaw); d=[(q[0]-x)*math.cos(a)+(q[1]-y)*math.sin(a) for q in p]; keep=[q for q,v in zip(p,d) if not -560<v<60]; j=len([1 for v in d if v<=-560]); c=math.cos(a); s=math.sin(a)
    at=lambda b: float(min(deck(GATE_AT[g][0])[0],key=lambda q: math.hypot(q[0]-x+b*c,q[1]-y+b*s))[2]); return keep[:j]+[[x-560*c,y-560*s,at(560),LOW],[x-360*c,y-360*s,at(360),RISE],[x,y,z,0]]+keep[j:]
def top(n,toward=None,by=0):
    x,y,r,z=STUMPS[n]
    if toward: d=math.dist((x,y),toward); x+=(toward[0]-x)/d*by; y+=(toward[1]-y)/d*by
    return [[x,y,z,0]]
def low(p): return [[*p,ground(*p),0]]
def line(l): return end(slide(along(l+'1',0,70),{'A':'T1','S':'T3'}[l]) if l in 'AS' else along(l+'1',0,70),JUMP)+end(along(l+'2',60,70),JUMP)+end(along(l+'3',60,330),GRIP)
LINES={'M':low(START)+line('A')+end(along('A4',150,95),CLIMB)+top('H1',place('A',9000,0),150),
 'K':top('H1',H2,120)+end(along('K1',30,330),GRIP)+along('K2',150,0)+top('H2'),
 'N':low(place('N',-380,0))+line('N')+along('N4',150,0)+low(place('N',12800,0)),
 'S':low(place('S',-380,0))+line('S')+end(along('S4',150,95),CLIMB)+top('H3',place('S',9000,0),120)+slide(along('K5',60,0),'T2')+top('H1',H3,120)}
out=['// Written by Tools/Wueste/Laufweg.py. x, y, floor, action: 1 jump, 2 grip, 3 low, 4 rise, 5 climb.']
for k,v in LINES.items(): out.append('static const FMark Wueste%s[]={%s};'%(k,','.join('{%.0f,%.0f,%.0f,%d}'%tuple(q) for q in v)))
(ROOT/'Source/SpielPrototyp/Tests/Wuestenroute.inl').write_text('\n'.join(out)+'\n',encoding='utf8'); print({k:len(v) for k,v in LINES.items()})
