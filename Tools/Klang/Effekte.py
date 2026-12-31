"""Steps, bow, forest and animals. Blender-Python: Effekte.py [name part]. Writes Saved/Klang/*.wav"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from Kern import *
J={}
def job(names):
    def deco(f):
        for i in range(names[1]): J[names[0]+(str(i+1) if names[1]>1 else '')]=(f,i)
        return f
    return deco
# ------------------------------------------------------------------ feet
@job(('Schritt_Moos',6))
def a(i,k):
    n=n_(.30); r=rng(i+10); y=padded(noise(n,i+20)*env(n,.004,.028),bp(55,260))*2.4+padded(noise(n,i+30)*env(n,.007,.04),bp(300,2600,1.))*.85
    y+=grains(n,i+40,26,1400,6500,(.002,.012),lambda r,c:r.beta(1.4,5,c))*.16; return save(k,fade(y),-24)
@job(('Schritt_Holz',6))
def a(i,k):
    n=n_(.28); r=rng(i+50); f=r.uniform(165,215); y=modal(n,[(f,.040,.8),(f*1.83,.030,.7),(f*2.95,.02,.5),(f*4.7,.012,.35)],i)+padded(noise(n,i+60)*env(n,.001,.014),bp(300,4200,1.))*1.9
    y+=grains(n,i+70,9,1800,6000,(.002,.008),lambda r,c:r.beta(1.3,6,c))*.10; return save(k,fade(y,.001),-24)
@job(('Schritt_Wasser',5))
def a(i,k):
    n=n_(.55); y=padded(noise(n,i+80)*env(n,.012,.075),bp(420,5200,1.))*.55+padded(noise(n,i+81)*env(n,.004,.03),bp(90,420))*1.1
    y+=bubbles(n,i+90,26,500,2600,when=lambda r,c:r.beta(1.3,3.4,c))*.55; return save(k,fade(y,.003,.08),-23)
@job(('Landung_Moos',2))
def a(i,k):
    n=n_(.5); y=padded(noise(n,i+100)*env(n,.004,.05),bp(38,190))*3.4+padded(noise(n,i+101)*env(n,.008,.06),bp(250,1700,1.))*.4+grains(n,i+102,60,1200,6000,(.003,.014),lambda r,c:r.beta(1.2,4,c))*.2; return save(k,fade(y),-20)
@job(('Landung_Holz',2))
def a(i,k):
    n=n_(.6); f=92+9*i; y=modal(n,[(f,.09,1.2),(f*1.7,.06,.8),(f*2.9,.035,.4),(f*4.4,.02,.25)],i)+padded(noise(n,i+110)*env(n,.001,.02),bp(120,2200,1.))*.9+grains(n,i+111,18,1500,5500,(.002,.01),lambda r,c:r.beta(1.2,4,c))*.12; return save(k,fade(y,.001),-20)
@job(('Landung_Wasser',1))
def a(i,k):
    n=n_(1.1); y=padded(noise(n,120)*env(n,.02,.16),bp(300,5000,1.))*.7+padded(noise(n,121)*env(n,.005,.06),bp(60,320))*1.8+bubbles(n,122,70,360,2300,when=lambda r,c:r.beta(1.4,3,c))*.7; return save(k,fade(y,.003,.15),-19)
@job(('Rutschen',1))
def a(i,k):
    n=n_(3.); y=shape(noise(n,130),bp(260,2600,1.))*slow(n,131,9,.6,1)+shape(noise(n,132),bp(60,210))*slow(n,133,14,.4,1)*1.2; g=np.zeros(n)
    r=rng(134)
    for _ in range(230):
        m=n_(r.uniform(.003,.014)); put(g,r.standard_normal(m)*np.exp(-np.arange(m)/m*4),r.random()*n,r.random()**2,True)
    return save(k,y+shape(g,bp(1500,7000,1.))*2.,-22,loop=True)
@job(('Stoff',3))
def a(i,k):
    n=n_(.42); t=np.arange(n)/SR; w=np.sin(np.pi*np.clip(t/.36,0,1))**1.6; y=stft(noise(n,i+140),lambda f,s:np.exp(-((np.log(f)-np.log(420+900*np.sin(np.pi*min(1,max(0,s)/.36))))/.55)**2))*w; return save(k,fade(y,.01,.05),-26)
@job(('Griff_Rinde',3))
def a(i,k):
    n=n_(.32); y=padded(noise(n,i+150)*env(n,.003,.02),bp(140,900,1.))*1.2+grains(n,i+151,34,900,4600,(.002,.012),lambda r,c:r.beta(1.3,3,c))*.35; return save(k,fade(y),-23)
def knarren(sec,seed,f0,f1,den):
    """Creak: friction pulses with a wooden body."""
    n=n_(sec); r=rng(seed); y=np.zeros(n); t=.01
    while t<sec-.05:
        u=t/sec; put(y,modal(n_(.05),[(f0+(f1-f0)*u,.010,1),(2.4*f0,.006,.6),(5.1*f0,.003,.4)],int(t*1e4)),t*SR,(.4+.6*r.random())*np.sin(np.pi*u)**.6); t+=r.uniform(.6,1.5)/den(u)
    return y
@job(('Liane_Griff',2))
def a(i,k):
    n=n_(.8); y=knarren(.8,i+160,310,390,lambda u:46-22*u)*.7+padded(noise(n,i+161)*env(n,.003,.03),bp(160,1100,1.))*1.4+grains(n,i+162,60,1600,6500,(.003,.012),lambda r,c:r.beta(1.2,2.6,c))*.3; return save(k,fade(y,.002,.1),-21)
@job(('Liane_Knarren',3))
def a(i,k): return save(k,fade(knarren(.9,i+170,240+30*i,330,lambda u:26+20*np.sin(np.pi*u)),.01,.1),-29)
@job(('Klettern',1))
def a(i,k):
    n=n_(.4); return save(k,fade(padded(noise(n,175)*env(n,.02,.05),bp(200,1300,1.))+grains(n,176,40,1000,4500,(.002,.01))*.3),-26)
@job(('Fahrtwind',1))
def a(i,k):
    n=n_(8.); s=[]
    for c in (0,1): s.append(shape(noise(n,180+c),bp(170,900,1.2))*slow(n,182+c,1.6,.65,1)+shape(noise(n,184+c),bp(900,3600,1.))*slow(n,186+c,3,.15,.45)*.5)
    return save(k,np.stack(s,1),-23,loop=True)
# ------------------------------------------------------------------ bow
@job(('Bogen_Spannen',1))
def a(i,k):
    n=n_(1.25); y=knarren(1.25,190,190,320,lambda u:30+55*u)+stft(noise(n,191),lambda f,s:np.exp(-((f-(500+700*max(0,s)))/320)**2))*.10*np.linspace(.3,1,n); return save(k,fade(y,.02,.12),-26)
@job(('Bogen_Schuss',3))
def a(i,k):
    n=n_(.7); f=118+6*i; t=np.arange(n)/SR; ph=TAU*np.cumsum(f*(1+.22*np.exp(-t/.03)))/SR; y=sum(np.sin(ph*h+h)*np.exp(-t*(9+5*h))/h**.9 for h in range(1,12))*.8+modal(n,[(410,.03,.7),(960,.014,.5),(2100,.007,.35)],i)+padded(noise(n,i+200)*env(n,.0008,.012),bp(400,6000,1.))*1.1
    w=stft(noise(n,i+203),lambda q,s:np.exp(-((np.log(q)-np.log(2600*np.exp(-2.2*max(0,s)-.0)))/.35)**2))*np.sin(np.pi*np.clip((t-.01)/.30,0,1))**2; return save(k,fade(y+w*1.3,.0008,.08),-18)
@job(('Treffer_Tier',2))
def a(i,k):
    n=n_(.4); return save(k,fade(padded(noise(n,i+210)*env(n,.001,.03),bp(70,420))*3+padded(noise(n,i+211)*env(n,.001,.010),bp(700,3200,1.))*.8+modal(n,[(135+8*i,.05,.9)],i),.0008),-18)
@job(('Treffer_Holz',2))
def a(i,k):
    n=n_(.7); f=270+40*i; t=np.arange(n)/SR; y=modal(n,[(f,.05,1),(f*2.3,.03,.6),(f*4.1,.015,.45)],i)+padded(noise(n,i+220)*env(n,.0006,.009),bp(500,5500,1.))*1.2+.30*np.sin(TAU*88*t)*np.sin(TAU*29*t)*np.exp(-t/.12); return save(k,fade(y,.0006,.08),-19)
@job(('Treffer_Boden',2))
def a(i,k):
    n=n_(.4); return save(k,fade(padded(noise(n,i+230)*env(n,.002,.022),bp(80,600,1.))*2+grains(n,i+231,40,1200,6000,(.002,.01),lambda r,c:r.beta(1.1,4,c))*.3),-22)
# ------------------------------------------------------------------ forest
@job(('Nachtwald',1))
def a(i,k):
    n=n_(64.); gust=slow(n,240,.16)**1.6; s=[]
    for c in (0,1):
        y=shape(noise(n,241+c),bp(70,420,1.))*(.35+.9*gust)*.9+shape(noise(n,243+c),lambda f:bp(1700,6500,1.)(f))*(.05+.40*np.roll(gust,n_(.35+.2*c))**1.4)*slow(n,245+c,5,.5,1)
        s.append(y)
    y=np.stack(s,1)*.5; r=rng(247)
    # Crickets of three kinds far apart, each with its own pulse.
    for f,rate,per,p,lv in [(4350,34,1.35,-.7,.050),(3720,27,2.1,.75,.042),(5150,46,.94,.2,.022)]:
        cnt=int(round(64/per)); on=slow(cnt,int(f),0,0,1) if False else r.random(cnt)
        for j in range(cnt):
            if np.sin(j*per/64*TAU*2+f)<-.45: continue
            m=n_(.40 if rate<40 else .22); t=np.arange(m)/SR; g=np.sin(TAU*f*t*(1+.004*on[j]))*np.maximum(0,np.sin(TAU*rate*t))**1.5*np.sin(np.pi*t/t[-1])**.5
            put(y,pan(g,p),(j*per+.03*on[j])*SR,lv*2.2*(.7+.3*on[j]),True)
    # Drops falling from the crown.
    for _ in range(34):
        f=r.uniform(900,2300); m=n_(.16); t=np.arange(m)/SR; put(y,pan(np.sin(TAU*(f*t+f*2.2*t*t))*np.exp(-t/.018)*np.minimum(1,t/.001),r.uniform(-.9,.9)),r.random()*n,r.uniform(.03,.13),True)
    return save(k,reverb(y,room(2.2,250),.10,True),-27,loop=True)
@job(('Strom',1))
def a(i,k):
    n=n_(24.); y=shape(noise(n,260),bp(260,1500,1.))*slow(n,261,3,.7,1)*.33+shape(noise(n,262),bp(1500,6500,1.))*slow(n,263,6,.3,1)*.12+shape(noise(n,264),bp(60,240,1.))*.28+bubbles(n,265,3400,380,2400,True)*.62; return save(k,y,-20,loop=True)
@job(('Vogelrufe',1))
def a(i,k):
    """Night birds in the crown: a soft two-tone hoot, a falling whistle, a dry rattle."""
    n=n_(40.); y=np.zeros(n); r=rng(270)
    def tone(f,sec,lv=1.,h2=.12):
        m=n_(sec); t=np.arange(m)/SR; q=f(t/sec); ph=TAU*np.cumsum(q)/SR; return (np.sin(ph)+h2*np.sin(2*ph)+.04*np.sin(3*ph))*np.sin(np.pi*t/sec)**.7*lv
    for at in (2.,2.62,3.05,17.4,18.0,18.45,31.): put(y,tone(lambda u:392*(1+.05*np.sin(np.pi*u)),.34),at*SR,.6,True)
    for at,f in ((8.2,1900),(9.0,1750),(24.5,1980),(25.4,1690),(36.,1850)): put(y,tone(lambda u:f*(1.12-.30*u+.03*np.sin(28*u)),.62,h2=.05),at*SR,.30,True)
    for at in (13.,28.6):
        for j in range(9): put(y,tone(lambda u:2500-600*u,.045,h2=.3),(at+j*.075)*SR,.18*np.sin(np.pi*(j+1)/10),True)
    z=reverb(y,room(2.8,271,2600),.55,True).mean(1); return save(k,z+shape(noise(n,272),bp(1500,5000,1.))*.0006,-22,loop=True)
# ------------------------------------------------------------------ Velis: the great stag with the fin antlers
@job(('Velis_Ruf',3))
def a(i,k):
    """Bugle: low start, long singing rise, breathy fall."""
    s=3.0+.35*i; b=[780,860,720][i]; f=curve([(0,190),(.35,240),(.8,b*.72),(1.15,b),(s-.75,b*1.06),(s-.35,b*.62),(s,170)]); lv=curve([(0,0),(.12,.4),(.8,.75),(1.2,1),(s-.8,.85),(s-.3,.3),(s,0)])
    y=voice(s,f,[(curve([(0,480),(1.2,950),(s,520)]),330,1.),(curve([(0,1300),(1.2,1900),(s,1200)]),420,.5),(curve([(0,2700),(s,2700)]),600,.15)],lv,-7,0,45,.13,i+300,.004)
    whistle=np.sin(TAU*np.cumsum(f(t_(s))*2)/SR)*lv(t_(s))**2*.16; return save(k,reverb(y+whistle[:len(y)],room(3.2,301),.42).mean(1),-20)
@job(('Velis_Schnauben',2))
def a(i,k):
    n=n_(.6); t=np.arange(n)/SR; return save(k,fade(stft(noise(n,i+310),lambda f,s:.9/(1+((f-620)/300)**2)+.5/(1+((f-1700)/600)**2)+.14*(f>2500)*(f<7000))*curve([(0,0),(.03,1),(.16,.5),(.42,.1),(.6,0)])(t)*(1+.5*np.sin(TAU*31*t)),.004,.05),-22)
@job(('Velis_Alarm',2))
def a(i,k):
    s=.42; return save(k,reverb(voice(s,curve([(0,330),(.06,520+40*i),(.2,430),(s,210)]),[(curve([(0,900),(s,650)]),320,1.),(curve([(0,1750),(s,1500)]),420,.7),(curve([(0,3000),(s,2800)]),700,.3)],curve([(0,0),(.015,1),(.16,.8),(s,0)]),-4,.45,62,.30,i+320,.02),room(1.8,321),.22).mean(1),-18)
@job(('Velis_Schmerz',2))
def a(i,k):
    s=.85; return save(k,reverb(voice(s,curve([(0,250),(.10,470+50*i),(.45,360),(s,170)]),[(curve([(0,700),(.2,980),(s,520)]),300,1.),(curve([(0,1500),(s,1300)]),400,.5)],curve([(0,0),(.04,1),(.4,.7),(s,0)]),-6,.35,48,.22,i+330,.018),room(1.8,331),.20).mean(1),-18)
@job(('Velis_Ende',1))
def a(i,k):
    s=2.2; return save(k,reverb(voice(s,curve([(0,300),(.3,330),(1.2,210),(s,110)]),[(curve([(0,760),(s,380)]),260,1.),(curve([(0,1500),(s,1000)]),380,.35)],curve([(0,0),(.12,1),(1.,.55),(s,0)]),-8,.2,28,.4,340,.012),room(2.8,341),.35).mean(1),-20)
@job(('Huf',4))
def a(i,k):
    n=n_(.26); f=78+7*i; return save(k,fade(modal(n,[(f,.038,1.),(f*2.1,.022,.5),(f*5.3,.009,.25)],i)+padded(noise(n,i+350)*env(n,.001,.018),bp(120,1500,1.))*.8+grains(n,i+351,10,1500,5000,(.002,.008),lambda r,c:r.beta(1.2,4,c))*.12,.001),-22)
# ------------------------------------------------------------------ Panzerkeiler: weight, gravel, tusks
@job(('Keiler_Grunzen',4))
def a(i,k):
    s=[.5,.36,.62,.44][i]; y=voice(s,curve([(0,74+6*i),(s*.3,96+5*i),(s,60)]),[(curve([(0,300),(s*.4,460),(s,280)]),150,1.),(curve([(0,1050),(s,850)]),260,.42),(curve([(0,2300),(s,2100)]),500,.12)],curve([(0,0),(.05,1),(s*.6,.7),(s,0)]),-4,.75,26+3*i,.30,i+400,.03); return save(k,fade(y),-20)
@job(('Keiler_Drohen',2))
def a(i,k):
    s=1.25; y=voice(s,curve([(0,58),(.5,88+8*i),(1.,128),(s,92)]),[(curve([(0,260),(.9,620),(s,480)]),190,1.),(curve([(0,900),(.9,1350),(s,1100)]),300,.6),(curve([(0,2300),(s,2600)]),600,.22)],curve([(0,0),(.12,.55),(.9,1),(s,0)]),-2.5,.85,33,.26,i+410,.035)
    sub=voice(s,curve([(0,40),(s,52)]),[(curve([(0,95),(s,120)]),60,1.)],curve([(0,0),(.3,1),(s,0)]),-6,.4,19,0,i+415); return save(k,reverb(y+sub*.7/(np.abs(sub).max()+1e-9)*np.abs(y).max(),room(1.6,411),.14).mean(1),-16)
@job(('Keiler_Schmerz',2))
def a(i,k):
    s=.8; return save(k,reverb(voice(s,curve([(0,300),(.08,760+90*i),(.35,620),(s,240)]),[(curve([(0,900),(.1,1500),(s,800)]),420,1.),(curve([(0,2600),(s,2200)]),600,.6)],curve([(0,0),(.02,1),(.35,.8),(s,0)]),-3,.7,71,.18,i+420,.03),room(1.6,421),.16).mean(1),-17)
@job(('Keiler_Ende',1))
def a(i,k):
    s=2.; return save(k,reverb(voice(s,curve([(0,150),(.3,190),(1.,95),(s,46)]),[(curve([(0,520),(s,250)]),200,1.),(curve([(0,1300),(s,800)]),300,.4)],curve([(0,0),(.08,1),(1.,.6),(s,0)]),-4,.7,24,.34,430,.03),room(2.4,431),.25).mean(1),-18)
@job(('Keiler_Tritt',4))
def a(i,k):
    n=n_(.42); f=46+4*i; return save(k,fade(modal(n,[(f,.085,1.4),(f*1.9,.05,.8),(f*4.2,.02,.3)],i)+padded(noise(n,i+440)*env(n,.002,.03),bp(60,700,1.))*1.1+grains(n,i+441,26,900,4500,(.002,.012),lambda r,c:r.beta(1.2,3.5,c))*.22,.001),-18)
@job(('Keiler_Aufprall',1))
def a(i,k):
    n=n_(1.7); y=modal(n,[(41,.22,1.6),(77,.14,1.2),(131,.08,.8),(236,.05,.6),(520,.025,.4)],1)*1.3+padded(noise(n,450)*env(n,.001,.045),bp(70,2600,1.))*1.8+grains(n,451,190,700,5200,(.003,.02),lambda r,c:r.beta(1.1,4.5,c))*.55; return save(k,reverb(fade(y,.0008,.1),room(2.,452),.22).mean(1),-13)
# ------------------------------------------------------------------ Tuerkisvogel: a clear bell voice, a hawk's anger
@job(('Vogel_Ruf',3))
def a(i,k):
    """Two or three bell-like notes with a turquoise shimmer of overtones."""
    mel=[[(0,1175,.42),(.46,1568,.95)],[(0,1568,.30),(.33,1397,.30),(.66,1175,.95)],[(0,1175,.24),(.27,1397,.24),(.54,1760,1.1)]][i]; n=n_(2.); y=np.zeros(n)
    for at,f,d in mel:
        m=n_(d); t=np.arange(m)/SR; q=f*(1+.045*np.exp(-t/.03)+.010*np.sin(TAU*11*t)*smooth(.15,.5,t)); ph=TAU*np.cumsum(q)/SR; put(y,(np.sin(ph)+.30*np.sin(2*ph)+.18*np.sin(3.01*ph)*np.exp(-t/.25)+.08*np.sin(4.2*ph)*np.exp(-t/.12))*np.minimum(1,t/.018)*np.exp(-t/(d*.42))*smooth(d,d-.08,t),at*SR)
    return save(k,reverb(y,room(3.,460,4200),.35).mean(1),-20)
@job(('Vogel_Schrei',2))
def a(i,k):
    s=.95; return save(k,reverb(voice(s,curve([(0,1500),(.07,2350+150*i),(.35,2100),(s,1350)]),[(curve([(0,2300),(s,1900)]),900,1.),(curve([(0,4600),(s,4100)]),1200,.5)],curve([(0,0),(.02,1),(.45,.75),(s,0)]),-6,.5,88,.20,i+470,.014,14000),room(2.6,471,4200),.28).mean(1),-19)
@job(('Vogel_Schmerz',1))
def a(i,k):
    s=.5; return save(k,reverb(voice(s,curve([(0,1700),(.04,2900),(.2,2300),(s,1500)]),[(curve([(0,2800),(s,2000)]),1000,1.),(curve([(0,5000),(s,4300)]),1200,.5)],curve([(0,0),(.012,1),(.2,.7),(s,0)]),-5,.7,110,.25,480,.03,14000),room(2.,481),.2).mean(1),-18)
@job(('Vogel_Ende',1))
def a(i,k):
    s=1.5; return save(k,reverb(voice(s,curve([(0,1900),(.2,1750),(s,820)]),[(curve([(0,1900),(s,1000)]),700,1.),(curve([(0,3900),(s,2600)]),900,.3)],curve([(0,0),(.05,1),(.8,.5),(s,0)]),-8,.25,60,.2,485,.012,12000),room(3.,486),.4).mean(1),-20)
@job(('Fluegel',3))
def a(i,k):
    n=n_(.34); t=np.arange(n)/SR; return save(k,fade(stft(noise(n,i+490),lambda f,s:np.exp(-((np.log(f)-np.log(260+420*np.sin(np.pi*min(1,max(0,s)/.3))))/.6)**2))*np.sin(np.pi*np.clip(t/.3,0,1))**2+grains(n,i+491,8,2500,6000,(.004,.012))*.03,.01,.05),-23)
# ------------------------------------------------------------------ spear and sickles
def zug(n,seed,lo,hi,at,wide,sharp=.40):
    t=np.arange(n)/SR; return stft(noise(n,seed),lambda f,s:np.exp(-((np.log(f)-np.log(lo+(hi-lo)*np.exp(-((max(0,s)-at)/wide)**2)))/sharp)**2))*np.exp(-((t-at)/wide)**2)
@job(('Speer_Wurf',2))
def a(i,k):
    n=n_(.75); y=zug(n,i+510,260,1500+150*i,.11,.085)*1.5+zug(n,i+512,1200,4200,.13,.06)*.35+padded(noise(n,i+514)*env(n,.004,.03),bp(60,240))*1.6; t=np.arange(n)/SR; y+=np.sin(TAU*(74+5*i)*t)*np.sin(TAU*31*t)*np.exp(-t/.16)*smooth(.10,.16,t)*.10; return save(k,fade(y,.004,.1),-19)
@job(('Sichel_Hieb',3))
def a(i,k):
    n=n_(.42); y=zug(n,i+520,700,3600+500*i,.085,.052,.34)*1.3+zug(n,i+523,300,1100,.075,.06)*.7+modal(n,[(3150+210*i,.10,.10),(5230+170*i,.07,.07)],i)*smooth(.05,.09,np.arange(n)/SR); return save(k,fade(y,.003,.06),-21)
@job(('Sichel_Treffer',2))
def a(i,k):
    n=n_(.5); return save(k,fade(padded(noise(n,i+530)*env(n,.0015,.028),bp(90,520))*2.4+padded(noise(n,i+532)*env(n,.001,.022),bp(1100,5200,1.))*.9+modal(n,[(2480+160*i,.09,.16),(4120+90*i,.06,.10),(150+9*i,.05,.8)],i),.0008,.06),-18)
@job(('Sichel_Sprung',1))
def a(i,k):
    n=n_(.8); return save(k,fade(zug(n,540,240,1500,.20,.15,.5)*1.4+zug(n,541,900,2900,.24,.10)*.4+padded(noise(n,542)*env(n,.004,.03),bp(50,200))*1.8,.004,.12),-19)
# ------------------------------------------------------------------ the hunter's sense: a low heart beat, a wave running outwards, a high shimmer
@job(('Spuersinn',1))
def a(i,k):
    n=n_(1.7); t=np.arange(n)/SR; y=np.sin(TAU*np.cumsum(46+44*np.exp(-t/.05))/SR)*np.exp(-t/.20)*smooth(0,.006,t)*1.1
    y+=stft(noise(n,551),lambda f,s:np.exp(-((np.log(f)-np.log(300+2300*min(1,max(0,s)/1.0)))/.42)**2))*smooth(0,.12,t)*np.exp(-t/.42)*.9
    y+=modal(n,[(587.3,.55,.10),(880,.7,.12),(1318.5,.6,.07),(1760,.45,.05)],55)*smooth(.03,.22,t); return save(k,reverb(fade(y,.004,.2),room(2.2,552),.35),-23)
# ------------------------------------------------------------------ interface
@job(('Ui_Wahl',1))
def a(i,k): return save(k,tine(587.3,.25,1)*env(n_(.25),.001,.06),-30)
@job(('Ui_Klick',1))
def a(i,k): y=np.zeros(n_(.7)); put(y,wood(440,.4,1),0); put(y,tine(880,.6,2),n_(.03),.6); return save(k,reverb(y,room(1.2,500),.12),-24)
def work(k):
    f,i=J[k]; return f(i,k)
if __name__=='__main__':
    from multiprocessing import Pool
    want=[k for k in J if len(sys.argv)<2 or sys.argv[1] in k]
    with Pool(8) as p:
        for line in p.imap(work,want): print(line,flush=True)
    print('FERTIG',len(want))
