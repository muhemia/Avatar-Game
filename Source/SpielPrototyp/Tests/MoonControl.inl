// Mixed controls at 60 Hz. Test the actual key path and collisions in the original course.
if(frame==25)
{
    key(EKeys::H,true);key(EKeys::Up,true);key(EKeys::Four,true);
    key(EKeys::W,true);key(EKeys::D,true);
}
if(frame==27){key(EKeys::H,false);key(EKeys::Up,false);key(EKeys::Four,false);}
if(frame==52)
{
    if(Help && runner->LookScale==3.25 && runner->Appearance==3)flags|=1;
    if(FMath::Abs(move->Velocity.Size2D()-GroveMotion::Run)<1. &&
        FMath::Abs(move->Velocity.X-move->Velocity.Y)<1.)flags|=2;
    key(EKeys::H,true);key(EKeys::D,false);key(EKeys::W,false);key(EKeys::S,true);
}
if(frame==54)key(EKeys::H,false);
if(frame==89)
{
    if(!Help && move->Velocity.X< -500.)flags|=4;
    key(EKeys::S,false);key(EKeys::R,true);
}
if(frame==91)key(EKeys::R,false);
if(frame==110)
{
    runner->SetActorLocation(V(-5600,0,110),false,nullptr,ETeleportType::TeleportPhysics);
    key(EKeys::LeftMouseButton,true);
}
if(frame==160)
{
    if(runner->BowDraw>.3 && runner->Focus==1.)flags|=8;
    key(EKeys::LeftMouseButton,false);key(EKeys::E,true);
}
if(frame==162)key(EKeys::E,false);
if(frame==166)
{
    if(move->Swinging() && Shots==0 && !runner->Aiming && runner->BowDraw==0.)flags|=16;
    key(EKeys::E,true);
}
if(frame==200)
{
    if(!move->Swinging() && move->IsMovingOnGround())flags|=32;
    key(EKeys::E,false);key(EKeys::R,true);
}
if(frame==202)key(EKeys::R,false);
if(frame==215){key(EKeys::W,true);key(EKeys::LeftShift,true);}
if(frame==255)key(EKeys::C,true);
if(frame==257)key(EKeys::C,false);
if(frame==267)
{
    if(runner->IsCrouched() && move->Sliding)flags|=64;
    key(EKeys::SpaceBar,true);
}
if(frame==269)key(EKeys::SpaceBar,false);
if(frame==275)
{
    if(!runner->IsCrouched() && move->IsFalling() && runner->ActiveTrick()==2)flags|=128;
    key(EKeys::W,false);key(EKeys::LeftShift,false);
}
if(frame==325)
{
    runner->SetActorLocation(V(-3190,0,110),false,nullptr,ETeleportType::TeleportPhysics);
    runner->GetCharacterMovement()->Velocity=V(420,0,0);
    key(EKeys::C,true);
}
if(frame==327)key(EKeys::C,false);
if(frame==381)
{
    if(runner->IsCrouched() && !move->Sliding && FMath::Abs(x+2890.)<80.)flags|=256;
    key(EKeys::W,true);
}
if(frame==411)
{
    if(!runner->IsCrouched() && x> -2760.)flags|=512;
    key(EKeys::W,false);
    runner->SetActorLocation(V(0,0,-1050),false,nullptr,ETeleportType::TeleportPhysics);
}
if(frame==425)
{
    if(FMath::Abs(x-GroveMotion::StartX)<1. && move->IsMovingOnGround())flags|=1024;
    UE_LOG(LogTemp,Display,TEXT("INPUT TEST flags=%d"),flags);
    FPlatformMisc::RequestExit(false);
}
