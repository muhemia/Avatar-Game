"""Contact sheet of game pictures. blender -b --factory-startup -P Tools/Bogen.py -- <out.png> <columns> <width> <picture names without .png ...>"""
import bpy,sys,os,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; out,cols,W=a[0],int(a[1]),int(a[2]); H=W*9//16; T=[]
for n in a[3:]:
    i=bpy.data.images.load(os.path.abspath('Saved/Screenshots/WindowsEditor/%s.png'%n)); i.scale(W,H); T.append(np.array(i.pixels[:],dtype=np.float32).reshape(H,W,4))
while len(T)%cols: T.append(np.zeros_like(T[0]))
S=np.concatenate([np.concatenate(T[r:r+cols],1) for r in range(len(T)-cols,-1,-cols)],0); o=bpy.data.images.new('o',S.shape[1],S.shape[0]); o.pixels=S.ravel(); o.filepath_raw=os.path.abspath(out); o.file_format='PNG'; o.save()
