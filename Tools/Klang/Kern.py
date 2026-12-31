"""Sound toolkit for Mondhain. Plain numpy, no samples and no outside material. Everything is computed from noise and sine waves."""
import numpy as np, wave
from pathlib import Path
SR=48000; ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'Saved/Klang'
TAU=2*np.pi
def rng(seed): return np.random.default_rng(seed)
def n_(sec): return int(round(sec*SR))
def t_(sec): return np.arange(n_(sec))/SR
def smooth(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def shape(x,curve):
    """Filters in the frequency domain. Circular, so a loop stays seamless."""
    n=len(x); return np.fft.irfft(np.fft.rfft(x)*curve(np.maximum(np.fft.rfftfreq(n,1/SR),1e-3)),n)
def bp(lo,hi,k=2.): return lambda f:1/np.sqrt(1+(lo/f)**(2*k))/np.sqrt(1+(f/hi)**(2*k))
def padded(x,curve,tail=.05):
    """Like shape, for single sounds: silence behind keeps the end from wrapping to the front."""
    m=n_(tail); return shape(np.r_[x,np.zeros(m)],curve)[:len(x)]
def noise(n,seed,tilt=0.):
    x=rng(seed).standard_normal(n); return shape(x,lambda f:(np.maximum(f,20)/1000)**(tilt/6.02)) if tilt else x
def slow(n,seed,rate,lo=0.,hi=1.):
    """Smooth periodic random curve, about rate changes per second."""
    r=rng(seed); k=max(3,int(round(n/SR*rate))); p=r.random(k); x=np.arange(n)/n*k; i=x.astype(int); u=x-i; u=u*u*(3-2*u)
    return lo+(hi-lo)*(p[i%k]*(1-u)+p[(i+1)%k]*u)
def env(n,a,d,hold=0.):
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a-hold)/d)
def fade(x,a=.002,b=.01):
    x=x.copy(); i,j=n_(a),n_(b)
    w=(lambda v:v) if x.ndim==1 else (lambda v:v[:,None])
    if i: x[:i]*=w(np.linspace(0,1,i))
    if j: x[-j:]*=w(np.linspace(1,0,j)**2)
    return x
def modal(n,parts,seed=0):
    """Sum of ringing partials: frequency, decay time, level."""
    t=np.arange(n)/SR; r=rng(seed); y=np.zeros(n)
    for f,d,a in parts: y+=a*np.exp(-t/d)*np.sin(TAU*f*t+r.random()*.6)
    return y
def put(y,x,at,gain=1.,wrap=False):
    i=int(at); m=len(x)
    if wrap: np.add.at(y,(i+np.arange(m))%len(y),(x*gain))
    else:
        e=min(len(y),i+m)
        if e>i>=0: y[i:e]+=x[:e-i]*gain
    return y
def pan(x,p):
    a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)
def grains(n,seed,count,lo,hi,dur,when=None):
    """Crackle of leaves and twigs: short bright grains at random moments."""
    r=rng(seed); y=np.zeros(n); at=r.random(count) if when is None else when(r,count)
    for a in at:
        m=n_(r.uniform(*dur)); g=r.standard_normal(m)*np.exp(-np.arange(m)/m*5)
        f=np.exp(r.uniform(np.log(lo),np.log(hi))); g=g*.35+.9*np.sin(TAU*f*np.arange(m)/SR+r.random()*6)*g
        put(y,g,min(.999,max(0,a))*(n-m),r.random()**2+.08)
    return y
def bubbles(n,seed,count,lo=420,hi=2100,wrap=False,when=None):
    r=rng(seed); y=np.zeros(n); at=r.random(count) if when is None else when(r,count)
    for a in at:
        f=np.exp(r.uniform(np.log(lo),np.log(hi))); d=.006+9./f*r.uniform(.6,2.); m=n_(d*5); t=np.arange(m)/SR
        g=np.sin(TAU*(f*t+f*r.uniform(.8,5)*t*t))*np.exp(-t/d)*np.minimum(1,t/.0015)
        put(y,g,a*(n if wrap else max(1,n-m)),(420/f)**.5*r.random()**1.5,wrap)
    return y
def stft(x,gain,size=1024):
    """Filter that moves in time. gain(f,t) gets frequencies and seconds."""
    hop=size//4; w=np.hanning(size+1)[:-1]; y=np.zeros(len(x)+2*size); x=np.r_[np.zeros(size),x,np.zeros(size)]; f=np.maximum(np.fft.rfftfreq(size,1/SR),1)
    for i in range(0,len(x)-size,hop): y[i:i+size]+=np.fft.irfft(np.fft.rfft(x[i:i+size]*w)*gain(f,(i-size/2)/SR),size)*w/1.5
    return y[size:-size]
