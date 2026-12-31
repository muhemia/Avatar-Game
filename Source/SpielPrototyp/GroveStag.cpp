#include "GroveGameMode.h"
#include "Atelier.h"
#include "Engine/World.h"
void AGroveGameMode::DrawStag()
{
    using namespace GroveArt;
    const double gait=FMath::Clamp(RunSpeed/1550.,0.,1.);
    const double tilt=FMath::SmoothStep(0.,.77,Down);
    const double rise=(6.+9.*sin(Step))*gait+1.5*sin(3*Time)+8*Stagger;
    const double graze=Alive()?Browse*(.86+.14*sin(Time*2.3)):Alert>0.?0.:FMath::Max(0.,sin(Time*1.1));
    // Below a trot the living Velis walks in four beats, the hooves cover exactly the ground the body does.
    const double walk=Alive()?1.-FMath::SmoothStep(300.,800.,RunSpeed):0.,pace=FMath::Clamp(RunSpeed*.2,0.,30.);
    const FQuat back=FRotator(gait*9*cos(Step),0,1.3*sin(Time*3)).Quaternion();
    const V centre(0,0,100+rise);
    ChestCentre=centre+back.RotateVector(V(51,0,5));
    HeadCentre=V(87+12*gait+15*graze,8*sin(Time*1.54),161-15*gait+rise+5*sin(Time*3)-56*graze-13*Stagger);
    if(Alive())HeadCentre+=V(-14.*(1.-cos(FMath::DegreesToRadians(HeadTurn))),24.*sin(FMath::DegreesToRadians(HeadTurn)),7.*(1.-Browse)*(1.-gait));
    for(int f=0;f<2;f++) for(int s=0;s<2;s++)
    {
        const V hip(f?52:-52,s?16:-16,96);
        const double phase=Step+(s?.62:0.)+(f?2.36:0.);
        const double fold=FMath::Max(0.,cos(phase));
        const double reach=sin(phase);
        V socket=centre+back.RotateVector(hip-Up*100);
        V hoof=hip-Up*90+East*(64*gait*reach)+Up*(gait*(41*fold+10*FMath::Max(0.,sin(Step))));
        const int leg=2*f+s;
        if(walk>0.)
        {
            const double beat=Step+(s?UE_PI:0.)+(f?UE_PI*.5:0.);
            hoof=Mix(hoof,hip-Up*90+East*(pace*sin(beat))+Up*(10.*FMath::Min(1.,pace/14.)*FMath::Max(0.,cos(beat))),walk);
        }
        if(Deer.Sore==leg)hoof.Z+=Injury*23;
        V knee=Mix(socket,hoof,.48)+East*((f?-13.:14.)+(f?-1.:1.)*gait*22*fold);
        Deer.Feet[leg]=hoof; Deer.Knees[leg]=knee; Deer.Hips[leg]=socket;
    }
    ShowBody(0,Stag,FTransform(FRotator(-Stagger*13+SlopePitch,Heading,tilt*80.+SlopeRoll),Prey+Up*16.*tilt));
    if(Profile(0).Body)return;
    static const Sculpture deer(TEXT("Velis"));
    Rig pose(deer);
    Mesh m;
    pose.Set(0,centre,back);
    pose.Set(1,HeadCentre,FRotator(-19*graze+gait*6*cos(Step),sin(Time*1.81)*9,3*sin(Time)).Quaternion());
    pose.Set(2,centre-back.RotateVector(East*55),FRotator(-gait*19+5*cos(4*Time),9*sin(4*Time),8*sin(Time)).Quaternion());
    for(int leg=0;leg<4;++leg)
    {
        const int j=3+2*leg;
        const V socket=Deer.Hips[leg],knee=Deer.Knees[leg],hoof=Deer.Feet[leg];
        pose.Link(j,socket,knee);pose.Link(j+1,knee,hoof);
        // Match the projected stride by scaling along the local leg axis.
        pose.Bones[j+1].SetScale3D(V(1,1,(knee-hoof).Size()/48.));
        pose.Bones[j+1].SetTranslation(knee-pose.Bones[j+1].TransformVector(pose.Shape.Bind[j+1]));
    }
    pose.Draw(m);
    m.Commit(Stag,false,true);
}

