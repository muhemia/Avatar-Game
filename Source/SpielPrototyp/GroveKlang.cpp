#include "GroveKlang.h"
#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "GroveMovement.h"
#include "GroveReise.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"
#include "UObject/ConstructorHelpers.h"

UGroveKlang::UGroveKlang()
{
    // Tools/Klang/Import.py rebuilds these assets and must not find them held by this class.
    if(FParse::Param(FCommandLine::Get(),TEXT("KlangImport")))return;
    // Name and number of variants, see Tools/Klang.
    struct FEntry{const TCHAR* Name;int Count;};
    static const FEntry Entries[]={
        {TEXT("Schritt_Moos"),6},{TEXT("Schritt_Holz"),6},{TEXT("Schritt_Wasser"),5},{TEXT("Landung_Moos"),2},{TEXT("Landung_Holz"),2},{TEXT("Landung_Wasser"),1},
        {TEXT("Rutschen"),1},{TEXT("Stoff"),3},{TEXT("Griff_Rinde"),3},{TEXT("Liane_Griff"),2},{TEXT("Liane_Knarren"),3},{TEXT("Klettern"),1},{TEXT("Fahrtwind"),1},
        {TEXT("Bogen_Spannen"),1},{TEXT("Bogen_Schuss"),3},{TEXT("Treffer_Tier"),2},{TEXT("Treffer_Holz"),2},{TEXT("Treffer_Boden"),2},{TEXT("Nachtwald"),1},
        {TEXT("Velis_Ruf"),3},{TEXT("Velis_Schnauben"),2},{TEXT("Velis_Alarm"),2},{TEXT("Velis_Schmerz"),2},{TEXT("Velis_Ende"),1},{TEXT("Huf"),4},
        {TEXT("Keiler_Grunzen"),4},{TEXT("Keiler_Drohen"),2},{TEXT("Keiler_Schmerz"),2},{TEXT("Keiler_Ende"),1},{TEXT("Keiler_Tritt"),4},{TEXT("Keiler_Aufprall"),1},
        {TEXT("Vogel_Ruf"),3},{TEXT("Vogel_Schrei"),2},{TEXT("Vogel_Schmerz"),1},{TEXT("Vogel_Ende"),1},{TEXT("Fluegel"),3},{TEXT("Ui_Wahl"),1},{TEXT("Ui_Klick"),1},
        {TEXT("Murmel_Pfiff"),2},{TEXT("Musik_Thema"),1},{TEXT("Musik_Wald1"),1},{TEXT("Musik_Wald2"),1},{TEXT("Musik_Jagd_Puls"),1},{TEXT("Musik_Jagd_Trommel"),1},{TEXT("Musik_Finale"),1},
        {TEXT("Zeichen_Bergung"),1},{TEXT("Zeichen_Verloren"),1},{TEXT("Zeichen_Schritt"),1},{TEXT("Zeichen_Jagd"),1},
        {TEXT("Speer_Wurf"),2},{TEXT("Sichel_Hieb"),3},{TEXT("Sichel_Treffer"),2},{TEXT("Sichel_Sprung"),1},{TEXT("Spuersinn"),1},
        {TEXT("Katze_Bruellen"),2},{TEXT("Katze_Knurren"),3},{TEXT("Katze_Schmerz"),2},{TEXT("Katze_Ende"),1},{TEXT("Katze_Keuchen"),2},{TEXT("Gnu_Ruf"),3}};
    for(const auto& e:Entries)
    {
        auto& bank=Banks.Add(e.Name);
        for(int i=1;i<=e.Count;++i)
        {
            const FString name=e.Count>1?FString::Printf(TEXT("%s%d"),e.Name,i):FString(e.Name);
            ConstructorHelpers::FObjectFinder<USoundWave> found(*FString::Printf(TEXT("/Game/Klang/%s.%s"),*name,*name));
            if(found.Succeeded()){bank.Waves.Add(Waves.Add(found.Object));++Total;}
        }
    }
}
bool UGroveKlang::Active() const {return Game.IsValid() && Game->GetWorld() && Game->GetWorld()->GetAudioDeviceRaw();}
double UGroveKlang::Mix(EGroup group) const {return Game.IsValid()?Game->Volume[0]*Game->Volume[group]:0.;}
void UGroveKlang::Begin(AGroveGameMode* owner)
{
    Game=owner;
    for(int reach:{2600,5200,9000,15000})
    {
        auto* field=NewObject<USoundAttenuation>(this);
        auto& a=field->Attenuation;
        a.bAttenuate=a.bSpatialize=true;
        a.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
        a.dBAttenuationAtMax=-46.f;
        a.AttenuationShapeExtents=FVector(reach*.09);
        a.FalloffDistance=reach;
        // Far away only the low part of a call gets through the trees.
        a.bAttenuateWithLPF=true;
        a.LPFRadiusMin=reach*.25f;a.LPFRadiusMax=reach;
        a.LPFFrequencyAtMin=18000.f;a.LPFFrequencyAtMax=1900.f;
        Fields.Add(reach,field);
    }
}
USoundWave* UGroveKlang::Any(FName name)
{
    auto* bank=Banks.Find(name);
    if(!bank || !bank->Waves.Num())return nullptr;
    // Never the same variant twice in a row.
    int i=Dice.RandHelper(bank->Waves.Num());
    if(i==bank->Last)i=(i+1)%bank->Waves.Num();
    bank->Last=i;
    return Waves[bank->Waves[i]];
}
UAudioComponent* UGroveKlang::Play(FName name,double level,double pitch,EGroup group)
{
    ++Heard.FindOrAdd(name);
    auto* wave=Any(name);
    if(Taping)Note(wave,level*Mix(group),pitch);
    if(!wave || !Active())return nullptr;
    auto* voice=UGameplayStatics::CreateSound2D(Game.Get(),wave,float(level*Mix(group)),float(pitch*Dice.FRandRange(.97f,1.03f)));
    if(voice)
    {
        voice->bIsUISound=name.ToString().StartsWith(TEXT("Ui_")) || group==Music;
        voice->Play();
    }
    return voice;
}
void UGroveKlang::PlayAt(FName name,const FVector& at,double level,double pitch,EGroup group,double reach)
{
    ++Heard.FindOrAdd(name);
    auto* wave=Any(name);
    if(Taping)Note(wave,level*Mix(group),pitch,&at,reach);
    if(!wave || !Active())return;
    const int key=reach<3500?2600:reach<7000?5200:reach<12000?9000:15000;
    UGameplayStatics::PlaySoundAtLocation(Game.Get(),wave,at,FRotator::ZeroRotator,float(level*Mix(group)),float(pitch*Dice.FRandRange(.96f,1.04f)),0.f,Fields.FindRef(key));
}
void UGroveKlang::Cue(FName name){Play(name,1.,1.,Music);Duck=name==TEXT("Zeichen_Schritt")?0.:name==TEXT("Zeichen_Jagd")?1.5:6.5;}
void UGroveKlang::Loop(FName name,double goal,double rate,double dt,EGroup group,double pitch)
{
    double& level=Levels.FindOrAdd(name);
    level=FMath::FInterpConstantTo(level,goal,dt,rate);
    if(Taping)
    {
        const double now=level<.004?0.:level*Mix(group);double& last=Written.FindOrAdd(name);
        if(FMath::Abs(now-last)>.008 || (now==0. && last>0.)){last=now;Tape.Add(FString::Printf(TEXT("L %s %.4f %.4f %.3f"),*name.ToString(),Clock,now,pitch));}
    }
    auto& voice=Loops.FindOrAdd(name);
    if(!Active())return;
    if(!voice)
    {
        if(level<.004)return;
        auto* wave=Any(name);
        if(!wave)return;
        voice=UGameplayStatics::CreateSound2D(Game.Get(),wave,.0001f,1.f,0.f,nullptr,false,false);
        if(!voice)return;
        voice->bIsUISound=group==Music;
    }
    const float loud=float(FMath::Max(.0001,level*Mix(group)));
    if(level<.004)
    {
        if(voice->IsPlaying())voice->Stop();
        return;
    }
    voice->SetVolumeMultiplier(loud);
    voice->SetPitchMultiplier(float(pitch));
    if(!voice->IsPlaying())voice->Play();
}

