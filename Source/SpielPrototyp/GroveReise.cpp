#include "GroveReise.h"
#include "GroveSpuer.h"
#include "GroveGameMode.h"
#include "GroveKlang.h"
#include "GroveRunner.h"
#include "GroveMovement.h"
#include "GroveArt.h"
#include "GroveTageslauf.h"
#include "GroveHeld.h"
#include "GroveBiom.h"
#include "Misc/ConfigCacheIni.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
using namespace GroveArt;

namespace {
// Lessons, blossom and title views stand in the table of the maps, see GroveBiom.cpp.
const Biom::FBiom* Hier=nullptr;
const Biom::FBiom& Ort(){return Hier?*Hier:Biom::Of(nullptr);}
int Letzte(){return Ort().Anzahl-1;}
}
int UGroveReise::LessonCount() const {return Ort().Anzahl;}
FString UGroveReise::Clock(double s)
{
    const int all=FMath::RoundToInt(s);
    return all>=3600?FString::Printf(TEXT("%d:%02d:%02d h"),all/3600,all/60%60,all%60):FString::Printf(TEXT("%d:%02d min"),all/60,all%60);
}
int UGroveReise::Done() const
{
    int n=0;if(Save)for(int i=0;i<3;++i)n+=Save->Taken[i]>0;return n;
}
double UGroveReise::Fade() const {return FMath::Clamp(PartTime/1.2,0.,1.);}

