"""Sahir, the antelope of the desert: long ringed horns, an amber neck frill like a lizard, dark flank band, flames of rust.
It stands on the skeleton and hit volumes of Velis, so hunt, flight and trail stay the same. The Velis scripts run with the changes listed here.
blender -b --factory-startup -P Tools/Wueste/Tiere/Sahir.py -- form | modell | malen [schnell] | export [bilder=<folder>] -> Art/Sahir"""
import bpy, sys
from pathlib import Path
HERE=Path(__file__).resolve(); root=HERE.parents[3]; OUT=root/'Art/Sahir'; OUT.mkdir(parents=True,exist_ok=True); V=root/'Tools/Velis'; step=sys.argv[sys.argv.index('--')+1]
def run(name,*changes):
    s=(V/(name+'.py')).read_text(encoding='utf8')
    for a,b in changes: assert s.count(a)>=1,(name,a[:60]); s=s.replace(a,b)
    exec(compile(s,name,'exec'),dict(__file__=str(V/(name+'.py')),__name__='sahir'))
def cut(name,a,b,new):
    s=(V/(name+'.py')).read_text(encoding='utf8'); i=s.index(a); j=s.index(b); return s[i:j],new
FOLDER=("'Art/Velis'","'Art/Sahir'"); COAT=("exec((Path(__file__).parent/'Coat.py').read_text(encoding='utf8'))","exec((Path(__file__).parent/'Coat.py').read_text(encoding='utf8')); exec((root/'Tools/Wueste/Tiere/Sahir_Fell.py').read_text(encoding='utf8'))")
HORNS='''# --- horns: long, ringed, a slow twist. Frill: ribs round the neck, membrane between them
horn=Part(); fin=Part()
for s in(1,-1):
    M=np.array([1,s,1.]); n=120; beam=curve(np.array([(79.5,3.6,168.5),(75.5,5.8,184),(67,10.5,203),(54,16.5,222),(37,21,238),(18,22.5,249)])*M,n); t=np.linspace(0,1,n); ph=t*2*np.pi*1.6; T_=nz(np.gradient(beam,axis=0)); N_=nz(np.cross(T_,[0,1.,0])); beam=beam+(N_*np.cos(ph)[:,None]+np.array([0,1.,0])*np.sin(ph)[:,None])*(1.5*np.sin(np.pi*t))[:,None]
    ring=np.maximum(0,np.sin(t**.85*2*np.pi*23))**2*(1-ss(.62,.80,t)); tube(horn,beam,np.interp(t,[0,.08,.6,1],[2.7,2.35,1.6,.16])+.42*ring*(1-.5*t),13)
K=17; ribs=[]
for k in range(K):
    a=math.radians(-128+256*k/(K-1)); L=(27+6*math.cos(a))*(1-.12*(k%2)); c=np.array([70.5,0,151.]); ax=nz(np.array([.62,0,.78])); u1=nz(np.cross([0,1.,0],ax)); o=u1*-math.cos(a)+np.array([0,1.,0])*math.sin(a); r0=np.array([c+o*5.4,c+o*(5.4+L*.38)-ax*(L*.22),c+o*(5.4+L*.72)-ax*(L*.52),c+o*(5.4+L*.90)-ax*(L*.88)]); ribs.append(curve(r0,15)); tube(horn,ribs[-1],np.linspace(.62,.10,15),6)
for k in range(K-1):
    nvv=9; v=np.linspace(0,1,nvv); uu=np.linspace(0,1,15); reach=1-.16*np.sin(np.pi*v)**.8; Q=np.zeros((15,nvv,3))
    for j in range(nvv): q=np.minimum(uu*reach[j],1)*14; i=np.minimum(q.astype(int),13); f=(q-i)[:,None]; Q[:,j]=(ribs[k][i]*(1-f)+ribs[k][i+1]*f)*(1-v[j])+(ribs[k+1][i]*(1-f)+ribs[k+1][i+1]*f)*v[j]
    fin.add(Q.reshape(-1,3),grid(15,nvv),np.stack(np.meshgrid(.02+.46*v,1-uu,indexing='xy'),-1).reshape(-1,2),0.)
'''
if step=='form': run('Form',FOLDER,("def face(s):","F.ball((30,0,128),(25,8.5,11),12); F.limb([(50,0,126,13),(60,0,138,10.2),(69,0,152,8.6)],7,.72); F.ball((52,0,103),(12,8,14),8)\ndef face(s):",))
if step=='modell':
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'Form.blend')); s=(V/'Model.py').read_text(encoding='utf8'); i=s.index('# --- antlers'); j=s.index('# --- veil tail'); a=s.index('blade=['); b=s.index('\n',a)
    tail="blade=[((-71,0,119),(-86,0,104),(-98,1,78),(-112,3,44),7.5,0,0),((-71,1.5,118),(-84,5,108),(-98,10,86),(-112,15,58),6.5,1,30),((-71,-1.5,118),(-84,-5,108),(-98,-10,86),(-112,-15,58),6.5,2,-30)]"
    run('Model',FOLDER,(s[i:j],HORNS),(s[a:b],tail),COAT,("plant(crest,700,8.5","plant(crest,900,10.5"))
if step=='malen':
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'Modell.blend')); run('Paint',FOLDER,COAT,("a=np.array([.30,.78,.82]); b=np.array([.66,.52,.92]); c=np.array([.94,.95,1.])","a=np.array([.96,.62,.20]); b=np.array([.80,.25,.12]); c=np.array([1.,.90,.62])"),("np.array([.36,.30,.62])","np.array([.62,.34,.16])"),
      ("bk=np.array([.22,.20,.36])","bk=np.array([.70,.46,.26])"),("np.array([.86,.60,.66])","np.array([.88,.58,.44])"),("np.array([.90,.76,.86])","np.array([.96,.80,.62])"),("np.array([.86,.82,.93])*fr","np.array([.95,.88,.74])*fr"),("np.array([.09,.20,.42])","np.array([.42,.16,.03])"),("np.array([.26,.58,.80])","np.array([1.,.62,.16])"),("np.array([.62,.60,.80])*.16","np.array([.95,.80,.58])*.16"),("(.62,.55,.60,1)","(.16,.10,.07,1)"))
if step=='export':
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'Fertig.blend')); shots=next((a[7:] for a in sys.argv if a.startswith('bilder=')),None)
    if shots: sys.path.insert(0,str(root/'Tools/Tiere')); from Kern import views; views(Path(shots),'Sahir',dict(Seite=((30,-520,150),(5,0,125),50),Vorn=((330,-210,190),(45,0,140),50)))
    run('Export',FOLDER,("'SK_Velis.fbx'","'SK_Sahir.fbx'"),("b.name='Velis'","b.name='Sahir'"))