FName UGroveKlang::Under(AGroveRunner* runner) const
{
    const FVector at=runner->GetActorLocation();
    FHitResult hit;
    if(!Game->GetWorld()->LineTraceSingleByChannel(hit,at,at-FVector(0,0,260),ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(StepSound),false,runner)))return TEXT("Moos");
    if(Game->Training)return TEXT("Holz");
    if(hit.ImpactPoint.Z< -21.)return TEXT("Wasser");
    if(!Game->Habitat)return TEXT("Moos");
    const auto* part=Cast<UStaticMeshComponent>(hit.GetComponent());
    if(!part || !part->GetStaticMesh())return TEXT("Moos");
    const FString name=part->GetStaticMesh()->GetName();
    return name.StartsWith(TEXT("rock")) || name.StartsWith(TEXT("Kappe"))?TEXT("Moos"):TEXT("Holz");
}
void UGroveKlang::Impact(const FHitResult& hit)
{
    const auto* part=Cast<UStaticMeshComponent>(hit.GetComponent());
    const bool wood=part && part->GetStaticMesh() && !part->GetStaticMesh()->GetName().StartsWith(TEXT("rock"));
    PlayAt(wood?TEXT("Treffer_Holz"):TEXT("Treffer_Boden"),hit.ImpactPoint,.9,1.,Fx,5200);
}
void UGroveKlang::Call(int animal,bool hurt)
{
    auto* g=Game.Get();if(!g)return;
    if(hurt)
    {
        PlayAt(TEXT("Treffer_Tier"),animal==0?g->ChestPosition():animal==1?g->Pig:g->FlightPos,1.,1.,Fx,9000);
        const TCHAR* names[]={TEXT("Velis_Schmerz"),g->Hetzer()?TEXT("Katze_Schmerz"):TEXT("Keiler_Schmerz"),TEXT("Vogel_Schmerz")};
        PlayAt(names[animal],g->AimPoint(animal),1.,1.,Forest,15000);
        return;
    }
    if(animal==1)
    {
        if(g->Hetzer())PlayAt(TEXT("Katze_Bruellen"),g->Pig+FVector(0,0,120),1.,1.,Forest,15000);
        else if(g->Dazed){PlayAt(TEXT("Keiler_Aufprall"),g->Pig+FVector(0,0,90),1.,1.,Fx,15000);PlayAt(TEXT("Keiler_Schmerz"),g->Pig+FVector(0,0,90),.6,.86,Forest,9000);}
        else PlayAt(TEXT("Keiler_Drohen"),g->Pig+FVector(0,0,120),1.,1.,Forest,9000);
    }
    else if(animal==2)PlayAt(TEXT("Vogel_Ruf"),g->FlightPos,.95,1.,Forest,15000);
}

