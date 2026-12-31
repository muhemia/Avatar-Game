// Real route inputs, synced to game time at 30, 60 and 120 Hz.
static const int hz=FMath::RoundToInt(1./dt);
const double sec=(frame-30.)/hz;
if(sec<0.)return;
const int stage=sec<4.?0:sec<8.?1:sec<12.?2:sec<17.?3:sec<21.?4:sec<28.?5:sec<38.?6:sec<42.?7:8;
constexpr int begins[]={0,4,8,12,17,21,28,38,42};
const int tick=frame-30-begins[stage]*hz;
const FKey slots[]={EKeys::One,EKeys::Five,EKeys::Seven,EKeys::Six,EKeys::Nine,EKeys::Zero,EKeys::Z,EKeys::One,EKeys::Five};
const double speed=move->Velocity.Size2D();
static int kicks=0, grip=-1;
static bool jumpHeld=false, left=false,rightKey=false;
static double wall=-1., jumpX=0., maxCombo=0.,land=-1.;
static int combo=0, checks=0;
auto jump=[&](){key(EKeys::SpaceBar,true);jumpHeld=true;};
auto moment=[&](double time){return tick==FMath::RoundToInt(time*hz);};
if(jumpHeld){key(EKeys::SpaceBar,false);jumpHeld=false;}
if(!tick)
{
    key(EKeys::W,false);key(EKeys::LeftShift,false);key(EKeys::E,false);
    key(EKeys::A,false);key(EKeys::D,false);key(EKeys::C,false);
    key(slots[stage],true);
    wall=land=-1.;jumpX=0.;kicks=0;grip=-1;left=rightKey=false;
}
if(tick==2)key(slots[stage],false);
if(moment(.2)){key(EKeys::W,true);key(EKeys::LeftShift,true);}
if(tick>2 && tick%(hz/5)==0)
    UE_LOG(LogTemp,Display,TEXT("PARK %d %.2f x%.0f y%.0f z%.0f v%.0f vz%.0f wall%.2f kick%d trick%d vine%d chain%d mask%d"),
        stage,tick/double(hz),x,pos.Y-GroveCourse::Lane(runner->Station),pos.Z,speed,move->Velocity.Z,move->WallAge,
        runner->Flight.kicks,runner->ActiveTrick(),move->ActiveVine(),runner->Rhythm.count,flags);
