#include "GroveRunner.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/CapsuleComponent.h"
#include "GroveCameraArm.h"
#include "GroveCourse.h"
#include "ProceduralMeshComponent.h"
#include "GroveGameMode.h"
#include "GroveReise.h"
#include "GroveHeld.h"
#include "GroveKlang.h"
#include "Engine/SkeletalMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "GroveMotion.h"
#include "GroveMovement.h"

AGroveRunner::AGroveRunner(const FObjectInitializer& Init)
    : Super(Init.SetDefaultSubobjectClass<UGroveMovement>(ACharacter::CharacterMovementComponentName))
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(38.f, 108.f);
    bUseControllerRotationYaw = false;
    auto* Move = GetCharacterMovement();
    // Sample the local controls before this frame's physics. Pose and camera follow it.
    Move->bTickBeforeOwner = false;
    Move->MaxSimulationTimeStep = float(GroveMotion::SimulationStep);
    Move->MaxSimulationIterations = 32;
    Move->bOrientRotationToMovement = true;
    Move->RotationRate = FRotator(0, 780, 0);
    Move->MaxWalkSpeed = float(GroveMotion::Run);
    Move->MaxAcceleration = 1080.f;
    Move->BrakingDecelerationWalking = 2150.f;
    Move->GroundFriction = 5.f;
    Move->bUseSeparateBrakingFriction = true;
    Move->BrakingFriction = 0.f;
    Move->BrakingDecelerationFalling = 0.f;
    Move->FallingLateralFriction = 0.f;
    Move->AirControl = 0.36f;
    Move->GravityScale = float(GroveMotion::GravityScale);
    Move->JumpZVelocity = float(GroveMotion::JumpSpeed);
    Move->MaxStepHeight = 42.f;
    Move->GetNavAgentPropertiesRef().bCanCrouch = true;
    Move->SetCrouchedHalfHeight(48.f);

    auto* Arm = CreateDefaultSubobject<UGroveCameraArm>(TEXT("CameraArm"));
    Arm->SetupAttachment(GetRootComponent());
    Arm->SetRelativeLocation(FVector(0, 0, 74));
    Arm->TargetArmLength = float(GroveView::RestLength);
    Arm->bUsePawnControlRotation = true;
    Arm->bEnableCameraLag = true;
    Arm->ProbeSize = float(GroveView::ProbeRadius);
    ChaseCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ChaseCamera"));
    ChaseCamera->SetupAttachment(Arm, USpringArmComponent::SocketName);
    ChaseCamera->SetFieldOfView(79.f);

    Arm->AddTickPrerequisiteComponent(Move);
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Base(TEXT("/Game/M_Ashen.M_Ashen"));
    Fabric=Base.Object;
    Figure=CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Hunter"));
    Figure->SetupAttachment(GetRootComponent());
    Figure->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Figure->SetGenerateOverlapEvents(false);
    Figure->SetCanEverAffectNavigation(false);
}

void AGroveRunner::BeginPlay()
{
    Super::BeginPlay();
    GetCharacterMovement()->AddTickPrerequisiteActor(this);
    OnCharacterMovementUpdated.AddDynamic(this,&AGroveRunner::AfterMovement);
    CastChecked<UGroveMovement>(GetCharacterMovement())->Training=FParse::Param(FCommandLine::Get(),TEXT("Parkour"));
    auto* gm=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    if(gm)
    {
        Home=gm->SpawnPoint;
        Rules=gm->Rules;
        if(gm->Habitat)KillPlane=Home.Z-1100;
        auto* motion=CastChecked<UGroveMovement>(GetCharacterMovement());
        motion->WallLimit=Rules.WallSeconds;
        motion->ClimbRate=Rules.ClimbSpeed;
        motion->JumpZVelocity=Rules.Jump;
        SwitchBody(gm->Habitat && gm->Habitat->ProxyHunter);
        Upright=GetMesh()->GetRelativeRotation().Quaternion();
        Become(gm->Hero);
    }
    Figure->SetMaterial(0,Fabric);
    PoseRunner(0.0);
    if (auto* PC = Cast<APlayerController>(GetController()))
        PC->SetControlRotation(FRotator(-10,0,0));
}

void AGroveRunner::BackToStart(APlayerController& PC, bool MovingStart, const FTransform* Place)
{
    StopJumping();
    ConsumeMovementInputVector();
    FrameView={};
    CastChecked<UGroveCameraArm>(ChaseCamera->GetAttachParent())->ResetFollow();
    Prompt=INDEX_NONE;
    SlideSpeed=ClimbStep=0.;
    Lead=1;
    auto* Move = CastChecked<UGroveMovement>(GetCharacterMovement());
    Move->LeaveWall();
    Flight={}; Rhythm={};
    Trip=AirDistance=LastFlight=0.;
    IgnoreLow=false;
    Move->GripWall={};
    EdgeGrace=LastDrop=ClimbBuffer=ClimbPose=WallPose=FallStart=ApproachFloor=TouchTime=Rush=Surge=0.;
    HighLanding=LandPending=RunPaid=SlideEarned=false;
    LastGrip=INDEX_NONE;
    LastVineExit=UsedWall=Intent=FVector::ZeroVector;
    Move->StopMovementImmediately();
    Move->ClearAccumulatedForces();
    CastChecked<UGroveMovement>(Move)->ResetGrip();
    CastChecked<UGroveMovement>(Move)->Sliding=false;
    Move->bOrientRotationToMovement=true;
    Equip=Nock=Recoil=SlideGrace=TurnLean=Drive=LastTravelYaw=0.;
    Trick=0; ArrowArmed=PendingShot=WaitForGripRelease=false; DrawCancelled=PC.IsInputKeyDown(EKeys::LeftMouseButton);
    Skid=LastPace=ImpactPace=ImpactTime=RollTime=Bank=GripBuffer=BowDraw=DrawPose=AimBlend=HangPose=CrouchPose=AirPose=Landing=Gait=Twist=PreviousZ=0.;
    Focus=1.; Aiming=false;
    Spent=Slash=LeapTime=LeapRest=ChainTime=HoldTime=Stuck=SneakPose=0.; Marked=INDEX_NONE; Chain=0; Leaping=Sneaking=Stealth=SlashDone=false;
    UGameplayStatics::SetGlobalTimeDilation(this,1.f);
    if(auto* Hunt=GetWorld()->GetAuthGameMode<AGroveGameMode>(); Hunt && !Place) Hunt->ResetHunt(MovingStart);
    UnCrouch();
    SetActorLocationAndRotation(Place?Place->GetLocation():Move->Training?GroveCourse::Start(Station):Home,
        Place?Place->Rotator():FRotator::ZeroRotator, false, nullptr, ETeleportType::TeleportPhysics);
    Move->SetMovementMode(MOVE_Falling);
    Move->UnCrouch();
    PC.SetControlRotation(FRotator(-10,Place?Place->Rotator().Yaw:0.,0));
    LastNormal = FVector::ZeroVector;
    InputWindow = KickCooldown = Stride = SlideTime = SlideBuffer = 0.0;
    ChaseCamera->SetFieldOfView(79.f);
    PoseRunner(0.);
}

