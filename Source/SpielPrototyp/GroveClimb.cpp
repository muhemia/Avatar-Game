#include "GroveClimb.h"
#include "GroveMovement.h"
#include "GroveParkour.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/Character.h"
#include "Engine/World.h"

namespace
{
using V=FVector;
const V Up=V::UpVector;
struct FSurfaceProbe
{
    UWorld* World;
    FCollisionQueryParams Query;
    FCollisionShape Body;
    double Half,Radius;
    explicit FSurfaceProbe(ACharacter* owner)
      :World(owner->GetWorld()), Query(SCENE_QUERY_STAT(Climb),false,owner),
       Body(owner->GetCapsuleComponent()->GetCollisionShape()),
       Half(owner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()),
       Radius(owner->GetCapsuleComponent()->GetScaledCapsuleRadius()) {}

    bool Face(const V& p,V dir,double distance,FHitResult& hit) const
    {
        if(!World->LineTraceSingleByChannel(hit,p,p+dir*distance,ECC_Visibility,Query)) return false;
        const auto* part=hit.GetComponent();
        return part && part->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Block &&
            !part->ComponentHasTag(TEXT("NoClimb")) && FMath::Abs(hit.ImpactNormal.Z)<.44 &&
            hit.ImpactNormal.Dot(dir)<-.53;
    }
    bool Clear(const V& from,const V& to) const
    {
        return !World->SweepTestByChannel(from,to,FQuat::Identity,ECC_Pawn,Body,Query)
            && !World->OverlapBlockingTestByChannel(to,FQuat::Identity,ECC_Pawn,Body,Query);
    }
    bool Top(const V& here,const FHitResult& wall,FClimbState& grip) const
    {
        const V n=grip.Normal;
        V sample=wall.ImpactPoint-n*(Radius+16.);
        sample.Z=here.Z+121.;
        FHitResult lip;
        if(!World->LineTraceSingleByChannel(lip,sample,sample-Up*(Half+90.),ECC_Visibility,Query)
            || lip.ImpactNormal.Z<.78 || lip.ImpactPoint.Z<here.Z-Half+41.
            || !lip.GetComponent() || lip.GetComponent()->GetCollisionResponseToChannel(ECC_Pawn)!=ECR_Block
            || lip.GetComponent()->ComponentHasTag(TEXT("NoMantle"))) return false;
        const V goal=lip.ImpactPoint+Up*(Half+4.);
        const V corner(here.X,here.Y,goal.Z);
        // The forward sweep needs a small safety margin at the side of a roof.
        if(!Clear(here,corner) || !Clear(corner,goal) ||
            World->SweepTestByChannel(corner,goal,FQuat::Identity,ECC_Pawn,
                FCollisionShape::MakeCapsule(Radius+2.f,Half+1.f),Query)) return false;
        grip.Corner=corner;
        grip.Goal=goal;
        grip.Low=goal.Z-here.Z<128.;
        return true;
    }
};
}

bool UGroveMovement::CatchWall(FVector Forward,bool Boost,double Approach)
{
    if(OnWall() || Swinging() || Sliding || IsCrouching() || Velocity.Z < -2380.)return false;
    const V p=UpdatedComponent->GetComponentLocation();
    const FSurfaceProbe probe(CharacterOwner);
    FHitResult wall;
    bool found=false;
    const V look=WallRunning?-WallNormal:Forward;
    for(double angle:{0.,-27.,27.,-58.,58.})
    {
        const V dir=look.RotateAngleAxis(angle,Up);
        for(double h:{0.,60.,-52.,-63.})
            if(probe.Face(p+h*Up,dir,140.,wall)){found=true;break;}
        if(found) break;
    }
    if(!found)return false;
    if(GripWall.Spent && Velocity.Z>0. && GripWall.Normal.Dot(wall.ImpactNormal)>.8)return false;
    const bool spent=GripWall.Spent;
    GripWall={};
    auto& g=GripWall;
    g.Spent=spent;
    g.Normal=wall.ImpactNormal.GetSafeNormal2D();
    g.Carry=FMath::Clamp(Approach,0.,GroveMotion::Peak);
    g.Edge=probe.Top(p,wall,g);
    const double lift=Boost && !spent && Forward.Dot(g.Normal)<-.72 ? Parkour::RiseHeight(g.Carry):0.;
    if(g.Edge)g.Mode=FClimbState::Ledge;
    else if(lift>0.)
    {
        g.Spent=true;
        g.Mode=FClimbState::Rise;
        g.RiseLeft=lift;
    }
    LeaveWall();
    StopMovementImmediately();
    ClearAccumulatedForces();
    SetMovementMode(MOVE_Custom,g.Mode);
    return true;
}

void UGroveMovement::ExitWall(bool JumpOff)
{
    auto& g=GripWall;
    const V across=g.Normal.Cross(Up);
    const V axis=(g.Normal+across*g.Side*1.35).GetSafeNormal();
    SetMovementMode(MOVE_Falling);
    Velocity=JumpOff?axis*FMath::Clamp(g.Carry*.76,1100.,1850.)+Up*GroveMotion::JumpSpeed:
        g.Normal*85.-Up*125.;
    g.Edge=g.Over=false;
    g.Spent=true;
}

