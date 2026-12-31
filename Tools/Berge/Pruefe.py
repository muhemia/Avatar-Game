"""Checks the layout without Unreal and draws an overview. Plain Python -> Art/Berge/Karte.png"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
import zlib, struct
bad=0
def say(ok,*a):
    global bad
    if not ok: bad+=1
    print('ok  ' if ok else 'BAD ',*a)
sl=np.degrees(np.arctan(np.abs(np.gradient(WEG[:,2],50.)))); say(sl.max()<14,'trail %.0f m, slope max %.1f'%(LEN/100,sl.max()))
z=height(ROUTE[:,0],ROUTE[:,1]); q=np.degrees(np.arctan(np.abs(np.diff(z))/100)); say(q.max()<16,'ibex route %.0f m, slope max %.1f, edge max %.2f'%(len(ROUTE),q.max(),edge(ROUTE[:,0],ROUTE[:,1]).max()))
for r,w in ROUTES.items(): L=(len(LINES[w.l])-1)*50.; say(w.s<L-100,r,'ends at %.0f of %.0f'%(w.s,L))
for n in DECKS:
    c,w=deck(n); g=height(c[:,0],c[:,1]); a=np.degrees(np.arctan(np.abs(np.diff(c[:,2]))/np.hypot(*np.diff(c[:,:2],axis=0).T))); f=DECKS[n]['ground']; m=min(20,len(c)//4); mid=(c[:,2]-g)[m:-m]
    say(a.max()<24 and (c[:,2]-g)[25 if f[0] else 0:-25 if f[1] else None].min()>-30,'%-4s len %5.1f m slope %4.1f above ground %4.0f to %4.0f'%(n,len(c)/4,a.max(),mid.min(),mid.max()))
for n,(x,y,r,t) in NEEDLES.items(): print('    needle',n,'climb from ground %.0f'%(t-ground(x,y)))
for n,w in WALLS.items(): print('    wall',n,'ground %.0f below line'%(w['z']-ground(*((w['a']+w['b'])/2))))
for n,v in VINES.items(): print('    rope',n,'anchor above ground %.0f'%(v['at'][2]-ground(*v['at'][:2])))
if '--bild' in sys.argv:
    N=900; c=(np.arange(N)+.5)/N*45400-22700; X,Y=np.meshgrid(c,c); H=height(X,Y); gx,gy=np.gradient(H,c[1]-c[0]); s=np.clip(.55+(gx*.5-gy*.7)*.55,0,1); h=np.clip(H/5200,0,1); im=np.stack([s*(.35+.6*h),s*(.42+.5*h),s*(.40+.6*h)],-1); im[H<SEE]=(.1,.3,.6)
    def dot(p,col,r=1):
        for x,y in np.atleast_2d(p)[:,:2]: i=int((y+22700)/45400*N); j=int((x+22700)/45400*N); im[max(0,i-r):i+r+1,max(0,j-r):j+r+1]=col
    dot(ROUTE,(1,.9,.2),0)
    for n in DECKS: dot(deck(n)[0],(1,.3,.2))
    for w in WALLS.values(): dot(np.linspace(w['a'],w['b'],30),(.2,.9,1))
    for v in VINES.values(): dot(np.array(v['at']),(.3,1,.3),3)
    for v in NEEDLES.values(): dot(np.array(v),(1,.4,1),4)
    dot(np.array(START),(1,1,1),5); a=(im[::-1]*255).astype(np.uint8); raw=np.concatenate([np.zeros((N,1),np.uint8),a.reshape(N,-1)],1).tobytes(); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    ART.mkdir(parents=True,exist_ok=True); (ART/'Karte.png').write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',N,N,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
print('PLAN','BAD %d'%bad if bad else 'OK'); sys.exit(bool(bad))
