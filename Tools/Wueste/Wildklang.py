"""Voices of the savanna: roar, growl, breath and pain of the Glutmaehne, the call of the Kronengnu. Computed, no samples. Plain Python -> Saved/Klang/*.wav"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parents[1]/'Klang'))
from Kern import *
C=curve; K=lambda *p: C(list(p))
for i in range(2):   # roar: a rising saw of three throats, falls into short coughs
    s=1.7; y=voice(s,K((0,70),(.35,150+16*i),(.9,128),(s,62)),[(K((0,320),(.35,780),(s,360)),230,1.),(K((0,950),(.4,1500),(s,900)),330,.62),(K((0,2500),(s,2300)),650,.25)],K((0,0),(.10,.6),(.35,1),(1.,.7),(s,0)),-2.5,.8,38+4*i,.30,i+700,.03)
    z=voice(s,K((0,46),(.4,72),(s,40)),[(K((0,140),(s,110)),80,1.)],K((0,0),(.25,1),(s,0)),-5,.55,24,0,i+705); y=y+.8*z/(np.abs(z).max()+1e-9)*np.abs(y).max()
    q=voice(.34,K((0,96),(.34,58)),[(K((0,520),(.34,300)),180,1.),(K((0,1300),(.34,900)),260,.4)],K((0,0),(.03,1),(.34,0)),-4,.8,34,.4,i+710,.03); out=np.zeros(len(y)+n_(.8)); put(out,y,0); [put(out,q,(s-.12+.38*k)*SR,.55*.6**k) for k in range(2)]
    print(save('Katze_Bruellen%d'%(i+1),reverb(out,room(2.2,720+i),.20).mean(1),-15))
for i in range(3):   # growl: slow purr through closed teeth
    s=[1.1,.8,1.4][i]; print(save('Katze_Knurren%d'%(i+1),fade(voice(s,K((0,52+5*i),(s*.4,66+4*i),(s,48)),[(K((0,240),(s*.4,340),(s,220)),130,1.),(K((0,900),(s,760)),240,.34),(K((0,2100),(s,1900)),500,.10)],K((0,0),(.12,1),(s*.7,.8),(s,0)),-5,.9,23+2*i,.35,i+730,.03)),-20))
for i in range(2):
    s=.75; print(save('Katze_Schmerz%d'%(i+1),reverb(voice(s,K((0,210),(.07,520+70*i),(.3,410),(s,150)),[(K((0,800),(.1,1350),(s,700)),380,1.),(K((0,2500),(s,2100)),600,.6)],K((0,0),(.02,1),(.3,.8),(s,0)),-3,.8,58,.25,i+740,.03),room(1.7,745),.16).mean(1),-17))
s=2.1; print(save('Katze_Ende',reverb(voice(s,K((0,130),(.3,165),(1.,84),(s,42)),[(K((0,600),(s,260)),210,1.),(K((0,1400),(s,800)),300,.4)],K((0,0),(.08,1),(1.,.55),(s,0)),-4,.8,26,.4,750,.03),room(2.4,751),.25).mean(1),-18))
for i in range(2):   # panting: four quick breaths
    out=np.zeros(n_(1.5))
    for k in range(4): n=n_(.26); put(out,padded(noise(n,760+k+9*i),bp(420 if k%2 else 620,2100 if k%2 else 3000,1.1))*env(n,.05,.09,.04),k*.34*SR,1. if k%2 else .7)
    print(save('Katze_Keuchen%d'%(i+1),fade(out),-23))
for i in range(3):   # gnu: a short nasal grunt with a brassy edge from the crane
    s=[.42,.55,.36][i]; y=voice(s,K((0,120+12*i),(s*.3,178+10*i),(s,104)),[(K((0,420),(s*.4,560),(s,380)),120,1.),(K((0,1150),(s,980)),200,.55),(K((0,2600),(s,2500)),420,.28)],K((0,0),(.03,1),(s*.6,.75),(s,0)),-3.5,.45,42,.16,i+770,.015); print(save('Gnu_Ruf%d'%(i+1),reverb(y,room(1.4,775+i),.14).mean(1),-19))