void UGroveMovement::PhysClimbing(float DeltaSeconds)
{
    auto& g=GripWall;
    const FSurfaceProbe probe(CharacterOwner);
    double remaining=DeltaSeconds;
    while(remaining>UE_SMALL_NUMBER && OnWall())
    {
        const double dt=FMath::Min(remaining,GroveMotion::SimulationStep);
        remaining-=dt;
        const V p=UpdatedComponent->GetComponentLocation();
        auto sweep=[&](V d)
        {
            FHitResult hit;
            SafeMoveUpdatedComponent(d,(-g.Normal).ToOrientationQuat(),true,hit);
            // A ceiling should stop ascent without also stopping a traverse.
            // At a bend in a trunk the lower hemisphere can still touch the old face.
            if(hit.bBlockingHit && g.Mode!=FClimbState::Pull)
            {
                const V rest=d*(1.-hit.Time);
                if(FMath::Abs(hit.Normal.Z)>.6)
                {
                    if(!rest.IsNearlyZero())SafeMoveUpdatedComponent(V(rest.X,rest.Y,0.),(-g.Normal).ToOrientationQuat(),true,hit);
                }
                else if(FMath::Abs(rest.Z)>.01)
                {
                    const V slide=V::VectorPlaneProject(Up*rest.Z,hit.Normal);
                    SafeMoveUpdatedComponent(slide+g.Normal*.25,(-g.Normal).ToOrientationQuat(),true,hit);
                }
            }
            Velocity=(UpdatedComponent->GetComponentLocation()-p)/dt;
            return !hit.bBlockingHit;
        };
        g.Age+=dt;
        if(g.Age>.45 && g.Mode!=FClimbState::Pull)g.Carry*=std::exp(-2.2*dt);
        if(g.Mode==FClimbState::Pull)
        {
            const V goal=g.Over?g.Goal:g.Corner;
            const double rate=g.Low?FMath::Max(1180.,g.Carry):880.;
            if(!sweep((goal-p).GetClampedToMaxSize(dt*rate))){ExitWall(false);break;}
            if((goal-UpdatedComponent->GetComponentLocation()).Size()<.1)
            {
                if(!g.Over){g.Over=true;g.Progress=.55;continue;}
                SetMovementMode(MOVE_Falling);
                Velocity=-g.Normal*(g.Up>0.?FMath::Max(380.,g.Carry*(g.Low?.97:.72)):0.);
                g.Edge=false;
                break;
            }
            g.Progress=FMath::Min(g.Over?.99:.54,g.Progress+dt*(g.Over?3.:2.4));
            continue;
        }
        const V side=g.Normal.Cross(Up);
        const bool rush=g.Mode==FClimbState::Rise;
        const double scale=FMath::Max(1.,std::hypot(g.Up,g.Side));
        double dz=dt*(rush?FMath::Min(1250.,680.+2.*g.RiseLeft):g.Up*ClimbRate/scale);
        const V along=side*g.Side*dt*(rush?170.:322.)/scale;
        FHitResult wall;
        bool found=false;
        for(double h:{0.,-51.,-65.,-90.,45.})
            if(probe.Face(p+along+Up*h,-g.Normal,148.,wall)){found=true;break;}
        if(!found)
        {
            Velocity=V::ZeroVector;
            g.Lost+=dt;
            if(g.Lost>.08)ExitWall(false);
            continue;
        }
        g.Lost=0.;
        const V normal=wall.ImpactNormal;
        g.Normal=normal.GetSafeNormal2D();
        const double gap=(p+along-wall.ImpactPoint).Dot(normal);
        // Keep both hemispheres clear on leaning surfaces.
        const double stand=probe.Radius+6.+(probe.Half-probe.Radius)*FMath::Abs(normal.Z);
        const double correction=(stand-gap-normal.Z*dz)/FMath::Max(.8,normal.Size2D());
        const V inward=g.Normal*FMath::Clamp(correction,-940.*dt,940.*dt);
        g.Edge=probe.Top(p,wall,g);
        if(g.Edge && g.Up>=0.)
        {
            g.Mode=FClimbState::Ledge;
            if(g.Up>.1 && gap<stand+18.)
            {
                g.Mode=FClimbState::Pull;
                g.Progress=0.;
                g.Over=false;
                Velocity=V::ZeroVector;
                continue;
            }
            const double lip=g.Goal.Z-probe.Half-4.;
            dz=g.Low?0.:FMath::Clamp(lip-94.-p.Z,-345.*dt,345.*dt);
        }
        else if(rush)
        {
            g.RiseLeft-=dz;
            if(g.RiseLeft<=0. || g.Up<0.)g.Mode=FClimbState::Hold;
        }
        else g.Mode=FClimbState::Hold;
        // Do not climb past the last handhold into empty space when the landing is blocked.
        if(!g.Edge && wall.ImpactPoint.Z<p.Z-40.)dz=FMath::Min(0.,dz);
        if(!sweep(along+inward+Up*dz))
        {
            if(g.Up<0. && GetWorld()->LineTraceTestByChannel(p,p-Up*(probe.Half+7.),ECC_Visibility,probe.Query)){ExitWall(false);break;}
            if(rush)g.Mode=FClimbState::Hold;
        }
    }
}
