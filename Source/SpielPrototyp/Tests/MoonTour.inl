static const int hz=FMath::RoundToInt(1./dt);
const double sec=(frame-30.)/hz;
if(sec<0.)return;
static int grip=-1,split=0;
static double best=0.,stall=0.;
static bool tree=false;
if(frame==30)key(EKeys::B,true);
if(frame==32)key(EKeys::B,false);
if(frame==34)key(EKeys::W,true);
if(!tree)
{
    if(at(1220.))key(EKeys::Q,true);
    if(move->OnWall()){key(EKeys::Q,false);flags|=1;}
    if(x>3000. && pos.Z>730. && move->IsMovingOnGround() && !(flags&2)){flags|=2;shot(1001);}
    if(x>4800. || sec>16.)
    {
        key(EKeys::W,false);key(EKeys::Q,false);
        key(EKeys::G,true);tree=true;
    }
    lastX=x;
    return;
}
if(runner->Station!=22)return;
static bool started=false;
if(!started)
{
    started=true;lastX=0.;
    key(EKeys::G,false);
    key(EKeys::W,true);key(EKeys::LeftShift,true);key(EKeys::E,true);
}
static double begin=sec;
const double t=sec-begin;
const int section=FMath::Max(0,int(x/30000.));
const double base=section*30000.;
auto mark=[&](double local){return at(base+local);};
if(mark(section%2?2820.:3040.) || (section%2 && mark(3260.)) || mark(11900.))
    key(EKeys::SpaceBar,true);
else if(move->Swinging() && move->ActiveVine()!=grip && move->Angle()>.37)
{
    grip=move->ActiveVine();
    key(EKeys::SpaceBar,true);
    flags|=4;
}
else key(EKeys::SpaceBar,false);
if(mark(7550.))key(EKeys::C,true);
if(mark(7900.))key(EKeys::C,false);
if(mark(17750.))key(EKeys::Q,true);
if(mark(18200.))key(EKeys::Q,false);
if(move->WallRunning)flags|=8;
if(move->Sliding)flags|=16;
if(move->OnWall())flags|=32;
if(runner->ActiveTrick()==Parkour::Roll)flags|=64;
if(!runner->Flight.air)flags|=128;
if(mark(9200.) && !section)shot(1002);
if(mark(27500.) && !section)shot(1003);
if(at(298500.))shot(1004);
if(x>best+10.){best=x;stall=t;}
if(frame%hz==0 || section>split)
    UE_LOG(LogTemp,Display,TEXT("TOUR %.2f x%.0f y%.0f z%.0f v%.0f flags%d"),t,x,pos.Y-GroveCourse::Lane(22),pos.Z,move->Velocity.Size2D(),flags);
split=section;
if(x>=300000. || t>260. || t-stall>6.)
{
    UE_LOG(LogTemp,Display,TEXT("TOUR RESULT hz=%d finish=%d flags=%d time=%.2f x=%.0f"),hz,int(x>=300000.),flags,t,x);
    FPlatformMisc::RequestExit(false);
}
lastX=x;
