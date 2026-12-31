#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "GroveKlang.h"
#include "GroveTier.h"
#include "GroveReise.h"
#include "GroveHeld.h"
#include "GameFramework/PawnMovementComponent.h"
#include "Sound/SoundWave.h"
#include "Kismet/GameplayStatics.h"
#include "Atelier.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "InputCoreTypes.h"

namespace
{
using namespace GroveArt;
enum class Zone {Miss, Head, Chest, Flank, Leg, Hoof, Plate};
struct Target {V p,r; Zone zone;};
const Target Anatomy[]={
    {{86,0,158},{36,26,32},Zone::Head},
    {{51,0,112},{43,37,44},Zone::Chest},
    {{-22,0,99},{66,34,36},Zone::Flank}};

const Target Tusker[]={
    {{103,0,0},{47,40,44},Zone::Head},{{42,0,82},{52,55,61},Zone::Chest},
    {{-38,0,81},{65,48,54},Zone::Flank},
    {{14,0,131},{89,49,22},Zone::Plate}};
// The cat of the savanna, centres of head and chest come from its bones. Scale of the skeleton.
const Target Raubkatze[]={
    {{59,0,98},{19,13,14},Zone::Head},{{18,0,79},{27,17,21},Zone::Chest},
    {{-20,0,80},{30,15,17},Zone::Flank}};
const Target Raptor[]={
    {{24,0,9},{15,13,13},Zone::Head},{{0,0,0},{26,15,16},Zone::Chest},
    {{-8,0,14},{23,132,13},Zone::Leg}};

// Intersect the swept arrow segment against oriented anatomical volumes.
// Closest entry wins, so a shaft cannot register through cover.
Zone Intersect(const FTransform& frame,V a,V b,double& nearest,V head,V chest,TConstArrayView<Target> parts)
{
    Zone found=Zone::Miss;
    V start=frame.InverseTransformPosition(a), dir=frame.InverseTransformVector(b-a);
    for(const Target& target:parts)
    {
        const V centre=target.zone==Zone::Head?head:target.zone==Zone::Chest?chest:target.p;
        const V p=(start-centre)/target.r,d=dir/target.r;
        const double aa=d.Dot(d),bb=p.Dot(d),cc=p.Dot(p)-1.,disc=bb*bb-aa*cc;
        if(disc<0 || aa<1.e-10) continue;
        const double hit=cc<=0.?0.:(-bb-sqrt(disc))/aa;
        if(hit>=0. && hit<nearest) {nearest=hit;found=target.zone;}
    }
    return found;
}
}

void AGroveGameMode::Shoot(AGroveRunner* hunter,double draw)
{
    auto* pc=Cast<APlayerController>(hunter->GetController());
    if(Training || !pc || !pc->PlayerCameraManager) return;
    V eye; FRotator view;
    pc->GetPlayerViewPoint(eye,view);
    const V sight=view.Vector(), rest=hunter->GetActorLocation()+Up*62.;
    V origin=hunter->Contact(TEXT("Arrow"),hunter->ArrowTip);
    // Keep an arrow visually spanning a nearby object from spawning beyond it.
    FHitResult cover;
    if(GetWorld()->LineTraceSingleByChannel(cover,rest,origin,ECC_Visibility,
        FCollisionQueryParams(SCENE_QUERY_STAT(SeatedArrow),false,hunter))) origin=rest;
    const auto& kind=Held::Of(hunter->Hero);
    const double full=kind.Voll>0.?kind.Voll:Rules.FullDraw,light=kind.Leicht;
    const double speed=FMath::Sqrt(light*light+draw*draw*(full*full-light*light));
    // Converge bow and over-shoulder view at the first visible surface.
    FHitResult block;
    GetWorld()->LineTraceSingleByChannel(block,eye,eye+sight*13000,ECC_Visibility,
        FCollisionQueryParams(SCENE_QUERY_STAT(BowSight),false,hunter));
    double depth=block.bBlockingHit?block.Distance:8600.;
    for(V centre:{ChestPosition(),Pig+Up*129,FlightPos})
    {
        const double along=(centre-eye).Dot(sight);
        if(along>0 && along<depth && V::Distance(eye+sight*along,centre)<170.)depth=along;
    }
    for(const auto& other:Herd)if(other.IsValid() && other->Health>0.)
    {
        const V centre=other->GetActorTransform().TransformPosition(other->HitCentre);
        const double along=(centre-eye).Dot(sight);
        if(along>0 && along<depth && V::Distance(eye+sight*along,centre)<130.)depth=along;
    }
    const V target=eye+sight*FMath::Max(130.,depth);
    V velocity=(target-origin).GetSafeNormal()*speed+hunter->GetVelocity()*.28;
    // A sighted bow at full draw compensates for gravity at most over 20 m.
    velocity.Z+=.5*980.*FMath::Min(V::Distance(origin,target),2000.)/speed*draw;
    Arrows.Add({origin,velocity});
    Arrows.Last().Intent=Quarry;
    Arrows.Last().Kind=int(kind.Waffe);Arrows.Last().Wound=kind.Wunde;Arrows.Last().Might=kind.Wucht;Arrows.Last().Flow=kind.Blut;
    auto& hunt=Hunts[Quarry];
    if(hunt.Lost)hunt={};
    if(!hunt.Done){if(hunt.Start<0)hunt.Start=Time; ++hunt.Fired;}
    Shots++; ShotNoise=true;
    Klang->Play(kind.Waffe==Held::EWaffe::Speer?TEXT("Speer_Wurf"):TEXT("Bogen_Schuss"),.8+.4*draw,1.08-.12*draw);
    // Give a grazing stag a short reaction time before it turns. A shot
    // from a distance still requires leading the fleeing target.
    if(V::Dist2D(hunter->GetActorLocation(),Prey)<3250. && StartleDelay<=0.) StartleDelay=.21;
}

