// Only controller input, no teleport, velocity changes or direct call to Shoot.
const bool highHunt=FParse::Param(FCommandLine::Get(),TEXT("MoonHigh"));
if(highHunt || FParse::Param(FCommandLine::Get(),TEXT("MoonChase")))
{
    if(FParse::Param(FCommandLine::Get(),TEXT("MoonFilm")))
    {
        capture=TEXT("Chase");
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Hunt%05d.png"),frame),true,false);
    }
    static bool launched=false,draw=false,loose=false;
    static double branchX=0.;
    if(frame==25)
    {
        key(EKeys::W,true);
        key(EKeys::LeftShift,true);
    }
    if(highHunt && x< -8400.)
    {
        // Steer gently into the wall lane before jumping over the log.
        const V course(FMath::Max(460.,-9010.-x),-233.-pos.Y,0.);
        pc->SetControlRotation(FRotator(-10,x<-8870.?course.Rotation().Yaw:0.,0.));
    }
    if(at(highHunt?-8680.:-8540.))key(EKeys::SpaceBar,true);
    if(at(-8310)) key(EKeys::SpaceBar,false);
    if(x> -8330 && x< -7940 && pos.Z>185 && move->IsFalling() && !(flags&1))
    {flags|=1;shot(highHunt?1511:1501);}
    if(highHunt)
    {
        if(at(-7650))key(EKeys::SpaceBar,true);
        if(at(-7470))key(EKeys::SpaceBar,false);
        if(move->WallRunning && !(flags&256)){flags|=256;shot(1512);}
    }
    if(at(-6200))key(EKeys::E,true);
    if(move->Swinging())
    {
        if(!(flags&2)){flags|=2;shot(highHunt?1513:1503);}
        if(!launched && move->Angle()>.37)
        {
            key(EKeys::E,false);
            key(EKeys::SpaceBar,true);
            launched=true;
        }
    }
    else if(launched && !draw && move->IsFalling())
    {
        key(EKeys::SpaceBar,false);
        key(EKeys::RightMouseButton,true);
        key(EKeys::LeftMouseButton,true);
        draw=true;flags|=4;
    }
    if(draw && !loose && runner->BowDraw>.72)
    {
        if(move->IsFalling() && runner->ActiveTrick()==0 && runner->Focus<.98)flags|=8;
        shot(highHunt?1514:1504);
        key(EKeys::LeftMouseButton,false);
        key(EKeys::RightMouseButton,false);
        loose=true;
    }
    if(loose && Shots==1 && move->IsFalling())flags|=16;
    if(loose && move->IsMovingOnGround() && !(flags&32) && pos.Z>300.)
    {
        flags|=32;
        branchX=x;
        shot(highHunt?1515:1505);
    }
    if((flags&32) && x>branchX+280. && !runner->Aiming && move->Velocity.Size2D()>1260.)flags|=64;
    if(at(-3440))key(EKeys::C,true);
    if(at(-3280))key(EKeys::C,false);
    if(runner->IsCrouched() && FMath::Abs(x+2890.)<100.)flags|=128;
    if(frame%15==0)UE_LOG(LogTemp,Display,TEXT("CHASE frame=%d x=%.0f y=%.0f z=%.0f v=%.0f grip=%d flags=%d"),frame,x,pos.Y,pos.Z,move->Velocity.Size2D(),move->ActiveVine(),flags);
    if(x> -2300 || frame>=1600)
    {
        UE_LOG(LogTemp,Display,TEXT("%s RESULT flags=%d shots=%d branch=%.0f"),highHunt?TEXT("HIGH"):TEXT("CHASE"),flags,Shots,branchX);
        FPlatformMisc::RequestExit(false);
    }
    lastX=x;
    return;
}
