"""Own tileable textures for sand, layered sandstone and masonry plus the ground mask of the map. Computed noise only, no pictures from elsewhere.
Plain Python with numpy (the one inside Blender) -> Art/Wueste/Texturen/*.png"""
import sys, zlib, struct; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from concurrent.futures import ProcessPoolExecutor
from Plan import *
OUT=ROOT/'Art/Wueste/Texturen'
def png(name,A):
    A=(np.clip(A,0,1)*255+.5).astype(np.uint8); h,w,c=A.shape; raw=np.concatenate([np.zeros((h,1),np.uint8),A.reshape(h,-1)],1).tobytes(); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); (OUT/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[c],0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b'')); print('BILD',name,A.shape,flush=True)
def fbm(n,lo,hi,slope,seed,ax=1.,ay=1.):
    """Tileable noise with frequencies lo..hi cycles per tile, 0..1, unit spread. ax, ay stretch it."""
    r=np.random.default_rng(seed); fy=np.fft.fftfreq(n)[:,None]*n*ay; fx=np.fft.rfftfreq(n)[None]*n*ax; f=np.hypot(fx,fy); a=np.where((f>=lo)&(f<=hi),np.maximum(f,1e-6)**-slope,0); g=np.fft.irfft2(a*np.exp(2j*np.pi*r.random(a.shape)),s=(n,n)); g=(g-g.mean())/g.std(); return .5+.5*np.tanh(g*.62)
def normal(H,k):
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*k; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*k; v=np.stack([-gx,-gy,np.ones_like(H)],2); return v/np.linalg.norm(v,axis=2,keepdims=True)*.5+.5
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
c_=lambda *v: np.array(v,float)/255
S=lambda a,b,x: smooth(a,b,x)
def sand(n=2048):
    """Wind ripples, 14 per tile, that fork and fade."""
    v,u=np.mgrid[0:n,0:n]/n; w=fbm(n,1,5,1.6,1)-.5; w2=fbm(n,4,14,1.4,2)-.5; ph=(u*14+v*2+1.9*w+.55*w2)%1.; rip=np.where(ph<.7,S(0,.7,ph),1-S(.7,1.,ph)); amp=.35+.65*S(.25,.7,fbm(n,1,4,1.2,3)); grain=fbm(n,300,1000,.1,4); lump=fbm(n,2,24,1.5,5); H=rip*amp+.30*lump+.10*grain
    C=mix(np.broadcast_to(c_(196,142,86),(n,n,3)),c_(232,188,128),np.clip(.15+.55*rip*amp+.35*lump,0,1)); C=C*(.90+.20*grain)[...,None]; dark=S(.80,.93,fbm(n,300,900,.0,6)); C=mix(C,c_(122,78,48),dark*.45); png('T_Sand_C',C); png('T_Sand_N',normal(H,5.)); png('T_Sand_ORM',np.stack([.80+.20*rip,.80-.10*grain,H/1.4],2))
def pan(n=1024):
    """Baked clay with cracks: distance to the two nearest of scattered points."""
    r=np.random.default_rng(7); p=r.random((150,2)); v,u=np.mgrid[0:n,0:n]/n; wx=(fbm(n,3,30,1.3,8)-.5)*.035; wy=(fbm(n,3,30,1.3,9)-.5)*.035; d1=np.full((n,n),9.); d2=d1.copy(); idx=np.zeros((n,n),int)
    for i,(a,b) in enumerate(p):
        dx=np.abs(u+wx-a); dx=np.minimum(dx,np.abs(1-dx)); dy=np.abs(v+wy-b); dy=np.minimum(dy,np.abs(1-dy)); d=np.hypot(dx,dy); near=d<d1; d2=np.where(near,d1,np.minimum(d2,d)); idx=np.where(near,i,idx); d1=np.where(near,d,d1)
    gap=S(.0,.0075,d2-d1); tone=r.random(150)[idx]; g=fbm(n,40,400,.6,10); H=gap*(1-.35*S(.012,.0,d2-d1))+.18*g+.1*tone; C=mix(np.broadcast_to(c_(172,122,78),(n,n,3)),c_(208,162,112),.35*tone+.65*g); C=mix(c_(84,52,34)*np.ones((n,n,3)),C,.25+.75*gap); png('T_Lehm_C',C); png('T_Lehm_N',normal(H,4.)); png('T_Lehm_ORM',np.stack([.55+.45*gap,.86-.12*g,H/1.3],2))
