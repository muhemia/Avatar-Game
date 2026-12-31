"""Sounds of the mountains: wind over the ridges and the whistle of the Pfeifmurmel. Computed, no samples. Plain Python -> Saved/Klang/*.wav"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parents[1]/'Klang'))
from Kern import *
n=n_(52.); gust=slow(n,940,.16)**1.8; s=[]
for c in (0,1):
    g=np.roll(gust,n_(.4*c)); low=shape(noise(n,941+c),bp(70,420,1.))*(.26+1.0*g); mid=shape(noise(n,943+c),bp(420,1100,2.))*g**1.6*slow(n,945+c,.6,.3,1)*.34; edge=shape(noise(n,947+c),bp(2400,7000,1.2))*(.015+.10*g**2)
    f=slow(n,949+c,.35,520,760); ph=TAU*np.cumsum(f)/SR; whistle=np.sin(ph)*slow(n,951+c,9,.4,1)*smooth(.45,.95,g)*.05; s.append(low+mid+edge+whistle)
y=np.stack(s,1)*.5; r=rng(961)
for _ in range(7):   # far away a stone comes loose
    m=n_(1.6); q=np.zeros(m)
    for k in range(int(r.integers(4,9))): put(q,modal(n_(.12),[(r.uniform(900,2400),.012,1),(r.uniform(400,800),.02,.6)],int(r.integers(1e6))),(k**.8*.16+r.random()*.05)*SR,.85**k)
    for c in (0,1): put(y[:,c],q,r.random()*(n-m),.022)
print(save('Bergwind',reverb(y,room(2.8,962),.10,True),-28,loop=True))
for i,(a,b,d) in enumerate([(2550,3150,.34),(2750,3350,.26)],1):
    out=np.zeros(n_(d*(2.3 if i==2 else 1.3)))
    for j in range(2 if i==2 else 1):
        m=n_(d); t=np.arange(m)/SR; u=t/d; f=a+(b-a)*np.sin(np.pi*np.minimum(1,u*1.15))**.7-420*smooth(.7,1,u); ph=TAU*np.cumsum(f)/SR; w=(np.sin(ph)+.22*np.sin(2*ph)+.06*np.sin(3*ph))*smooth(0,.05,u)*smooth(1,.72,u)+shape(noise(m,970+i+j),bp(2200,6500))*.035*smooth(0,.1,u)*smooth(1,.6,u); put(out,w,j*d*1.18*SR,1-.12*j)
    print(save('Murmel_Pfiff%d'%i,reverb(pan(out,0),room(1.9,980+i),.22),-20))
