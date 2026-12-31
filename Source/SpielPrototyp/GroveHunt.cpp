#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "GroveReise.h"
#include "GroveTier.h"
#include "GroveBiom.h"
#include "GroveWuestentiere.h"
#include "GameFramework/PawnMovementComponent.h"
#include "Sound/SoundWave.h"
#include "Kismet/GameplayStatics.h"
#include "Atelier.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "InputCoreTypes.h"

using namespace GroveArt;
FVector AGroveGameMode::ChestPosition() const
{
    return Bodies[0].TransformPosition(ChestCentre);
}

void AGroveGameMode::ResetHunt(bool MovingStart)
{
    WindTime=0.;
    if(Training)
    {
        Leaves.Reset(); NextBurst=0.;
        return;
    }
    WingPhase=LiftOff=StartleDelay=Time=Step=Wound=Injury=Stagger=TrackTime=RunSpeed=Alert=Down=NoticeTime=0.;
    Deer={1100,550,18,7500./3.6}; Hog={1550,700,4,1620}; Bird={1250,850,3,1550};
    auto apply=[&](FWildState& state,int i){
        const auto& p=Profile(i);
        state.Sight=p.Sight;state.Hearing=p.Hearing;state.Memory=p.Memory;state.Top=p.Speed;
    };
    apply(Deer,0);apply(Hog,1);apply(Bird,2);
    Pig=Den=Habitat?Habitat->GetActorLocation()+Habitat->DenOffset:V(-5800,2200,0);
    Pig.Z=Den.Z=GroundZ(Pig);
    Bulk={};Wing={};HogStep=HogSpeed=HogPitch=HogRoll=HogStride=0;RootTime=3.;Ground=0;Dazed=BirdFled=false;BirdHead=V(24,0,9);
    Passes=0;Side=1;
    Browse=HeadTurn=Stroll=HogPace=Orbit=Above=0.;Rested=6.;Way=1;Counted=DazeHits=0;Provoked=Winded=Committed=false;Refuge=Pig;
    Lift=LungePace=0.;if(Katze)Katze->Neu();
    Clock=Gallop=0; Yaw=-100; Charge=ECharge::Guard;
    ShotNoise=Shortcut=false;QuarryTip=-100.;
    Blood=Stamina=1.;
    Hits=Shots=0;
    Claimed=Tired=false;
    const auto& Route=Escape;
    Waypoint=1; Heading=83.; Prey=Route[0];
    if(MovingStart)
    {
        Waypoint=Habitat?1:3; Heading=Habitat?(Route[1]-Route[0]).Rotation().Yaw:-5.; Prey=Route[Habitat?0:2]; Alert=36.; RunSpeed=1860.;
    }
    Prey.Z=GroundZ(Prey);SlopePitch=SlopeRoll=0.;
    FlightPos=Habitat?Habitat->GetActorLocation()+Habitat->FlightStart:V(-7970,-200,560); FlightLeg=0; PerchTime=LegTime=Fold=0; FlightYaw=145; Perched=false; BirdReaction=0; FlightStuck=FlightDetourTime=0; BirdRoll=-1;
    for(auto& hunt:Hunts)hunt={};
    Quarry=0; TrophyUntil=0; LastRunner=V::ZeroVector;
    if(MovingStart)Hunts[0].Start=0;
    Prints.Reset(); Arrows.Reset(); Leaves.Reset(); NextBurst=0.;
    DrawStag();
    PoseVelis(0.);
}

