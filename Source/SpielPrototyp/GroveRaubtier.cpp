// The fast hunter of the savanna in the place of the boar: it smells the Ashen, stalks, sprints, leaps and has to catch its breath.
// Same slot as the Panzerkeiler (Hog, Pig, Yaw, Charge), so hunt, journal, display and arrows need nothing new. Active with Habitat->Raubtier.
#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "GroveWuestentiere.h"
#include "Atelier.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

using namespace GroveArt;

namespace
{
constexpr double Atem=.108;      // breath one second of full sprint costs: about nine seconds, 250 metres
constexpr double Sprungzeit=.86; // gather and flight
constexpr double Flugzeit=.60;
constexpr double Revier=33000.;  // farthest place from the den at which it still hunts
}

bool AGroveGameMode::Hetzer() const {return Habitat && Habitat->Raubtier && Habitat->LivingAnimals;}

void AGroveGameMode::JageRaubtier(AGroveRunner* player,double dt)
{
    // For her the scent alone is enough, the other animals only become uneasy by it.
    if(Hog.Mind.Smells && Hog.Mind.Suspicion>.72 && Hog.Mind.Mood!=EMood::Alarm)Hog.Mind.Startle(Hog.Mind.Focus);
    const auto& mind=Hog.Mind;
    const V at=player->GetActorLocation(),target=Hog.Last;
    const double gap=V::Dist2D(target,Pig),top=Hog.Top*(1.-.5*Hog.Limp)*(.7+.3*Hog.Health);
    // It runs to where the prey will be, not to where it is.
    const V aim=target+Hog.Motion*FMath::Clamp(gap/FMath::Max(900.,HogPace),0.,.55)-Pig;
    const double bearing=aim.Rotation().Yaw,off=FRotator::NormalizeAxis(bearing-Yaw);
    const bool engaged=mind.Mood==EMood::Alarm && V::Dist2D(target,Den)<Revier;
    const bool hurt=Hunts[1].Struck>Counted;
    if(hurt){Counted=Hunts[1].Struck;Provoked=true;Orbit=FMath::Min(Orbit,.25);}  // no circling under fire
    auto enter=[&](ECharge c,double seconds){Charge=c;Clock=seconds;};
    const double feet=at.Z-player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const bool above=feet-Pig.Z>260. && mind.Sees;
    Above=above && engaged?Above+dt:FMath::Max(0.,Above-dt*2.);
    auto clear=[&]{return !GetWorld()->SweepTestByChannel(Pig+Up*175.,V(target.X,target.Y,FMath::Max(target.Z+20.,Pig.Z+150.)),FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(35.f),FCollisionQueryParams(SCENE_QUERY_STAT(CatLane),false,player));};
    Clock-=dt;Orbit-=dt;
    const bool runs=Charge==ECharge::Rush || Charge==ECharge::Hook;
    Hog.Energy=FMath::Clamp(Hog.Energy+dt*(runs?-Atem*Profile(1).FatigueRate*FMath::Square(FMath::Min(1.,HogPace/FMath::Max(1.,Hog.Top))):Charge==ECharge::Rest?.17:engaged?.07:.2),0.,1.);
    auto pant=[&](double seconds){Winded=true;enter(ECharge::Rest,seconds);};
    bool blocked=false;

    switch(Charge)
    {
    case ECharge::Guard:
        if(engaged){CallWild(1);Notice=TEXT("Sie hat dich gewittert   ·   Lauf!");NoticeTime=2.2;enter(ECharge::Flank,gap<2600.?.35:2.4);}
        else IdleHog(player,dt);
        break;
    case ECharge::Flank:
    {
        // Low and slow towards the prey. As soon as it runs, so does she.
        if(!engaged){enter(ECharge::Guard,0);break;}
        if(Above>10. || (above && hurt)){FleeHog();break;}
        if(above){StepHog(player,(target-Pig).Rotation().Yaw+Side*(90.-FMath::Clamp((gap-1200.)/12.,-55.,78.)),170.,430.,800.,dt);break;}
        const bool wait=Orbit>0.;
        StepHog(player,wait?(target-Pig).Rotation().Yaw+Side*(90.-FMath::Clamp((gap-1500.)/15.,-60.,75.)):bearing,wait?150.:190.,wait?640.:gap>4200.?900.:330.,wait?900.:700.,dt);
        if(!wait && Hog.Energy>.45 && (Clock<=0. || hurt || gap<1500. || Hog.Motion.Size2D()>900.) && gap<9000. && (clear() || Clock<-1.5))
        {
            CallWild(1);enter(ECharge::Rush,0.);++Passes;
        }
        break;
    }
    case ECharge::Rush:
    {
        if(!engaged){enter(ECharge::Flank,1.);break;}
        if(Hog.Energy<=.03){Notice=TEXT("Sie ist außer Atem   ·   Jetzt werfen");NoticeTime=2.4;pant(4.6);break;}
        if(Above>1.){enter(ECharge::Flank,2.);break;}
        // The faster it runs, the wider its turns: a sharp hook at the last moment leaves it behind.
        const double turn=FMath::GetMappedRangeValueClamped(FVector2D(900.,2700.),FVector2D(190.,62.),HogPace);
        const double want=FMath::Abs(off)>75.?850.:FMath::Abs(off)>38.?1700.:top;
        blocked=StepHog(player,bearing,turn,want,want<HogPace?2300.:1500.,dt);
        const double reach=FMath::Clamp(HogPace*.34,430.,900.);
        if(!above && gap<reach && FMath::Abs(off)<20. && mind.Sees && clear())
        {
            LungeYaw=Yaw;LungePace=FMath::Clamp(HogPace,1500.,2500.);enter(ECharge::Hook,Sprungzeit);Committed=false;
        }
        break;
    }
    case ECharge::Hook:
    {
        // One visible moment to gather, then the direction is fixed and the leap flies.
        const bool flight=Clock<Flugzeit;
        if(!flight)LungeYaw=FMath::FixedTurn(LungeYaw,bearing,dt*70.);
        blocked=StepHog(player,LungeYaw,flight?0.:120.,flight?LungePace+250.:LungePace*.86,flight?6000.:3000.,dt,flight);
        const double u=flight?1.-FMath::Max(0.,Clock)/Flugzeit:0.;
        Lift=flight?120.*sin(UE_PI*FMath::Min(1.,u)):0.;
        if(flight && !Committed)
        {
            const V dir=FRotator(0,Yaw,0).Vector();
            const auto* capsule=player->GetCapsuleComponent();
            const double half=capsule->GetScaledCapsuleHalfHeight()-capsule->GetScaledCapsuleRadius();
            V a,b;
            FMath::SegmentDistToSegment(Pig+Up*(95.+Lift),Pig+Up*(95.+Lift)+dir*165.,at-Up*half,at+Up*half,a,b);
            if(V::Distance(a,b)<58.+capsule->GetScaledCapsuleRadius() && !GetWorld()->LineTraceTestByChannel(a,b,ECC_Visibility,FCollisionQueryParams(NAME_None,false,player)))
            {
                Committed=true;
                player->LaunchCharacter(dir*640.+Up*290.,true,true);
                Notice=TEXT("Umgerissen   ·   Schlag einen Haken, wenn sie springt");NoticeTime=1.6;
            }
        }
        if(blocked){Lift=0.;CallWild(1,false);Notice=TEXT("Sie ist gegen den Stein geprallt   ·   Jetzt werfen");NoticeTime=2.;HogPace=0.;pant(3.2);break;}
        if(Clock<=0.)
        {
            Lift=0.;Side=aim.Cross(FRotator(0,Yaw,0).Vector()).Z>0.?1.:-1.;
            // After a catch she lets go and circles, there is time to get up and run.
            if(Committed){Orbit=3.4;enter(ECharge::Flank,3.6);}
            else {Hog.Energy-=.10;if(Hog.Energy<.12)pant(4.2);else enter(ECharge::Rest,.55);}
        }
        break;
    }
    case ECharge::Rest:
        StepHog(player,Winded?Yaw:bearing,Winded?0.:120.,0.,2600.,dt);
        if(Winded && hurt)Clock=FMath::Min(Clock,.7);
        if(Clock<=0.){const bool long_=Winded;Winded=false;if(!engaged)enter(ECharge::Guard,0);else enter(long_?ECharge::Flank:ECharge::Rush,long_?1.4:0.);}
        break;
    case ECharge::Retreat:
        StepHog(player,(Refuge-Pig).Rotation().Yaw,170.,1500.,1100.,dt);
        if(Clock<=0. || V::Dist2D(Pig,Refuge)<200.)enter(ECharge::Guard,0);
        break;
    default: enter(ECharge::Guard,0);
    }
    if(Charge!=ECharge::Hook)Lift=0.;
    // A sprinting cat scatters every herd on her way.
    if(Charge==ECharge::Rush && HogPace>1500.)for(const auto& other:Herd)
        if(other.IsValid() && other->Health>0. && V::DistSquared2D(other->GetActorLocation(),Pig)<FMath::Square(2300.))other->Warned(Pig);
    if(FMath::FloorToInt(Time)!=FMath::FloorToInt(Time-dt) && (engaged || Charge!=ECharge::Guard))
        UE_LOG(LogTemp,Verbose,TEXT("RAUBTIER t=%.0f zustand=%d abstand=%.0f tempo=%.0f atem=%.2f"),Time,int(Charge),gap,HogPace,Hog.Energy);
}