def curve(pts):
    p=np.array(pts,float); return lambda t:np.interp(t,p[:,0],p[:,1])
def voice(sec,f0,formants,level,tilt=-9.,rough=0.,rate=45.,breath=.1,seed=0,jitter=.006,top=9000):
    """Animal throat: harmonics below moving formants. f0, level and formant centres are curves over seconds."""
    n=n_(sec); t=np.arange(n)/SR; r=rng(seed); wob=1+jitter*(slow(n,seed+1,38,-1,1)+.6*slow(n,seed+2,11,-1,1))
    f=f0(t)*wob; ph=TAU*np.cumsum(f)/SR; y=np.zeros(n); centres=[(c(t),b,a) for c,b,a in formants]
    env_=lambda q:sum(a/(1+((q-c)/b)**2) for c,b,a in centres)
    for h in range(1,int(top/max(30,f.min()))+1):
        q=f*h
        if q.min()>top: break
        y+=np.sin(ph*h+r.random()*6)*env_(q)*h**(tilt/6.02)*(q<top)
    if rough: y*=1-rough*.5*(1+np.sign(np.sin(TAU*np.cumsum(rate*(1+.25*slow(n,seed+5,20,-1,1)))/SR))*np.abs(np.sin(TAU*np.cumsum(np.full(n,rate))/SR))**.5)
    if breath:
        cs=[(c,b,a) for c,b,a in formants]; air=stft(r.standard_normal(n),lambda q,s:sum(a/(1+((q-c(s))/(b*1.6))**2) for c,b,a in cs)); y=y/(np.abs(y).max()+1e-9)*(1-breath)+air/(np.abs(air).max()+1e-9)*breath
    return y*level(t)
def pluck(f,sec,seed=0,bright=1.,decay=1.,odd=0.):
    """Plucked string or tine as a sum of partials, high ones fade first."""
    n=n_(sec); t=np.arange(n)/SR; y=np.zeros(n); r=rng(seed+int(f*7)); pos=.21
    for h in range(1,33):
        q=f*h*np.sqrt(1+.00012*h*h)
        if q>14000: break
        a=np.abs(np.sin(np.pi*h*pos))/h**(1.55-.35*bright)*(1-odd*(h%2==0))
        y+=a*np.exp(-t*(.9+.35*h*(f/220)**.35)/decay*(f/220)**.3)*np.sin(TAU*q*t+r.random()*.5)
    k=n_(.012); y[:k]+=r.standard_normal(k)*np.linspace(1,0,k)**3*.10*bright; return fade(y,.0012,.06)
def tine(f,sec,seed=0):
    return fade(modal(n_(sec),[(f,.95*(330/f)**.4,1.),(f*2.01,.32,.16),(f*5.42,.10,.22),(f*8.9,.045,.09)],seed)+padded(noise(n_(sec),seed+3)*env(n_(sec),.0005,.008),bp(700,5000))*.16,.0008,.06)
def wood(f,sec,seed=0):
    return fade(modal(n_(sec),[(f,.30*(220/f)**.35,1.),(f*3.98,.085,.30),(f*9.6,.03,.12)],seed)+padded(noise(n_(sec),seed+3)*env(n_(sec),.0005,.006),bp(500,3500))*.14,.0008,.04)
def drum(f,sec,seed=0,skin=.35,drop=.35):
    n=n_(sec); t=np.arange(n)/SR; ph=TAU*np.cumsum(f*(1+drop*np.exp(-t/.035)))/SR
    y=np.sin(ph)*np.exp(-t/(sec*.24))+.42*np.sin(ph*1.594)*np.exp(-t/(sec*.10))+.25*np.sin(ph*2.136)*np.exp(-t/(sec*.07))
    return fade(y+padded(noise(n,seed)*env(n,.0006,.022),bp(180,2600))*skin*2.2,.0008,.05)
