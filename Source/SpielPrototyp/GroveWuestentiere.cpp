#include "GroveWuestentiere.h"
#include "GroveGameMode.h"
#include "GroveKlang.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

ASandlaeufer::ASandlaeufer()
{
    // The tall runner of the open plain: long sight, fast, shy.
    Form=ELaufvogelForm::Nebel;Herd=TEXT("Sandlaeufer");HerdRange=4800;Roam=3400;Leash=11000;
    if(FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Skin(TEXT("/Game/Characters/Wuestentiere/SK_Laufvogel_Sand.SK_Laufvogel_Sand"));
    Formen[int(ELaufvogelForm::Nebel)]=Skin.Object;
}

ASandfuchs::ASandfuchs()
{
    Form=EKleintierForm::Schleierfuchs;
    if(FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Skin(TEXT("/Game/Characters/Wuestentiere/SK_Kleintier_Sandfuchs.SK_Kleintier_Sandfuchs"));
    Formen[int(EKleintierForm::Schleierfuchs)]=Skin.Object;
}

AKronengnu::AKronengnu()
{
    if(!FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))
    {
        static ConstructorHelpers::FObjectFinder<USkeletalMesh> Skin(TEXT("/Game/Characters/Kronengnu/SK_Kronengnu.SK_Kronengnu"));
        Haut=Skin.Object;
    }
    Herd=TEXT("Kronengnu");HerdRange=5200;Walk=125;Run=2260;Push=1350;Turn=115;Roam=1500;Leash=1.e7;Climb=.9;Eye=140;Girth=50;Damage=.5;
    HitCentre=FVector(0,0,112);HitExtent=FVector(78,26,46);
    Senses.Sight=4000;Senses.Edge=155;Senses.Hearing=1.05;Senses.Smell=2300;Senses.Nerve=1.15;Senses.Safe=7500;Senses.Patience=6;Senses.LookBack=6;
    SchrittGehen=105;SchrittRennen=400;Heben=17;Federn=15;Beugen=50;
}

void AKronengnu::BeginPlay()
{
    // The young ones keep up, but only just.
    if(Groesse<.85){Run*=.955;Damage=.9;}
    HitCentre*=Groesse;HitExtent*=Groesse;Eye*=Groesse;Girth*=FMath::Sqrt(Groesse);
    Super::BeginPlay();
}

FVector AKronengnu::Fluchtweg(AGroveGameMode& game,const FVector& way)
{
    const auto& track=game.Escape;const int n=track.Num();
    if(n<8)return way;
    const FVector here=GetActorLocation();
    int near=0;double best=1.e18;
    for(int i=0;i<n;++i){const double d=FVector::DistSquared2D(track[i],here);if(d<best){best=d;near=i;}}
    const FVector along=(track[(near+1)%n]-track[(near+n-1)%n]).GetSafeNormal2D(),out(along.Y,-along.X,0);
    const FVector from=here-Mind.Focus;
    // The direction is chosen once per scare. Only a hunter who suddenly stands in the way turns the herd.
    if(Sinn==0. || Mind.Age<.25 || (from.Size2D()<1500. && from.GetSafeNormal2D().Dot(along)*Sinn<-.72))
    {
        double wish=way.Dot(along);
        for(const auto& other:game.Herd)if(const auto* mate=Cast<AKronengnu>(other.Get());mate && mate!=this && mate->Herd==Herd && mate->Sinn!=0. && mate->Mind.Mood==EMood::Alarm && Mind.Age<.25)wish+=mate->Sinn*.4;
        Sinn=wish>=0.?1.:-1.;
    }
    // Each animal has a lane of its own, the hunter pushes it aside, the edge of the track pulls it back.
    const double side=(here-track[near]).Dot(out),lane=((GetUniqueID()*37)%100-50.)*42.;
    double across=FMath::Clamp((lane-side)/2600.,-.8,.8);
    if(from.Size2D()<1600.)across+=(from.Dot(out)>0.?1.:-1.)*.55*(1.-from.Size2D()/1600.)*(FMath::Abs(side)<3300.?1.:0.);
    return (along*Sinn+out*across).GetSafeNormal2D();
}

void AKronengnu::Pose(double dt)
{
    const double far=Nahe();
    auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    if(Health>0.)
    {
        if(Mind.Mood==EMood::Alarm && Vorher!=EMood::Alarm && game && game->Klang && far<7000.)game->Klang->PlayAt(TEXT("Gnu_Ruf"),GetActorLocation()+FVector(0,0,Eye),.8,Dice.FRandRange(.86f,1.1f)/FMath::Sqrt(Groesse),UGroveKlang::Forest,9000);
        // Settled again: this is home now, nobody walks back half a lap.
        if(Mind.Mood==EMood::Calm && Vorher!=EMood::Calm){Home=Goal=GetActorLocation();Sinn=0.;}
        const int before=FMath::FloorToInt(Hufe);Hufe+=(Gait-Weg)/(FMath::Lerp(105.,400.,FMath::Clamp(Pace/1400.,0.,1.))*Groesse)*2.;Weg=Gait;
        if(FMath::FloorToInt(Hufe)!=before && far<4200. && Pace>300. && game && game->Klang)game->Klang->PlayAt(TEXT("Huf"),GetActorLocation(),.34+.3*FMath::Clamp(Pace/2200.,0.,1.),Dice.FRandRange(.74f,.9f),UGroveKlang::Forest,5200);
    }
    Vorher=Mind.Mood;
    // Far away every third picture is enough, out of sight none.
    Pausiert+=dt;
    if(far>19000. || (far>5200. && Pausiert<(far>10000.?.07:.034)))return;
    const double step=Pausiert;Pausiert=0.;
    if(Health<=0.)Koerper->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),Taken?float(FMath::Clamp(Since/1.5,.01,1.2)):0.f);
    Super::Pose(step);
}

