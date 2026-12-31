// Places spear and sickles after the arms are solved. Included in AnimNode_Ashen.cpp.
if(F.Weapon)
{
    const double busy=FMath::Clamp(FMath::Max(FMath::Max(F.Hang,F.Climb),FMath::Max(F.Tuck,F.RollPose))*1.5,0.,1.);
    // Rotation that leads from the rest frame of a fist (palm ray, knuckles) to the weapon in it.
    auto fistFrame=[&](int side)
    {
        const TCHAR c=side?'r':'l';
        auto n=[&](const TCHAR* t){return FName(*FString::Printf(TEXT("%s_%c"),t,c));};
        const V ray=bind(id(n(TEXT("palm"))))-bind(id(n(TEXT("hand")))),knuckle=bind(id(n(TEXT("index_01"))))-bind(id(n(TEXT("pinky_01"))));
        return Rot[id(n(TEXT("hand")))]*FRotationMatrix::MakeFromXZ(ray,knuckle).ToQuat();
    };
    if(spear)
    {
        const double away=FMath::Clamp(FMath::Max(busy,FMath::Max(F.Low,F.Wall)*1.5),0.,1.);
        const FQuat grasp=fistFrame(1);
        const V along=grasp.RotateVector(Z);
        // Standing still the butt rests on the ground, otherwise the fist holds the balance point.
        const double still=standing*(1.-F.Arms)*(1.-F.Kneel);
        const double slide=FMath::Lerp(FMath::Lerp(6.,14.,F.Arms),FMath::Clamp((8.6-hand[1].Z)/FMath::Max(.5,along.Z),-70.,70.),still);
        const V held=hand[1]+grasp.RotateVector(V(1.5,-2.6,0))+along*slide;
        const V rack=Pos[chest]+F.Spine.RotateVector(V(-24.+F.Low*10.,6.,-2.+F.Low*16.));
        const FQuat stow=FRotationMatrix::MakeFromZX(stowed*FMath::Sign(stowed.Z+1.e-6),F.Spine.RotateVector(X)).ToQuat();
        const V at=FMath::Lerp(held,rack,away);
        const FQuat turn=blend(grasp,stow,away);
        place("bow_grip",at,turn);
        const V ahead=turn.RotateVector(Z);
        place("arrow_nock",at+ahead*10.,align(-Z,ahead));
        fk(id("tip_marker"),Rot[id("arrow_nock")]);
        const double tilt=.50+.72*F.Low;
        place("quiver_base",Pos[chest]+F.Spine.RotateVector(V(-21.,2.,-4.+F.Low*18.)),F.Spine*FQuat(X,tilt));
    }
    else
    {
        // While climbing they stay in the fists.
        const double onBelt=FMath::Clamp(FMath::Max(FMath::Max(F.Hang,FMath::Clamp(F.PullUp*3.,0.,1.)*F.Climb),FMath::Max(F.Tuck,F.RollPose))*1.5,0.,1.);
        for(int i=0;i<2;++i)
        {
            const double s=i?1.:-1.;
            const FQuat grasp=fistFrame(i),hung=Rot[hip]*FQuat(X,s*.22)*FQuat(Y,UE_PI*.94);
            const V held=hand[i]+grasp.RotateVector(V(1.6,-s*2.3,0)),belt=Pos[hip]+Rot[hip].RotateVector(V(-3.,s*20.,9.));
            place(i?"bow_grip":"bow_top",FMath::Lerp(held,belt,onBelt),blend(grasp,hung,onBelt));
        }
        place("arrow_nock",hand[1]-F.Aim*60.,align(-Z,F.Aim));
        fk(id("tip_marker"),Rot[id("arrow_nock")]);
    }
}
