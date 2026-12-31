"""Velis body as a sculpted distance field, own work without third-party meshes.
blender -b --factory-startup -P Tools/Velis/Form.py -> Art/Velis/Form.blend
Centimetres, +X forward, +Z up. Joints match the hit volumes of GroveStag.cpp."""
import bpy,numpy as np,json,sys
import openvdb as vdb
from pathlib import Path
root=Path(__file__).resolve().parents[2]; out=root/'Art/Velis'
J=dict(root=(0,0,0),hips=(-44,0,118),spine=(-12,0,119),chest=(24,0,119),neck_1=(55,0,126),neck_2=(66,0,143),head=(77,0,161),jaw=(83,0,158))
for s,n in((1,'l'),(-1,'r')):
    J.update({'ear_'+n:(76.5,s*6.5,169),'scapula_'+n:(45,s*10,128),'fore_'+n:(45,s*13,97),'knee_'+n:(53,s*13,54),'cannon_'+n:(51.5,s*13,17),'hoof_'+n:(56,s*13,9),
              'femur_'+n:(-45,s*9,117),'tibia_'+n:(-33,s*14,91),'hock_'+n:(-63,s*13,56),'pastern_'+n:(-55,s*13,17),'toe_'+n:(-50.5,s*13,9)})
def box(lo,hi,h):
    ax=[np.arange(l,u+h,h,dtype=np.float32) for l,u in zip(lo,hi)]; return ax
class Field:
    def __init__(s,lo,hi,h): s.h=h; s.lo=np.array(lo,float); s.ax=box(lo,hi,h); s.D=np.full([len(a) for a in s.ax],99.,np.float32)
    def sub(s,lo,hi):
        r=[]; 
        for a,l,u in zip(s.ax,lo,hi): i=np.searchsorted(a,l); j=np.searchsorted(a,u); r.append(slice(max(i-1,0),j+1))
        r=tuple(r); return r,np.meshgrid(*[a[q] for a,q in zip(s.ax,r)],indexing='ij',sparse=True)
    def mix(s,r,d,k,cut=False):
        o=s.D[r]
        if cut: h=np.maximum(k-np.abs(-d-o),0)/k; s.D[r]=np.maximum(o,-d)+h*h*k*.25
        else: h=np.maximum(k-np.abs(d-o),0)/k; s.D[r]=np.minimum(o,d)-h*h*k*.25
    def ball(s,c,r,k=6,cut=False,rot=0,yaw=0):
        """ellipsoid, rot pitches the nose up in degrees"""
        c=np.array(c,float); r=np.array(r,float); R=r.max()+k+4; q,(X,Y,Z)=s.sub(c-R,c+R); x,y,z=X-c[0],Y-c[1],Z-c[2]
        if yaw: a=np.radians(yaw); x,y=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a)
        if rot: a=np.radians(rot); x,z=x*np.cos(a)+z*np.sin(a),-x*np.sin(a)+z*np.cos(a)
        k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; s.mix(q,(k0*(k0-1)/k1).astype(np.float32),k,cut)
    def limb(s,pts,k=4,flat=None,cut=False):
        """chain of (x,y,z,r) round cones, joined first and blended once, so the joints do not swell. flat squeezes the width"""
        A=np.array(pts,float); R=A[:,3].max()+k+3; q,(X,Y,Z)=s.sub(A[:,:3].min(0)-R,A[:,:3].max(0)+R); f=flat or 1.; D=None
        for a,b in zip(A[:-1],A[1:]):
            ba=(b-a)[:3]; ba2=(ba**2).sum()+1e-9; px,py,pz=X-a[0],Y-a[1],Z-a[2]; t=np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/ba2,0,1)
            d=np.sqrt((px-t*ba[0])**2+((py-t*ba[1])/f)**2+(pz-t*ba[2])**2)-(a[3]+t*(b[3]-a[3])); D=d if D is None else np.minimum(D,d)
        s.mix(q,(D*min(1.,.5+.5*f)).astype(np.float32),k,cut)
    def both(s,fn):
        for y in(1,-1): fn(y)
    def mesh(s,adapt=0.):
        g=vdb.FloatGrid(10.); g.copyFromArray(s.D); P,T,Q=g.convertToPolygons(isovalue=0.,adaptivity=adapt); return P*s.h+s.lo,T,Q
