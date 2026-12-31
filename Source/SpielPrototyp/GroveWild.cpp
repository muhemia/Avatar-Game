#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "Atelier.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "GroveKlang.h"
#include "Kismet/GameplayStatics.h"
using namespace GroveArt;

void AGroveGameMode::CallWild(int kind,bool hurt){Klang->Call(kind,hurt);}

void FWildState::Sense(UWorld* world,AGroveRunner* player,V eye,double dt,bool noise,double facing,double cone)
{
    Alarm=FMath::Max(0.,Alarm-dt);
    V at=player->GetActorLocation();
    double d=V::Distance(at,eye);
    const double speed=player->GetVelocity().Size2D();
    const bool running=speed>90 && d<Hearing+.72*speed*(Alarm>0?2.3:1.);
    NoiseLoad=FMath::Clamp(NoiseLoad+dt*(running?4.:-2.),0.,1.);
    const bool inView=FRotator(0,facing,0).Vector().Dot((at-eye).GetSafeNormal2D())>=cone;
    if((noise && d<3250) || (running && NoiseLoad>.43) || d<360 ||
       (inView && d<Sight*(Alarm>0?3.5:1.) && !world->LineTraceTestByChannel(eye,at,ECC_Visibility,
          FCollisionQueryParams(SCENE_QUERY_STAT(AnimalSight),false,player))))
    {
        Motion=player->GetVelocity().GetClampedToMaxSize2D(1800);
        Motion.Z=0; Last=at; Alarm=Memory;
    }
}

