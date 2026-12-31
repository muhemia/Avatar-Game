// The new forest animals side by side: feeding, walking, running on the spot, looking, lying. Then a close view of each. -Stunde picks the light.
static TArray<TWeakObjectPtr<AWaldtier>> beasts;static TWeakObjectPtr<ACameraActor> watch;
const V spot(-9100,-1350,0);const double gap=350;
if(frame==1)
{
    for(int i=0;i<6;++i)
    {
        V place=spot+V(i*gap,0,0);place.Z=GroundZ(place.X,place.Y,400.);
        const FTransform where(FRotator::ZeroRotator,place);
        if(i<4){auto* a=GetWorld()->SpawnActorDeferred<ALaufvogel>(ALaufvogel::StaticClass(),where);a->Form=ELaufvogelForm(i);a->FinishSpawning(where);beasts.Add(a);}
        else {auto* a=GetWorld()->SpawnActorDeferred<AKleintier>(AKleintier::StaticClass(),where);a->Form=EKleintierForm(i-4);a->FinishSpawning(where);beasts.Add(a);}
    }
    watch=GetWorld()->SpawnActor<ACameraActor>();watch->GetCameraComponent()->bConstrainAspectRatio=false;
    pc->SetViewTarget(watch.Get());
}
if(frame==5 && GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
// The study moves them itself.
Herd.RemoveAll([](const TWeakObjectPtr<AGroveTier>& t){return beasts.ContainsByPredicate([&](const TWeakObjectPtr<AWaldtier>& r){return r.Get()==t.Get();});});
const int part=frame<160?0:frame<280?1:frame<440?2:frame<520?3:frame<640?4:5;
for(const auto& r:beasts)if(auto* a=r.Get())
{
    a->Feeding=part==0?1.:0.;
    a->HeadTurn=part==3?55.:0.;
    if(part==3)a->Mind.Mood=EMood::Listen;else a->Mind.Mood=part==2?EMood::Alarm:EMood::Calm;
    a->Pace=part==1?a->Walk:part==2?a->Run:0.;
    a->Gait+=a->Pace*dt;
    if(part==4){a->Health=0.;a->Fallen+=dt;}
    if(part==5){a->Health=1.;a->Fallen=0.;}
    a->Pose(dt);
}
auto look=[&](V from,V to,double fov){watch->SetActorLocationAndRotation(from,(to-from).Rotation());watch->GetCameraComponent()->SetFieldOfView(float(fov));};
const V middle=spot+V(gap*2.5,0,GroundZ(spot.X,spot.Y,400.)+125.);
if(part<5)look(middle+V(0,-1420,130),middle,72);
else
{
    const int i=FMath::Min(5,(frame-640)/60);const auto* a=beasts[i].Get();
    const V heart=a->GetActorLocation()+V(0,0,a->Eye*.62);const double far=a->Eye*2.1+60.;
    look(heart+V(.62,-.75,.12)*far,heart,52);
}
static const TMap<int,FString> shots={{150,TEXT("Fressen")},{262,TEXT("Gehen")},{400,TEXT("Rennen1")},{407,TEXT("Rennen2")},{414,TEXT("Rennen3")},{515,TEXT("Schauen")},{610,TEXT("Liegen")},{690,TEXT("Nah0")},{750,TEXT("Nah1")},{810,TEXT("Nah2")},{870,TEXT("Nah3")},{930,TEXT("Nah4")},{990,TEXT("Nah5")}};
if(const auto* name=shots.Find(frame))FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Herde_%s.png"),**name),false,false);
if(frame==1000){UE_LOG(LogTemp,Display,TEXT("HERDE STUDIE DONE"));FPlatformMisc::RequestExit(false);}