F=Field((-80,-24,2),(118,24,180),.42)
# trunk
F.ball((36,0,110),(28,14.2,23),k=1); F.ball((6,0,113),(36,14.2,17.5),12,rot=4); F.ball((-22,0,117),(27,12.2,13.5),12); F.ball((-46,0,118),(19,13,15.5),10)
F.limb([(50,0,132,7),(22,0,130.5,6),(-12,0,129.5,5.6),(-42,0,130.5,6),(-60,0,124,5.5)],10); F.ball((57,0,106),(12,9.5,15),9); F.ball((43,0,97),(20,8.5,10),9)
F.limb([(-60,0,125,4.5),(-69,0,121,2.8),(-74,0,115,1.8)],5)
# neck and skull run through one field, no seam
F.limb([(48,0,122,14.5),(57,0,132,11),(65,0,145,8.4),(72.5,0,156,7.2),(77,0,161,7)],7,.76); F.limb([(47,0,134,6),(58,0,146,5.6),(68,0,159,5)],7,.62); F.limb([(60,0,117,8),(67,0,133,5.8),(75,0,150,4.6)],7,.8)
F.ball((80.5,0,163.2),(9.8,7.2,7.4),6); F.ball((80,0,158),(8.2,5.6,6.2),6)
F.limb([(85.5,0,162.6,6.1),(93,0,158.8,4.7),(100.5,0,155,3.75),(105.5,0,152.4,3.3)],5,.82); F.limb([(83,0,155.6,3.8),(92,0,153.2,2.7),(101,0,150.6,2.1)],3.4,.9); F.ball((106.3,0,152.4),(3.3,3.35,2.8),2.8,rot=-28)
def face(s):
    F.ball((87.6,s*4.9,164.4),(5.4,2.5,3.5),3.4,rot=-24); F.ball((85,s*4.8,158.2),(6.5,2.2,4.2),4.5,rot=-26); F.ball((78.8,s*4.2,169.6),(2.7,2.3,3.2),2.6)
    F.ball((89.0,s*7.3,162.9),(3.35,2.5,2.65),1.3,cut=True,rot=-18); F.limb([(92.2,s*5.5,161.4,.5),(95.5,s*4.6,159.2,.4)],1.2,cut=True)
    F.ball((107.8,s*2.45,153.4),(1.45,1.05,.8),.9,cut=True,rot=38,yaw=s*30); F.limb([(106.8,s*1.5,150.3,.36),(100.5,s*3.0,152.2,.36),(95,s*4.2,154.4,.3)],.8,cut=True)
def side(s):
    F.ball((45,s*9.6,118),(11,6,17.5),8,rot=14); F.ball((40,s*11.6,104),(10,5.2,9.5),7)
    F.limb([(45,s*12.2,103,7),(46.5,s*13,92,5.2),(50,s*13,74,3.7),(52.4,s*13,59,2.95)],5,.84); F.ball((53.2,s*13,55),(3.3,2.95,4.6),2.6)
    F.limb([(52.6,s*13,50,2.45),(52,s*13,34,2.0),(51.4,s*13,20,2.15)],2.4); F.limb([(50.6,s*13,48,1.1),(49.6,s*13,22,1.2)],1.8); F.ball((51.2,s*13,17.4),(2.9,2.75,3.2),2.4); F.limb([(51.6,s*13,17,2.25),(55.2,s*13,10,2.45)],2.2)
    F.ball((-46,s*8.8,112),(16,7.2,19),9,rot=-22); F.ball((-39,s*11.4,100),(12,5.9,14.5),8,rot=-38); F.ball((-55,s*9,107),(9,5.6,16),8,rot=20)
    F.limb([(-35,s*13.2,96,7.4),(-42,s*13.4,83,6.2),(-52.5,s*13.2,68,4.1),(-60.5,s*13,58.5,2.9)],6,.74); F.limb([(-54,s*12.6,86,4.6),(-60,s*12.9,71,2.6),(-65.4,s*13,60,1.8)],5,.7); F.limb([(-50,s*13,78,3.2),(-60,s*13,63,2.2)],4,.5)
    F.ball((-64,s*13,58.5),(3.6,2.5,4.4),2.6,rot=25); F.limb([(-63,s*13,55,2.6),(-59.5,s*13,37,2.05),(-55.8,s*13,20,2.25)],2.6); F.ball((-55.3,s*13,17.4),(3.0,2.75,3.3),2.4); F.limb([(-55,s*13,17,2.3),(-51.4,s*13,10,2.45)],2.2)
F.both(side)
for s in(1,-1): F.ball((-15,s*15.6,99),(16,5.4,8),9,cut=True); F.ball((18,s*18.6,133),(26,7,6.5),8,cut=True)
F.both(face); F.limb([(109.2,0,152.6,.3),(108,0,150.2,.3)],.7,cut=True)
P0,T0,Q0=F.mesh()
G=Field((-60,-20,0),(66,20,13),.3)
def claws(s):
    for x in(55.6,-50.9):
        for d in(1,-1): G.limb([(x-.3,s*13+d*.9,9.4,1.6),(x+3.4,s*13+d*1.45,2.2,2.0),(x+5.4,s*13+d*1.15,1.2,1.25)],1.2,.72); G.limb([(x-1.2,s*13+d*1.2,2.4,1.9),(x+3,s*13+d*1.45,2,1.9)],1.6,.72); G.limb([(x-4.6,s*13+d*1.5,12.6,.75),(x-5.2,s*13+d*1.6,10.6,.55)],.5)
G.both(claws); G.D=np.maximum(G.D,(.15-G.ax[2])[None,None,:]); HP,HT,HQ=G.mesh()
def make(name,P,T,Q):
    me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],[tuple(t) for t in T[:,::-1].tolist()]+[tuple(t) for t in Q[:,::-1].tolist()] if len(T) else [tuple(t) for t in Q[:,::-1].tolist()]); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
body=make('Rumpf',P0,T0,Q0)
def mod(o,kind,**k):
    m=o.modifiers.new(kind,kind); [setattr(m,a,b) for a,b in k.items()]; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name)
mod(body,'SMOOTH',iterations=3,factor=.4)
hoof=make('Hufe',HP,HT,HQ); mod(hoof,'SMOOTH',iterations=1,factor=.3); hoof.data.polygons.foreach_set('use_smooth',[True]*len(hoof.data.polygons))
b=body.data; print('INFO',len(b.vertices),len(b.polygons),'parts'); (out/'Joints.json').write_text(json.dumps(J,indent=1),encoding='utf8')
bpy.context.scene.unit_settings.scale_length=.01; b.polygons.foreach_set('use_smooth',[True]*len(b.polygons)); body.name='Koerper'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Form.blend'))
