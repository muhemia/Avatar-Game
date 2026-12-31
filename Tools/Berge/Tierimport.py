"""Imports the five mountain animals and builds their materials from Art/Berge/Tiere/Slots.json. Tools/Berge/Unreal.ps1 Tierimport [-Extra '-stoffe -nur=gratbock']
The graph helper and the mesh import come from Tools/Tiere/Import.py. Parameters keep their roles: Aufloesen, Zorn, Spreizen, Glut."""
import unreal as u, json
from pathlib import Path
root=Path(__file__).resolve().parents[2]; cl=u.SystemLibrary.get_command_line().lower(); assert '-tiereimport' in cl
s=(root/'Tools/Tiere/Import.py').read_text(encoding='utf8'); a=s.index('E=u.EditorAssetLibrary'); b=s.index('def keiler():'); c=s.index('def mesh('); d=s.index("for name,make in((")
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True); exec(s[a:b]+s[c:d])
SRC=root/'Art/Berge/Tiere'; SLOTS=json.loads((SRC/'Slots.json').read_text(encoding='utf8'))
def stoff(D,src,name,q):
    t=lambda k:tex(D,src,q[k],'C' if k=='C' else 'N' if k=='N' else 'M'); kind=q['kind']; tint='vertex' in q
    if 'hair card' in kind:
        g=G(D,'M_'+name,shading_model=FOL,two_sided=True,opacity_mask_clip_value=.36); a=g.t(t('M'),'M'); c=g.mul(g.vc(),g.add(g.mul(a,.45,'R'),g.add(g.mul(a,.30,'G'),.45))); g.p(c,'BASE_COLOR'); g.p(.74,'ROUGHNESS'); g.p(.16,'SPECULAR'); g.p(g.mul(c,.6),'SUBSURFACE_COLOR'); g.fade(g.mul(c,.04),a,'B'); return g.done()
    if 'crystal' in kind:
        g=G(D,'M_'+name); a=g.t(t('M'),'M'); vc=g.vc(); two=g.ch(g.e('TextureCoordinate',coordinate_index=1),'r'); fr=g.e('Fresnel',exponent=2.4,base_reflect_fraction=.05); g.p(g.mul(vc,g.add(g.mul(a,.9,'R'),.45)),'BASE_COLOR'); g.p(q['roughness'],'ROUGHNESS'); g.p(.8,'SPECULAR'); e=g.add(g.mul(g.sat(two),.55),g.add(g.mul(a,.35,'G'),g.mul(fr,.5))); g.fade(g.mul(g.mul(e,g.v(*q['emissive'])),g.add(g.mul(g.par('Zorn',0.),2.6),.75))); return g.done()
    if 'masked' in kind:   # feathers
        g=G(D,'M_'+name,shading_model=FOL,opacity_mask_clip_value=.42); a=g.t(t('C'),'C'); c=g.mul(a,g.vc()); g.p(c,'BASE_COLOR'); g.p(.35,'SPECULAR'); g.p(g.mul(c,.3),'SUBSURFACE_COLOR')
        if 'N' in q: g.p(g.t(t('N'),'N'),'NORMAL')
        if 'ORM' in q: o=g.t(t('ORM'),'M'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.fade(g.mul(c,g.add(g.mul(g.mul(o,g.par('Glut',1.),'B'),.13),.04)),a,'A')
        else: g.p(q.get('roughness',.6),'ROUGHNESS'); g.fade(g.mul(c,.04),a,'A')
        return g.done()
    g=G(D,'M_'+name)
    c=g.v(*q['colour']) if 'colour' in q else g.t(t('C'),'C') if 'C' in q else g.vc()
    if tint and 'C' in q: c=g.mul(g.mul(c,g.vc()),1.7 if '1.7' in q['vertex'] else 1.)
    e=g.mul(c,.04)
    if 'Platte' in name:
        o=g.t(t('ORM'),'M'); two=g.e('TextureCoordinate',coordinate_index=1); wn=g.e('VertexNormalWS'); up=g.sat(g.add(g.mul(g.ch(wn,'b'),1.7),-.45)); snow=g.sat(g.mul(g.mul(g.ch(two,'g'),up),1.6)); c=g.lerp(c,g.v(.78,.81,.92),snow); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G'); g.p(g.mul(g.mul(wn,g.ch(two,'r')),g.mul(g.par('Spreizen',0.),18.)),'WORLD_POSITION_OFFSET'); e=g.add(e,g.mul(g.mul(g.v(.42,.16,.95),g.ch(o,'b')),g.add(g.mul(g.par('Zorn',0.),3.),.35)))
    elif 'ORM' in q: o=g.t(t('ORM'),'M'); g.p(o,'AMBIENT_OCCLUSION','R'); g.p(o,'ROUGHNESS','G')
    else: g.p(q.get('roughness',.75),'ROUGHNESS')
    if 'eye' in kind: g.p(.6,'SPECULAR'); e=g.mul(c,g.add(g.mul(g.par('Zorn',0.),7.),.35))
    g.p(c,'BASE_COLOR'); g.p(.34 if 'eye' not in kind else .6,'SPECULAR')
    if 'N' in q: g.p(g.t(t('N'),'N'),'NORMAL')
    g.fade(e); return g.done()
for name,slots in SLOTS.items():
    if '-nur=' in cl and '-nur='+name.lower() not in cl: continue
    D='/Game/Characters/'+name; src=SRC/name; mats={k:stoff(D,src,k,q) for k,q in slots.items() if isinstance(q,dict) and 'kind' in q}; P('STOFFE',name,len(mats))
    if '-stoffe' not in cl: mesh(name,D,src,mats)
P('DONE')
