"""Own textures for the forest: tileable moss (colour, normal, rough/height) and the ground mask of the map. Plain Python with numpy."""
import sys, zlib, struct; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
OUT=ROOT/'Art/Leuchtwald/Texturen'; OUT.mkdir(parents=True,exist_ok=True)
def png(name,a):
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8); h,w=a.shape[:2]; raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes()
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    (OUT/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
def band(n,lo,hi,seed,stretch=None,angle=0):
    """Periodic band-passed noise, optionally drawn out into fibres."""
    f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f,f); c,s=math.cos(angle),math.sin(angle); u,v=fx*c+fy*s,-fx*s+fy*c
    r=np.hypot(u*(stretch or 1),v); g=np.exp(-((np.log(r+1e-6)-math.log(math.sqrt(lo*hi)))/(math.log(hi/lo)/2+.15))**2)
    x=np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n,n)))*g).real; return x/x.std()
def normal(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([-dx,-dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1)[...,None]; return n*.5+.5
import os
if 'boden' in sys.argv: png_=png; png=lambda name,a: png_(name,a) if name=='T_Boden_M' else None
n=1024 if 'boden' not in sys.argv else 64
fib=np.max([band(n,60,190,i,4.5,i*math.pi/9) for i in range(9)],0); fib=(fib-fib.min())/np.ptp(fib)
tuft=band(n,7,22,50)*.5+band(n,22,60,51)*.5; tuft=np.clip(.5+.22*tuft,0,1); hgt=np.clip(.50*tuft+.62*fib**1.4,0,1); hgt=(hgt-hgt.min())/np.ptp(hgt)
big=np.clip(.5+.25*band(n,2,6,60),0,1); mixc=lambda a,b,t: np.array(a)[None,None]*(1-t[...,None])+np.array(b)[None,None]*t[...,None]
col=mixc((.045,.085,.055),(.30,.42,.13),hgt**1.25); col=col*mixc((.70,.95,1.12),(1.18,1.05,.72),big); png('T_Moos_C',col**(1/1.35)); png('T_Moos_N',normal(hgt,7.)); png('T_Moos_ORM',np.stack([.45+.55*hgt,.80+.15*(1-hgt),hgt],-1))
SPAN=60480.; m=2048; c=(np.arange(m)+.5)/m*SPAN-SPAN/2; X,Y=np.meshgrid(c,c)
nx=band(m,14,50,3)*.5+band(m,50,160,4)*.4; d=distance(ROUTE,X,Y); worn=np.clip(smooth(290,70,d+70*nx),0,1); f=distance(FEET,X,Y); worn=np.maximum(worn,.8*smooth(500,150,f+80*nx))
moss=np.clip(.5+.34*band(m,5,16,5)+.22*nx,0,1)*(1-.75*worn); shore=np.maximum(smooth(300,40,np.where(edge(X,Y)<1.2,bank(X,Y),9e9)+45*nx),smooth(320,20,pond(X,Y)+45*nx))
png('T_Boden_M',np.stack([worn,moss,shore],-1)); print('BILDER',sorted(p.name for p in OUT.glob('*.png')))
