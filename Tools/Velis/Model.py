"""Eyes, ears, fin antlers, veil tail, fur cards, UVs, skeleton and weights.
blender -b Art/Velis/Form.blend -P Tools/Velis/Model.py -> Art/Velis/Modell.blend"""
import bpy,bmesh,numpy as np,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[2]; out=root/'Art/Velis'; J={k:np.array(v,float) for k,v in json.loads((out/'Joints.json').read_text()).items()}; rng=np.random.default_rng(11)
sc=bpy.context.scene; D=bpy.data.objects; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def get(o): P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); return P.reshape(-1,3).astype(float)
def mat(n,c):
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
for n,c in dict(V_Fell=(.17,.13,.36),V_Huf=(.05,.045,.06),V_Auge=(.01,.01,.02),V_Horn=(.72,.68,.70),V_Flosse=(.42,.72,.80),V_Haar=(.4,.36,.6)).items(): mat(n,c)
def mesh(name,V,Q,m,uv):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],[tuple(map(int,f)) for f in Q]); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(bpy.data.materials[m]); l=me.uv_layers.new(name='UV'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,np.float32)[vi].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
def grid(nu,nv,base=0): return [(base+i*nv+j,base+(i+1)*nv+j,base+(i+1)*nv+j+1,base+i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
def curve(P,n):
    """Catmull-Rom through control points"""
    P=np.array(P,float); E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); t=np.linspace(0,len(P)-1-1e-6,n); i=t.astype(int); f=(t-i)[:,None]; a,b,c,d=E[i],E[i+1],E[i+2],E[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
class Part:
    def __init__(s): s.V=[];s.F=[];s.U=[];s.n=0;s.tag=[]
    def add(s,V,F,U,tag=0): s.F+=[tuple(s.n+k for k in f) for f in F]; s.V.append(np.asarray(V,float)); s.U.append(np.asarray(U,float)); s.n+=len(V); s.tag.append(np.broadcast_to(np.asarray(tag,float),(len(V),)) if np.ndim(tag)<=1 else tag)
    def make(s,name,m): o=mesh(name,np.vstack(s.V),s.F,m,np.vstack(s.U)); o['n']=1; return o,np.concatenate(s.tag)
def tube(part,P,r,n=9,tag=0,uv0=0.):
    P=np.asarray(P); r=np.asarray(r); T=nz(np.gradient(P,axis=0)); up=np.array([.2,.1,1.]); N=nz(np.cross(T,up)); B=np.cross(T,N); a=np.linspace(0,2*np.pi,n); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    V=P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None]); U=np.stack(np.broadcast_arrays(np.linspace(0,1,n)[None],(uv0+L/40)[:,None]),-1); part.add(V.reshape(-1,3),grid(len(P),n),U.reshape(-1,2),np.repeat(np.broadcast_to(tag,len(P)),n))
body=D['Koerper']; hoof=D['Hufe']
for o,m,t in((body,'V_Fell',44000),(hoof,'V_Huf',5200)):
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials[m]); bpy.context.view_layer.objects.active=o; tri=sum(len(p.vertices)-2 for p in o.data.polygons); q=o.modifiers.new('D','DECIMATE'); q.ratio=t/tri; q.use_symmetry=True; q.symmetry_axis='Y'; bpy.ops.object.modifier_apply(modifier='D')
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0025); bpy.ops.object.mode_set(mode='OBJECT'); o.data.uv_layers[0].name='UV'; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
# --- eyes, iris painted by the material through the UV, pole looks outward
eye=Part()
for s in(1,-1):
    c=np.array([87.9,s*4.95,162.75]); ax=nz(np.array([.34,s*.93,.12])); u=nz(np.cross([0,0,1.],ax)); w=np.cross(ax,u); th=np.linspace(0,np.pi*.62,12); ph=np.linspace(0,2*np.pi,21); R=2.95
    V=c+R*(np.cos(th)[:,None,None]*ax+np.sin(th)[:,None,None]*(np.cos(ph)[None,:,None]*u+np.sin(ph)[None,:,None]*w)); U=np.stack([.5+.5*(th/np.pi/.62)[:,None]*np.cos(ph)[None],.5+.5*(th/np.pi/.62)[:,None]*np.sin(ph)[None]],-1); F=grid(12,21); eye.add(V.reshape(-1,3),F if s>0 else [f[::-1] for f in F],U.reshape(-1,2))