void UGroveKlang::Update(AGroveRunner* runner,double dt)
{
    auto* g=Game.Get();if(!g || !runner)return;
    const double time=g->Time;
    const auto* move=CastChecked<UGroveMovement>(runner->GetCharacterMovement());
    const FVector here=runner->GetActorLocation();
    const bool floor=move->IsMovingOnGround(),swing=move->Swinging(),low=runner->IsCrouched(),wall=move->OnWall();
    const double speed=move->Velocity.Size2D(),pace=FMath::Clamp(speed/GroveMotion::Sprint,0.,1.3);
    // Steps and landings.
    const int step=runner->Footfall();
    if(floor && !Grounded && FallSpeed<-350.)
    {
        const FName under=Under(runner);
        const double drop=FMath::Clamp((-FallSpeed-350.)/1500.,0.,1.);
        Play(*(TEXT("Landung_")+under.ToString()),1.2+1.5*drop,1.05-.14*drop,Feet);
        if(runner->HighLanding)Play(TEXT("Stoff"),1.5,.9,Feet);
    }
    else if((floor || move->WallRunning) && !low && step!=StepLast && speed>80.)
        Play(move->WallRunning?FName(TEXT("Schritt_Holz")):FName(*(TEXT("Schritt_")+Under(runner).ToString())),.85+1.1*pace,.95+.08*pace+(step?0.:.03),Feet);
    if(swing && !Swung)Play(TEXT("Liane_Griff"),1.5);
    if(!swing && Swung)Play(TEXT("Stoff"),1.7,.92);
    if(swing && time>=NextCreak){Play(TEXT("Liane_Knarren"),1.1+.5*FMath::Clamp(FMath::Abs(move->Angle()),0.,1.));NextCreak=time+Dice.FRandRange(.65f,1.05f);}
    if(low && !Low && speed>350.)Play(TEXT("Stoff"),1.3,.85);
    if(!swing && !Swung && move->Velocity.Z>600. && move->Velocity.Z>FallSpeed+220.)Play(TEXT("Stoff"),1.25,1.12);
    if(wall && !Wall){Play(TEXT("Griff_Rinde"),1.8);ClimbAt=here;ClimbWay=0;}
    if(wall)
    {
        ClimbWay+=FVector::Dist(here,ClimbAt);ClimbAt=here;
        if(ClimbWay>78.){ClimbWay=0;Play(TEXT("Griff_Rinde"),1.25,.96);}
    }
    Slide=move->Sliding && floor?FMath::Clamp(speed/1500.,.35,1.):0.;
    Wind=FMath::Clamp((move->Velocity.Size()-900.)/1500.,0.,1.)*(1.-.75*runner->AimBlend);
    Grounded=floor;Swung=swing;Low=low;Wall=wall;StepLast=step;FallSpeed=move->Velocity.Z;
    if(NextCreak>time+3.)NextCreak=0;
    // Bow.
    const bool pulling=runner->BowDraw>0. && runner->BowDraw<1.;
    if(pulling && Drawn<=0. && !runner->Hero)Pull=Play(TEXT("Bogen_Spannen"),1.7,1.);
    if(!pulling && Drawn>0. && Pull.IsValid() && runner->BowDraw<1.)Pull->FadeOut(.04f,0.f);
    Drawn=pulling?1.:0.;
    if(g->Training || !g->Habitat)return;
    // Animals. A jump back in time means the hunt was started anew.
    for(double* next:{&NextBugle,&NextGraze,&NextGrunt,&NextScream})if(*next>time+80.)*next=time+Dice.FRandRange(4.f,14.f);
    const double far0=FVector::Dist(here,g->Prey),far1=FVector::Dist(here,g->Pig),far2=FVector::Dist(here,g->FlightPos);
    const double health[]={g->Blood,g->Hog.Health,g->Bird.Health};
    const TCHAR* ends[]={TEXT("Velis_Ende"),g->Hetzer()?TEXT("Katze_Ende"):TEXT("Keiler_Ende"),TEXT("Vogel_Ende")};
    for(int i=0;i<3;++i)
    {
        const bool dead=health[i]<=0.;
        if(dead && !Dead[i])PlayAt(ends[i],g->AimPoint(i),1.,1.,Forest,15000);
        Dead[i]=dead;
    }
    const bool alert=g->Alert>0. && g->Blood>0.;
    if(alert && !AlertLast && far0<9000.)PlayAt(TEXT("Velis_Alarm"),g->ChestPosition(),1.,1.,Forest,15000);
    AlertLast=alert;
    if(g->Blood>0.)
    {
        if(g->RunSpeed>120.)
        {
            // Four hooves share one stride, offsets as in the visible gait.
            int beats=0;for(double o:{0.,.62,2.36,2.98})beats+=FMath::FloorToInt((g->Step+o)/UE_TWO_PI);
            if(beats!=HoofLast && far0<6000.)PlayAt(TEXT("Huf"),g->Prey,.7+.5*FMath::Clamp(g->RunSpeed/1800.,0.,1.),1.,Forest,5200);
            HoofLast=beats;
        }
        if(!alert && time>NextBugle)
        {
            if(far0>900. && far0<16000.)PlayAt(TEXT("Velis_Ruf"),g->ChestPosition(),1.,1.,Forest,15000);
            NextBugle=time+Dice.FRandRange(32.f,58.f);
        }
        if(!alert && time>NextGraze){if(far0<3200.)PlayAt(TEXT("Velis_Schnauben"),g->ChestPosition(),.8,1.,Forest,2600);NextGraze=time+Dice.FRandRange(6.f,13.f);}
    }
    if(g->Hog.Health>0.)
    {
        const int paws=FMath::FloorToInt(g->HogStep/(UE_PI*.5));
        if(paws!=PawLast && g->HogSpeed>90. && far1<6500.)PlayAt(TEXT("Keiler_Tritt"),g->Pig,(g->HogSpeed>600.?1.1:.45)*(g->Hetzer()?.6:1.),(g->HogSpeed>600.?1.:1.12)*(g->Hetzer()?1.35:1.),Forest,5200);
        PawLast=paws;
        if(time>NextGrunt){const bool tired=g->Hetzer() && g->Winded;if(far1<5200. && (tired || g->Hog.Alarm<=0.))PlayAt(tired?TEXT("Katze_Keuchen"):g->Hetzer()?TEXT("Katze_Knurren"):TEXT("Keiler_Grunzen"),g->Pig+FVector(0,0,90),.9,1.,Forest,5200);NextGrunt=time+(tired?1.6:Dice.FRandRange(3.5f,9.f));}
    }
    if(g->Bird.Health>0.)
    {
        const int beat=FMath::FloorToInt((g->WingPhase+1.)/UE_TWO_PI);
        if(beat!=WingLast && !g->Perched && g->WingEffort>.25 && far2<3600.)PlayAt(TEXT("Fluegel"),g->FlightPos,.8,1.,Forest,2600);
        WingLast=beat;
        const bool alarm=g->Bird.Alarm>0.;
        if(alarm && !BirdAlarm && time>NextScream && far2<9000.){PlayAt(TEXT("Vogel_Schrei"),g->FlightPos,1.,1.,Forest,15000);NextScream=time+5.;}
        BirdAlarm=alarm;
    }
    // Tension of the hunt for the music.
    const auto& h=g->Hunts[g->Quarry];
    const bool open=h.Start>=0. && !h.Done && !(g->Reise && g->Reise->Teaching());
    const bool near=g->Quarry==0?alert && far0<7000.:g->Quarry==1?g->Hog.Alarm>0. && far1<5200.:g->Bird.Alarm>0. && far2<8000.;
    const bool fallen=g->Fallen(g->Quarry);
    if(open && near && !fallen){ChaseIdle=0;if(!Chase){Chase=true;Cue(TEXT("Zeichen_Jagd"));UE_LOG(LogTemp,Display,TEXT("KLANG Jagdmusik Tier %d t=%.1f"),g->Quarry,time);}}
    else ChaseIdle+=dt;
    if(!open || ChaseIdle>26.)Chase=false;
    Beat=Chase?(fallen?.35:1.):0.;
    Drums=Chase && !fallen && ChaseIdle<4.?1.:Chase && !fallen && ChaseIdle<14.?.35:0.;
}

