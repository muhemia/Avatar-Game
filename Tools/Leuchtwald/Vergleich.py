"""Proves that the first valley did not move when the map grew. Usage: Vergleich.py old/Karte.json -> also writes Saved/Modell/Karte.png, a view from above."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
import zlib, struct
a=json.loads(Path(sys.argv[1]).read_text()); b=json.loads((ROOT/'Art/Leuchtwald/Karte.json').read_text()); bad=0
def say(ok,*t):
    global bad
    bad+=not ok; print('ok  ' if ok else 'BAD ',*t)
def grid(d): n=d['size']; c=(np.arange(n)-(n-1)/2)*d['cell']; return c,np.array(d['heights']).reshape(n,n)
ca,ha=grid(a); cb,hb=grid(b); o=int(round((ca[0]-cb[0])/60)); sub=hb[o:o+len(ca),o:o+len(ca)]; X,Y=np.meshgrid(ca,ca); e=edge(X,Y); inner=(e<.97)&(passes(X,Y)>900); say(np.abs(sub-ha)[inner].max()<.11,'heights inside the valley, largest change %.2f cm'%np.abs(sub-ha)[inner].max()); say(np.abs(sub-ha)[e<.9].max()<.11,'heights in the middle %.2f'%np.abs(sub-ha)[e<.9].max())
key=lambda s:(s[0],round(s[1]),round(s[2])); old={key(s):s for s in a['stat']}; new={key(s):s for s in b['stat']}; miss=[s for k,s in old.items() if k not in new and edge(s[1],s[2])<.93]; say(not miss,'objects missing in the valley',len(miss)); lost=[s for k,s in old.items() if k not in new]; print('    cleared for the passes',len(lost)); shift=[abs(new[k][3]-s[3]) for k,s in old.items() if k in new and edge(s[1],s[2])<.93]; say(max(shift)<.3,'largest shift %.2f'%max(shift))
extra=[s for k,s in new.items() if k not in old and edge(s[1],s[2])<.93]; say(not extra,'new objects inside the valley',len(extra))
ia=sum(sum(1 for r in v if edge(r[0],r[1])<.93) for v in a['inst'].values()); ib=sum(sum(1 for r in v if edge(r[0],r[1])<.93) for v in b['inst'].values()); say(ia<=ib<ia+400,'plants in the valley',ia,ib)
from collections import Counter
print('objects',len(b['stat']),Counter(s[10] for s in b['stat']),'plants',sum(map(len,b['inst'].values())),'lights',len(b['light']),'fence',len(b['fence']))
# view from above
q=hb[::-1]; gx=np.gradient(q,axis=1); gy=np.gradient(q,axis=0); sh=np.clip(.62-(gx-gy)*.006,0,1.2); t=np.clip(q/2300,0,1)[...,None]; im=(np.array([.24,.36,.20])*(1-t)+np.array([.5,.42,.34])*t)*sh[...,None]; im[q<-14]=(.15,.35,.5); n=len(cb)
def dot(x,y,r,c):
    i=int((x-cb[0])/60); j=n-1-int((y-cb[0])/60); im[max(j-r,0):j+r+1,max(i-r,0):i+r+1]=c
for k,v in b['inst'].items():
    c=(.62,.60,.25) if 'Gras' in k else (.45,.25,.62) if 'Amethyst' in k else (.2,.4,.75) if 'Azur' in k else (.95,.7,.2) if 'Gold' in k else None
    if c:
        for r in v[::2]: dot(r[0],r[1],0,c)
for s in b['stat']:
    if s[10] in ('Riesen','Bäume','Felsen'): dot(s[1],s[2],3 if s[10]=='Riesen' else 1,(.35,.2,.1) if s[10]=='Riesen' else (.1,.24,.1) if s[10]=='Bäume' else (.6,.6,.62))
for x,y,yaw,l in b['fence']:
    for z in np.arange(-l/2,l/2+1,60): dot(x+(z if yaw==0 else 0),y+(z if yaw else 0),0,(1,.1,.1))
for name in DECKS:
    for p in deck(name)[0]: dot(p[0],p[1],1,(1,1,1))
for p in ROUTE[::2]: dot(p[0],p[1],0,(0,1,1))
p=(np.clip(im,0,1)*255).astype(np.uint8); raw=np.concatenate([np.zeros((n,1),np.uint8),p.reshape(n,-1)],1).tobytes(); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); out=ROOT/'Saved/Modell'; out.mkdir(parents=True,exist_ok=True); (out/'Karte.png').write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
print('VERGLEICH','BAD %d'%bad if bad else 'OK')