eyes,_=eye.make('Augen','V_Auge')
# --- ears: cupped leaf with thickness, painted with the coat texture through own UVs later
ear=Part(); nu,nv=16,11
for s in(1,-1):
    d=nz(np.array([-.30,s*.80,.52])); front=nz(np.array([.80,s*.42,-.15])); side=nz(np.cross(d,front)); front=np.cross(side,d); u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); w=4.9*np.sin(np.pi*np.clip(u,0,1)**.60*.985+.02)**.85*(1-.12*u)+.22*(1-u)*6*np.exp(-u*7)
    U,Vv=np.meshgrid(u,v,indexing='ij'); W=w[:,None]; base=J['ear_l' if s>0 else 'ear_r']+[0,0,-1.2]; droop=np.array([0,0,-2.2])
    mid=base+d*(19.5*U[...,None])+side*(W*np.sin(Vv*1.25)/np.sin(1.25))[...,None]+front*(W*.95*(1-np.cos(Vv*1.25))-1.1*np.sin(np.pi*U))[...,None]+droop*(U**2)[...,None]
    thick=(.62*(1-Vv**2)*(1-U)+.14)[...,None]; outer=mid-front*thick; F=grid(nu,nv); fl=[f[::-1] for f in F]; uv=np.stack([.5+.5*Vv*W/5,U],-1).reshape(-1,2)
    ear.add(mid.reshape(-1,3),F if s<0 else fl,uv,1+0*U.ravel()); ear.add(outer.reshape(-1,3),fl if s<0 else F,uv,2+0*U.ravel())
ears,eartag=ear.make('Ohren','V_Fell'); eara=ears.data.attributes.new('ohr','FLOAT','POINT'); eara.data.foreach_set('value',eartag.astype(np.float32))
# --- antlers: bone beam with tines, fins stretched between ribs
horn=Part(); fin=Part(); side_tag=[]
for s in(1,-1):
    M=np.array([1,s,1.]); beam=curve(np.array([(78.6,4.2,168.5),(77.2,7.5,176),(73,15.5,186.5),(66,27.5,194),(58.5,41,199),(50,55,205.5),(40.5,67.5,217)])*M,30)
    rough=lambda n:1+.07*rng.standard_normal(n); tube(horn,beam,np.interp(np.linspace(0,1,30),[0,.06,.12,.5,1],[2.25,1.75,1.55,1.05,.28])*rough(30))
    t=[(( 76.8,8.3,178),(84.5,9.6,184),(90,10.8,193),(91.5,11.6,203),1.15),((72,17,187.6),(76,18.6,196),(77.5,19.6,206),(75.5,20.6,217),1.05),((67,26,193.3),(68.5,27.3,200.5),(67.5,29,208.5),(64.5,31.5,217),.85)]
    for a,b,c,e,r in t: tube(horn,curve(np.array([a,b,c,e])*M,14),np.linspace(r,.16,14)*rough(14),8)
    B=lambda q:beam[int(round(q*29))]*M   # unmirrored
    low=[(B(.36),(66,22.5,184),(62,26,176)),(B(.50),(59.5,33.5,184.5),(51,38.5,170.5)),(B(.66),(53,49,184),(41.5,56.5,168)),(B(.82),(46,62.5,190),(33,73,177)),(B(1.),(39.5,73,207),(29,85,198.5))]
    high=[(np.array([72,17,187.6]),(77,19.6,203),(75.5,20.6,217)),(B(.50),(66.5,29.6,207),(64.5,31.5,217)),(B(.66),(60,42,211),(54.5,46.5,224)),(B(.82),(51.5,56,215),(44.5,61.5,228)),(B(1.),(40,68,219),(38.5,70.5,226))]
    for ribs in(low,high):
        C=[curve(np.array(r,float)*M,15) for r in ribs]
        for k,c in enumerate(C):
            if ribs is low or 1<k<4: tube(horn,c,np.linspace(.42,.09,15),6)
        for k in range(len(C)-1):
            nvv=11; v=np.linspace(0,1,nvv); u=np.linspace(0,1,15); reach=1-.24*np.sin(np.pi*v)**.8; V=np.zeros((15,nvv,3))
            for j in range(nvv):
                q=np.minimum(u*reach[j],1)*14; i=np.minimum(q.astype(int),13); f=(q-i)[:,None]; a=C[k][i]*(1-f)+C[k][i+1]*f; b=C[k+1][i]*(1-f)+C[k+1][i+1]*f; V[:,j]=a*(1-v[j])+b*v[j]
            nrm=nz(np.cross(V[7,-1]-V[7,0],V[-1,5]-V[0,5])); V+=nrm*(1.3*np.sin(np.pi*v)[None,:]*np.sin(np.pi*u*.8)[:,None])[...,None]; w=np.stack(np.meshgrid(.02+.46*v,1-u,indexing='xy'),-1); fin.add(V.reshape(-1,3),grid(15,nvv),w.reshape(-1,2),0.)
