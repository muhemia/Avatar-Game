"""Ambience of the desert: long gusts, sand that hisses over stone, cicadas in the heat. Computed, no samples. Plain Python -> Saved/Klang/Wuestenwind.wav"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parents[1]/'Klang'))
from Kern import *
n=n_(56.); gust=slow(n,840,.13)**1.7; s=[]
for c in (0,1):
    low=shape(noise(n,841+c),bp(60,330,1.))*(.30+1.05*gust); g2=np.roll(gust,n_(.5+.3*c)); howl=shape(noise(n,843+c),bp(380,760,2.5))*g2**2*slow(n,845+c,.7,.3,1)*.42; sand=shape(noise(n,847+c),bp(3200,9500,1.2))*(.02+.34*g2**1.8)*slow(n,849+c,7,.35,1); s.append(low+howl+sand)
y=np.stack(s,1)*.5; r=rng(851); t=np.arange(n)/SR
for f,rate,p,lv,sd in [(5200,118,-.6,.030,1),(6350,163,.7,.022,2),(4700,97,.15,.016,3)]:   # cicadas swell and break off
    on=smooth(.42,.70,slow(n,852+sd,.16)); band=shape(noise(n,856+sd),bp(f*.93,f*1.07,3.)); band/=np.sqrt((band**2).mean()); k=round(rate*56)/56; y+=pan(band*on*(.35+.65*np.maximum(0,np.sin(TAU*k*t)))*lv,p)
print(save('Wuestenwind',reverb(y,room(1.6,860),.06,True),-28,loop=True))
