static const int hz=FMath::RoundToInt(1./dt);
const int sample=frame-30;
if(sample<0)return;
const int stage=sample/(5*hz), tick=sample%(5*hz);
const FKey slots[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Nine,EKeys::Zero,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::One,EKeys::Three,EKeys::Three,EKeys::Three};
const double y=pos.Y-GroveCourse::Lane(runner->Station);
const auto& g=move->GripWall;
const bool wall=move->OnWall();
static int grip=-1,mask=0;
static bool release=false,grab=false;
static double since=0.;
auto tap=[&](FKey button){key(button,true); if(button==EKeys::SpaceBar)release=true;else grab=true;};
auto moment=[&](double t){return tick==FMath::RoundToInt(hz*t);};
if(release){key(EKeys::SpaceBar,false);release=false;}
if(grab){key(EKeys::Q,false);grab=false;}
if(!tick)
{
    for(FKey button:{EKeys::W,EKeys::E,EKeys::C,EKeys::A,EKeys::D,EKeys::S})key(button,false);
    key(EKeys::LeftShift,stage<12);
    key(slots[stage],true);
    since=0.;grip=-1;
}
if(tick==2)key(slots[stage],false);
if(moment(.2)){key(EKeys::LeftShift,true);key(EKeys::W,true);}
if(tick<4){lastX=0.;return;}
if(tick%(hz/5)==0)
    UE_LOG(LogTemp,Display,TEXT("CL %d %.2f x%.0f y%.0f z%.0f v%.0f mode%d rope%d hits%d"),stage,tick/double(hz),x,y,pos.Z,move->Velocity.Size2D(),wall?int(g.Mode):move->WallRunning?5:0,move->ActiveVine(),flags);
