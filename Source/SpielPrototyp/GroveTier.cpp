#include "GroveTier.h"
#include "GroveGameMode.h"
#include "Engine/World.h"

AGroveTier::AGroveTier()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Boden")));
    GetRootComponent()->SetMobility(EComponentMobility::Movable);
}

void AGroveTier::BeginPlay()
{
    Super::BeginPlay();
    Home=Goal=GetActorLocation();Yaw=GetActorRotation().Yaw;
    // The place decides the dice, so a replay always sees the same animal.
    Dice.Initialize(int32(Home.X*7.+Home.Y*13.));
    Pause=Dice.FRandRange(1.f,9.f);
    if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())game->Herd.AddUnique(this);
}

void AGroveTier::Warned(const FVector& at)
{
    if(Health>0. && Mind.Mood!=EMood::Alarm)Mind.Startle(at);
}

bool AGroveTier::Meets(const FVector& a,const FVector& b,double& part) const
{
    if(Health<=0. || IsHidden())return false;
    const FTransform frame(FRotator(0,Yaw,0),GetActorLocation());
    const FVector from=frame.InverseTransformPosition(a),to=frame.InverseTransformPosition(b);
    FVector at,normal;float time=0.f;
    if(!FMath::LineExtentBoxIntersection(FBox(HitCentre-HitExtent,HitCentre+HitExtent),from,to,FVector::ZeroVector,at,normal,time))return false;
    part=time;return true;
}

void AGroveTier::Struck(const FVector& from,double power)
{
    Health=FMath::Max(0.,Health-Damage*power);
    Mind.Startle(from);Panic=12.;Tell=true;
}

bool AGroveTier::Step(AGroveGameMode& game,double want,double rate,double speed,double dt)
{
    const FVector here=GetActorLocation(),lift(0,0,Girth+45.);
    const FCollisionQueryParams query(SCENE_QUERY_STAT(TierWalk),false,this);
    const auto body=FCollisionShape::MakeSphere(float(Girth));
    auto open=[&](double yaw,double length)
    {
        FVector p=here+FRotator(0,yaw,0).Vector()*length;p.Z=game.GroundZ(p);
        return FMath::Abs(p.Z-here.Z)<Climb*length+25. && !GetWorld()->SweepTestByChannel(here+lift,p+lift,FQuat::Identity,ECC_Visibility,body,query);
    };
    bool boxed=false;
    if(speed>1.)
    {
        const double ahead=FMath::Clamp(Pace*.5,130.,480.);
        // Keep to the side once chosen, otherwise it trembles in front of a trunk.
        if(!open(want,ahead))
        {
            const double side=Detour<0.?-1.:1.;boxed=true;
            for(double a:{30.,-30.,60.,-60.,95.,-95.,135.,-135.,180.})if(open(want+side*a,ahead)){want+=side*a;Detour=side*a;rate*=1.6;boxed=false;break;}
        }
    }
    Yaw=FRotator::NormalizeAxis(FMath::FixedTurn(Yaw,want,dt*rate));
    Pace=FMath::FInterpConstantTo(Pace,boxed?0.:speed,dt,speed>Pace?Push:Push*1.2);
    if(Pace<1.)return !boxed;
    FVector next=here+FRotator(0,Yaw,0).Vector()*Pace*dt;next.Z=game.GroundZ(next);
    FHitResult hit;
    if(GetWorld()->SweepSingleByChannel(hit,here+lift,next+lift,FQuat::Identity,ECC_Visibility,body,query))
    {
        const FVector out=hit.Normal.GetSafeNormal2D(1.e-4,-FRotator(0,Yaw,0).Vector());
        FVector along=out.Cross(FVector::UpVector);
        if(along.Dot(FRotator(0,Yaw,0).Vector())<0.)along*=-1.;
        next=here+(hit.bStartPenetrating?out*FMath::Max(4.,double(hit.PenetrationDepth)+2.):(along+out*.3).GetSafeNormal2D()*Pace*dt);next.Z=game.GroundZ(next);
    }
    Gait+=FVector::Dist2D(here,next);
    SetActorLocation(next);
    return !boxed;
}

