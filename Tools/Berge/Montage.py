import bpy,sys,numpy as np
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]; D=Path(a[0]); names=a[2:]; W,H=800,450; k=2; out=np.zeros((H*((len(names)+1)//k),W*k,4),np.float32)
for i,n in enumerate(names):
    im=bpy.data.images.load(str(D/('Blick_%s.png'%n))); im.scale(W,H); p=np.array(im.pixels[:],np.float32).reshape(H,W,4); r=(len(names)+1)//k-1-i//k; out[r*H:(r+1)*H,(i%k)*W:(i%k+1)*W]=p
o=bpy.data.images.new('o',out.shape[1],out.shape[0]); out[...,3]=1; o.pixels=out.ravel(); o.filepath_raw=a[1]; o.file_format='PNG'; o.save()
