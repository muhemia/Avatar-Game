import bpy,numpy as np,sys
R=sys.argv[-1]+'/'
def L(p): i=bpy.data.images.load(p); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1,:,:3]
def fit(a,h): s=a.shape[0]/h; w=int(a.shape[1]/s); return a[(np.arange(h)*s).astype(int)][:,(np.arange(w)*s).astype(int)]
c=L(R+'Vorlagen/Spiel_v_alpha/Charakter/Ashen/Ashen_Ansichten.png'); W=c.shape[1]; H=c.shape[0]; k=H/887
kp=c[:,int(1140*k):]; kf=c[:,int(60*k):int(430*k)]
row=lambda P,F:(P[60:1080,480:1480],F[80:1040,650:1260])
n=row(L(R+'Aufnahmen/AshenNeu/Portraet.png'),L(R+'Aufnahmen/AshenNeu/Front.png')); a=row(L(R+'Aufnahmen/Ashen/Portraet.png'),L(R+'Aufnahmen/Ashen/Front.png'))
g=np.zeros((900,16,3)); o=np.concatenate([fit(kp,900),fit(kf,900),g,fit(n[0],900),fit(n[1],900),g,fit(a[0],900),fit(a[1],900)],1)[::-1]
b=np.ones((*o.shape[:2],4),np.float32); b[...,:3]=o; i=bpy.data.images.new('b',b.shape[1],b.shape[0]); i.pixels.foreach_set(b.ravel()); i.filepath_raw=R+'Aufnahmen/AshenNeu/Vergleich.png'; i.file_format='PNG'; i.save()
