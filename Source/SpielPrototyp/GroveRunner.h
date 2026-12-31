#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GroveView.h"
#include "GroveHabitat.h"
#include "GroveParkour.h"
#include "AshenFrame.h"
#include "GroveRunner.generated.h"

class UGroveMovement;
class UCameraComponent;
class UProceduralMeshComponent;
class UMaterialInterface;

UCLASS()
class SPIELPROTOTYP_API AGroveRunner : public ACharacter
{
    GENERATED_BODY()
public:
    AGroveRunner(const FObjectInitializer& Init);
    virtual void Tick(float DeltaSeconds) override;
    virtual void BeginPlay() override;
    virtual void Landed(const FHitResult& Hit) override;
    FAshenFrame Ashen;
    FGroveRules Rules;
    TMap<FName,FVector> PoseContacts;
    // Seconds left for the recovery gesture. Presentation only, any movement cancels it.
    double KneelTime=0.;
    // With a place the hunter only moves there. Animals, arrows and trail stay as they are.
    void BackToStart(APlayerController& PC, bool MovingStart, const FTransform* Place=nullptr);
    FVector Home{};
    double KillPlane=-950;
    UPROPERTY(EditDefaultsOnly,Category="Rig") TMap<FName,FName> Contacts;
    UFUNCTION(BlueprintPure,Category="Rig") FVector Contact(FName Key,FVector LocalFallback) const;
    UFUNCTION(BlueprintPure,Category="Rig") double DrawAmount() const {return BowDraw;}
    UFUNCTION(BlueprintPure,Category="Rig") bool IsAimingBow() const {return Aiming;}
    UFUNCTION(BlueprintPure,Category="Rig") FVector GripNormal() const;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Proxy;
    void SwitchBody(bool UseProxy);
    Parkour::Flight Flight;
    Parkour::Rhythm Rhythm;
    double PeakPace=0., Rush=0., Surge=0., TouchTime=0.;
    bool HighLanding=false;
    double LastDrop=0., Trip=0., AirDistance=0., LastFlight=0.;
    int32 Station=0;
    bool Aiming=false;
    double Skid=0.;
    // Which of the three Ashen, see GroveHeld.h.
    int32 Hero=0;
    void Become(int32 Who);
    // For the senses of the animals: crouched and slow, and how far (cm) the steps can be heard right now.
    bool Sneaking=false;
    // Left Ctrl switches it on and off. Jumping, climbing, a vine and the leap of the sickles end it.
    bool Stealth=false;
    double StepNoise=0.;
    // Sickles: marked animal (0 to 2, 3 is the practice blossom), leap under way, hits in a row.
    int32 Marked=INDEX_NONE, Chain=0;
    bool Leaping=false;
    double Slash=0.;
    double BowDraw=0., Focus=1., AimBlend=0.;
    int32 Appearance=0;
    FVector ArrowTip=FVector(90,0,65);
    FVector LocalGrip=FVector::ZeroVector;
    int32 ActiveTrick() const { return RollTime>0. ? Trick : 0; }
    int32 Footfall() const { return (Ashen.Walk>.5 || Ashen.Sneak>.5) ? (Ashen.Phase<.5 ? 0 : 1) : Stride<UE_PI ? 0 : 1; }
    int32 Prompt=INDEX_NONE;
    double LastMouseChange=-5., LookScale=3.;

private:
    UPROPERTY() TObjectPtr<UCameraComponent> ChaseCamera;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Figure;
    UPROPERTY() TObjectPtr<UMaterialInterface> Fabric;
    void UpdateBow(APlayerController* PC, double RealDt, bool HandsBusy);
    void UpdateBlades(APlayerController* PC, double RealDt, bool HandsBusy);
    bool Leap(APlayerController* PC, double Dt);
    void Rebound(const FVector& From);
    UPROPERTY() TObjectPtr<USkeletalMesh> RedSkin;
    double Spent=0., SneakPose=0., Pressed=0., SlopePose=0., SlashLength=.34, LeapTime=0., LeapRest=0., ChainTime=0., HoldTime=0., Stuck=0.;
    int32 SlashKind=0;
    bool SlashDone=false;
    FVector LeapGoal=FVector::ZeroVector;
    FQuat Upright=FQuat::Identity;
    bool TryWallKick(const FVector& Wish, bool& BlockAir);
    void StartTrick(int32 Kind, double Duration, double Sign=1.);
    void Earn(Parkour::Link Kind);
    void UpdateParkour(UGroveMovement& Move, const FVector& Wish, bool Sprinting, double Dt);
    bool IgnoreLow=false;
    double EdgeGrace=0., ClimbBuffer=0., UpHold=0., ClimbPose=0., WallPose=0., WallPoseSide=1., FallStart=0., ApproachFloor=0.;
    int32 LastGrip=INDEX_NONE;
    bool RunPaid=false, LandPending=false, SlideEarned=false;
    FVector UsedWall=FVector::ZeroVector, Intent=FVector::ZeroVector;
    FVector LastVineExit=FVector::ZeroVector;
    UFUNCTION()
    void AfterMovement(float DeltaSeconds, FVector OldLocation, FVector OldVelocity);
    GroveView::Framing FrameView;
    double ViewSeconds=0.;
    void PoseRunner(double Dt);

    double LastPace=0.,ImpactPace=0.,ImpactTime=0.;
    double InputWindow=0., KickCooldown=0., Stride=0., GripBuffer=0.;
    double SlideTime=0., SlideBuffer=0., SlideSpeed=0.;
    double RollTime=0., RollSign=1., RollLength=.51, SlideGrace=0.;
    int32 Trick=0, Lead=1;
    double Equip=0., Nock=0., Recoil=0., ClimbStep=0., TurnLean=0., Drive=0., LastTravelYaw=0.;
    bool ArrowArmed=false, DrawCancelled=false, PendingShot=false, WaitForGripRelease=false;
    double Breath=0., AirPose=0., HangPose=0., CrouchPose=0., Landing=0., Bank=0.;
    double PreviousZ=0., Gait=0., DrawPose=0., Twist=0.;
    FVector SlideAxis=FVector::ZeroVector, LastNormal=FVector::ZeroVector;
};
