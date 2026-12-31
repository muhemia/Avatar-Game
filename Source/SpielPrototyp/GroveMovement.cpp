#include "GroveMovement.h"

#include "Engine/World.h"
#include "GroveGameMode.h"
#include "GroveParkour.h"
#include "GameFramework/Character.h"
#include "Components/SceneComponent.h"

namespace
{
bool Obstructed(UWorld* world, const AActor* owner, const FVector& centre, const FVector& anchor)
{
    // Leave room for the mount itself inside the supporting branch.
    const FVector start=centre+FVector::UpVector*82.;
    const FVector end=anchor+(start-anchor).GetSafeNormal()*75.;
    return world->LineTraceTestByChannel(start,end,ECC_Visibility,
        FCollisionQueryParams(SCENE_QUERY_STAT(GrabVine),false,owner));
}
}

int32 UGroveMovement::ReachableVine(FVector Facing) const
{
    if ((!IsFalling() && !IsMovingOnGround() && !OnWall()) || IsCrouching() || GetWorld()->GetTimeSeconds() < NextGripTime)
        return INDEX_NONE;

    auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    if(!game)return INDEX_NONE;
    const FVector Here = UpdatedComponent->GetComponentLocation();
    const FVector Wish=Acceleration.GetSafeNormal2D();
    const FVector Travel = Velocity.Size2D()>180. ? Velocity.GetSafeNormal2D() : Facing.GetSafeNormal2D();
    double best=1.e10;
    int32 selected=INDEX_NONE;
    for (int32 I = 0; I < game->Anchors.Num(); ++I)
    {
        if(I==Vine && GetWorld()->GetTimeSeconds()<RetraceTime)continue;
        const auto& rope=game->Anchors[I];
        const FVector ToVine = rope.Top - Here;
        if(ToVine.SizeSquared2D()>280000.)continue;
        const double Ahead = ToVine.Dot(Travel);
        const double side=ToVine.Cross(Travel).Z;
        GroveMotion::Swing Test;
        if(!Test.Catch(Ahead,side,Here.Z,Velocity.Size2D(),rope.Top.Z,rope.Length))continue;
        const auto dir=ToVine.GetSafeNormal2D();
        const double cost=GroveMotion::VineCost(Ahead,side,dir.Dot(Facing),dir.Dot(Wish));
        if(cost>=best || Obstructed(GetWorld(),CharacterOwner,Here,rope.Top))continue;
        best=cost;
        selected=I;
    }
    return selected;
}

bool UGroveMovement::TryGrab(FVector Facing)
{
    const int32 Target=ReachableVine(Facing);
    if(Target==INDEX_NONE) return false;
    Vine=Target;
    Arc={};
    Climb=Pump=Turn=0.;
    Axis=Velocity.Size2D()>180. ? Velocity.GetSafeNormal2D() : Facing.GetSafeNormal2D();
    const auto& rope=GetWorld()->GetAuthGameMode<AGroveGameMode>()->Anchors[Vine];
    Pivot=rope.Top;
    LeaveWall();
    const FVector Here=UpdatedComponent->GetComponentLocation();
    const double Ahead=(Pivot-Here).Dot(Axis);
    SideOffset=Here+Axis*Ahead-Pivot;
    SideOffset.Z=0.;
    Arc.Catch(Ahead,SideOffset.Size(),Here.Z,Velocity.Size2D(),Pivot.Z,rope.Length);
    SetMovementMode(MOVE_Custom,0);
    return true;
}

// Steering along a clean line changes direction without spending sprint speed.
// Let Unreal handle real contacts, braking, reverse input and rest starts.
FRotator UGroveMovement::ComputeOrientToMovementRotation(const FRotator& current, float dt, FRotator& delta) const
{
    if(IsMovingOnGround() && Velocity.Size2D()>GroveMotion::Run)
        return Velocity.GetSafeNormal2D().Rotation();
    return Super::ComputeOrientToMovementRotation(current,dt,delta);
}

