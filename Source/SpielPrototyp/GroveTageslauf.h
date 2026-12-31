#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GroveTageslauf.generated.h"

class UDirectionalLightComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class ULocalLightComponent;
class APostProcessVolume;

// The look of one hour. Between two entries everything blends, the last one leads back to the first.
USTRUCT(BlueprintType)
struct FTagesbild
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,Category="Tag",meta=(ClampMin="0",ClampMax="24")) float Stunde=0;
    // Sun by day, moon by night. The module fades it out while they change places.
    UPROPERTY(EditAnywhere,Category="Tag") float Licht=9.5f;
    UPROPERTY(EditAnywhere,Category="Tag") FLinearColor LichtFarbe=FLinearColor::White;
    UPROPERTY(EditAnywhere,Category="Tag") float Himmel=8.6f;
    UPROPERTY(EditAnywhere,Category="Tag") FLinearColor HimmelFarbe=FLinearColor::White;
    UPROPERTY(EditAnywhere,Category="Tag") float Gegenlicht=1.9f;
    UPROPERTY(EditAnywhere,Category="Tag") FLinearColor GegenFarbe=FLinearColor::White;
    UPROPERTY(EditAnywhere,Category="Tag") float Nebel=.042f;
    // Share of the authored strength of all point lights, the glowing plants.
    UPROPERTY(EditAnywhere,Category="Tag") float Leuchten=1;
    UPROPERTY(EditAnywhere,Category="Tag") float Belichtung=.55f;
    UPROPERTY(EditAnywhere,Category="Tag") float Weiss=6500;
    UPROPERTY(EditAnywhere,Category="Tag") float Saettigung=1;
};

// Day and night for any map. Place one actor in the level, nothing else is needed: it finds the shadow casting
// atmosphere light, the counter light, sky light, height fog, unbound post process volume and point lights by itself.
// Presentation only. Replays (-MoonTest) stand still at Beginn, -Stunde=6.5 picks an hour, -Tageslauf lets time pass there too.
UCLASS(Blueprintable)
class SPIELPROTOTYP_API AGroveTageslauf : public AActor
{
    GENERATED_BODY()
public:
    AGroveTageslauf();
    // Null on maps without day and night.
    static AGroveTageslauf* Finde(const UWorld* World);
    // 1 in full daylight, 0 at night, also 0 without this actor. For sounds, glowing things and the eyes of animals.
    UFUNCTION(BlueprintPure,Category="Tag",meta=(WorldContext="Object")) static double Helligkeit(const UObject* Object);
    UFUNCTION(BlueprintPure,Category="Tag") double Uhr() const {return Stunde;}
    // Jumps to an hour at once, for a new game or a loaded one.
    UFUNCTION(BlueprintCallable,Category="Tag") void Stelle(double Hour);
    // Real minutes for a whole day.
    UPROPERTY(EditAnywhere,Category="Tag",meta=(ClampMin="0.1")) double Minuten=24;
    // Hour for replays and for a map without a save.
    UPROPERTY(EditAnywhere,Category="Tag") double Beginn=22;
    // Hour a new game starts with.
    UPROPERTY(EditAnywhere,Category="Tag") double NeuesSpiel=16.8;
    UPROPERTY(EditAnywhere,Category="Tag") double Aufgang=6;
    UPROPERTY(EditAnywhere,Category="Tag") double Untergang=19;
    // Highest stand of the sun, and its compass yaw at noon. The light travels 170 degrees over the day.
    UPROPERTY(EditAnywhere,Category="Tag") double Mittagshoehe=56;
    UPROPERTY(EditAnywhere,Category="Tag") double Mittagsrichtung=100;
    // Direction of the moon light at ten in the evening.
    UPROPERTY(EditAnywhere,Category="Tag") FRotator Mond=FRotator(-39,128,0);
    // The light turns in small steps: every turn redraws all shadows of the level.
    UPROPERTY(EditAnywhere,Category="Tag",meta=(ClampMin="0")) double Schritt=.25;
    // Sorted by hour. The default is the look of the Leuchtwald.
    UPROPERTY(EditAnywhere,Category="Tag") TArray<FTagesbild> Bilder;
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
private:
    double Stunde=22;
    bool Steht=false;
    FRotator Gesetzt{};
    double Zuletzt=-100;
    TWeakObjectPtr<UDirectionalLightComponent> Haupt,Gegen;
    TWeakObjectPtr<USkyLightComponent> Himmel;
    TWeakObjectPtr<UExponentialHeightFogComponent> Nebel;
    TWeakObjectPtr<APostProcessVolume> Bild;
    struct FSchein{TWeakObjectPtr<ULocalLightComponent> Licht;float Kraft;};
    TArray<FSchein> Scheine;
    double Leuchtet=-1;
    FTagesbild Mische() const;
    double Hoehe() const;
    void Zeige(bool Sofort);
};
