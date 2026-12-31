"""Own textures of the mountain world, numpy only: slate, snow, alpine meadow, scree, conifer and herb atlas, ground mask. -> Art/Berge/Texturen
Parts run on their own and at the same time: Bilder.py fels | grund | arve | kraut | maske"""
import sys, zlib, struct; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
OUT=ART/'Texturen'; OUT.mkdir(parents=True,exist_ok=True)
def png(name,a):
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8); h,w,c=a.shape; raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes(); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    (OUT/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0))+ch(b'IDAT',zlib.compress(raw,4))+ch(b'IEND',b''))
def band(n,lo,hi,seed,stretch=1,angle=0):
    f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f,f); c,s=math.cos(angle),math.sin(angle); u,v=fx*c+fy*s,-fx*s+fy*c; r=np.hypot(u*stretch,v); g=np.exp(-((np.log(r+1e-6)-math.log(math.sqrt(lo*hi)))/(math.log(hi/lo)/2+.15))**2); x=np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n,n)))*g).real; return x/x.std()
def normal(h,k): dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([-dx,-dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1)[...,None]; return n*.5+.5
def cells(n,k,seed,sx=1.,warp=(0,0)):
    """Periodic Voronoi: value of the cell and distance to its border."""
    r=np.random.default_rng(seed); P=r.uniform(0,1,(k,2)); V=r.uniform(-1,1,k); c=(np.arange(n)+.5)/n; X,Y=np.meshgrid(c,c); X=(X+warp[0])%1; Y=(Y+warp[1])%1; f1=np.full((n,n),9.); f2=f1.copy(); val=np.zeros((n,n))
    for (px,py),v in zip(P,V):
        dx=np.abs(X-px); dx=np.minimum(dx,1-dx)*sx; dy=np.abs(Y-py); dy=np.minimum(dy,1-dy); d=np.sqrt(dx*dx+dy*dy); m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); val=np.where(m,v,val); f1=np.where(m,d,f1)
    return val,f2-f1
mixc=lambda a,b,t: np.array(a)[None,None]*(1-t[...,None])+np.array(b)[None,None]*t[...,None]
norm=lambda h: (h-h.min())/np.ptp(h)
R=np.random.default_rng(7); u=R.uniform; teil=set(sys.argv[1:]); want=lambda k: not teil or k in teil
n=1024
# slate: layers, broken faces, cracks, a little ochre lichen
if want('fels'):
    wx,wy=band(n,9,60,8),band(n,9,60,9); v,b=cells(n,70,1,.40,(wx*.0045,wy*.0060)); v2,b2=cells(n,420,15,.42,(wx*.0035,wy*.0035)); lay=band(n,18,90,2,.10,math.pi/2)*.6+band(n,60,260,3,.12,math.pi/2)*.35; grain=band(n,120,420,4); open_=np.clip(.35+.75*band(n,3,14,16),0,1); crack=np.clip(1-b*75,0,1)*open_; fein=np.clip(1-b2*120,0,1)*np.clip(band(n,4,16,17),0,1); h=norm(np.clip(.5+.17*lay+.15*v+.06*v2+.045*grain-.30*crack-.16*fein,0,1)); crack=np.clip(crack+.5*fein,0,1); tone=np.clip(.5+.22*band(n,2,7,5)+.10*v+.10*lay,0,1)
    col=mixc((.235,.225,.285),(.545,.525,.585),np.clip(h*.65+tone*.45-.05,0,1)); li=np.clip((band(n,6,26,6)*.5+band(n,40,120,7)*.35-1.05)*2.4,0,1); col=col*(1-li[...,None])+mixc((.42,.33,.17),(.56,.55,.44),tone)*li[...,None]; col*=(1-.45*crack)[...,None]
    png('T_Fels_C',col); png('T_Fels_N',normal(h,9.)); png('T_Fels_ORM',np.stack([.55+.45*np.clip(h*1.2-.6*crack,0,1),.80-.16*h+.1*li,h],-1))
# snow: soft drifts, fine crystals
if want('grund'):
    h=norm(band(n,3,12,11)*.6+band(n,14,50,12,.4)*.25+band(n,200,450,13)*.05); png('T_Schnee_N',normal(h,5.)); png('T_Schnee_M',np.stack([h,norm(band(n,300,500,14))**6,norm(band(n,2,6,15))],-1))
