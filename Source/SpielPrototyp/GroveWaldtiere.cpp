#include "GroveWaldtiere.h"
#include "GroveGameMode.h"
#include "GroveTageslauf.h"
#include "GroveKlang.h"
#include "GrovePose.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

using namespace GroveArt;
using VelisPose::Ease; using VelisPose::Pitch; using VelisPose::Middle;

namespace {
void Damp(double& value,double target,double rate,double dt){value+=(target-value)*(1.-FMath::Exp(-rate*dt));}
// Tools/Tiere/Waldtiere.py rebuilds these assets and must not find them held by a class.
bool Importing(){return FParse::Param(FCommandLine::Get(),TEXT("TiereImport"));}
FQuat Yawed(double degrees){return FRotator(0,degrees,0).Quaternion();}
}

AWaldtier::AWaldtier()
{
    Leib=CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Leib"));
    Leib->SetupAttachment(GetRootComponent());
    Leib->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Leib->SetUsingAbsoluteLocation(true);Leib->SetUsingAbsoluteRotation(true);Leib->SetUsingAbsoluteScale(true);
    Leib->BoundsScale=1.6f;
    Leib->LDMaxDrawDistance=16000.f;
}

void AWaldtier::BeginPlay()
{
    Super::BeginPlay();
    Zeit=Dice.FRandRange(0.f,60.f);Takt=Dice.FRand();Seite=Dice.FRand()<.5f?-1.:1.;
}

void AWaldtier::Setze(USkeletalMesh* skin)
{
    if(!skin)return;
    Leib->SetSkinnedAssetAndUpdate(skin);
    const auto& ref=skin->GetRefSkeleton();
    Bind.Reset();Eltern.Reset();Knochen.Reset();
    for(int b=0;b<ref.GetNum();++b)
    {
        const int p=ref.GetParentIndex(b);
        Eltern.Add(p);
        Bind.Add(p<0?ref.GetRefBonePose()[b]:ref.GetRefBonePose()[b]*Bind[p]);
        Knochen.Add(ref.GetBoneName(b),b);
    }
    Pos.SetNum(Bind.Num());Rot.Init(FQuat::Identity,Bind.Num());
}

void AWaldtier::Masse(double eye,double girth,const V& centre,const V& extent)
{
    Eye=eye*Groesse;Girth=girth*Groesse;HitCentre=centre*Groesse;HitExtent=extent*Groesse;
}

void AWaldtier::Folge(int32 bone,int32 parent,const FQuat& turn)
{
    Pos[bone]=Pos[parent]+Rot[parent].RotateVector(Ruhe(bone)-Ruhe(parent));Rot[bone]=turn;
}

AWaldtier::FSchritt AWaldtier::Schritt(double phase,double duty,double length,double lift)
{
    FSchritt s;const double p=FMath::Frac(phase),half=duty*length*.5;
    if(p<duty)
    {
        // On the ground the foot moves back exactly as fast as the body moves on.
        s.Vor=half-p*length;
        const double u=p/duty;
        s.Neig=1.-2.*u;s.Fuss=-26.*Ease((u-.62)/.38)+7.*(1.-Ease(u/.18));
        return s;
    }
    const double u=(p-duty)/(1.-duty),e=Ease(u);
    s.Stand=0;s.Vor=FMath::Lerp(-half,half,e);
    s.Hub=lift*FMath::Pow(FMath::Sin(UE_DOUBLE_PI*FMath::Pow(u,.82)),1.15);
    s.Neig=FMath::Lerp(-1.,1.,e);
    s.Fuss=-26.*(1.-u)-46.*FMath::Sin(UE_DOUBLE_PI*FMath::Min(1.,u*1.25))+7.*Ease((u-.8)/.2);
    return s;
}