void AGroveGameMode::Wildlife(AGroveRunner* player,double dt)
{
    const bool alive=Alive();
    if(alive)Perceive(player,dt);
    else
    {
        Bird.Sense(GetWorld(),player,FlightPos,dt,ShotNoise);
        Hog.Sense(GetWorld(),player,Pig+Up*152,dt,ShotNoise,Yaw,-.28);
    }
    if(Bird.Boost>0)Bird.Alarm=FMath::Max(.4,Bird.Alarm);
    if(Hog.Boost>0)Hog.Alarm=FMath::Max(.4,Hog.Alarm);
    Bird.Energy=Bird.Boost>0?1.:FMath::Clamp(Bird.Energy+dt*(Bird.Alarm>0?-.12*Profile(2).FatigueRate-Bird.Fatigue:.19),0.,1.);
    const V at=player->GetActorLocation(),before=Pig;
    if(alive)
    {
        if(Hog.Health>0){if(Hetzer())JageRaubtier(player,dt);else FightKeiler(player,dt);}
        else {Charge=ECharge::Rest;Clock=1.;HogPace=0.;Dazed=false;}
    }
    else
    {
    Clock-=dt;
    auto enter=[&](ECharge c,double duration){Charge=c;Clock=duration;};
    const V aim=Hog.Predict()-Pig;
    const double gap=V::Dist2D(Hog.Last,Pig);
    const bool pursuing=Hog.Alarm>0 && V::Dist2D(Hog.Last,Den)<(Habitat?Habitat->Radius*.94:3650.) && Hog.Health>0;
    if(Hog.Boost>0)Hog.Energy=1.;
    if(Hog.Health<=0)enter(ECharge::Rest,1);
    else if(Charge==ECharge::Rest && Clock<=0)enter(ECharge::Guard,0);
    else if(Charge==ECharge::Guard || Charge==ECharge::Retreat)
    {
        if(pursuing && (Hog.Energy>.28 || gap<500))
        {
            if(gap<550){CallWild(1);enter(ECharge::Hook,.82);}
            else if(gap>980 || Passes%2 || Hog.Motion.Size2D()>350)
            {
                Side=aim.Cross(Hog.Motion).Z>0?1.:-1.;
                if(Passes%2)Side*=-1;
                enter(ECharge::Flank,1.1);
            }
            else {CallWild(1);enter(ECharge::Warn,.7);}
        }
        else if(Charge==ECharge::Guard && V::Dist2D(Pig,Den)>150.)enter(ECharge::Retreat,6);
    }
    else if(Charge==ECharge::Flank && (Clock<=0 || gap<710))
    {CallWild(1);enter(ECharge::Warn,.48);}
    else if(Charge==ECharge::Warn)
    {
        // Plant the forefeet before charging. A late sidestep must be viable.
        if(Clock>.21)Yaw=FMath::FixedTurn(Yaw,aim.Rotation().Yaw,dt*560);
        if(Clock<=0)
        {
            ++Passes;LockTime=gap>1100?.20:0.;
            enter(ECharge::Rush,1.45-(Hog.Boost>0?0:Hog.Fatigue*3));
            if(Hog.Boost<=0)Hog.Energy-=.39*Profile(1).FatigueRate+Hog.Fatigue;
        }
    }
    const bool hook=Charge==ECharge::Hook,flank=Charge==ECharge::Flank;
    const bool rush=Charge==ECharge::Rush;
    if(!rush && !hook)Hog.Energy=FMath::Min(1.,Hog.Energy+dt*.19);
    if(hook || flank || rush || Charge==ECharge::Retreat)
    {
        if(flank)Yaw=FMath::FixedTurn(Yaw,aim.Rotation().Yaw+Side*42,dt*290);
        if(hook)Yaw=FMath::FixedTurn(Yaw,(Hog.Last-Pig).Rotation().Yaw+(Clock<.4?Side*38:0.),dt*410);
        if(rush && (LockTime-=dt)>0 && gap>900)Yaw=FMath::FixedTurn(Yaw,aim.Rotation().Yaw,dt*95);
        if(Charge==ECharge::Retreat)Yaw=(Den-Pig).Rotation().Yaw;
        V dir=FRotator(0,Yaw,0).Vector();
        const double pace=Hog.Pace(Hog.Top*(1.-.6*Hog.Limp)*(.6+.4*Hog.Health));
        V next=Pig+dir*dt*pace*(rush?1.:hook?(Clock>.48?0.:.61):flank?.64:.32);
        next.Z=GroundZ(next);
        FHitResult wall;
        bool blocked=GetWorld()->SweepSingleByChannel(wall,Pig+Up*120,next+Up*120,FQuat::Identity,
           ECC_Visibility,FCollisionShape::MakeSphere(75.f),FCollisionQueryParams(SCENE_QUERY_STAT(Boar),false,player));
        if(blocked && !rush && !hook)
        {
            for(double angle:{Side*58.,-Side*58.,Side*105.,-Side*105.})
            {
                V around=Pig+(next-Pig).RotateAngleAxis(angle,Up);
                around.Z=GroundZ(around);
                if(!GetWorld()->SweepTestByChannel(Pig+Up*120,around+Up*120,FQuat::Identity,
                    ECC_Visibility,FCollisionShape::MakeSphere(75.f),FCollisionQueryParams(NAME_None,false,player)))
                {next=around;Yaw+=angle;blocked=false;break;}
            }
        }
        if(!blocked)Pig=next;
        else if(flank){Side*=-1;Yaw+=Side*65;}
        auto* capsule=player->GetCapsuleComponent();
        const double half=capsule->GetScaledCapsuleHalfHeight()-capsule->GetScaledCapsuleRadius();
        V a,b;
        FMath::SegmentDistToSegment(Pig+Up*104-dir*86,Pig+Up*104+dir*168,at-Up*half,at+Up*half,a,b);
        if((rush || (hook && Clock<.48)) && !blocked && V::Distance(a,b)<80+capsule->GetScaledCapsuleRadius() &&
           !GetWorld()->LineTraceTestByChannel(a,b,ECC_Visibility,FCollisionQueryParams(NAME_None,false,player)))
        {
            player->LaunchCharacter(dir*680+Up*260,true,true);
            Notice=TEXT("Gerammt   ·   seitlich ausweichen");NoticeTime=1.;
            enter(ECharge::Rest,1.05);
        }
        else if((blocked && !flank) || Clock<=0 || ((rush || hook || flank)?V::Dist2D(Pig,Den)>(Habitat?Habitat->Radius:3900.):V::Dist2D(Pig,Den)<95))
            {
                if(blocked && rush)Passes|=1; if(hook && Hog.Boost<=0)Hog.Energy-=.23; enter(ECharge::Rest,.72);
            }
    }
    }
    HogSpeed=dt>0?V::Dist2D(before,Pig)/dt:0.;
    if(alive)
    {
        // Steps follow the ground covered, so the paws do not slide.
        const double local=HogSpeed/Profile(1).Scale;
        HogStep+=dt*FMath::Min(18.,UE_PI*local/(2.*(21.+24.*FMath::Clamp(local/800.,0.,1.))));
        const FQuat course=FRotator(0,Yaw,0).Quaternion();
        auto floor=[&](double x,double y){const V p=Pig+course.RotateVector(V(x,y,0));return GroundZ(p);};
        const double k=1.-FMath::Exp(-8.*dt);
        HogPitch+=(FMath::Clamp(FMath::RadiansToDegrees(atan2(floor(94,0)-floor(-94,0),188.)),-22.,22.)-HogPitch)*k;
        HogRoll+=(FMath::Clamp(FMath::RadiansToDegrees(atan2(floor(0,-52)-floor(0,52),104.))*.7,-13.,13.)-HogRoll)*k;
    }
    const bool warn=Charge==ECharge::Warn;
    const bool rush=Charge==ECharge::Rush,flank=Charge==ECharge::Flank,hook=Charge==ECharge::Hook;
    const double stride=alive?FMath::Max(.5*FMath::Clamp(HogSpeed/160.,0.,1.),FMath::Clamp(HogSpeed/900.,0.,1.)):rush?1.:flank?.8:hook?.55:Charge==ECharge::Retreat?.5:0.;
    const double beat=alive?HogStep:Time*17;
    HogStride=stride;
    const double dip=warn?23.:rush?15.:Charge==ECharge::Rest?10.:0.;
    Mesh m;
    const C hide=Dye(0x543328),plate=Dye(0x283740),edge=Dye(0x69746a),bone=Dye(0xffdf99);
    m.Oval(V(0,0,81),V(103,55,62),hide);
    m.Oval(V(87,0,84-dip),V(55,43,47),hide);
    m.Oval(V(131,0,71-dip),V(22,31,20),Dye(0x261921));
    for(double side:{-1.,1.})
    {
        m.Oval(V(111,side*34,92-dip),V(6,5,5),Dye(0xff6419,warn?1.:.3));
        m.Rod(V(70,side*22,110-dip),V(49,side*52,142-dip),17,1,hide);
        V tusk(124,side*28,59-dip),tip=tusk+V(16,side*21,15);
        m.Rod(tusk,tip,10,7,bone);m.Rod(tip,tip+V(-6,side*6,33),7,.4,bone);
        for(int i=0;i<6;i++)
        {
            V root(60-i*24,side*25,130-i*i*1.35);
            m.Rod(root,root+V(-46,side*24, warn?18.:-9.),25,2,i%2?edge:plate);
        }
        for(double f:{-1.,1.})
        {
            const int leg=(side>0?2:0)+(f>0?1:0);
            V hip(f*59,side*32,71),toe(f*59+stride*30*sin(beat)*side*f,side*33,
              8+stride*19*FMath::Max(0.,side*f*cos(beat))+(leg==Hog.Sore?Hog.Limp*21:0.));
            Hog.Feet[leg]=toe; Hog.Hips[leg]=hip; Hog.Knees[leg]=Mix(hip,toe,.5);
            m.Rod(hip,toe,21,10,hide);m.Oval(toe,V(14,11,9),plate);
        }
    }
    for(int i=0;i<5;++i)
    {
        V base(60-i*26,0,131-i*i*1.6);
        m.Oval(base,V(31,49,17),i%2?edge:plate);
        m.Rod(base,base+V(-27,0,warn?52.:29.),13,.5,edge);
    }
    m.Oval(V(103,0,112-dip),V(37,39,14),plate);
    if(!Hetzer() && !Beast(1))m.Commit(Boar,false,true);
    ShowBody(1,Boar,FTransform(FRotator(alive?HogPitch:0.,Yaw,Hog.Health<=0?81.:alive?HogRoll:0.),Pig));
    if(Hetzer())PoseRaubtier(dt);else PoseKeiler(dt);
}