# --- veil tail: pointed fins with a midrib. tag 10+chain, second attribute = position along the fin
blade=[((-71,0,119),(-92,0,117),(-124,3,102),(-166,5,64),12.5,0,15),((-71,2.5,117),(-88,8,108),(-112,16,84),(-142,22,40),13,1,38),((-71,-2.5,117),(-88,-8,108),(-112,-16,84),(-142,-22,40),13,2,-38),((-70,0,114),(-81,0,98),(-95,-1,72),(-110,-2,34),9,0,0),((-70,2,120),(-88,6,121),(-110,12,111),(-133,17,88),7.5,1,52),((-70,-2,120),(-88,-6,121),(-110,-12,111),(-133,-17,88),7.5,2,-52)]
along=[]; chain=[]
for a,b,c,d,w,ch,tilt in blade:
    n,m=34,11; P=curve([a,b,c,d],n); T=nz(np.gradient(P,axis=0)); lat=np.array([0,1.,0]); up=nz(np.cross(np.cross(T,[0,0,1.]),T)); g=math.radians(tilt); W=np.cos(g)*up+np.sin(g)*lat; W=nz(W-(W*T).sum(1,keepdims=True)*T); u=np.linspace(0,1,n); v=np.linspace(-1,1,m); prof=w*(.10+.90*ss(0,.34,u))*(1-ss(.52,1.,u)**1.15)+.05
    notch=1-.10*np.abs(np.sin(u*np.pi*7.5))[:,None]*np.abs(v)[None]; N=np.cross(T,W); V=P[:,None]+W[:,None]*(prof[:,None]*v[None]*notch)[...,None]+N[:,None]*(prof[:,None]*(.16*(v[None]**2)+.03*np.sin(u*17)[:,None]*v[None]))[...,None]-T[:,None]*(prof[:,None]*.55*np.abs(v[None])*u[:,None])[...,None]
    fin.add(V.reshape(-1,3),grid(n,m),np.stack(np.meshgrid(.52+.46*(v*.5+.5),1-u,indexing='xy'),-1).reshape(-1,2),np.repeat(10+ch+u*.99*.9,m)); tube(horn,P[:30],np.linspace(.62,.10,30),6,np.linspace(10+ch,10+ch+.8,30))