# meadow: short alpine grass, moss, dry tufts
if want('grund'):
    fib=norm(np.max([band(n,70,200,20+i,5.,i*math.pi/7) for i in range(7)],0)); tuft=norm(band(n,8,28,30)); h=np.clip(.45*tuft+.6*fib**1.4,0,1); big=norm(band(n,2,7,31)); col=mixc((.045,.075,.050),(.26,.33,.15),h**1.2)*mixc((.80,.98,1.12),(1.45,1.02,.74),np.clip(big*1.4-.35,0,1)); png('T_Matte_C',np.clip(col,0,1)**(1/1.4)); png('T_Matte_N',normal(h,7.)); png('T_Matte_ORM',np.stack([.45+.55*h,.86+.1*(1-h),h],-1))
# scree: stones of two sizes in grit
if want('grund'):
    v,b=cells(n,420,41); v2,b2=cells(n,900,42); st=np.clip(b*46,0,1)**.6; st2=np.clip(b2*60,0,1)**.6; h=norm(st*(.75+.35*v)+.35*st2*(1-st*.5)+.05*band(n,100,300,43)); tone=np.clip(.5+.35*v+.1*band(n,30,120,44),0,1); png('T_Geroell_C',mixc((.20,.185,.215),(.50,.475,.50),tone)*(.45+.6*h)[...,None]); png('T_Geroell_N',normal(h,8.)); png('T_Geroell_ORM',np.stack([.4+.6*h,.88-.1*h,h],-1))
# ---- drawings with alpha
def canvas(w,h): return np.zeros((h,w,3)),np.zeros((h,w)),np.zeros((h,w))
def stroke(C,a,b,w0,w1,ca,cb,depth=1.):
    """Tapered line from a to b in pixels, nearer strokes cover farther ones."""
    rgb,al,z=C; H,W=al.shape; m=max(w0,w1)+2; x0,x1=int(max(0,min(a[0],b[0])-m)),int(min(W,max(a[0],b[0])+m+1)); y0,y1=int(max(0,min(a[1],b[1])-m)),int(min(H,max(a[1],b[1])+m+1))
    if x1<=x0 or y1<=y0: return
    X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); dx,dy=b[0]-a[0],b[1]-a[1]; t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/(dx*dx+dy*dy+1e-9),0,1); d=np.hypot(X-a[0]-t*dx,Y-a[1]-t*dy); w=w0+(w1-w0)*t; k=np.clip(w-d+.5,0,1); s=(slice(y0,y1),slice(x0,x1)); c=np.array(ca)*(1-t[...,None])+np.array(cb)*t[...,None]; c=c*(.78+.22*np.clip(1-d/np.maximum(w,.5),0,1))[...,None]; q=k*(z[s]<=depth); rgb[s]=rgb[s]*(1-q[...,None])+c*q[...,None]; al[s]=np.maximum(al[s],k); z[s]=np.where(k>.5,depth,z[s])
def spread(rgb,al):
    """Bleeds the colour over the edge, so that no dark rim shows in the distance."""
    c=rgb.copy(); a=(al>.4).astype(float); c*=a[...,None]
    for _ in range(9):
        s=sum(np.roll(c,q,x) for q in(-2,2) for x in(0,1)); w=sum(np.roll(a,q,x) for q in(-2,2) for x in(0,1)); f=(a<.5)&(w>0); c[f]=(s[f].T/w[f]).T; a[f]=1
    c[a<.5]=rgb[al>.4].mean(0); return c
if want('arve'):
    R=np.random.default_rng(7); u=R.uniform; C=canvas(1024,1024); W0=800
    # conifer twig, grows from the bottom to the top, violet-blue shoots; right strip: bark
    def twig(a,ang,L,w,lv):
        m=max(3,int(L/9)); p=np.array(a,float); q=[p]
        for i in range(m): ang+=u(-.05,.05); p=p+np.array([math.sin(ang),-math.cos(ang)])*L/m; q.append(p)
        for i in range(m): stroke(C,q[i],q[i+1],w*(1-i/m*.7),w*(1-(i+1)/m*.7),(.16,.11,.10),(.22,.16,.14),.5)
        for i in range(m):
            t=i/m
            for sg in (-1,1):
                for _ in range(2): b=ang+sg*u(.55,1.15); l=u(26,44)*(1-.35*t); s=q[i]+(q[i+1]-q[i])*u(); f=u(.75,1.15); tip=np.array((.20,.30,.36))*(1-t)+np.array((.38,.36,.58))*t; stroke(C,s,s+np.array([math.sin(b),-math.cos(b)])*l,2.6,1.1,np.array((.07,.13,.13))*f,tip*f,u(.6,1))
            if lv and i%(5 if lv==2 else 4)==2 and t<.9: twig(q[i],ang+(1 if i%2 else -1)*u(.55,.85),L*(.42*(1-t)+.12),w*.55,lv-1)
    twig((W0/2,1015),0,930,11,2)
    rgb,al,_=C; rgb=spread(rgb,al); s=band(1024,20,120,61,.15,math.pi/2); s=norm(s[:,:200]); rgb[:,824:]=mixc((.13,.095,.09),(.40,.32,.29),s)+0; al[:,816:]=1; rgb[:,800:824]=rgb[:,824:825]; al[:,800:816]=0; png('T_Arve_C',np.dstack([rgb,al]))