def rock(n=2048):
    """Layered sandstone. V is height: hard bands stand out, soft ones are pitted."""
    v,u=np.mgrid[0:n,0:n]/n; bend=(fbm(n,1,4,1.7,11)-.5)*.045; y=(v+bend)%1.; r=np.random.default_rng(12); k=26; cut=np.sort(np.r_[0,r.random(k-1)]); lay=np.searchsorted(cut,y,side='right')-1; tone=r.random(k)[lay]; hard=r.random(k)[lay]; wid=np.diff(np.r_[cut,1.])[lay]; pos=(y-cut[lay])/np.maximum(wid,1e-4); seam=np.minimum(pos,1-pos)*wid; joint=S(0,.0035,seam)
    fine=fbm(n,20,700,.7,13,ax=1.,ay=.16); lines=fbm(n,12,900,.75,14,ax=9.,ay=1.); pits=S(.62,.86,fbm(n,18,120,.6,15,ax=1.,ay=1.6))*(1-hard); crack=np.abs(fbm(n,1,9,1.3,16,ax=1.6,ay=.5)-.5); cr=S(.008,.0,crack)*.8; H=.55*hard+.35*joint+.22*fine+.28*lines-.55*pits-.7*cr
    pal=np.array([c_(178,96,56),c_(206,128,76),c_(222,160,104),c_(156,76,48),c_(232,186,134),c_(190,112,68)]); i=(tone*5.999).astype(int); C=pal[i]; C=mix(C,pal[(i+1)%6],.5*lines); C=C*(.74+.26*fine+.16*lines)[...,None]; C=mix(C,c_(92,46,34),.55*(1-joint)+.0*pits); C=mix(C,c_(96,50,36),np.clip(.5*pits+cr,0,1)*.8); varnish=S(.55,.85,fbm(n,1,12,1.2,17,ax=3.,ay=.5)); C=mix(C,c_(86,50,42),varnish*.32)
    png('T_Fels_C',C); png('T_Fels_N',normal(H,6.)); png('T_Fels_ORM',np.stack([np.clip(.55+.30*joint+.2*fine-.3*pits-.4*cr,0,1),.80-.14*hard+.08*fine,np.clip(H*.6+.25,0,1)],2))
def masonry(n=2048):
    """Cut blocks, 6 courses per tile of 300 cm, running bond, worn joints with sand in them."""
    v,u=np.mgrid[0:n,0:n]/n; wx=(fbm(n,4,40,1.3,20)-.5)*.006; wy=(fbm(n,4,40,1.3,21)-.5)*.006; rows=6; y=((v+wy)%1)*rows; j=y.astype(int)%rows; r=np.random.default_rng(22); H=np.zeros((n,n)); tone=H.copy(); gap=H.copy(); 
    for q in range(rows):
        cuts=np.sort((np.arange(4)/4+.5/4*(q%2)+r.uniform(-.045,.045,4))%1); x=(u+wx)%1; i=np.searchsorted(cuts,x,side='right')-1; w=np.where(i<0,x-cuts[-1]+1,x-cuts[i]); nxt=np.where((i<0)|(i==3),cuts[0]+1-cuts[-1],np.r_[cuts,9][np.clip(i+1,0,4)]-cuts[i]); dx=np.minimum(w,nxt-w); dy=np.minimum(y-j,1-(y-j))/rows; k=3e-3; d=-np.log(np.exp(-dx/k)+np.exp(-dy/k))*k; m=j==q; gap[m]=S(.0008,.0075,d)[m]; tone[m]=r.random(4)[i][m]
    g=fbm(n,8,600,.8,23); chip=S(.70,.9,fbm(n,10,60,1.,24)); tool=fbm(n,60,900,.3,25,ax=.2,ay=1.); H=gap*(.9+.25*tone)-.35*chip*gap+.22*g+.06*tool; C=mix(np.broadcast_to(c_(184,128,82),(n,n,3)),c_(226,180,128),np.clip(.15+.6*tone+.35*g-.1,0,1)); C=C*(.80+.25*g)[...,None]; C=mix(C,c_(128,78,52),chip*.45); C=mix(c_(150,104,66)*np.ones((n,n,3)),C,.2+.8*gap); stain=S(.6,.9,fbm(n,1,10,1.2,26,ax=3.,ay=.4)); C=mix(C,c_(98,64,48),stain*.32); png('T_Quader_C',C); png('T_Quader_N',normal(H,5.)); png('T_Quader_ORM',np.stack([.5+.5*gap,.84-.1*g,np.clip(H*.7,0,1)],2))
def mask(n=2048,m=1024):
    """Ground of the map, one texture over the whole rectangle. R worn lane, G dry grass, B wet, A clay instead of sand. Green round the pond comes from the material."""
    x=((np.arange(n)+.5)/n-.5)*NX*CELL; y=((np.arange(m)+.5)/m-.5)*NY*CELL; X,Y=np.meshgrid(x,y); w=fbm(n,3,60,1.2,30)[:m]-.5; w2=fbm(n,20,240,1.,31)[:m]-.5; off=offset(X,Y); d=np.abs(off)+w*900+w2*260; p=pond(X,Y)+w*.12
    # three darker ruts where everybody runs
    rut=sum(np.exp(-((off+w*420-q)/r)**2) for q,r in ((-1500,300),(150,420),(1750,280))); lane=S(HALF+350,HALF-500,d); grass=S(HALF-150,HALF+750,d)*S(1.02,1.16,p); far=np.clip(edge(X,Y)-1,0,1)*15000
    clay=np.clip(lane*(.42+.5*rut+.9*w),0,1); den=S(1300,600,np.hypot(X-DEN[0],Y-DEN[1])+w*500); M=np.stack([np.clip(lane*(.55+.45*rut),0,1),grass*(1-den)*S(1500,300,far)*np.clip(.75+1.1*w+.7*w2,.2,1),S(1.18,1.0,p),np.maximum(clay,den)],2); png('T_Wueste_M',M)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); jobs=dict(sand=sand,pan=pan,rock=rock,masonry=masonry,mask=mask); pick=sys.argv[1:] or list(jobs)
    with ProcessPoolExecutor(5) as ex: [f.result() for f in [ex.submit(jobs[k]) for k in pick]]
