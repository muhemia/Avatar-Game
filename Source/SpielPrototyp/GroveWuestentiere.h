#pragma once
#include "CoreMinimal.h"
#include "GroveWaldtiere.h"
#include "GroveWuestentiere.generated.h"

// Desert forms of the forest herds. Same skeletons, gait and senses, own bodies. Models in Tools/Wueste/Tiere.
UCLASS()
class SPIELPROTOTYP_API ASandlaeufer : public ALaufvogel
{
    GENERATED_BODY()
public:
    ASandlaeufer();
    virtual FString Anzeige() const override {return TEXT("Sandläufer");}
    virtual FName Buch() const override {return TEXT("Sandlaeufer");}
};

UCLASS()
class SPIELPROTOTYP_API ASandfuchs : public AKleintier
{
    GENERATED_BODY()
public:
    ASandfuchs();
    virtual FString Anzeige() const override {return TEXT("Sandfuchs");}
    virtual FName Buch() const override {return TEXT("Sandfuchs");}
};