void AGroveTier::Live(AGroveGameMode& game,const FPresence& hunter,const FThicket& plants,double dt)
{
    if(Health<=0.)
    {
        Fallen+=dt;Pace=FMath::Max(0.,Pace-2600.*dt);
        FVector p=GetActorLocation()+FRotator(0,Yaw,0).Vector()*Pace*dt;p.Z=game.GroundZ(p);SetActorLocation(p);
        if(Taken && (Since+=dt)>1.6)SetActorHiddenInGame(true);
        Pose(dt);return;
    }
    const FVector here=GetActorLocation();
    Panic=FMath::Max(0.,Panic-dt);
    const EMood before=Mind.Mood;
    // Far away animals are not worth a trace.
    if(FVector::DistSquared(here,hunter.At)<FMath::Square(9000.) || Mind.Attentive())
        Mind.Update(GetWorld(),hunter,plants,here+FVector(0,0,Eye*(1.-.45*Feeding))+FRotator(0,Yaw,0).Vector()*40.,Yaw+HeadTurn,Senses,dt,Feeding,Panic>0.);
    if(Mind.Mood==EMood::Alarm && (before!=EMood::Alarm || Tell))
    {
        Tell=false;
        if(!Herd.IsNone())for(const auto& other:game.Herd)
            if(other.IsValid() && other.Get()!=this && other->Herd==Herd && FVector::Dist(other->GetActorLocation(),here)<HerdRange)other->Warned(Mind.Focus);
    }
    const double bearing=(Mind.Focus-here).Rotation().Yaw,off=FRotator::NormalizeAxis(bearing-Yaw);
    double feed=0.,look=0.;
    switch(Mind.Mood)
    {
    case EMood::Calm:
        if(Pause>0.)
        {
            Pause-=dt;const double phase=FMath::Fmod(Pause,7.);
            feed=phase>1.8?1.:0.;look=feed>0.?0.:32.*FMath::Sin(Pause*1.5);
            Step(game,Yaw,0.,0.,dt);
            if(Pause<=0.)Goal=Home+FRotator(0,Dice.FRandRange(0.f,360.f),0).Vector()*Dice.FRandRange(.25f,1.f)*Roam;
        }
        else if(!Step(game,(Goal-here).Rotation().Yaw,Turn*.4,FVector::Dist2D(here,Home)>Roam*2.?Walk*2.2:Walk,dt) || FVector::Dist2D(here,Goal)<120.)Pause=Dice.FRandRange(6.f,17.f);
        break;
    case EMood::Alarm:
    {
        FVector way=(here-Mind.Focus).GetSafeNormal2D(1.e-4,FRotator(0,Yaw,0).Vector());
        // At the edge of its range it bends round instead of leaving the level. The herd stays loosely together.
        const FVector home=Home-here;
        if(home.Size2D()>Leash*.7)
        {
            const FVector in=home.GetSafeNormal2D();FVector round=in.Cross(FVector::UpVector);if(round.Dot(way)<0.)round*=-1.;
            way=(way+(in*.8+round)*FMath::Clamp((home.Size2D()-Leash*.7)/(Leash*.3),0.,1.)*1.8).GetSafeNormal2D();
        }
        FVector middle=FVector::ZeroVector;int count=0;
        if(!Herd.IsNone())for(const auto& other:game.Herd)if(other.IsValid() && other.Get()!=this && other->Herd==Herd && other->Health>0. && other->Mind.Mood==EMood::Alarm)
        {
            const FVector apart=here-other->GetActorLocation();
            if(apart.Size2D()<HerdRange){middle+=other->GetActorLocation();++count;}
            if(apart.Size2D()<Girth*4.)way+=apart.GetSafeNormal2D()*.6;
        }
        if(count)way+=(middle/count-here).GetSafeNormal2D()*.22;
        Step(game,way.Rotation().Yaw,Turn,Run*(.55+.45*Health),dt);
        break;
    }
    default:
        // Head first, then the body. Search takes a few steps towards the sign.
        look=FMath::Clamp(off,-75.,75.)+(Mind.Mood==EMood::Check?28.*FMath::Sin(Mind.Age*1.5):0.);
        Step(game,FMath::Abs(off)>38. && Mind.Age>.8?bearing:Yaw,Turn*.5,
            Mind.Mood==EMood::Search && Mind.Age>1.6 && Mind.Age<4. && FMath::Abs(off)<50. && FVector::Dist2D(Mind.Focus,here)>900.?Walk*.8:0.,dt);
        Pause=FMath::Max(Pause,3.);
        break;
    }
    Feeding+=(feed-Feeding)*(1.-FMath::Exp(-(feed>Feeding?2.4:7.)*dt));
    HeadTurn+=(look-HeadTurn)*(1.-FMath::Exp(-5.*dt));
    SetActorRotation(FRotator(0,Yaw,0));
    Pose(dt);
}