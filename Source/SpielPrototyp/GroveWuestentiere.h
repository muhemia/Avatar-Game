#pragma once
#include "CoreMinimal.h"
#include "GroveBergtiere.h"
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

// Gnu with the crown of a crane. Lives in herds on the race track and flees along it, all the way round if it must.
UCLASS()
class SPIELPROTOTYP_API AKronengnu : public AVierbeiner
{
    GENERATED_BODY()
public:
    AKronengnu();
    virtual FString Anzeige() const override {return TEXT("Kronengnu");}
    virtual FName Buch() const override {return TEXT("Kronengnu");}
    virtual void Pose(double Dt) override;
protected:
    virtual void BeginPlay() override;
    virtual FVector Fluchtweg(AGroveGameMode& Game,const FVector& Way) override;
private:
    EMood Vorher=EMood::Calm;
    double Sinn=0,Hufe=0,Pausiert=0,Weg=0;  // way round the track, hoof beats, time without a new pose
};

// Visible body of the cat, driven by GroveRaubtier.cpp. It is no member of a herd and decides nothing by itself.
UCLASS()
class SPIELPROTOTYP_API AGlutmaehne : public AVierbeiner
{
    GENERATED_BODY()
public:
    AGlutmaehne();
    struct FLage {FVector Ort=FVector::ZeroVector;double Yaw=0,Tempo=0,Leben=1,Blick=0,Ducken=0,Zorn=0,Flug=0,Hinken=0;bool Keuchen=false,Geborgen=false;FSenses Sinne;};
    void Zeige(const FLage& Pose,double Dt);
    void Neu() {Fallen=Staub=0;Hoehe=UE_BIG_NUMBER;SetActorHiddenInGame(false);}
    UPoseableMeshComponent* Bild() const;
    void Geruest(TMap<FName,int32>& Bone,TArray<FTransform>& Rest,TArray<int32>& Parent) const {Bone=Knochen;Rest=Bind;Parent=Eltern;}
    void Welt(TArray<FTransform>& Out) const;
protected:
    virtual void BeginPlay() override;
private:
    double Staub=0,Hoehe=UE_BIG_NUMBER,Glut=0,Atem=0;
};
