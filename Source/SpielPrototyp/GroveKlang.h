#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "GroveKlang.generated.h"

class AGroveGameMode;
class AGroveRunner;
class USoundWave;
class USoundAttenuation;
class UAudioComponent;

// Everything one hears: steps by surface, animal voices from their place, adaptive music.
// Only reads the game state. It has its own random stream, so replays stay identical.
UCLASS()
class UGroveKlang : public UObject
{
    GENERATED_BODY()
public:
    enum EGroup{Forest=1,Feet=2,Fx=3,Music=4};
    enum class ETune{Wild,Theme,Finale,None};
    UGroveKlang();
    void Begin(AGroveGameMode* Owner);
    void Update(AGroveRunner* Runner,double Dt);
    // Real time part. Also runs in menus.
    void Conduct(double RealDt);
    UAudioComponent* Play(FName Name,double Level=1.,double Pitch=1.,EGroup Group=Fx);
    void PlayAt(FName Name,const FVector& At,double Level=1.,double Pitch=1.,EGroup Group=Fx,double Reach=5200.);
    void Cue(FName Name);
    void Call(int Animal,bool Hurt);
    void Impact(const FHitResult& Hit);
    ETune Tune=ETune::Wild;
    USoundWave* Any(FName Name);
    int Loaded() const {return Total;}
    FString Report() const;
    // Written list of everything heard, for a film with sound. Tools/Klang/Tonspur.py mixes it.
    bool Taping=false;
    double Clock=0;
    TArray<FString> Tape;
    // For the replay: which cues have been asked for.
    TMap<FName,int> Heard;

private:
    struct FBank{TArray<int32> Waves;int Last=-1;};
    UPROPERTY() TArray<TObjectPtr<USoundWave>> Waves;
    UPROPERTY() TMap<FName,TObjectPtr<UAudioComponent>> Loops;
    UPROPERTY() TMap<int32,TObjectPtr<USoundAttenuation>> Fields;
    TWeakObjectPtr<UAudioComponent> Pull;
    TMap<FName,FBank> Banks;
    TMap<FName,double> Levels,Written;
    void Note(const USoundWave* Wave,double Level,double Pitch,const FVector* At=nullptr,double Reach=0);
    TWeakObjectPtr<AGroveGameMode> Game;
    FRandomStream Dice{4711};
    int Total=0;
    void Loop(FName Name,double Goal,double Rate,double RealDt,EGroup Group,double Pitch=1.);
    double Mix(EGroup Group) const;
    FName Under(AGroveRunner* Runner) const;
    bool Active() const;
    // Last state seen, to notice changes.
    int StepLast=0,HoofLast=0,PawLast=0,WingLast=0,SongTurn=0;
    bool Grounded=true,Swung=false,Low=false,Wall=false,Hanging=false,AlertLast=false,BirdAlarm=false,Chase=false;
    bool Dead[3]={};
    double FallSpeed=0,Drawn=0,NextGust=0,NextCreak=0,NextBugle=9,NextGraze=6,NextGrunt=4,NextScream=0,Quiet=16,Song=0,ChaseIdle=0,ClimbWay=0,Duck=0;
    double Wind=0,Slide=0,Forest01=1,Beat=0,Drums=0;
    FVector ClimbAt{};
};
