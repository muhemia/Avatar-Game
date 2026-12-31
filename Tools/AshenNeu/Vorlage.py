"""Cards for the choice of the hunter, cut from the concept picture of the Ashen: twice the size, sharpened, backdrop in the light of each one.
blender -b --python Tools/AshenNeu/Vorlage.py      then Tools/AshenNeu/Unreal.ps1 Bilder"""
import numpy as np, OpenImageIO as oiio
from pathlib import Path
B=oiio.ImageBufAlgo; root=Path(__file__).resolve().parents[2]; src=oiio.ImageBuf(str(next((root.parent/'assets/bilder').glob('Vier farbenfrohe*'))))
W,H=348,464; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def buf(a): b=oiio.ImageBuf(oiio.ImageSpec(a.shape[1],a.shape[0],a.shape[2],'float')); b.set_pixels(oiio.ROI(),a.astype(np.float32).copy()); return b
def blur(a,r): return B.make_kernel and B.convolve(buf(a),B.make_kernel('gaussian',r,r)).get_pixels('float').reshape(a.shape)
for name,x,y,tint in(('Rot',88,0,(1.0,.50,.36)),('Violett',470,6,(.66,.60,1.12)),('Gelb',850,8,(1.10,.84,.46))):
    a=B.cut(src,oiio.ROI(x,x+W,y,y+H)).get_pixels('float').reshape(H,W,-1)[...,:3]
    # backdrop: close to the smooth grey brown plane behind him and without texture, also between arm and body
    X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); A=np.stack([np.ones_like(X),X,Y,X*X,Y*Y,X*Y,Y**3,X*Y*Y],-1).reshape(-1,8); P=a.reshape(-1,3); g=a.mean(-1,keepdims=True); rough=np.sqrt(np.maximum(blur(g*g,9)-blur(g,9)**2,0)).ravel(); base=np.median(a[:60,-25:].reshape(-1,3),0); ok=(np.abs(P-base).max(1)<.10)&(rough<.014)
    for _ in range(8): c=np.linalg.lstsq(A[ok],P[ok],rcond=None)[0]; d=np.abs(P-A@c).max(1); ok=(d<.05)&(rough<.014)
    def grow(q): n=q.copy(); n[1:]|=q[:-1]; n[:-1]|=q[1:]; n[:,1:]|=q[:,:-1]; n[:,:-1]|=q[:,1:]; return n
    d=d.reshape(H,W); core=ok.reshape(H,W); reach=~core
    for _ in range(3): reach=grow(reach)
    reach=~reach
    for _ in range(4): reach=grow(reach)&core
    for _ in range(9): reach=grow(reach)&(d<.075)
    for _ in range(40): reach=grow(reach)&((d<.045)|reach)
    m=ss(.25,.85,np.clip(blur(reach.astype(float)[...,None],3),0,1))
    big=lambda q:B.resize(buf(q),filtername='lanczos3',roi=oiio.ROI(0,W*2,0,H*2,0,1,0,q.shape[2])).get_pixels('float').reshape(H*2,W*2,-1)
    f=np.clip(big(a),0,1); m=np.clip(big(m),0,1); soft=blur(f,5); f=np.clip(f+.55*(f-soft)*(1-m),0,1)
    X,Y=np.meshgrid(np.linspace(-1,1,W*2),np.linspace(-1,1,H*2)); glow=np.exp(-((X/.75)**2+((Y+.35)/.75)**2))[...,None]
    back=f*np.array(tint)*(.42+1.05*glow); fig=np.clip((f-.5)*1.08+.5+.012,0,1); fig=fig+(fig-fig.mean(-1,keepdims=True))*.08
    o=np.clip(fig*(1-m)+back*m,0,1)*(1-.30*ss(.55,1.35,np.hypot(X*.9,Y))[...,None]); o=np.concatenate([o,np.ones_like(m)],-1)
    b=buf(np.clip(o,0,1)); b.write(str(root/f'Art/Helden/Bilder/T_Bild_{name}.png'),'uint8'); print('INFO',name,round(float(reach.mean()),3))
