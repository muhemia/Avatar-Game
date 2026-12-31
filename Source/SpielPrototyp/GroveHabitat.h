#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/ActorComponent.h"
#include "Animation/AnimInstance.h"
#include "GroveSinne.h"
#include "GroveHabitat.generated.h"

USTRUCT(BlueprintType)
struct FSpeciesProfile
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double Sight=1100;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double Hearing=550;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double Memory=18;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double Speed=2083.3333333333335;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double Scale=1.25;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double Damage=1;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species",meta=(ClampMin="0.01")) double FatigueRate=1;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species") FVector ZoneScale=FVector::OneVector;
    // Used on levels with LivingAnimals. Sight, Hearing and Memory above belong to the old reference maps.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species") FSenseTraits Senses;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species") TObjectPtr<USkeletalMesh> Body;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Species") TSubclassOf<class UAnimInstance> Animation;
};

USTRUCT(BlueprintType)
struct FGroveRules
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double Sprint=1920;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double AccelerationScale=1;
    // Without Shift in the living forest, and stalking (left Ctrl switches it) without and with Shift. 10, 6.5 and 11.5 km/h.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double Walk=278;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double Sneak=180;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double SneakFast=320;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double Jump=920;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double WallSeconds=1.16;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double ClimbSpeed=425;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double RewardScale=1;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Movement",meta=(ClampMin="0.01")) double CameraScale=1;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Hunt",meta=(ClampMin="0.01")) double FocusSeconds=4.791666666666667;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Hunt",meta=(ClampMin="0.01")) double TimeFactor=.28;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Hunt",meta=(ClampMin="0.01")) double FullDraw=13400;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Hunt",meta=(ClampMin="0.01")) double WoundSpeed=10900;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Hunt",meta=(ClampMin="0.01")) double TrailSeconds=19;
};

USTRUCT(BlueprintType)
struct FFlightStop
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Route") FVector Destination{};
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Route") double Rest=0;
};

// One translated, unscaled habitat per authored level. Points are offsets in cm.
UCLASS(Blueprintable)
class SPIELPROTOTYP_API AGroveHabitat : public AActor
{
    GENERATED_BODY()
public:
    AGroveHabitat();
    UPROPERTY(EditAnywhere,Category="Gameplay") FGroveRules Rules;
    UPROPERTY(EditAnywhere,Category="Gameplay") FSpeciesProfile Velis;
    UPROPERTY(EditAnywhere,Category="Gameplay") FSpeciesProfile Keiler;
    UPROPERTY(EditAnywhere,Category="Gameplay") FSpeciesProfile Vogel;
    UPROPERTY(EditAnywhere,Category="Gameplay") TSubclassOf<class AGroveRunner> Hunter;
    // Own animals of this biome on the same skeletons: quarry that flees, fighter, bird. Empty entries keep the forest animals.
    UPROPERTY(EditAnywhere,Category="Gameplay") TArray<TObjectPtr<USkeletalMesh>> Skins;
    // Background sound of this biome. Empty: the forest at night.
    UPROPERTY(EditAnywhere,Category="Gameplay") TObjectPtr<class USoundWave> Ambience;
    UPROPERTY(EditAnywhere,Category="Gameplay") bool PrototypeLighting=true;
    UPROPERTY(EditAnywhere,Category="Area") double Radius=5200;
    UPROPERTY(EditAnywhere,Category="Area") FVector PlayerOffset=FVector(0,0,118);
    UPROPERTY(EditAnywhere,Category="Area") FVector DenOffset=FVector(3400,2100,0);
    UPROPERTY(EditAnywhere,Category="Area") FVector FlightStart=FVector(2200,800,640);
    // Height above the ground at which a frightened bird escapes. Must clear the highest walkway.
    UPROPERTY(EditAnywhere,Category="Area") double FlightHeight=920;
    // A map with a mountain in the middle: a fleeing bird keeps to a ring of this radius instead of crossing the rock. 0: off.
    UPROPERTY(EditAnywhere,Category="Area") double FlightRing=0;
    UPROPERTY(EditAnywhere,Category="Area",meta=(MakeEditWidget)) TArray<FVector> Trail;
    UPROPERTY(EditAnywhere,Category="Area") TArray<FFlightStop> Airway;
    // Forest behaviour: the boar roams its territory and can be lured into a trunk, animals follow the visible pose.
    UPROPERTY(EditAnywhere,Category="Area") bool LivingAnimals=false;
    // The fighter of this level is a fast cat that hunts the Ashen by scent instead of the armoured boar.
    UPROPERTY(EditAnywhere,Category="Area") bool Raubtier=false;
    UPROPERTY(EditAnywhere,Category="Area",meta=(MakeEditWidget)) TArray<FVector> Territory;
    UPROPERTY(EditAnywhere,Category="Area") bool TraceFloor=true;
    UPROPERTY(EditAnywhere,Category="Area") bool ProxyHunter=false;
};

UCLASS(ClassGroup=(Mondhain),meta=(BlueprintSpawnableComponent))
class SPIELPROTOTYP_API UGroveSurface : public UActorComponent
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere,Category="Contact") FName Part;
    UPROPERTY(EditAnywhere,Category="Contact") bool Climb=true;
    UPROPERTY(EditAnywhere,Category="Contact") bool Mantle=true;
    UPROPERTY(EditAnywhere,Category="Contact") bool WallRun=true;
    UPROPERTY(EditAnywhere,Category="Contact") bool Walkable=true;
    virtual void BeginPlay() override;
};