void AGroveGameMode::DrawKite(double dt)
{
    using namespace GroveArt;
    // A perched bird needs time to unfold before a startled takeoff.
    BirdReaction=Perched && Bird.Alarm>0?BirdReaction+dt:0.;
    if(Alive() && Perched && Bird.Mind.Mood==EMood::Search && Bird.Mind.Age<=dt)
    {
        // Uneasy: it warns once and leaves soon, even if nothing more happens.
        CallWild(2);PerchTime=FMath::Min(PerchTime,4.5);
    }
    const bool alarm=Bird.Alarm>0 && Bird.Health>0 && (!Perched || BirdReaction>=.20 || Bird.Boost>0);
    LiftOff=FMath::FInterpTo(LiftOff,alarm?1.:0.,dt,alarm?3.:.72);
    const double orbit=Time*1.52;
    const V old=FlightPos;
    if(Alive())
    {
        // Once calm again, the bird heads for the nearest branch away from the hunter.
        if(BirdFled && !alarm && Bird.Health>0 && !Perched)
        {
            double best=1.e9;
            for(int i=0;i<Airways.Num();++i)
            {
                const double d=V::Dist(old,Airways[i].Destination)+(V::Dist2D(Bird.Last,Airways[i].Destination)<2600.?9000.:0.);
                if(Airways[i].Rest>0. && d<best){best=d;FlightLeg=(i+Airways.Num()-2)%Airways.Num();}
            }
            LegTime=0.;
        }
        BirdFled=alarm;
    }
    const auto& leg=Airways[FlightLeg];
    auto advance=[&]{
        FlightLeg=(FlightLeg+1)%Airways.Num();
        LegTime=PerchTime=0.;Perched=false;
    };
    if(alarm || Bird.Health<=0)
    {
        if(Perched)advance();
        LegTime=0.;
    }
    else if(Perched)
    {
        if((PerchTime-=dt)<=0.)advance();
    }
    else if(leg.Rest>0. && V::Distance(old,leg.Destination)<3.)
    {
        Perched=true;PerchTime=leg.Rest;
        // The call after landing tells a listening hunter that the bird is resting nearby.
        if(Alive() && V::Dist(LastRunner,old)<6500.)CallWild(2);
    }
    else if((leg.Rest<=0 && V::Distance(old,leg.Destination)<90.) || (LegTime+=dt)>(Alive()?16.:7.))advance();
    const auto& current=Airways[FlightLeg];
    const V away=(old-Bird.Last).GetSafeNormal2D();
    V goal=current.Destination;
    if(alarm)
    {
        const double altitude=GroundZ(old)+(Habitat?Habitat->FlightHeight:920.)-old.Z;
        const V radius=Habitat?old-Habitat->GetActorLocation():old;
        V round=Up.Cross(radius).GetSafeNormal2D();if(round.Dot(away)<0.)round*=-1.;
        const V escape=Habitat && Habitat->FlightRing>0.?(round+radius.GetSafeNormal2D()*FMath::Clamp((Habitat->FlightRing-radius.Size2D())/1500.,-1.,1.)).GetSafeNormal2D():radius.Size2D()>(Alive()?7000.:Habitat?Habitat->Radius:9600.)?Up.Cross(radius).GetSafeNormal2D()*.8-radius.GetSafeNormal2D()*.5:away;
        goal=old+escape*650+Up*altitude;
    }
    if(Bird.Health<=0)goal=old-Up*500;
    const bool landing=!alarm && current.Rest>0.;
    // The perch trees of the forest reach further out than the single branches of the old course.
    const double limb=Alive()?800.:180.;
    const bool nearBranch=Airways.ContainsByPredicate([old,limb](const FFlightStop& stop){return stop.Rest>0 && V::Distance(old,stop.Destination)<limb;});
    const double rate=Bird.Pace(Bird.Top*(1.-.52*Bird.Limp)*(.55+.45*Bird.Energy)*(.55+.45*Bird.Health));
    const double speed=Bird.Health<=0?1080.:alarm?rate:FMath::Min(rate,landing?224.:755.);
    if(Alive() && !Perched && !landing && Bird.Health>0)
    {
        if(V::Dist(old,FlightMark)>260.){FlightMark=old;FlightStuck=0.;}
        else if((FlightStuck+=dt)>1.5)
        {
            double best=-1.e9;
            for(double lift:{0.,.5,-.35})for(int i=0;i<12;++i)
            {
                const V dir=(away.RotateAngleAxis(30.*i,Up)+Up*lift).GetSafeNormal();
                if(dir.IsNearlyZero())continue;
                FHitResult wood;
                const bool shut=GetWorld()->SweepSingleByChannel(wood,old,old+dir*1500.,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(60.f),FCollisionQueryParams::DefaultQueryParam);
                const double open=(shut?wood.Distance:1500.)+300.*dir.Dot(away)-150.*FMath::Abs(lift);
                if(open>best){best=open;FlightDetour=dir;}
            }
            FlightMark=old;FlightStuck=0.;FlightDetourTime=1.6;
        }
        if(FlightDetourTime>0.){FlightDetourTime-=dt;goal=old+FlightDetour*650.;}
    }
    else {FlightStuck=FlightDetourTime=0.;FlightMark=old;}
    const float girth=FlightDetourTime>0.?60.f:105.f;
    V p=old;
    for(double angle:{0.,55.,-55.,110.,-110.,180.})
    {
        if(Perched)break;
        V dir=(goal-old).GetSafeNormal().RotateAngleAxis(angle,Up);
        if(angle!=0 && Bird.Health>0)
        {
            // Search beneath an overhang as well as over low branches.
            dir=dir.GetSafeNormal2D();
            if(dir.IsNearlyZero())dir=Dir(FMath::DegreesToRadians(angle));
            dir.Z=angle==180.?-.42:FMath::Abs(angle)>90.?-.08:0.;
        }
        if(Bird.Boost<=0)dir.Z*=1.-.84*Bird.Limp;
        const V step=dir.GetClampedToMaxSize(1.)*FMath::Min((goal-old).Size(),dt*speed);
        V next=old+step;
        if(Bird.Health>0 && !(Alive() && landing) && next.Z<GroundZ(next)+195)next.Z=old.Z+dt*320;
        FHitResult block;
        if(!GetWorld()->SweepSingleByChannel(block,old,next,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeSphere(Bird.Health>0 && !nearBranch && !landing?girth:18.f),FCollisionQueryParams::DefaultQueryParam))
        {p=next;break;}
        ++FlightBlocks;
        if(Bird.Health<=0)break;
    }
    if(Alive() && !Perched && Bird.Health>0 && p.Equals(old,.01))
    {
        // Wedged between trunk and branch: push out of the wood, otherwise slip upwards.
        FHitResult wood;
        const FCollisionQueryParams query(SCENE_QUERY_STAT(BirdFree),false);
        const bool inside=GetWorld()->SweepSingleByChannel(wood,old,old+Up*(dt*420.),FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(105.f),query) && wood.bStartPenetrating;
        const V out=inside?(wood.Normal+Up*.35).GetSafeNormal()*(dt*520.):Up*(dt*420.);
        if(!GetWorld()->LineTraceTestByChannel(old,old+out*4.,ECC_Visibility,query))p=old+out;
    }
    if(Alive() && Bird.Health<=0 && p.Equals(old,.01) && BirdRoll!=0.)
    {
        const FCollisionQueryParams plain(NAME_None,false);
        // Landed further down: never roll on into the ground, look again whether this is another branch.
        if(BirdRoll>0. && old.Z<BirdRollTop-120.)BirdRoll=-1.;
        if(BirdRoll<0.)
        {
            // Only from something with air underneath, and over the nearest edge.
            BirdRoll=0.;bool air=false;
            for(double deep:{120.,250.,400.})
            {
                FHitResult under;
                air|=GetWorld()->LineTraceSingleByObjectType(under,old-Up*deep,old-Up*4000.,FCollisionObjectQueryParams(ECC_WorldStatic),plain) && !under.bStartPenetrating && under.Distance>150.;
            }
            if(air)
            {
                double best=1.e9;
                for(int i=0;i<12;++i)
                {
                    const V dir=V(1,0,0).RotateAngleAxis(30.*i,Up);
                    for(double d=60.;d<=720. && d<best;d+=60.)if(old.Z-GroundZ(old+dir*d)>260.){best=d;BirdRollWay=dir;}
                }
                if(best<1.e8){BirdRoll=3.;BirdRollTop=old.Z;p=old+Up*8.;}
                UE_LOG(LogTemp,Display,TEXT("VOGEL liegt oben bei %s, Kante %.0f"),*old.ToCompactString(),best);
            }
        }
        else
        {
            BirdRoll=FMath::Max(0.,BirdRoll-dt);
            // Twigs in the way give, otherwise it would hang in a fork.
            p=old+BirdRollWay*(dt*320.);
        }
    }
    FlightPos=p;
    Fold=FMath::FInterpConstantTo(Fold,Perched?1.:0.,dt,4.);
    const V flight=p-old;
    const double effort=FMath::Max(alarm?1.-LiftOff:0.,FMath::SmoothStep(-.2,.65,cos(Time*1.85)));
    WingPhase+=dt*(Alive()?(7.6+5.*LiftOff+3.*FMath::Clamp((p.Z-old.Z)/FMath::Max(dt,.001)/400.,0.,1.)):(12.+6.*LiftOff));
    WingEffort=effort;
    const double flap=Bird.Health>0?effort*sin(WingPhase):0.;
    const C ink=Dye(0x182338),blue=Dye(0x226575),jade=Dye(0x4bdaca,.46);
    const C gold=Dye(0xffbf55,.62),ivory=Dye(0xffedc4);
    Mesh m;
    m.Tube({{V(-42,0,2),3,4,ink},{V(-12,0,0),14,14,blue},
        {V(12,0,0),16,17,blue},{V(29,0,6),10,10,ivory}},12);
    m.Oval(V(23,0,9),V(16,12,13),ink);
    m.Oval(V(14,0,-6),V(15,13,10),ivory);
    m.Rod(V(32,0,8),V(49,0,4),7,1,gold);
    for(double s:{-1.,1.})
    {
        m.Oval(V(31,s*9,12),V(3,3,3),gold);
        m.Rod(V(22,s*8,18),V(-7,s*16,24),4,.4,jade);
        if(Fold>.01)
        {
            V foot(2,s*8,-15-12*Fold);
            m.Rod(V(2,s*9,-8),foot,3,2,gold);
            m.Rod(foot,foot+V(10,s*3,0),2,.5,gold);
        }
        const V root(9,s*9,6),wrist=Mix(V(16,s*67,16+flap*34),V(4,s*18,6),Fold);
        const double bend=effort*sin(WingPhase-.83);
        const V tip=Mix(wrist+V(-27,s*(63.-12.*bend*bend),-4.+38.*bend),V(-45,s*13,1),Fold);
        m.Rod(root,wrist,11,7,blue);
        m.Rod(wrist,tip,7,1,jade);
        for(int i=0;i<16;++i)
        {
            const double u=i/16.;
            const V base=u<.5?Mix(root,wrist,u*2.):Mix(wrist,tip,2.*u-1.);
            const V end=base+Mix(V(-45.+17.*u,s*(5.+17.*u),-8.-12.*flap),V(-27,s*2,-6),Fold);
            m.Tube({{base,7,5,blue},{Mix(base,end,.58),9,3,i%2?blue:ink},
                {Mix(base,end,.86),6,2,i%4?jade:gold},{end,.6,.4,ink}},6);
        }
        for(int i=0;i<3;++i)
            m.Rod(V(-25,s*6,1),V(-68-i*15,s*(8+i*9),4+6*sin(orbit)),7,1,i==2?jade:ink);
    }
    if(!Beast(2))m.Commit(Kite,false,true);
    const double wanted=flight.Size2D()>.02?flight.Rotation().Yaw:FlightYaw;
    const double turn=FRotator::NormalizeAxis(wanted-FlightYaw);
    FlightYaw=FMath::FixedTurn(FlightYaw,wanted,dt*230.);
    FRotator facing(FMath::Clamp(flight.Rotation().Pitch,-28.,25.)*(1.-Fold),FlightYaw,0.);
    facing.Roll=Bird.Health<=0?85.:(1.-Fold)*(FMath::Clamp(turn*.5,-25.,25.)+Bird.Limp*36*sin(orbit*4));
    ShowBody(2,Kite,FTransform(facing,p));
    Facing=facing;
    PoseVogel(dt);
}