horns,ht=horn.make('Geweih','V_Horn'); fins,ft=fin.make('Flossen','V_Flosse')
# --- coat colour as a function of the rest position, shared by texture and fur cards
exec((Path(__file__).parent/'Coat.py').read_text(encoding='utf8'))
# --- fur cards
bp=get(body); bn=np.empty(len(bp)*3,np.float32); body.data.vertex_normals.foreach_get('vector',bn); bn=bn.reshape(-1,3).astype(float); body.data.calc_loop_triangles(); tri=np.empty(len(body.data.loop_triangles)*3,int); body.data.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3); tl=np.empty(len(tri)*3,int); body.data.loop_triangles.foreach_get('loops',tl); buv=np.empty(len(body.data.loops)*2,np.float32); body.data.uv_layers['UV'].data.foreach_get('uv',buv); buv=buv.reshape(-1,2)[tl.reshape(-1,3)]; A=.5*np.linalg.norm(np.cross(bp[tri[:,1]]-bp[tri[:,0]],bp[tri[:,2]]-bp[tri[:,0]]),axis=1); mid=bp[tri].mean(1); mn=nz(bn[tri].mean(1))
def region(p,n):
    x,y,z=p.T; ny=n[:,2]; ax=np.abs(y); neck=ss(50,58,x)*ss(122,130,z)*(1-ss(156,162,z))*(1-ss(78,84,x)); front=np.clip(n[:,0]*.9-n[:,2]*.6+.12,0,1)
    ruff=np.maximum(neck*front,ss(48,58,x)*ss(92,100,z)*(1-ss(124,140,z))*np.clip(n[:,0]+.35,0,1)*(ax<11)); belly=ss(-34,-20,x)*(1-ss(46,56,x))*np.clip(-ny-.25,0,1)*(z>84)
    crest=ss(.55,.9,ny)*(ax<4.2)*(((x>30)&(z>126)&(x<78))*1.)+ss(.6,.9,ny)*(ax<3.4)*(x<=30)*.35; rump=ss(-60,-68,x)*(z>98)*.9; hock=(x<-55)*(z<86)*(z>56)*np.clip(-n[:,0],0,1)*.7+(x>30)*(x<47)*(z<97)*(z>74)*np.clip(-n[:,0],0,1)*.6; cheek=ss(70,74,x)*(1-ss(80,86,x))*(z<158)*(z>148)*.7
    return ruff,belly,crest,rump,hock,cheek
cards=Part(); root_uv=[]; cc=[]; near=KDTree(len(bp)); [near.insert(p,i) for i,p in enumerate(bp)]; near.balance(); src=[]
def plant(w,count,length,width,lift,down,uv):
    p=A*w; 
    if p.sum()<=0: return
    pick=rng.choice(len(A),count,p=p/p.sum()); r=rng.random((count,2)); f=r.sum(1)>1; r[f]=1-r[f]; a,b,c=[bp[tri[pick,k]] for k in range(3)]; pos=a+(b-a)*r[:,:1]+(c-a)*r[:,1:]; ru=buv[pick,0]+(buv[pick,1]-buv[pick,0])*r[:,:1]+(buv[pick,2]-buv[pick,0])*r[:,1:]; n=mn[pick]; fl=flow(pos); fl=nz(fl+np.array([0,0,-down])); fl=nz(fl-(fl*n).sum(1,keepdims=True)*n); sd=np.cross(n,fl); L=length*rng.uniform(.65,1.25,count)*(.45+.55*np.clip(w[pick]/w.max(),0,1)); wd=width*rng.uniform(.7,1.3,count); tw=rng.uniform(-.38,.38,count)[:,None]; fl=nz(fl+sd*tw); col=coat(pos,.12)
    for i in range(count):
        t=np.array([0,.36,.72,1.])[:,None]; q=pos[i]-n[i]*.25+fl[i]*L[i]*t+n[i]*(lift*L[i]*(t*1.15-t**2*.75))+np.array([0,0,-down*.18])*L[i]*t**2; sdv=nz(sd[i]+rng.normal(0,.22,3)); wv=wd[i]*np.array([1,1.05,.85,.42])[:,None]*.5; V=np.concatenate([q-sdv*wv,q+sdv*wv]); V=V[[0,4,1,5,2,6,3,7]]; k=rng.integers(4)*.25; o=uv*.5; U=np.array([(k+.25*e,o+.5*(1-g)) for g in(0,.36,.72,1) for e in(0,1)])
        cards.add(V,grid(4,2),U,0.); src.append((pos[i],8,n[i]*.75+fl[i]*.25)); cc.append(np.repeat(col[i][None],8,0)); root_uv.append(np.repeat(ru[i][None],8,0))
