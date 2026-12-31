// Compare A/D at rest, walking speed and sprint with and without W.
// The same simulated input is sent to the actual pawn in all three modes.
const int trial=(frame-1)/125, tick=(frame-1)%125;
static V origin;
static double inbound=0;
if(trial==12)
{
    UE_LOG(LogTemp,Display,TEXT("LATERAL RESULT flags=%d mode=%s"),flags,Training?TEXT("Training"):Habitat?TEXT("Traverse"):TEXT("Reference"));
    FPlatformMisc::RequestExit(false);
    return;
}
if(tick==0)
{
    for(FKey button:{EKeys::A,EKeys::D,EKeys::W,EKeys::LeftShift})key(button,false);
    key(EKeys::R,true);
}
if(tick==1)key(EKeys::R,false);
const int speedCase=trial/4;
if(tick==8 && speedCase){key(EKeys::W,true);if(speedCase==2)key(EKeys::LeftShift,true);}
const bool right=(trial%2)==1,diagonal=(trial%4)>=2;
if(tick==62)
{
    origin=pos;inbound=move->Velocity.Size2D();
    key(EKeys::W,diagonal);key(right?EKeys::D:EKeys::A,true);
}
if(tick==83)
{
    const double lateral=(pos.Y-origin.Y)*(right?1.:-1.);
    const bool speedOk=speedCase==0 ? inbound<10. : speedCase==1 ? FMath::Abs(inbound-625.)<10. : inbound>1050.;
    const bool moved=lateral>65. && (!diagonal || pos.X>origin.X+50.);
    if(speedOk && moved) flags|=1<<trial;
    UE_LOG(LogTemp,Display,TEXT("LATERAL trial=%d speed=%.1f dx=%.1f dy=%.1f ok=%d"),trial,inbound,pos.X-origin.X,pos.Y-origin.Y,int(speedOk && moved));
}