bool AGroveGameMode::Bedroht() const
{
    if(!Hetzer())return Charge==ECharge::Warn || (Charge==ECharge::Hook && Clock>.48);
    return Hog.Health>0. && (Charge==ECharge::Hook || (Charge==ECharge::Rush && V::Dist2D(Hog.Last,Pig)<1500.));
}

void AGroveGameMode::PoseRaubtier(double dt)
{
    if(!Katze)
    {
        FActorSpawnParameters how;how.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        Katze=GetWorld()->SpawnActor<AGlutmaehne>(Pig,FRotator(0,Yaw,0),how);
        if(!Katze)return;
        Katze->Groesse=Profile(1).Scale;
        Beasts.SetNum(3);Beasts[1]=Katze->Bild();
        Katze->Geruest(Rigs[1].Bone,Rigs[1].Bind,Rigs[1].Parent);
    }
    Boar->SetVisibility(false);
    const bool dead=Hog.Health<=0.;
    auto damp=[dt](double& value,double target,double rate){value+=(target-value)*(1.-FMath::Exp(-rate*dt));};
    double gaze=0.;
    if((Hog.Alarm>0. || (Alive() && Hog.Mind.Attentive())) && !dead)gaze=FMath::Clamp(FRotator::NormalizeAxis(((Hog.Alarm>0.?Hog.Last:Hog.Mind.Focus)-Pig).Rotation().Yaw-Yaw),-70.,70.);
    damp(Bulk.Look,gaze,7.);
    AGlutmaehne::FLage pose;
    pose.Ort=Pig+Up*Lift;pose.Yaw=Yaw;pose.Tempo=HogSpeed;pose.Leben=Hog.Health;pose.Blick=Bulk.Look;pose.Geborgen=Hog.Taken;pose.Sinne=Hog.Mind;
    pose.Ducken=dead?0.:Charge==ECharge::Flank && Orbit<=0.?1.:Charge==ECharge::Hook && Clock>=Flugzeit?.8:0.;
    pose.Zorn=dead?0.:Charge==ECharge::Rush || Charge==ECharge::Hook?1.:Charge==ECharge::Flank?.6:0.;
    pose.Keuchen=!dead && Charge==ECharge::Rest && Winded;pose.Flug=Charge==ECharge::Hook && Clock<Flugzeit?1.:0.;
    pose.Hinken=Hog.Limp;
    Katze->Zeige(pose,dt);
    Bulk.Dust=Hog.Taken?FMath::Min(1.3,Bulk.Dust+dt/2.1):0.;
    // The hit volumes of the legs and the seat of the spears follow the visible bones.
    Katze->Welt(Rigs[1].World);
    const auto& rig=Rigs[1];
    static const TCHAR* chain[4][3]={{TEXT("femur_r"),TEXT("hock_r"),TEXT("toe_r")},{TEXT("fore_r"),TEXT("knee_r"),TEXT("hoof_r")},{TEXT("femur_l"),TEXT("hock_l"),TEXT("toe_l")},{TEXT("fore_l"),TEXT("knee_l"),TEXT("hoof_l")}};
    for(int leg=0;leg<4;++leg)
    {
        V* out[]={&Hog.Hips[leg],&Hog.Knees[leg],&Hog.Feet[leg]};
        for(int k=0;k<3;++k)if(const int* i=rig.Bone.Find(chain[leg][k]);i && rig.World.IsValidIndex(*i))*out[k]=Bodies[1].InverseTransformPosition(rig.World[*i].GetLocation());
    }
    auto place=[&](const TCHAR* name,const V& rest){const int* i=rig.Bone.Find(name);return i && rig.World.IsValidIndex(*i)?Bodies[1].InverseTransformPosition(rig.World[*i].GetLocation()):rest;};
    KatzeKopf=place(TEXT("head"),V(51,0,97))+V(8,0,1);KatzeBrust=place(TEXT("chest"),V(18,0,79));
}
