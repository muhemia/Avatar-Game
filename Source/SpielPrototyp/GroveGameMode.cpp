#include "GroveGameMode.h"
#include "GroveBergtiere.h"
#include "Components/PoseableMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "UnrealClient.h"
#include "EngineUtils.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Containers/Ticker.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "ShaderCompiler.h"
#include "DynamicRHI.h"
#include "RHIGlobals.h"
#include "RenderTimer.h"
#include "RenderCore.h"
#include "UnrealEngine.h"
#include "GameFramework/GameUserSettings.h"
#include "Engine/Engine.h"
#include "Algo/BinarySearch.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "GroveCameraArm.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Framework/Application/SlateApplication.h"
#endif
#include "Sound/SoundWave.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "InputKeyEventArgs.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "GroveArt.h"
#include "GroveCourse.h"
#include "GroveMovement.h"
#include "GroveRunner.h"
#include "GroveKlang.h"
#include "GroveTier.h"
#include "GroveWaldtiere.h"
#include "GroveWuestentiere.h"
#include "GroveReise.h"
#include "GroveSpuer.h"
#include "GroveBiom.h"
#include "GroveHeld.h"
#include "Engine/Texture2D.h"
#include "Misc/ConfigCacheIni.h"

AGroveGameMode::AGroveGameMode()
{
    DefaultPawnClass=AGroveRunner::StaticClass();
    HUDClass=AGroveHUD::StaticClass();
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    PrimaryActorTick.TickGroup=TG_PostPhysics;
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Earth(TEXT("/Game/M_Wild.M_Wild"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Water(TEXT("/Game/M_Stream.M_Stream"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Glow(TEXT("/Game/M_Bloom.M_Bloom"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> GroundTint(TEXT("/Game/M_Contact.M_Contact"));
    ContactMaterial=GroundTint.Object;
    Klang=CreateDefaultSubobject<UGroveKlang>(TEXT("Klang"));
    Tension=Klang->Any(TEXT("Bogen_Spannen"));Ambience=Klang->Any(TEXT("Nachtwald"));
    Foot=Klang->Any(TEXT("Schritt_Moos"));Twang=Klang->Any(TEXT("Bogen_Schuss"));Wind=Klang->Any(TEXT("Fahrtwind"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Rind(TEXT("/Game/M_Rind.M_Rind"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> LeavesMaterial(TEXT("/Game/M_Frond.M_Frond"));
    Timber=Rind.Object;Fronds=LeavesMaterial.Object;
    // Tools/Velis/Import.py rebuilds these assets and must not find them held by this class.
    if(!FParse::Param(FCommandLine::Get(),TEXT("VelisImport")))
    {
        static ConstructorHelpers::FObjectFinder<USkeletalMesh> Fawn(TEXT("/Game/Characters/Velis/SK_Velis.SK_Velis"));
        VelisSkin=Fawn.Object;
    }
    BeastSkins.SetNum(3);
    // Tools/Tiere/Import.py rebuilds these two.
    if(!FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))
    {
        static ConstructorHelpers::FObjectFinder<USkeletalMesh> Tusker(TEXT("/Game/Characters/Keiler/SK_Keiler.SK_Keiler"));
        static ConstructorHelpers::FObjectFinder<USkeletalMesh> Raptor(TEXT("/Game/Characters/Vogel/SK_Vogel.SK_Vogel"));
        BeastSkins[1]=Tusker.Object;BeastSkins[2]=Raptor.Object;
    }
    HeldSkins.SetNum(Held::Zahl);HeldBilder.SetNum(Held::Zahl);
    // Tools/AshenNeu/Import.py rebuilds these.
    if(!FParse::Param(FCommandLine::Get(),TEXT("HeldImport")))
        for(int i=0;i<Held::Zahl;++i)
        {
            const FString key=Held::Of(i).Key;
            if(i)
            {
                ConstructorHelpers::FObjectFinder<USkeletalMesh> skin(*FString::Printf(TEXT("/Game/Characters/Ashen/%s/SK_Ashen%s.SK_Ashen%s"),*key,*key,*key));
                HeldSkins[i]=skin.Object;
            }
            ConstructorHelpers::FObjectFinder<UTexture2D> bild(*FString::Printf(TEXT("/Game/Held/T_Bild_%s.T_Bild_%s"),*key,*key));
            HeldBilder[i]=bild.Object;
        }
    Surface=Earth.Object; Stream=Water.Object; LightMesh=Glow.Object;
}

AActor* AGroveGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
    return CourseStart ? CourseStart.Get() : Super::ChoosePlayerStart_Implementation(Player);
}

void AGroveGameMode::InitGame(const FString& MapName,const FString& Options,FString& ErrorMessage)
{
    Super::InitGame(MapName,Options,ErrorMessage);
    using namespace GroveArt;
    UWorld* world=GetWorld();
    Training=FParse::Param(FCommandLine::Get(),TEXT("Parkour"));
    Telemetry=Training;
    const bool reference=FParse::Param(FCommandLine::Get(),TEXT("Reference16")) && world->GetMapName()==TEXT("Entry");
    int32 habitats=0;
    for(TActorIterator<AGroveHabitat> it(world);it;++it){Habitat=*it;++habitats;}
    if(reference ? habitats!=0 : (Training || habitats!=1))
    {
        ErrorMessage=TEXT("Mondhain_V1: expected one GroveHabitat. Training requires the Entry reference map.");
        UE_LOG(LogTemp,Error,TEXT("%s (%s, count=%d)"),*ErrorMessage,*MapName,habitats);
        return;
    }
    UE_LOG(LogTemp,Display,TEXT("MONDHAIN Map=%s Habitat=%d Reference=%d"),*MapName,habitats,int(reference));
    const bool probe=FParse::Param(FCommandLine::Get(),TEXT("MoonTest"));
    if(!probe)GConfig->GetInt(TEXT("Mondhain.Held"),TEXT("Zuletzt"),Hero,GGameUserSettingsIni);
    FParse::Value(FCommandLine::Get(),TEXT("Held="),Hero);
    Hero=UGameplayStatics::GetIntOption(Options,TEXT("Held"),Hero);
    Hero=FMath::Clamp(Hero,0,Held::Zahl-1);
    if(Habitat)
    {
        Rules=Habitat->Rules;
        if(Habitat->Hunter)DefaultPawnClass=Habitat->Hunter;
        if(Habitat->Ambience)Ambience=Habitat->Ambience;
        for(int32 i=0;i<FMath::Min(3,Habitat->Skins.Num());++i)if(Habitat->Skins[i]){if(i==0)VelisSkin=Habitat->Skins[i];else BeastSkins[i]=Habitat->Skins[i];}
    }
    SpawnPoint=Habitat?Habitat->GetActorLocation()+Habitat->PlayerOffset:V(GroveMotion::StartX,0,GroveMotion::StartHeight);
    CourseStart=world->SpawnActor<APlayerStart>(Training?GroveCourse::Start(0):SpawnPoint,FRotator::ZeroRotator);
    LoadRoutes();
    if(!Habitat || Habitat->PrototypeLighting)
    {
    world->SpawnActor<ASkyAtmosphere>();
    auto* fog=world->SpawnActor<AExponentialHeightFog>()->FindComponentByClass<UExponentialHeightFogComponent>();
    fog->SetMobility(EComponentMobility::Movable);
    fog->SetFogDensity(Training?.014f:.063f);
    fog->SetFogHeightFalloff(.14f);
    fog->SetFogInscatteringColor(C(.12f,.25f,.42f));
    fog->SetVolumetricFog(true);
    fog->SetVolumetricFogDistance(9000);
    fog->SetVolumetricFogScatteringDistribution(.58f);
    auto* fill=world->SpawnActor<ASkyLight>()->GetLightComponent();
    fill->SetMobility(EComponentMobility::Movable);
    fill->SetLowerHemisphereColor(C(.074f,.10f,.135f));
    fill->SetIntensity(.56f);
    auto* sun=world->SpawnActor<ADirectionalLight>(V(0,0,5000),FRotator(-39,144,0))
              ->FindComponentByClass<UDirectionalLightComponent>();
    sun->SetMobility(EComponentMobility::Movable);
    sun->SetAtmosphereSunLight(true);
    sun->SetIntensity(5.15f);
    sun->SetLightColor(C(.68f,.84f,1.f));
    sun->SetVolumetricScatteringIntensity(1.7f);
    auto* rim=world->SpawnActor<ADirectionalLight>(V(0,0,3200),FRotator(-31,11,0))
              ->FindComponentByClass<UDirectionalLightComponent>();
    rim->SetMobility(EComponentMobility::Movable);
    rim->SetAtmosphereSunLight(false);
    sun->SetForwardShadingPriority(1);
    rim->SetCastShadows(false);
    rim->SetIntensity(1.34f);
    rim->SetLightColor(C(1.f,.82f,.72f));
    rim->SetVolumetricScatteringIntensity(0.f);
    }
    if(reference){
    for(int i=0;i<GroveCourse::Count(Training);++i)
        Anchors.Add(FGroveVine{GroveCourse::Anchor(Training,i),800.});
    if(Training) GroveCourse::Build(world,LightMesh,Gates,Anchors);
    else Forest(world,Surface,Stream,LightMesh,Timber,Fronds);
    if(!Training)Anchors.Add(FGroveVine{FVector(-4670,2110,1170),800.});
    }
    auto* dynamic=world->SpawnActor<AActor>();
    auto* root=NewObject<USceneComponent>(dynamic);
    dynamic->SetRootComponent(root);root->RegisterComponent();
    Vines=NewMesh(dynamic,LightMesh);
    Boar=NewMesh(dynamic,LightMesh);
    Kite=NewMesh(dynamic,LightMesh);
    Stag=NewMesh(dynamic,LightMesh);
    Effects=NewMesh(dynamic,LightMesh);
    Effects->SetCastShadow(false);
    Contact=NewMesh(dynamic,ContactMaterial);
    Contact->SetCastShadow(false);
    Klang->Begin(this);
    LoadVolume();
    if(!Training) ResetHunt();
    const bool replay=FParse::Param(FCommandLine::Get(),TEXT("MoonTest"));
    if(Habitat && Habitat->LivingAnimals && (!replay || FParse::Param(FCommandLine::Get(),TEXT("Reise"))))
    {
        Reise=NewObject<UGroveReise>(this);
        if(replay)
        {
            // The replay never touches the player's own progress.
            Reise->Slot=TEXT("MondhainProbe");
            // Once per run: a hunter who comes back from another map has to find his journey again.
            static bool wiped=false;
            if(!wiped && !FParse::Param(FCommandLine::Get(),TEXT("ReiseWeiter")))for(int i=0;i<Held::Zahl;++i)UGameplayStatics::DeleteGameInSlot(Reise->SlotOf(i),0);
            wiped=true;
        }
        Reise->Begin(this);
    }
}

void AGroveGameMode::PlayMovementAudio(AGroveRunner* runner)
{
    if(!Training && !HasAmbience)
    {
        ForestLoop=UGameplayStatics::SpawnSound2D(this,Ambience,1.f);
        if(ForestLoop) ForestLoop->SetVolumeMultiplier(Volume[0]*Volume[1]);
        HasAmbience=true;
    }
    Klang->Update(runner,GetWorld()->GetDeltaSeconds());
}

UMeshComponent* AGroveGameMode::Koerper(int i) const
{
    if(Replacements.IsValidIndex(i) && Replacements[i])return Replacements[i];
    if(i==0)return Cast<UMeshComponent>(Velis.Get());
    return Beasts.IsValidIndex(i)?Cast<UMeshComponent>(Beasts[i].Get()):nullptr;
}

bool AGroveGameMode::Holding() const {return Reise && Reise->Holding();}

void AGroveGameMode::Tick(float dt)
{
    Super::Tick(dt);
    using namespace GroveArt;
    auto* pc=GetWorld()->GetFirstPlayerController();
    auto* runner=pc?Cast<AGroveRunner>(pc->GetPawn()):nullptr;
    if(!runner) return;
    if(Reise && !Travelled)
    {
        Travelled=true;
        if(OptionsString.Contains(TEXT("Los=1"))){if(Reise->CanContinue())Reise->Continue();else Reise->NewGame();}
        else if(const FString home=Held::Of(Hero).Karte;!home.EndsWith(GetWorld()->GetMapName()) && (!FParse::Param(FCommandLine::Get(),TEXT("MoonTest")) || FParse::Param(FCommandLine::Get(),TEXT("Wechsel"))))
        {
            // The game starts in the forest. The hunter played last has his title and his journey in his own biome.
            UGameplayStatics::OpenLevel(this,FName(*home),true,FString::Printf(TEXT("Held=%d"),Hero));
            return;
        }
    }
    if(Reise && Reise->Part==UGroveReise::EPart::Title && !MenuOpen())OpenTitle(pc);
    if(!Holding() && pc->WasInputKeyJustPressed(EKeys::H)) Help=!Help;
    if(!Holding() && pc->WasInputKeyJustPressed(EKeys::T)) Telemetry=!Telemetry;
    Time+=dt;
    const double realStep=FMath::Min(.1,dt/FMath::Max(.01,double(UGameplayStatics::GetGlobalTimeDilation(this))));
    if(Reise)Reise->Update(runner,pc,dt,realStep);
    Klang->Conduct(realStep);
    if(!Training)
    {
        if(!Spuer)Spuer=GetWorld()->SpawnActor<AGroveSpuer>();
        if(Holding())Spuer->Ende();
        else if(pc->WasInputKeyJustPressed(EKeys::Z))Spuer->Puls(*this,*runner);
        Spuer->Update(*this,dt);
    }
    PlayMovementAudio(runner);
    const auto* move=CastChecked<UGroveMovement>(runner->GetCharacterMovement());
    Mesh m;
    for(int i=0;i<Anchors.Num();i++)
    {
        const auto& anchor=Anchors[i];
        if(anchor.Length<=0.)continue;
        const V top=anchor.Top;
        const bool held=i==move->ActiveVine();
        // Keep all mounts queryable. Build animated geometry only within sight of the course.
        if(Training && !held && V::DistSquared2D(top,runner->GetActorLocation())>FMath::Square(15500.))continue;
        const V end=held?runner->Contact(TEXT("Vine"),runner->LocalGrip):V(top.X+19*sin(Time*1.63+i),top.Y+12*sin(Time*1.23),top.Z-anchor.Length+(Habitat || Training || i>=GroveCourse::Count(false)?0.:Height(top.X,top.Y)));
        const V trail=held?move->Velocity.GetClampedToMaxSize(2000.)*(-.038):Right*24*sin(Time+i);
        const V bend=trail+(held?-Up*48:Right*9);
        auto ropePoint=[&](double t)
        {
            return Mix(top,end,t)+(bend+Right*8*sin(9*t-3*Time+i))*sin(t*UE_PI);
        };
        const C rope=Dye(0x596a37),thread=Dye(0xffb335,.53);
        m.Tube({{top,15,16,rope},{ropePoint(.16),13,14,rope},{ropePoint(.33),12,13,rope},{ropePoint(.5),10,11,rope},{ropePoint(.66),9,10,rope},{ropePoint(.83),8,9,rope},{end,7,8,rope}});
        V prev=top;
        for(int j=1;j<=62;j++)
        {
            double t=j/62.;
            V p=ropePoint(t);
            V q=p+Dir(49*t)*(14.-6*t);
            m.Rod(prev,q,2,1.8,thread,5);
            prev=q;
            if(j%3==0)
            {
                V d=Dir(j*2.39);
                m.Leaf(p,p+d*38,p+d*56-Up*48,d.Cross(Up)*18,rope,Dye(0xbedb56,.18));
            }
        }
        m.Oval(end,V(10,10,19),thread);
        for(int j=0;j<7;j++)
        {
            V d=Dir(j*.898);
            m.Leaf(end+Up*4,end+d*24,end+d*22-Up*38,d.Cross(Up)*9,Dye(0xf47625,.55),thread);
        }
    }
    m.Commit(Vines,false,true);
    if(Training)
    {
        // Hide only the overhead graphic while passing through it. The collision
        // box and the two side posts stay in place, even when the camera turns.
        V eye; FRotator view;
        pc->GetPlayerViewPoint(eye,view);
        const V here=runner->GetActorLocation();
        for(const auto& item:Gates)
        {
            auto* beam=item.Get();
            if(!beam) continue;
            const FBox box=beam->Bounds.GetBox().ExpandBy(V(22.,8.,115.));
            const bool under=runner->IsCrouched() && box.ExpandBy(62.).IsInside(here);
            const bool between=box.IsInside(eye) || FMath::LineBoxIntersection(box,here,eye,eye-here);
            beam->SetVisibility(!(under || (between && !box.IsInside(here))));
        }
        Mesh particles;
        DrawGround(runner,particles);
    }
    else
    {
        const FVector previous[]={Bodies[0].GetLocation(),Bodies[1].GetLocation(),Bodies[2].GetLocation()};
        UpdateHunt(runner,dt);
        for(int i=0;i<3;++i)
            BodySpeeds[i]=dt>0?FVector::Distance(previous[i],Bodies[i].GetLocation())/dt:0.;

    }
#if WITH_DEV_AUTOMATION_TESTS
    if(FParse::Param(FCommandLine::Get(),TEXT("MoonTest")))
    {
#include "Tests/MoonTest.inl"
    }
#endif
}

