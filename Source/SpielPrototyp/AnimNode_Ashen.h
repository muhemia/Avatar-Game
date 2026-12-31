#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimNodeBase.h"
#include "AshenFrame.h"
#include "AnimNode_Ashen.generated.h"

USTRUCT(BlueprintInternalUseOnly)
struct SPIELPROTOTYP_API FAnimNode_Ashen : public FAnimNode_Base
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category="Silhouette", meta=(ClampMin="0", ClampMax="1.5"))
    float ScarfMotion=1.f;
    UPROPERTY(EditAnywhere, Category="Silhouette", meta=(ClampMin="0", ClampMax="1.5"))
    float HairMotion=1.f;
    UPROPERTY(EditAnywhere, Category="Silhouette", meta=(ClampMin="0", ClampMax="1.5"))
    float ClothMotion=1.f;

    UPROPERTY(EditAnywhere, Category="Motion")
    TObjectPtr<class UAnimSequence> RestCycle;
    UPROPERTY(EditAnywhere, Category="Motion")
    TObjectPtr<class UAnimSequence> RunCycle;
    UPROPERTY(EditAnywhere, Category="Motion")
    TObjectPtr<class UAnimSequence> JogCycle;
    UPROPERTY(EditAnywhere, Category="Motion",meta=(ClampMin="0",ClampMax="1"))
    float CycleStrength=.82f;
    // Shift of the walking take so that its feet meet the solver's, in cycles.
    UPROPERTY(EditAnywhere, Category="Motion")
    float WalkLead=.0f;
    // Retargeted CC0 takes by name. Contacts and planted feet keep priority over them.
    UPROPERTY(EditAnywhere, Category="Motion")
    TMap<FName,TObjectPtr<class UAnimSequence>> Takes;

    virtual bool HasPreUpdate() const override { return true; }
    virtual void PreUpdate(const UAnimInstance* Instance) override;
    virtual void CacheBones_AnyThread(const FAnimationCacheBonesContext& Context) override;
    virtual void Update_AnyThread(const FAnimationUpdateContext& Context) override {}
    virtual void Evaluate_AnyThread(FPoseContext& Output) override;
private:
    struct FGuide { TArray<FQuat> Turn; FVector Hip=FVector::ZeroVector; bool Valid=false; };
    FGuide Sample(const FPoseContext& Context,FName Take,double Phase,bool Loop) const;
    static void Mix(FGuide& Into,const FGuide& Other,double Weight);
    FGuide Mirror(const FGuide& Source) const;
    TArray<int32> Twin;
    FAshenFrame Frame;
    TMap<FName,int32> Index;
    TArray<FTransform> Rest;
    TArray<int32> Parents;
};
