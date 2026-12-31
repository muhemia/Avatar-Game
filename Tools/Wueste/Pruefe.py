"""Checks the layout without Unreal: free lanes for animals and hunter. Plain Python, exit code 1 on a fault."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
bad=0
def say(ok,*a):
    global bad
    bad+=not ok; print('ok  ' if ok else 'BAD ',*a)
s=np.linalg.norm(np.diff(ROUTE,axis=0),axis=1); z=height(ROUTE[:,0],ROUTE[:,1]); sl=np.degrees(np.arctan(np.abs(np.diff(z))/s)); say(sl.max()<16,'route %.0f m, slope max %.1f, edge max %.2f'%(s.sum()/100,sl.max(),edge(ROUTE[:,0],ROUTE[:,1]).max())); say(edge(ROUTE[:,0],ROUTE[:,1]).max()<.95,'route inside'); say(pond(ROUTE[:,0],ROUTE[:,1]).min()>1.3,'route dry %.2f'%pond(ROUTE[:,0],ROUTE[:,1]).min())
for n in DECKS:
    c,w,t=deck(n); g=height(c[:,0],c[:,1]); a=np.degrees(np.arctan(np.abs(np.diff(c[:,2]))/np.hypot(*np.diff(c[:,:2],axis=0).T))); d=distance(ROUTE,c[:,0],c[:,1]); low=(c[:,2]-t-g)[d<w/2+230]
    say(a.max()<20,n,'len %.0f m, slope %.1f'%(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()/100,a.max())); say(not len(low) or low.min()>300,n,'clearance over route',round(low.min()) if len(low) else '-'); say(edge(c[:,0],c[:,1]).max()<.96,n,'edge %.2f'%edge(c[:,0],c[:,1]).max()); say(pond(c[:,0],c[:,1]).min()>1.1 or c[:,2].min()>200,n,'pond')
    if DECKS[n][0][0][2] is not None and DECKS[n][0][-1][2] is not None: say((c[:,2]-g).min()>200,n,'min height over ground %.0f'%(c[:,2]-g).min())
for n,(x,y,r,t) in STUMPS.items(): say(distance(ROUTE,x,y)-r>330,'stump',n,(round(x),round(y)),'route gap %.0f'%(distance(ROUTE,x,y)-r),'edge %.2f'%edge(x,y))
for n in WALLS: q=wall_line(n); say(distance(ROUTE,q[:,0],q[:,1]).min()>380,'wall',n)
for n,v in VINES.items(): say(distance(ROUTE,*v[4][:2])>420,'support',n,'route gap %.0f'%distance(ROUTE,*v[4][:2])); say(all(np.hypot(deck(d)[0][:,0]-v[4][0],deck(d)[0][:,1]-v[4][1]).min()>DECKS[d][1]/2+200 for d in DECKS),'support',n,'clear of decks')
for a in DECKS:
    for b in DECKS:
        if a<b:
            p,q=deck(a)[0],deck(b)[0]; dist=np.hypot(p[:,None,0]-q[None,:,0],p[:,None,1]-q[None,:,1]); i,j=np.unravel_index(dist.argmin(),dist.shape)
            if dist[i,j]<(DECKS[a][1]+DECKS[b][1])/2+80 : print('    near',a,b,'%.0f'%dist[i,j],'dz %.0f'%(q[j][2]-p[i][2]))
print('PLAN','BAD %d'%bad if bad else 'OK'); sys.exit(bool(bad))