ruff,belly,crest,rump,hock,cheek=region(mid,mn); legs=1-ss(60,86,mid[:,2])
plant(ruff,1350,14.5,3.1,.46,.75,1); plant(belly,260,5.,2.8,.22,.5,1); plant(crest,700,8.5,2.2,.50,.05,1); plant(rump,330,9.5,3.,.30,.5,1); plant(hock,240,4.8,1.9,.30,.5,1); plant(cheek,170,4.8,1.6,.28,.6,1)
eyegap=np.minimum(np.linalg.norm(mid-[89,7,163],axis=1),np.linalg.norm(mid-[89,-7,163],axis=1)); plant((1-.80*legs)*(1-.72*ss(76,96,mid[:,0]))*ss(2.8,5,eyegap)*(mid[:,0]<86)*(mid[:,2]>22),5600,3.3,2.0,.15,.12,0)
hair,_=cards.make('Fell','V_Haar'); print('INFO cards',len(src),'tris',len(hair.data.polygons)*2)
a=hair.data.color_attributes.new(name='Farbe',type='BYTE_COLOR',domain='CORNER'); C=np.vstack(cc); vi=np.empty(len(hair.data.loops),int); hair.data.loops.foreach_get('vertex_index',vi); srgb=np.clip(C,0,1)**2.2   # linear, as the material reads it after the FBX import
a.data.foreach_set('color',np.concatenate([srgb,np.ones((len(C),1))],1)[vi].astype(np.float32).ravel())
# second UV set: where the hair grows on the body, so it takes the painted coat colour from there
hair.data.uv_layers.new(name='UV2').data.foreach_set('uv',np.vstack(root_uv)[vi].astype(np.float32).ravel()); body.data.uv_layers.new(name='UV2'); body.data.uv_layers.active=body.data.uv_layers['UV']; hair.data.uv_layers.active=hair.data.uv_layers['UV']
nl=np.repeat(np.array([nz(x[2]) for x in src]),8,0)[vi]; hair.data.normals_split_custom_set(nl.tolist())
# --- skeleton
arm=bpy.data.armatures.new('Armature'); rig=bpy.data.objects.new('Armature',arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
par=dict(hips='root',spine='hips',chest='spine',neck_1='chest',neck_2='neck_1',head='neck_2',jaw='head')
for n in 'lr': par.update({f'ear_{n}':'head',f'scapula_{n}':'chest',f'fore_{n}':f'scapula_{n}',f'knee_{n}':f'fore_{n}',f'cannon_{n}':f'knee_{n}',f'hoof_{n}':f'cannon_{n}',f'femur_{n}':'hips',f'tibia_{n}':f'femur_{n}',f'hock_{n}':f'tibia_{n}',f'pastern_{n}':f'hock_{n}',f'toe_{n}':f'pastern_{n}'})
J['tail']=np.array([-66.,0,120]); par['tail']='hips'
for ch,k in enumerate((0,1,2)):
    P=curve(blade[k][:4],31)
    for i in range(4): n=f'veil_{"clr"[ch]}{i+1}'; J[n]=P[[0,8,16,23][i]]; par[n]='tail' if i==0 else f'veil_{"clr"[ch]}{i}'
kid={}; [kid.setdefault(p,k) for k,p in par.items() if k not in('jaw',) and not k.startswith('ear')]
for n in ['root']+list(par):
    e=arm.edit_bones.new(n); e.head=J[n]; k=kid.get(n); d=J[k]-J[n] if k and n not in('root','hips','chest','tail') else None; e.tail=J[n]+(d if d is not None and np.linalg.norm(d)>1 else np.array([0,0,6.] if n!='head' else [12,0,-4]))
for n,p in par.items(): arm.edit_bones[n].parent=arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
seg={n:(J[n],J[kid[n]]) for n in par if n in kid}; seg.update(hips=(J['hips'],J['spine']),spine=(J['spine'],J['chest']),chest=(J['chest'],J['neck_1']),neck_2=(J['neck_2'],J['head']),head=(J['head'],np.array([108,0,152.])),tail=(J['tail'],np.array([-74,0,116.])))
for n in 'lr': s=1 if n=='l' else -1; seg['hoof_'+n]=(J['hoof_'+n],J['hoof_'+n]+[4,0,-7]); seg['toe_'+n]=(J['toe_'+n],J['toe_'+n]+[4,0,-7])
rad=dict(hips=15,spine=17,chest=20,neck_1=12,neck_2=8,head=7,tail=4); rad.update({k+'_'+n:r for n in 'lr' for k,r in dict(scapula=11,fore=5.5,knee=2.6,cannon=2.6,hoof=2.4,femur=13,tibia=7,hock=2.8,pastern=2.6,toe=2.4).items()})
def skin(P):
    names=[n for n in seg if n in rad]; Dm=np.zeros((len(P),len(names)))
    for i,n in enumerate(names):
        a,b=seg[n]; ba=b-a; t=np.clip(((P-a)@ba)/(ba@ba+1e-9),0,1); d=np.linalg.norm(P-(a+t[:,None]*ba),axis=1)-rad[n]*.55
        if n[-2:] in('_l','_r'): d=d+np.where(P[:,1]*(1 if n.endswith('_l') else -1)<-1.,60,0)+np.maximum(0,4-np.abs(P[:,1]))*(1.6 if n[:5] in('scapu','femur') else 6)
        Dm[:,i]=d
    soft=np.interp(P[:,2],[8,55,100],[1.0,1.7,5.2]); W=np.exp(-(Dm-Dm.min(1,keepdims=True))/soft[:,None]); k=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,k,0,1); W[W<.02]=0; W/=W.sum(1,keepdims=True); return names,W
