"""Writes the input route of the test bot from the layout: Source/SpielPrototyp/Tests/Waldroute.inl. Plain Python."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
JUMP,GRIP,LOW,RISE,CLIMB=1,2,3,4,5
def along(n,first=0,last=0):
    c,w,t=deck(n,50.); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; L=s[-1]
    u=np.linspace(first,L-last,max(2,int((L-first-last)/260)+1)); return [[*(float(np.interp(a,s,c[:,k])) for k in range(3)),0] for a in u]
def end(p,action): p[-1][3]=action; return p
def slide(p,g):
    """Same marks as on Traverse: press 5.6 m, release 3.6 m before the middle of the gate."""
    x,y,yaw,z,h=GATES[g]; a=math.radians(yaw); d=[(q[0]-x)*math.cos(a)+(q[1]-y)*math.sin(a) for q in p]; i=next(k for k,v in enumerate(d) if v>-560)
    keep=[q for q,v in zip(p,d) if not -560<v<60]; j=len([1 for v in d if v<=-560]); c=math.cos(a); s=math.sin(a)
    at=lambda b: float(min(deck(GATE_AT[g][0])[0],key=lambda q: math.hypot(q[0]-x+b*c,q[1]-y+b*s))[2])   # the walkway may climb towards the gate
    return keep[:j]+[[x-560*c,y-560*s,at(560),LOW],[x-360*c,y-360*s,at(360),RISE],[x,y,z,0]]+keep[j:]
top=lambda n,dx=0,dy=0:[[STUMPS[n][0]+dx,STUMPS[n][1]+dy,STUMPS[n][3],0]]
M4=along('M4',150,95); LINES={
 'M':[[*START,ground(*START),0]]+end(slide(along('M1',0,70),'T1'),JUMP)+end(along('M2',60,70),JUMP)+end(along('M3',60,330),GRIP)+end(M4,CLIMB)+top('H1',-150,0),
 'K':top('H1',60,-120)+end(along('K1',30,330),GRIP)+along('K2',150,0)+top('H4'),
 'N':[[6950,4150,ground(6950,4150),0]]+end(along('N1',0,70),JUMP)+end(along('N2',60,70),JUMP)+end(along('N3',60,330),GRIP)+along('N4',150,0)+[[-7700,3500,ground(-7700,3500),0]],
 'A':[[-6950+MOVE[0],-2350+MOVE[1],ground(-6950+MOVE[0],-2350+MOVE[1]),0]]+end(slide(along('A1',0,70),'T4'),JUMP)+end(along('A2',60,70),JUMP)+end(along('A3',60,330),GRIP)+end(along('A4',150,95),CLIMB)+top('H5',-120,60),
 'S':[[-6950,-2350,ground(-6950,-2350),0]]+end(slide(along('S1',0,70),'T3'),JUMP)+end(along('S2',60,70),JUMP)+end(along('S3',60,330),GRIP)+end(along('S4',150,95),CLIMB)+top('H3',-120,60)+slide(along('K5',60,0),'T2')+top('H1',0,-120),
}
out=['// Written by Tools/Leuchtwald/Laufweg.py. x, y, floor, action: 1 jump, 2 grip, 3 low, 4 rise, 5 climb.','struct FMark{double x,y,z;int act;};']
for k,v in LINES.items(): out.append('static const FMark Weg%s[]={%s};'%(k,','.join('{%.0f,%.0f,%.0f,%d}'%tuple(q) for q in v)))
(ROOT/'Source/SpielPrototyp/Tests/Waldroute.inl').write_text('\n'.join(out)+'\n',encoding='utf8'); print({k:len(v) for k,v in LINES.items()})
