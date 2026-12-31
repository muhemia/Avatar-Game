#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GroveVine.h"
#include "GroveHabitat.h"
#include "GroveGameMode.generated.h"

namespace GroveArt { struct Mesh; }
class UGroveKlang;
class UGroveReise;
class AGroveSpuer;
class USoundWave;
class UAudioComponent;
class SWidget;
class UMaterialInterface;
class UProceduralMeshComponent;
class AGroveRunner;
class AGroveTier;
class AGlutmaehne;
namespace FloorProbe { inline constexpr double Headroom=170.; inline constexpr double Sky=1.e9; }
struct FWildState
{
    double Sight,Hearing,Memory,Top;
    FVector Last{};
    double Alarm=0,Health=1,Limp=0,Bleed=0,Energy=1,Fatigue=0,Trail=0;
    bool Taken=false;
    double Boost=0,NoiseLoad=0;
    FVector Motion{};
    FVector Feet[4]{},Knees[4]{},Hips[4]{};
    int Sore=-1;
    // Senses of the living forest, unused on the reference maps. Told: alarm as set by the senses, a higher value came from a hit.
    FSenses Mind;
    double Told=0;
    FVector Predict() const {return Last+Motion*FMath::Clamp(.72-(Memory-Alarm),0.,.72);}
    double Pace(double normal) const {return Boost>0?Top+1000./3.6:normal;}
    void Sense(UWorld* World,AGroveRunner* Player,FVector Eye,double Dt,bool Noise,double Facing=0,double Cone=-1);
};
struct FGroveArrow
{
    FVector Point, Velocity;
    double Life=5.;
    bool Fixed=false;
    bool Attached=false;
    int Animal=0,Intent=0;
    // Kind like Held::EWaffe. A blade lives for one step, its velocity is the way it cuts. Wound 0: rule of the habitat.
    int Kind=0;
    double Wound=0.,Might=1.,Flow=1.;
    // Visible seat in the animated Velis, in the frame of one bone.
    int Bone=INDEX_NONE;
    FVector Seat{},Lay{};
};

