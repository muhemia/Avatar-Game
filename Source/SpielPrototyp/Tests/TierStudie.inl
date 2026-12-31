// Close views of Panzerkeiler and Tuerkisvogel in forced states. Places actors, not used for mechanics checks. -Tier=1 or -Tier=2
static TWeakObjectPtr<ACameraActor> beastCam;static int who=1;static V stage;
if(frame==1)
{
    FParse::Value(FCommandLine::Get(),TEXT("Tier="),who);
    beastCam=GetWorld()->SpawnActor<ACameraActor>();
    beastCam->GetCameraComponent()->bConstrainAspectRatio=false;
    pc->SetViewTarget(beastCam.Get());
    Habitat->LivingAnimals=true;
    if(GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
    stage=who==1?Pig:FlightPos;
}
auto look=[&](V offset,double fov,V aim=V::ZeroVector)
{
    const FQuat q=FRotator(0,who==1?Yaw:FlightYaw,0).Quaternion();
    const V target=(who==1?Pig+Up*130:FlightPos)+q.RotateVector(aim);
    beastCam->SetActorLocationAndRotation(target+q.RotateVector(offset),(-q.RotateVector(offset)).Rotation());
    beastCam->GetCameraComponent()->SetFieldOfView(fov);
};
auto snap=[&](const FString& name){FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Tier%d_%s.png"),who,*name),false,false);};
if(who==1)
{
    if(frame<430)runner->SetActorLocation(SpawnPoint+V(0,-6000,0));
    if(frame<430)Hog.Alarm=0;
    if(frame<60)look(V(120,-760,40),44);else if(frame<100)look(V(420,-230,20),40,V(120,0,-30));else look(V(60,-760,60),44);
    if(frame==55)snap(TEXT("Wuehlen"));
    if(frame==95)snap(TEXT("Kopf"));
    if(frame>=100 && frame<180){Charge=ECharge::Retreat;Clock=5;Refuge=Pig+FRotator(0,Yaw,0).Vector()*3000.;}
    for(int f:{140,150,160})if(frame==f)snap(FString::Printf(TEXT("Gehen%d"),f));
    if(frame==180)Pig=stage;
    if(frame>=180 && frame<230){Charge=ECharge::Warn;Clock=.4;look(V(520,-380,30),44);}
    for(int f:{205,212})if(frame==f)snap(FString::Printf(TEXT("Drohen%d"),f));
    if(frame>=230 && frame<290){Charge=ECharge::Rush;Clock=1;LockTime=0;Den=Pig;look(frame<262?V(200,-820,50):V(620,-260,40),44);}
    for(int f:{250,254,258,275})if(frame==f)snap(FString::Printf(TEXT("Sturm%d"),f));
    if(frame>=290 && frame<330){Charge=ECharge::Hook;Clock=.82-(frame-290)*dt;look(V(560,-420,40),44);}
    for(int f:{310,320})if(frame==f)snap(FString::Printf(TEXT("Hauer%d"),f));
    if(frame>=332 && frame<400){Charge=ECharge::Rest;Clock=1;Dazed=true;look(V(260,-720,80),44);}
    if(frame==390)snap(TEXT("Benommen"));
    if(frame==400)Arrows.Add({Pig+Up*150+FRotator(0,Yaw,0).RotateVector(V(-40,-150,0)),FRotator(0,Yaw+90,0).Vector()*9000.});
    if(frame>=400 && frame<430)look(V(60,-560,60),44);
    if(frame==412)snap(TEXT("Treffer"));
    if(frame==430)Hog.Health=0;
    if(frame>=430)look(frame<560?V(120,-820,260):V(330,-560,260),44,V(0,0,-50));
    for(int f:{442,455,480,550})if(frame==f)snap(FString::Printf(TEXT("Fall%d"),f));
    if(frame==560)runner->SetActorLocation(Pig+FRotator(0,Yaw,0).RotateVector(V(60,-190,110)));
    if(frame==585)key(EKeys::E,true);
    if(frame==588)key(EKeys::E,false);
    for(int f:{575,625,660})if(frame==f)snap(FString::Printf(TEXT("Bergung%d"),f));
    if(frame==720){UE_LOG(LogTemp,Display,TEXT("TIER STUDIE 1 taken=%d arrow=%d"),int(Hog.Taken),Arrows.Num());FPlatformMisc::RequestExit(false);}
}
else
{
    if(frame<520)runner->SetActorLocation(SpawnPoint+V(0,-9000,0));
    if(frame<520)Bird.Alarm=0;
    if(frame<140)look(V(110,-300,frame<60?160:-150),44);
    for(int f:{30,36,42,48,80,86,92,98})if(frame==f)snap(FString::Printf(TEXT("Flug%d"),f));
    // Landing on an imagined branch.
    if(frame==140){Airways.Reset();FFlightStop s;s.Destination=FlightPos+FRotator(0,FlightYaw,0).Vector()*380.-Up*120.;s.Rest=6.;Airways.Add(s);s.Destination+=V(4000,0,600);s.Rest=0;Airways.Add(s);FlightLeg=0;}
    if(frame>=140 && frame<400)look(V(150,-230,40),44,V(-10,0,0));
    for(int f:{200,230,262,330})if(frame==f)snap(FString::Printf(TEXT("Landung%d"),f));
    if(frame>=360 && frame<400)look(V(170,-60,30),34,V(6,0,8));
    if(frame==395)snap(TEXT("Kopf"));
    if(frame==400){Bird.Alarm=3;Bird.Last=FlightPos-V(900,0,0);}
    if(frame>=400 && frame<520){look(V(60,-420,10),44);if(frame<470)Bird.Alarm=3;}
    for(int f:{416,430,445})if(frame==f)snap(FString::Printf(TEXT("Abflug%d"),f));
    if(frame==500)Bird.Health=0;
    if(frame>=500)look(V(120,-520,120),44);
    for(int f:{510,525})if(frame==f)snap(FString::Printf(TEXT("Sturz%d"),f));
    static int down=0;if(Wing.Floor && !down)down=frame;
    if(down && frame==down+60)snap(TEXT("Liegt"));
    if(down && frame==down+62)runner->SetActorLocation(V(FlightPos.X,FlightPos.Y,GroundZ(FlightPos))+V(120,0,110));
    if(down && frame==down+90)key(EKeys::E,true);
    if(down && frame==down+93)key(EKeys::E,false);
    if(down && frame==down+125)snap(TEXT("Bergung"));
    if((down && frame==down+190) || frame>1500){UE_LOG(LogTemp,Display,TEXT("TIER STUDIE 2 taken=%d down=%d"),int(Bird.Taken),down);FPlatformMisc::RequestExit(false);}
}
