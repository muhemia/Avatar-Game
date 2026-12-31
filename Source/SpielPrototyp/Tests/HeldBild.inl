// Portrait for the choice of the hunter, taken in the forest. -HeldBild -Held=1 on Leuchtwald, 900 x 1200. Tools/AshenNeu/Bilder.ps1
static TWeakObjectPtr<ACameraActor> lensActor;
if(frame==1)
{
    lensActor=GetWorld()->SpawnActor<ACameraActor>();
    auto* lens=lensActor->GetCameraComponent();
    lens->bConstrainAspectRatio=false;lens->SetFieldOfView(24.f);
    auto& look=lens->PostProcessSettings;
    look.bOverride_DepthOfFieldFocalDistance=true;look.DepthOfFieldFocalDistance=runner->Hero==1?628.f:560.f;
    look.bOverride_DepthOfFieldFstop=true;look.DepthOfFieldFstop=1.6f;
    look.bOverride_AutoExposureMinBrightness=look.bOverride_AutoExposureMaxBrightness=true;look.AutoExposureMinBrightness=look.AutoExposureMaxBrightness=1.f;
    lens->PostProcessBlendWeight=1.f;
    pc->SetViewTarget(lensActor.Get());
    auto lamp=[&](V offset,float power,FLinearColor tint,float wide)
    {
        auto* l=GetWorld()->SpawnActor<APointLight>()->FindComponentByClass<UPointLightComponent>();
        l->SetMobility(EComponentMobility::Movable);l->SetIntensityUnits(ELightUnits::Candelas);l->SetIntensity(power);l->SetLightColor(tint);
        l->SetAttenuationRadius(700.f);l->SetSourceRadius(wide);l->SetCastShadows(wide<50.f);
        l->AttachToComponent(runner->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);l->SetRelativeLocation(offset);
    };
    lamp(V(170,-150,150),26.f,FLinearColor(1.f,.80f,.62f),30.f);lamp(V(170,170,60),7.f,FLinearColor(.55f,.75f,1.f),60.f);lamp(V(-150,120,150),30.f,FLinearColor(.35f,.78f,1.f),55.f);lamp(V(-130,-150,120),16.f,FLinearColor(1.f,.62f,.30f),55.f);
}
if(frame==2)runner->SetActorRotation(FRotator(0,runner->Hero==2?-34.:-18.,0));
if(frame==20 && runner->Hero==2)key(EKeys::RightMouseButton,true);
const double tall=runner->GetMesh()->GetRelativeScale3D().Z;
const V aim(0,0,(runner->Hero==1?57.:52.)*tall-6.),from(runner->Hero==1?640:560,runner->Hero==2?-70:60,4);
lensActor->SetActorLocationAndRotation(pos+aim+from,(-from).Rotation());
if(frame==150)FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Bild%d.png"),runner->Hero),false,false);
if(frame==156){UE_LOG(LogTemp,Display,TEXT("HELD BILD %d fertig"),runner->Hero);FPlatformMisc::RequestExit(false);}
