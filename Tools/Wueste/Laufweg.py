"""Writes the input route of the test bot: Source/SpielPrototyp/Tests/Wuestenroute.inl. Plain Python, same marks as Tools/Leuchtwald/Laufweg.py.
M: from the start over the first gate and wall up to the blossom. R: one whole lap with every gate and every wall."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
JUMP,GRIP,LOW,RISE,CLIMB=1,2,3,4,5
def lap(a,b,step=1300.):
    """Marks along the middle of the lane, swinging out to the gates and walls. Offsets follow smoothly from one obstacle to the next."""
    fix=sorted([(s,o,n) for n,(s,o) in GATE_SPOTS.items()]+[(s,o,n) for n,(s,o,_) in HURDLES.items()]); at=[x for s,o,_ in fix for x in (s-1800,s+900)]; off=[o for s,o,_ in fix for _ in (0,1)]; pairs=sorted(list(zip(at,off))+[(13200,0),(86600,0)]); at,off=zip(*pairs); O=lambda s: float(np.interp(s,at,off)); m=[]
    for s,o,n in fix:
        if not a<s<b: continue
        m+=[(s-900,LOW),(s-560,RISE)] if n in GATE_SPOTS else [(s-720,JUMP)]
    keep=lambda s: all(not s_-2000<s<s_+1100 for s_,_,_ in fix)
    m+=[(s,0) for s in np.arange(a,b,step) if keep(s)]+[(s+700,0) for s,_,_ in fix if a<s<b]+[(b,0)]; out=[]
    for s,act in sorted(m): x,y,_=track(s,O(s)); out.append([x,y,ground(x,y),act])
    return out
S0=START[0]+A-R_
stand=(-2300.,-9000.)
LINES={'M':[[*START,ground(*START),0]]+lap(S0+1300,16500)+[[*stand,ground(*stand),0]],'R':[[*START,ground(*START),0]]+lap(S0+1300,LAP-300)}
out=['// Written by Tools/Wueste/Laufweg.py. x, y, floor, action: 1 jump, 2 grip, 3 low, 4 rise, 5 climb.']
for k,v in LINES.items(): out.append('static const FMark Wueste%s[]={%s};'%(k,','.join('{%.0f,%.0f,%.0f,%d}'%tuple(q) for q in v)))
(ROOT/'Source/SpielPrototyp/Tests/Wuestenroute.inl').write_text('\n'.join(out)+'\n',encoding='utf8'); print({k:len(v) for k,v in LINES.items()})
