// Flat sprint lane. Only the replay camera and starting lane are changed.
static TWeakObjectPtr<ACameraActor> studyCam;
auto* mesh=runner->GetMesh();
if(frame==1)
{
    mesh->SetRelativeLocationAndRotation(V(0,0,-108),FRotator(0,-90,0));
    mesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);
    studyCam=GetWorld()->SpawnActor<ACameraActor>();
    auto* lens=studyCam->GetCameraComponent();
    lens->bConstrainAspectRatio=false;
    lens->SetFieldOfView(48.f);
    pc->SetViewTarget(studyCam.Get());
    auto* lamp=GetWorld()->SpawnActor<APointLight>()->FindComponentByClass<UPointLightComponent>();
    lamp->SetMobility(EComponentMobility::Movable);
    lamp->SetIntensityUnits(ELightUnits::Candelas);
    lamp->SetIntensity(22.f);
    lamp->SetLightColor(FLinearColor(1.f,.82f,.72f));
    lamp->SetSourceRadius(66.f);
    lamp->SetAttenuationRadius(600.f);
    lamp->SetCastShadows(false);
    lamp->AttachToComponent(runner->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
    lamp->SetRelativeLocation(V(126,185,158));
}
// Contact sheet of the retargeted takes: eight evenly spaced moments per clip.
const TCHAR* takes[]={TEXT("Idle_Loop"),TEXT("Jog_Fwd_Loop"),TEXT("Sprint_Loop"),TEXT("Jump_Start"),TEXT("Jump_Loop"),TEXT("Jump_Land"),TEXT("NinjaJump_Start"),TEXT("NinjaJump_Idle_Loop"),TEXT("Slide_Start"),TEXT("Slide_Loop"),TEXT("ClimbUp_1m"),TEXT("Roll")};
static UAnimSequence* take=nullptr;
const int step=(frame-1)/6,clip=step/8;
if(clip>=12){FPlatformMisc::RequestExit(false);return;}
if((frame-1)%48==0){
    const FString ref=FString::Printf(TEXT("/Game/Characters/Ashen/Neu/Motion/AS_%s.AS_%s"),takes[clip],takes[clip]);
    take=LoadObject<UAnimSequence>(nullptr,*ref);
    if(!take){UE_LOG(LogTemp,Error,TEXT("Missing %s"),*ref);FPlatformMisc::RequestExit(false);return;}
    mesh->PlayAnimation(take,false);
    mesh->SetPlayRate(0.f);
}
mesh->SetPosition(take->GetPlayLength()*(step%8)/8.f,false);
const V offset(60,430,5);
studyCam->SetActorLocationAndRotation(pos+offset-V(0,0,10.),(-offset).Rotation());
if((frame-1)%6==4)FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Take%02d_%d.png"),clip,step%8),false,false);
