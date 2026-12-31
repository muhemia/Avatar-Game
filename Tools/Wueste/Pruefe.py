"""Checks the race track without Unreal: slope and width of the lane, free passes, distances. Plain Python, exit code 1 on a fault."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
import json
from Plan import *
bad=0
def say(ok,*a):
    global bad
    bad+=not ok; print('ok  ' if ok else 'BAD ',*a)
K=json.loads((ROOT/'Art/Wueste/Karte.json').read_text())
for o in (-3600,-1800,0,1800,3600):
    p=np.array([track(s,o)[:2] for s in np.arange(0,LAP,100)]); z=height(p[:,0],p[:,1]); s=np.linalg.norm(np.diff(p,axis=0),axis=1); sl=np.degrees(np.arctan(np.abs(np.diff(z))/np.maximum(s,1))); say(sl.max()<9,'lane %d: slope max %.1f, height %.0f to %.0f'%(o,sl.max(),z.min(),z.max()))
block=[m for m in K['stat'] if m[8] and m[9]!='Grenze']; r=np.array([[m[1],m[2],{'Tafelfels':560,'Nadel_0':170,'Nadel_1':230,'HUELLE':30}.get(m[0],110)*(m[4][0] if m[0]!='HUELLE' else 1)] for m in block if m[0]!='Felsbogen' and math.dist(m[1:3],BLOSSOM)>1]); gap=np.abs(offset(r[:,0],r[:,1]))-r[:,2]; say(gap.min()>HALF-420,'nearest solid piece to the middle line %.0f'%gap.min())
for x in PASSES:
    y=np.arange(-9000,9001,100.); z=height(np.full_like(y,x),y); free=min(np.hypot(r[:,0]-x,r[:,1]-v).min() for v in y); say(np.degrees(np.arctan(np.abs(np.diff(z))/100)).max()<14,'pass %.0f: slope %.1f, nearest stone %.0f'%(x,np.degrees(np.arctan(np.abs(np.diff(z))/100)).max(),free))
for n in DECKS: c,w,t=deck(n); low=(c[:,2]-t-height(c[:,0],c[:,1]))[np.abs(offset(c[:,0],c[:,1]))<HALF]; say(low.min()>700,'aqueduct',n,'clearance %.0f'%low.min())
t=np.array(TRAIL); near=[]
for a,b in zip(t,np.roll(t,-1,0)):
    q=a+(b-a)*np.linspace(0,1,40)[:,None]; near+= [np.hypot(q[:,0]-x,q[:,1]-y).min() for n in HURDLES for x,y in curve(hurdle_line(n),40.)]+[np.hypot(q[:,0]-GATES[n][0],q[:,1]-GATES[n][1]).min()-250 for n in GATES]
say(min(near)>130,'trail of Sahir clears walls and arches by %.0f'%min(near)); say(all(abs(o)+L/2<HALF-300 for _,o,L in HURDLES.values()),'walls leave a way round'); say(edge(ROUTE[:,0],ROUTE[:,1]).max()<.8,'lane inside'); say(offset(*DEN)<-HALF-1500,'den on the island')
print('PLAN','BAD %d'%bad if bad else 'OK'); sys.exit(bool(bad))
