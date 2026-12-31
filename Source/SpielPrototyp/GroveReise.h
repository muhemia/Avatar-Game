#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "GameFramework/SaveGame.h"
#include "GroveReise.generated.h"

class AGroveGameMode;
class AGroveRunner;
class APlayerController;

UCLASS()
class UGroveSpielstand : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY() int32 Version=1;
    UPROPERTY() bool Taught=false;
    UPROPERTY() int32 Lesson=0;
    UPROPERTY() TArray<int32> Taken;
    UPROPERTY() TArray<float> Best;
    UPROPERTY() int32 Shots=0;
    UPROPERTY() int32 Hits=0;
    UPROPERTY() int32 Escaped=0;
    UPROPERTY() double Seconds=0;
    UPROPERTY() double Metres=0;
    UPROPERTY() FVector Place=FVector::ZeroVector;
    UPROPERTY() float Yaw=0;
    UPROPERTY() int32 Quarry=0;
    UPROPERTY() int32 Appearance=0;
    UPROPERTY() int32 Momentum=1;
    UPROPERTY() bool Ended=false;
    // Hour of the day, below zero in saves from before day and night.
    UPROPERTY() double Stunde=-1;
    // Further animals taken: name and number.
    UPROPERTY() TMap<FName,int32> Weitere;
};

// The journey around the three hunts: title, opening, lessons along the first path, saving, ending.
// Exists only in the forest and never in the replays, unless they ask for it with -Reise.
UCLASS()
class UGroveReise : public UObject
{
    GENERATED_BODY()
public:
    enum class EPart{Title,Opening,Lesson,Hunt,Ending};
    EPart Part=EPart::Title;
    void Begin(AGroveGameMode* Owner);
    void Update(AGroveRunner* Runner,APlayerController* PC,double Dt,double RealDt);
    // The hunter stands still while the camera tells the story.
    bool Holding() const {return Part==EPart::Title || Part==EPart::Opening || Part==EPart::Ending;}
    bool Teaching() const {return Part==EPart::Lesson;}
    bool Hunting() const {return Part==EPart::Hunt;}
    bool CanContinue() const {return Save && (Save->Taught || Save->Lesson>0);}
    void NewGame();
    // Takes up the journey of another Ashen: his own save game, body and place. Goes on, or begins anew.
    void Choose(int32 Who);
    // One line for the card: how far this Ashen has come.
    FString Progress(int32 Who) const;
    void Continue();
    void ToTitle();
    void SkipLessons();
    void Return();
    void Keep();
    void Count(FName Animal);
    bool Restart(AGroveRunner* Runner,APlayerController* PC,bool Pursuit);
    // True once an arrow on its way from A to B meets the practice blossom.
    bool Struck(const FVector& A,const FVector& B);
    int Done() const;
    // Texts for the picture.
    struct FLine{FString Key,Text,More;};
    FLine Task() const;
    FString Guide(AGroveRunner* Runner) const;
    bool Marker(FVector& At) const;
    int LessonCount() const;
    int LessonIndex() const {return Step;}
    double StepAge=0,DoneFlash=0,PartTime=0,SavedFlash=0;
    FString DoneText;
    int Slide=0;
    double Fade() const;
    static FString Clock(double Seconds);
    UPROPERTY() TObjectPtr<UGroveSpielstand> Save;
    // Name without the hero, SlotOf adds it.
    FString Slot=TEXT("Mondhain");
    FString SlotOf(int32 Who) const;
    bool Lost=false;

private:
    TWeakObjectPtr<AGroveGameMode> Game;
    UPROPERTY() TObjectPtr<class ACameraActor> Eye;
    UPROPERTY() TObjectPtr<class AActor> Blossom;
    int Step=0,Shot=-1;
    bool ShotFree=false;
    double ShotTime=0,ShotTurn=-52,ShotLift=35,Looked=0,Held=0,NextKeep=0,Below=0;
    bool Did=false,Swung=false,Logged[3]={},Counted[3]={};
    int ShotsLast=0,HitsLast=0;
    FVector Last{};
    FRotator View{};
    void Enter(EPart Next);
    void Camera(double RealDt);
    void Teach(AGroveRunner* Runner,APlayerController* PC,double Dt);
    void Hunt(AGroveRunner* Runner,double Dt);
    void Advance();
    void StartHunt(bool Fresh);
    void PlaceBlossom(bool On);
    FTransform Checkpoint() const;
    void Write();
    void Load();
};