void AWaldtier::Bein(const TCHAR* un,const TCHAR* mn,const TCHAR* sn,const TCHAR* fn,int32 side,int32 body,const FSchritt& step,double pole,double fold)
{
    const int upper=Id(un,side),middle=Id(mn,side),shank=Id(sn,side),foot=Id(fn,side);
    const V hip=Pos[body]+Rot[body].RotateVector(Ruhe(upper)-Ruhe(body));
    V sole=Ruhe(foot)+V(step.Vor,0,step.Hub);
    // Feet follow the floor, close to the camera only.
    if(Liegt<.01 && Leib->IsVisible())
        if(const auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
        {
            const FTransform frame=Rahmen();const V at=frame.TransformPosition(V(sole.X,sole.Y,0));
            sole.Z+=FMath::Clamp((game->GroundZ(at)-at.Z)/Groesse,-.16*hip.Z,.20*hip.Z)*(1.-.4*FMath::Clamp(step.Hub/20.,0.,1.));
        }
    // The shank leans with the step and folds up while the foot swings through.
    const double swing=step.Stand>0.?0.:FMath::Clamp(step.Hub/FMath::Max(1.,.22*hip.Z),0.,1.);
    const FQuat lean=Pitch(step.Neig*17.-fold*swing);
    V heel=sole+lean.RotateVector(Ruhe(shank)-Ruhe(foot));
    const V asked=heel;
    const double a=(Ruhe(middle)-Ruhe(upper)).Size(),b=(Ruhe(shank)-Ruhe(middle)).Size();
    const V knee=Middle(hip,heel,V(pole,(side?1.:-1.)*.16,.05),a,b);
    sole+=heel-asked;
    Pos[upper]=hip;Pos[middle]=knee;Pos[shank]=heel;Pos[foot]=sole;
    Rot[upper]=FQuat::FindBetweenVectors(Ruhe(middle)-Ruhe(upper),knee-hip);
    Rot[middle]=FQuat::FindBetweenVectors(Ruhe(shank)-Ruhe(middle),heel-knee);
    Rot[shank]=FQuat::FindBetweenVectors(Ruhe(foot)-Ruhe(shank),sole-heel);
    Rot[foot]=Pitch(step.Fuss);
}

void AWaldtier::Kette(const TArray<FString>& names,double stiff,double sag)
{
    FKette k;k.Straff=stiff;k.Fall=sag;
    for(const auto& n:names)if(const int* i=Knochen.Find(FName(*n)))k.Glied.Add(*i);
    if(k.Glied.Num()){k.Ende.SetNumZeroed(k.Glied.Num());Ketten.Add(k);}
}

FTransform AWaldtier::Rahmen() const {return FTransform(FRotator(Neigung,Yaw,0),GetActorLocation(),V(Groesse));}

void AWaldtier::Wehe(double dt)
{
    const FTransform frame=Rahmen();
    int n=0;
    for(auto& k:Ketten)
    {
        ++n;
        int parent=Eltern[k.Glied[0]];
        for(int i=0;i<k.Glied.Num();++i)
        {
            const int bone=k.Glied[i];
            // Length and rest direction towards the next joint, the last one goes on like the one before.
            const V rest=i+1<k.Glied.Num()?Ruhe(k.Glied[i+1])-Ruhe(bone):i?Ruhe(bone)-Ruhe(k.Glied[i-1]):Ruhe(bone)-Ruhe(parent);
            Pos[bone]=Pos[parent]+Rot[parent].RotateVector(Ruhe(bone)-Ruhe(parent));
            const V from=frame.TransformPosition(Pos[bone]);
            const double wave=FMath::Sin(Zeit*(2.3+3.4*Lauf)-i*.9+n*1.7)*(.035+.05*Lauf)*(i+1);
            const V soft=(Rot[parent].RotateVector(rest)+V(-.12*Lauf,wave*.7,wave-k.Fall*(i+1)*.12)*rest.Size());
            const V want=from+frame.TransformVector(soft.GetSafeNormal()*rest.Size());
            V& end=k.Ende[i];
            if(Neu || V::DistSquared(end,want)>FMath::Square(260.*Groesse))end=want;
            end+=(want-end)*(1.-FMath::Exp(-k.Straff/(1.+.35*i)*dt));
            const V dir=frame.InverseTransformVector(end-from).GetSafeNormal(1.e-6,rest);
            end=from+frame.TransformVector(dir*rest.Size());
            Rot[bone]=FQuat::FindBetweenVectors(Rot[parent].RotateVector(rest),dir)*Rot[parent];
            parent=bone;
        }
    }
}

void ALaufvogel::Klinge(AGroveGameMode& game,bool scare,bool beat)
{
    const bool chick=Form==ELaufvogelForm::Kueken;const double pitch=(chick?1.5:Form==ELaufvogelForm::Hengst?.84:1.06)*(1.+.04*Seite);
    if(scare)game.Klang->PlayAt(chick?TEXT("Vogel_Ruf"):TEXT("Velis_Schnauben"),GetActorLocation()+Up*Eye,.9,pitch,UGroveKlang::Fx,6500);
    if(beat && Pace>Walk*.6)game.Klang->PlayAt(TEXT("Huf"),GetActorLocation(),FMath::Lerp(.22,.8,Lauf)*(chick?.5:1.),pitch*.95,UGroveKlang::Fx,3600);
}

void AWaldtier::Pose(double dt)
{
    if(Bind.IsEmpty())return;
    Zeit+=dt;
    const auto* pc=GetWorld()->GetFirstPlayerController();
    const V eye=pc && pc->PlayerCameraManager?pc->PlayerCameraManager->GetCameraLocation():GetActorLocation();
    const double away=V::Dist(eye,GetActorLocation());
    double dust=0.;
    if(Health<=0.)
    {
        // It lies there for a while, then dissolves into gold like the big prey.
        dust=Taken?FMath::Clamp(Since/1.5,.01,1.2):FMath::Clamp((Fallen-90.)/2.4,0.,1.2);
        if(Rueckkehr>0. && Fallen>Rueckkehr && away>7000.)
        {
            Health=1.;Fallen=0.;Pace=Panic=Since=0.;Taken=false;SetActorHiddenInGame(false);Mind=FSenses();Pause=4.;Neu=true;dust=0.;
            SetActorLocation(Home);
        }
    }
    const bool seen=dust<1. && away<16000.;
    Leib->SetVisibility(seen);
    Leib->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),dust>0.?float(FMath::Max(.002,dust)):0.f);
    const double step=Gait-Weg;Weg=Gait;
    Damp(Lauf,FMath::Clamp((Pace-Walk*1.5)/FMath::Max(1.,Run*.8-Walk*1.5),0.,1.),6.,dt);
    const double turned=dt>0.?FRotator::NormalizeAxis(Yaw-Gier)/dt:0.;Gier=Yaw;
    Damp(Lehne,FMath::Clamp(turned*.075,-13.,13.)*Lauf,6.,dt);
    Liegt=Health<=0.?Ease(Fallen/.85):0.;
    // One cycle covers more ground the faster it runs, so the legs never whirl.
    const double high=Eye*.62;
    const double before=Takt;
    Takt+=step/FMath::Max(1.,high*FMath::Lerp(1.5,Schrittweite(),Lauf));
    const bool scare=Mind.Mood==EMood::Alarm && Vorher!=EMood::Alarm && Health>0.;Vorher=Mind.Mood;
    if(away<6500.)if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
    {
        const bool beat=FMath::FloorToInt(before*2.)!=FMath::FloorToInt(Takt*2.);
        if(scare || beat)Klinge(*game,scare,beat);
    }
    if(!seen){Neu=true;return;}
    if(away>4500. && !Leib->WasRecentlyRendered(.4f)){Neu=true;return;}
    if(const auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
    {
        const V here=GetActorLocation(),dir=FRotator(0,Yaw,0).Vector()*FMath::Max(50.,Girth);
        const double rise=game->GroundZ(here+dir)-game->GroundZ(here-dir);
        Damp(Neigung,FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(rise,dir.Size()*2.)),-32.,32.)*.55*(1.-Liegt),7.,dt);
    }
    const int root=Id(TEXT("root"));
    Pos[0]=Ruhe(0);Rot[0]=FQuat::Identity;Pos[root]=Ruhe(root);Rot[root]=FQuat::Identity;
    Bewege(dt);
    if(Liegt>0.)
    {
        // Sinks to one side, the whole pose turns with it.
        const V heart=Ruhe(Id(TEXT("spine")));const double width=Girth/Groesse*.62;
        const FQuat over(V(1,0,0),FMath::DegreesToRadians(Seite*86.*Liegt));
        const V down(0,0,FMath::Lerp(heart.Z,width,Liegt));
        for(int b=0;b<Pos.Num();++b){Pos[b]=down+over.RotateVector(Pos[b]-V(0,0,heart.Z));Pos[b].Z=FMath::Max(Pos[b].Z,FMath::Lerp(-40.,1.5,Liegt));Rot[b]=over*Rot[b];}
    }
    Wehe(dt);
    if(Liegt>0.)for(const auto& k:Ketten)for(int b:k.Glied)Pos[b].Z=FMath::Max(Pos[b].Z,1.5);
    Neu=false;
    const FTransform frame=Rahmen();
    Leib->SetWorldTransform(frame);
    auto& out=Leib->BoneSpaceTransforms;
    if(out.Num()!=Bind.Num())return;
    Welt.SetNum(Bind.Num());
    for(int b=0;b<Bind.Num();++b)
    {
        const auto& rest=Bind[b];
        Welt[b]=Eltern[b]<0 || b==root?rest:FTransform((Rot[b]*rest.GetRotation()).GetNormalized(),Pos[b],rest.GetScale3D());
        out[b]=Eltern[b]<0?Welt[b]:Welt[b].GetRelativeTransform(Welt[Eltern[b]]);
    }
    Leib->MarkRefreshTransformDirty();
    Leib->RefreshBoneTransforms();
}

