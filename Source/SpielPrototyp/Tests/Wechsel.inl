// Changing the map with the hunter. -Held=2 does the same with the violet one and the mountains. Start on the Leuchtwald with -Reise -Held=1: the game has to open the desert by itself,
// then the red one is chosen and goes to the forest, then the yellow one again. Statics outlive the levels, frames do not.
static int leg=0,rest=0;static double began=FPlatformTime::Seconds();
static int32 away=0;if(!away){away=1;FParse::Value(FCommandLine::Get(),TEXT("Held="),away);away=away==2?2:1;}
const bool dune=GetWorld()->GetMapName().EndsWith(away==2?TEXT("Violettgrat"):TEXT("Wueste"));
++rest;
if(Reise && rest>90)
{
    const bool begun=Reise->Part==UGroveReise::EPart::Opening || Reise->Teaching();
    UE_LOG(LogTemp,Display,TEXT("WECHSEL %d map=%s held=%d teil=%d pos=%s start=%s"),leg,*GetWorld()->GetMapName(),Hero,int(Reise->Part),*runner->GetActorLocation().ToCompactString(),*SpawnPoint.ToCompactString());
    const bool place=V::Dist2D(runner->GetActorLocation(),SpawnPoint)<120.;
    if(leg==0){if(dune && Hero==away && Reise->Part==UGroveReise::EPart::Title && place)flags|=1;}
    else if(leg==1){if(!dune && Hero==0 && begun && place)flags|=2;}
    else if(dune && Hero==away && begun && place)flags|=4;
    ++leg;rest=0;
    if(leg==3)
    {
        UE_LOG(LogTemp,Display,TEXT("WECHSEL RESULT flags=%d in %.0f s"),flags,FPlatformTime::Seconds()-began);
        FPlatformMisc::RequestExit(false);
    }
    else {CloseMenu();Reise->Choose(leg==1?0:away);}
}
