"""Checks the layout without Unreal: free lanes for Velis and Ashen. Run with plain Python."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
bad=0
def say(ok,*a):
    global bad
    if not ok: bad+=1
    print('ok  ' if ok else 'BAD ',*a)
length=np.linalg.norm(np.diff(ROUTE,axis=0),axis=1).sum(); say(True,'route %.0f m, %.0f s at 75 km/h'%(length/100,length/2083))
z=height(ROUTE[:,0],ROUTE[:,1]); sl=np.degrees(np.arctan(np.abs(np.diff(z))/100)); say(sl.max()<16,'route slope max %.1f'%sl.max(),'edge max %.2f'%edge(ROUTE[:,0],ROUTE[:,1]).max())
for i,(x,y,s,yaw) in enumerate(GIANTS):
    g=min((np.hypot(px-x,py-y)-(girth(i,foot(i)+270,math.degrees(math.atan2(py-y,px-x))) or 0) for px,py in ROUTE[:,:2]))
    say(g>300,'giant',i,'route gap %.0f'%g)
    for n in DECKS:
        c,w,t=deck(n); g=min(np.hypot(p[0]-x,p[1]-y)-(girth(i,p[2]+100,math.degrees(math.atan2(p[1]-y,p[0]-x))) or 0)-w/2 for p in c)
        if g<120: say(g>-10,'giant',i,'deck',n,'side gap %.0f'%g)
for n in DECKS:
    c,w,t=deck(n); g=height(c[:,0],c[:,1]); a=np.degrees(np.arctan(np.abs(np.diff(c[:,2]))/np.hypot(*np.diff(c[:,:2],axis=0).T)))
    d=distance(ROUTE,c[:,0],c[:,1]); low=[(p[2]-t-q) for p,q,e in zip(c,g,d) if e<w/2+230]
    say(not low or min(low)>300,n,'len %.1f m, slope %.1f, clearance over route %s'%(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()/100,a.max(),'%.0f'%min(low) if low else '-'))
    say(a.max()<20,n,'slope')
for n,(x,y,r,t) in STUMPS.items(): say(distance(ROUTE,x,y)-r>330,'stump',n,'route gap %.0f'%(distance(ROUTE,x,y)-r))
for n,(a,b,y,s,lo,hi) in WALLS.items(): say(min(distance(ROUTE,x,y+s*80) for x in np.linspace(a,b,9))>380,'wall',n)
order={'M':['M1','M2','M3','M4'],'N':['N1','N2','N3','N4'],'S':['S1','S2','S3','S4']}
for k,v in order.items():
    for a,b in zip(v,v[1:]):
        p=deck(a)[0][-1];q=deck(b)[0][0]; print('    gap',a,b,'%.0f'%np.hypot(*(q-p)[:2]),'dz %.0f'%(q[2]-p[2]))
print('PLAN','BAD %d'%bad if bad else 'OK'); sys.exit(bool(bad))
