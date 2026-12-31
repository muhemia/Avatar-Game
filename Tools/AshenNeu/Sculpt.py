import unreal as u
out=str(__import__("pathlib").Path(__file__).resolve().parents[2]/"Saved/Sculpt")
P=lambda *a:u.log("PROBE "+" ".join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(["/MetaHumanCharacter"],True)
E=u.EditorAssetLibrary; S=u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
def fbx(o,name):
    t=u.AssetExportTask(); t.object=o; t.filename=out+"/"+name; t.automated=True; t.prompt=False; t.replace_identical=True
    op=u.FbxExportOption(); op.level_of_detail=False; op.collision=False; t.options=op
    P("export",name,u.Exporter.run_asset_export_task(t))
# landmark: (dx outward, dy forward, dz up) in cm, applied to both sides
face={21:(-.15,0,-.1),28:(.05,.1,-.35),29:(-.45,-.15,-.1),30:(.25,.25,-.45),62:(0,.45,-.45),8:(0,.2,-.35),
 23:(.15,.25,.35),25:(.1,.2,.05),26:(0,.35,-.3),24:(0,.35,-.42),59:(0,.3,-.2),18:(.1,0,.22),19:(.05,0,-.05),
 20:(0,0,-.13),37:(0,0,.06),64:(0,.15,-.1),6:(0,.3,.05),45:(-.2,0,.05),65:(0,.1,0),32:(.12,-.05,-.05),
 7:(0,-.1,.35),27:(0,0,.3),42:(-.2,0,.2),60:(0,0,.3),73:(-.15,0,0),5:(0,-.05,-.03),4:(0,-.02,.0)}
bodies={"Muscularity":1.0,"Fat":-1.6,"Masculine/Feminine":-1.3,"Height":192.,"Waist":80.,"Hip":101.,"Thigh":59.,"Bicep":36.5}
for name,k in (("C",2.7),):
    c=u.AssetToolsHelpers.get_asset_tools().create_asset("Ashen"+name,"/Game",u.MetaHumanCharacter,u.new_object(type=u.MetaHumanCharacterFactoryNew))
    assert S.try_add_object_to_edit(c)
    if True:
        bc=S.get_body_constraints(character=c,scale_measurement_ranges_with_height=False); new=[]
        for b in bc:
            n=str(b.name)
            if n in bodies: b.is_active=True; b.target_measurement=bodies[n]
            new.append(b)
        S.set_body_constraints(character=c,body_constraints=new); S.commit_body_state(character=c)
        for b in S.get_body_constraints(character=c,scale_measurement_ranges_with_height=False): P("BC",b.name,round(b.target_measurement,2))
    lm=S.get_face_landmarks(character=c); ids=[];d=[]
    for i,(a,b,e) in face.items():
        v=lm[i]; j=min(range(len(lm)),key=lambda q:(lm[q].x+v.x)**2+(lm[q].y-v.y)**2+(lm[q].z-v.z)**2)
        sg=1 if v.x>0 else -1
        ids.append(i); d.append(u.Vector(a*k*sg if abs(v.x)>.1 else 0,b*k,e*k))
        if j!=i and abs(v.x)>.1: ids.append(j); d.append(u.Vector(-a*k*sg,b*k,e*k))
    S.translate_face_landmarks(character=c,landmark_indices=ids,deltas=d); S.commit_face_state(character=c)
    g=u.MetaHumanGeometryExportParams(); g.project_path="/Game/X"+name; g.head_skeletal_mesh=True; g.body_skeletal_mesh=True; g.overwrite_existing_assets=True
    P("geo",u.MetaHumanCharacterExportBlueprintLibrary.export_geometry(c,g))
    for a in E.list_assets("/Game/X"+name,True):
        o=E.load_asset(a); P(a,type(o).__name__)
        if isinstance(o,u.SkeletalMesh): fbx(o,name+"_"+o.get_name()+".fbx")
    S.remove_object_to_edit(c)
P("DONE")
u.SystemLibrary.quit_editor()