def flute(f,sec,seed=0,level=1.,slide=0.):
    """Bamboo flute: late vibrato, breath around the note, a short glide into it."""
    n=n_(sec); t=np.arange(n)/SR; vib=smooth(.28,.9,t)*.0075*np.sin(TAU*(4.9*t+.12*np.sin(TAU*.7*t)))
    q=f*(1+vib+slide*np.exp(-t/.045))*(1+.0016*slow(n,seed+1,9,-1,1)); ph=TAU*np.cumsum(q)/SR
    e=smooth(0,.075,t)*smooth(sec,sec-min(.28,sec*.4),t)*(.82+.18*slow(n,seed+2,5))
    y=np.sin(ph)+.26*np.sin(2*ph+.4)+.13*np.sin(3*ph+1.1)*(1+3*vib/.0075*.1)+.035*np.sin(4*ph)
    air=stft(noise(n,seed+4),lambda g,s:1/(1+((g-f)/(f*.10))**2)+.35/(1+((g-2*f)/(f*.2))**2)+.05*(g>1500)*(g<7000)); air/=np.abs(air).max()+1e-9
    return (y*e+air*e*(.16+.5*np.exp(-t/.05)))*level
def padsynth(f,n,seed,harm,width=28.):
    """Wide ensemble tone after the PADsynth idea: smeared harmonics with random phase. Periodic in n."""
    q=np.fft.rfftfreq(n,1/SR); mag=np.zeros(len(q))
    for h,a in harm:
        c=f*h
        if c>11000: break
        b=(2**(width/1200)-1)*c*h**.12; lo,hi=np.searchsorted(q,[c-4*b,c+4*b]); mag[lo:hi]+=a*np.exp(-((q[lo:hi]-c)/b)**2)/np.sqrt(b)
    y=[]
    for s in (0,1): y.append(np.fft.irfft(mag*np.exp(1j*TAU*rng(seed+s).random(len(q))),n))
    y=np.stack(y,1); return y/(np.sqrt((y**2).mean())+1e-12)
STRINGS=[(h,h**-1.35) for h in range(1,24)]
def choir(f): return [(h,sum(a/(1+((f*h-c)/b)**2) for c,b,a in [(620,150,1.),(1050,170,.55),(2700,320,.16)])*h**-.35+.35*(h==1)) for h in range(1,30)]
def room(sec=2.6,seed=9,dark=3400,pre=.018):
    """Impulse response of a wide misty valley."""
    n=n_(sec); t=np.arange(n)/SR; o=[]
    for s in (0,1):
        x=rng(seed+s).standard_normal(n); low=shape(x,bp(120,900,1.))*np.exp(-t/(sec*.21)); high=shape(rng(seed+7+s).standard_normal(n),bp(900,dark,1.))*np.exp(-t/(sec*.105)); y=(low+high)*smooth(0,.03,t); o.append(np.r_[np.zeros(n_(pre)),y])
    o=np.stack(o,1); return o/np.sqrt((o**2).sum(0).mean())
def reverb(x,ir,wet,circular=False):
    if x.ndim==1: x=np.stack([x,x],1)
    n=len(x) if circular else len(x)+len(ir)
    if circular and len(ir)>n: ir=ir[:n]
    y=np.stack([np.fft.irfft(np.fft.rfft(x[:,c],n)*np.fft.rfft(ir[:,c],n),n) for c in (0,1)],1)
    if not circular: x=np.r_[x,np.zeros((len(ir),2))]
    return x+y*wet
def loud(x):
    """Rough loudness: level of the loud quarter after a K-like weighting."""
    m=x if x.ndim==1 else x.mean(1); m=shape(m,lambda f:1/np.sqrt(1+(90/f)**4)*(1+.55*smooth(1200,3500,f))); k=n_(.1); b=m[:len(m)//k*k].reshape(-1,k) if len(m)>=2*k else m[None]
    e=np.sort((b**2).mean(1)); return 10*np.log10(e[-max(1,len(e)//4):].mean()+1e-12)
def save(name,x,level=-18.,peak=.84,loop=False):
    """Sets the loudness, rounds off peaks and writes 16 bit PCM."""
    x=x-x.mean(0); x=x*10**((level-loud(x))/20); a=np.abs(x); k=.6*peak; over=a>k; x=np.where(over,np.sign(x)*(k+(peak-k)*np.tanh((a-k)/(peak-k))),x)
    OUT.mkdir(parents=True,exist_ok=True); d=(x*32767+rng(1).uniform(-.5,.5,x.shape)).round().astype('<i2')
    with wave.open(str(OUT/(name+'.wav')),'wb') as w: w.setnchannels(1 if x.ndim==1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
    return f'{name:18s} {len(x)/SR:6.2f}s laut {loud(x):6.1f} spitze {np.abs(x).max():.2f} gedrueckt {over.mean()*100:4.1f}% {"Schleife" if loop else ""}'
