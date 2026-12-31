// Offscreen inspection with actual Traverse lighting. This code only runs with -MoonTest -AshenStudy.
static TWeakObjectPtr<ACameraActor> studyCam;
auto* mesh=runner->GetMesh();
if(frame==1)
{
    check(mesh->GetNumBones()==77 && mesh->GetAnimInstance());
    // Temporary studio background and soft key. No actors are added to the saved level.
    auto* panel=GetWorld()->SpawnActor<AStaticMeshActor>(pos-V(640,0,0),FRotator::ZeroRotator);
    auto* wallMesh=panel->GetStaticMeshComponent();
    wallMesh->SetMobility(EComponentMobility::Movable);
    wallMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    wallMesh->SetCastShadow(false);
    wallMesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
    wallMesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Graphit.M_Graphit")));
    panel->SetActorScale3D(V(.1,45,24));
    auto studioLight=[&](V offset,float power,FLinearColor color,float radius){
        auto* lamp=GetWorld()->SpawnActor<APointLight>(pos+offset,FRotator::ZeroRotator)->FindComponentByClass<UPointLightComponent>();
        lamp->SetMobility(EComponentMobility::Movable);
        lamp->SetLightColor(color);
        lamp->SetSourceRadius(radius);
        lamp->SetAttenuationRadius(600.f);
        lamp->SetIntensityUnits(ELightUnits::Candelas);
        lamp->SetIntensity(power*1.6f);
        lamp->SetCastShadows(false);
    };
    studioLight(V(172,-121,189),11.f,FLinearColor(1.f,.78f,.60f),47.f);
    studioLight(V(135,154,38),5.f,FLinearColor(.51f,.69f,1.f),33.f);
    studioLight(V(-114,114,153),9.f,FLinearColor(.29f,.7f,1.f),34.f);
    studioLight(V(-490,15,145),23.f,FLinearColor(.34f,.78f,1.f),112.f);
    studyCam=GetWorld()->SpawnActor<ACameraActor>();
    auto* lens=studyCam->GetCameraComponent();
    lens->bConstrainAspectRatio=false;
    lens->SetFieldOfView(34.f);
    pc->SetViewTarget(studyCam.Get());
}
auto look=[&](V target,V offset,double fov)
{
    studyCam->SetActorLocationAndRotation(pos+target+offset,(-offset).Rotation());
    studyCam->GetCameraComponent()->SetFieldOfView(fov);
};
if(frame<82)look(V(0,0,1),V(552,227,23),43.);
else if(frame<113)look(V(2,0,79),V(130,-74,-4),44.);
else if(frame<146)look(V(0,0,1),V(-505,315,14),41.);
else if(frame<175)look(V(0,0,16),V(0,-510,17),46.);
else if(frame<289)look(V(18,0,38),V(80,-474,30),43.);
else if(frame<324)look(V(40,0,65),V(169,140,-5),42.);
else look(V(0,0,5),V(0,520,21),44.);
if(frame>=64 && frame<=84)look(V(2,0,79),V(130,-74,-4),44.);
if(frame>=236 && frame<261)look(V(78,9,67),V(62,-84,14),34.);
if(frame>=261 && frame<272)look(V(12,9,75),V(38,95,11),30.);
if(frame>=289 && frame<299)look(V(78,9,67),V(-42,88,13),34.);
if(frame==74 || frame==260)UE_LOG(LogTemp,Display,TEXT("ASHEN FACE %d blink=%.3f focus=%.3f"),frame,mesh->GetAnimInstance()->GetCurveValue(TEXT("Blink")),mesh->GetAnimInstance()->GetCurveValue(TEXT("Focus")));
if(frame==113)mesh->SetForcedLOD(2);
if(frame==138)mesh->SetForcedLOD(3);
if(frame==165)mesh->SetForcedLOD(0);
if(frame==137 || frame==163)UE_LOG(LogTemp,Display,TEXT("ASHEN DETAIL frame=%d lod=%d bones=%d visible=%d"),frame,mesh->GetPredictedLODLevel(),mesh->GetNumBones(),int(mesh->IsVisible()));
if(frame==178){key(EKeys::LeftMouseButton,true);}
if(frame==315)key(EKeys::LeftMouseButton,false);
if(frame==326)key(EKeys::B,true);
if(frame==327)key(EKeys::B,false);
if(frame==338)key(EKeys::B,true);
if(frame==339)key(EKeys::B,false);
if(frame==350){key(EKeys::W,true);key(EKeys::LeftShift,true);}
if(frame==397){key(EKeys::W,false);key(EKeys::LeftShift,false);}
if(frame==61 || frame==74 || frame==248 || frame==266 || frame==294 || frame==104 || frame==137 || frame==163 || frame==73 || frame==276 || frame==310 || frame==391)
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Ashen%d.png"),frame),false,false);
if(frame==73 || frame==275 || frame==310 || frame==391)
{
    const auto now=mesh->GetBoneSpaceTransformsView();
    check(now.Num()==77);
    auto pt=[&](FName Name){return mesh->GetSocketLocation(Name)-pos;};
    UE_LOG(LogTemp,Display,TEXT("ASHEN POSE frame=%d head=%s hand=%s handR=%s feet=%s/%s bow=%s nock=%s tip=%s"),frame,*pt("Head").ToString(),*pt("HandL").ToString(),*pt("HandR").ToString(),*pt("FootL").ToString(),*pt("FootR").ToString(),*pt("Bow").ToString(),*pt("arrow_nock").ToString(),*pt("Arrow").ToString());
    if(frame==73 && pt("Head").Z>60 && pt("HandL").Z<19 && pt("FootL").Z< -97 && pt("FootR").Z< -97)flags|=1;
    if(frame==275 && runner->BowDraw>.98)
    {
        auto rel=pt;
#include "AshenArrow.inl"
        if(contact)flags|=2;
        for(const TCHAR* digit:{TEXT("index"),TEXT("middle"),TEXT("ring"),TEXT("pinky"),TEXT("thumb")})
        {
            for(int j=1;j<=3;++j)
            {
                const FName l(*FString::Printf(TEXT("%s_0%d_l"),digit,j)),r(*FString::Printf(TEXT("%s_0%d_r"),digit,j));
                const V onBow=mesh->GetSocketTransform("Bow").GetRotation().UnrotateVector(rel(l)-handle);
                UE_LOG(LogTemp,Display,TEXT("ASHEN HAND %s.%d %s / %s"),digit,j,*onBow.ToString(),*(rel(r)-nock).ToString());
            }
        }
    }
}
if(frame==334 && !mesh->IsVisible() && runner->Proxy && runner->Proxy->IsVisible())flags|=4;
if(frame==346 && mesh->IsVisible() && runner->Proxy && !runner->Proxy->IsVisible())flags|=8;
if(frame==403)
{
    UE_LOG(LogTemp,Display,TEXT("ASHEN STUDY flags=%d bones=%d shots=%d"),flags,mesh->GetNumBones(),Shots);
    FPlatformMisc::RequestExit(false);
}
