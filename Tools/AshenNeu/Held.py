"""Which Ashen the model pipeline builds. Set the environment variable HELD to Gelb or Violett. Without it everything stays the red Ashen, unchanged."""
import os
from pathlib import Path
root=Path(__file__).resolve().parents[2]; NAME=os.environ.get('HELD','Ashen'); ROT,GELB,VIOLETT=NAME=='Ashen',NAME=='Gelb',NAME=='Violett'
assert ROT or GELB or VIOLETT,NAME
art=root/'Art'/('AshenNeu' if ROT else 'Helden/'+NAME); src=art/'Quellen'
KOERPER,KOPF=('Koerper.fbx','Kopf.fbx') if ROT else ('Ashen%s_Body.fbx'%NAME,'Ashen%s_Head.fbx'%NAME)
FBX='SK_AshenNeu' if ROT else 'SK_Ashen'+NAME
# lengths of upper arm, forearm, hand
ARM=dict(Ashen=(1,1,1),Gelb=(1.07,1.10,1.14),Violett=(.95,.95,.93))[NAME]
def reshape(rig,sh,th):
    """Move the joints for another build. Every bone keeps its direction and roll, so all takes still fit. sh, th: new x of shoulder and hip joint."""
    import bpy
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT'); eb=rig.data.edit_bones; old={b.name:(b.head.copy(),b.tail.copy()) for b in eb}; new={}
    fs=sh/old['upperarm_l'][0].x; ft=th/old['thigh_l'][0].x; print('INFO_RIG',NAME,'schulter',round(fs,3),'huefte',round(ft,3))
    def walk(b):
        h,t=old[b.name]
        if b.parent:
            ph=old[b.parent.name][0]; d=h-ph; n=b.name; p=b.parent.name
            if n.startswith('upperarm'): d.x*=(sh-abs(ph.x))/(abs(h.x)-abs(ph.x))
            elif n.startswith('thigh'): d.x*=ft
            elif n.startswith('leaf'): d.x*=ft; d.y*=.5+.5*ft
            elif n.startswith('shell') or n.startswith('wing'): d.x*=fs
            elif p.startswith('upperarm'): d*=ARM[0]
            elif p.startswith('lowerarm'): d*=ARM[1]
            elif p.startswith('hand') or p[:-5] in('index','middle','ring','pinky','thumb'): d*=ARM[2]
            new[n]=new[p]+d
        else: new[b.name]=h.copy()
        for c in b.children: walk(c)
    for b in list(eb):
        if not b.parent: walk(b)
    f=lambda n:ARM[0] if n.startswith('upperarm') else ARM[1] if n.startswith('lowerarm') else ARM[2] if n.startswith('hand') or n[:-5] in('index','middle','ring','pinky','thumb') else 1
    for b in eb: h,t=old[b.name]; b.use_connect=False; r=b.roll; b.head=new[b.name]; b.tail=new[b.name]+(t-h)*f(b.name); b.roll=r
    bpy.ops.object.mode_set(mode='OBJECT')
# red reference tones are re-coloured from here
HAUT=dict(Ashen=None,Gelb=(.375,.150,.010),Violett=(.225,.108,.315))[NAME]
OHR=dict(Ashen=(.50,.115,.075),Gelb=(.62,.30,.16),Violett=(.52,.24,.40))[NAME]
BAND=dict(Ashen=None,Gelb=(.115,.014,.008),Violett=(.050,.013,.080))[NAME]
def ton(c):
    if ROT: return c
    v=min(c[0]/.225,1.55)**.80; return tuple(h*v*(1 if v<1 else 1/(1+.25*(v-1))) for h in HAUT)