// ---------------------------------------------------------------- Laufvogel
ALaufvogel::ALaufvogel()
{
    Herd=TEXT("Laufvogel");HerdRange=3600;
    Walk=150;Run=1560;Push=1250;Turn=150;Roam=2600;Leash=9500;Damage=.45;
    Senses.Sight=3400;Senses.Edge=150;Senses.Hearing=.9;Senses.Smell=1300;Senses.Nerve=1.1;Senses.Patience=5;Senses.Safe=4200;Senses.LookBack=6;
    Formen.SetNum(4);
    if(Importing())return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> A(TEXT("/Game/Characters/Laufvogel/SK_Laufvogel_Flamme.SK_Laufvogel_Flamme"));
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> B(TEXT("/Game/Characters/Laufvogel/SK_Laufvogel_Hengst.SK_Laufvogel_Hengst"));
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> C(TEXT("/Game/Characters/Laufvogel/SK_Laufvogel_Nebel.SK_Laufvogel_Nebel"));
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> D(TEXT("/Game/Characters/Laufvogel/SK_Laufvogel_Kueken.SK_Laufvogel_Kueken"));
    Formen[0]=A.Object;Formen[1]=B.Object;Formen[2]=C.Object;Formen[3]=D.Object;
}

void ALaufvogel::BeginPlay()
{
    const int form=int(Form);
    // Every form has its own nature, not only its own body.
    if(Form==ELaufvogelForm::Hengst){Run=1420;Walk=135;Turn=120;Damage=.32;Senses.Nerve=.85;}
    if(Form==ELaufvogelForm::Nebel){Run=1740;Turn=140;Damage=.55;Senses.Sight=4100;Senses.Nerve=1.35;}
    if(Form==ELaufvogelForm::Kueken){Groesse*=.46;Run=1180;Walk=110;Push=1700;Turn=260;Damage=1;Senses.Sight=2200;Roam=1500;}
    Super::BeginPlay();
    Setze(Formen[form]);
    if(Bind.IsEmpty())return;
    const V head=Ruhe(Id(TEXT("head"))),spine=Ruhe(Id(TEXT("spine")));
    Masse(head.Z,Form==ELaufvogelForm::Kueken?46.:52.,V(2,0,spine.Z+4.),V(58,30,40));
    for(const TCHAR* side:{TEXT("_l"),TEXT("_r")})for(int i=0;i<7;++i)
        Kette({FString::Printf(TEXT("p%d0%s"),i,side),FString::Printf(TEXT("p%d1%s"),i,side),FString::Printf(TEXT("p%d2%s"),i,side)},8.5,.35);
    for(int i=0;i<5;++i)Kette({FString::Printf(TEXT("mane%d0"),i),FString::Printf(TEXT("mane%d1"),i)},10.,.3);
}

