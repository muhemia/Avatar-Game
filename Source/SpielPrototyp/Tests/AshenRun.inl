// Flat sprint lane. Only the replay camera and starting lane are changed.
static TWeakObjectPtr<ACameraActor> studyCam;
auto* mesh=runner->GetMesh();
if(frame==1)
{
    runner->SetActorLocation(SpawnPoint+V(0,-4000.,0.));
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
if(frame==22)key(EKeys::W,true);
if(frame==151)key(EKeys::LeftShift,true);
if(frame==325){key(EKeys::W,false);key(EKeys::LeftShift,false);}
const double yaw=FMath::SmoothStep(171.,305.,double(frame))*1.44;
const V focus=pos+V(24,0,6);
const V offset(-535*sin(yaw),535*cos(yaw),22+65*sin(yaw));
studyCam->SetActorLocationAndRotation(focus+offset,(-offset).Rotation());
if(frame<=396)
{
    // Complete this frame before comparing the ball with its previous world position.
    // The animation graph may still be evaluating on a worker when the replay ticks.
    const auto now=mesh->GetBoneSpaceTransformsView();
    check(now.Num()==77);
    auto pt=[&](FName tag){return mesh->GetSocketLocation(tag)-pos;};
    const double speed=move->Velocity.Size2D();
    const auto& rigFrame=runner->Ashen;
    if(frame==125 && speed>610. && speed<640.)flags|=1;
    if(frame==305 && speed>1300.)flags|=2;
    if(frame==392 && speed<.1)flags|=4;
    if(frame>22 && frame<353)UE_LOG(LogTemp,Display,TEXT("ASHEN STRIDE %d %.3f %.3f %.4f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %d"),
        frame,pos.X,speed,rigFrame.Phase,pt("pelvis").Z,pt("Head").Z,pt("FootL").X,pt("FootL").Z,pt("FootR").X,pt("FootR").Z,pt("HandL").X,pt("HandR").X,mesh->GetPredictedLODLevel());
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Run%05d.png"),frame),false,false);
}
else
{
    UE_LOG(LogTemp,Display,TEXT("ASHEN SPRINT flags=%d"),flags);
    FPlatformMisc::RequestExit(false);
}
