"""Shape the bodies and heads of the yellow and the violet Ashen with the MetaHuman Creator of the installed engine. Local only, no Core Data, no sign-in.
Run in an empty throwaway project with the plugins PythonScriptPlugin, EditorScriptingUtilities and MetaHumanCharacter:
UnrealEditor.exe <Projekt>.uproject -ExecutePythonScript="Koerper.py <Zielordner Art/Helden>" -unattended -RenderOffscreen"""
import unreal as u,sys
out=sys.argv[-1]
P=lambda *a:u.log("PROBE "+" ".join(map(str,a)))
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(["/MetaHumanCharacter"],True)
E=u.EditorAssetLibrary; S=u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
def fbx(o,f):
    t=u.AssetExportTask(); t.object=o; t.filename=f; t.automated=True; t.prompt=False; t.replace_identical=True
    op=u.FbxExportOption(); op.level_of_detail=False; op.collision=False; t.options=op; P("export",f,u.Exporter.run_asset_export_task(t))
# landmark: (dx outward, dy forward, dz up) in cm for the right side, mirrored to the left
HELD={
 "Gelb":(2.4,{"Muscularity":1.5,"Fat":-2.2,"Masculine/Feminine":-1.7,"Height":200.,"Waist":80.,"Hip":99.,"Thigh":57.,"Calf":38.,"Bicep":38.,"Forearm":31.,"Hand Circumference":25.,"Across Shoulder":45.,"Upper Arm Length":38.,"Lower Arm Length":29.5},
  {21:(.05,0,-.1),28:(.18,.1,-.40),29:(-.25,-.1,-.15),30:(.38,.2,-.60),62:(0,.45,-.70),8:(0,.2,-.60),23:(.32,.30,.25),25:(.15,.35,-.10),26:(0,.50,-.42),24:(0,.45,-.45),59:(0,.45,-.2),18:(.06,0,.02),19:(.03,0,-.03),20:(0,0,-.17),37:(0,0,.05),
   64:(0,.10,-.35),6:(0,.45,.05),45:(.22,0,-.05),65:(0,.05,-.15),32:(.28,-.05,-.12),7:(0,-.2,.35),42:(-.1,0,.2),60:(0,0,.35),73:(-.10,0,0),5:(0,-.10,-.05),4:(0,-.05,.03)}),
 "Violett":(2.0,{"Muscularity":.55,"Fat":-1.5,"Masculine/Feminine":1.7,"Height":184.,"Waist":63.,"Hip":94.,"Thigh":53.,"Calf":35.,"Bicep":27.5,"Across Shoulder":35.,"Chest":90.,"Underbust":74.,"Neck":32.5},
  {21:(-.25,0,.05),28:(-.42,0,.15),29:(-.45,0,.15),30:(-.42,.10,.05),43:(-.35,0,.05),62:(0,.20,-.05),8:(0,.05,.05),41:(.05,.10,.20),23:(.22,.28,.35),25:(.10,.05,.42),26:(.05,.05,.22),24:(0,.05,-.08),18:(.22,-.02,.38),19:(-.06,.02,-.12),
   20:(.02,.03,.16),37:(.03,0,-.02),45:(-.32,0,.08),64:(0,-.05,.18),6:(0,-.05,.05),65:(0,0,.10),5:(0,.16,.08),4:(0,.18,-.08),32:(-.05,0,.05),27:(0,0,.25),60:(0,0,.2)})}
for name,(k,body,face) in HELD.items():
    c=u.AssetToolsHelpers.get_asset_tools().create_asset("Ashen"+name,"/Game",u.MetaHumanCharacter,u.new_object(type=u.MetaHumanCharacterFactoryNew)); assert S.try_add_object_to_edit(c)
    new=[]
    for b in S.get_body_constraints(character=c,scale_measurement_ranges_with_height=False):
        n=str(b.name)
        if n in body: b.is_active=True; b.target_measurement=body[n]
        new.append(b)
    S.set_body_constraints(character=c,body_constraints=new); S.commit_body_state(character=c)
    for b in S.get_body_constraints(character=c,scale_measurement_ranges_with_height=False): P("BC",name,b.name,round(b.target_measurement,2))
    lm=S.get_face_landmarks(character=c); ids=[];d=[]
    for i,(a,b,e) in face.items():
        v=lm[i]; j=min(range(len(lm)),key=lambda q:(lm[q].x+v.x)**2+(lm[q].y-v.y)**2+(lm[q].z-v.z)**2); sg=1 if v.x>0 else -1
        ids.append(i); d.append(u.Vector(a*k*sg if abs(v.x)>.1 else 0,b*k,e*k))
        if j!=i and abs(v.x)>.1: ids.append(j); d.append(u.Vector(-a*k*sg,b*k,e*k))
    S.translate_face_landmarks(character=c,landmark_indices=ids,deltas=d); S.commit_face_state(character=c)
    g=u.MetaHumanGeometryExportParams(); g.project_path="/Game/X"+name; g.head_skeletal_mesh=True; g.body_skeletal_mesh=True; g.overwrite_existing_assets=True
    P("geo",u.MetaHumanCharacterExportBlueprintLibrary.export_geometry(c,g))
    for a in E.list_assets("/Game/X"+name,True):
        o=E.load_asset(a)
        if isinstance(o,u.SkeletalMesh): P(a,o.get_bounds().box_extent); fbx(o,"%s/%s/Quellen/%s.fbx"%(out,name,o.get_name()))
    S.remove_object_to_edit(c)
P("DONE"); u.SystemLibrary.quit_editor()
