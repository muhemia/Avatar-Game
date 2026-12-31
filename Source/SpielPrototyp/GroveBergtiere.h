#pragma once
#include "CoreMinimal.h"
#include "GroveTier.h"
#include "GroveBergtiere.generated.h"

class UPoseableMeshComponent;
class USkeletalMesh;

// Visible four-legged animal for AGroveTier, posed in code. Works for every skeleton that uses the bone names of Velis:
// missing bones are skipped, extra ones follow their parent. Everything here is presentation, the behaviour stays in AGroveTier.
UCLASS(Abstract)
class SPIELPROTOTYP_API AVierbeiner : public AGroveTier
{
    GENERATED_BODY()
public:
    AVierbeiner();
    // Differences between the species, in the units of the skeleton.
    UPROPERTY(EditAnywhere,Category="Tier") double Groesse=1;
    UPROPERTY(EditAnywhere,Category="Tier") double SchrittGehen=95,SchrittRennen=290;  // ground covered per stride
    UPROPERTY(EditAnywhere,Category="Tier") double Heben=13;     // lift of the foot
    UPROPERTY(EditAnywhere,Category="Tier") double Federn=9;     // how far the trunk rises in the gallop
    UPROPERTY(EditAnywhere,Category="Tier") double Beugen=62;    // degrees the neck goes down for feeding
    UPROPERTY(EditAnywhere,Category="Tier") double Aufrichten=0; // degrees it sits up to look around
    virtual void Pose(double Dt) override;
protected:
    UPROPERTY() TObjectPtr<USkeletalMesh> Haut;
    UPROPERTY() TObjectPtr<UPoseableMeshComponent> Koerper;
    virtual void BeginPlay() override;
    TArray<FTransform> Bind;
    TArray<int32> Eltern;
    TMap<FName,int32> Knochen;
    double Phase=0,GaitLast=0,Lauf=0,Kopf=0,Wach=0,Hoch=0,Neigung=0,Rolle=0,Welle=0,YawLast=0,Drehung=0;
    // Leaps on steep rock: 0 on its feet, 1 in the air, and the pitch of the flight path. Kraxeln widens slope and reach of the hooves.
    double Flug=0,Bahn=0;bool Kraxeln=false;
    double Ducken=0;      // 0 upright, 1 stalking close to the ground
    double Nahe() const;  // distance of the player
};

// Ibex with crystal horns. Lives in herds and climbs what others cannot.
// Where the rock is too steep to walk it leaps from hold to hold, and it flees up the mountain, not into the valley.
UCLASS() class SPIELPROTOTYP_API AGratbock : public AVierbeiner
{
    GENERATED_BODY()
public:
    AGratbock();
    virtual FString Anzeige() const override {return TEXT("Gratbock");}
    virtual FName Buch() const override {return TEXT("Gratbock");}
    int32 Spruenge=0;double Hoechster=-1.e9;  // for the tests
protected:
    virtual bool Step(AGroveGameMode& Game,double Want,double Rate,double Speed,double Dt) override;
    virtual FVector Fluchtweg(AGroveGameMode& Game,const FVector& Way) override;
    virtual FVector Weide(AGroveGameMode& Game) override;
private:
    FVector Von=FVector::ZeroVector,Nach=FVector::ZeroVector;
    double Sprung=-1,Dauer=0,Bogen=0,Rast=0;  // share of the leap done, below 0: none
    bool Halt(AGroveGameMode& Game,double Want,double Reach,bool Hurry);
};
// Shy hunter of the heights. Rarely seen, notices everything.
UCLASS() class SPIELPROTOTYP_API ASchneeluchs : public AVierbeiner {GENERATED_BODY() public: ASchneeluchs(); virtual FString Anzeige() const override {return TEXT("Schneeluchs");} virtual FName Buch() const override {return TEXT("Schneeluchs");}};
// Small guard of the meadows: sits up, whistles, warns all animals around it and disappears in its burrow.
UCLASS() class SPIELPROTOTYP_API APfeifmurmel : public AVierbeiner
{
    GENERATED_BODY()
public:
    APfeifmurmel();
    virtual FString Anzeige() const override {return TEXT("Pfeifmurmel");}
    virtual FName Buch() const override {return TEXT("Pfeifmurmel");}
    virtual void Pose(double Dt) override;
private:
    EMood Vorher=EMood::Calm;
    double Bau=0;  // 0 outside, 1 gone
};