bool AGroveRunner::TryWallKick(const FVector& Wish, bool& BlockAir)
{
    auto* Move=CastChecked<UGroveMovement>(GetCharacterMovement());
    const FVector Origin = GetActorLocation();
    const FCollisionQueryParams Params(FName(TEXT("WallProbe")), false, this);
    // A small sphere covers joints between adjacent sections of rock.
    for (int32 Index = 0; Index < 8; ++Index)
    {
        FHitResult Hit;
        const FVector End = Origin + FRotator(0, 45.0 * Index, 0).Vector() * 94.;
        if (!GetWorld()->SweepSingleByChannel(Hit, Origin, End, FQuat::Identity,
                ECC_Visibility, FCollisionShape::MakeSphere(12.f), Params)) continue;
        if (Hit.GetComponent()->ComponentHasTag(TEXT("NoWallRun")) || FMath::Abs(Hit.ImpactNormal.Z) > 0.25) continue;
        const FVector N = Hit.ImpactNormal.GetSafeNormal2D();
        if (Wish.Dot(N)<-.86 || GetVelocity().GetSafeNormal2D().Dot(N)<-.86) BlockAir=true;
        if (N.Dot(LastNormal)>.8 || !Flight.CanKick() || KickCooldown>0.) continue;
        const FVector V = GetVelocity();
        GroveMotion::Planar Push;
        if (!GroveMotion::TryKick({V.X,V.Y}, {Wish.X,Wish.Y}, {N.X,N.Y}, Push)) continue;
        double recovered=ImpactTime>0.?FMath::Max(ImpactPace,V.Size2D()):V.Size2D();
        const bool running=Move->WallRunning;
        const bool swap=LastNormal.Dot(N)<-.75;
        if((swap && (!running || !RunPaid)) || (running && !RunPaid && Move->WallAge>.16))
            recovered=Rhythm.Earn(swap?Parkour::Link::Transfer:Parkour::Link::Wall,recovered);
        const double factor=FMath::Max(1.,recovered/FMath::Max(1.,std::hypot(Push.x,Push.y)));
        Move->LeaveWall();
        Flight.Kick();
        LaunchCharacter(FVector(Push.x*factor,Push.y*factor,Rules.Jump),true,true);
        ImpactTime=0.;
        KickCooldown = GroveMotion::KickLock;
        if(V.Size2D()>760. && !Aiming)
            StartTrick(swap?Parkour::Cork:Parkour::WallSpin,.51,N.Dot(GetActorRightVector())>0.?-1.:1.);
        UsedWall=LastNormal=N;
        return true;
    }
    return false;
}