double ALaufvogel::Schrittweite() const {return 3.1;}

void ALaufvogel::Bewege(double dt)
{
    const bool dead=Health<=0.;
    const double run=Lauf*(1.-Liegt),go=FMath::Clamp(Pace/FMath::Max(1.,Walk),0.,1.)*(1.-Liegt);
    Damp(Friss,dead?0.:Feeding,3.2,dt);
    Damp(Hals,dead?-.6:Mind.Attentive() && Mind.Mood!=EMood::Alarm?1.:0.,5.,dt);
    const int hips=Id(TEXT("hips")),spine=Id(TEXT("spine")),chest=Id(TEXT("chest")),tail=Id(TEXT("tail"));
    const int neck[]={Id(TEXT("neck_1")),Id(TEXT("neck_2")),Id(TEXT("neck_3")),Id(TEXT("neck_4"))},head=Id(TEXT("head")),jaw=Id(TEXT("jaw"));
    const double H=Ruhe(Id(TEXT("femur"),0)).Z,duty=FMath::Lerp(.63,.34,run),length=Eye/Groesse*.62*FMath::Lerp(1.5,Schrittweite(),Lauf);
    const double beat=2.*UE_DOUBLE_PI*(Takt-duty*.5),breath=FMath::Sin(Zeit*1.9);
    // Walking it is highest over the standing leg, running it flies between two steps.
    const double bob=FMath::Cos(2.*beat)*FMath::Lerp(1.6,-5.5,run)*go,sway=FMath::Cos(beat)*(1.-run*.55)*go;
    const double sink=H*(.035+.055*run+.10*Friss+.22*Liegt);
    const FQuat trunk=FRotator(-17.*Friss-3.*run+2.4*FMath::Sin(2.*beat)*run+.5*breath,2.6*FMath::Sin(beat)*go,-1.7*sway+Lehne).Quaternion();
    const V pivot(-8,0,H);
    auto rigid=[&](int bone){Pos[bone]=pivot+V(0,2.2*sway,bob-sink+.5*breath)+trunk.RotateVector(Ruhe(bone)-pivot);Rot[bone]=trunk;};
    rigid(hips);rigid(spine);rigid(chest);
    Rot[hips]=trunk*Yawed(-2.*FMath::Sin(beat)*go);
    for(int s=0;s<2;++s)
    {
        FSchritt step=Schritt(Takt+(s?.5:0.),duty,length*go,FMath::Lerp(.13,.36,run)*H);
        step.Hub*=go;step.Neig*=go;step.Fuss*=go;
        if(go<.02 && !dead)step=FSchritt();
        if(go<.02 || dead)step.Neig=0;
        // A wounded animal drags one leg.
        if(Health<.95 && !dead && (Seite>0.)==(s==1))step.Hub*=.45;
        if(dead){step.Vor=(s?26.:-12.)*Liegt;step.Hub=H*.20*Liegt;step.Fuss=-35.*Liegt;}
        Bein(TEXT("femur"),TEXT("tibia"),TEXT("hock"),TEXT("hoof"),s,hips,step,1.,FMath::Lerp(34.,86.,run));
    }
    // The neck carries the head like a goose: it reaches down to feed, stretches when alert and lies forward in a run.
    const double turn=HeadTurn*(1.-Friss)*(1.-Liegt),peck=Friss*FMath::Max(0.,FMath::Sin(Zeit*2.1))*FMath::Sin(Zeit*7.3);
    const double down[]={-46.,-88.,-120.,-138.},yaws[]={.14,.36,.60,.82};
    int parent=chest;
    for(int i=0;i<4;++i)
    {
        const double share=(i+1)*.25;
        const double p=down[i]*Friss-(13.+9.*share)*run+4.*FMath::Sin(2.*beat+.8)*run*share+(7.*Hals)*(1.-share*.4)+1.6*FMath::Sin(2.*beat)*go*(1.-run)+1.2*breath*share+4.*peck*share-34.*share*Liegt;
        Folge(neck[i],parent,trunk*FRotator(p,yaws[i]*turn,-Lehne*share).Quaternion());parent=neck[i];
    }
    const FQuat face=FRotator(-52.*Friss+7.*peck+4.*Hals-5.*run-10.*Liegt+1.3*FMath::Sin(Zeit*.9),turn+3.*FMath::Sin(Zeit*.53)*(1.-run),5.*FMath::Sin(Zeit*.37)*(1.-run)).Quaternion();
    Folge(head,parent,face);
    const double chew=Friss*(.5+.5*FMath::Sin(Zeit*8.5)),pant=run*(.5+.5*FMath::Sin(2.*beat));
    Folge(jaw,head,face*Pitch(-6.*chew-8.*pant-7.*Liegt));
    for(int s=0;s<2;++s)
    {
        const double side=s?1.:-1.,flick=FMath::Pow(FMath::Max(0.,FMath::Sin(Zeit*(.9+.27*s)+s*2.3)),18.)*34.;
        // Ears: forward when it listens, flat back in flight.
        Folge(Id(TEXT("ear"),s),head,face*FRotator(-14.*Hals+44.*run+12.*Liegt,side*(flick+12.*Friss),side*6.*Friss).Quaternion());
        const double open=run*(.55+.45*FMath::Abs(FMath::Sin(Lehne*.12)))+.25*FMath::Max(0.,side*Lehne/13.);
        Folge(Id(TEXT("wing"),s),chest,trunk*FRotator(5.*open*FMath::Sin(2.*beat),-side*15.*open,-side*12.*open).Quaternion());
    }
    Folge(tail,hips,Rot[hips]*FRotator(-9.*run+14.*Friss+3.*FMath::Sin(Zeit*1.3),5.*FMath::Sin(Zeit*.8)*(1.-run)-Lehne,0).Quaternion());
}