if want('kraut'):
    C=canvas(2048,1024)
    def blade(x,h,lean,w,ca,cb,y=1020):
        p=np.array([x,y],float)
        for i in range(7): t=(i+1)/7; q=np.array([x+lean*t**1.8,y-h*(t-.10*t*t*abs(lean)/h)]); stroke(C,p,q,w*(1-i/7)**.8+.6,w*(1-(i+1)/7)**.8+.4,ca*(1-i/7)+cb*i/7,ca*(1-t)+cb*t,u(.3,.9)); p=q
        return p
    for k in range(95): d=u(-1,1); f=u(.7,1.2); blade(256+d*80,u(420,980)*(1-.35*abs(d)),d*u(60,190),u(4.5,8),np.array((.06,.10,.06))*f,np.array((.30,.36,.17))*f)
    for k in range(85): d=u(-1,1); f=u(.75,1.2); blade(768+d*80,u(380,960)*(1-.35*abs(d)),d*u(70,200),u(3.5,6),np.array((.16,.13,.09))*f,np.array((.55,.44,.30))*f)
    def petals(p,r,k,c0,c1,turn=0.,flat=.6):
        for i in range(k): a=turn+i*math.tau/k; e=p+np.array([math.cos(a),math.sin(a)*flat])*r; stroke(C,p,(p+e)/2,r*.10,r*.24,c0,(np.array(c0)+c1)/2,1.1); stroke(C,(p+e)/2,e,r*.24,r*.03,(np.array(c0)+c1)/2,c1,1.1)
    for k in range(46): d=u(-1,1); blade(1280+d*90,u(180,430),d*u(60,170),u(6,10),np.array((.05,.10,.07)),np.array((.18,.30,.16)))
    for k in range(9): d=(k-4)/4.4; p=blade(1280+d*60,u(520,930)*(1-.2*abs(d)),d*u(70,130),5.5,np.array((.07,.13,.09)),np.array((.16,.24,.16))); petals(p,u(62,86),5,(.62,.52,.92),(.24,.10,.62),u(0,1)); petals(p,24,5,(.95,.88,.55),(.75,.62,.80),.6)
    for k in range(46): d=u(-1,1); blade(1792+d*90,u(150,380),d*u(60,170),u(6,9),np.array((.12,.16,.13)),np.array((.36,.42,.34)))
    for k in range(8): d=(k-3.5)/4; p=blade(1792+d*60,u(480,900)*(1-.2*abs(d)),d*u(70,130),6,np.array((.20,.24,.20)),np.array((.42,.46,.40))); petals(p,u(66,84),9,(.86,.88,.84),(.97,.97,.95),u(0,1),.62); petals(p,22,7,(.88,.70,.28),(.62,.44,.16),.3)
    rgb,al,_=C; png('T_Kraut_C',np.dstack([np.clip(spread(rgb,al)*1.15,0,1),al]))
# ---- ground mask of the map: trail, meadow, shore
if want('maske'):
    S=(SPAN-1)*CELL; m=768; c=(np.arange(m)+.5)/m*S-S/2; X,Y=np.meshgrid(c,c); nx=band(m,14,50,3)*.5+band(m,50,160,4)*.4
    worn=np.maximum.reduce([smooth(330,90,distance(WEG,X,Y)+70*nx),.85*smooth(360,80,distance(KLAMM,X,Y)+80*nx),.75*smooth(300,60,distance(ROUTE,X,Y)+80*nx),smooth(620,250,np.hypot(X-START[0],Y-START[1])+80*nx),.8*smooth(1250,700,np.hypot(X,Y)+90*nx)])
    Z=height(X,Y); mead=np.clip(1.15-smooth(900,2900,Z+260*nx),0,1)*np.clip(.72+.30*nx+.25*band(m,4,14,5),0,1)*(1-.8*worn); png('T_Berg_M',np.stack([worn,mead,smooth(SEE+150,SEE+15,Z+22*nx)],-1)); print('BILDER',sorted(p.name for p in OUT.glob('*.png')))