void AGroveRunner::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC = Cast<APlayerController>(GetController());
    if (!PC || !PC->IsLocalController()) return;
    if(const auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>(); game && game->Holding())return;
    if(PC->WasInputKeyJustPressed(EKeys::Escape))
    {
        if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())game->PauseMenu(PC);
        return;
    }
    auto* Move = CastChecked<UGroveMovement>(GetCharacterMovement());
    if(PC->WasInputKeyJustPressed(EKeys::B) && !Move->Training && GetWorld()->GetAuthGameMode<AGroveGameMode>()->Habitat)
        SwitchBody(!Proxy || !Proxy->IsVisible());
    if(Move->Training)
    {
        const FKey slots[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,
            EKeys::Seven,EKeys::Eight,EKeys::Nine,EKeys::Zero,EKeys::Z,EKeys::X};
        int selected=PC->WasInputKeyJustPressed(EKeys::Tab)?(Station+1)%GroveCourse::Stations:INDEX_NONE;
        for(int i=0;i<UE_ARRAY_COUNT(slots);++i)if(PC->WasInputKeyJustPressed(slots[i]))
            selected=i<10 && (PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift))?12+i:i;
        if(PC->WasInputKeyJustPressed(EKeys::G))selected=22;
        if(PC->WasInputKeyJustPressed(EKeys::B))selected=23;
        if(selected!=INDEX_NONE){Station=selected;BackToStart(*PC,false);return;}
    }
    const bool Pursuit=PC->WasInputKeyJustPressed(EKeys::F);
    if (Pursuit || PC->WasInputKeyJustPressed(EKeys::R) || GetActorLocation().Z < KillPlane)
    {
        auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>();
        if(!game || !game->Reise || !game->Reise->Restart(this,PC,Pursuit))BackToStart(*PC,Pursuit);
        return;
    }

    const int Step = int(PC->WasInputKeyJustPressed(EKeys::Up)) - int(PC->WasInputKeyJustPressed(EKeys::Down));
    if (Step)
    {
        LookScale = FMath::Clamp(LookScale + Step * .25, .5, 8.);
        LastMouseChange=GetWorld()->GetRealTimeSeconds();
    }
    // Mouse deltas already cover this frame. No interpolation or dt scaling.
    if(PC->WasInputKeyJustPressed(EKeys::M)) Move->MomentumMode=(Move->MomentumMode+1)%3;
    auto* Hunt = GetWorld()->GetAuthGameMode<AGroveGameMode>();
    const double RealDt = FMath::Min(.25,DeltaSeconds/FMath::Max(.01,double(UGameplayStatics::GetGlobalTimeDilation(this))));
    ViewSeconds=RealDt;
    for(int32 i=0;!Move->Training && i<4;i++)
    {
        const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
        if(PC->WasInputKeyJustPressed(Keys[i])) Appearance=i;
    }
    const double Sensitivity = .17 * LookScale*(1.-.52*AimBlend);
    float Dx = 0.f, Dy = 0.f;
    PC->GetInputMouseDelta(Dx,Dy);
    const FRotator Old = PC->GetControlRotation();
    const double Pitch = FMath::Clamp(FRotator::NormalizeAxis(Old.Pitch) + Dy*Sensitivity*(Hunt && Hunt->InvertLook?-1.:1.), -64., 45.);
    const FRotator View(Pitch, Old.Yaw + Dx*Sensitivity, 0);
    PC->SetControlRotation(View);
    const FVector Forward = FRotator(0,View.Yaw,0).Vector();
    const FVector Right(-Forward.Y,Forward.X,0);
    const double X = int(PC->IsInputKeyDown(EKeys::W)) - int(PC->IsInputKeyDown(EKeys::S));
    const double Y = int(PC->IsInputKeyDown(EKeys::D)) - int(PC->IsInputKeyDown(EKeys::A));
    const FVector Wish = (Forward * X + Right * Y).GetSafeNormal();

    if(Leaping && Leap(PC,DeltaSeconds))return;
    const bool WasSwinging=Move->Swinging();
    const bool Grounded = Move->IsMovingOnGround();
    EdgeGrace=Grounded?.10:Move->IsFalling()?EdgeGrace-DeltaSeconds:0.;
    const bool Fast = PC->IsInputKeyDown(EKeys::LeftShift) || PC->IsInputKeyDown(EKeys::RightShift);
    UpdateParkour(*Move,Wish,Fast && X>0.,DeltaSeconds);
    if(!Move->Swinging() && !Move->OnWall() && PC->WasInputKeyJustPressed(EKeys::Q)) ClimbBuffer=.5;
    if(!PC->IsInputKeyDown(EKeys::C)) IgnoreLow=false;
    const double Speed = GetVelocity().Size2D();
    // Carry speed through gentle bends, shed it on a hard cut.
    const double momentum=Move->Inertia()*FMath::SmoothStep(650.,GroveMotion::Sprint,Speed);
    Move->GroundFriction=float(5.-2.65*momentum);
    const double alignment=Wish.Dot(GetVelocity().GetSafeNormal2D());
    const double cut=Grounded && !Wish.IsZero()?momentum*(1.-alignment):0.;
    const double thrust=(Speed-LastPace)/FMath::Max(.001,double(DeltaSeconds));
    Drive=GroveMotion::Blend(Drive,Grounded?FMath::Clamp(thrust/1850.,-1.,1.):0.,10.,DeltaSeconds);
    Move->MaxAcceleration=float(GroveMotion::Acceleration(Speed)*Rules.AccelerationScale+1050.*cut);
    // Shift adds thrust. Coasting on movement input preserves earned speed.
    // In the forest the hunter walks without Shift. Speed earned by running is still carried on.
    const bool Strolls=Hunt && Hunt->Habitat && Hunt->Habitat->LivingAnimals && Grounded && !Fast && Speed<=GroveMotion::Run+4.;
    Move->Spitze=Rules.Sprint*Held::Of(Hero).Tempo;Move->Antritt=Held::Of(Hero).Antritt;
    Move->MaxWalkSpeed=float(Strolls?Rules.Walk:FMath::Max(Fast?Move->Spitze:GroveMotion::Run,Speed));
    ImpactTime-=DeltaSeconds;
    if(Move->IsFalling() && LastPace>Speed+20. && !Wish.IsZero())
    {
        ImpactPace=FMath::Min(GroveMotion::Peak,LastPace);
        ImpactTime=GroveMotion::ImpactWindow;
    }
    if(Grounded || Move->Swinging()) ImpactTime=0.;
    LastPace=Speed;
    Skid=GroveMotion::Blend(Skid,Grounded && Wish.IsZero() && SlideTime<=0. && Speed>(Skid>.1?170.:1010.)?1.:0.,16.,DeltaSeconds);
    KickCooldown -= DeltaSeconds;
    InputWindow -= DeltaSeconds;
    if (Grounded)
    {
        LastNormal = FVector::ZeroVector;
        KickCooldown = 0.;
    }
    if (PC->WasInputKeyJustPressed(EKeys::SpaceBar)) InputWindow = GroveMotion::JumpBuffer;
    if(PC->WasInputKeyJustPressed(EKeys::LeftControl)) Stealth=!Stealth;
    if(InputWindow>0. || ClimbBuffer>0. || Move->Swinging() || Move->OnWall()) Stealth=false;
    if(!PC->IsInputKeyDown(EKeys::E))WaitForGripRelease=false;
    const bool Grip=PC->IsInputKeyDown(EKeys::E) && !WaitForGripRelease;
    GripBuffer = PC->WasInputKeyJustPressed(EKeys::E) ? GroveMotion::GripBufferSeconds : GripBuffer - DeltaSeconds;
    const bool Recover=Hunt && !Hunt->Training && Hunt->Recoverable(GetActorLocation());
    if(Recover) GripBuffer=0.;
    Prompt=Recover?INDEX_NONE:Move->ReachableVine(Forward);
    if (Move->Swinging())
    {
        Move->Climb=int(PC->IsInputKeyDown(EKeys::Q))-int(PC->IsInputKeyDown(EKeys::C));
        Move->Pump=X;
        Move->Turn=Y;
        if(InputWindow>0.)
        {
            const double arc=Move->Angle();
            const bool quick=Move->Stored()>760. || Speed>730.;
            const bool timed=quick && Move->Stored()>1000. && Move->HangSeconds()>.15 && FMath::Abs(arc)>.23 && FMath::Abs(arc)<.87;
            const bool rising=GetVelocity().Z>0.;
            Move->LetGo(false,PC->IsInputKeyDown(EKeys::Q));
            const FVector exit=Move->Velocity.GetSafeNormal2D();
            if(timed && rising && (LastVineExit.IsZero() || FVector::Dist2D(LastVineExit,GetActorLocation())>650.))
            {
                Earn(Parkour::Link::Vine);
                LastVineExit=GetActorLocation();
            }
            if(quick)
            {
                const int style=exit.Dot(Forward)<-.35?Parkour::Back:
                    FMath::Abs(Y)>.5 || FMath::Abs(exit.Dot(Right))>.5?Parkour::Cork:
                    Move->Stored()>2100.?Parkour::Reach:Lead>0?Parkour::Front:Parkour::Cork;
                StartTrick(style,.54,Lead);Lead*=-1;
            }
        }
        else if(PC->WasInputKeyJustPressed(EKeys::E))
        {
            WaitForGripRelease=true;
            Move->LetGo(true);
        }
        IgnoreLow=PC->IsInputKeyDown(EKeys::C);
        InputWindow = GripBuffer = 0.;
    }
    else if ((Grip || GripBuffer>0.) && Prompt!=INDEX_NONE && Move->TryGrab(Forward))
    {
        InputWindow = GripBuffer = KickCooldown = ClimbBuffer = 0.;
        Move->GripWall={};
        if(LastGrip!=Move->ActiveVine()) Flight={};
        LastGrip=Move->ActiveVine();
        UsedWall=FVector::ZeroVector;
        FallStart=0.;
        LastNormal = FVector::ZeroVector;
        RollTime=0.;
    }

    // Sickles: pushing on against a face too steep to walk on is enough, no key needed.
    FVector Reach=Forward;
    if(Move->Krallen)
    {
        const bool lean=!Wish.IsZero() && !Move->OnWall() && !Move->Swinging() && !IsCrouched() && SlideTime<=0. && !Aiming && InputWindow<=0. && KickCooldown<=0.
            && (Grounded?Speed<190.:Move->IsFalling() && !Move->WallRunning && Move->Velocity.Z<80.);
        Pressed=lean?Pressed+DeltaSeconds:0.;
        if(Pressed>(Grounded?.09:.03) && ClimbBuffer<=0. && Move->LeansOn(Wish,!Grounded)){ClimbBuffer=.05;Reach=Wish;}
        else if(Grounded && Pressed>.45 && Speed<60. && Move->Escape(Wish)){Pressed=0.;FallStart=GetActorLocation().Z;UsedWall=LastNormal=FVector::ZeroVector;}
        Move->ClimbRate=Rules.ClimbSpeed*Held::Of(Hero).Klettern*(Fast?1.3:1.);
    }
    if(KickCooldown<=0. && ClimbBuffer>0. && !WasSwinging && !Move->Swinging() && InputWindow<=0.
        && !PC->IsInputKeyDown(EKeys::C)
        && Move->CatchWall(Reach,Fast && X>0.,ImpactTime>0.?FMath::Max(Speed,ImpactPace):Speed))
    {
        RollTime=SlideGrace=SlideBuffer=ClimbBuffer=InputWindow=0.;
        UsedWall=LastNormal=FVector::ZeroVector;
        FallStart=GetActorLocation().Z;
    }
    if(Move->OnWall())
    {
        UpdateBow(PC,RealDt,true);
        Move->bOrientRotationToMovement=false;
        // Space leaps up the wall, also without W, and over the edge if there is one. Only S + Space pushes off. The reference maps keep the old kick.
        const bool climbs=Hunt && Hunt->Habitat && Hunt->Habitat->LivingAnimals;
        UpHold=climbs && X>=0. && !PC->WasInputKeyJustPressed(EKeys::C)?UpHold-DeltaSeconds:0.;
        Move->GripWall.Up=UpHold>0.?1.:X;
        Move->GripWall.Side=Y;
        const bool drop=PC->WasInputKeyJustPressed(EKeys::C);
        // Once the hips clear the rim, keep a buffered jump for the deck.
        const bool finishing=(Move->GripWall.Mode==FClimbState::Pull && Move->GripWall.Over) || Move->GripWall.Mode==FClimbState::Reach;
        if(finishing && InputWindow>0.)InputWindow=GroveMotion::JumpBuffer;
        if(!finishing && !drop && climbs && X>=0. && InputWindow>0.)
        {
            // Already on the way over the edge: nothing may throw him off again.
            if(Move->GripWall.Mode==FClimbState::Pull)InputWindow=0.;
            else if(Move->GripWall.Edge){InputWindow=0.;UpHold=.6;}
            else if(Move->LeapUp())
            {
                InputWindow=0.;UpHold=.45;
                if(Hunt->Klang)Hunt->Klang->Play(Move->Krallen?TEXT("Sichel_Hieb"):TEXT("Griff_Rinde"),Move->Krallen?.6:1.6,Move->Krallen?1.25:1.1);
            }
        }
        else if(drop || (InputWindow>0. && !finishing))
        {
            UsedWall=LastNormal=Move->GripWall.Normal;
            Move->ExitWall(!drop);
            IgnoreLow=drop;
            InputWindow=0.;
            KickCooldown=.24;
            FallStart=GetActorLocation().Z;
            if(!drop) StartTrick(Parkour::WallSpin,.48,Lead);
        }
        return;
    }
    const bool SlidePressed = PC->WasInputKeyJustPressed(EKeys::C);
    const bool HoldLow = !IgnoreLow && PC->IsInputKeyDown(EKeys::C);
    const bool Stalk = Stealth && !HoldLow;
    SlideGrace=SlideTime>0.?.16:SlideGrace-DeltaSeconds;
    SlideTime=FMath::Max(0.,SlideTime-DeltaSeconds);
    SlideBuffer = SlidePressed && !Move->Swinging() ? GroveMotion::SlideBufferSeconds : SlideBuffer - DeltaSeconds;
    if (Grounded && SlideBuffer > 0. && !IsCrouched() && !Move->Swinging() && Speed >= GroveMotion::SlideMin)
    {
        SlideBuffer = 0.;
        SlideEarned=false;
        SlideTime = GroveMotion::SlideSeconds;
        SlideAxis = GetVelocity().GetSafeNormal2D();
        SlideSpeed = GetVelocity().Size2D();
        Crouch();
    }
    if (!Grounded || Move->Swinging() || InputWindow > 0. || SlideTime <= 0.)
    {
        SlideTime = 0.;
        if (Grounded && !Move->Swinging() && (HoldLow || Stalk) && InputWindow <= 0.) Crouch();
        else UnCrouch();
        // Unreal checks headroom and retries when the overhead log is clear.
        if (Grounded && InputWindow > 0. && IsCrouched()) Move->UnCrouch();
    }
    Sneaking=Stalk && Grounded && IsCrouched() && SlideTime<=0. && InputWindow<=0.;
    // A grip or crouch on the release frame cancels the shot. Sneaking leaves the hands free.
    UpdateBow(PC,RealDt,Move->Training || WasSwinging || Move->Swinging() || (!Sneaking && (IsCrouched() || Move->bWantsToCrouch)));
    Move->bOrientRotationToMovement=!Aiming;
    if(Aiming) SetActorRotation(FRotator(0,View.Yaw,0));
    Move->Sliding=SlideTime>0.;
    Move->MaxWalkSpeedCrouched=Move->Sliding?float(SlideSpeed):Sneaking?float(Fast?Rules.SneakFast:Rules.Sneak):Move->MaxWalkSpeed;
    // How far the hunter can be heard: barely while sneaking, a little more in a hurry, a few metres walking, as before when running.
    StepNoise=Speed<25.?0.:Sneaking?60.+.35*Speed+.7*FMath::Max(0.,Speed-190.):Speed<330.?420.:550.+.72*Speed;
    if (InputWindow > 0.0 && !Move->Swinging())
    {
        if (Grounded && !IsCrouched())
        {
            Lead*=-1;
            RollTime=0.;
            if(SlideGrace>0. && Speed>575. && !Aiming)
            {
                StartTrick(Parkour::Vault,.565,Lead);
                if(SlideEarned && alignment>.8) Earn(Parkour::Link::Slide);
                SlideGrace=0.;
            }
            else if(Speed>1220. && !Aiming && FMath::Abs(Y)>.5)
            {
                StartTrick(Parkour::Twist,.58,Y);
            }
            EdgeGrace=0.;
            Jump();
            InputWindow = 0.0;
        }
        else if (Move->IsFalling())
        {
            bool frontal=false;
            if(Move->GripWall.Over)
            {
                Move->GripWall={};
                Flight={};
                LaunchCharacter(FVector::UpVector*Rules.Jump,false,true);
                EdgeGrace=InputWindow=0.;
            }
            else if(TryWallKick(Wish,frontal)) InputWindow=0.;
            else if(frontal) InputWindow=0.;
            else if(EdgeGrace>0. && Move->Velocity.Z<=0.)
            {
                LaunchCharacter(FVector::UpVector*Rules.Jump,false,true);
                EdgeGrace=InputWindow=0.;
            }
            else if((Move->Velocity.Z< -100. && ApproachFloor>.91))
            {
                // Land first. The ground jump consumes the buffer on the next tick.
            }
            else if(Flight.Jump())
            {
                Move->LeaveWall();
                const FVector travel=Speed>150.?GetVelocity().GetSafeNormal2D():Wish;
                const double up=Parkour::AirImpulse+.23*FMath::Max(0.,Move->Velocity.Z);
                LaunchCharacter(FVector(0,0,up),false,true);
                if(!Aiming)StartTrick(Parkour::Flip(travel.Dot(Forward),travel.Dot(Right)),.54,
                    travel.Dot(Right)<0.?-1.:1.);
                InputWindow=0.;
            }
        }
    }
    if (SlideTime > 0.)
        AddMovementInput((SlideAxis + Wish * GroveMotion::SlideSteer).GetSafeNormal(), 1.f);
    else if (!Move->Swinging() && !Wish.IsNearlyZero() && (Grounded || KickCooldown < 0.12))
        AddMovementInput(Wish, 1.f);
}

