#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GroveSpuer.generated.h"

class AGroveGameMode;
class AGroveRunner;
class AGroveTier;
class UMaterialInstanceDynamic;
class UMeshComponent;
class UStaticMeshComponent;

// The hunter's sense, key Z: a wave runs outwards and marks every animal it meets, the marks fade by themselves.
// Finds all AGroveTier of the level without a list, so a new species needs nothing here. The animals do not notice it.
UCLASS()
class SPIELPROTOTYP_API AGroveSpuer : public AActor
{
    GENERATED_BODY()
public:
    AGroveSpuer();
    // cm, cm/s and seconds: reach, speed of the wave, full mark, fading, and from one pulse to the next.
    static constexpr double Reichweite=12000;
    static constexpr double Tempo=11000;
    static constexpr double Pause=6;
    static constexpr double Dauer=3.5;
    static constexpr double Ausklang=1.5;
    struct FMal
    {
        TWeakObjectPtr<AGroveTier> Tier;    // empty: Beute 0 to 2, the three hunts of the map
        int32 Beute=INDEX_NONE;
        double Ab=0,Kraft=0;                // when the wave arrives, visible strength 0..1
        bool Gefahr=false,Tot=false;
        FString Name;
        FVector Ort=FVector::ZeroVector;    // above the back
        TArray<TWeakObjectPtr<UMeshComponent>> Leib;
    };
    TArray<FMal> Male;
    int32 Genutzt=0;
    double Alter=1000;                      // seconds since the last pulse
    bool Bereit() const {return Alter>=Pause;}
    bool Puls(AGroveGameMode& Game,const AGroveRunner& Runner);
    void Update(AGroveGameMode& Game,double Dt);
    void Ende();
private:
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Welle;
    UPROPERTY() TObjectPtr<class UMaterialInterface> WellenStoff;
    UPROPERTY() TObjectPtr<class UMaterialInterface> TierStoff;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> WellenBild;
    void Leuchte(FMal& Mal,bool On,UMaterialInstanceDynamic* Look);
};