void UGroveReise::Begin(AGroveGameMode* owner)
{
    Game=owner;Hier=&Biom::Of(owner->GetWorld());
    Load();
    Eye=owner->GetWorld()->SpawnActor<ACameraActor>();
    Eye->GetCameraComponent()->bConstrainAspectRatio=false;
}
FString UGroveReise::SlotOf(int32 who) const {return Slot+Held::Of(who).Slot;}
void UGroveReise::Load()
{
    Save=Cast<UGroveSpielstand>(UGameplayStatics::LoadGameFromSlot(SlotOf(Game->Hero),0));
    if(!Save)Save=NewObject<UGroveSpielstand>(this);
    // A damaged or foreign file must never stop the game from starting.
    Save->Taken.SetNumZeroed(3);Save->Best.SetNumZeroed(3);
    Save->Lesson=FMath::Clamp(Save->Lesson,0,Letzte());Save->Quarry=FMath::Clamp(Save->Quarry,0,2);
    Save->Momentum=FMath::Clamp(Save->Momentum,0,2);Save->Appearance=FMath::Clamp(Save->Appearance,0,3);
}
void UGroveReise::Write()
{
    if(Save && UGameplayStatics::SaveGameToSlot(Save,SlotOf(Game->Hero),0))SavedFlash=2.4;
    else UE_LOG(LogTemp,Warning,TEXT("Spielstand konnte nicht geschrieben werden"));
}
void UGroveReise::Keep()
{
    auto* g=Game.Get();auto* pc=g?g->GetWorld()->GetFirstPlayerController():nullptr;
    auto* runner=pc?Cast<AGroveRunner>(pc->GetPawn()):nullptr;
    if(!runner || Holding())return;
    const auto* move=CastChecked<UGroveMovement>(runner->GetCharacterMovement());
    // Only firm ground counts, never the middle of a jump.
    if(Hunting() && move->IsMovingOnGround() && !runner->IsCrouched()){Save->Place=runner->GetActorLocation();Save->Yaw=pc->GetControlRotation().Yaw;}
    Save->Lesson=Step;Save->Quarry=g->Quarry;Save->Appearance=runner->Appearance;Save->Momentum=move->MomentumMode;
    if(const auto* day=AGroveTageslauf::Finde(g->GetWorld()))Save->Stunde=day->Uhr();
    Write();
}
void UGroveReise::Count(FName animal)
{
    if(!Save || animal.IsNone())return;
    ++Save->Weitere.FindOrAdd(animal);
    if(auto* g=Game.Get())g->Klang->Cue(TEXT("Zeichen_Schritt"));
    Keep();
}
void UGroveReise::Enter(EPart next)
{
    auto* g=Game.Get();auto* pc=g->GetWorld()->GetFirstPlayerController();
    Part=next;PartTime=0;Slide=0;Shot=-1;
    if(next==EPart::Ending && pc->GetPawn())pc->GetPawn()->SetActorRotation(FRotator(0,-52,0));
    if(Holding())pc->SetViewTarget(Eye);
    else if(pc->GetPawn())pc->SetViewTarget(pc->GetPawn());
    if(pc->PlayerCameraManager)pc->PlayerCameraManager->StartCameraFade(1.f,0.f,1.4f,FLinearColor::Black,false,false);
    g->Klang->Tune=next==EPart::Title || next==EPart::Opening?UGroveKlang::ETune::Theme:next==EPart::Ending?UGroveKlang::ETune::Finale:UGroveKlang::ETune::Wild;
}
FString UGroveReise::Progress(int32 who) const
{
    const auto* s=who==Game->Hero?Save.Get():Cast<UGroveSpielstand>(UGameplayStatics::LoadGameFromSlot(SlotOf(who),0));
    if(!s || (!s->Taught && s->Lesson<=0))return TEXT("Neue Reise");
    int n=0;for(int32 t:s->Taken)n+=t>0;
    return s->Ended?FString(TEXT("Freie Jagd")):s->Taught?FString::Printf(TEXT("%d von 3 Tieren geborgen"),n):FString::Printf(TEXT("Einstieg, Schritt %d von %d"),s->Lesson+1,who==Game->Hero?Ort().Anzahl:Biom::Von(Held::Of(who).Karte).Anzahl);
}
void UGroveReise::Choose(int32 who)
{
    auto* g=Game.Get();auto* pc=g->GetWorld()->GetFirstPlayerController();auto* runner=Cast<AGroveRunner>(pc->GetPawn());
    Keep();PlaceBlossom(false);
    g->Hero=FMath::Clamp(who,0,Held::Zahl-1);
    if(!FParse::Param(FCommandLine::Get(),TEXT("MoonTest")))
    {
        GConfig->SetInt(TEXT("Mondhain.Held"),TEXT("Zuletzt"),g->Hero,GGameUserSettingsIni);GConfig->Flush(false,GGameUserSettingsIni);
    }
    const FString map=Held::Of(g->Hero).Karte;
    if(!map.EndsWith(g->GetWorld()->GetMapName()))
    {
        // A biome of his own: that level opens and goes straight on with this journey.
        UGameplayStatics::OpenLevel(g,FName(*map),true,FString::Printf(TEXT("Los=1?Held=%d"),g->Hero));
        return;
    }
    Load();
    if(runner)runner->Become(g->Hero);
    Part=EPart::Title;
    if(CanContinue())Continue();else NewGame();
}
void UGroveReise::NewGame()
{
    auto* g=Game.Get();auto* pc=g->GetWorld()->GetFirstPlayerController();auto* runner=Cast<AGroveRunner>(pc->GetPawn());
    Save=NewObject<UGroveSpielstand>(this);Save->Taken.SetNumZeroed(3);Save->Best.SetNumZeroed(3);
    if(auto* day=AGroveTageslauf::Finde(g->GetWorld()))day->Stelle(day->NeuesSpiel);
    Step=0;Did=Swung=false;Looked=Held=StepAge=Below=0;
    PlaceBlossom(false);
    runner->Appearance=0;CastChecked<UGroveMovement>(runner->GetCharacterMovement())->MomentumMode=1;
    runner->BackToStart(*pc,false);
    Write();SavedFlash=0;
    Enter(EPart::Opening);
}
void UGroveReise::Continue()
{
    auto* g=Game.Get();auto* pc=g->GetWorld()->GetFirstPlayerController();auto* runner=Cast<AGroveRunner>(pc->GetPawn());
    runner->Appearance=Save->Appearance;CastChecked<UGroveMovement>(runner->GetCharacterMovement())->MomentumMode=Save->Momentum;
    if(auto* day=AGroveTageslauf::Finde(g->GetWorld());day && Save->Stunde>=0.)day->Stelle(Save->Stunde);
    Step=Save->Lesson;Did=Swung=false;Looked=Held=StepAge=Below=0;
    if(!Save->Taught)
    {
        runner->BackToStart(*pc,false);
        const FTransform at=Checkpoint();
        runner->BackToStart(*pc,false,&at);
        Enter(EPart::Lesson);
        PlaceBlossom(Step==Letzte());
        return;
    }
    runner->BackToStart(*pc,false);
    // Stand there again only if the place still has a floor and enough room.
    FHitResult floor;
    const FCollisionQueryParams own(NAME_None,false,runner);
    if(!Save->Place.IsZero() && !Save->Place.ContainsNaN() && g->GetWorld()->LineTraceSingleByChannel(floor,Save->Place,Save->Place-Up*220.,ECC_Pawn,own)
        && !g->GetWorld()->OverlapBlockingTestByChannel(Save->Place+Up*6.,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(36.f,104.f),own))
    {
        const FTransform at(FRotator(0,Save->Yaw,0),Save->Place+Up*4.);
        runner->BackToStart(*pc,false,&at);
    }
    StartHunt(false);
}
void UGroveReise::ToTitle()
{
    auto* g=Game.Get();auto* pc=g->GetWorld()->GetFirstPlayerController();
    Keep();PlaceBlossom(false);
    if(auto* runner=Cast<AGroveRunner>(pc->GetPawn()))runner->BackToStart(*pc,false);
    Enter(EPart::Title);
    g->OpenTitle(pc);
}
void UGroveReise::SkipLessons(){if(Teaching()){Save->Taught=true;Step=Letzte();PlaceBlossom(false);StartHunt(true);}}
FTransform UGroveReise::Checkpoint() const
{
    const auto& l=Ort().Lektion[FMath::Clamp(Step,0,Letzte())];
    return FTransform(FRotator(0,l.Yaw,0),l.Stand+Up*122.);
}
void UGroveReise::Return()
{
    if(!Teaching())return;
    auto* pc=Game->GetWorld()->GetFirstPlayerController();
    const FTransform at=Checkpoint();
    Below=0;Swung=Did=false;Held=0;
    if(auto* runner=Cast<AGroveRunner>(pc->GetPawn()))runner->BackToStart(*pc,false,&at);
}
bool UGroveReise::Restart(AGroveRunner* runner,APlayerController* pc,bool pursuit)
{
    // R during the lessons repeats the current one instead of the whole path.
    if(Teaching()){Return();return true;}
    if(!Hunting() || pursuit)return false;
    // The hunt starts anew, the chosen animal stays chosen.
    auto* g=Game.Get();const int chosen=g->Quarry;
    runner->BackToStart(*pc,false);
    Save->Quarry=chosen;StartHunt(false);
    return true;
}
void UGroveReise::StartHunt(bool fresh)
{
    auto* g=Game.Get();
    int next=Save->Quarry;
    if(fresh)
    {
        g->ResetHunt();next=0;
        while(next<2 && Save->Taken[next]>0)++next;
    }
    else if(!Hunting() && Done()<3)while(Save->Taken[next]>0)next=(next+1)%3;
    for(bool& b:Logged)b=false;
    ShotsLast=g->Shots;HitsLast=g->Hits;
    g->Quarry=next;g->QuarryTip=g->Time;
    // The first hunt shows the way, afterwards the hunter's own setting counts.
    if(!Done())g->Locator=true;
    if(Part!=EPart::Hunt){if(fresh){Part=EPart::Hunt;PartTime=0;g->Klang->Tune=UGroveKlang::ETune::Wild;}else Enter(EPart::Hunt);}
    NextKeep=6;
    Keep();
}
void UGroveReise::PlaceBlossom(bool on)
{
    auto* world=Game->GetWorld();
    if(Blossom && !on){Blossom->Destroy();Blossom=nullptr;}
    if(!on || Blossom)return;
    auto* mesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Mondhain/Formen/Kelch.Kelch"));
    if(!mesh)return;
    auto* flower=world->SpawnActor<AStaticMeshActor>(Ort().Bluete,FRotator(0,-40,0));
    auto* body=flower->GetStaticMeshComponent();
    body->SetMobility(EComponentMobility::Movable);
    body->SetStaticMesh(mesh);body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    const FBox box=mesh->GetBoundingBox();
    const double scale=190./FMath::Max(1.,box.GetSize().Z);
    flower->SetActorScale3D(V(scale));flower->SetActorLocation(Ort().Bluete-Up*(box.Min.Z*scale+12.));
    auto* glow=NewObject<UPointLightComponent>(flower);
    glow->SetupAttachment(body);glow->RegisterComponent();
    glow->SetWorldLocation(Ort().Bluete+Up*170.);
    glow->SetUseInverseSquaredFalloff(false);glow->SetIntensity(9.f);glow->SetAttenuationRadius(620.f);
    glow->SetLightColor(FLinearColor(1.f,.62f,.28f));glow->SetCastShadows(false);
    Blossom=flower;
}
bool UGroveReise::Struck(const V& a,const V& b)
{
    if(!Teaching() || Step!=Letzte() || !Blossom || Did)return false;
    const V heart=Ort().Bluete+Up*115.;
    if(FMath::PointDistToSegment(heart,a,b)>96.)return false;
    Did=true;
    for(int i=0;i<60;++i)Game->Leaves.Add({heart+Dir(i*2.4)*22.,Dir(i*2.4)*(70.+7.*(i%23))+Up*(60.+19.*(i%17)),Game->Time,false,i%4==0});
    return true;
}
bool UGroveReise::Marker(V& at) const
{
    if(!Teaching())return false;
    at=Step==Letzte()?Ort().Bluete+Up*230.:Ort().Lektion[Step].Goal;
    return !at.IsZero();
}
UGroveReise::FLine UGroveReise::Task() const
{
    if(!Teaching())return {};
    Biom::FLektion l=Ort().Lektion[Step];
    if(Step==Letzte() && Game->Hero==Held::Gelb)l.More=TEXT("Rechts zielen, links ausholen, loslassen zum Werfen");
    if(Step==Letzte() && Game->Hero==Held::Violett)
    {
        l.Key=TEXT("Maus links halten");l.Text=TEXT("Spring die leuchtende Blüte an");
        l.More=TEXT("Anvisieren, bis die Raute aufleuchtet, dann loslassen. Kurz klicken ist ein Hieb");
    }
    return {l.Key,l.Text,Below>1.2?TEXT("Kein Problem   ·   R bringt dich zurück an die letzte Stelle"):l.More};
}
FString UGroveReise::Guide(AGroveRunner* runner) const
{
    auto* g=Game.Get();
    if(!g || !Hunting())return {};
    const int q=g->Quarry;const auto& h=g->Hunts[q];
    if(h.Done || g->Fallen(q))return {};
    const double away=V::Dist(runner->GetActorLocation(),g->AimPoint(q));
    // Words for the first hunt on each animal. Later the short reminders of the picture are enough.
    if(Save->Taken[q]>0)return {};
    if(q==0)
    {
        if(h.Struck)return {};
        if(g->Alert>0.)return Ort().Verfolge;
        if(h.Visible && away<3600.)return g->Deer.Mind.Attentive()?TEXT("Er hat etwas bemerkt   ·   Still halten, bis er weiterfrisst"):g->Hero==Held::Violett?TEXT("Strg antippen und anschleichen   ·   Links halten, loslassen zum Sprung"):g->Hero==Held::Gelb?TEXT("Strg antippen und anschleichen   ·   Rechts zielen, links werfen"):TEXT("Strg antippen und anschleichen   ·   Rechts zielen, links spannen");
        // Both hints take turns until the sense has been tried once.
        if(g->Spuer && !g->Spuer->Genutzt && FMath::Fmod(PartTime,14.)<7.)return TEXT("Z   Spürsinn   ·   Markiert kurz alle Tiere im Umkreis");
        return Ort().Suche;
    }
    if(q==1 && !g->BoarDazed() && away<2600. && g->Hog.Alarm>0.)return Ort().Locke;
    if(q==2 && g->Perched && away<5000. && g->Bird.Alarm<=0.)return TEXT("Er rastet   ·   Strg antippen, näher schleichen, sonst fliegt er auf");
    return {};
}
void UGroveReise::Advance()
{
    auto* g=Game.Get();
    DoneText=Ort().Lektion[Step].Praise;DoneFlash=2.2;
    g->Klang->Cue(TEXT("Zeichen_Schritt"));
    UE_LOG(LogTemp,Display,TEXT("REISE LEHRE %d fertig t=%.1f"),Step,g->Time);
    if(Step==Letzte()){PlaceBlossom(false);Save->Taught=true;StartHunt(true);return;}
    ++Step;StepAge=Held=Below=0;Did=Swung=false;
    PlaceBlossom(Step==Letzte());
    Keep();
}
void UGroveReise::Teach(AGroveRunner* runner,APlayerController* pc,double dt)
{
    auto* g=Game.Get();
    const auto* move=CastChecked<UGroveMovement>(runner->GetCharacterMovement());
    const V p=runner->GetActorLocation();
    const bool floor=move->IsMovingOnGround();
    double way,trail;Biom::Fortschritt(Ort(),p,way,trail);
    const double sole=p.Z-108.,feet=sole-trail;
    // An animal was hit before the lessons ended: this hunter needs no more teaching.
    if(g->Hits>0){Save->Taught=true;PlaceBlossom(false);ShotsLast=HitsLast=0;StartHunt(false);g->Quarry=g->Blood<1.?0:g->Hog.Health<1.?1:2;return;}
    const FRotator now=pc->GetControlRotation();
    Looked+=FMath::Abs(FRotator::NormalizeAxis(now.Yaw-View.Yaw))+FMath::Abs(FRotator::NormalizeAxis(now.Pitch-View.Pitch));View=now;
    if(StepAge<.05)Looked=0;
    const auto& task=Ort().Lektion[Step];const int kind=task.Art<0?Step:task.Art;
    Below=Step>1 && Step<Letzte() && floor && sole<task.Stand.Z-120.?Below+dt:Step==Letzte() && task.Stand.Z>800. && floor && feet<1000.?Below+dt:0.;
    bool done=false;
    const V ahead=FRotator(0,task.Yaw,0).Vector();
    switch(kind)
    {
    case 0: done=Looked>75. || StepAge>9.;break;
    case 1: done=feet>215. && way>700. && floor;break;
    case 2: Did|=move->Sliding;done=Did && way>1370. && way<4200. && feet>280. && !move->Sliding;break;
    case 3: done=floor && way>3360. && way<5200. && feet>330.;break;
    case 4: if(move->WallRunning)Held+=dt;Did|=Held>.2;if(floor && feet<300.)Held=0.,Did=false;done=Did && floor && way>6280. && feet>330.;break;
    case 5: Did|=move->Swinging();if(floor && feet<300.)Did=false;done=Did && floor && way>9050. && feet>300.;break;
    case 6: done=floor && feet>1080. && V::Dist2D(p,Ort().Lektion[Letzte()].Stand)<700.;break;
    case 7: done=Did;break;
    // On level ground: run through the arch, slide under a low arch, jump the wall, hold the full speed.
    case 8: done=floor && (p-task.Goal).Dot(ahead)>-100. && V::Dist2D(p,task.Stand)>1500.;break;
    case 9: Did|=move->Sliding && V::Dist2D(p,task.Goal)<900.;done=Did && !move->Sliding && (p-task.Goal).Dot(ahead)>60.;if((p-task.Goal).Dot(ahead)<-1200.)Did=false;break;
    case 10: Did|=move->IsFalling() && V::Dist2D(p,task.Goal)<700.;done=Did && floor && (p-task.Goal).Dot(ahead)>90.;if(floor && (p-task.Goal).Dot(ahead)<-60.)Did=false;break;
    case 11: Held=floor && move->Velocity.Size2D()>move->Spitze*.93?Held+dt:0.;done=Held>.7;break;
    }
    if(done)Advance();
}
void UGroveReise::Hunt(AGroveRunner* runner,double dt)
{
    auto* g=Game.Get();
    if(g->Shots<ShotsLast || g->Hits<HitsLast)ShotsLast=HitsLast=0;
    Save->Shots+=g->Shots-ShotsLast;Save->Hits+=g->Hits-HitsLast;ShotsLast=g->Shots;HitsLast=g->Hits;
    for(int i=0;i<3;++i)
    {
        const auto& h=g->Hunts[i];
        if(!h.Done){Logged[i]=false;continue;}
        if(Logged[i])continue;
        Logged[i]=true;
        g->Klang->Cue(h.Lost?TEXT("Zeichen_Verloren"):TEXT("Zeichen_Bergung"));
        if(h.Lost){++Save->Escaped;continue;}
        ++Save->Taken[i];
        if(Save->Best[i]<=0.f || h.Duration<Save->Best[i])Save->Best[i]=float(h.Duration);
        UE_LOG(LogTemp,Display,TEXT("REISE GEBORGEN %d anzahl=%d fertig=%d"),i,Save->Taken[i],Done());
        Keep();
    }
    const auto& h=g->Hunts[g->Quarry];
    if(h.Done && g->Time>g->TrophyUntil)
    {
        if(h.Lost){g->Hunts[g->Quarry]={};g->QuarryTip=g->Time;}
        else if(Done()==3 && !Save->Ended){Save->Ended=true;Keep();Enter(EPart::Ending);return;}
        else for(int k=1;k<3;++k)
        {
            // On to the next animal that has not been taken yet.
            const int next=(g->Quarry+k)%3;
            if(Save->Taken[next]==0 && !g->Hunts[next].Done){g->Quarry=next;g->QuarryTip=g->Time;g->Locator=true;Keep();break;}
        }
    }
    if((NextKeep-=dt)<=0. && !runner->Aiming && runner->GetCharacterMovement()->IsMovingOnGround())
    {
        const double shown=SavedFlash;Keep();SavedFlash=shown;NextKeep=20.;
    }
}
void UGroveReise::Camera(double dt)
{
    auto* g=Game.Get();
    auto* lens=Eye->GetCameraComponent();
    auto* pc=g->GetWorld()->GetFirstPlayerController();
    auto aim=[&](V from,V to,double fov){Eye->SetActorLocationAndRotation(from,(to-from).Rotation());lens->SetFieldOfView(float(fov));};
    // Keeps a trunk from standing between the camera and what it shows.
    auto clear=[&](V to,V from)
    {
        FHitResult hit;
        if(g->GetWorld()->SweepSingleByChannel(hit,to,from,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(24.f),FCollisionQueryParams(NAME_None,false,pc->GetPawn())))return FMath::Lerp(to,from,FMath::Max(.35,double(hit.Time)-.03));
        return from;
    };
    if(Part==EPart::Title)
    {
        if(Shot<0){Shot=0;ShotTime=0;}
        const auto* s=&Ort().Titel[Shot];
        ShotTime+=dt;
        if(ShotTime>s->Time)
        {
            Shot=(Shot+1)%UE_ARRAY_COUNT(Ort().Titel);ShotTime=0;s=&Ort().Titel[Shot];
            if(pc->PlayerCameraManager)pc->PlayerCameraManager->StartCameraFade(1.f,0.f,1.6f,FLinearColor::Black,false,false);
        }
        const double u=ShotTime/s->Time;
        Eye->SetActorLocationAndRotation(Mix(s->From,s->To,u),FMath::Lerp(s->A,s->B,u));lens->SetFieldOfView(float(s->Lens));
        return;
    }
    const double t=ShotTime+=dt;
    if(Shot!=Slide)
    {
        Shot=Slide;ShotTime=0;
        // The heavy animal stands among rocks: take the first side from which the whole slow turn stays clear.
        ShotTurn=-52.;ShotFree=false;ShotLift=35.;
        if(Part==EPart::Opening && Slide==2 && g->Hetzer())
        {
            // The cat rests in tall grass without collision: take the side and height with the fewest blades in front of her.
            if(!g->Thicket.Ready)g->Thicket.Build(g->GetWorld());
            const V heart=g->Pig+Up*120.;double least=1.e9;
            for(double lift:{40.,120.,210.})for(double turn:{-52.,-35.,-20.,5.,20.,33.,52.,-75.,65.})
            {
                double veil=lift*.0006;
                for(double later:{0.,10.,20.})
                {
                    const V from=heart+FRotator(0,g->Yaw+turn+later,0).Vector()*390.+Up*lift;
                    FHitResult hit;
                    if(g->GetWorld()->SweepSingleByChannel(hit,from,heart,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(24.f),FCollisionQueryParams(NAME_None,false,pc->GetPawn())) && (hit.bStartPenetrating || hit.Time<.74f))veil+=5.;
                    veil+=g->Thicket.Cover(from-Up*62.,100.,heart)+g->Thicket.Cover(g->Pig,190.,from);
                }
                if(veil<least){least=veil;ShotTurn=turn;ShotLift=lift;ShotFree=veil<5.;}
            }
        }
        else if(Part==EPart::Opening && Slide==2)for(double turn:{-52.,-35.,33.,52.,-75.,75.,-110.,110.})
        {
            const V heart=g->Pig+Up*120.;bool open=true;
            for(double later:{0.,10.,20.})
            {
                // Seen from the camera: a rock right beside the animal does not matter, one in front of it does.
                FHitResult hit;
                const bool shut=g->GetWorld()->SweepSingleByChannel(hit,heart+FRotator(0,g->Yaw+turn+later,0).Vector()*600.+Up*35.,heart,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(24.f),FCollisionQueryParams(NAME_None,false,pc->GetPawn()));
                open&=!shut || (!hit.bStartPenetrating && hit.Time>.74f);
            }
            if(open){ShotTurn=turn;ShotFree=true;break;}
        }
    }
    if(Part==EPart::Opening)
    {
        if(Slide==0){aim(Ort().Flug+Ort().FlugDrift*t,Ort().FlugZiel,72);return;}
        const int animal=Slide-1;
        if(animal<3)
        {
            const double yaw=animal==0?g->Heading:animal==1?g->Yaw:g->FlightYaw;
            const V heart=animal==0?g->Prey+Up*178.:animal==1?g->Pig+Up*120.:g->FlightPos;
            const V side=FRotator(0,yaw+(animal==1?ShotTurn:62.)+t*3.5,0).Vector()*(animal==0?740.:animal==1?(g->Hetzer()?390.:600.):290.);
            const V from=heart+side+Up*(animal==2?46.:animal==1?ShotLift:35.);
            aim(animal==1 && ShotFree?from:clear(heart,from),heart,52);
        }
        else {const V at=pc->GetPawn()->GetActorLocation();aim(at+V(330-12*t,-250,40),at+Up*42.,46);}
        return;
    }
    const V at=pc->GetPawn()->GetActorLocation();
    // The moon shines from here, so the face stays readable.
    const V side=FRotator(0,-86.+PartTime*1.6,0).Vector();
    aim(clear(at+Up*50.,at+side*(330.+PartTime*7.)+Up*(48.+PartTime*3.)),at+Up*(46.+PartTime*1.2),52);
}
void UGroveReise::Update(AGroveRunner* runner,APlayerController* pc,double dt,double real)
{
    auto* g=Game.Get();if(!g)return;
    PartTime+=real;StepAge+=dt;DoneFlash=FMath::Max(0.,DoneFlash-real);SavedFlash=FMath::Max(0.,SavedFlash-real);
    if(Holding())
    {
        Camera(real);
        if(Part==EPart::Title)return;
        const bool next=PartTime>.8 && (pc->WasInputKeyJustPressed(EKeys::SpaceBar) || pc->WasInputKeyJustPressed(EKeys::Enter) || pc->WasInputKeyJustPressed(EKeys::LeftMouseButton));
        const bool leave=pc->WasInputKeyJustPressed(EKeys::Escape);
        if(Part==EPart::Opening)
        {
            const double length[]={6.5,5.5,5.5,5.5,5.5};
            if(next || PartTime>length[Slide])
            {
                PartTime=0;++Slide;
                if(Slide<5 && pc->PlayerCameraManager)pc->PlayerCameraManager->StartCameraFade(1.f,0.f,1.1f,FLinearColor::Black,false,false);
            }
            if(leave || Slide>=5)
            {
                runner->BackToStart(*pc,false);View=pc->GetControlRotation();
                Enter(EPart::Lesson);Step=0;StepAge=0;
            }
        }
        else if((next && PartTime>4.) || leave || PartTime>56.)
        {
            Save->Place=runner->GetActorLocation();
            runner->BackToStart(*pc,false);
            Enter(EPart::Title);g->OpenTitle(pc);
        }
        return;
    }
    Save->Seconds+=real;
    const V p=runner->GetActorLocation();
    if(!Last.IsZero() && V::Dist2D(p,Last)<350.)Save->Metres+=V::Dist2D(p,Last)*.01;
    Last=p;
    if(Teaching())Teach(runner,pc,dt);
    else Hunt(runner,dt);
}
