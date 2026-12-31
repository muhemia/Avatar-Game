"""Both materials of the hunter's sense: the wave over the ground and the glow of the animals. Tools/Leuchtwald/Unreal.ps1 Spuersinn -Extra '-SpuerImport'"""
import unreal as u
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); M=u.MaterialEditingLibrary; D='/Game/Mondhain/Spuersinn'; MP=u.MaterialProperty
def put(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]; return o
class Stoff:
    def __init__(s,name,**kw):
        p=D+'/'+name; s.m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,D,u.Material,u.MaterialFactoryNew()); M.delete_all_material_expressions(s.m); s.i=0
        put(s.m,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,disable_depth_test=True,use_translucency_vertex_fog=False,**kw)
    def e(s,c,**k): s.i+=1; return put(M.create_material_expression(s.m,getattr(u,'MaterialExpression'+c),-2200+200*(s.i%9),200*(s.i//9)),**k)
    def link(s,a,b,pin=''): assert M.connect_material_expressions(a,'',b,pin),pin; return b
    def k(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else v
    def op(s,c,a,b): n=s.e(c); s.link(s.k(a),n,'A'); s.link(s.k(b),n,'B'); return n
    def mul(s,a,b): return s.op('Multiply',a,b)
    def add(s,a,b): return s.op('Add',a,b)
    def sub(s,a,b): return s.op('Subtract',a,b)
    def sat(s,a): return s.link(a,s.e('Saturate'))
    def par(s,n,v): return s.e('ScalarParameter',parameter_name=n,default_value=float(v))
    def out(s,n,p): assert M.connect_material_property(n,'',p),p
    def done(s):
        M.recompile_material(s.m); assert E.save_loaded_asset(s.m,False); u.log('PROBE SPUER '+s.m.get_name())
# The ring: point of the scene behind this pixel, its distance from the middle, a bright front and a faint trail behind it.
g=Stoff('M_SpuerWelle',two_sided=True); cam=g.e('CameraPositionWS'); wp=g.e('WorldPosition'); ray=g.sub(wp,cam); far=g.op('Divide',g.e('SceneDepth'),g.e('PixelDepth')); at=g.add(cam,g.mul(ray,far))
mid=g.e('VectorParameter',parameter_name='Mitte',default_value=u.LinearColor(0,0,0,0)); d=g.op('Distance',at,mid); r=g.par('Radius',3000); back=g.sub(r,d)
front=g.sat(g.sub(1.,g.mul(g.link(back,g.e('Abs')),1/130.))); inside=g.sat(g.mul(back,1/60.)); trail=g.sat(g.sub(1.,g.mul(back,1/1500.))); trail=g.mul(g.mul(trail,trail),inside)
kraft=g.sat(g.add(g.mul(front,.55),g.mul(trail,.15))); kraft=g.mul(kraft,g.par('Kraft',1)); farbe=g.e('VectorParameter',parameter_name='Farbe',default_value=u.LinearColor(.35,.9,1.,1)); g.out(g.mul(farbe,1.3),MP.MP_EMISSIVE_COLOR); g.out(kraft,MP.MP_OPACITY); g.done()
# The animal: a soft body with a bright rim, seen through everything.
g=Stoff('M_SpuerTier',used_with_skeletal_mesh=True); f=g.e('Fresnel',exponent=2.2,base_reflect_fraction=0.); k=g.par('Kraft',1); farbe=g.e('VectorParameter',parameter_name='Farbe',default_value=u.LinearColor(.2,.85,1.,1))
g.out(g.mul(farbe,g.add(1.2,g.mul(f,2.4))),MP.MP_EMISSIVE_COLOR); g.out(g.sat(g.mul(g.add(.30,g.mul(f,.70)),k)),MP.MP_OPACITY); g.done()
