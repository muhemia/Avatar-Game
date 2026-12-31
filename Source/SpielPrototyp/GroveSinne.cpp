#include "GroveSinne.h"
#include "GroveRunner.h"
#include "GroveTageslauf.h"
#include "GroveMovement.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"

namespace {constexpr double Cell=250.;FIntPoint CellOf(double x,double y){return {FMath::FloorToInt32(x/Cell),FMath::FloorToInt32(y/Cell)};}}

FPresence FPresence::Read(const AGroveRunner& runner,const FVector& wind,bool shot)
{
    FPresence p;
    const auto* move=CastChecked<UGroveMovement>(runner.GetCharacterMovement());
    const double speed=runner.GetVelocity().Size2D();
    p.Light=1.+.25*AGroveTageslauf::Helligkeit(&runner);p.Self=&runner;p.At=runner.GetActorLocation();p.Wind=wind;p.Shot=shot;
    p.Motion=runner.GetVelocity().GetClampedToMaxSize2D(1800);p.Motion.Z=0;
    p.Low=runner.IsCrouched() && !move->Sliding;
    p.Height=p.Low?100.:180.;
    p.Feet=p.At-FVector(0,0,runner.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    if(move->Sliding)p.Loud=1500.;
    else if(move->IsMovingOnGround() || move->WallRunning)p.Loud=runner.StepNoise;
    else if(move->OnWall())p.Loud=speed>40.?500.:0.;
    if(runner.TouchTime>0. && runner.LastDrop>150.)p.Loud=FMath::Max(p.Loud,FMath::Min(2800.,600.+2.4*runner.LastDrop));
    return p;
}

void FThicket::Build(UWorld* world)
{
    Ready=true;Cells.Reset();Count=0;
    for(TActorIterator<AActor> it(world);it;++it)
    {
        TInlineComponentArray<UInstancedStaticMeshComponent*> parts(*it);
        for(const auto* part:parts)
        {
            const auto* mesh=part->GetStaticMesh().Get();
            if(!mesh)continue;
            const FString name=mesh->GetName();
            if(!name.StartsWith(TEXT("fern")) && !name.StartsWith(TEXT("nettle")) && !name.StartsWith(TEXT("Busch")) && !name.StartsWith(TEXT("Gras")))continue;
            const FBox box=mesh->GetBoundingBox();
            const double wide=.25*(box.GetSize().X+box.GetSize().Y);
            for(int32 i=0;i<part->GetInstanceCount();++i)
            {
                FTransform at;
                if(!part->GetInstanceTransform(i,at,true))continue;
                const double s=at.GetScale3D().Z;
                const FVector p=at.GetLocation();
                if(box.Max.Z*s<45.)continue;
                Cells.FindOrAdd(CellOf(p.X,p.Y)).Add({FVector3f(p),float(wide*s*.8),float(box.Max.Z*s*.9)});
                ++Count;
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("SINNE Deckung aus %d Pflanzen"),Count);
}

double FThicket::Cover(const FVector& feet,double height,const FVector& eye) const
{
    const FVector to=eye-feet;
    const double distance=to.Size2D();
    if(!Count || distance<130.)return 0.;
    // Only plants close to the hunter hide him. The line runs from his chest to the eye.
    const double reach=FMath::Min(520.,distance-100.);
    const FVector2D from(feet),dir=FVector2D(to)/distance;
    const double chest=feet.Z+height*.62;
    const FIntPoint a=CellOf(FMath::Min(from.X,from.X+dir.X*reach)-150.,FMath::Min(from.Y,from.Y+dir.Y*reach)-150.);
    const FIntPoint b=CellOf(FMath::Max(from.X,from.X+dir.X*reach)+150.,FMath::Max(from.Y,from.Y+dir.Y*reach)+150.);
    double open=1.;
    for(int x=a.X;x<=b.X;++x)for(int y=a.Y;y<=b.Y;++y)
        if(const auto* plants=Cells.Find({x,y}))for(const auto& plant:*plants)
        {
            const FVector2D off=FVector2D(plant.Foot.X,plant.Foot.Y)-from;
            const double along=FMath::Clamp(off.Dot(dir),0.,reach);
            if((off-dir*along).SizeSquared()>FMath::Square(double(plant.Radius)))continue;
            const double line=chest+(eye.Z-chest)*along/distance;
            open*=1.-.5*FMath::Clamp((plant.Foot.Z+plant.Height-line+35.)/70.,0.,1.);
        }
    return 1.-open;
}

void FSenses::Sound(const FVector& ear,const FVector& at,double reach,const FSenseTraits& traits)
{
    const double d=FVector::Dist(ear,at);
    if(Mood==EMood::Alarm || d>reach*traits.Hearing)return;
    if(d<280.){Startle(at);return;}
    Focus=at;Lost=0;Suspicion=FMath::Max(Suspicion,.62);
}

void FSenses::Update(UWorld* world,const FPresence& hunter,const FThicket& plants,const FVector& eye,double facing,const FSenseTraits& traits,double dt,double busy,bool hold)
{
    const FVector to=hunter.At-eye;
    const double d=to.Size();
    const bool alarm=Mood==EMood::Alarm,keen=alarm || Wary>0. || Attentive();
    Wary=FMath::Max(0.,Wary-dt);Age+=dt;
    Sees=Hears=Smells=false;
    double gain=0.,limit=0.;

    // Sight: angle, distance, posture, movement, undergrowth and trunks in between.
    const double angle=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FRotator(0,facing,0).Vector().Dot(to.GetSafeNormal2D()),-1.,1.)));
    if(angle<traits.Edge || (alarm && d<1200.))
    {
        const double speed=hunter.Motion.Size2D();
        double reach=traits.Sight*hunter.Light*(hunter.Low?.55:1.)*(speed<40.?.6:speed<700.?.85+.15*speed/700.:1.25);
        reach*=(angle<traits.Focus?1.:.55)*(1.-.5*busy)*(alarm?1.6:keen?1.25:1.);
        if(d<reach)
        {
            const FVector feet=hunter.Feet;
            Hidden=plants.Cover(feet,hunter.Height,eye);
            reach*=1.-.85*Hidden;
            FCollisionQueryParams query(SCENE_QUERY_STAT(AnimalSight),false,hunter.Self);
            if(d<reach && !world->LineTraceTestByChannel(eye,feet+FVector(0,0,hunter.Height*.8),ECC_Visibility,query))
            {
                Sees=true;limit=1.;
                gain=.35+3.2*FMath::Square(1.-d/reach);
                if(d<360.)gain=FMath::Max(gain,4.);
            }
        }
    }
    // Hearing: works through leaves and trunks, but only tells the rough direction.
    const double carry=hunter.Loud*traits.Hearing*(alarm?1.2:1.);
    if(d<carry)
    {
        const double near=1.-d/carry;
        Hears=true;gain=FMath::Max(gain,.45+3.*near);
        limit=FMath::Max(limit,near>.45?1.:.85);
    }
    // Scent travels with the wind. Up on the branches most of it blows over the animal.
    if(d<traits.Smell && (eye-hunter.At).GetSafeNormal2D().Dot(hunter.Wind)>.74)
    {
        const double high=to.Z>450.?.3:1.,near=(1.-d/traits.Smell)*high;
        if(near>.05){Smells=true;gain=FMath::Max(gain,.16+.5*near);limit=FMath::Max(limit,d<450.?1.:.75);}
    }
    if(d<150.){Sees=true;gain=8.;limit=1.;}
    if(hunter.Shot && d<3250.*traits.Hearing){Hears=true;gain=FMath::Max(gain,.7/FMath::Max(dt,.001));limit=FMath::Max(limit,d<1500.?1.:.9);}

    const bool sign=gain>0.;
    if(sign)
    {
        Lost=0.;
        const bool vague=!Sees && !hunter.Shot;
        // Heard or smelled only: the guess is off to one side by up to a sixth of the distance.
        Focus=hunter.At+(vague?to.GetSafeNormal2D().Cross(FVector::UpVector)*(d*.16*FMath::Sin(eye.X*.003+Age*.7)):FVector::ZeroVector);
        if(Suspicion<limit)Suspicion=FMath::Min(limit,Suspicion+gain*traits.Nerve*(Wary>0.?1.6:1.)*dt);
    }
    else
    {
        Lost+=dt;
        if(Lost>1.6)Suspicion=FMath::Max(0.,Suspicion-dt*.16);
    }

    if(alarm)
    {
        Suspicion=1.;
        if(!hold && ((Lost>traits.Patience && d>traits.Safe) || Lost>traits.Patience*2.4))
        {
            Suspicion=.45;Wary=40.;Enter(EMood::Check,traits.LookBack);
        }
        return;
    }
    Clock-=dt;
    if(Suspicion>=1.){Enter(EMood::Alarm);return;}
    switch(Mood)
    {
    case EMood::Calm:
        if(Suspicion>.28)Enter(EMood::Listen,2.2);
        break;
    case EMood::Listen:
        if(Suspicion>.6 && Age>.7)Enter(EMood::Search,6.5);
        else if(Clock<=0. && Suspicion<.22)Enter(EMood::Calm);
        break;
    case EMood::Search:
        if(Clock<=0. && Suspicion<.55)Enter(Suspicion<.28?EMood::Calm:EMood::Listen,2.2);
        break;
    case EMood::Check:
        if(Suspicion>.6 && Age>1.)Enter(EMood::Search,6.5);
        else if(Clock<=0.){Suspicion=FMath::Min(Suspicion,.2);Enter(EMood::Calm);}
        break;
    default:break;
    }
}