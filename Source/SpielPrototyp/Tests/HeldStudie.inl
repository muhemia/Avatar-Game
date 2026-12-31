// Every movement of one Ashen in pictures, on the flat lane of Traverse. -HeldStudie -Held=1. Tests/Bogen.py makes one sheet of them.
static TWeakObjectPtr<ACameraActor> lensActor;
static int part=0,begin=1;
auto* mesh=runner->GetMesh();
if(frame==1)
{
    check(mesh->GetNumBones()==77);
    Habitat->LivingAnimals=true; // walking pace of the forest
    lensActor=GetWorld()->SpawnActor<ACameraActor>();
    lensActor->GetCameraComponent()->bConstrainAspectRatio=false;
    pc->SetViewTarget(lensActor.Get());
    auto lamp=[&](V offset,float power,FLinearColor tint)
    {
        auto* l=GetWorld()->SpawnActor<APointLight>()->FindComponentByClass<UPointLightComponent>();
        l->SetMobility(EComponentMobility::Movable);l->SetIntensityUnits(ELightUnits::Candelas);l->SetIntensity(power);l->SetLightColor(tint);
        l->SetAttenuationRadius(900.f);l->SetSourceRadius(40.f);l->SetCastShadows(false);
        l->AttachToComponent(runner->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);l->SetRelativeLocation(offset);
    };
    lamp(V(190,150,170),20.f,FLinearColor(1.f,.84f,.70f));lamp(V(120,-210,90),11.f,FLinearColor(.62f,.76f,1.f));lamp(V(-200,60,160),14.f,FLinearColor(.4f,.72f,1.f));
}
struct FPart{const TCHAR* Name;int Long;};
static const FPart parts[]={{TEXT("Stand"),130},{TEXT("Gehen"),150},{TEXT("Schleichen"),170},{TEXT("Eile"),150},{TEXT("Rennen"),110},{TEXT("Zielen"),130},{TEXT("Hiebe"),120},{TEXT("Rutschen"),90},{TEXT("Sprung"),80}};
const int t=frame-begin;
const FString name=part<UE_ARRAY_COUNT(parts)?parts[part].Name:TEXT("Ende");
auto down=[&](std::initializer_list<FKey> keys,bool on){for(const FKey& k:keys)key(k,on);};
if(t==0)
{
    down({EKeys::W,EKeys::LeftShift,EKeys::LeftControl,EKeys::C,EKeys::SpaceBar,EKeys::LeftMouseButton,EKeys::RightMouseButton},false);runner->Stealth=false;
    runner->SetActorLocation(SpawnPoint+V(0,-4000,0));runner->GetCharacterMovement()->StopMovementImmediately();pc->SetControlRotation(FRotator(-4,0,0));runner->SetActorRotation(FRotator::ZeroRotator);
}
static FString picture;
auto snap=[&](const TCHAR* tag){FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Held%d_%s_%s%03d.png"),runner->Hero,*name,tag,t),false,false);};
const double scale=mesh->GetRelativeScale3D().Z;
V aim(0,0,4),from(0,430,14);double fov=56;
if(name==TEXT("Stand"))
{
    if(t<60){from=V(500,130,20);fov=46;}else if(t<85){from=V(-430,260,30);fov=48;}else if(t<108){aim=V(0,0,84*scale);from=V(118,44,4);fov=40;}else {from=V(20,470,10);}
    if(t==50 || t==75 || t==100 || t==122)snap(TEXT(""));
}
if(name==TEXT("Gehen"))
{
    if(t==5)key(EKeys::W,true);
    if(t>70 && t<=126 && (t-70)%8==0)snap(TEXT(""));
    if(t==110)UE_LOG(LogTemp,Display,TEXT("HELD %d gehen v=%.0f laut=%.0f takt=%.2f"),runner->Hero,move->Velocity.Size2D(),runner->StepNoise,runner->Ashen.Phase);
    if(t>126)from=V(420,200,20);if(t==144)snap(TEXT("v"));
    // The planted ball must not slide. Left foot while it carries.
    static V last{};static double worst=0;const V ball=mesh->GetSocketLocation(TEXT("FootL"));
    const double ph=runner->Ashen.Phase;
    if(t>75 && ph>.12 && ph<.40 && !last.IsZero())worst=FMath::Max(worst,V::Dist2D(ball,last));
    if(t>76 && t<118)UE_LOG(LogTemp,Display,TEXT("SCHRITT %d ph=%.3f L=%.1f %.1f R=%.1f %.1f huefte=%.1f"),t,ph,ball.X-pos.X,ball.Z-pos.Z,mesh->GetSocketLocation(TEXT("FootR")).X-pos.X,mesh->GetSocketLocation(TEXT("FootR")).Z-pos.Z,mesh->GetSocketLocation(TEXT("pelvis")).Z-pos.Z);
    last=ph>.10 && ph<.40?ball:V::ZeroVector;
    if(t==145)UE_LOG(LogTemp,Display,TEXT("HELD %d fussversatz %.2f cm je Bild"),runner->Hero,worst);
}
if(name==TEXT("Schleichen"))
{
    if(t==5)key(EKeys::LeftControl,true);
    if(t==45)snap(TEXT("s"));
    if(t==50)key(EKeys::W,true);
    if(t>95 && t<=135 && (t-95)%10==0)snap(TEXT(""));
    if(t==120)UE_LOG(LogTemp,Display,TEXT("HELD %d schleichen=%d v=%.0f laut=%.0f"),runner->Hero,int(runner->Sneaking),move->Velocity.Size2D(),runner->StepNoise);
    if(t==138)key(EKeys::RightMouseButton,true);if(t==160)snap(TEXT("z"));
}
if(name==TEXT("Eile"))
{
    // Stalking with Shift. The planted ball must not slide here either.
    if(t==5)key(EKeys::LeftControl,true);if(t==8)key(EKeys::LeftControl,false);if(t==20)down({EKeys::W,EKeys::LeftShift},true);
    if(t>80 && t<=136 && (t-80)%7==0)snap(TEXT(""));
    static V last{};static double worst=0;const V ball=mesh->GetSocketLocation(TEXT("FootL"));const double ph=runner->Ashen.Phase;
    if(t>80 && ph>.12 && ph<.40 && !last.IsZero())worst=FMath::Max(worst,V::Dist2D(ball,last));
    last=ph>.10 && ph<.40?ball:V::ZeroVector;
    if(t==145)UE_LOG(LogTemp,Display,TEXT("HELD %d eile=%d v=%.0f laut=%.0f fussversatz %.2f cm je Bild"),runner->Hero,int(runner->Sneaking),move->Velocity.Size2D(),runner->StepNoise,worst);
}
if(name==TEXT("Rennen")){from=V(0,470,20);if(t==5)down({EKeys::W,EKeys::LeftShift},true);if(t>75 && (t-75)%7==0 && t<=103)snap(TEXT(""));}
if(name==TEXT("Zielen"))
{
    from=t<60?V(330,300,30):V(160,430,30);
    if(t==10)down({EKeys::RightMouseButton},true);if(t==14)key(EKeys::LeftMouseButton,true);
    if(t==40 || t==58 || t==80)snap(TEXT(""));
    if(t==84)key(EKeys::LeftMouseButton,false);
    if(t>84 && t<=112 && (t-84)%4==0)snap(TEXT("w"));
    if(t==60)UE_LOG(LogTemp,Display,TEXT("HELD %d gespannt=%.2f"),runner->Hero,runner->BowDraw);
}
if(name==TEXT("Hiebe"))
{
    from=V(360,240,30);
    if(runner->Hero!=2){part++;begin=frame+1;return;}
    for(int s:{10,34,58}){if(t==s)key(EKeys::LeftMouseButton,true);if(t==s+4)key(EKeys::LeftMouseButton,false);}
    if(t>14 && t<=90 && (t-14)%5==0)snap(TEXT(""));
}
if(name==TEXT("Rutschen")){from=V(120,360,20);if(t==5)down({EKeys::W,EKeys::LeftShift},true);if(t==50)key(EKeys::C,true);if(t==64 || t==78)snap(TEXT(""));}
if(name==TEXT("Sprung")){if(t==5)down({EKeys::W,EKeys::LeftShift},true);if(t==45)key(EKeys::SpaceBar,true);if(t==47)key(EKeys::SpaceBar,false);if(t==55 || t==66)snap(TEXT(""));}
lensActor->SetActorLocationAndRotation(pos+aim+from,(-from).Rotation());
lensActor->GetCameraComponent()->SetFieldOfView(float(fov));
if(part>=UE_ARRAY_COUNT(parts)){UE_LOG(LogTemp,Display,TEXT("HELD STUDIE %d fertig"),runner->Hero);FPlatformMisc::RequestExit(false);return;}
if(t>=parts[part].Long){++part;begin=frame+1;}
