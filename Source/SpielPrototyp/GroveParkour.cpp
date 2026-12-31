#include "GroveParkour.h"
#include "GroveRunner.h"
#include "GroveMovement.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"

void AGroveRunner::StartTrick(int32 Kind,double Duration,double Sign)
{
    Trick=Kind;
    RollLength=RollTime=Duration;
    RollSign=Sign;
}

void AGroveRunner::Earn(Parkour::Link Kind)
{
    auto* move=GetCharacterMovement();
    const double speed=move->Velocity.Size2D();
    const double earned=Rhythm.Earn(Kind,speed);
    const double next=Rules.RewardScale==1.?earned:FMath::Min(GroveMotion::Peak,speed+(earned-speed)*Rules.RewardScale);
    if(next<=speed) return;
    move->Velocity.X*=next/speed;
    move->Velocity.Y*=next/speed;
    move->MaxWalkSpeed=FMath::Max(move->MaxWalkSpeed,float(next));
}

void AGroveRunner::Landed(const FHitResult& Hit)
{
    auto* move=CastChecked<UGroveMovement>(GetCharacterMovement());
    const double impact=-move->Velocity.Z;
    LastDrop=FMath::Max(0.,FallStart-GetActorLocation().Z);
    HighLanding=Parkour::RollLanding(LastDrop,impact);
    move->GripWall={};
    TouchTime=impact>420.?.84:0.;
    LandPending=true;
    FallStart=GetActorLocation().Z;
    move->LeaveWall();
    Flight={};
    UsedWall=LastNormal=FVector::ZeroVector;
    LastGrip=INDEX_NONE;
    RollTime=0.;
    if(HighLanding && !Aiming && SlideBuffer<=0.)StartTrick(Parkour::Roll,.425,Lead);
    Super::Landed(Hit);
}

void AGroveRunner::UpdateParkour(UGroveMovement& Move,const FVector& Wish,bool Sprinting,double Dt)
{
    Intent=Wish;
    const double speed=Move.Velocity.Size2D();
    const double alignment=Wish.Dot(Move.Velocity.GetSafeNormal2D());
    Rhythm.Tick(Dt,speed,!Move.Swinging() && (!Move.OnWall() || Move.GripWall.Age>.68) && (speed<450. || alignment<-.45));
    ClimbBuffer-=Dt;
    TouchTime-=Dt;
    const FVector p=GetActorLocation();
    if(Move.OnWall() || Move.Swinging()) FallStart=p.Z;
    if(Move.IsMovingOnGround())
    {
        Flight={};
        UsedWall=FVector::ZeroVector;
        FallStart=p.Z;
        if(!Rhythm.count && speed>GroveMotion::Sprint && !Move.Sliding)
        {
            const double slow=FMath::Max(GroveMotion::Sprint,speed-112.*Dt);
            Move.Velocity.X*=slow/speed;
            Move.Velocity.Y*=slow/speed;
        }
        if(Move.Sliding && !SlideEarned)
            SlideEarned=GetWorld()->LineTraceTestByChannel(p,p+FVector::UpVector*148.,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(SlideGate),false,this));
    }
    ApproachFloor=0.;
    if(Move.IsFalling())
    {
        FallStart=FMath::Max(FallStart,p.Z);
        if(Move.Velocity.Z< -340.)
        {
            FHitResult ground;
            if(GetWorld()->LineTraceSingleByChannel(ground,p,p-FVector::UpVector*340.,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(Anticipate),false,this)))
                ApproachFloor=1.-GroveMotion::Smooth(110.,300.,ground.Distance);
        }
    }
    const bool running=Move.WallRunning;
    if(Flight.CanKick() && KickCooldown<=0. && Move.FollowWall(Wish,Sprinting,UsedWall,Dt))
    {
        if(!running) RunPaid=false;
        if(!RunPaid && Move.WallAge>=.32)
        {
            Earn(LastNormal.Dot(Move.WallNormal)<-.75?Parkour::Link::Transfer:Parkour::Link::Wall);
            RunPaid=true;
        }
    }
    else if(running)
    {
        UsedWall=Move.WallNormal;
        Move.LeaveWall();
    }
}
