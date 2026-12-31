"""Preserve the visible leather bindings around the slender core of the bow."""
from pathlib import Path
import math,bpy as b
master=Path(__file__).resolve().parents[2]/'Art/Ashen/Ashen.blend'
assert b.app.background and Path(b.data.filepath).resolve()==master
o=b.data.objects['Thornbow']
assert not o.get('core_adjusted')
o['core_adjusted']=True
# The core is a long tube. Only its end rings have vertices.
ends=set()
for e in o.data.edges:
 p,q=[o.data.vertices[j] for j in e.vertices]
 if min(p.co.z,q.co.z)<1.23 and max(p.co.z,q.co.z)>1.45:ends.update(e.vertices)
print('ASHEN shaft',len(ends))
assert ends
for index in ends:
 v=o.data.vertices[index]
 v.co.x=.22+.68*(v.co.x-.22)
 v.co.y=.27+.68*(v.co.y-.27)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
