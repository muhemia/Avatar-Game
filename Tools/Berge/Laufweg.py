"""Writes the input routes of the test bot from the layout: Source/SpielPrototyp/Tests/Bergroute.inl. Plain Python."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
JUMP,GRIP,LOW,RISE,CLIMB=1,2,3,4,5; LINES={}
def along(n,first,last):
    c,w=deck(n,50.); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; q=np.linspace(first,s[-1]-last,max(2,int((s[-1]-first-last)/260)+1)); return [[*(float(np.interp(a,s,c[:,k])) for k in range(3)),0] for a in q]
def slide(p,g):
    x,y,yaw,z,h=gate(g); a=math.radians(yaw); c,s=math.cos(a),math.sin(a); d=[(q[0]-x)*c+(q[1]-y)*s for q in p]; at=lambda b: float(min(deck(GATES[g][0])[0],key=lambda q: math.hypot(q[0]-x+b*c,q[1]-y+b*s))[2])
    return [q for q,v in zip(p,d) if v<=-560]+[[x-560*c,y-560*s,at(560),LOW],[x-360*c,y-360*s,at(360),RISE],[x,y,z,0]]+[q for q,v in zip(p,d) if v>=60]
for r,w in ROUTES.items():
    P=w.parts; b=on(w.l,(150 if r=='Aa' else 500)); out=[]; first0=w.parts[0][1]; c0,_=deck(first0); d=c0[4,:2]-c0[0,:2]; d/=np.linalg.norm(d); s0=c0[0,:2]-d*520; out.append([*s0,ground(*s0),0]); before='start'
    for i,p in enumerate(P):
        if p[0]!='deck': before=p[0] if p[0]!='gate' else before; continue
        nx=next((q[0] for q in P[i+1:] if q[0]!='gate'),'end'); m=along(p[1],{'start':60,'jump':60,'grip':150,'climb':190}[before],{'jump':70,'grip':330,'climb':120,'end':0}[nx]); g=[q[1] for q in P[i+1:i+2] if q[0]=='gate']
        if g: m=slide(m,g[0])
        m[-1][3]={'jump':JUMP,'grip':GRIP,'climb':CLIMB,'end':0}[nx]; out+=m
        if nx=='climb': n=next(q[1] for q in P[i+1:] if q[0]=='climb'); x,y,rr,t=NEEDLES[n]; out.append([x,y,t,0])
    LINES[r]=out
m=LINES['Ga']; LINES['Reise']=[[*START,ground(*START),0]]+m
txt=['// Written by Tools/Berge/Laufweg.py. x, y, floor, action: 1 jump, 2 grip, 3 low, 4 rise, 5 climb.']+['static const FMark Berg%s[]={%s};'%(k,','.join('{%.0f,%.0f,%.0f,%d}'%tuple(q) for q in v)) for k,v in LINES.items()]
txt.append('static const struct{const TCHAR* Name;TConstArrayView<FMark> Way;} Bergwege[]={%s};'%','.join('{TEXT("%s"),Berg%s}'%(k,k) for k in LINES))
(ROOT/'Source/SpielPrototyp/Tests/Bergroute.inl').write_text('\n'.join(txt)+'\n',encoding='utf8'); print({k:len(v) for k,v in LINES.items()})
