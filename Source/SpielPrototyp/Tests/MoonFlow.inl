// The game mode samples after physics. Send key events for the next controller tick.
static const int hz=FMath::RoundToInt(1./dt);
const int tick=frame-30;
const double pace=move->Velocity.Size2D();
static double coast=0., haltX=0., stopDistance=-1., hitReach=0., returnReach=0., airSpeed=0.;
auto* arm=runner->FindComponentByClass<UGroveCameraArm>();
auto* cam=runner->FindComponentByClass<UCameraComponent>();
if(tick==0){ key(EKeys::W,true); key(EKeys::LeftShift,true); }
if(tick==1 && pace>0.) flags|=1;
if(tick==hz)
{
    coast=pace;
    UE_LOG(LogTemp,Display,TEXT("FLOW %d one-second=%.3f x=%.3f fov=%.2f"),hz,pace,x,cam->FieldOfView);
    if(FMath::Abs(pace-GroveMotion::Accelerate(0.,GroveMotion::Sprint,1.))<1.) flags|=2;
    key(EKeys::LeftShift,false);
}
if(tick==hz+hz/2)
{
    if(FMath::Abs(coast-pace)<1.) flags|=4;
    haltX=x;
    key(EKeys::W,false);
}
if(tick>hz+hz/2 && tick<3*hz && stopDistance<0. && pace<1.)
{
    stopDistance=x-haltX;
    if(stopDistance>240. && stopDistance<290.) flags|=8;
}
if(tick==3*hz)
{
    runner->SetActorLocation(V(3000,120,110),false,nullptr,ETeleportType::TeleportPhysics);
    pc->SetControlRotation(FRotator(0,-90,0));
}
if(tick==4*hz)
{
    hitReach=arm->Extension();
    if(hitReach>.35 && hitReach<.5 && cam->GetComponentLocation().Y<290.) flags|=16;
    pc->SetControlRotation(FRotator(0,0,0));
}
if(tick>4*hz && tick<5*hz && returnReach==0. && arm->Extension()>hitReach+.001)
{
    returnReach=arm->Extension();
    if(returnReach<.75) flags|=32;
}
if(tick==5*hz)
{
    if(arm->Extension()>.99)flags|=64;
    UE_LOG(LogTemp,Display,TEXT("CAMERA TEST hit=%.3f first=%.3f final=%.3f"),hitReach,returnReach,arm->Extension());
    key(EKeys::RightMouseButton,true);
}
if(tick==6*hz)
{
    if(runner->Focus<.8 && runner->Focus>.72 && cam->FieldOfView<57. && runner->Aiming)flags|=128;
    key(EKeys::RightMouseButton,false);
    key(EKeys::R,true);
}
if(tick==6*hz+2)key(EKeys::R,false);
if(tick==7*hz)
{
    if(runner->Focus==1. && !runner->Aiming && FMath::Abs(cam->FieldOfView-79.)<.1 &&
       FMath::Abs(x-GroveMotion::StartX)<1. && UGameplayStatics::GetGlobalTimeDilation(this)==1.f)flags|=256;
    key(EKeys::W,true);
}
if(tick==8*hz)
{
    airSpeed=pace;
    key(EKeys::W,false);
    key(EKeys::SpaceBar,true);
}
if(tick==8*hz+2)key(EKeys::SpaceBar,false);
if(tick==8*hz+hz/3 && move->IsFalling() && pos.Z>260. && FMath::Abs(airSpeed-pace)<1.)flags|=512;
if(tick==9*hz)
{
    if(move->IsMovingOnGround() && pos.Z<112.) flags|=1024;
    UE_LOG(LogTemp,Display,TEXT("FLOW hz=%d brake-cm=%.2f flags=%d"),hz,stopDistance,flags);
    FPlatformMisc::RequestExit(false);
}