// ---------------------------------------------------------------- Federhase und Schleierfuchs
AKleintier::AKleintier()
{
    HerdRange=1400;Leash=6000;Damage=1;Turn=320;Push=2600;
    Senses.Edge=155;Senses.Hearing=1.15;Senses.Smell=1100;Senses.Patience=3.5;Senses.Safe=2600;Senses.LookBack=4;
    Formen.SetNum(2);
    if(Importing())return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> A(TEXT("/Game/Characters/Kleintier/SK_Kleintier_Hase.SK_Kleintier_Hase"));
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> B(TEXT("/Game/Characters/Kleintier/SK_Kleintier_Fuchs.SK_Kleintier_Fuchs"));
    Formen[0]=A.Object;Formen[1]=B.Object;
}

void AKleintier::BeginPlay()
{
    const bool hare=Form==EKleintierForm::Federhase;
    if(hare){Herd=TEXT("Federhase");Walk=120;Run=1300;Roam=1100;Groesse*=1.25;Senses.Sight=2300;}
    else {Herd=NAME_None;Walk=115;Run=1220;Roam=2400;Groesse*=1.2;Senses.Sight=2700;Senses.Nerve=.9;Senses.Smell=1900;}
    Super::BeginPlay();
    Setze(Formen[int(Form)]);
    if(Bind.IsEmpty())return;
    const V spine=Ruhe(Id(TEXT("spine")));
    Masse(Ruhe(Id(TEXT("head"))).Z,hare?17.:20.,V(4,0,spine.Z+2.),hare?V(32,11,15):V(42,11,16));
    for(const TCHAR* side:{TEXT("_l"),TEXT("_r")})
    {
        for(int i=0;i<4;++i)Kette({FString::Printf(TEXT("t%d0%s"),i,side),FString::Printf(TEXT("t%d1%s"),i,side),FString::Printf(TEXT("t%d2%s"),i,side),FString::Printf(TEXT("t%d3%s"),i,side)},hare?11.:7.5,.25);
    }
}

