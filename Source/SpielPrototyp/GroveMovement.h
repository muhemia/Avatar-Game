#pragma once

#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GroveMotion.h"
#include "GroveClimb.h"
#include "GroveMovement.generated.h"

UCLASS()
class UGroveMovement : public UCharacterMovementComponent
{
    GENERATED_BODY()

public:
    double WallLimit=1.16,ClimbRate=425;
    // Sickles hold on every face too steep to walk on, not only on upright ones. See Held::FHeld::Krallen.
    bool Krallen=false;
    bool LeansOn(FVector Wish,bool Slope) const;  // pressed against such a face. Slope: upright walls do not count.
    bool LeapUp();
    // Reaches that did not lead higher. Each one makes the next choice go for a hold further away.
    int32 Tries=0;double TriedFrom=-1.e9;
    void Tried(double Height){if(Height>TriedFrom+140. || Height<TriedFrom-400.)Tries=0;else ++Tries;if(!Tries)TriedFrom=Height;}
    bool Escape(FVector Wish);  // wedged below an overhang: pull up round it
    // Own sprint of this hunter and his extra push on the way there, see GroveHeld.h.
    double Spitze=GroveMotion::Sprint,Antritt=0.;
    FClimbState GripWall;
    void PhysClimbing(float DeltaSeconds);
    bool OnWall() const { return MovementMode==MOVE_Custom && CustomMovementMode>=1; }
    bool CatchWall(FVector Forward, bool Boost, double Approach);
    void ExitWall(bool JumpOff);
    bool Training=false, WallRunning=false;
    FVector WallNormal=FVector::ZeroVector;
    double WallAge=0., WallSide=0.;
    void LeaveWall();
    bool FollowWall(FVector Wish, bool Sprinting, FVector Excluded, double Dt);
    int32 ReachableVine(FVector Facing) const;
    bool TryGrab(FVector Facing);
    void ResetGrip()
    {
        NextGripTime=RetraceTime=Climb=Pump=Turn=0.;
        Vine=INDEX_NONE;
        Arc={};
        Axis=Pivot=SideOffset=FVector::ZeroVector;
    }
    void LetGo(bool drop=false,bool upward=false);
    double Pump=0.,Climb=0.,Turn=0.;
    double Angle() const { return Arc.angle; }
    double Stored() const { return Arc.entry; }
    double HangSeconds() const { return Arc.elapsed; }
    int32 MomentumMode=1;
    double Inertia() const { return MomentumMode==0?0.:MomentumMode==1?1.:1.25; }
    bool Sliding=false;
    virtual void CalcVelocity(float Dt,float Friction,bool Fluid,float Braking) override;
    bool Swinging() const { return MovementMode==MOVE_Custom && CustomMovementMode==0; }
    int32 ActiveVine() const { return Swinging() ? Vine : INDEX_NONE; }

protected:
    virtual FRotator ComputeOrientToMovementRotation(const FRotator& CurrentRotation, float DeltaTime, FRotator& DeltaRotation) const override;
    virtual void PhysCustom(float DeltaSeconds, int32 Iterations) override;

private:
    GroveMotion::Swing Arc;
    FVector Axis = FVector::ZeroVector;
    FVector Pivot = FVector::ZeroVector;
    FVector SideOffset = FVector::ZeroVector;
    int32 Vine = INDEX_NONE;
    double NextGripTime=0.,RetraceTime=0.;
};
