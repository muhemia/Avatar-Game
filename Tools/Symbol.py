"""Draws the program icon, own work: a crescent moon over the forest edge. Plain Python with numpy -> Build/Windows/Application.ico"""
import numpy as np, zlib, struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def picture(n,k=4):
    m=n*k; y,x=np.mgrid[0:m,0:m]; x=(x+.5)/m*2-1; y=(y+.5)/m*2-1; r=np.hypot(x,y); s=lambda a,b,v: (lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); e=2.5/m
    t=np.clip((y+1)/2,0,1)[...,None]; c=np.array([.05,.07,.17])*(1-t)+np.array([.16,.27,.42])*t
    d=np.hypot(x-.02,y+.16); glow=np.exp(-np.maximum(d-.42,0)*4.2)[...,None]; c=c+glow*np.array([.42,.27,.10])*.55
    moon=s(e,-e,d-.46)*s(-e,e,np.hypot(x-.24,y+.27)-.40); c=c*(1-moon[...,None])+np.array([1.,.72,.34])*moon[...,None]
    for base,amp,f,ph,col in ((.42,.10,9,0.3,(.09,.15,.26)),(.60,.09,13,1.4,(.045,.075,.14))):
        saw=np.abs(((x*f/2+ph)%1)*2-1); edge=base-amp*(1-saw)*(1+.45*np.sin(x*7+ph*5)); w=s(-e,e,y-edge)[...,None]; c=c*(1-w)+np.array(col)*w
    q=s(e,-e,np.abs(x)/.085+np.abs(y-.62)/.13-1)[...,None]; c=c*(1-q)+np.array([.55,.95,.9])*q
    ring=s(e,-e,np.abs(r-.945)-.03)[...,None]; c=c*(1-ring)+np.array([.86,.55,.24])*ring; a=s(e,-e,r-.975)
    p=np.dstack([np.clip(c,0,1)*a[...,None],a]).reshape(n,k,n,k,4).mean((1,3)); p[...,:3]/=np.maximum(p[...,3:],1e-4); return (np.clip(p,0,1)*255+.5).astype(np.uint8)
def png(p):
    n=len(p); raw=b''.join(b'\0'+row.tobytes() for row in p); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b'')
def dib(p):
    n=len(p); return struct.pack('<IiiHHIIiiII',40,n,2*n,1,32,0,0,0,0,0,0)+p[::-1,:,[2,1,0,3]].tobytes()+bytes(((n+31)//32*4)*n)
sizes=[16,24,32,48,64,128,256]; data=[png(picture(n)) if n==256 else dib(picture(n)) for n in sizes]; off=6+16*len(sizes); head=struct.pack('<HHH',0,1,len(sizes)); body=b''
for n,d in zip(sizes,data): head+=struct.pack('<BBBBHHII',n%256,n%256,0,0,1,32,len(d),off+len(body)); body+=d
out=root/'Build/Windows/Application.ico'; out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(head+body); (root/'Saved/Symbol.png').write_bytes(data[-1]); print(out,len(head+body))
