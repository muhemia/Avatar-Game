"""Checks Saved/Klang without ears: seam of loops, spectrum balance, clipping, and spectrogram sheets as PNG. Pruefen.py [names...]"""
import sys,zlib,struct; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from Kern import *
def load(p):
    with wave.open(str(p)) as w: x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels())/32768; return x
def png(path,img):
    h,w,_=img.shape; raw=b''.join(b'\0'+img[i].tobytes() for i in range(h)); c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); path.write_bytes(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))
def spec(x,w=300,h=150):
    m=x.mean(1); size=4096 if len(m)>SR*3 else 1024; m=np.r_[m,np.zeros(size)]; at=np.linspace(0,len(m)-size,w).astype(int); S=np.stack([np.abs(np.fft.rfft(m[i:i+size]*np.hanning(size))) for i in at],1); f=np.geomspace(40,16000,h); S=S[np.clip((f/SR*size).round().astype(int),0,size//2)][::-1]; d=np.clip((20*np.log10(S/S.max()+1e-9)+75)/75,0,1); return np.stack([255*d**.7,255*d**1.6,90+120*d*(1-d)*2],2).astype(np.uint8)
names=sys.argv[1:] or sorted(p.stem for p in OUT.glob('*.wav')); tiles=[]
for k in names:
    x=load(OUT/(k+'.wav')); m=x.mean(1); F=np.abs(np.fft.rfft(m))**2; f=np.fft.rfftfreq(len(m),1/SR); part=[F[(f>=a)&(f<b)].sum()/F.sum()*100 for a,b in ((0,120),(120,500),(500,2000),(2000,6000),(6000,24000))]
    print(f'{k:18s} {len(x)/SR:6.1f}s  <120 {part[0]:4.0f}  <500 {part[1]:4.0f}  <2k {part[2]:4.0f}  <6k {part[3]:4.0f}  >6k {part[4]:4.0f} %  naht {np.abs(x[0]-x[-1]).max():.3f} schritt {np.abs(np.diff(m)).max():.3f}  stille-ende {np.abs(x[-200:]).max():.3f}'); tiles.append(np.pad(spec(x),((0,6),(0,6),(0,0))))
while len(tiles)%4: tiles.append(np.zeros_like(tiles[0]))
png(OUT/'Bogen.png',np.concatenate([np.concatenate(tiles[i:i+4],1) for i in range(0,len(tiles),4)]).copy(order='C'))
