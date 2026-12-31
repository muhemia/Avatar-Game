import unreal as u
import traceback
dest='/Game/Characters/Ashen/'
library=u.EditorAssetLibrary
mesh=library.load_asset(dest+'SK_Ashen')
limbs=[(start+side,mid+side,end+side) for side in ('_l','_r') for start,mid,end in [('upperarm','lowerarm','hand'),('thigh','calf','foot')]]
def build_ik():
    path=dest+'IK_Ashen'
    if library.does_asset_exist(path):
        c=u.IKRigController.get_controller(library.load_asset(path))
        assert c.get_num_solvers()==4 and len(c.get_all_goals())==4
        print('RIG RELOAD',len(c.get_retarget_chains()))
        return
    ik=u.IKRigDefinitionFactory.create_new_ik_rig_asset(dest.rstrip('/'),'IK_Ashen')
    c=u.IKRigController.get_controller(ik)
    for method in [c.add_solver,c.connect_goal_to_solver,c.set_start_bone,c.set_root_motion_bone]:print('RIG API',method.__doc__.splitlines()[0])
    c.set_skeletal_mesh(mesh)
    c.set_root_motion_bone('pelvis')
    options=c.get_solver_types()
    print('RIG OPTIONS',options)
    limb=next(name for name in options if 'limb' in str(name).lower() and 'stretch' not in str(name).lower())
    for start,mid,end in limbs:
        goal=c.add_new_goal('goal_'+end,end)
        solver=c.add_solver(limb)
        assert c.set_start_bone(start,solver)
        # Limb IK gets the end joint from the connected goal.
        assert c.connect_goal_to_solver(goal,solver)
        c.add_retarget_chain('Chain_'+end,start,end,goal)
    assert c.get_num_solvers()==4
    assert library.save_loaded_asset(ik,False)
    print('RIG IK',c.get_num_solvers(),len(c.get_all_goals()))
def bone(name):
    return u.RigElementKey(type=u.RigElementType.BONE,name=name)
def build_control():
    path=dest+'CR_Ashen'
    if library.does_asset_exist(path):return
    bp=u.ControlRigBlueprintFactory.create_new_control_rig_asset(path)
    bp.set_preview_mesh(mesh)
    hierarchy=bp.hierarchy
    edit=bp.get_hierarchy_controller()
    edit.import_bones(mesh.get_editor_property('skeleton'))
    controller=bp.get_controller()
    def node(unit,name,x,y):
        return controller.add_unit_node(unit.static_struct(),'Execute',u.Vector2D(x,y),name,False).get_name()
    source=node(u.RigUnit_BeginExecution,'Forward',-360,0)
    for index,(start,mid,end) in enumerate(limbs):
        target=hierarchy.get_global_transform(bone(end),True)
        settings=u.RigControlSettings()
        settings.control_type=u.RigControlType.EULER_TRANSFORM
        value=hierarchy.make_control_value_from_euler_transform(u.EulerTransform())
        key=edit.add_control('ctrl_'+end,u.RigElementKey(),settings,value,False)
        hierarchy.set_control_offset_transform(key,target,True,True)
        hierarchy.set_control_offset_transform(key,target,False,True)
        get=node(u.RigUnit_GetTransform,'Target_'+end,index*520,-350)
        solve=node(u.RigUnit_TwoBoneIKSimplePerItem,'Solve_'+end,index*520,0)
        def pin(name,default):
            assert controller.set_pin_default_value(name,default,True,False),name
        pin(get+'.Item',key.export_text())
        for field,name in [('ItemA',start),('ItemB',mid),('EffectorItem',end)]:
            pin(solve+'.'+field,bone(name).export_text())
        a,b,c=[hierarchy.get_global_transform(bone(k),True).translation for k in (start,mid,end)]
        axis=(c-a).normal()
        pole=b-a-axis*((b-a).dot(axis))
        pin(solve+'.PoleVector',pole.normal().export_text())
        primary=hierarchy.get_local_transform(bone(mid),True).translation.normal()
        pin(solve+'.PrimaryAxis',primary.export_text())
        assert controller.add_link(get+'.Transform',solve+'.Effector')
        assert controller.add_link(source+'.ExecuteContext',solve+'.ExecuteContext')
        source=solve
    bp.recompile_vm()
    assert library.save_loaded_asset(bp,False)
    print('RIG CR',len(hierarchy.get_controls()))
def verify():
    bp=library.load_asset(dest+'CR_Ashen')
    rig=bp.create_control_rig()
    print('RIG VM',[k for k in dir(rig) if k in ['hierarchy','execute','evaluate_any_thread','evaluate','get_hierarchy','request_init','initialize']])
    hierarchy=rig.get_hierarchy()
    for start,mid,end in limbs:
        control=u.RigElementKey(type=u.RigElementType.CONTROL,name='ctrl_'+end)
        target=hierarchy.get_global_transform(control)
        assert (target.translation-hierarchy.get_global_transform(bone(end)).translation).length()<.01
        target.translation+=u.Vector(0,6,9) if end.startswith('foot') else u.Vector(0,5,12)
        hierarchy.set_global_transform(control,target)
    rig.execute('Forwards Solve')
    for start,mid,end in limbs:
        control=u.RigElementKey(type=u.RigElementType.CONTROL,name='ctrl_'+end)
        distance=(hierarchy.get_global_transform(control).translation-hierarchy.get_global_transform(bone(end)).translation).length()
        print('RIG DIST',end,distance)
        assert distance<.01
build_ik()
build_control()
verify()