if(wall && !since)since=tick/double(hz);
const double age=tick/double(hz)-since;
if(stage==0)
{
    if(at(520.)){key(EKeys::LeftShift,false);tap(EKeys::Q);}
    if(wall && age<.42){key(EKeys::D,true);flags|=1;}
    if(wall && age>.42){key(EKeys::D,false);if(y>40.)flags|=2;}
    if(wall && g.Mode==FClimbState::Pull)flags|=4;
    if(pos.Z>750. && x>1030. && move->IsMovingOnGround())flags|=8;
    if(moment(1.7))shot(801);
}
if(stage==1)
{
    if(at(1840.))tap(EKeys::SpaceBar);
    if(at(2060.))tap(EKeys::Q);
    if(wall && g.Mode==FClimbState::Rise)flags|=16;
    if(pos.Z>630. && x>2500. && move->IsMovingOnGround())flags|=32;
    if(moment(2.55))shot(802);
}
if(stage==2)
{
    if(at(910.) || at(2630.))tap(EKeys::Q);
    if(g.Low && wall && g.Mode==FClimbState::Pull)flags|=64;
    if(pos.Z>384. && x>3120. && move->IsMovingOnGround())flags|=128;
}
if(stage==3 || stage==4)
{
    if(at(625.)){key(EKeys::LeftShift,false);tap(EKeys::Q);}
    if(stage==3 && wall && age<1.38){key(EKeys::W,false);key(EKeys::D,true);}
    if(stage==3 && wall && age>1.38){key(EKeys::D,false);key(EKeys::W,true);}
    if(stage==3 && wall && y>245. && x>1120.)flags|=256;
    if(stage==4 && wall && pos.Z>750. && x>1030.)flags|=512;
    if(stage==3 && moment(2.2))shot(803);
    if(stage==4 && moment(3.2))shot(804);
    if(stage==4 && moment(3.55))key(EKeys::C,true);
    if(stage==4 && moment(3.85) && !wall && move->IsFalling())flags|=1024;
}
if(stage==5)
{
    if(at(1350.))key(EKeys::C,true);
    if(at(1600.))key(EKeys::C,false);
    if(move->Sliding)mask|=1;
    if(at(2230.)||at(2650.))tap(EKeys::SpaceBar);
    if(!runner->Flight.air)mask|=2;
    if(move->WallRunning && mask==3)flags|=2048;
}
if(stage==6)
{
    if(at(600.)){key(EKeys::LeftShift,false);tap(EKeys::Q);}
    if(wall && age>1. && y<5. && pos.Z>390. && pos.Z<480.){flags|=4096;key(EKeys::D,true);}
    if(y>285.)key(EKeys::D,false);
    if(x>1080. && pos.Z>505. && move->IsMovingOnGround())flags|=8192;
}
if(stage>=7 && stage<=9)
{
    if(stage==8 && at(790.)){key(EKeys::LeftShift,false);tap(EKeys::Q);}
    if(stage==8 && wall && pos.Z>510.){key(EKeys::W,false);tap(EKeys::SpaceBar);key(EKeys::E,true);}
    if(stage!=8 && moment(.4))key(EKeys::E,true);
    if(move->Swinging() && stage==8)key(EKeys::W,true);
    if(move->Swinging() && move->Angle()>.34 && move->ActiveVine()!=grip)
    {
        grip=move->ActiveVine();
        tap(EKeys::SpaceBar);
        if(stage==8 && grip==12)key(EKeys::W,false);
    }
    if(stage==7 && grip>=8 && grip<=10)flags|=16384;
    if(stage==7 && moment(3.25))shot(805);
    if(stage==8 && grip==12 && x< -1900. && pos.Z>282. && move->IsMovingOnGround())flags|=32768;
    if(stage==9 && move->WallRunning && move->WallAge>.19)tap(EKeys::SpaceBar);
    if(stage==9 && runner->Flight.kicks>0 && at(3740.))tap(EKeys::Q);
    if(stage==9 && grip==13 && x>4200. && pos.Z>640. && move->IsMovingOnGround())flags|=65536;
}
if(stage==10)
{
    if(moment(.32))
    {
        key(EKeys::W,false);
        runner->SetActorLocation(V(822,GroveCourse::Lane(12),556));
        runner->GetCharacterMovement()->Velocity=V(0,0,-300.);
        tap(EKeys::Q);
    }
    if(moment(.7))key(EKeys::D,true);
    if(moment(1.25) && wall && g.Edge && y>85.){flags|=131072;shot(901);}
    if(moment(1.38)){key(EKeys::D,false);key(EKeys::W,true);}
    if(moment(1.51))key(EKeys::C,true);
    if(moment(1.75) && !wall && move->IsFalling())flags|=262144;
    if(moment(2.55) && !runner->IsCrouched() && move->IsMovingOnGround())flags|=524288;
    if(moment(3.1))key(EKeys::F,true);
    if(moment(3.2)){key(EKeys::F,false);if(x<65. && !wall && runner->Flight.air && !move->Swinging())flags|=1048576;}
}
if(stage==11)
{
    if(at(910.))tap(EKeys::Q);
    if(wall && g.Over && !(mask&4)){tap(EKeys::SpaceBar);mask|=4;}
    if(x>1300. && pos.Z>280. && runner->Flight.air && (mask&4))flags|=2097152;
}
if(stage>=12)
{
    if(stage==12 && at(2200.))tap(EKeys::SpaceBar);
    if(stage==12 && x>2540. && pos.Z>185. && runner->Flight.air)flags|=4194304;
    if(stage==13 && at(2350.))tap(EKeys::SpaceBar);
    if(stage==13 && x>2540. && pos.Z>150. && !runner->Flight.air)mask|=8;
    if(stage==13 && x>2940. && move->IsMovingOnGround() && (mask&8))flags|=8388608;
    if(stage==13 && moment(4.85))
    {
        UE_LOG(LogTemp,Display,TEXT("CLIMB RESULT hz=%d flags=%d"),hz,flags);
        FPlatformMisc::RequestExit(false);
    }
}
lastX=x;