void UGroveMovement::CalcVelocity(float dt,float friction,bool fluid,float braking)
{
    const FVector goal=Acceleration.GetSafeNormal2D();
    const double speed=Velocity.Size2D();
    const bool floor=IsMovingOnGround();
    if(!fluid && IsFalling() && (WallRunning || goal.IsZero())) return;
    if(floor && goal.IsZero() && !fluid)
    {
        const double next=GroveMotion::Brake(speed,Inertia(),dt);
        if(speed>0.){Velocity.X*=next/speed;Velocity.Y*=next/speed;}
        return;
    }
    if((!floor && !IsFalling()) || fluid || goal.IsZero() || speed<10.)
    {
        Super::CalcVelocity(dt,friction,fluid,braking);
        return;
    }
    const FVector dir=Velocity.GetSafeNormal2D();
    const double along=dir.Dot(goal);
    if(along<GroveMotion::ReverseDot)
    {
        Super::CalcVelocity(dt,friction,fluid,braking);
        return;
    }
    const auto step=GroveMotion::Steer(speed,GetMaxSpeed(),atan2(dir.Cross(goal).Z,along),
                                      Inertia(),floor,Sliding,braking,dt);
    const double limit=GetMaxSpeed();
    const double pace=floor && !Sliding && Antritt>0. && step.speed>=GroveMotion::Run && step.speed<limit?FMath::Min(limit,step.speed+Antritt*dt):step.speed;
    const FVector out=FQuat(FVector::UpVector,step.angle).RotateVector(dir)*pace;
    Velocity.X=out.X; Velocity.Y=out.Y;
}

void UGroveMovement::LetGo(bool drop,bool upward)
{
    if (!Swinging()) return;
    const auto Exit = Arc.Release(upward);
    if(!drop)
    {
        const FVector launch=FQuat(FVector::UpVector,Turn*.32).RotateVector(Axis);
        Velocity=launch*Exit.x+FVector::UpVector*Exit.y;
    }
    else Velocity*=.24;
    NextGripTime = GetWorld()->GetTimeSeconds() + .34;
    RetraceTime = GetWorld()->GetTimeSeconds() + .82;
    SetMovementMode(MOVE_Falling);
}

void UGroveMovement::PhysCustom(float DeltaSeconds, int32 Iterations)
{
    if(OnWall()){PhysClimbing(DeltaSeconds);return;}
    const auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    if(!game || !game->Anchors.IsValidIndex(Vine) || game->Anchors[Vine].Length<=0.)
    {
        LetGo(true);
        StartNewPhysics(DeltaSeconds,Iterations+1);
        return;
    }
    // Sweep each short arc segment even on slow frames. A blocked swing
    // stops at the obstacle. Keep the grip until the player lets go.
    double Remaining = DeltaSeconds;
    while (Remaining > UE_SMALL_NUMBER && Swinging())
    {
        const double Dt = FMath::Min(Remaining, GroveMotion::SimulationStep);
        Remaining -= Dt;
        const auto old=Arc;
        const auto axis=Axis;
        Arc.Step(Dt,Pump,Climb);
        Axis=FQuat(FVector::UpVector,Turn*Dt*1.57).RotateVector(Axis);
        const double S = FMath::Sin(Arc.angle), C = FMath::Cos(Arc.angle);
        SideOffset *= FMath::Exp(-5.*Dt);
        const FVector Target = Pivot + SideOffset + (Axis * S - FVector::UpVector * C) * Arc.radius;
        Velocity = (Axis * C + FVector::UpVector * S) * Arc.speed;
        FHitResult Hit;
        const bool snag=Obstructed(GetWorld(),CharacterOwner,Target,Pivot);
        if(!snag)
            SafeMoveUpdatedComponent(Target - UpdatedComponent->GetComponentLocation(),
                Axis.ToOrientationQuat(), true, Hit);
        if (snag || Hit.bBlockingHit)
        {
            // A partial sweep still moves the capsule. Rebase the arc on
            // that contact, so turning or reeling in never snaps it back.
            const FVector actual=UpdatedComponent->GetComponentLocation()-Pivot;
            Arc=old;
            Axis=axis;
            const double along=actual.Dot(Axis);
            Arc.radius=std::hypot(along,actual.Z);
            Arc.angle=FMath::Atan2(along,-actual.Z);
            SideOffset=FVector(actual.X,actual.Y,0.)-Axis*along;
            Arc.speed=0.;
            Arc.entry=FMath::Min(Arc.entry,GroveMotion::Run);
            Velocity=FVector::ZeroVector;
        }

    }
    if (Remaining > UE_SMALL_NUMBER)
        StartNewPhysics(float(Remaining), Iterations + 1);
}

