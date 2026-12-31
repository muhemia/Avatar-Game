"""Runs a model script of the mountain animals with a list of exact changes. Output goes to Art/Wueste/Tiere, bone names stay those of Velis."""
from pathlib import Path
import sys, re
root=Path(__file__).resolve().parents[3]; T=root/'Tools/Berge/Tiere'; sys.path.insert(0,str(T))
import Bergkern as K
K.ART=root/'Art/Wueste/Tiere'; K.VIEW=K.ART/'Vorschau'; K.VIEW.mkdir(parents=True,exist_ok=True)
WARP='''
JW={k:tuple(float(c) for c in warp(np.array([v],float))[0]) for k,v in J.items()}
def warp_all():
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        me=o.data; P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); me.vertices.foreach_set('co',warp(P.reshape(-1,3).astype(float)).astype(np.float32).ravel()); me.update()
'''
def run(name,extra,*changes):
    """extra defines warp(P), a gentle bend of the finished body and its joints. A change may be (old, new) or (from, to, new) for a whole span."""
    s=(T/(name+'.py')).read_text(encoding='utf8')
    for c in changes:
        assert c[0] in s,(name,c[0][:70])
        if len(c)==2: s=s.replace(*c)
        else: i=s.index(c[0]); j=s.index(c[1],i); s=s[:i]+c[2]+s[j:]
    a='rig=skeleton(J,par)'; b='joints(out,J);'; assert a in s and b in s; s=s.replace(a,WARP+'rig=skeleton(JW,par)').replace(b,'warp_all(); joints(out,JW);')
    i=s.index('from Bergkern import *'); s=s[:i]+'from Bergkern import *\n'+extra+s[i+len('from Bergkern import *'):]
    exec(compile(s,name,'exec'),dict(__file__=str(T/(name+'.py')),__name__='wueste'))