void AGroveGameMode::StepArrows(AGroveRunner* runner,double dt)
{
    using namespace GroveArt;
    const V here=runner->GetActorLocation();
    const auto& poses=Bodies;
    for(auto& arrow:Arrows)
    {
        arrow.Life-=dt;
        if(!arrow.Fixed)
        {
            V a=arrow.Point;
            const bool blade=arrow.Kind==int(Held::EWaffe::Sicheln);
            if(!blade)arrow.Velocity*=FMath::Exp(-.000006*arrow.Velocity.Size()*dt);
            V b=blade?a+arrow.Velocity:a+arrow.Velocity*dt-Up*(490*dt*dt);
            if(!blade)arrow.Velocity.Z-=980.*dt;
            FHitResult hit;
            GetWorld()->LineTraceSingleByChannel(hit,a,b,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(ArrowFlight),false,runner));
            double nearest=hit.bBlockingHit?hit.Time:1.;
            Zone zone=Blood>0.?Intersect(poses[0],a,b,nearest,HeadCentre,ChestCentre,Anatomy):Zone::Miss;
            int limb=-1;
            for(int id=0;id<2;++id)
            {
                const auto& body=id?Hog:Deer;
                if(body.Health<=0)continue;
                for(int j=0;j<4;++j)
                {
                    Target chain[9];
                    for(int i=0;i<9;++i)
                    {
                        V p=i<4?Mix(body.Feet[j],body.Knees[j],i*.25):Mix(body.Knees[j],body.Hips[j],(i-4)*.25);
                        chain[i]={p,V(id?Hetzer()?6.+i*.5:12.+i:8.+i*.65),i<2?Zone::Hoof:Zone::Leg};
                    }
                    Zone z=Intersect(poses[id],a,b,nearest,V::ZeroVector,V::ZeroVector,chain);
                    if(z!=Zone::Miss){zone=z;arrow.Animal=id;limb=j;}
                }
            }
            const double dip=Charge==ECharge::Warn?23.:Charge==ECharge::Rush?15.:Charge==ECharge::Rest?10.:0.;
            if(Hog.Health>0)
            {
                Zone z=Hetzer()?Intersect(poses[1],a,b,nearest,KatzeKopf,KatzeBrust,Raubkatze):Intersect(poses[1],a,b,nearest,V(103,0,84-dip),Tusker[1].p,Tusker);
                if(z!=Zone::Miss){zone=z;arrow.Animal=1;}
            }
            if(Bird.Health>0)
            {
                Target wings[]={Raptor[0],Raptor[1],Raptor[2]};
                wings[2].r.Y=132.-108.*Fold;
                Zone z=Intersect(poses[2],a,b,nearest,Alive()?BirdHead:Raptor[0].p,Raptor[1].p,wings);
                if(z!=Zone::Miss){zone=z;arrow.Animal=2;}
            }
            for(const auto& other:Herd)
            {
                double part=1.;
                if(!other.IsValid() || !other->Meets(a,b,part) || part>=nearest)continue;
                // Another animal stands in the way. The arrow ends there.
                other->Struck(here,(blade?1.:FMath::Clamp(arrow.Velocity.SizeSquared()/FMath::Square(arrow.Wound>0.?arrow.Wound:Rules.WoundSpeed),.05,1.))*arrow.Might);
                Hits++;NoticeTime=1.42;Notice=other->Health<=0.?TEXT("Erlegt"):TEXT("Getroffen");
                Klang->PlayAt(TEXT("Treffer_Tier"),Mix(a,b,part),1.,1.,UGroveKlang::Fx,9000);
                arrow.Life=0.;nearest=-1.;break;
            }
            if(nearest<0.)continue;
            arrow.Point=Mix(a,b,nearest);
            if(zone!=Zone::Miss)
            {
                const auto& pose=poses[arrow.Animal];
                auto& animal=arrow.Animal==0?Deer:arrow.Animal==1?Hog:Bird;
                const double power=blade?1.:FMath::Clamp(arrow.Velocity.SizeSquared()/FMath::Square(arrow.Wound>0.?arrow.Wound:Rules.WoundSpeed),.05,1.);
                if(Hunts[arrow.Animal].Lost)Hunts[arrow.Animal]={};
                if(arrow.Intent!=arrow.Animal && !Hunts[arrow.Animal].Done)
                {
                    auto& selected=Hunts[arrow.Intent];
                    if(selected.Fired>0 && !selected.Done)--selected.Fired;
                    ++Hunts[arrow.Animal].Fired;
                }
                Quarry=arrow.Animal;
                if(!Hunts[Quarry].Done)++Hunts[Quarry].Struck;
                Hits++;
                CallWild(arrow.Animal,true);
                animal.Alarm=animal.Memory;animal.Last=here;animal.Trail=0;
                NoticeTime=1.42;
                double damage=.06,flow=.012;
                if(power<.32)Notice=TEXT("Streifschuss   ·   kurze Spur");
                else if(zone==Zone::Plate){damage=.045;flow=.001;Notice=TEXT("Rückenpanzer");}
                else if(zone==Zone::Leg || zone==Zone::Hoof)
                {
                    animal.Sore=limb;
                    animal.Limp=FMath::Min(1.,animal.Limp+power*.85);
                    damage=.16;flow=zone==Zone::Hoof?.025:.016;animal.Fatigue+=.085*power;
                    Notice=zone==Zone::Hoof?TEXT("Huf   ·   starker Blutverlust"):arrow.Animal==2?TEXT("Flügel   ·   unsicherer Flug"):TEXT("Lauf   ·   Schonhaltung");
                }
                else if(zone==Zone::Flank)
                {
                    damage=.26;flow=.022;Notice=TEXT("Flanke   ·   rote Fährte");
                }
                else if(zone==Zone::Chest)
                {
                    damage=.49;flow=.036;animal.Energy*=.5;
                    animal.Fatigue+=.21*power;Notice=TEXT("Lunge   ·   Atem wird schwer");
                }
                else {damage=1.12;flow=.055;Notice=TEXT("Kopftreffer");}
                if(arrow.Animal==1 && Hetzer())
                {
                    // No armour. A cat that has to catch its breath cannot flinch away.
                    if(Winded && power>=.32){damage*=1.3;Notice+=TEXT("   ·   voller Treffer");}
                }
                else if(arrow.Animal==1 && power>=.32 && Dazed && zone!=Zone::Head && zone!=Zone::Plate)
                {
                    // Plates spread after the crash: the body behind them takes the full hit.
                    Notice+=TEXT("   ·   Panzer offen");
                }
                else if(arrow.Animal==1 && power>=.32)
                {
                    if(zone==Zone::Head){damage=.35;flow=.004;Notice=TEXT("Stirnplatte getroffen");}
                    else if(zone==Zone::Chest){damage=.105;flow=.003;Notice=TEXT("Schulterpanzer dämpft Treffer");}
                    else {damage*=.55;flow*=.34;}
                    animal.Fatigue=FMath::Min(.19,animal.Fatigue);
                }
                animal.Health=FMath::Max(0.,animal.Health-damage*power*Profile(arrow.Animal).Damage*arrow.Might);
                animal.Bleed+=flow*FMath::Max(.72,power)*arrow.Flow;
                if(animal.Health>0 && animal.Boost<=0)
                {
                    animal.Boost=20.;
                    Notice+=TEXT("   ·   Adrenalin");
                }
                if(!arrow.Animal)
                {
                    Blood=animal.Health; Injury=animal.Limp; Stagger=power;Alert=18.;
                    if(zone==Zone::Chest && power>=.32)Stamina*=.5;
                }
                arrow.Fixed=arrow.Attached=true;
                arrow.Point=pose.InverseTransformPosition(arrow.Point);
                arrow.Velocity=pose.InverseTransformVector(arrow.Velocity);
                arrow.Life=50.;
            }
            else if(hit.bBlockingHit){arrow.Fixed=true; arrow.Life=15.;Klang->Impact(hit);Crack(hit.ImpactPoint);}
            if(Reise && !arrow.Fixed && Reise->Struck(a,b))arrow.Life=0.;
            if(blade)arrow.Life=0.;
        }
    }
    Arrows.RemoveAll([](const FGroveArrow& arrow){return arrow.Life<=0.;});
}