void UGroveMovement::LeaveWall()
{
    WallRunning=false;
    GravityScale=float(GroveMotion::GravityScale);
    WallAge=0.;
}

bool UGroveMovement::FollowWall(FVector Wish,bool Sprinting,FVector Excluded,double Dt)
{
    // Stay in swept falling physics. Only gravity and the planar tangent change.
    if(!IsFalling() || !Sprinting || Wish.IsNearlyZero() || WallAge>=WallLimit)
        return false;
    const FVector p=UpdatedComponent->GetComponentLocation();
    const FVector travel=Velocity.GetSafeNormal2D();
    const double speed=Velocity.Size2D();
    const FVector right(-travel.Y,travel.X,0.);
    const FCollisionQueryParams query(SCENE_QUERY_STAT(WallStride),false,CharacterOwner);
    // Do not catch a runner who is already settling onto the ground.
    if(GetWorld()->LineTraceTestByChannel(p,p-FVector::UpVector*148.,ECC_Visibility,query))
        return false;
    for(double side:{1.,-1.})
    {
        const FVector probe=WallRunning ? -WallNormal : side*right;
        FHitResult hit;
        if(!GetWorld()->SweepSingleByChannel(hit,p,p+probe*88.,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeSphere(10.f),query) || hit.GetComponent()->ComponentHasTag(TEXT("NoWallRun")) || FMath::Abs(hit.ImpactNormal.Z)>.15)continue;
        const FVector n=hit.ImpactNormal.GetSafeNormal2D();
        if(n.Dot(Excluded)>.78 || (WallRunning && n.Dot(WallNormal)<.92))continue;
        const FVector tangent=FVector::VectorPlaneProject(travel,n).GetSafeNormal2D();
        const bool transfer=n.Dot(Excluded)<-.75;
        const double inward=-n.Dot(travel);
        if(!Parkour::CanRun(speed,inward,tangent.Dot(Wish),Velocity.Z,Sprinting,transfer)
            || Wish.Dot(n)>.46) continue;
        // A second sample rejects thin posts, outer corners and single-point contacts.
        FHitResult ahead;
        const FVector next=p+tangent*55.;
        if(!GetWorld()->LineTraceSingleByChannel(ahead,next,next-n*105.,ECC_Visibility,query)
            || ahead.ImpactNormal.Dot(n)<.93)continue;
        if(!WallRunning)
        {
            Velocity.Z=FMath::Min(115.,Velocity.Z);
            WallSide=right.Dot(n)<0.?1.:-1.;
        }
        WallRunning=true;
        WallNormal=n;
        WallAge+=Dt;
        GravityScale=float(GroveMotion::GravityScale*Parkour::WallGravity);
        const double gap=(p-hit.ImpactPoint).Dot(n);
        const double pull=FMath::Clamp((gap-44.)*12.,0.,245.);
        Velocity=tangent*FMath::Sqrt(speed*speed-pull*pull)-n*pull+FVector::UpVector*Velocity.Z;
        return true;
    }
    return false;
}
