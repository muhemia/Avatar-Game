// Input-only replay on Traverse. Reset separates independent checks.
// Phase 0 of this test is a continuous run from the actual level spawn.
static const int rate=FMath::RoundToInt(1./dt);
const int phase=(frame-1)/(10*rate);
const int tick=(frame-1)%(10*rate);
const V p=pos-SpawnPoint;
#include "AshenMetrics.inl"
#include "AshenSide.inl"
static bool released=false, loose=false;
static int pulse=0;
if(pulse){key(EKeys::SpaceBar,false);key(EKeys::Q,false);pulse=0;}
auto press=[&](FKey button){key(button,true);pulse=1;};
if(tick==0 && phase)
{
    for(FKey button:{EKeys::W,EKeys::LeftShift,EKeys::A,EKeys::D,EKeys::E,EKeys::C,EKeys::RightMouseButton,EKeys::LeftMouseButton})
        key(button,false);
    key(EKeys::R,true);
}
if(tick==1)key(EKeys::R,false);
if(phase==0)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("MoonFilm")) && frame<=231)
    {
        capture=TEXT("Traverse");
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Traverse%05d.png"),frame),true,false);
    }
    if(tick==rate/2)shot(1800);
    if(tick==rate){key(EKeys::W,true);key(EKeys::LeftShift,true);}
    if(p.X<980 && move->Velocity.Size2D()>1050.)flags|=1;
    if(at(885))press(EKeys::Q);
    if(move->OnWall() && !(flags&2)){flags|=2;shot(1801);}
    if((flags&2) && p.Z>300 && move->IsMovingOnGround() && p.X<2200)flags|=4;
    if(at(2300))press(EKeys::SpaceBar);
    if(move->WallRunning && !(flags&8)){flags|=8;shot(1802);}
    if(at(3150))key(EKeys::E,true);
    if(move->Swinging()){
        if(!(flags&16)){flags|=16;shot(1803);}
        if(!released && move->Angle()>.37){
            released=true;key(EKeys::E,false);press(EKeys::SpaceBar);
        }
    }
    else if(released && !loose && move->IsFalling()){
        if(!(flags&32)){flags|=32;key(EKeys::RightMouseButton,true);key(EKeys::LeftMouseButton,true);}
        if(runner->BowDraw>.72 && runner->Focus<.98){
            loose=true;shot(1804);key(EKeys::LeftMouseButton,false);key(EKeys::RightMouseButton,false);
        }
    }
    if(loose && Shots==1 && move->IsFalling())flags|=64;
    if((flags&64) && p.X>5150 && p.Z>300 && move->IsMovingOnGround() && !(flags&128)){flags|=128;shot(1805);}
    if(at(6570))key(EKeys::C,true);
    if(at(6770))key(EKeys::C,false);
    if(move->Sliding && FMath::Abs(p.X-7130)<95)flags|=256;
    if(p.X>8000 && move->IsMovingOnGround() && move->Velocity.Size2D()>1200){
        flags|=512;key(EKeys::W,false);key(EKeys::LeftShift,false);
    }
    if(tick%(rate/6)==0)UE_LOG(LogTemp,Display,TEXT("RIDGE t=%d pos=%.0f %.0f %.0f speed=%.0f grip=%d flags=%d"),tick,p.X,p.Y,p.Z,move->Velocity.Size2D(),move->ActiveVine(),flags);
}
if(phase==1){
    if(tick==rate/2)key(EKeys::LeftMouseButton,true);
    if(tick>=rate/3 && tick<rate*2){
        V eye;FRotator look;pc->GetPlayerViewPoint(eye,look);
        pc->SetControlRotation((ChestPosition()-eye).Rotation());
    }
    if(tick==rate*2)key(EKeys::LeftMouseButton,false);
    if(Hits && Deer.Bleed>0)flags|=1024;
    if(Hits && V::Dist2D(Prey,Escape[0])>500 && Prints.ContainsByPredicate([](const Track& t){return t.Red && t.Species==0;}))flags|=2048;
}
if(phase==2){
    if(tick==5 && !Hits && !Shots && V::Dist2D(pos,SpawnPoint)<5 && !move->OnWall() && !move->Swinging())flags|=4096;
    if(tick==rate/2)key(EKeys::A,true);
    if(tick==rate*2){if(p.Y< -600)flags|=8192;key(EKeys::A,false);key(EKeys::D,true);}
    if(tick==rate*5){if(p.Y>600)flags|=16384;key(EKeys::D,false);}
}
if(phase==3){
    if(tick==10){key(EKeys::W,true);key(EKeys::LeftShift,true);}
    if(at(730))press(EKeys::SpaceBar);
    static bool challenged=false, repelled=false, lateGrab=false;
    if(at(947) && move->IsFalling()){
        press(EKeys::SpaceBar);
        challenged=true;
    }
    if(challenged && tick<3*rate && (move->Velocity.X < -10. || runner->Flight.kicks>0 || !runner->Flight.air))repelled=true;
    if(at(4540)){key(EKeys::E,true);lateGrab=true;} // intentionally beyond the rear catch window
    if(at(5040)){key(EKeys::E,false);press(EKeys::Q);}
    if(p.X>5400 && p.Z>300 && move->IsMovingOnGround())flags|=131072;
    if(tick>=2*rate && tick<3*rate && challenged && !repelled && p.X>950 && p.X<1000 && move->IsMovingOnGround() && runner->Flight.kicks==0)flags|=32768;
    if(tick==rate*3)press(EKeys::Q);
    if(lateGrab && (flags&32768) && p.X>4620 && p.X<5100 && p.Z<5 && !move->Swinging() && move->IsMovingOnGround())flags|=65536;
}
if(phase==3 && tick%(rate/3)==0)UE_LOG(LogTemp,Display,TEXT("MISS t=%d pos=%.0f %.0f %.0f speed=%.0f flags=%d"),tick,p.X,p.Y,p.Z,move->Velocity.Size2D(),flags);
if(phase==4 && tick==6){
    UE_LOG(LogTemp,Display,TEXT("RIDGE RESULT flags=%d hz=%d anchors=%d"),flags,rate,Anchors.Num());
    FPlatformMisc::RequestExit(false);
}
lastX=x;
