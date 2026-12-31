"""Mixes the list of a filmed replay to Saved/Klang/Tonspur/Film.wav, close to what the game plays. Blender-Python: Tonspur.py"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from Kern import *
def load(n):
    with wave.open(str(OUT/(n+'.wav'))) as w: x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels())/32768
    return np.repeat(x,2,1) if x.shape[1]==1 else x
def tempo(x,p):
    if abs(p-1)<.004: return x
    i=np.arange(0,len(x)-1,p); return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
rows=[r.split() for r in (OUT/'Tonspur.txt').read_text(encoding='utf-8-sig').splitlines() if r]; end=max(float(r[2]) for r in rows)+2; y=np.zeros((n_(end),2)); C={}; loops={'Nachtwald':[(0.,.64,1.)]}
for r in rows:
    if r[0]=='L': loops.setdefault(r[1],[(0.,0.,1.)]).append((float(r[2]),float(r[3]),float(r[4]))); continue
    name,at,lv,p,away,side,reach=r[1],*map(float,r[2:]); x=tempo(C.setdefault(name,load(name)),p)
    if reach:
        u=min(1,max(0,away-reach*.09)/reach); g=10**(-46*(np.log10(1+9*u))/20)*.85; a=(side+1)*np.pi/4; x=x*g*np.array([np.cos(a),np.sin(a)])*1.2
    if at>=0: put(y,x,at*SR,lv)
for n,k in loops.items():
    x=load(n); k=np.array(k); t=np.arange(len(y))/SR; v=np.interp(t,k[:,0],k[:,1]); on=np.flatnonzero(v>0)
    if len(on): i=(np.arange(len(y))-on[0])%len(x); y+=x[i]*v[:,None]*(np.arange(len(y))>=on[0])[:,None]
a=np.abs(y); print('Spitze vor Begrenzung %.2f  ueber 1: %.4f %%  laut %.1f'%(a.max(),(a>1).mean()*100,loud(y)))
k=.7; y=np.where(a>k,np.sign(y)*(k+.28*np.tanh((a-k)/.28)),y); (OUT/'Tonspur').mkdir(exist_ok=True)
for s in range(0,int(end),5): b=y[s*SR:(s+5)*SR]; print('%3d s laut %6.1f'%(s,loud(b)),end='  ')
with wave.open(str(OUT/'Tonspur/Film.wav'),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes())
print('\nFERTIG',round(end,1))
