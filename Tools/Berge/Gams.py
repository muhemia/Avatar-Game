"""Way of the hunted ibex over the flank of the mountain and pastures for the herds up there. Plain Python -> Art/Berge/Gemsweg.json, read by Tiere.py.
Two parts of the ring through the valley are replaced by climbs up to the trail and down again, along the gentlest line between the crags."""
import sys, json, heapq; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
K=json.loads((ART/'Karte.json').read_text()); S=120.; n=211; ax=(np.arange(n)-(n-1)/2)*S; X,Y=np.meshgrid(ax,ax,indexing='ij'); H=height(X,Y); gx,gy=np.gradient(H,S); G=np.hypot(gx,gy)
block=np.zeros_like(H)
for m,x,y,z,s,*r in K['stat']:
    if not r[-2]: continue
    rad=(330 if 'Schrofen' in m else 130)*max(s[0],s[1])+110; block=np.maximum(block,np.hypot(X-x,Y-y)<rad)
for d in DECKS: block=np.maximum(block,distance(deck(d,60.)[0],X,Y)<DECKS[d]['w']/2+130)
for a,b,r,_ in NEEDLES.values(): block=np.maximum(block,np.hypot(X-a,Y-b)<r+150)
for w in WALLS.values(): block=np.maximum(block,distance(np.linspace(w['a'],w['b'],30),X,Y)<200)
# trees grow close together, half their crown is enough to pass
for k,rows in K['inst'].items():
    if k.split('|')[0].startswith('Arve'):
        for q in rows:
            i,j=int(round(q[0]/S+(n-1)/2)),int(round(q[1]/S+(n-1)/2))
            if 0<=i<n and 0<=j<n: block[i,j]=1
def node(p): return tuple(int(round(v/S+(n-1)/2)) for v in p[:2])
def path(a,b):
    a,b=node(a),node(b); D={a:0.}; prev={}; q=[(0.,a)]
    while q:
        d,c=heapq.heappop(q)
        if c==b: break
        if d>D[c]: continue
        for i in(-1,0,1):
            for j in(-1,0,1):
                e=(c[0]+i,c[1]+j)
                if (i or j) and 0<=e[0]<n and 0<=e[1]<n:
                    l=math.hypot(i,j)*S; g=abs(H[e]-H[c])/l
                    if g>1.75: continue
                    v=d+l*(1+1.1*g*g+(40 if block[e] else 0))
                    if v<D.get(e,1e18): D[e]=v; prev[e]=c; heapq.heappush(q,(v,e))
    out=[b]
    while out[-1]!=a: out.append(prev[out[-1]])
    return np.array([[ax[i],ax[j]] for i,j in out[::-1]])
def top(deg,low,high):
    """Open spot on the flank in this direction and height."""
    a=np.degrees(np.arctan2(Y,X)); m=(np.abs((a-deg+180)%360-180)<9)&(H>low)&(H<high)&(block<1)&(G<.75); i=np.argmin(np.where(m,G,9)); assert m.flat[i],deg; return float(X.flat[i]),float(Y.flat[i])
ring=[tuple(p) for p in FLUCHT]; N=len(ring); trail=[]; i=0; climbs={5:(6,1700,2500),14:(15,1500,2300)}
while i<N:
    trail.append(ring[i])
    if i in climbs:
        j,lo,hi=climbs[i]; a,b=ring[i],ring[j]; deg=math.degrees(math.atan2(a[1]+b[1],a[0]+b[0])); t=top(deg,lo,hi); w=np.vstack([path(a,t),path(t,b)[1:]]); u=curve(w[::2] if len(w)%2 else np.vstack([w[::2],w[-1:]]),330.); hh=height(u[:,0],u[:,1]); bl=[int(block[node(p)]) for p in u]
        print('Steig %d Richtung %.0f bis %.0f m hoch, %d Punkte, steilstes %.0f Grad, blockiert %d'%(i,deg,hh.max()/100,len(u),math.degrees(math.atan(np.abs(np.diff(hh)/np.linalg.norm(np.diff(u,axis=0),axis=1)).max())),sum(bl))); trail+=[tuple(map(float,p)) for p in u[1:-1]]
    i+=1
herds=[top(d,lo,hi) for d,lo,hi in ((-30,1300,2100),(100,1500,2400),(175,2000,2900),(35,2300,3200))]
print('Weiden',[(round(x),round(y),round(ground(x,y))) for x,y in herds])
(ART/'Gemsweg.json').write_text(json.dumps(dict(trail=[[round(x,1),round(y,1),round(ground(x,y),1)] for x,y in trail],herds=herds)))
