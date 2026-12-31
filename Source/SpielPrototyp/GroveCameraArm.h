#pragma once
#include "CoreMinimal.h"
#include "GameFramework/SpringArmComponent.h"
#include "GroveCameraArm.generated.h"

UCLASS()
class UGroveCameraArm : public USpringArmComponent
{
    GENERATED_BODY()
public:
    void ResetFollow() { Initialized=false; Reach=1.; }
    double Extension() const { return Reach; }
protected:
    virtual void UpdateDesiredArmLocation(bool Trace, bool Lag, bool RotateLag, float Dt) override;
    virtual FVector BlendLocations(const FVector& Desired, const FVector& Hit, bool Blocked, float Dt) override;
private:
    FVector LastPivot=FVector::ZeroVector, Trail=FVector::ZeroVector;
    double Reach=1.;
    bool Initialized=false;
};