void AGroveRunner::UpdateBow(APlayerController* PC, double RealDt, bool HandsBusy)
{
    if(Held::Of(Hero).Waffe==Held::EWaffe::Sicheln){UpdateBlades(PC,RealDt,HandsBusy);return;}
    const auto& Kind=Held::Of(Hero);
    Spent=FMath::Max(0.,Spent-RealDt);
    const bool freeHands=!HandsBusy;
    // A held click begun on the rope can draw on exit. A draw interrupted
    // by a grab must be released before a new shot can start.
    const bool held=PC->IsInputKeyDown(EKeys::LeftMouseButton);
    const bool pressed=PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
    const bool released=PC->WasInputKeyJustReleased(EKeys::LeftMouseButton);
    if(!held || pressed)DrawCancelled=false;
    const bool Draw=held && freeHands && !DrawCancelled;
    const bool WantsFocus=PC->IsInputKeyDown(EKeys::RightMouseButton);
    Recoil=FMath::Max(0.,Recoil-RealDt);
    if(!freeHands)
    {
        if(ArrowArmed && held)DrawCancelled=true;
        BowDraw=Nock=0.;
        ArrowArmed=PendingShot=false;
    }
    else if(Draw || pressed)ArrowArmed=true;
    if(released)
    {
        if(ArrowArmed && freeHands && Recoil<=0.)PendingShot=true;
        ArrowArmed=false;
    }
    else if(!held)ArrowArmed=false;
    Aiming=(WantsFocus || Draw || PendingShot || Recoil>.14) && freeHands;
    const bool Slow=WantsFocus && Aiming && Focus>0. && Recoil<=0.;
    Focus=FMath::Clamp(Focus+RealDt*(Slow?-1./Rules.FocusSeconds:WantsFocus?0.:.14),0.,1.);
    UGameplayStatics::SetGlobalTimeDilation(this,Slow?float(FMath::Min(1.,Rules.TimeFactor)):1.f);
    AimBlend=GroveMotion::Blend(AimBlend,Aiming?1.:0.,13.,RealDt);
    Equip=FMath::Clamp(Equip+RealDt*(Aiming?Kind.Heben:-3.8),0.,1.);
    Nock=FMath::Clamp(Nock+RealDt*(Aiming && Recoil<.20 && Spent<=0.?Kind.Anlegen:-6.),0.,1.);
    if(Draw && Nock>.86 && Recoil<=0.) BowDraw=FMath::Min(1.,BowDraw+RealDt*Kind.Spannen);
    if(PendingShot && Nock>=.97)
    {
        if(auto* Hunt=GetWorld()->GetAuthGameMode<AGroveGameMode>()) Hunt->Shoot(this,BowDraw);
        PendingShot=false;
        BowDraw=Nock=0.;
        Recoil=Kind.Nachhall;
        if(Kind.Waffe==Held::EWaffe::Speer)Spent=.40;
    }
    DrawPose=GroveMotion::Blend(DrawPose,BowDraw,24.,RealDt);
}

