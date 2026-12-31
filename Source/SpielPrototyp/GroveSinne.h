#pragma once
#include "CoreMinimal.h"
#include "GroveSinne.generated.h"

class AGroveRunner;

// Shared senses of all animals. A new species needs a set of traits, one FSenses and one call to Update per frame.
// It then reads Mood and Focus and decides for itself how it behaves. See Documentation/Tiere.md.
USTRUCT(BlueprintType)
struct FSenseTraits
{
    GENERATED_BODY()
    // Distance in cm at which an upright, walking hunter in the open can just be seen.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses",meta=(ClampMin="0")) double Sight=2800;
    // Half angles in degrees: sharp view ahead and weak view to the side. Behind that the animal is blind.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses") double Focus=60;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses") double Edge=140;
    // Multiplies the loudness of the hunter.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses",meta=(ClampMin="0")) double Hearing=1;
    // Distance in cm downwind of the hunter. 0: no sense of smell.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses",meta=(ClampMin="0")) double Smell=1700;
    // How fast suspicion grows.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses",meta=(ClampMin="0.01")) double Nerve=1;
    // Alarm ends after this many seconds without a sign of the hunter, provided he is farther away than Safe.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses") double Patience=4;
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses") double Safe=3500;
    // Seconds the animal looks back before it calms down.
    UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Senses") double LookBack=5;
};

// Calm: feeds. Listen: head up, looks towards the sign. Search: goes and checks. Alarm: flees or fights. Check: looks back whether the hunter is still there.
enum class EMood : uint8 {Calm,Listen,Search,Alarm,Check};

// What the hunter gives away in this frame. FPresence::Read is the only place that asks the figure.
struct FPresence
{
    FVector At=FVector::ZeroVector,Motion=FVector::ZeroVector;
    FVector Feet=FVector::ZeroVector;
    double Loud=0;      // cm, distance at which a normal ear just hears him
    double Height=180;  // cm above his feet
    double Light=1;     // below 1 in the dark, above 1 in glaring sun
    bool Low=false,Shot=false;
    FVector Wind=FVector(1,0,0);
    const AActor* Self=nullptr;
    static FPresence Read(const AGroveRunner& Runner,const FVector& Wind,bool Shot);
};

// Undergrowth that hides. Reads the painted plants of the level once.
struct FThicket
{
    struct FPlant {FVector3f Foot;float Radius,Height;};
    TMap<FIntPoint,TArray<FPlant>> Cells;
    int32 Count=0;
    bool Ready=false;
    void Build(UWorld* World);
    // 0: in the open, 1: fully hidden from this eye.
    double Cover(const FVector& Feet,double Height,const FVector& Eye) const;
};

struct FSenses
{
    EMood Mood=EMood::Calm;
    double Suspicion=0;     // 0..1, alarm at 1
    FVector Focus=FVector::ZeroVector;  // where the last sign came from
    double Lost=0;          // seconds since the last sign
    double Wary=0;          // seconds of raised attention after a scare
    double Clock=0,Age=0;   // time left and time spent in this mood
    double Hidden=0;        // cover of the hunter from this eye
    bool Sees=false,Hears=false,Smells=false;
    bool Attentive() const {return Mood!=EMood::Calm;}
    void Enter(EMood Next,double Seconds=0) {Mood=Next;Clock=Seconds;Age=0;}
    void Startle(const FVector& At) {Focus=At;Suspicion=1;Lost=0;if(Mood!=EMood::Alarm)Enter(EMood::Alarm);}
    // A sound that is not the hunter himself, for example an arrow in a trunk. Animals look there.
    void Sound(const FVector& Ear,const FVector& At,double Reach,const FSenseTraits& Traits);
    // Busy: 0..1, head down while feeding. Hold keeps the alarm, for example after a wound.
    void Update(UWorld* World,const FPresence& Hunter,const FThicket& Plants,const FVector& Eye,double Facing,const FSenseTraits& Traits,double Dt,double Busy=0,bool Hold=false);
};