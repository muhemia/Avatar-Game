"""Bake rest positions, then paint coat, fins, hair and eye textures in numpy. All textures are own work.
blender -b Art/Velis/Modell.blend -P Tools/Velis/Paint.py -> Art/Velis/Textures, Art/Velis/Fertig.blend"""
import bpy,numpy as np,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; out=root/'Art/Velis'; tx=out/'Textures'; tx.mkdir(exist_ok=True); sc=bpy.context.scene; D=bpy.data.objects
exec((Path(__file__).parent/'Coat.py').read_text(encoding='utf8')); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(name,A,data=False):
    h,w=A.shape[:2]; A=np.concatenate([A,np.ones((h,w,1))],2) if A.shape[2]==3 else A; im=bpy.data.images.new(name,w,h,alpha=True); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(A.astype(np.float32).ravel()); im.filepath_raw=str(tx/(name+'.png')); im.file_format='PNG'; im.save(); return im
def raster(o,N):
    """rest position and normal per texel, rasterised from the triangles, plus gutter"""
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); L=np.empty(n*3,int); me.loop_triangles.foreach_get('loops',L); Vx=np.empty(n*3,int); me.loop_triangles.foreach_get('vertices',Vx); U=np.empty(len(me.loops)*2,np.float32); me.uv_layers['UV'].data.foreach_get('uv',U); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); Nn=np.empty(len(P)*3,np.float32); me.vertex_normals.foreach_get('vector',Nn); Nn=Nn.reshape(-1,3); T=U.reshape(-1,2)[L].reshape(-1,3,2)*N-.5; Vx=Vx.reshape(-1,3)
    pos=np.zeros((N,N,3),np.float32); nor=pos.copy(); hit=np.zeros((N,N),bool); lo=np.floor(T.min(1)).astype(int)-1; hi=np.ceil(T.max(1)).astype(int)+1
    for k in range(n):
        (x0,y0),(x1,y1)=lo[k],hi[k]; x0=max(x0,0);y0=max(y0,0);x1=min(x1,N-1);y1=min(y1,N-1); a,b,c=T[k]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        X=np.arange(x0,x1+1)[None]; Y=np.arange(y0,y1+1)[:,None]; w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; w2=1-w0-w1; m=(w0>-.02)&(w1>-.02)&(w2>-.02)
        if not m.any(): continue
        yy,xx=np.nonzero(m); W=np.stack([w0[m],w1[m],w2[m]],1); pos[yy+y0,xx+x0]=W@P[Vx[k]]; nor[yy+y0,xx+x0]=W@Nn[Vx[k]]; hit[yy+y0,xx+x0]=1
    for _ in range(6):
        g=np.zeros_like(hit)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
            s=np.roll(hit,(dy,dx),(0,1))&~hit&~g; pos[s]=np.roll(pos,(dy,dx),(0,1))[s]; nor[s]=np.roll(nor,(dy,dx),(0,1))[s]; g|=s
        hit|=g
    return pos,nor,hit
def strands(P,F,across,along,seed):
    F=np.asarray(F); a=(P*F).sum(1,keepdims=True); return lattice(P*across-F*a*(across-along),seed)
def paint(o,name,N,ear=False):
    pos,nor,hit=raster(o,N); m=hit; P=pos[m].astype(float); F=flow(P); base=coat(P) if not ear else None; H=np.zeros(len(P)); B=np.zeros((len(P),3)); step=400000
    for i in range(0,len(P),step):
        q=slice(i,i+step); a=strands(P[q],F[q],3.4,.42,1); b=strands(P[q],F[q],7.5,.9,2); c=lattice(P[q]*1.1,4); H[q]=.55*a+.45*b; B[q]=base[q]*(.66+.42*a[:,None]+.24*b[:,None])*(.93+.14*c[:,None])
    tip=ss(.72,.95,H)[:,None]; B=B*(1-.16*tip)+np.array([.62,.60,.80])*.16*tip*(.3+B.mean(1,keepdims=True)*1.4)
    C=np.zeros((N,N,3)); C[m]=np.clip(B,0,1); hh=np.zeros((N,N),np.float32); hh[m]=H; gx=(np.roll(hh,-1,1)-np.roll(hh,1,1))*1.5; gy=(np.roll(hh,-1,0)-np.roll(hh,1,0))*1.5; bad=~(np.roll(hit,1,0)&np.roll(hit,-1,0)&np.roll(hit,1,1)&np.roll(hit,-1,1)); gx[bad]=0; gy[bad]=0
    wet=np.zeros((N,N)); x,y,z=P.T; w=np.zeros(len(P)); w=ss(105.4,106.8,x+.25*(z-152))*(z>150)+(np.hypot((x-89)/4.6,(z-162.9)/3.5)<1.0)*(np.abs(y)>4)*(x>80); wet[m]=np.clip(w,0,1); s=1-.9*wet; nrm=np.stack([-gx*s,-gy*s,np.ones((N,N))],2); nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
    ao=np.ones((N,N)); z=pos[...,2]; nn=nor[...,2]; ao=np.where(hit,.72+.28*np.clip(.55+.45*nn+.25*np.clip((z-20)/90,0,1),0,1),1); rough=np.where(hit,.74-.10*hh,.7)*(1-wet)+.24*wet
    save('T_'+name+'_C',C); save('T_'+name+'_N',nrm*.5+.5); save('T_'+name+'_ORM',np.stack([ao,rough,wet],2))