void AGroveRunner::AfterMovement(float DeltaSeconds, FVector OldLocation, FVector)
{
    auto* PC=Cast<APlayerController>(GetController());
    if(!PC || !PC->IsLocalController()) return;
    auto* Arm=CastChecked<UGroveCameraArm>(ChaseCamera->GetAttachParent());
    auto* Move=CastChecked<UGroveMovement>(GetCharacterMovement());
    const double travelled=FVector::Dist2D(GetActorLocation(),OldLocation);
    if(travelled<350.)
    {
        Trip+=travelled;
        if(Move->IsFalling())AirDistance+=travelled;
        else if(Move->IsMovingOnGround() && AirDistance>0.){LastFlight=AirDistance;AirDistance=0.;}
    }
    if(LandPending)
    {
        LandPending=false;
        // A flat double jump can cross the visual roll threshold. Pay only a deeper drop.
        if(HighLanding && LastDrop>310. && Intent.Dot(Move->Velocity.GetSafeNormal2D())>.75)
            Earn(Parkour::Link::Roll);
    }
    const double Speed=GetVelocity().Size2D();
    PeakPace=FMath::Max(PeakPace,Speed);
    Rush=GroveMotion::Blend(Rush,GroveMotion::Smooth(1160.,1920.,Speed),7.,ViewSeconds);
    Surge=GroveMotion::Blend(Surge,GroveMotion::Smooth(1920.,2450.,Speed),9.,ViewSeconds);
    const double travelYaw=GetVelocity().Rotation().Yaw;
    const double yawRate=FRotator::NormalizeAxis(travelYaw-LastTravelYaw)/FMath::Max(.001,double(DeltaSeconds));
    LastTravelYaw=travelYaw;
    FrameView.Update(Speed,yawRate,AimBlend,ViewSeconds);
    TurnLean=FrameView.lean;
    Arm->TargetArmLength=float(Rules.CameraScale*FrameView.Length(AimBlend,Drive));
    Arm->SocketOffset=FVector(0,24.+57.*AimBlend+TurnLean*24.*(1.-AimBlend),-13.-23.*FrameView.flow+11.*AimBlend);
    ChaseCamera->SetRelativeRotation(FRotator(0,0,-TurnLean*3.1*(1.-AimBlend)));
    ChaseCamera->SetFieldOfView(float(FrameView.fov));
#if WITH_DEV_AUTOMATION_TESTS
    if(FParse::Param(FCommandLine::Get(),TEXT("AshPortrait")))
    {
        Arm->bDoCollisionTest=false;
        Arm->bEnableCameraLag=false;
        Arm->SocketOffset=FVector::ZeroVector;
        Arm->TargetArmLength=Breath<2.?190.f:865.f;
        Arm->SetRelativeLocation(FVector(0,0,Breath<2.?84.:3.));
        PC->SetControlRotation(FRotator(0,Breath<2.?163.:199.,0));
        ChaseCamera->SetFieldOfView(32.f);
    }
#endif
    // Settle airborne rotation in real time even when focus slows the flight.
    // No new rotation while aiming. Let a half-complete flip finish quickly.
    if(Aiming && RollTime>0.)
        RollTime=RollTime>RollLength*.85 ? 0. : FMath::Max(0.,RollTime-ViewSeconds*3.);
    // The animation already compresses the entire body on entry into a slide.
    // Avoid applying Character's default crouch compensation a second time.
    if(Ashen.Ready && GetMesh()->GetNumBones()==77 && GetMesh()->DoesSocketExist(TEXT("palm_l")))
    {
        // The feet stay on the floor in every size. While sneaking the capsule is low but the body keeps its own crouch.
        const double tall=Held::Of(Hero).Groesse,half=GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        Ashen.Base=Sneaking?-half:-108.-(tall-1.)*(108.-half);
        // On a leaning face the body lies along the rock.
        const auto& grip=Move->GripWall;
        SlopePose=GroveMotion::Blend(SlopePose,Move->Krallen && Move->OnWall() && grip.Mode!=FClimbState::Pull?grip.Lean:0.,13.,DeltaSeconds);
        const FQuat along=FRotator(-SlopePose,0,0).Quaternion();
        const double closer=(half-GetCapsuleComponent()->GetScaledCapsuleRadius())*FMath::Abs(FMath::Sin(FMath::DegreesToRadians(SlopePose)));
        GetMesh()->SetRelativeLocationAndRotation(along.RotateVector(FVector(closer,0,Ashen.Base)),along*Upright);
    }
    PoseRunner(DeltaSeconds);
}

