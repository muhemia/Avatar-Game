// Arm goals for spear and sickles, inside the arm loop of AnimNode_Ashen.cpp. i 0 left, 1 right.
// handled: the arm no longer follows the take. holding: the fist is turned to the shaft. fist: fingers closed.
double handled=0.,holding=0.,fist=0.;
V shaft=Z;
const double busy=FMath::Clamp(FMath::Max(FMath::Max(F.Hang,F.Climb),FMath::Max(F.Tuck,F.RollPose))*1.5,0.,1.);
if(spear)
{
    const V up=sightUp,face=Pos[id("head")];
    const double carried=(1.-busy)*(1.-FMath::Clamp(F.Low*1.5,0.,1.))*(1.-FMath::Clamp(F.Wall*1.5,0.,1.)),still=standing*(1.-F.Arms)*(1.-F.Kneel);
    if(i)
    {
        // Drawn back beside the ear, then through. The empty hand reaches over the shoulder for the next spear.
        const V back=face+Y*21.-F.Aim*(6.+30.*F.Draw)+up*(7.-3.*F.Draw),through=shoulder+F.Aim*56.-up*12.-Y*16.;
        goal=FMath::Lerp(goal,shoulder+V(27.,15.,-37.),still);
        goal=FMath::Lerp(goal,FMath::Lerp(back,through,F.Throw),F.Arms);
        const double fetch=FMath::Clamp(F.Spent/.40,0.,1.);
        goal=FMath::Lerp(goal,Pos[chest]+F.Spine.RotateVector(V(-17.,15.,44.)),(fetch<.75?FMath::Clamp(fetch*3.,0.,1.):FMath::Clamp((1.-fetch)*4.,0.,1.))*(1.-busy));
        pole=FMath::Lerp(pole,V(-.5,.9,-.35),F.Arms);
        shaft=FMath::Lerp(FMath::Lerp(V(.95,.10,.20),V(.92,.06,.42),F.Walk),V(.98,.08,-.06),F.Sneak);
        shaft=FMath::Lerp(shaft,V(.03,.04,1.),still);
        shaft=FMath::Lerp(shaft,F.Aim+up*(.05*(1.-F.Draw)),F.Arms).GetSafeNormal(1.e-6,X);
        handled=FMath::Max(still,FMath::Max(F.Arms,F.Spent>0.?1.:0.));holding=fist=carried;
    }
    else
    {
        const V point=shoulder+F.Aim*54.+up*3.-Y*3.,home=shoulder+V(6.,-24.,-38.);
        goal=FMath::Lerp(goal,FMath::Lerp(point,home,F.Throw),F.Arms);
        pole=FMath::Lerp(pole,V(-.2,-.75,-.6),F.Arms);
        handled=F.Arms;
    }
}
if(blades)
{
    const V guard=i?shoulder+F.Spine.RotateVector(V(-15.-20.*F.Draw,27.,9.+15.*F.Draw)):shoulder+F.Spine.RotateVector(V(31.-22.*F.Draw,-17.-12.*F.Draw,-13.+16.*F.Draw));
    goal=FMath::Lerp(goal,guard,F.Arms);
    // One arc for each cut: out and high, through in front, low on the other side.
    const bool mine=F.SlashKind==2 || (F.SlashKind==0)==(i==1);
    const double u=FMath::SmoothStep(.20,.62,F.SlashAt);
    const V from(-16.,s*42.,F.SlashKind==2?46.:30.),over(74.,s*17.,6.),to(27.,-s*30.,-36.);
    const V arc=shoulder+FMath::Lerp(FMath::Lerp(from,over,u),FMath::Lerp(over,to,u),u);
    goal=FMath::Lerp(goal,mine?arc:shoulder+V(-12.,s*30.,-24.),F.Slash);
    goal=FMath::Lerp(goal,shoulder+V(-8.,s*36.,40.),F.Leap*(1.-F.Slash));
    pole=FMath::Lerp(pole,V(-.55,s*.9,-.25),armed);
    handled=armed;
    const double hooks=F.Climb*(1.-FMath::Clamp(F.PullUp*3.,0.,1.)),out=FMath::Max(1.-busy,hooks);
    // Relaxed the hooks hang forward along the leg, armed they stand up from the fist.
    const V rest=V(.80,s*.12,.10+.25*F.Run);
    shaft=FMath::Lerp(rest,V(.42,s*.10,.92),armed).GetSafeNormal(1.e-6,X);
    if(F.Slash>.01 && mine)shaft=FMath::Lerp(shaft,V(FMath::Lerp(-.2,.9,u),-s*FMath::Lerp(-.3,.8,u),FMath::Lerp(.95,-.1,u)),F.Slash).GetSafeNormal(1.e-6,X);
    // Climbing: fists close to the rock, the hooks bite into it above them.
    goal-=X*(9.*hooks);
    shaft=FMath::Lerp(shaft,V(.62,s*.06,.78),hooks).GetSafeNormal(1.e-6,X);
    holding=fist=out;
}