if(stage==0)
{
    if(moment(.85) || moment(1.05) || moment(1.22) || moment(2.) || moment(2.46))jump();
    if(moment(1.16) && !runner->Flight.air && move->Velocity.Z>430. && runner->ActiveTrick()==Parkour::Front) flags|=1;
    if(moment(1.32))shot(710);
    if(moment(1.42) && move->Velocity.Z<120. && !runner->Flight.air)flags|=2;
    if(moment(1.93) && runner->Flight.air && move->IsMovingOnGround())flags|=4;
    if(moment(2.6) && !runner->Flight.air && move->Velocity.Z>345.)flags|=8;
    if(moment(3.4) && move->IsMovingOnGround() && !runner->HighLanding && runner->Rhythm.count==0)flags|=16;
}
if((stage>=1 && stage<=3) || stage==6)
{
    if(x>=1310. && tick>hz/3 && !jumpX){jump();jumpX=x;}
    if(stage==6 && at(1960.))jump();
    if(move->WallRunning)
    {
        if(wall<0.)wall=sec;
        if(stage==1 && move->WallSide>0.)flags|=32;
        if(stage==2 && move->WallSide<0.)flags|=64;
        if(stage==3 && move->WallSide<0. && kicks==1)flags|=128;
        if(stage==6)combo|=2;
        if(stage==1 && sec-wall>.22 && sec-wall<.22+dt*1.1)shot(711);
        if(stage!=2 && move->WallAge>.36 && kicks<(stage==3?3:1))
        {
            jump();++kicks;
            if(stage==3)
            {
                left=move->WallSide>0.;rightKey=!left;
                key(EKeys::A,left);key(EKeys::D,rightKey);
            }
        }
    }
    else if(kicks && stage==1 && runner->Flight.kicks==1)
    {
        if(move->Velocity.Y< -400.)flags|=256;
        if(wall>0. && sec-wall>.54 && runner->Flight.air) jump();
        if(!runner->Flight.air && move->Velocity.Z>400.)flags|=512;
    }
    if(stage==2 && wall>0. && sec-wall>1.3 && !move->WallRunning)flags|=1024;
    if(stage==3 && runner->Flight.kicks==3 && !runner->Flight.CanKick())flags|=2048;
}
if(stage==4 && tick>hz)
{
    if(runner->ActiveTrick()==Parkour::Roll && move->IsMovingOnGround())
    {
        if(land<0.)land=sec;
        if(sec-land>.16 && sec-land<.16+dt*1.1)shot(712);
        if(speed>1200.)flags|=4096;
    }
}
if(stage==5 || stage==6)
{
    if(moment(.4))key(EKeys::E,true);
    if(move->Swinging() && move->Angle()>.37 && move->ActiveVine()!=grip)
    {
        grip=move->ActiveVine();
        jump();
    }
    if(stage==5)
    {
        if(grip>=0 && move->IsFalling() && runner->ActiveTrick()!=0 && runner->Flight.air)flags|=8192;
        if(grip>=2 && speed>GroveMotion::Sprint)flags|=16384;
    }
    if(stage==6 && tick>hz/2)
    {
        if(runner->ActiveTrick()==Parkour::Vault && speed>2200.)checks|=1;
        if(runner->ActiveTrick()==Parkour::Roll && x>3800.)checks|=2;
        if(runner->Rhythm.count>=6 && speed>2400.)checks|=4;
        if(!runner->Flight.air && runner->ActiveTrick()==Parkour::Front)combo|=1;
        if(runner->Flight.kicks>0)combo|=4;
        if(move->Swinging())combo|=8;
        if(at(12910.))jump();
        if(at(11960.) || at(14960.))key(EKeys::C,true);
        if(at(12180.) || at(15200.))key(EKeys::C,false);
        if(move->Sliding && FMath::Abs(x-12500.)<95.)combo|=16;
        if(x>15900. && move->IsMovingOnGround())combo|=32;
        if(at(13500.))shot(713);
        maxCombo=FMath::Max(speed,maxCombo);
    }
}
if(stage==5 && moment(6.88))shot(715);
if(stage==7)
{
    if(moment(.4))runner->GetCharacterMovement()->Velocity=V(GroveMotion::Peak,0,0);
    if(moment(.6) || moment(1.35) || moment(2.1))jump();
    if(moment(1.21))shot(714);
    if(moment(3.1))
    {
        if(speed<=GroveMotion::Peak+.01 && speed>2000. && !runner->Rhythm.count)flags|=32768;
    }
}
if(stage==8)
{
    if(moment(.4))runner->GetCharacterMovement()->Velocity=V(GroveMotion::Peak,0,0);
    if(tick>hz/2 && x>1310. && !jumpX){key(EKeys::SpaceBar,true);jumpX=x;}
    if(move->WallRunning && move->WallAge>.45 && speed>2450. && runner->Flight.air && !runner->Flight.kicks)
        checks|=8;
    if(moment(2.65))
    {
        key(EKeys::SpaceBar,false);
        if(!move->WallRunning && runner->Flight.air && !runner->Flight.kicks && move->IsMovingOnGround())
            checks|=16;
        UE_LOG(LogTemp,Display,TEXT("PARK RESULT hz=%d flags=%d combo=%d checks=%d peak=%.1f"),hz,flags,combo,checks,maxCombo);
        FPlatformMisc::RequestExit(false);
    }
}
// Only human-reachable runs go into the capture. Exclude the injected speed test.
static const bool film=FParse::Param(FCommandLine::Get(),TEXT("MoonFilm"));
static int picture=0;
if(film && ((stage==3 && tick>=hz && tick<4*hz) || (stage==5 && tick>=hz && tick<7*hz)
    || (stage==6 && tick>=hz/2 && tick<10*hz)))
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Course%05d.png"),++picture),true,false);
lastX=x;
