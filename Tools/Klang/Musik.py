"""Music of Mondhain, composed and rendered here. Blender-Python: Musik.py. D dorian, one motif (A D C A) in every piece."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from Kern import *
NOTE={'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'B':10,'H':11}
def hz(s): return 440*2**((NOTE[s[:-1]]+12*int(s[-1])-57)/12)
CH={'Dm':'D3 F3 A3 D4','G':'G2 D3 G3 H3','Am':'A2 E3 A3 C4','C':'C3 G3 C4 E4','B':'B2 F3 B3 D4','F':'F2 C3 F3 A3','Gm':'G2 D3 G3 B3','As':'A2 E3 A3 D4','A':'A2 E3 A3 Cs4','D':'D3 Fs3 A3 D4','Fm':'F2 C3 A3 E4','Bm':'B2 F3 A3 D4'}
class Stueck:
    """Score on a circular or open stereo tape with a dry and a wet share."""
    def __init__(s,sec,bpm,loop,seed=1): s.n=n_(sec); s.q=60/bpm*SR; s.loop=loop; s.y=np.zeros((s.n,2)); s.seed=seed; s.r=rng(seed)
    def at(s,x,beat,gain=1.,p=0.,human=.006): put(s.y,pan(x,p) if x.ndim==1 else x,max(0,beat*s.q+(s.r.normal()*human*SR if human else 0)),gain*(1+.08*s.r.normal() if human else 1),s.loop)
    def swell(s,kind,notes,beat,length,gain,rise=.35,seed=0):
        """Ensemble chord with slow attack. Overlaps the next one."""
        sec=length*s.q/SR; tail=1.4; m=n_(sec+tail); t=np.arange(m)/SR; e=smooth(0,max(.12,rise*sec),t)*smooth(sec+tail,sec-.05,t); y=np.zeros((m,2))
        for j,f in enumerate(notes): y+=padsynth(f,m,seed+j*3+int(f),kind(f) if callable(kind) else kind,24 if callable(kind) else 30)*(1/(1+.18*j))
        s.at(y*e[:,None]*(1+.10*np.sin(TAU*.21*t+seed))[:,None],beat,gain,human=0)
    def chord(s,c,beat,length,gain,kind=STRINGS,up=0,seed=0): s.swell(kind,[hz(x)*2**up for x in CH[c].split()],beat,length,gain,seed=seed)
    def bass(s,c,beat,length,gain):
        f=hz(CH[c].split()[0]); f=f/2 if f>70 else f; sec=length*s.q/SR+.5; t=t_(sec); e=smooth(0,.25,t)*smooth(sec,sec-.8,t); s.at((np.sin(TAU*f*t)+.35*np.sin(TAU*2*f*t)+.12*np.sin(TAU*3*f*t))*e*(1+.05*np.sin(TAU*.7*t)),beat,gain,human=0)
    def harp(s,c,beat,pattern,gain,step=.5,up=0,p=-.25):
        f=[hz(x)*2**up for x in CH[c].split()]; f=f+[2*q for q in f]
        for i,k in enumerate(pattern):
            if k is not None: s.at(pluck(f[k],2.6,i,.55),beat+i*step,gain*(1.15 if i%4==0 else .85),p+.07*k)
    def tune(s,line,beat,gain,ins='floete',p=.12,up=0):
        """line: 'A4 1.5, D5 .5, - 1' with a dash for a rest."""
        for w in line.split(','):
            k,d=w.split(); d=float(d); sec=d*s.q/SR
            if k!='-':
                f=hz(k)*2**up
                if ins=='floete': x=flute(f,sec*1.02+.10,int(beat*10)+s.seed,slide=-.025)
                elif ins=='tine': x=tine(f,3.,int(beat*10))
                elif ins=='harfe': x=pluck(f,3.2,int(beat*10),.7)
                else:
                    m=n_(sec+.8); t=np.arange(m)/SR; x=padsynth(f,m,int(beat*7)+5,choir(f) if ins=='chor' else STRINGS,20)*(smooth(0,.22,t)*smooth(sec+.8,sec,t))[:,None]*.5
                s.at(x,beat,gain,p)
            beat+=d
    def done(s,name,ir,wet,level,peak=.80):
        y=reverb(s.y,ir,wet,s.loop); y=shape2(y); 
        if not s.loop: y=fade(y,0,.8)
        return save(name,y,level,peak,s.loop)
def shape2(y): return np.stack([shape(y[:,c],lambda f:1/np.sqrt(1+(28/f)**4)*(1-.35*np.exp(-((np.log(f)-np.log(330))/.55)**2))) for c in (0,1)],1)
HALL=lambda:room(3.8,900,3000,.03)
MOTIV='A4 1.5,D5 .5,C5 1,A4 1, G4 1.5,A4 .5,F4 2'
P8=[0,2,4,5,6,5,4,2]
def thema():
    bpm=72; bars=24; s=Stueck(bars*4*60/bpm,bpm,True,3); seq='Dm G Am C Dm Bm Gm As'.split()
    for b in range(bars):
        c=seq[b%8]; s.chord(c,b*4,4,.10,seed=b); s.bass(c,b*4,4,.20); s.harp(c,b*4,P8 if b%2==0 else [0,3,4,6,7,6,4,3],.17 if b>=8 else .13)
        if b>=16: s.chord(c,b*4,4,.075,choir,1,b+40)
        if b>=8:
            for k,g in ((0,.55),(2.5,.26),(3,.34)): s.at(drum(62,1.4,b*9+int(k*2),.18),b*4+k,g,0.)
        if b>=16: s.at(wood(293.66,.5,b),b*4+1,.10,.5); s.at(wood(440,.5,b),b*4+2.5,.08,-.5)
    a=MOTIV.replace(' G4',',G4').replace(',,',',')
    s.tune(a,8*4,.34); s.tune('A4 1.5,H4 .5,C5 1,E5 1,D5 3,- 1',10*4,.34); s.tune('A4 1.5,D5 .5,F5 1,E5 1,D5 1.5,C5 .5,A4 2',12*4,.34); s.tune('B4 1.5,A4 .5,G4 1,B4 1,A4 3,- 1',14*4,.34)
    s.tune(a,16*4,.30,up=1); s.tune('A4 1.5,H4 .5,C5 1,E5 1,G5 2,E5 2',18*4,.34); s.tune('F5 1.5,E5 .5,D5 1,A5 1,G5 1.5,F5 .5,D5 2',20*4,.34); s.tune('D5 1.5,C5 .5,B4 1,G4 1,A4 4',22*4,.34)
    s.tune('D3 4,G3 4,A3 4,C4 4,D4 4,F4 4,G3 4,A3 4',16*4,.16,'streicher',-.3)
    s.tune('D5 1,A5 1,F5 2,- 4,E5 1,A5 1,G5 2,- 4,D5 1,F5 1,A5 2,- 4,B4 1,D5 1,E5 2,- 4',0,.16,'tine',.4)
    return s.done('Musik_Thema',HALL(),.42,-20)
def wald(name,seed,seq,lines,tines):
    bpm=60; s=Stueck(len(seq)*8+7,bpm,False,seed)
    for i,c in enumerate(seq):
        s.chord(c,i*8,8,.09,seed=seed+i); s.bass(c,i*8,8,.12)
        if i%2: s.chord(c,i*8,8,.045,choir,1,seed+i+20)
        s.harp(c,i*8+1,[0,None,4,None,5,None,2,None,None,6,None,None],.11)
    for b,l in lines: s.tune(l,b,.25)
    for b,l in tines: s.tune(l,b,.20,'tine',-.35)
    return s.done(name,room(4.6,910,2600,.04),.62,-24)
def wald1(): return wald('Musik_Wald1',11,'Dm Am G Dm Bm F Gm As Dm'.split(),[(8,'A4 2,D5 1,C5 1,A4 4'),(24,'G4 1.5,A4 .5,F4 2,D4 4'),(40,'C5 2,A4 1,G4 1,A4 4'),(56,'D5 1.5,C5 .5,A4 6')],[(2,'D5 1,A5 3'),(18,'H4 1,D5 1,G5 3'),(34,'F5 1,D5 1,A4 3'),(50,'B4 1,D5 1,G5 3'),(65,'A5 1,D5 4')])
def wald2(): return wald('Musik_Wald2',12,'Am C Dm Dm F G Bm As Dm'.split(),[(16,'D5 3,E5 1,F5 2,E5 2'),(32,'A4 2,C5 1,H4 1,G4 4'),(52,'F4 1.5,G4 .5,A4 2,D4 6')],[(3,'E5 1,C5 1,A4 3'),(11,'G5 1,E5 3'),(28,'A5 1,F5 1,D5 3'),(44,'G5 1,D5 1,H4 3'),(66,'D5 1,A5 1,D5 4')])
JB=108; JN=16
def jagd_puls():
    s=Stueck(JN*4*60/JB,JB,True,21); seq='Dm Dm C C Bm Bm Am As'.split()
    for b in range(JN):
        c=seq[b//2%8]; r=[hz(x) for x in CH[c].split()]; s.chord(c,b*4,4,.075,seed=b) ; s.bass(c,b*4,4,.17)
        for i,k in enumerate([0,2,3,0,2,3,0,3]): s.at(wood(r[k]*2,.6,i),b*4+i*.5,.22*(1.3 if i in(0,3,6) else .8),(-.4,.4)[i%2])
        for i,k in enumerate([0,0,2,0,0,2,0,3]): s.at(fade(pluck(r[k],.45,i,.9,.35),.001,.1),b*4+i*.5,.26*(1.25 if i in(0,3,6) else .7),.1)
    s.tune('A4 1.5,D5 .5,C5 1,A4 1,- 4,G4 1.5,A4 .5,E5 2,- 4,F5 1.5,E5 .5,D5 1,B4 1,- 4,C5 1,H4 1,A4 2,D5 4',32,.24)
    return s.done('Musik_Jagd_Puls',room(2.6,920,3400),.24,-21)
def jagd_trommel():
    s=Stueck(JN*4*60/JB,JB,True,22)
    for b in range(JN):
        for k,g in ((0,1.),(1.5,.7),(3,.8))+(((3.5,.5),) if b%2 else ()): s.at(drum(58,1.1,b*11+int(k*4),.30),b*4+k,g*.72,0,.004)
        for i in range(8): s.at(drum(118+(i%3)*14,.42,b*13+i,.55,.18),b*4+i*.5,(.30,.12,.16,.28,.12,.16,.28,.18)[i],(.5,-.5)[i%2],.004)
        for i in range(16):
            m=n_(.07); s.at(padded(noise(m,b*17+i)*env(m,.006,.016),bp(3800,9500,1.)),b*4+i*.25,(.22,.07,.12,.07)[i%4],.3)
        if b%8==7:
            for i in range(6): s.at(drum(86+9*i,.8,b*19+i,.4),b*4+2.5+i*.25,.30+.07*i,-.5+.2*i,.004)
    return s.done('Musik_Jagd_Trommel',room(1.9,921,3600),.20,-20)
def finale():
    bpm=76; s=Stueck(16*4*60/bpm+6,bpm,False,31); seq='Dm G Am C B F Gm A D D'.split()
    for i,c in enumerate(seq):
        L=4 if i<8 else 8; b=i*4 if i<8 else 32+(i-8)*8; s.chord(c,b,L,.12,seed=i); s.chord(c,b,L,.09,choir,1,i+50); s.bass(c,b,L,.22); s.harp(c,b,P8*(L//4),.20)
        for k,g in ((0,.8),(2,.35),(3,.5),(3.5,.4)) if i<8 else ((0,.8),): s.at(drum(58,1.6,i*7+int(k*2),.25),b+k,g)
    m=[('A4 1.5,D5 .5,C5 1,A4 1,G4 1.5,H4 .5,D5 2',0),('E5 1.5,D5 .5,C5 1,A4 1,G4 1,C5 1,E5 2',8),('F5 1.5,E5 .5,D5 1,B4 1,C5 1.5,F5 .5,A5 2',16),('G5 1.5,F5 .5,D5 1,B4 1,Cs5 1,E5 1,A5 2',24),('A5 1.5,D6 .5,Cs6 1,A5 1,Fs5 4,D5 6',32)]
    for l,b in m: s.tune(l,b,.32); s.tune(l,b,.12,'chor',-.2)
    s.tune('D5 .5,Fs5 .5,A5 .5,D6 .5,Fs6 6',44,.20,'harfe',-.3)
    return s.done('Musik_Finale',HALL(),.45,-18)
def zeichen():
    o=[]
    s=Stueck(8,72,False,41); s.chord('D',0,5,.16,seed=1); s.chord('D',0,5,.14,choir,1,2); s.bass('D',0,5,.25); s.at(drum(56,1.6,3,.2),0,.7)
    for i,k in enumerate('D4 Fs4 A4 D5 Fs5 A5 D6'.split()): s.at(pluck(hz(k),2.8,i,.7),i*.17,.24,-.5+.15*i)
    s.tune('A4 1.25,D5 .5,Cs5 .75,A5 3',1.2,.34); o.append(s.done('Zeichen_Bergung',HALL(),.45,-18))
    s=Stueck(5,60,False,42); s.chord('Gm',0,1.6,.14,seed=1); s.chord('Dm',1.6,2.4,.13,seed=2); s.tune('D5 .75,C5 .5,A4 .5,F4 2',0,.32); s.at(drum(50,1.6,3,.15),0,.5); o.append(s.done('Zeichen_Verloren',HALL(),.5,-20))
    s=Stueck(1.6,60,False,43); s.tune('A4 .16,D5 1.2',0,.5,'tine',0); s.tune('D5 .16,A5 1.2',.02,.22,'harfe',.2); o.append(s.done('Zeichen_Schritt',room(2.2,930),.35,-23))
    s=Stueck(4,60,False,44); s.chord('Dm',0,2.6,.15,seed=1); s.bass('Dm',0,2.6,.3); s.at(drum(52,1.8,1,.3),0,.9); s.at(drum(52,1.8,2,.3),.55,.6); s.tune('D4 .25,F4 .25,A4 1.6',.5,.24,'streicher',0); o.append(s.done('Zeichen_Jagd',HALL(),.4,-20))
    return '\n'.join(o)
ALL=[thema,wald1,wald2,jagd_puls,jagd_trommel,finale,zeichen]
def work(i): return ALL[i]()
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(7) as p:
        for l in p.imap(work,range(len(ALL))): print(l,flush=True)
    print('FERTIG')