AGlutmaehne::AGlutmaehne()
{
    if(!FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))
    {
        static ConstructorHelpers::FObjectFinder<USkeletalMesh> Skin(TEXT("/Game/Characters/Glutmaehne/SK_Glutmaehne.SK_Glutmaehne"));
        Haut=Skin.Object;
    }
    Walk=210;Run=2850;SchrittGehen=88;SchrittRennen=420;Heben=13;Federn=16;Beugen=22;
}

UPoseableMeshComponent* AGlutmaehne::Bild() const {return Koerper;}

void AGlutmaehne::BeginPlay()
{
    Super::BeginPlay();
    if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())game->Herd.Remove(this);
}

void AGlutmaehne::Welt(TArray<FTransform>& out) const
{
    out=Koerper->GetComponentSpaceTransforms();
    const FTransform frame=Koerper->GetComponentTransform();
    for(auto& t:out)t*=frame;
}

void AGlutmaehne::Zeige(const FLage& pose,double dt)
{
    auto damp=[dt](double& value,double target,double rate){value+=(target-value)*(1.-FMath::Exp(-rate*dt));};
    Health=pose.Leben;Mind=pose.Sinne;HeadTurn=pose.Blick;Yaw=pose.Yaw;
    const bool dead=Health<=0.;
    // Low walls lift it for a moment. The body rises softly instead of jumping up in one frame.
    if(Hoehe==UE_BIG_NUMBER || FMath::Abs(Hoehe-pose.Ort.Z)>400.)Hoehe=pose.Ort.Z;
    damp(Hoehe,pose.Ort.Z,pose.Flug>0.?40.:16.);
    SetActorLocationAndRotation(FVector(pose.Ort.X,pose.Ort.Y,Hoehe),FRotator(0,Yaw,0));
    // In the air the legs stay stretched instead of running on.
    Pace=dead?FMath::Max(0.,Pace-2600.*dt):pose.Tempo;Gait+=Pace*dt*(pose.Flug>0.?.45:1.);
    Fallen=dead?Fallen+dt:0.;
    damp(Ducken,pose.Ducken,pose.Ducken>Ducken?6.:9.);
    damp(Glut,pose.Zorn,5.);damp(Atem,pose.Keuchen?1.:0.,4.);
    Feeding=0.;
    Taken=pose.Geborgen;Staub=Taken?FMath::Min(1.3,Staub+dt/2.1):0.;
    SetActorHiddenInGame(Staub>=1.);
    Koerper->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),Taken?float(FMath::Max(.002,Staub)):0.f);
    Koerper->SetScalarParameterValueOnMaterials(TEXT("Zorn"),float(Glut*(dead?0.:1.)));
    // Out of breath the flanks pump and the head hangs.
    if(Atem>.01)Ducken=FMath::Max(Ducken,Atem*(.22+.10*FMath::Sin(GetWorld()->GetTimeSeconds()*11.)));
    AVierbeiner::Pose(dt);
}
