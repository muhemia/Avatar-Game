// Close views of the visible Velis: grazing, alarm, gallop, hit, collapse, recovery. Places actors, not used for mechanics checks.
static TWeakObjectPtr<ACameraActor> velisCam;
if(frame==1)
{
    velisCam=GetWorld()->SpawnActor<ACameraActor>();
    velisCam->GetCameraComponent()->bConstrainAspectRatio=false;
    pc->SetViewTarget(velisCam.Get());
}
auto look=[&](V offset,double fov,V aim=V(0,0,125))
{
    const FQuat q=FRotator(0,Heading,0).Quaternion();
    const V target=Prey+q.RotateVector(aim);
    velisCam->SetActorLocationAndRotation(target+q.RotateVector(offset),(-q.RotateVector(offset)).Rotation());
    velisCam->GetCameraComponent()->SetFieldOfView(fov);
};
auto snap=[&](const TCHAR* name){FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Velis_%s.png"),name),false,false);};
if(frame<150)runner->SetActorLocation(SpawnPoint+V(0,-5000,0));
// Wait for shaders after a material change.
if(frame==1 && GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
if(frame<60)look(V(150,-560,20),44);
else if(frame<90)look(V(150,-150,25),36,V(112,0,195));
else look(V(420,-60,30),46);
if(frame==20)snap(TEXT("Seite"));
if(frame==58)snap(TEXT("Grasen"));
if(frame==88)snap(TEXT("Kopf"));
if(frame==120)snap(TEXT("Front"));
if(frame==150){Alert=60;Deer.Alarm=0;}
if(frame>=150 && frame<330)look(frame<250?V(20,-640,10):V(-420,-420,150),44);
if(frame==156)snap(TEXT("Alarm"));
if(frame>=240 && frame<249)snap(*FString::Printf(TEXT("Lauf%d"),frame-240));
if(frame>=249 && frame<=300 && (frame-249)%3==0 && frame<276)snap(*FString::Printf(TEXT("Lauf%d"),9+(frame-249)/3));
if(frame==310)Arrows.Add({ChestPosition()+FRotator(0,Heading,0).RotateVector(V(0,-60,0)),FRotator(0,Heading+90,0).Vector()*9000.});
if(frame>=311 && frame<330)look(V(60,-330,40),44);
if(frame==316)snap(TEXT("Treffer"));
if(frame==330)Deer.Health=Blood=0;
if(frame>=330)look(frame<500?V(60,-620,170):V(330,-330,220),44,V(110,0,60));
for(int f:{334,340,348,358,372,400})if(frame==f)snap(*FString::Printf(TEXT("Fall%d"),f));
if(frame==505)snap(TEXT("Liegt"));
if(frame==506)runner->SetActorLocation(Prey+V(190,30,110));
if(frame==530)key(EKeys::E,true);
if(frame==533)key(EKeys::E,false);
for(int f:{545,570,600,630,660})if(frame==f)snap(*FString::Printf(TEXT("Bergung%d"),f));
if(frame==680){UE_LOG(LogTemp,Display,TEXT("VELIS STUDY claimed=%d bones=%d"),int(Claimed),VelisBind.Num());FPlatformMisc::RequestExit(false);}
