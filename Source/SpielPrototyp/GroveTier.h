#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GroveSinne.h"
#include "GroveTier.generated.h"

class AGroveGameMode;

// Base of every further animal: feeds and strolls round its home, notices the hunter through FSenses, warns its herd,
// flees round obstacles, looks back and returns. Place it in a level or spawn it. A species sets the numbers and overrides Pose.
// Position is the floor below the animal, +X is forward. The game mode calls Live once per frame, the actor itself does not tick.
UCLASS(Blueprintable)
class SPIELPROTOTYP_API AGroveTier : public AActor
{
    GENERATED_BODY()
public:
    AGroveTier();
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") FSenseTraits Senses;
    // Animals with the same name warn each other within HerdRange.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") FName Herd;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double HerdRange=2500;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Walk=130;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Run=1450;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Push=1500;   // acceleration, cm/s2
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Turn=190;    // degrees per second
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Roam=1800;   // radius of the home range while calm
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Leash=9000;  // farthest flight from home
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Climb=1.0;   // steepest slope it walks, rise per run
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Eye=150;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Girth=45;
    // Box for arrows, in the frame of the actor.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") FVector HitCentre=FVector(0,0,100);
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") FVector HitExtent=FVector(75,28,50);
    // Share of life one full arrow takes.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Tier") double Damage=.55;

    FSenses Mind;
    bool Taken=false;double Since=0;  // recovered by the hunter, seconds since then
    double Health=1,Pace=0,Yaw=0,HeadTurn=0,Feeding=0,Gait=0,Fallen=0;  // for Pose. Gait: distance covered in cm.
    void Live(AGroveGameMode& Game,const FPresence& Hunter,const FThicket& Plants,double Dt);
    void Warned(const FVector& At);
    // First hit on the way from A to B, share of the way in Part.
    bool Meets(const FVector& A,const FVector& B,double& Part) const;
    void Struck(const FVector& From,double Power);
    // Name for messages, and the key under which the journal counts it. None: not counted.
    virtual FString Anzeige() const {return TEXT("Tier");}
    virtual FName Buch() const {return NAME_None;}
    // Hunts the hunter: the sense marks it red.
    virtual bool Gefahr() const {return false;}
    // Visible body. Called last in every frame, also while the animal lies dead.
    virtual void Pose(double Dt) {}
protected:
    virtual void BeginPlay() override;
    FVector Home=FVector::ZeroVector,Goal=FVector::ZeroVector;
    double Pause=0,Panic=0,Detour=0;
    bool Tell=false;
    FRandomStream Dice;
    // Direction of flight and next place to feed, for species with a terrain of their own. The way already leads away from the hunter and bends towards home.
    virtual FVector Fluchtweg(AGroveGameMode& Game,const FVector& Way) {return Way;}
    virtual FVector Weide(AGroveGameMode& Game) {return Home+FRotator(0,Dice.FRandRange(0.f,360.f),0).Vector()*Dice.FRandRange(.25f,1.f)*Roam;}
    virtual bool Step(AGroveGameMode& Game,double Want,double Rate,double Speed,double Dt);
};