FVector AGroveRunner::Contact(FName key,FVector fallback) const
{
    const FName socket=Contacts.Contains(key)?Contacts.FindChecked(key):key;
    if(GetMesh()->IsVisible() && GetMesh()->DoesSocketExist(socket))return GetMesh()->GetSocketLocation(socket);
    if(const FVector* cached=PoseContacts.Find(key))fallback=*cached;
    return GetActorTransform().TransformPosition(fallback);
}
FVector AGroveRunner::GripNormal() const
{
    auto* move=CastChecked<UGroveMovement>(GetCharacterMovement());
    return move->OnWall()?move->GripWall.Normal:move->WallNormal;
}
void AGroveRunner::SwitchBody(bool alternate)
{
    if(alternate && !Proxy)
    {
        Proxy=NewObject<UStaticMeshComponent>(this);
        Proxy->SetupAttachment(GetRootComponent());
        Proxy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Proxy->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder")));
        Proxy->SetRelativeScale3D(FVector(.6,.6,1.8));
        Proxy->RegisterComponent();
    }
    if(Proxy)Proxy->SetVisibility(alternate);
    const bool skinned=GetMesh()->GetSkeletalMeshAsset()!=nullptr;
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetMesh()->SetVisibility(skinned && !alternate);
    Figure->SetVisibility(!skinned && !alternate);
}

