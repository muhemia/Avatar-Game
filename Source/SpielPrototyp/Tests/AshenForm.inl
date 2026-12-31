// Short pose inspection on Traverse. Input only after each placement, few screenshots.
static TWeakObjectPtr<ACameraActor> formCam;
const int stage=(frame-1)/150,tick=(frame-1)%150;
static bool tapped=false;
if(tapped){key(EKeys::Q,false);key(EKeys::SpaceBar,false);tapped=false;}
auto tap=[&](FKey button){key(button,true);tapped=true;};
if(frame==1)
{
    formCam=GetWorld()->SpawnActor<ACameraActor>();
    formCam->GetCameraComponent()->bConstrainAspectRatio=false;
    formCam->GetCameraComponent()->SetFieldOfView(62.f);
    pc->SetViewTarget(formCam.Get());
    auto* lamp=GetWorld()->SpawnActor<APointLight>()->FindComponentByClass<UPointLightComponent>();
    lamp->SetMobility(EComponentMobility::Movable);
    lamp->SetIntensityUnits(ELightUnits::Candelas);lamp->SetIntensity(16.f);
    lamp->SetAttenuationRadius(700.f);lamp->SetCastShadows(false);
    lamp->AttachToComponent(runner->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
    lamp->SetRelativeLocation(V(60,190,150));
}
if(tick==0)
{
    for(FKey b:{EKeys::W,EKeys::A,EKeys::D,EKeys::E,EKeys::C,EKeys::Q,EKeys::LeftShift})key(b,false);
    key(EKeys::R,true);
}
if(tick==1)key(EKeys::R,false);
if(tick==4)
{
    const V place[]={V(5400,0,442),V(3900,40,442),V(2900,70,442),V(3500,0,442)};
    const double yaw[]={0,180,-90,0};
    if(stage<4){runner->SetActorLocation(SpawnPoint*V(1,1,0)+place[stage]);pc->SetControlRotation(FRotator(-8,yaw[stage],0));}
}
if(tick==8){key(EKeys::W,true);key(EKeys::LeftShift,stage!=2);}
const V local=pos-SpawnPoint;
V offset(0,360,30);
if(stage==0){if(tick==70)key(EKeys::C,true);if(tick==92)key(EKeys::C,false);offset=V(tick>100?-250:20,300,-5);}
if(stage==1){if(tick==26)tap(EKeys::SpaceBar);offset=V(-120,330,20);}
if(stage==2){if(tick==14)tap(EKeys::Q);if(tick==70)key(EKeys::D,true);if(tick==100)key(EKeys::D,false);offset=tick%20<10?V(330,90,10):V(170,330,40);}
if(stage==3){if(tick==16)key(EKeys::E,true);if(tick>40 && move->Swinging())key(EKeys::Q,true);offset=tick%20<10?V(0,360,0):V(300,190,20);}
formCam->SetActorLocationAndRotation(pos+offset,(-offset).Rotation());
const bool want=(stage==0 && tick>=76 && tick<=118 && tick%7==0) || (stage==1 && tick>=32 && tick<=74 && tick%6==0) ||
    (stage>=2 && tick>=24 && tick<=132 && tick%9==0);
if(want)
{
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Form%d_%03d.png"),stage,tick),false,false);
    UE_LOG(LogTemp,Display,TEXT("ASHEN FORM %d %d pos=%s wall=%d side=%.0f climb=%d swing=%d slide=%d low=%d"),stage,tick,*local.ToString(),int(move->WallRunning),move->WallSide,int(move->OnWall()),int(move->Swinging()),int(move->Sliding),int(runner->IsCrouched()));
}
if(stage==4)
{
    UE_LOG(LogTemp,Display,TEXT("ASHEN FORM DONE"));
    FPlatformMisc::RequestExit(false);
}