paint(D['Koerper'],'Fell',2048 if 'schnell' in sys.argv else 4096)
# --- ears: own small sheet, inside in U 0..1 of the left half, back in the right half
o=D['Ohren']; t=np.empty(len(o.data.vertices),np.float32); o.data.attributes['ohr'].data.foreach_get('value',t); l=o.data.uv_layers['UV']
for p in o.data.polygons:
    for i in p.loop_indices: q=l.data[i]; q.uv=(q.uv[0]*.5+(.5 if t[o.data.loops[i].vertex_index]>1.5 else 0),q.uv[1])
N=512; v,u=np.mgrid[0:N,0:N]/N; loc=u*2%1; e=np.abs(loc-.5)*2; back=u>=.5; n=lattice(np.stack([u*160,v*14,0*u],-1).reshape(-1,3),7).reshape(N,N); n2=lattice(np.stack([u*70,v*6,0*u],-1).reshape(-1,3),8).reshape(N,N)
ins=np.array([.86,.60,.66])*(1-v[...,None])*.55+np.array([.90,.76,.86])*(.45+.55*v[...,None]); ins=ins*(1-.55*np.exp(-v*5))[...,None]; fr=ss(.35,.8,e+.35*(n2-.5))[...,None]; ins=ins*(1-fr)+np.array([.86,.82,.93])*fr; bk=np.array([.22,.20,.36])*(1-.35*v[...,None]); C=np.where(back[...,None],bk,ins); C=C*(1-ss(.80,.98,np.maximum(e,v*1.02))[...,None]*.75); save('T_Ohr_C',np.clip(C*(.72+.5*n[...,None]),0,1))
# --- fins: left half antler sail cell, right half tail blade. RGB colour, A opacity
N=1024; v,u=np.mgrid[0:N,0:N]/N; w=1-v; A=np.zeros((N,N)); C=np.zeros((N,N,3)); G=np.zeros((N,N)); P=np.stack([u*9,v*5,0*u],-1).reshape(-1,3); n=lattice(P*1.6,3).reshape(N,N); n2=lattice(P*7,4).reshape(N,N); ln=lambda d,k:np.exp(-(d/k)**2)
a=np.array([.30,.78,.82]); b=np.array([.66,.52,.92]); c=np.array([.94,.95,1.])
def tint(t,k): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t if k else b*(1-t)+a*t
L=u<.5; q=np.clip((u-.02)/.46,0,1); side=np.minimum(q,1-q); vein=ln(side,.030)
for k in range(1,9): s0=k/9-.10; d=w-(s0+side*(.72+.05*np.sin(k*3))+.02*(n-.5)); vein=np.maximum(vein,.85*ln(d,.0065)*(side>.01))
for k in range(1,5): vein=np.maximum(vein,.5*ln(q-(k/5+.03*np.sin(w*9+k)+.05*(n-.5)*w),.007)*ss(.15,.4,w))
edge=ss(.955,.99,w); hue=tint(.15+.9*w+.5*(n-.5),1); col=hue*(1-.75*vein[...,None])+c*.75*vein[...,None]; col=col*(1-edge[...,None])+c*edge[...,None]; op=.34+.18*n+.5*vein+.4*edge; C[L]=col[L]; A[L]=op[L]; G[L]=np.clip(.25+.75*vein+.7*edge+.25*w,0,1)[L]
q=np.clip((u-.52)/.46,0,1)*2-1; m=np.abs(q); vein=ln(m,.03)
for k in range(0,17): d=(w-k/17.)-m*(.17+.10*w)-.012*(n-.5); vein=np.maximum(vein,.8*ln(d,.0055)*(m<.985))
for k in range(1,4): vein=np.maximum(vein,.35*ln(m-k/4.+.05*(n-.5),.012))
edge=ss(.93,.985,m); hue=tint(1.15-1.25*w+.5*(n-.5),0); hue=hue*(1-(1-ss(0,.22,w))[...,None]*.55)+np.array([.36,.30,.62])*((1-ss(0,.22,w))[...,None]*.55); col=hue*(1-.7*vein[...,None])+c*.7*vein[...,None]; col=col*(1-edge[...,None]*.8)+c*edge[...,None]*.8; op=(.42+.16*n+.42*vein+.35*edge)+.5*(1-ss(0,.12,w)); R=~L; C[R]=col[R]; A[R]=op[R]; G[R]=np.clip(.2+.7*vein+.6*edge+.35*w,0,1)[R]
save('T_Flosse_C',np.concatenate([np.clip(C,0,1),np.clip(A,0,1)[...,None]],2)); save('T_Flosse_G',np.stack([G,n,n2],2))
# --- hair cards: four variants, lower half short coat, upper half long ruff. R strand shade, G root to tip, A mask
N=1024; M=np.zeros((N,N)); S=np.full((N,N),.68); T=np.tile((1-(np.arange(N)%(N//2))/(N//2))[:,None],(1,N)); rng=np.random.default_rng(5); y=np.arange(N//2)/(N//2)
for half in(0,1):
    for k in range(4):
        for i in range(34 if half else 30):
            x0=rng.uniform(.10,.90); top=rng.uniform(.50,1.) if half else rng.uniform(.30,1.); bend=rng.normal(0,.10); wv=rng.uniform(0,.02); ph=rng.uniform(0,6); xs=x0+(.5-x0)*.35*y**1.6+bend*y**2+wv*np.sin(y*7+ph); wd=rng.uniform(1.5,3.0)*np.clip(1-(y/top)**2.2,0,1); sh=rng.uniform(.35,1)
            for j in np.nonzero(y<top)[0]:
                cx=(k+np.clip(xs[j],.02,.98))*N/4; r=max(wd[j],.3); i0=int(max(cx-4,k*N//4)); i1=int(min(cx+5,(k+1)*N//4-1)); X=np.arange(i0,i1+1); al=np.clip(r-np.abs(X-cx)+.5,0,1); row=N-1-(j+(N//2 if not half else 0)) if False else (N//2-1-j+(N//2 if half else 0)); o1=al>M[row,i0:i1+1]; M[row,i0:i1+1]=np.maximum(M[row,i0:i1+1],al); S[row,i0:i1+1]=np.where(o1|(al>.8),sh,S[row,i0:i1+1]); T[row,i0:i1+1]=y[j]
save('T_Fellkarte_M',np.stack([S,T,M,M],2))
# --- eye: deep blue iris with a horizontal pupil
N=512; v,u=(np.mgrid[0:N,0:N]/N-.5)*2; r=np.hypot(u,v); an=np.arctan2(v,u); n=lattice(np.stack([an*14,r*3,0*r],-1).reshape(-1,3),2).reshape(N,N); iris=(ss(.60,.56,r))[...,None]; C=np.array([.055,.045,.07])*(1-iris)+iris*(np.array([.09,.20,.42])*(1-r[...,None])+np.array([.26,.58,.80])*r[...,None])*(.55+.8*n[...,None]); pup=ss(1.12,.9,np.hypot(u/.36,v/.21))[...,None]; C=C*(1-pup)+.004*pup; C*=1-.8*np.exp(-((r-.6)/.05)**2)[...,None]; save('T_VelisAuge_C',np.clip(C,0,1))
# --- preview materials
def node(m,img,alpha=None,vc=False,noncolor=False,rough=.7,emit=0):
    m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(str(tx/(img+'.png'))); b.inputs['Roughness'].default_value=rough
    if vc:
        i.image.colorspace_settings.name='Non-Color'; at=t.nodes.new('ShaderNodeVertexColor'); at.layer_name='Farbe'; x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.5; t.links.new(at.outputs[0],x.inputs[6]); t.links.new(i.outputs[0],x.inputs[7]); s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(i.outputs[0],s.inputs[0]); cc=t.nodes.new('ShaderNodeCombineColor'); [t.links.new(s.outputs[0],cc.inputs[q]) for q in range(3)]; t.links.new(cc.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],b.inputs[0])
    else: t.links.new(i.outputs[0],b.inputs[0])
    if alpha: t.links.new(i.outputs[1],b.inputs['Alpha'])
    if emit: t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
M=bpy.data.materials; node(M['V_Fell'],'T_Fell_C'); node(M['V_Flosse'],'T_Flosse_C',True,emit=.35,rough=.35); node(M['V_Haar'],'T_Fellkarte_M',True,vc=True); node(M['V_Auge'],'T_VelisAuge_C',rough=.05)
eo=M.new('V_Ohr'); node(eo,'T_Ohr_C'); D['Ohren'].data.materials[0]=eo
for n in('V_Horn','V_Huf'): M[n].use_nodes=True; M[n].node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.62,.55,.60,1) if n=='V_Horn' else (.022,.018,.030,1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fertig.blend')); print('INFO fertig')