double AKleintier::Schrittweite() const {return Form==EKleintierForm::Federhase?5.2:4.4;}

void AKleintier::Bewege(double dt)
{
    const bool dead=Health<=0.,hare=Form==EKleintierForm::Federhase;
    const double run=Lauf*(1.-Liegt),go=FMath::Clamp(Pace/FMath::Max(1.,Walk),0.,1.)*(1.-Liegt);
    Damp(Friss,dead?0.:Feeding,4.,dt);
    // The hare sits up on its haunches to look around.
    Damp(Sitz,hare && !dead && go<.1 && Mind.Attentive() && Mind.Mood!=EMood::Alarm?1.:0.,7.,dt);
    Damp(Ohr,dead?.6:run>.3?1.:Mind.Attentive()?-.25:Friss*.35,6.,dt);
    if(!hare)
    {
        // Leaves of the fox glow at night and rest by day.
        const double day=AGroveTageslauf::Helligkeit(this);
        Leib->SetScalarParameterValueOnMaterials(TEXT("Glut"),float(FMath::Lerp(1.,.22,day)*(.88+.12*FMath::Sin(Zeit*1.4))));
    }
    const int hips=Id(TEXT("hips")),spine=Id(TEXT("spine")),chest=Id(TEXT("chest")),neck=Id(TEXT("neck")),head=Id(TEXT("head")),jaw=Id(TEXT("jaw")),tail=Id(TEXT("tail"));
    const double H=Ruhe(hips).Z,length=Eye/Groesse*.62*FMath::Lerp(1.5,Schrittweite(),Lauf);
    // The hare always hops, the fox changes from a walk into a gallop.
    const double hop=hare?1.:Ease(run*1.6),duty=FMath::Lerp(hare?.50:.62,.30,run);
    const double beat=2.*UE_DOUBLE_PI*Takt,breath=FMath::Sin(Zeit*2.6);
    const double leap=hop*go*FMath::Lerp(hare?.45:.3,1.,run);
    const double bob=leap*H*.13*FMath::Sin(beat-.6)+(1.-hop)*go*.8*FMath::Cos(2.*beat);
    const double rock=leap*11.*FMath::Cos(beat-.3),flex=leap*15.*FMath::Sin(beat+.5);
    const double sink=H*(.05*run+.10*Friss+.13*Sitz+.15*Liegt);
    const FQuat trunk=FRotator(-11.*Friss+rock+44.*Sitz+.7*breath,2.2*FMath::Sin(beat)*go*(1.-hop),Lehne*1.2).Quaternion();
    const V pivot=Ruhe(hips);
    auto place=[&](int bone,const FQuat& q){Pos[bone]=pivot+V(0,0,bob-sink)+trunk.RotateVector(Ruhe(bone)-pivot);Rot[bone]=q;};
    place(hips,trunk*Pitch(-flex*.6));place(spine,trunk);
    Pos[chest]=Pos[spine]+(trunk*Pitch(flex*.35)).RotateVector(Ruhe(chest)-Ruhe(spine));Rot[chest]=trunk*Pitch(flex*.5);
    for(int f=0;f<2;++f)for(int s=0;s<2;++s)
    {
        // Order of the feet: walk hind left, fore left, hind right, fore right. Leap: hind pair, then fore pair.
        const double slow=(s?.5:0.)+(f?.25:0.),fast=(f?.52:0.)+(s?(f?.10:.05):0.);
        FSchritt step=Schritt(Takt+FMath::Lerp(slow,fast,hop),duty,length*go,FMath::Lerp(.16,.42,run)*H);
        step.Hub*=go;step.Neig*=go;step.Fuss*=go;
        if(go<.02)step=FSchritt();
        if(go<.02 || dead)step.Neig=0;
        // The body flies further than the legs reach: hind legs push off behind, fore legs land ahead.
        const double reach=(f?.75:.9)*H;
        step.Vor=reach*FMath::Tanh(step.Vor/reach);
        if(dead){step.Vor=(f?8.:-6.)*Liegt;step.Hub=H*.12*Liegt;}
        if(f && Sitz>.01)
        {
            // Fore paws hang in front of the chest.
            const V paw=Pos[chest]+Rot[chest].RotateVector(Ruhe(Id(TEXT("toe"),s))-Ruhe(chest)+V(3,0,9));
            const V rest=Ruhe(Id(TEXT("toe"),s));
            step.Vor=FMath::Lerp(step.Vor,paw.X-rest.X,Sitz);step.Hub=FMath::Lerp(step.Hub,paw.Z-rest.Z,Sitz);step.Fuss-=50.*Sitz;step.Stand=1;
        }
        if(f)Bein(TEXT("fore"),TEXT("elbow"),TEXT("wrist"),TEXT("toe"),s,chest,step,-1.,FMath::Lerp(28.,70.,run));
        else Bein(TEXT("femur"),TEXT("tibia"),TEXT("hock"),TEXT("heel"),s,hips,step,1.,FMath::Lerp(18.,52.,run));
    }
    const double turn=HeadTurn*(1.-Friss)*(1.-Liegt),nibble=Friss*FMath::Sin(Zeit*9.);
    const FQuat face=FRotator(-34.*Friss+1.6*nibble+3.*FMath::Sin(Zeit*.8)*(1.-run)-rock*.15,turn,4.*FMath::Sin(Zeit*.45)*(1.-run)).Quaternion();
    Folge(neck,chest,Rot[chest]*FRotator(-40.*Friss-10.*run-20.*Sitz-rock*.6,turn*.45,0).Quaternion());
    Folge(head,neck,face);
    Folge(jaw,head,face*Pitch(-4.*FMath::Max(0.,nibble)-6.*run));
    for(int s=0;s<2;++s)
    {
        const double side=s?1.:-1.,flick=FMath::Pow(FMath::Max(0.,FMath::Sin(Zeit*(1.2+.31*s)+s*1.9)),14.)*26.;
        const FQuat root=face*FRotator((hare?26.:38.)*Ohr,side*(flick*.6+8.*Ohr),side*(-6.*Ohr+flick*.3)).Quaternion();
        Folge(Id(TEXT("ear0"),s),head,root);
        Folge(Id(TEXT("ear1"),s),Id(TEXT("ear0"),s),root*Pitch(14.*Ohr*Lauf+5.*FMath::Sin(beat+1.)*run+2.*FMath::Sin(Zeit*1.7+s)));
    }
    Folge(tail,hips,Rot[hips]*FRotator(-6.*run+10.*Friss-24.*Sitz,(hare?3.:7.)*FMath::Sin(Zeit*1.1)*(1.-run),0).Quaternion());
}