void AGroveRunner::Become(int32 who)
{
    auto* gm=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    if(!RedSkin)RedSkin=GetMesh()->GetSkeletalMeshAsset();
    who=FMath::Clamp(who,0,Held::Zahl-1);
    USkeletalMesh* skin=who?(gm && gm->HeldSkins.IsValidIndex(who)?gm->HeldSkins[who].Get():nullptr):RedSkin.Get();
    if(!skin || !RedSkin){who=0;skin=RedSkin;}
    Hero=who;
    if(skin && GetMesh()->GetSkeletalMeshAsset()!=skin)GetMesh()->SetSkeletalMeshAsset(skin);
    GetMesh()->SetRelativeScale3D(FVector(Held::Of(who).Groesse));
    auto* motion=CastChecked<UGroveMovement>(GetCharacterMovement());
    motion->Krallen=Held::Of(who).Krallen;motion->ClimbRate=Rules.ClimbSpeed*Held::Of(who).Klettern;
    Equip=Nock=Recoil=BowDraw=DrawPose=AimBlend=Spent=Slash=0.;Leaping=Aiming=ArrowArmed=PendingShot=false;Marked=INDEX_NONE;Chain=0;
}

// Sickles. A short click cuts, three different cuts in a row. Holding the button gathers for the leap: the animal in view is
// marked and on release the hunter flies at it, cuts with both blades and springs back with the air jump restored.
void AGroveRunner::UpdateBlades(APlayerController* PC,double RealDt,bool HandsBusy)
{
    auto* Hunt=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    const auto& Kind=Held::Of(Hero);
    const bool free=!HandsBusy;
    const bool held=PC->IsInputKeyDown(EKeys::LeftMouseButton),pressed=PC->WasInputKeyJustPressed(EKeys::LeftMouseButton),released=PC->WasInputKeyJustReleased(EKeys::LeftMouseButton);
    const bool focus=PC->IsInputKeyDown(EKeys::RightMouseButton);
    if(!held || pressed)DrawCancelled=false;
    Recoil=FMath::Max(0.,Recoil-RealDt);LeapRest=FMath::Max(0.,LeapRest-RealDt);ChainTime-=RealDt;
    if(ChainTime<=0.)Chain=0;
    if(!free && held)DrawCancelled=true;
    HoldTime=held && free && !DrawCancelled?HoldTime+RealDt:released?HoldTime:0.;
    const bool gather=held && free && !DrawCancelled && (focus || HoldTime>.17);
    Aiming=(focus || gather) && free && Slash<=0.;
    const bool Slow=focus && Aiming && Focus>0.;
    Focus=FMath::Clamp(Focus+RealDt*(Slow?-1./Rules.FocusSeconds:focus?0.:.14),0.,1.);
    UGameplayStatics::SetGlobalTimeDilation(this,Slow?float(FMath::Min(1.,Rules.TimeFactor)):1.f);
    AimBlend=GroveMotion::Blend(AimBlend,Aiming?1.:0.,13.,RealDt);
    Equip=FMath::Clamp(Equip+RealDt*(Aiming?Kind.Heben:-4.5),0.,1.);
    if(gather)BowDraw=FMath::Min(1.,BowDraw+RealDt*Kind.Spannen);
    Marked=Aiming && Hunt?Hunt->MarkFor(this,900.+1500.*BowDraw):INDEX_NONE;
    if(released && free && !DrawCancelled)
    {
        if((focus || HoldTime>.17) && LeapRest<=0.)
        {
            // The leap. Without an animal in reach it is a long bound in the direction of view.
            LeapGoal=FVector::ZeroVector;LeapTime=Stuck=0.;LeapRest=.55;Stealth=false;
            Slash=0.;RollTime=0.;
            if(Hunt)Hunt->Klang->Play(TEXT("Sichel_Sprung"),1.1,1.);
            if(Marked!=INDEX_NONE)Leaping=true;
            else
            {
                const FVector look=PC->GetControlRotation().Vector();
                const double now=GetVelocity().Size2D(),pace=FMath::Max(now,900.+500.*BowDraw);
                LaunchCharacter(look.GetSafeNormal2D()*pace+FVector::UpVector*(430.+260.*FMath::Max(0.,look.Z)),true,true);
                SlashKind=2;Slash=SlashLength=.42;SlashDone=false;
            }
            if(Hunt)Hunt->Swung(true);
        }
        else if(HoldTime<=.17 && Slash<.13)
        {
            SlashKind=Slash>0. || ChainTime>4.55?(SlashKind+1)%3:0;
            ChainTime=FMath::Max(ChainTime,4.9);
            Slash=SlashLength=SlashKind==2?.44:.34;SlashDone=false;
            if(Hunt)Hunt->Klang->Play(TEXT("Sichel_Hieb"),.95,SlashKind==2?.86:1.);
            // A step into the cut, never faster than walking already carries.
            const FVector ahead=FRotator(0,PC->GetControlRotation().Yaw,0).Vector();
            if(GetCharacterMovement()->IsMovingOnGround() && !Sneaking && GetVelocity().Size2D()<520.)GetCharacterMovement()->Velocity+=ahead*330.;
            if(!Sneaking)SetActorRotation(ahead.Rotation());
        }
        HoldTime=0.;
    }
    if(!held)BowDraw=0.;
    if(Slash>0.)
    {
        Slash=FMath::Max(0.,Slash-RealDt);
        if(!SlashDone && Slash<SlashLength*.56)
        {
            SlashDone=true;
            const int hit=Hunt?Hunt->CutAround(this,SlashKind==2?.85:.6):0;
            if(hit)ChainTime=5.;
        }
    }
    DrawPose=GroveMotion::Blend(DrawPose,BowDraw,24.,RealDt);
}

