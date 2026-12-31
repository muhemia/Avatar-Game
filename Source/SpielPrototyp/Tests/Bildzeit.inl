// Wall clock per frame: standing at the spawn, then close to the fleeing Velis.
static TArray<double> times[2];
static double last=0.;
const double now=FPlatformTime::Seconds();
const int part=frame<700?0:1;
if(frame==1 && GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
if(part==0)pc->SetControlRotation(FRotator(-6,33,0));
else
{
    runner->SetActorLocation(Prey+V(-420,-160,110));
    pc->SetControlRotation((ChestPosition()-pos).Rotation());
}
if((frame>200 && frame<700) || frame>760)times[part].Add((now-last)*1000.);
last=now;
if(frame==1200)
{
    for(int i=0;i<2;++i)
    {
        times[i].Sort();
        UE_LOG(LogTemp,Display,TEXT("BILDZEIT %d median=%.2f p95=%.2f ms n=%d"),i,times[i][times[i].Num()/2],times[i][times[i].Num()*95/100],times[i].Num());
    }
    FPlatformMisc::RequestExit(false);
}