def bind(o,names,W):
    for i,n in enumerate(names):
        w=W[:,i]; idx=np.nonzero(w>0)[0]
        if len(idx):
            g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            for v in idx: g.add([int(v)],float(w[v]),'REPLACE')
    o.parent=rig; o.modifiers.new('Skin','ARMATURE').object=rig
names,W=skin(bp)
adj=np.empty(len(body.data.edges)*2,int); body.data.edges.foreach_get('vertices',adj); adj=adj.reshape(-1,2); deg=np.bincount(adj.ravel(),minlength=len(bp))[:,None]
for _ in range(14): S=np.zeros_like(W); np.add.at(S,adj[:,0],W[adj[:,1]]); np.add.at(S,adj[:,1],W[adj[:,0]]); W=.5*W+.5*S/np.maximum(deg,1)
k=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,k,0,1); W/=W.sum(1,keepdims=True); bind(body,names,W)
hw=np.zeros((len(src)*8,len(names)))
for i,(p,c,_) in enumerate(src): hw[i*8:i*8+8]=W[near.find(p)[1]]
bind(hair,names,hw)
H=get(hoof); x=H[:,0]; hn=['hoof_l','hoof_r','toe_l','toe_r']; hww=np.stack([(x>0)&(H[:,1]>0),(x>0)&(H[:,1]<0),(x<0)&(H[:,1]>0),(x<0)&(H[:,1]<0)],1).astype(float); bind(hoof,hn,hww)
bind(eyes,['head'],np.ones((len(eyes.data.vertices),1))); E=get(ears); bind(ears,['ear_l','ear_r'],np.stack([E[:,1]>0,E[:,1]<0],1).astype(float))
vn=[f'veil_{c}{i}' for c in 'clr' for i in(1,2,3,4)]
for o,t in((horns,ht),(fins,ft)):
    w=np.zeros((len(t),13)); w[t<5,0]=1; q=t>=10; ch=(t[q]-10).astype(int).clip(0,2); u=(t[q]-10-ch)/.9*3.75; i=np.clip(u-.5,0,3); a=np.floor(i).astype(int).clip(0,2); f=np.clip(i-a,0,1); r=np.nonzero(q)[0]; w[r,1+ch*4+a]+=1-f; w[r,1+ch*4+a+1]+=f; bind(o,['head']+vn,w)
print('INFO tris',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in rig.children},'bones',len(arm.bones))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Modell.blend'))