void AGroveGameMode::UpdateHunt(AGroveRunner* runner,double dt)
{
    using namespace GroveArt;
    const V here=runner->GetActorLocation();
    const double distance=V::Distance(here,Prey);
    Deer.Health=Blood;
    for(auto* animal:{&Deer,&Hog,&Bird})
    {
        if(animal->Health<=0)continue;
        animal->Boost=FMath::Max(0.,animal->Boost-dt);
        animal->Health=FMath::Max(0.,animal->Health-dt*animal->Bleed*(animal->Boost>0?.36:1.));
        animal->Bleed=FMath::Max(0.,animal->Bleed-dt*(animal->Boost>0?.0006:animal->Alarm>0?.004:.012));
        animal->Trail-=dt;
        if(animal->Bleed>0 && animal->Trail<=0)
        {
            V spot=animal==&Deer?Prey:animal==&Bird?FlightPos:Pig;
            const double flow=FMath::Min(1.,animal->Bleed*32.)*(animal->Alarm>0?1.:.45);
            int index=animal==&Deer?0:animal==&Hog?1:2;
            // Feathers of the forest bird stay longer, its trail runs over treetops and water.
            Prints.Add({spot,Time,true,5.+flow*24+(index==2 && Alive()?12.:0.),index,(spot-Hunts[index].Foot).GetSafeNormal2D()});
            animal->Trail=.62-.54*flow;
        }
    }
    Blood=Deer.Health;
    if(!Alive())Deer.Sense(GetWorld(),runner,Prey+Up*145,dt,false,Heading,-.78);
    Wildlife(runner,dt);
    DrawKite(dt);
    ShotNoise=false;
    Stagger=FMath::Max(0.,Stagger-dt*2.7);
    NoticeTime-=dt;
    if(Blood>0.)
    {
        Alert=FMath::Max(0.,Alert-dt);
        if(Alive())StartleDelay=0.;
        if(StartleDelay>0.)
        {
            StartleDelay-=dt;
            if(StartleDelay<=0.) Alert=FMath::Max(Alert,18.);
        }
        Alert=FMath::Max(Alert,Deer.Alarm);

        if(Deer.Boost>0){Alert=FMath::Max(Alert,6.);Stamina=1.;}
        if(Stamina<.06) Tired=true;
        if(Stamina>.47) Tired=false;
        const bool flee=Alert>0.;
        // The living Velis slows down to a walk before it stops, everything else at rest is in GroveVerhalten.
        const bool idle=Alive() && !flee && RunSpeed<240.;
        if(Alive() && !idle){Browse*=FMath::Exp(-9.*dt);HeadTurn*=FMath::Exp(-7.*dt);}
        const auto& Route=Escape;
        Gallop=flee?Gallop+dt:0.;
        const double speed=flee?Deer.Pace((Tired?1180.:FMath::Min(Deer.Top,1450.+Gallop*165.))*(1.-Injury*.51)*(.62+.38*Blood)):0.;
        Stamina=Deer.Boost>0?1.:FMath::Clamp(Stamina+dt*(flee && !Tired?-.052*Profile(0).FatigueRate-Deer.Fatigue:.15),0.,1.);
        if(idle)IdleVelis(runner,dt);
        else RunSpeed=FMath::FInterpConstantTo(RunSpeed,speed,dt,Alive() && !flee?1100.:3700.);
        for(double remaining=dt;!idle && RunSpeed>1. && remaining>0.;remaining-=1./60.)
        {
            const double sub=FMath::Min(remaining,1./60.);
            if(!Habitat && Waypoint==3 && Prey.X< -6800 && !Shortcut && Deer.Alarm>0 && Deer.Last.Y>Prey.Y) Shortcut=true;
            const V goal=Shortcut?V(-6670,180,0):Route[Waypoint];
            V dir=(goal-Prey).GetSafeNormal2D();
            if(Deer.Alarm>Deer.Memory-2. && V::Dist2D(goal,Prey)>220.)
            {
                const V risk=Deer.Predict()-Prey;
                const V side=dir.Cross(Up);
                const double cross=risk.Dot(side);
                const double danger=FMath::Clamp(1.-risk.Size2D()/1900.,0.,1.);
                if(risk.Dot(dir)>-400. && FMath::Abs(cross)<850.)
                    dir=(dir+side*((cross>0?-1.:1.)*danger*1.65)).GetSafeNormal2D();
            }
            // On the mountain its way leads over the flank. Speed is measured along the slope.
            const double grade=Habitat && Habitat->FlightRing>0.?FMath::Clamp((GroundZ(Prey+dir*110.)-Prey.Z)/110.,-2.,2.):0.;
            V next=Prey+dir*RunSpeed*sub/FMath::Sqrt(1.+grade*grade);
            // Keep to the bank around tree buttresses. Slide along a blocking
            // trunk instead of walking through its collision volume.
            FHitResult hit;
            if(GetWorld()->SweepSingleByChannel(hit,Prey+Up*98,next+Up*98,FQuat::Identity,
                ECC_Visibility,FCollisionShape::MakeSphere(39.f),
                FCollisionQueryParams(SCENE_QUERY_STAT(Wildlife),false,runner)))
            {
                V tangent=hit.Normal.Cross(Up).GetSafeNormal();
                if(tangent.Dot(dir)<0.) tangent*=-1.;
                next=Prey+(tangent+hit.Normal*.3).GetSafeNormal2D()*RunSpeed*sub;
            }
            Prey=next;
            Heading=FMath::FixedTurn(Heading,dir.Rotation().Yaw,sub*380.);
            if(Shortcut && V::Dist2D(Prey,goal)<110.)Shortcut=false;
            else if(!Shortcut && V::Dist2D(Prey,goal)<123.) {
                if(Alive())Waypoint=(Waypoint+Way+Route.Num())%Route.Num();
                else if(++Waypoint==Route.Num()) Waypoint=Habitat?0:Route.Num()-128;
            }
            Prey.Z=GroundZ(Prey);
            TrackTime-=sub;
            if(TrackTime<=0.)
            {
                Prints.Add({Prey,Time,false,Rules.TrailSeconds,0,dir});
                TrackTime=.225;
            }
        }
        Prey.Z=GroundZ(Prey);
        const double stroll=Alive()?1.-FMath::SmoothStep(300.,800.,RunSpeed):0.;
        // Walking: half a cycle covers twice the reach of the hoof (see DrawStag).
        Step+=dt*FMath::Lerp(4.+RunSpeed*.0078,RunSpeed<2.?0.:UE_PI*RunSpeed/(2.*FMath::Clamp(RunSpeed*.2,.4,30.)*Profile(0).Scale),stroll);
    }
    else
    {
        Down+=dt;
        RunSpeed=FMath::Max(0.,RunSpeed-dt*2600.);
        if(!Claimed && distance<320. && GetWorld()->GetFirstPlayerController()->WasInputKeyJustPressed(EKeys::E))
        { Claimed=true; TrophyUntil=Time+2.6; runner->KneelTime=1.7; }
    }
    LeanVelis(dt);
    DrawStag();
    PoseVelis(dt);
    for(auto* animal:{&Hog,&Bird})
    {
        if(animal->Health>0 || animal->Taken || V::Distance(here,animal==&Hog?Pig:FlightPos)>290)continue;
        NoticeTime=.3;Notice=TEXT("E   Tier bergen");
        if(GetWorld()->GetFirstPlayerController()->WasInputKeyJustPressed(EKeys::E))
        {
            animal->Taken=true; NoticeTime=2.; runner->KneelTime=1.3;
            Notice=animal==&Bird?TEXT("Flugtier geborgen"):FString(Biom::Of(GetWorld()).Tier[1].Name)+TEXT(" geborgen");
        }
    }

    for(const auto& other:Herd)
    {
        if(!other.IsValid() || other->Health>0. || other->Taken || V::Distance(here,other->GetActorLocation())>290.)continue;
        NoticeTime=.3;Notice=FString::Printf(TEXT("E   %s bergen"),*other->Anzeige());
        if(GetWorld()->GetFirstPlayerController()->WasInputKeyJustPressed(EKeys::E))
        {
            other->Taken=true;NoticeTime=2.;runner->KneelTime=1.3;Notice=other->Anzeige()+TEXT(" geborgen");
            if(Reise)Reise->Count(other->Buch());
        }
        break;
    }

    StepArrows(runner,dt);
    // During title and lessons nothing is being hunted yet.
    if(Reise && !Reise->Hunting())LastRunner=here;
    else Follow(runner,dt);
    Prints.RemoveAll([this](const Track& trail){return Time-trail.Born>trail.Duration;});
    DrawHunt(runner);
}

