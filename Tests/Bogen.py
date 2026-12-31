"""One sheet from many pictures. blender -b --factory-startup -P Tests/Bogen.py -- <Ziel.png> <Spalten> <Breite je Bild> bild1 bild2 ..."""
import bpy,sys,os,numpy as np
out,cols,wid,*files=sys.argv[sys.argv.index('--')+1:]; cols=int(cols); wid=int(wid); T=[]
for f in files:
    i=bpy.data.images.load(os.path.abspath(f)); w,h=i.size; s=wid/w; i.scale(wid,round(h*s)); a=np.empty(wid*round(h*s)*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(-1,wid,4)[::-1]; a[...,3]=1; T.append(a); bpy.data.images.remove(i)
hh=max(t.shape[0] for t in T); rows=-(-len(T)//cols); S=np.zeros((rows*hh,cols*wid,4),np.float32); S[...,3]=1
for k,t in enumerate(T): r,c=divmod(k,cols); S[r*hh:r*hh+t.shape[0],c*wid:c*wid+wid]=t
i=bpy.data.images.new('s',S.shape[1],S.shape[0]); i.pixels.foreach_set(S[::-1].ravel()); i.filepath_raw=out; i.file_format='PNG'; i.save(); print('INFO_BOGEN',out,len(T))
