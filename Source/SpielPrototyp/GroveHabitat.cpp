#include "GroveHabitat.h"
#include "GroveRunner.h"
#include "GroveGameMode.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "GroveArt.h"

AGroveHabitat::AGroveHabitat()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Origin")));
    Keiler.Sight=1550;Keiler.Hearing=700;Keiler.Memory=4;Keiler.Speed=1620;Keiler.Scale=1.58;
    Vogel.Sight=1250;Vogel.Hearing=850;Vogel.Memory=3;Vogel.Speed=1550;Vogel.Scale=1;
    Velis.Senses.Hearing=1.15;
    Keiler.Senses.Sight=2000;Keiler.Senses.Focus=50;Keiler.Senses.Edge=100;Keiler.Senses.Smell=2400;Keiler.Senses.Nerve=.8;Keiler.Senses.Safe=3000;Keiler.Senses.LookBack=8;
    Vogel.Senses.Sight=2400;Vogel.Senses.Focus=75;Vogel.Senses.Edge=150;Vogel.Senses.Hearing=1.35;Vogel.Senses.Smell=0;Vogel.Senses.Patience=3;
    Trail={{1550,0,0},{3600,0,0},{3600,-1450,0},{1200,-1450,0}};
    Airway={{{3000,600,820},0},{{1100,-1100,680},0},{{1700,600,600},0}};
}
void UGroveSurface::BeginPlay()
{
    Super::BeginPlay();
    TInlineComponentArray<UPrimitiveComponent*> parts(GetOwner());
    for(auto* p:parts)
    {
        if(!Part.IsNone() && p->GetFName()!=Part)continue;
        if(!Climb)p->ComponentTags.AddUnique(TEXT("NoClimb"));
        if(!Mantle)p->ComponentTags.AddUnique(TEXT("NoMantle"));
        if(!WallRun)p->ComponentTags.AddUnique(TEXT("NoWallRun"));
        if(!Walkable)p->SetWalkableSlopeOverride(FWalkableSlopeOverride(WalkableSlope_Unwalkable,0));
    }
}

double AGroveGameMode::GroundZ(double x,double y,double from) const
{
    if(!Habitat)return GroveArt::Height(x,y);
    const double z=Habitat->GetActorLocation().Z;
    if(Habitat->TraceFloor)
    {
        // A start below the floor finds nothing. Then look again from higher up.
        for(double top:{from+FloorProbe::Headroom,from+700.,FloorProbe::Sky})
        {
            FHitResult hit;
            if(from>=FloorProbe::Sky && top<FloorProbe::Sky)continue;
            if(GetWorld()->LineTraceSingleByObjectType(hit,FVector(x,y,FMath::Min(top,z+5000)),FVector(x,y,z-5000),
               FCollisionObjectQueryParams(ECC_WorldStatic),FCollisionQueryParams(NAME_None,false,this)))return hit.ImpactPoint.Z;
        }
    }
    return z;
}

#include "Components/SkeletalMeshComponent.h"
namespace {
using namespace GroveArt;
// Follow the ford to the elliptical trail cleared by GroveForest::Path.
const TArray<V>& EscapeRoute()
{
    static const TArray<V> route=[]{
        TArray<V> points={{-8740,136,0},{-8230,510,0},{-7300,515,0},{-6000,400,0}};
        for(double y=800.;y<=4800.;y+=400.)
            points.Add(V(-6140.+430.*sin(y*.00093),y,0));
        for(int i=0;i<128;++i)
        {
            const double angle=2.28-i*2.*UE_PI/128.;
            points.Add(V(9900.*cos(angle),6930.*sin(angle),0));
        }
        return points;
    }();
    return route;
}


const FFlightStop KiteRoute[]={
    {{-8910,-254,648}},{{-8910,-254,480},5.6},{{-8830,-182,710}},
    {{-7480,104,794}},{{-6020,85,590}},{{-4530,0,594}},{{-4530,0,366},4.4},
    {{-4320,90,790}},{{-3640,695,853}},{{-4330,1460,732}},
    {{-5950,1080,872}},{{-6870,40,686}},{{-8030,-60,575}}};
}
void AGroveGameMode::LoadRoutes()
{
    if(!Habitat){Escape=EscapeRoute(); Airways.Append(KiteRoute,UE_ARRAY_COUNT(KiteRoute));return;}
    const FVector origin=Habitat->GetActorLocation();
    const auto* defaults=GetDefault<AGroveHabitat>();
    Escape=Habitat->Trail.Num()>=2?Habitat->Trail:defaults->Trail;
    for(auto& p:Escape)p+=origin;
    Airways=Habitat->Airway.Num()?Habitat->Airway:defaults->Airway;
    for(auto& p:Airways)p.Destination+=origin;
}
const FSpeciesProfile& AGroveGameMode::Profile(int i) const
{
    const auto* map=Habitat?Habitat.Get():GetDefault<AGroveHabitat>();
    return i==0?map->Velis:i==1?map->Keiler:map->Vogel;
}
void AGroveGameMode::ShowBody(int i,UProceduralMeshComponent* model,const FTransform& pose)
{
    const auto& profile=Profile(i);
    auto visual=pose;
    visual.SetScale3D(FVector(profile.Scale));
    Bodies[i]=visual;
    Bodies[i].SetScale3D(visual.GetScale3D()*profile.ZoneScale.ComponentMax(FVector(.01)));
    model->SetWorldTransform(visual);
    const bool present=i==0?!Claimed:i==1?!Hog.Taken:!Bird.Taken;
    model->SetVisibility(present && !profile.Body);
    if(!profile.Body)return;
    Replacements.SetNum(3);
    auto& body=Replacements[i];
    if(!body)
    {
        body=NewObject<USkeletalMeshComponent>(model->GetOwner());
        body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        body->SetSkeletalMeshAsset(profile.Body);
        body->SetAnimInstanceClass(profile.Animation);
        body->RegisterComponent();
    }
    body->SetWorldTransform(visual);
    body->SetVisibility(present);
}

void AGroveGameMode::AnimalState(int32 index,FVector& location,double& speed,double& injuryLevel,bool& resting) const
{
    const int id=FMath::Clamp(index,0,2);
    const auto& state=id==0?Deer:id==1?Hog:Bird;
    location=Bodies[id].GetLocation();
    speed=state.Health<=0?0.:BodySpeeds[id];
    injuryLevel=state.Limp;
    resting=state.Health<=0 || (id==0?RunSpeed<1:id==1?Charge==ECharge::Rest:Perched);
}