UCLASS()
class SPIELPROTOTYP_API AGroveGameMode : public AGameModeBase
{
    GENERATED_BODY()
    friend class UGroveKlang;
    friend class UGroveReise;
public:
    AGroveGameMode();
    // Everything one hears, and the story around the hunts. Reise is empty outside the forest and in replays.
    UPROPERTY() TObjectPtr<UGroveKlang> Klang;
    UPROPERTY() TObjectPtr<UGroveReise> Reise;
    // The hunter's sense on Z, see GroveSpuer.h.
    UPROPERTY() TObjectPtr<AGroveSpuer> Spuer;
    bool Holding() const;
    void OpenTitle(APlayerController* Controller);
    void CloseMenu();
    void ShowMenu(APlayerController* Controller,bool Title);
    void SaveSettings();
    void LoadHand(AGroveRunner* Runner);
#if WITH_DEV_AUTOMATION_TESTS
    void MenuPage(int32 Page);
    int32 MenuNow() const;
    bool MenuPress(const FString& Word,bool Hover=false);
#endif
    UPROPERTY() TObjectPtr<AGroveHabitat> Habitat;
    FGroveRules Rules;
    FVector SpawnPoint{};
    // The chosen Ashen, bodies and pictures for the choice. See GroveHeld.h.
    int32 Hero=0;
    bool Travelled=false;
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> HeldSkins;
    UPROPERTY() TArray<TObjectPtr<class UTexture2D>> HeldBilder;
    // Sickles: animal in view and reach, its place, cuts with the arm and in the leap.
    int32 MarkFor(AGroveRunner* Runner,double Reach) const;
    bool MarkedPlace(int32 Index,FVector& At) const;
    double Cut(AGroveRunner* Runner,int32 Index,const FVector& Goal,double Might);
    int CutAround(AGroveRunner* Runner,double Might);
    void Swung(bool Far);
    // Floor below a given height. Branches and walkways above From + Headroom are ignored,
    // so a trail or an animal on the forest floor never lands on the wood overhead.
    double GroundZ(double X,double Y,double From=FloorProbe::Sky) const;
    double GroundZ(const FVector& Near) const {return GroundZ(Near.X,Near.Y,Near.Z);}
    // Lean of Velis with the slope in degrees. Shared by hit volumes and visible body, zero on level ground.
    double SlopePitch=0,SlopeRoll=0;
    void LeanVelis(double Dt);
    TArray<FVector> Escape;
    TArray<FFlightStop> Airways;
    // Further animals of the level, they sign in by themselves. See GroveTier.h.
    TArray<TWeakObjectPtr<AGroveTier>> Herd;
    FTransform Bodies[3];
    double BodySpeeds[3]={};
    UPROPERTY() TArray<TObjectPtr<USkeletalMeshComponent>> Replacements;
    void ShowBody(int Index,UProceduralMeshComponent* Model,const FTransform& Pose);
    const FSpeciesProfile& Profile(int i) const;
    void LoadRoutes();
    void StepArrows(AGroveRunner* Runner,double Dt);
    void DrawHunt(AGroveRunner* Runner);
    UFUNCTION(BlueprintPure,Category="Animals")
    void AnimalState(int32 Index, FVector& Location, double& Speed, double& InjuryLevel, bool& Resting) const;
    TArray<FGroveVine> Anchors;
    virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
    virtual void Tick(float DeltaSeconds) override;
    virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
    void PauseMenu(APlayerController* Controller);
    void Resume();
    bool MenuOpen() const { return Menu.IsValid(); }
    float Volume[5]={.90f,.80f,.60f,.80f,.80f};
    bool InvertLook=false;
    void SetVolume(int32 Index,float Value);
    void LoadVolume();
    void Shoot(AGroveRunner* Hunter,double Draw);
    void ResetHunt(bool MovingStart=false);
    FVector ChestPosition() const;
    FVector BoarPosition() const {return Pig;}
    bool BoarVisible() const {return !Hog.Taken;}
    bool Warning() const {return Bedroht();}
    // The savanna has a fast cat in the place of the boar, see GroveRaubtier.cpp.
    bool Hetzer() const;
    bool Bedroht() const;
    FVector Prey=FVector::ZeroVector;
    double Stamina=1., Blood=1., RunSpeed=0., Injury=0., Alert=0., Time=0., Down=0., NoticeTime=0.;
    int32 Shots=0,Hits=0;
    struct Pursuit
    {
        FVector Last{},Foot{};
        double Seen=-100,Clue=-100,Start=-1,Duration=0,Path=0,Peak=0;
        int Fired=0,Struck=0;
        bool Visible=false,Lost=false,Done=false;
    };
    Pursuit Hunts[3];
    int Quarry=0;
    bool Locator=false;
    double TrophyUntil=0;
    FVector LastRunner{};
    FVector AimPoint(int i) const {return i==0?ChestPosition():i==1?Pig+FVector(0,0,130):FlightPos;}
    // The three hunts for the sense: is the animal still in the level, and its visible body.
    bool Anwesend(int i) const {return !(i==0?Claimed:i==1?Hog.Taken:Bird.Taken);}
    class UMeshComponent* Koerper(int i) const;
    bool Fallen(int i) const {return (i==0?Blood:i==1?Hog.Health:Bird.Health)<=0;}
    bool Recoverable(FVector At) const;
    void Follow(AGroveRunner* Runner,double Dt);
    int FlightLeg=0;
    double PerchTime=0,LegTime=0,Fold=0,FlightYaw=145;
    bool Perched=false;
    double BirdReaction=0;
    int FlightBlocks=0;
    // A bird that no longer gets anywhere between the trunks looks for open air and holds that course for a moment.
    FVector FlightMark=FVector::ZeroVector,FlightDetour=FVector::ZeroVector;
    double FlightStuck=0,FlightDetourTime=0;
    // A bird that falls onto a branch rolls off, up there nobody could recover it. -1: not looked yet.
    double BirdRoll=-1,BirdRollTop=0;
    FVector BirdRollWay=FVector::ZeroVector;
    bool Claimed=false,Help=false,Training=false,Telemetry=false;
    double WindTime=0.;
    FString Notice;
private:
    TArray<TWeakObjectPtr<UProceduralMeshComponent>> Gates;
    UPROPERTY() TObjectPtr<AActor> CourseStart;
    UPROPERTY() TObjectPtr<USoundWave> Ambience;
    UPROPERTY() TObjectPtr<USoundWave> Foot;
    UPROPERTY() TObjectPtr<USoundWave> Tension;
    UPROPERTY() TObjectPtr<USoundWave> Twang;
    UPROPERTY() TObjectPtr<USoundWave> Wind;
    TSharedPtr<SWidget> Menu;
    UPROPERTY() TObjectPtr<UAudioComponent> ForestLoop;
    bool HasAmbience=false, Tired=false;
    void PlayMovementAudio(AGroveRunner* Runner);
    UPROPERTY() TObjectPtr<UMaterialInterface> Surface;
    UPROPERTY() TObjectPtr<UMaterialInterface> Stream;
    UPROPERTY() TObjectPtr<UMaterialInterface> Timber;
    UPROPERTY() TObjectPtr<UMaterialInterface> Fronds;
    UPROPERTY() TObjectPtr<UMaterialInterface> LightMesh;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Vines;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Stag;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Effects;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Contact;
    UPROPERTY() TObjectPtr<UMaterialInterface> ContactMaterial;
    FVector HeadCentre=FVector::ZeroVector, ChestCentre=FVector::ZeroVector;
    double StartleDelay=0., Step=0., Wound=0., Stagger=0., TrackTime=0., Heading=0.;
    int32 Waypoint=0;
    TArray<FGroveArrow> Arrows;
    struct Track {FVector Point; double Born; bool Red; double Duration=19.; int Species=0; FVector Direction{};
        // Floor below the track and below both paws. The ground never moves, so one look is enough.
        double Floor=UE_BIG_NUMBER,Paw[2]={UE_BIG_NUMBER,UE_BIG_NUMBER};};
    double FloorOf(Track& Print) const {if(Print.Floor==UE_BIG_NUMBER)Print.Floor=GroundZ(Print.Point);return Print.Floor;}
    TArray<Track> Prints;
    struct Fleck { FVector Origin, Drift; double Born; bool Splash; bool Dust=false; };
    TArray<Fleck> Leaves;
    double NextBurst=0.;
    void DrawGround(AGroveRunner* Runner, GroveArt::Mesh& Geometry);
    void UpdateHunt(AGroveRunner* Runner,double Dt);
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Kite;
    double WingPhase=0., LiftOff=0.;
    void DrawKite(double Dt);
    void DrawStag();
    // Visible Velis for authored levels. Presentation only.
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Velis;
    UPROPERTY() TObjectPtr<USkeletalMesh> VelisSkin;
    TArray<FTransform> VelisBind,VelisWorld;
    TArray<int32> VelisParent;
    TMap<FName,int32> VelisBone;
    struct {double Fall=0,Speed=0,Alert=0,Run=0,Yaw=0,Turn=0,Wave=0,Dust=0;} Look;
    void PoseVelis(double Dt);
    void SeatArrow(FGroveArrow& Arrow) const;
    // Visible Panzerkeiler and Tuerkisvogel, see GroveTiere.cpp. Index 1 and 2 like Bodies.
    struct FBeastRig
    {
        TArray<FTransform> Bind,World;
        TArray<int32> Parent;
        TMap<FName,int32> Bone;
    };
    FBeastRig Rigs[3];
    UPROPERTY() TArray<TObjectPtr<class UPoseableMeshComponent>> Beasts;
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> BeastSkins;
    UPoseableMeshComponent* Beast(int32 Index);
    void ShowPose(int32 Index,const TArray<FVector>& At,const TArray<FQuat>& Turn,const FTransform& Frame);
    void SeatInBeast(FGroveArrow& Arrow) const;
    bool Alive() const {return Habitat && Habitat->LivingAnimals;}
    void PoseKeiler(double Dt);
    void PoseVogel(double Dt);
    struct {double Fall=0,Speed=0,Run=0,Spread=0,Rage=0,Root=0,Low=0,Sway=0,Look=0,Tail=0,Dust=0,Hook=0,Paw=0;} Bulk;
    struct {double Fall=0,Down=0,Dust=0,Spin=0,Spread=0,Up=0,Look=0,Nod=0,Tuck=1,Land=0;bool Floor=false;FVector Band[2][8];bool Tied=false;} Wing;
    FRotator Facing{};
    FVector BirdHead=FVector(24,0,9);
    double HogStep=0,HogSpeed=0,HogPitch=0,HogRoll=0,HogStride=0,RootTime=0,WingEffort=0;
    int32 Ground=0;
    bool Dazed=false,BirdFled=false;
public:
    bool BoarDazed() const {return Dazed && Hog.Health>0;}
    // For the display: what an animal has noticed, and where the wind blows.
    const FSenses* MindOf(int32 i) const {return !Alive() || Fallen(i)?nullptr:i==0?&Deer.Mind:i==1?&Hog.Mind:&Bird.Mind;}
    FVector WindNow() const;
    double CoverNow(AGroveRunner* Runner) const;
    double QuarryTip=-100.;
private:
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Boar;
    FWildState Deer{1100,550,18,7500./3.6}, Hog{1550,700,4,1620}, Bird{1250,850,3,1550};
    FVector Den{},Pig{},Attack{},FlightPos{};
    // Living forest, see GroveVerhalten.cpp.
    FThicket Thicket;
    double WindTurn=0;  // replays turn the wind with it
    double Browse=0,HeadTurn=0,Rested=6,Stroll=0;
    int32 Way=1;
    double HogPace=0,Orbit=0,Above=0,Gap0=0;
    int32 Counted=0,DazeHits=0;
    bool Provoked=false,Winded=false,Committed=false;
    FVector Refuge{};
    void Perceive(AGroveRunner* Player,double Dt);
    void Crack(const FVector& At);
    void ChooseFlight();
    void IdleVelis(AGroveRunner* Player,double Dt);
    bool StepHog(AGroveRunner* Player,double Want,double Turn,double Pace,double Push,double Dt,bool Blind=false);
    void FightKeiler(AGroveRunner* Player,double Dt);
    void FleeHog();
    void IdleHog(AGroveRunner* Player,double Dt);
    void JageRaubtier(AGroveRunner* Player,double Dt);
    void PoseRaubtier(double Dt);
    UPROPERTY() TObjectPtr<AGlutmaehne> Katze;
    FVector KatzeKopf=FVector(59,0,98),KatzeBrust=FVector(18,0,79);
    double LungeYaw=0,LungePace=0,Lift=0;
    enum class ECharge {Guard,Warn,Rush,Rest,Retreat,Flank,Hook};
    double Side=1,LockTime=0;
    int Passes=0;
    ECharge Charge=ECharge::Guard;
    double Clock=0,Yaw=0,Gallop=0;
    bool ShotNoise=false,Shortcut=false;
    void CallWild(int Kind,bool Hurt=false);
    void Wildlife(AGroveRunner* Player,double Dt);
};

UCLASS()
class SPIELPROTOTYP_API AGroveHUD : public AHUD
{
    GENERATED_BODY()
public:
    AGroveHUD();
    virtual void DrawHUD() override;
    UPROPERTY() TObjectPtr<class UFont> Letters;
};