// ---- sickles -------------------------------------------------------------
bool AGroveGameMode::MarkedPlace(int32 index,V& at) const
{
    if(index==3)return Reise && Reise->Teaching() && Reise->Marker(at) && Reise->LessonIndex()==Reise->LessonCount()-1 && (at-=Up*115.,true);
    // From 4 on: the further animals of the level, in the order in which they signed in.
    if(index>3)
    {
        const auto* other=Herd.IsValidIndex(index-4)?Herd[index-4].Get():nullptr;
        if(!other || other->Health<=0. || other->IsHidden())return false;
        at=other->GetActorTransform().TransformPosition(other->HitCentre);
        return true;
    }
    if(index<0 || index>2 || Fallen(index) || (index==1 && Hog.Taken) || (index==2 && Bird.Taken))return false;
    at=index==1?Pig+Up*92.:AimPoint(index);
    return true;
}
int32 AGroveGameMode::MarkFor(AGroveRunner* runner,double reach) const
{
    const auto* pc=GetWorld()->GetFirstPlayerController();
    V eye;FRotator view;pc->GetPlayerViewPoint(eye,view);
    const V here=runner->GetActorLocation(),look=view.Vector();
    int32 best=INDEX_NONE;double most=.955;
    for(int i=0;i<4+Herd.Num();++i)
    {
        V at;
        if(!MarkedPlace(i,at) || V::Dist(here,at)>reach)continue;
        // Close animals fill the view, so the middle of the picture may miss them by more.
        const double fit=look.Dot((at-eye).GetSafeNormal())+.10*FMath::Clamp(1.-V::Dist(here,at)/700.,0.,1.);
        if(fit<most || GetWorld()->LineTraceTestByChannel(here+Up*45.,at,ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(LeapView),false,runner)))continue;
        most=fit;best=i;
    }
    return best;
}
void AGroveGameMode::Swung(bool counts)
{
    if(!counts)return;
    ++Shots;
    auto& hunt=Hunts[Quarry];
    if(hunt.Lost)hunt={};
    if(!hunt.Done){if(hunt.Start<0)hunt.Start=Time;++hunt.Fired;}
}
double AGroveGameMode::Cut(AGroveRunner* runner,int32 index,const V& goal,double might)
{
    const V here=runner->GetActorLocation()+Up*30.;
    if(index<3)
    {
        auto& animal=index==0?Deer:index==1?Hog:Bird;
        // Nobody noticed her coming.
        if(animal.Alarm<=0. && (index || Alert<=0.) && animal.Boost<=0.)might*=1.9;
    }
    else if(index>3 && Herd.IsValidIndex(index-4) && Herd[index-4].IsValid() && Herd[index-4]->Mind.Mood!=EMood::Alarm)might*=1.9;
    FGroveArrow blade{here,(goal-here)+(goal-here).GetSafeNormal()*110.};
    blade.Kind=int(Held::EWaffe::Sicheln);blade.Intent=Quarry;blade.Life=1.;blade.Might=might;blade.Flow=Held::Of(Held::Violett).Blut;
    Arrows.Add(blade);
    Klang->Play(TEXT("Sichel_Treffer"),1.1,1.);
    return might;
}
int AGroveGameMode::CutAround(AGroveRunner* runner,double might)
{
    const V here=runner->GetActorLocation(),ahead=FRotator(0,GetWorld()->GetFirstPlayerController()->GetControlRotation().Yaw,0).Vector();
    int hits=0;
    for(int i=0;i<4+Herd.Num();++i)
    {
        V at;
        if(!MarkedPlace(i,at))continue;
        const V way=at-here;
        // Long bodies: the flank is within reach before the heart is.
        if(way.Size()>(i>3?Herd[i-4]->HitExtent.X+130.:i==2?190.:i==3?210.:265.) || (way.Size2D()>70. && way.GetSafeNormal2D().Dot(ahead)<.15))continue;
        Swung(true);Cut(runner,i,at,might);++hits;
    }
    return hits;
}
