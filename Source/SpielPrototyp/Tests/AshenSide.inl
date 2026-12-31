// Extra angle for checking the limbs. Never active on normal input or during aim tests.
if(FParse::Param(FCommandLine::Get(),TEXT("AshenSide")))
{
    static TWeakObjectPtr<ACameraActor> sideCam;
    if(frame==1)
    {
        sideCam=GetWorld()->SpawnActor<ACameraActor>();
        auto* lens=sideCam->GetCameraComponent();
        lens->bConstrainAspectRatio=false;
        lens->SetFieldOfView(79.f);
        pc->SetViewTarget(sideCam.Get());
        auto* lamp=GetWorld()->SpawnActor<APointLight>()->FindComponentByClass<UPointLightComponent>();
        lamp->SetMobility(EComponentMobility::Movable);
        lamp->SetIntensityUnits(ELightUnits::Candelas);
        lamp->SetIntensity(16.f);
        lamp->SetLightColor(FLinearColor(1.f,.82f,.72f));
        lamp->SetSourceRadius(42.f);
        lamp->SetAttenuationRadius(600.f);
        lamp->SetCastShadows(false);
        lamp->AttachToComponent(runner->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
        lamp->SetRelativeLocation(V(155,164,188));
    }
    if(frame<=470)
    {
        const V focus=pos+V(23,0,frame>414?7.:12.);
        const V offset(-50+80*sin(frame*.012),337,40);
        sideCam->SetActorLocationAndRotation(focus+offset,(-offset).Rotation());
        capture=TEXT("AshenSide");
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Side%05d.png"),frame),false,false);
    }
    else
    {
        UE_LOG(LogTemp,Display,TEXT("ASHEN SIDE flags=%d"),flags);
        FPlatformMisc::RequestExit(false);
    }
}
