// Fixed cameras from Tests/Waldblicke.txt: name x y z yaw pitch fov. One picture and one frame time per view. z below 5000 counts from the floor when written with a leading g.
static TArray<FString> views;
static TWeakObjectPtr<ACameraActor> eyeCam;
static TArray<double> spans;static double lastTick=0;
if(frame==1)
{
    FString file=FPaths::ProjectDir()/TEXT("Tests/Waldblicke.txt"),names;FParse::Value(FCommandLine::Get(),TEXT("Blicke="),names);FParse::Value(FCommandLine::Get(),TEXT("Blickdatei="),file);
    FFileHelper::LoadFileToStringArray(views,*file);
    TArray<FString> wanted;names.ParseIntoArray(wanted,TEXT("+"));
    views.RemoveAll([&](const FString& s){return s.IsEmpty() || s[0]=='#' || (wanted.Num() && !wanted.ContainsByPredicate([&](const FString& n){return s.StartsWith(n+TEXT(" "));}));});
    eyeCam=GetWorld()->SpawnActor<ACameraActor>();
    eyeCam->GetCameraComponent()->bConstrainAspectRatio=false;
    if(GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
}
const int slot=150,view=(frame-1)/slot,tick=(frame-1)%slot;
if(view<views.Num())
{
    TArray<FString> f;views[view].ParseIntoArrayWS(f);
    if(tick==0)
    {
        spans.Reset();
        if(f[1]==TEXT("spiel"))pc->SetViewTarget(runner);
        else if(f[1]==TEXT("keiler") || f[1]==TEXT("vogel"))pc->SetViewTarget(eyeCam.Get());
        else if(f[1]==TEXT("herde")){}
        else if(f[1]==TEXT("velis")){pc->SetViewTarget(eyeCam.Get());Deer.Alarm=Deer.Memory;Deer.Last=Prey-FRotator(0,Heading,0).Vector()*900.;Deer.Boost=60.;}
        else
        {
            pc->SetViewTarget(eyeCam.Get());
            const double vx=FCString::Atod(*f[1]),vy=FCString::Atod(*f[2]);
            const double vz=f[3].StartsWith(TEXT("g"))?GroundZ(vx,vy,Habitat->GetActorLocation().Z+420.)+FCString::Atod(*f[3].Mid(1)):FCString::Atod(*f[3]);
            eyeCam->SetActorLocationAndRotation(V(vx,vy,vz),FRotator(FCString::Atod(*f[5]),FCString::Atod(*f[4]),0));
            eyeCam->GetCameraComponent()->SetFieldOfView(f.Num()>6?FCString::Atof(*f[6]):88.f);
        }
        if(GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
    }
    if(f[1]==TEXT("velis"))
    {
        // Beside the fleeing animal: name velis forward side up.
        const V aim=Prey+Up*125,from=aim+FRotator(0,Heading,0).RotateVector(V(FCString::Atod(*f[2]),FCString::Atod(*f[3]),FCString::Atod(*f[4])));
        eyeCam->SetActorLocationAndRotation(from,(aim-from).Rotation());eyeCam->GetCameraComponent()->SetFieldOfView(62.f);
        if(tick==145)UE_LOG(LogTemp,Display,TEXT("BLICK VELIS %s pitch=%.1f roll=%.1f floor=%.1f"),*f[0],SlopePitch,SlopeRoll,Prey.Z);
    }
    if(f[1]==TEXT("keiler") || f[1]==TEXT("vogel"))
    {
        // Beside one of the other animals: name keiler forward side up.
        const bool hog=f[1]==TEXT("keiler");
        const V aim=hog?Pig+Up*110:FlightPos,from=aim+FRotator(0,hog?Yaw:FlightYaw,0).RotateVector(V(FCString::Atod(*f[2]),FCString::Atod(*f[3]),FCString::Atod(*f[4])));
        eyeCam->SetActorLocationAndRotation(from,(aim-from).Rotation());eyeCam->GetCameraComponent()->SetFieldOfView(62.f);
    }
    if(f[1]==TEXT("herde"))
    {
        // Beside the first animal of a herd: name herde Herdname forward side up.
        for(const auto& t:Herd)if(t.IsValid() && t->Herd==FName(*f[2]))
        {
            const V aim=t->GetActorLocation()+Up*t->Eye*.55,from=aim+FRotator(0,t->Yaw,0).RotateVector(V(FCString::Atod(*f[3]),FCString::Atod(*f[4]),FCString::Atod(*f[5])));
            pc->SetViewTarget(eyeCam.Get());eyeCam->SetActorLocationAndRotation(from,(aim-from).Rotation());eyeCam->GetCameraComponent()->SetFieldOfView(70.f);
            break;
        }
    }
    const double wall=FPlatformTime::Seconds();
    if(tick>90 && tick<144)spans.Add((wall-lastTick)*1000.);
    lastTick=wall;
    if(tick==145)
    {
        spans.Sort();
        UE_LOG(LogTemp,Display,TEXT("BLICK %s median=%.2f p95=%.2f ms"),*f[0],spans[spans.Num()/2],spans[spans.Num()*95/100]);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Blick_%s.png"),*f[0]),f[1]==TEXT("spiel"),false);
    }
}
else if(tick==5){UE_LOG(LogTemp,Display,TEXT("BLICKE DONE %d"),views.Num());FPlatformMisc::RequestExit(false);}