void UGroveKlang::Conduct(double dt)
{
    auto* g=Game.Get();if(!g)return;
    Clock+=dt;
    const bool story=g->Reise!=nullptr,paused=UGameplayStatics::IsGamePaused(g);
    Duck=FMath::Max(0.,Duck-dt);
    const double dip=paused?.45:Duck>0.?.35:1.;
    const bool wild=Tune==ETune::Wild && !paused;
    Loop(TEXT("Rutschen"),wild?Slide:0.,7.,dt,Feet);
    Loop(TEXT("Fahrtwind"),wild?Wind*1.1:0.,2.4,dt,Fx,.85+.35*Wind);
    Loop(TEXT("Musik_Thema"),Tune==ETune::Theme?1.2:0.,.45,dt,Music);
    Loop(TEXT("Musik_Finale"),Tune==ETune::Finale?1.:0.,Tune==ETune::Finale?4.:.4,dt,Music);
    if(!g->Habitat)return;
    // Both hunt layers start in the same frame and have the same length, so they stay together.
    const bool hunt=Tune==ETune::Wild && Beat>0.;
    const double puls=hunt?Beat*.85*dip:0.,drums=hunt || Levels.FindRef(TEXT("Musik_Jagd_Puls"))>.01?FMath::Max(.005,hunt?Drums*.9*dip:0.):0.;
    Loop(TEXT("Musik_Jagd_Puls"),puls,hunt?.55:.35,dt,Music);
    Loop(TEXT("Musik_Jagd_Trommel"),drums,.7,dt,Music);
    // Quiet pieces with long pauses between them. The forest itself stays in front.
    const FName songs[]={TEXT("Musik_Wald1"),TEXT("Musik_Wald2")};
    if(story && Tune==ETune::Wild && !hunt && !paused)
    {
        if(Song>0.){Song-=dt;if(Song<=0.){++SongTurn;Quiet=Dice.FRandRange(28.f,60.f);}}
        else if((Quiet-=dt)<=0.)Song=82.;
    }
    else if(hunt || Tune!=ETune::Wild){if(Song>0.){Song=0;++SongTurn;}Quiet=FMath::Max(Quiet,18.);}
    for(int i=0;i<2;++i)Loop(songs[i],Song>0. && SongTurn%2==i?.9*dip:0.,Song>0.?.6:.22,dt,Music);
}

void UGroveKlang::Note(const USoundWave* wave,double level,double pitch,const FVector* at,double reach)
{
    if(!wave || !Game.IsValid())return;
    double away=0,side=0;
    if(at)
    {
        FVector ear;FRotator view;Game->GetWorld()->GetFirstPlayerController()->GetPlayerViewPoint(ear,view);
        away=FVector::Dist(*at,ear);side=view.UnrotateVector(*at-ear).GetSafeNormal().Y;
    }
    Tape.Add(FString::Printf(TEXT("E %s %.4f %.4f %.3f %.0f %.3f %.0f"),*wave->GetName(),Clock,level,pitch,away,side,reach));
}
FString UGroveKlang::Report() const
{
    FString text=FString::Printf(TEXT("wald=%d"),int(Game->ForestLoop && Game->ForestLoop->IsPlaying()));
    for(const auto& l:Loops)if(l.Value && l.Value->IsPlaying())text+=FString::Printf(TEXT(" %s=%.2f"),*l.Key.ToString(),l.Value->VolumeMultiplier);
    return text;
}