// Flight at the marked animal. True while the leap owns the movement.
bool AGroveRunner::Leap(APlayerController* PC,double Dt)
{
    auto* Hunt=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    auto* Move=CastChecked<UGroveMovement>(GetCharacterMovement());
    FVector goal;
    if(!Hunt || Move->Swinging() || Move->OnWall() || !Hunt->MarkedPlace(Marked,goal)){Leaping=false;return false;}
    UGameplayStatics::SetGlobalTimeDilation(this,1.f);
    LeapTime+=Dt;Aiming=false;BowDraw=0.;AimBlend=GroveMotion::Blend(AimBlend,0.,13.,Dt);
    const FVector here=GetActorLocation(),way=goal-here;
    // An animal in full flight is overtaken too: its own speed along the way is added.
    const double flees=LeapGoal.IsZero() || Dt<=0.?0.:FMath::Clamp((goal-LeapGoal).Dot(way.GetSafeNormal())/Dt,0.,2600.);
    LeapGoal=goal;
    // Held up by wood or rock: give up instead of pushing on.
    Stuck=LeapTime>.05 && GetVelocity().Size()<700.?Stuck+Dt:0.;
    if(way.Size()<185.)
    {
        Leaping=false;Slash=SlashLength=.42;SlashKind=2;SlashDone=true;
        const double might=Hunt->Cut(this,Marked,goal,1.7*(1.+.2*FMath::Min(Chain,3)));
        if(might>0.){++Chain;ChainTime=5.;}
        Rebound(way);
        return true;
    }
    if(LeapTime>1.3 || Stuck>.09){Leaping=false;Move->Velocity=Move->Velocity.GetClampedToMaxSize(900.);return false;}
    if(!Move->IsFalling())Move->SetMovementMode(MOVE_Falling);
    Move->Velocity=way.GetSafeNormal()*FMath::Min(2500.+.85*flees,way.Size()/FMath::Max(.004,Dt))+FVector::UpVector*(way.Size2D()>500.?240.:0.);
    SetActorRotation(FRotator(0,way.Rotation().Yaw,0));
    FRotator look=PC->GetControlRotation();
    look.Yaw=FMath::FixedTurn(look.Yaw,way.Rotation().Yaw,240.*Dt);PC->SetControlRotation(look);
    return true;
}
void AGroveRunner::Rebound(const FVector& Way)
{
    LaunchCharacter(-Way.GetSafeNormal2D()*430.+FVector::UpVector*800.,true,true);
    Flight={};UsedWall=LastNormal=FVector::ZeroVector;EdgeGrace=0.;FallStart=GetActorLocation().Z;
    LeapRest=.18;
    StartTrick(Parkour::Back,.56,1.);
}
