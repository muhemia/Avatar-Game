#pragma once
#include "CoreMinimal.h"
#include "AnimGraphNode_Base.h"
#include "AnimNode_Ashen.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "AshenGraph.generated.h"

UCLASS()
class UAnimGraphNode_Ashen : public UAnimGraphNode_Base
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, Category=Settings)
    FAnimNode_Ashen Node;
    virtual FText GetNodeTitle(ENodeTitleType::Type) const override { return FText::FromString(TEXT("Ashen | Parkour & Archery")); }
    virtual FText GetTooltipText() const override { return FText::FromString(TEXT("In-place locomotion, climbing, archery and secondary motion from GroveRunner.")); }
    virtual FString GetNodeCategory() const override { return TEXT("Mondhain"); }
};

UCLASS()
class UAshenSetup : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool ConnectPose(UAnimBlueprint* Anim, USkeletalMesh* Skin);
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool ApplyTakes(UAnimBlueprint* Anim, const TMap<FName,UAnimSequence*>& Takes);
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool TuneDetail(USkeletalMesh* Skin);
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool AddSockets(USkeletalMesh* Skin);
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool FitRunner(UBlueprint* Blueprint, UAnimBlueprint* Anim, USkeletalMesh* Skin);
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool BakeMotion(UAnimSequence* Sequence, USkeletalMesh* Skin, bool Studio, int32 First, int32 Last, bool Cycle);
    UFUNCTION(BlueprintCallable, Category="Mondhain")
    static bool ApplyCycles(UAnimBlueprint* Anim,UAnimSequence* Stand,UAnimSequence* Sprint,UAnimSequence* Jog);
};
