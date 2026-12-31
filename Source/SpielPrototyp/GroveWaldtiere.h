#pragma once
#include "CoreMinimal.h"
#include "GroveTier.h"
#include "GroveWaldtiere.generated.h"

class UPoseableMeshComponent;
class USkeletalMesh;

// Visible body for animals built on AGroveTier: skeleton in code, feet that stay where they were set, loose plumes.
// Biped and quadruped share one leg: upper, middle, shank and foot. Models in Tools/Tiere, +X forward, origin on the floor.
UCLASS(Abstract)
class SPIELPROTOTYP_API AWaldtier : public AGroveTier
{
    GENERATED_BODY()
public:
    AWaldtier();
    UPROPERTY(EditAnywhere,Category="Tier") double Groesse=1;
    // Seconds until a new animal takes the place of a dead one, as long as nobody is near. 0: never.
    UPROPERTY(EditAnywhere,Category="Tier") double Rueckkehr=240;
    virtual void Pose(double Dt) override;
protected:
    // Calls and hoof beats, close to the hunter only.
    virtual void Klinge(AGroveGameMode& Game,bool Scare,bool Beat) {}
    EMood Vorher=EMood::Calm;
    virtual void BeginPlay() override;
    // Where the bones belong, in cm of the model. Fills Pos and Rot.
    virtual void Bewege(double Dt) {}
    // Way per cycle at full speed, in heights of the hip.
    virtual double Schrittweite() const {return 3;}
    void Setze(USkeletalMesh* Skin);
    // Numbers of the model times size.
    void Masse(double EyeHeight,double Girth_,const FVector& Centre,const FVector& Extent);

    UPROPERTY() TObjectPtr<UPoseableMeshComponent> Leib;
    TArray<FTransform> Bind,Welt;
    TArray<int32> Eltern;
    TMap<FName,int32> Knochen;
    TArray<FVector> Pos;
    TArray<FQuat> Rot;
    int32 Id(const TCHAR* Name) const {return Knochen.FindChecked(Name);}
    int32 Id(const TCHAR* Name,int32 Side) const {return Knochen.FindChecked(FName(FString(Name)+(Side?TEXT("_r"):TEXT("_l"))));}
    FVector Ruhe(int32 Bone) const {return Bind[Bone].GetLocation();}
    void Folge(int32 Bone,int32 Parent,const FQuat& Turn);
    struct FSchritt {double Vor=0,Hub=0,Neig=0,Fuss=0,Stand=1;};
    // One foot in the cycle. Phase 0..1, Duty: share on the ground, Length: way of the body per cycle.
    static FSchritt Schritt(double Phase,double Duty,double Length,double Lift);
    void Bein(const TCHAR* Upper,const TCHAR* Middle,const TCHAR* Shank,const TCHAR* Foot,int32 Side,int32 Body,const FSchritt& Step,double Pole,double Fold);
    // Bones of a plume or strand trail behind in world space.
    struct FKette {TArray<int32> Glied;TArray<FVector> Ende;double Straff=9,Fall=0;};
    TArray<FKette> Ketten;
    void Kette(const TArray<FString>& Names,double Stiff,double Sag);
    void Wehe(double Dt);
    FTransform Rahmen() const;
    double Zeit=0,Lauf=0,Takt=0,Weg=0,Lehne=0,Gier=0,Seite=1,Neigung=0,Liegt=0;
    bool Neu=true;
};

UENUM(BlueprintType)
enum class ELaufvogelForm : uint8 {Flamme,Hengst,Nebel,Kueken};

// Horse-headed runner with hooves, see Tools/Tiere/Laufvogel.py.
UCLASS()
class SPIELPROTOTYP_API ALaufvogel : public AWaldtier
{
    GENERATED_BODY()
public:
    ALaufvogel();
    UPROPERTY(EditAnywhere,Category="Tier") ELaufvogelForm Form=ELaufvogelForm::Flamme;
    virtual FString Anzeige() const override {return TEXT("Laufvogel");}
    virtual FName Buch() const override {return TEXT("Laufvogel");}
protected:
    virtual void Klinge(AGroveGameMode& Game,bool Scare,bool Beat) override;
    virtual void BeginPlay() override;
    virtual void Bewege(double Dt) override;
    virtual double Schrittweite() const override;
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Formen;
    double Friss=0,Hals=0;
};

UENUM(BlueprintType)
enum class EKleintierForm : uint8 {Federhase,Schleierfuchs};

// Feathered hare and glowing dusk fox, see Tools/Tiere/Kleintier.py.
UCLASS()
class SPIELPROTOTYP_API AKleintier : public AWaldtier
{
    GENERATED_BODY()
public:
    AKleintier();
    UPROPERTY(EditAnywhere,Category="Tier") EKleintierForm Form=EKleintierForm::Federhase;
    virtual FString Anzeige() const override {return Form==EKleintierForm::Federhase?TEXT("Federhase"):TEXT("Schleierfuchs");}
    virtual FName Buch() const override {return Form==EKleintierForm::Federhase?TEXT("Federhase"):TEXT("Schleierfuchs");}
protected:
    virtual void BeginPlay() override;
    virtual void Bewege(double Dt) override;
    virtual double Schrittweite() const override;
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Formen;
    double Friss=0,Sitz=0,Ohr=0;
};
