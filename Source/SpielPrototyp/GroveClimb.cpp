#include "GroveClimb.h"
#include "GroveMovement.h"
#include "GroveParkour.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "Engine/World.h"

namespace
{
using V=FVector;
const V Up=V::UpVector;
// Steepest ground the runner can stand on, as cosine. Must match the walkable floor of the movement.
constexpr double Foothold=.708;
struct FSurfaceProbe
{
    UWorld* World;
    FCollisionQueryParams Query;
    FCollisionShape Body;
    double Half,Radius;
    bool Hooks;
    explicit FSurfaceProbe(ACharacter* owner)
      :World(owner->GetWorld()), Query(SCENE_QUERY_STAT(Climb),false,owner),
       Body(owner->GetCapsuleComponent()->GetCollisionShape()),
       Half(owner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()),
       Radius(owner->GetCapsuleComponent()->GetScaledCapsuleRadius()),
       Hooks(CastChecked<UGroveMovement>(owner->GetCharacterMovement())->Krallen) {}

    bool Face(const V& p,V dir,double distance,FHitResult& hit) const
    {
        if(!World->LineTraceSingleByChannel(hit,p,p+dir*distance,ECC_Visibility,Query)) return false;
        const auto* part=hit.GetComponent();
        return part && part->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Block &&
            !part->ComponentHasTag(TEXT("NoClimb")) &&
            (Hooks?hit.ImpactNormal.Z<Foothold && hit.ImpactNormal.Z>-.62 && hit.ImpactNormal.GetSafeNormal2D().Dot(dir)<-.42:
                FMath::Abs(hit.ImpactNormal.Z)<.44 && hit.ImpactNormal.Dot(dir)<-.53);
    }
    // Distance of the upright capsule from a face when it just touches it, plus some room.
    double Stand(const V& normal) const {return Radius+6.+(Half-Radius)*FMath::Abs(normal.Z);}
    // The sickles reach further than the hands: nearest place above from which the climb goes on.
    bool NextHold(const V& p,FClimbState& grip,int skip) const
    {
        bool any=false;skip*=5;
        const auto slim=FCollisionShape::MakeCapsule(float(Radius-7.),float(Half-7.));
        const V n=grip.Normal,side=n.Cross(Up)*(grip.Side<-.1?-1.:1.);
        for(double up:{70.,130.,200.,280.,370.})for(double out:{0.,45.,95.,150.,210.,290.,400.})for(double across:{0.,70.,-70.,150.,-150.,250.,-250.})
        {
            const V corner=p+n*out+side*across,goal=corner+Up*up;
            // Wedged in it may already touch the rock all round, so the first bit is checked with a slimmer body.
            if(World->SweepTestByChannel(p,corner,FQuat::Identity,ECC_Pawn,slim,Query) || World->OverlapBlockingTestByChannel(corner,FQuat::Identity,ECC_Pawn,out>0. || across!=0.?Body:slim,Query)
                || World->SweepTestByChannel(corner,goal,FQuat::Identity,ECC_Pawn,out>0. || across!=0.?Body:slim,Query) || World->OverlapBlockingTestByChannel(goal,FQuat::Identity,ECC_Pawn,Body,Query))continue;
            FHitResult hold;double ahead=0.;
            bool found=Crest(goal,-n,ahead);
            for(double h:{0.,-51.,45.})if(!found)found=Face(goal+Up*h,-n,148.,hold);
            if(!found)continue;
            grip.Corner=corner;grip.Goal=goal;any=true;
            if(skip--<=0)return true;
        }
        if(any)return true;
        // Nothing above: this pocket is closed. Back out of it, down or sideways, and go on beside it.
        const double first=grip.Side<-.1 || (grip.Side<.1 && (skip/5)%2)?-1.:1.;
        for(double down:{0.,90.,190.,320.})for(double across:{260.,-260.,420.,-420.,140.,-140.,0.})for(double out:{60.,160.,300.,0.})
        {
            if(down<1. && across==0.)continue;
            const V low=p-Up*down,goal=low+n*out+n.Cross(Up)*(across*first);
            const V beside=p+n*out;
            const bool under=!World->SweepTestByChannel(p,low,FQuat::Identity,ECC_Pawn,slim,Query) && !World->SweepTestByChannel(low,goal,FQuat::Identity,ECC_Pawn,slim,Query);
            const bool away=!under && !World->SweepTestByChannel(p,beside,FQuat::Identity,ECC_Pawn,slim,Query) && !World->SweepTestByChannel(beside,goal,FQuat::Identity,ECC_Pawn,slim,Query);
            if((!under && !away) || World->OverlapBlockingTestByChannel(goal,FQuat::Identity,ECC_Pawn,Body,Query))continue;
            FHitResult hold;double ahead=0.;
            if(!Crest(goal,-n,ahead) && !Face(goal,-n,148.,hold) && !Face(goal-Up*51.,-n,148.,hold))continue;
            grip.Corner=under?low:beside;grip.Goal=goal;
            return true;
        }
        return false;
    }
    // Where the face rounds off into ground one can walk on.
    bool Crest(const V& p,const V& in,double& ahead) const
    {
        for(double d:{0.,60.,120.})
        {
            FHitResult floor;const V q=p+in*d;
            if(World->LineTraceSingleByChannel(floor,q+Up*60.,q-Up*(Half+95.),ECC_Visibility,Query) && !floor.bStartPenetrating && floor.ImpactNormal.Z>=Foothold)
            {ahead=d;return true;}
        }
        return false;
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
    g.Lean=FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(wall.ImpactNormal.Z,-1.,1.)));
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

bool UGroveMovement::LeansOn(FVector Wish,bool Slope) const
{
    if(!Krallen || Wish.IsNearlyZero())return false;
    const V p=UpdatedComponent->GetComponentLocation();
    const FSurfaceProbe probe(CharacterOwner);
    for(double h:{0.,-52.,-63.,60.})
    {
        FHitResult wall;
        if(!probe.Face(p+h*Up,Wish,150.,wall) || (Slope && wall.ImpactNormal.Z<.2))continue;
        // Trees and stones of the undergrowth only with the key.
        if(wall.GetComponent()->IsA<UInstancedStaticMeshComponent>())continue;
        if((p-wall.ImpactPoint).Dot(wall.ImpactNormal)<probe.Stand(wall.ImpactNormal)+14.)return true;
    }
    return false;
}

bool UGroveMovement::Escape(FVector Wish)
{
    if(!Krallen || OnWall() || Swinging() || Wish.IsNearlyZero())return false;
    FClimbState next;
    next.Normal=-Wish.GetSafeNormal2D();
    Tried(UpdatedComponent->GetComponentLocation().Z);
    if(!FSurfaceProbe(CharacterOwner).NextHold(UpdatedComponent->GetComponentLocation(),next,Tries))return false;
    GripWall=next;GripWall.Mode=FClimbState::Reach;
    LeaveWall();StopMovementImmediately();
    SetMovementMode(MOVE_Custom,FClimbState::Reach);
    return true;
}

bool UGroveMovement::LeapUp()
{
    auto& g=GripWall;
    if(!OnWall() || g.Mode!=FClimbState::Hold || g.Rest>0.)return false;
    g.Mode=FClimbState::Rise;g.RiseLeft=310.;g.Rest=.75;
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
            if(Krallen && g.Mode!=FClimbState::Pull)
            {
                // Broken rock: slide along every facet in the way, along the crease where two of them meet.
                V rest=d;TArray<V,TInlineAllocator<5>> planes;
                for(int i=0;i<5 && rest.SizeSquared()>1.e-6;++i)
                {
                    SafeMoveUpdatedComponent(rest,(-g.Normal).ToOrientationQuat(),true,hit);
                    if(!hit.bBlockingHit)break;
                    rest*=1.-hit.Time;
                    planes.Add(hit.Normal);
                    V next=V::VectorPlaneProject(rest,hit.Normal);
                    for(const V& n:planes)if(next.Dot(n)<-1.e-4)
                    {
                        const V crease=n.Cross(hit.Normal).GetSafeNormal();
                        next=crease*rest.Dot(crease);
                    }
                    rest=next+hit.Normal*.05;
                }
                Velocity=(UpdatedComponent->GetComponentLocation()-p)/dt;
                return Velocity.Dot(d.GetSafeNormal())*dt>.2*d.Size();
            }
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
        g.Age+=dt;g.Rest-=dt;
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
        if(g.Mode==FClimbState::Reach)
        {
            const V goal=g.Over?g.Goal:g.Corner,step=(goal-p).GetClampedToMaxSize(dt*FMath::Max(700.,1.25*ClimbRate));
            FHitResult hit;
            SafeMoveUpdatedComponent(step,(-g.Normal).ToOrientationQuat(),true,hit);
            Velocity=(UpdatedComponent->GetComponentLocation()-p)/dt;
            if(hit.bBlockingHit){g.Mode=FClimbState::Hold;g.Over=false;g.Jam=0.;}
            else if((goal-UpdatedComponent->GetComponentLocation()).Size()<.5)
            {
                if(g.Over){g.Mode=FClimbState::Hold;g.Jam=0.;}
                g.Over=!g.Over;
            }
            continue;
        }
        const V side=g.Normal.Cross(Up);
        const bool rush=g.Mode==FClimbState::Rise;
        const double scale=FMath::Max(1.,std::hypot(g.Up,g.Side));
        const double grip=Krallen?ClimbRate/425.:1.;
        double dz=dt*(rush?FMath::Min(1250.,680.+2.*g.RiseLeft):g.Up*ClimbRate/scale)*(Krallen?FMath::Cos(FMath::DegreesToRadians(g.Lean)):1.);
        const V along=side*g.Side*dt*(rush?170.:322.)*grip/scale;
        FHitResult wall;
        bool found=false;
        for(double h:{0.,-51.,-65.,-90.,45.})
            if(probe.Face(p+along+Up*h,-g.Normal,148.,wall)){found=true;break;}
        if(!found)
        {
            double ahead=0.;
            if(Krallen && probe.Crest(p,-g.Normal,ahead))
            {
                // Over the rounded edge and on without a pause.
                const double pace=FMath::Max(380.,.85*ClimbRate);
                SetMovementMode(MOVE_Falling);
                Velocity=(g.Up>=0.?-g.Normal:V::ZeroVector)*pace+along/dt*.6+Up*(ahead>0.?190.:40.);
                g.Edge=g.Over=g.Spent=false;
                break;
            }
            Velocity=V::ZeroVector;
            g.Lost+=dt;
            if(g.Lost>.08)ExitWall(false);
            continue;
        }
        g.Lost=0.;
        const V normal=wall.ImpactNormal;
        if(Krallen)
        {
            // Rough rock: turn with the face, not with every facet.
            const double k=1.-std::exp(-16.*dt);
            g.Normal=FMath::Lerp(g.Normal,normal.GetSafeNormal2D(),k).GetSafeNormal2D(1.e-4,normal.GetSafeNormal2D());
            g.Lean+=(FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(normal.Z,-1.,1.)))-g.Lean)*k;
        }
        else g.Normal=normal.GetSafeNormal2D();
        const double gap=(p+along-wall.ImpactPoint).Dot(normal);
        // Keep both hemispheres clear on leaning surfaces.
        const double stand=probe.Stand(normal);
        const double correction=(stand-gap-normal.Z*dz)/FMath::Max(Krallen?.62:.8,normal.Size2D());
        const V inward=g.Normal*FMath::Clamp(correction,-(Krallen?1700.:940.)*dt,(Krallen?1700.:940.)*dt);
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
        if(!g.Edge && wall.ImpactPoint.Z<p.Z-40. && !(Krallen && normal.Z>.12))dz=FMath::Min(0.,dz);
        if(!sweep(along+inward+Up*dz))
        {
            if(g.Up<0. && GetWorld()->LineTraceTestByChannel(p,p-Up*(probe.Half+7.),ECC_Visibility,probe.Query)){ExitWall(false);break;}
            if(rush)g.Mode=FClimbState::Hold;
        }
        if(Krallen && g.Up>.1 && !g.Edge && OnWall())
        {
            // Measured over a quarter of a second: in a cleft the body can tremble up and down without getting anywhere.
            const double z=UpdatedComponent->GetComponentLocation().Z;
            if(g.Jam<=0.)g.JamZ=z;
            g.Jam+=dt;
            const bool stuck=g.Jam>.24 && z-g.JamZ<.18*ClimbRate*g.Jam;
            if(g.Jam>.24)g.Jam=0.;
            if(stuck)
            {
                Tried(UpdatedComponent->GetComponentLocation().Z);
                const bool next=probe.NextHold(UpdatedComponent->GetComponentLocation(),g,Tries);
                UE_LOG(LogTemp,Verbose,TEXT("UMGRIFF %d versuch=%d bei %s ecke=%s ziel=%s normal=%s"),int(next),Tries,*p.ToCompactString(),*g.Corner.ToCompactString(),*g.Goal.ToCompactString(),*g.Normal.ToCompactString());
                if(next){g.Mode=FClimbState::Reach;g.Over=false;}
                else if(Tries>7){Tries=0;ExitWall(false);}  // no way on at all: let go instead of hanging there
            }
        }
    }
}
