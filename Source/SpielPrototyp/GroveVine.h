#pragma once
#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "GameFramework/Actor.h"
#include "GroveVine.generated.h"

// Registered mount, in world centimetres. The free tip is Top.Z - Length.
struct FGroveVine
{
    FVector Top;
    double Length=800.;
};

// Add to a static tree or arch in the editor. Procedural tracks can register
// the same lightweight data directly, without spawning an actor for each vine.
UCLASS(ClassGroup=(Mondhain), meta=(BlueprintSpawnableComponent))
class SPIELPROTOTYP_API UGroveVine : public USceneComponent
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, Category="Mondhain", meta=(ClampMin="400",ClampMax="2000",Units="cm"))
    double Length=800.;

    UFUNCTION(BlueprintCallable,Category="Mondhain") void RefreshAnchor();
protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    int32 Slot=INDEX_NONE;
};

UCLASS()
class SPIELPROTOTYP_API AGroveMount : public AActor
{
    GENERATED_BODY()
public:
    AGroveMount();
    UPROPERTY(VisibleAnywhere,Category="Anchor") TObjectPtr<UGroveVine> Anchor;
};