void AGroveGameMode::LeanVelis(double dt)
{
    if(!Habitat)return;
    const FQuat course=FRotator(0,Heading,0).Quaternion();
    auto floor=[&](double x,double y){const V p=Prey+course.RotateVector(V(x,y,0));return GroundZ(p);};
    const double rise=floor(82,0)-floor(-68,0),bank=floor(0,-32)-floor(0,32);
    const double k=1.-FMath::Exp(-9.*dt);
    SlopePitch+=(FMath::Clamp(FMath::RadiansToDegrees(atan2(rise,150.)),Habitat->FlightRing>0.?-54.:-24.,Habitat->FlightRing>0.?54.:24.)-SlopePitch)*k;
    SlopeRoll+=(FMath::Clamp(FMath::RadiansToDegrees(atan2(bank,64.))*.6,-13.,13.)-SlopeRoll)*k;
}

bool AGroveGameMode::Recoverable(FVector at) const
{
    return (!Claimed && Blood<=0 && FVector::Distance(at,Prey)<320) ||
        (!Hog.Taken && Hog.Health<=0 && FVector::Distance(at,Pig)<290) ||
        (!Bird.Taken && Bird.Health<=0 && FVector::Distance(at,FlightPos)<290);
}

void AGroveGameMode::Follow(AGroveRunner* runner,double dt)
{
    using namespace GroveArt;
    auto* pc=GetWorld()->GetFirstPlayerController();
    if(pc->WasInputKeyJustPressed(EKeys::J)){Quarry=(Quarry+1)%3;QuarryTip=Time;TrophyUntil=Hunts[Quarry].Done?Time+6:0;}
    if(pc->WasInputKeyJustPressed(EKeys::O))Locator=!Locator;
    V eye; FRotator view; pc->GetPlayerViewPoint(eye,view);
    const V at=runner->GetActorLocation();
    const double step=LastRunner.IsZero()?0.:V::Dist2D(at,LastRunner);
    LastRunner=at;
    for(int i=0;i<3;i++)
    {
        auto& h=Hunts[i];
        const V p=AimPoint(i),delta=p-eye;
        const bool taken=i==0?Claimed:i==1?Hog.Taken:Bird.Taken;
        const bool alarm=i==0?Alert>0:i==1?Hog.Alarm>0:Bird.Alarm>0;
        if(h.Lost && taken)h={};
        if(h.Done)continue;
        h.Visible=delta.Size()<7500 && view.Vector().Dot(delta.GetSafeNormal())>.79 &&
            !GetWorld()->LineTraceTestByChannel(eye,p,ECC_Visibility,FCollisionQueryParams(NAME_None,false,runner));
        if(h.Visible){h.Last=p;h.Seen=h.Clue=Time;}
        if(h.Foot.IsZero())h.Foot=p;
        if(V::Dist2D(p,h.Foot)>235)
        {
            if(i==1)Prints.Add({Pig,Time,false,16.,i,(p-h.Foot).GetSafeNormal2D()});
            h.Foot=p;
        }
        if(!h.Visible && i==Quarry)
        for(int j=Prints.Num()-1;j>=0;--j)
        {
            auto& t=Prints[j];
            if(t.Species!=i || t.Born<=h.Clue || Time-t.Born>t.Duration)continue;
            if(V::Dist2D(at,t.Point)<440 && FMath::Abs(at.Z-FloorOf(t))<300)
            {h.Clue=t.Born;h.Last=t.Point+t.Direction*230;break;}
        }
        if(h.Start<0 && (taken || h.Struck || (i==Quarry && alarm && Time-h.Seen<4)))h.Start=Time;
        if(h.Start<0)continue;
        h.Duration=Time-h.Start;
        if(step<350)h.Path+=step*.01;
        h.Peak=FMath::Max(h.Peak,runner->GetVelocity().Size2D()*.036);
        if(taken || (!Fallen(i) && Time-FMath::Max(h.Start,h.Clue)>32 && V::Distance(at,p)>2000))
        {
            h.Done=true;h.Lost=!taken;
            if(taken || i==Quarry){Quarry=i;TrophyUntil=Time+6;}
        }
    }
}
