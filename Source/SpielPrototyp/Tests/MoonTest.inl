// Input replay in a dedicated -game instance. Does not run in ordinary play.
static int frame=0, flags=0;
static double lastX=-10300;
const V pos=runner->GetActorLocation();
const double x=pos.X;
auto key=[pc](FKey button,bool down)
{
    pc->InputKey(FInputKeyEventArgs::CreateSimulated(button,down?IE_Pressed:IE_Released,down?1.f:0.f));
};
auto at=[&](double marker){return x>=marker && lastX<marker;};
// Left Ctrl switches: taps the key until the hunter stalks as wished. Call it in every frame.
auto stalk=[&](bool on){static bool tapped=false;if(tapped){key(EKeys::LeftControl,false);tapped=false;}else if(runner->Stealth!=on){key(EKeys::LeftControl,true);tapped=true;}};
static FString capture;
auto shot=[](int n)
{
    if(!capture.IsEmpty() || FParse::Param(FCommandLine::Get(),TEXT("Messen")))return;
    if(!FParse::Param(FCommandLine::Get(),TEXT("NullRHI")))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Moon%d.png"),n),true,false);
};
++frame;
static const bool timing=FParse::Param(FCommandLine::Get(),TEXT("Messen"));
if(timing)
#include "Messung.inl"
if(FParse::Param(FCommandLine::Get(),TEXT("RunTrial")))
{
#include "RunTrial.inl"
    return;
}
#include "AshenRecord.inl"
if(FParse::Param(FCommandLine::Get(),TEXT("AshenRun")))
{
#include "AshenRun.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("AshenStudy")))
{
#include "AshenStudy.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("HeldBild")))
{
#include "HeldBild.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("HeldStudie")))
{
#include "HeldStudie.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("ReiseLauf")))
{
#include "ReiseLauf.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Wechsel")))
{
#include "Wechsel.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MenuLauf")))
{
#include "MenuLauf.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Bergsteigen")))
{
[&]{  // a function of its own, Tick became too large to optimise
#include "Bergsteigen.inl"
}();
return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("WaldLauf")))
{
#include "WaldLauf.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("WaldBlicke")))
{
[&]{  // a function of its own, Tick became too large to optimise
#include "WaldBlicke.inl"
}();
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Savanne")))
{
[&]{  // a function of its own, Tick became too large to optimise
#include "Savanne.inl"
}();
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Herdenjagd")))
{
#include "Herdenjagd.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("HerdeStudie")))
{
#include "HerdeStudie.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Jagd")))
{
#include "Jagd.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Bildzeit")))
{
#include "Bildzeit.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Klettersprung")))
{
[&]{  // a function of its own, Tick became too large to optimise
#include "Klettersprung.inl"
}();
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Spuersinn")))
{
#include "Spuersinn.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("Schleichen")))
{
#include "Schleichen.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("JagdTier")))
{
#include "JagdTier.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("TierStudie")))
{
#include "TierStudie.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("VelisStudy")))
{
#include "VelisStudy.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("AshenForm")))
{
#include "AshenForm.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("TestLateral")))
{
#include "Lateral.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("TraverseTest")))
{
#include "Traverse.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonLab")))
{
#include "MoonLab.inl"
    return;
}
#include "Chase.inl"
if(FParse::Param(FCommandLine::Get(),TEXT("MoonBird")))
{
    if(frame==1 || frame==4)key(EKeys::J,true);
    if(frame==2 || frame==5)key(EKeys::J,false);
    if(frame==175)key(EKeys::RightMouseButton,true);
    if(frame==183)key(EKeys::LeftMouseButton,true);
    if(frame>175 && frame<267)
    {
        V eye;FRotator look;pc->GetPlayerViewPoint(eye,look);
        pc->SetControlRotation((Kite->GetComponentTransform().TransformPosition(V(24,0,9))-eye).Rotation());
    }
    if(frame==260){if(Perched && Quarry==2)flags|=1;shot(1522);}
    if(frame==264)key(EKeys::LeftMouseButton,false);
    if(frame==295)key(EKeys::RightMouseButton,false);
    if(frame==330)
    {
        if(Hunts[2].Struck==1 && Shots==1)flags|=2;
        UE_LOG(LogTemp,Display,TEXT("BIRD RESULT flags=%d life=%.2f perch=%d hits=%d"),flags,Bird.Health,int(Perched),Hits);
        FPlatformMisc::RequestExit(false);
    }
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonFork")))
{
    // Isolate the turn from the full approach. Repeat with a missed grab.
    static bool letGo=false;
    const int tick=frame>300?frame-300:frame;
    if(tick==1)
    {
        ResetHunt(true);
        pc->SetControlRotation(FRotator(-10,90,0));
        runner->SetActorLocation(V(-4670,0,456));
        runner->GetCharacterMovement()->StopMovementImmediately();
        key(EKeys::W,true);key(EKeys::LeftShift,true);
    }
    if(tick>5 && pos.Y>880 && pos.Y<1440 && move->IsMovingOnGround() && pos.Z>410)flags|=1;
    if(frame==88){key(EKeys::E,true);key(EKeys::SpaceBar,true);}
    if(frame==92)key(EKeys::SpaceBar,false);
    if(frame<300 && pos.Y>1260 && !letGo)
    {
        if(move->Swinging() && move->Angle()>.39)
        {
            flags|=2;letGo=true;key(EKeys::E,false);key(EKeys::SpaceBar,true);
        }
    }
    if(letGo && !move->Swinging())key(EKeys::SpaceBar,false);
    if(frame<300 && letGo && pos.Y>3100 && pos.Z>520 && move->IsMovingOnGround() && !(flags&4))
    {flags|=4;shot(1521);}
    if(frame>305 && pos.Y>2150 && pos.Z<220 && move->IsMovingOnGround() && move->Velocity.Size2D()>800)flags|=8;
    if(frame%20==0)UE_LOG(LogTemp,Display,TEXT("FORK %d x=%.0f y=%.0f z=%.0f flags=%d"),frame,pos.X,pos.Y,pos.Z,flags);
    if(tick==244){key(EKeys::W,false);key(EKeys::LeftShift,false);}
    if(frame==550)
    {
        UE_LOG(LogTemp,Display,TEXT("FORK RESULT flags=%d"),flags);
        FPlatformMisc::RequestExit(false);
    }
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonHunt")))
{
    if(frame==1)key(EKeys::J,true);
    if(frame==2)key(EKeys::J,false);
    if(frame==4)key(EKeys::J,true);
    if(frame==5)key(EKeys::J,false);
    if(Perched && Fold>.8 && Quarry==2 && !(flags&1)){flags|=1;shot(1401);}
    if(frame==410)
    {
        ResetHunt(true);
        Hunts[0].Clue=Hunts[0].Seen=0;
        pc->SetControlRotation(FRotator(0,180,0));
    }
    if(frame==415 && !Hunts[0].Visible)flags|=2;
    if(frame==420)
    {
        Prints.Add({pos,Time,true,9.,0,East});
        Deer.Health=Blood=.9;
    }
    if(frame==422 && Hunts[0].Clue>Hunts[0].Seen)flags|=4;
    if(frame==430){pc->SetControlRotation((ChestPosition()-pos).Rotation());}
    if(frame>430 && frame<470 && Hunts[0].Visible)flags|=8;
    if(frame==470){Hunts[0].Start=0;Time+=34;pc->SetControlRotation((pos-Prey).Rotation());}
    if(frame==485)
    {
        if(Hunts[0].Lost)flags|=16;
        ResetHunt();
        if(!Hunts[0].Done && Prints.IsEmpty() && !Shots && !Hits && !Claimed && Blood==1)flags|=32;
        Den=Pig=pos+East*900;Yaw=180;Notice.Empty();pc->SetControlRotation(FRotator::ZeroRotator);
    }
    if(frame==519){key(EKeys::D,true);key(EKeys::LeftShift,true);}
    if(frame==590)key(EKeys::D,false);
    if(frame==605)
    {
        if(!Notice.Contains(TEXT("Gerammt")) && Passes>0 && pos.Y>400)flags|=64;
        UE_LOG(LogTemp,Display,TEXT("HUNT RESULT flags=%d dodge=%.1f notice=%s"),flags,pos.Y,*Notice);
        FPlatformMisc::RequestExit(false);
    }
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonFauna")))
{
    static double peak=0,altitude=0;
    static V last=Prey;
    if(frame==1)ResetHunt(true);
    if(frame>2 && frame<430 && dt>0)peak=FMath::Max(peak,V::Dist2D(last,Prey)/dt*.036);
    last=Prey;
    if(frame==430)
    {
        if(peak>74.9 && peak<75.01)flags|=1;
        ResetHunt();
        Den=Pig=pos+East*740+Right*310;
        Pig.Z=Height(Pig.X,Pig.Y);Den=Pig;Yaw=180;
        Bird.Alarm=3;Bird.Last=pos;
    }
    if(frame>=431 && frame<650)
    {
        altitude=FMath::Max(altitude,FlightPos.Z-Height(FlightPos.X,FlightPos.Y));
        if(Charge==ECharge::Warn)flags|=2;
        if(Charge==ECharge::Rush)flags|=4;
        if(Charge==ECharge::Rest)flags|=8;
        if(frame==457)shot(1301);
    }
    if(frame==650)
    {
        if(altitude>650)flags|=16;
        ResetHunt();
        Arrows.Add({ChestPosition(),East*4800});
    }
    if(frame==651)
    {
        if(Blood>.95 && Blood<1 && Deer.Bleed>0)flags|=32;
        Arrows.Add({Pig+Up*82,East*13300});
    }
    if(frame==652)
    {
        if(Hog.Fatigue>0)flags|=64;
        Arrows.Add({FlightPos+Kite->GetRightVector()*65+Up*12,East*13000});
    }
    static TWeakObjectPtr<UBoxComponent> flightWalls[2];
    if(frame==656)
    {
        if(Bird.Limp>0)flags|=128;
        ResetHunt();
        FlightBlocks=0;
        FlightPos=pos+Up*430;
        Bird.Alarm=3;Bird.Last=FlightPos-East*800;
        for(int i=0;i<2;++i)
        {
            auto* obstacle=NewObject<UBoxComponent>(this);
            flightWalls[i]=obstacle;
            obstacle->SetBoxExtent(i?V(260,300,18):V(45,55,480));
            obstacle->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            obstacle->SetCollisionResponseToAllChannels(ECR_Ignore);
            obstacle->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
            obstacle->RegisterComponent();
            obstacle->SetWorldLocation(FlightPos+(i?Up*225:East*215));
        }
    }
    if(frame==730)
    {
        for(auto& barrier:flightWalls)if(barrier.IsValid())barrier->DestroyComponent();
        if(FlightBlocks>0 && V::Distance(FlightPos,pos+Up*430)>500)flags|=256;
        UE_LOG(LogTemp,Display,TEXT("FLIGHT blocked=%d moved=%.1f"),FlightBlocks,V::Distance(FlightPos,pos+Up*430));
        ResetHunt();
        Arrows.Add({ChestPosition(),East*13400});
    }
    static double boostPeak=0;
    if(frame>740 && frame<1925)
    {
        boostPeak=FMath::Max(boostPeak,RunSpeed*.036);
        if(frame==1924 && Deer.Boost>0 && Stamina>.99 && boostPeak>84.9)flags|=512;
    }
    if(frame==2090)
    {
        if(Deer.Boost==0 && Stamina<.75 && RunSpeed<2000)flags|=1024;
        UE_LOG(LogTemp,Display,TEXT("BOOST peak=%.2f remaining=%.2f stamina=%.2f blood=%.3f"),boostPeak,Deer.Boost,Stamina,Blood);
        ResetHunt();
        Den=Pig=pos+East*1100;Yaw=180;
    }
    if(frame>=2091 && frame<2110 && Charge==ECharge::Flank)flags|=2048;
    if(frame==2110){Pig=Den=pos+East*375;Charge=ECharge::Guard;}
    if(frame==2111 && Charge==ECharge::Hook)flags|=4096;
    if(frame>=2112 && frame<=2114)
    {
        UE_LOG(LogTemp,Display,TEXT("HOG hp=%.3f charge=%d range=%.1f"),Hog.Health,int(Charge),V::Distance(pos,Pig));
        if(frame==2114 && Hog.Health>.2 && Hog.Health<.4)flags|=8192;
        Arrows.Add({Boar->GetComponentTransform().TransformPosition(V(116,0,77)),East*13400});
    }
    if(frame==2116)
    {
        if(Hog.Health<=0)flags|=16384;
        ResetHunt();
        Arrows.Add({Stag->GetComponentTransform().TransformPosition(Deer.Feet[2]+Up*4),Up*13200});
    }
    if(frame==2117)
    {
        if(Deer.Sore==2 && Deer.Bleed>.02)flags|=32768;
        ResetHunt();
    }
    if(frame>=2118 && frame<2125)
        Arrows.Add({Boar->GetComponentTransform().TransformPosition(V(42,0,85)),East*13400});
    if(frame==2126)
    {
        FWildState probe{1100,550,18,2000};
        const V eye=pos+East*700;
        probe.Sense(GetWorld(),runner,eye,dt,false,0,-.78);
        const bool blind=probe.Alarm==0;
        probe.Sense(GetWorld(),runner,eye,dt,false,180,-.78);
        if(blind && probe.Alarm>0)flags|=131072;
        if(Hog.Health>.18 && Hog.Health<.32)flags|=65536;
        UE_LOG(LogTemp,Display,TEXT("ARMOUR seven=%.3f"),Hog.Health);
        UE_LOG(LogTemp,Display,TEXT("FAUNA peak=%.4f height=%.0f flags=%d"),peak,altitude,flags);
        FPlatformMisc::RequestExit(false);
    }
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonArrow")))
{
    const int phase=(frame-1)/100, tick=(frame-1)%100;
    if(tick==0)
    {
        runner->Focus=1.;
        runner->SetActorLocation(V(-10200,0,Height(-10200,0)+100));
        runner->GetCharacterMovement()->StopMovementImmediately();
        key(EKeys::RightMouseButton,phase>=3);
        key(EKeys::W,phase%3!=0);key(EKeys::LeftShift,phase%3!=0);
        ResetHunt();
    }
    if(tick==25 && phase%3==2)key(EKeys::SpaceBar,true);
    if(tick==34)
    {
        Shoot(runner,1.);
        const V v=runner->GetVelocity();
        const bool valid=phase%3==0?v.Size2D()<1:phase%3==1?v.Size2D()>50:v.Z>0;
        if(valid && Arrows.Num()==1 && (Arrows[0].Velocity-v*.28).Size()>13200 &&
            (UGameplayStatics::GetGlobalTimeDilation(this)<.5)==(phase>=3))flags|=1<<phase;
        UE_LOG(LogTemp,Display,TEXT("ARROW phase=%d v=%s flags=%d"),phase,*v.ToString(),flags);
        key(EKeys::SpaceBar,false);
    }
    if(tick==55){key(EKeys::W,false);key(EKeys::LeftShift,false);}
    if(frame==570)
    {
        ResetHunt();
        auto* barrier=NewObject<UBoxComponent>(this);
        barrier->SetBoxExtent(V(5,300,300));
        barrier->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        barrier->SetCollisionResponseToAllChannels(ECR_Ignore);
        barrier->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
        barrier->RegisterComponent();
        barrier->SetWorldLocation(pos+East*55);
        runner->ArrowTip=runner->GetActorTransform().InverseTransformPosition(pos+East*110+Up*62);
        Shoot(runner,1.);
        if(Arrows.Num()==1 && Arrows[0].Point.X<pos.X+10)flags|=64;
        Arrows.Add({pos+Up*40,(ChestPosition()-pos-Up*40).GetSafeNormal()*13400});
    }
    if(frame==599 && Arrows.Num()==2 && Arrows[1].Fixed && !Arrows[1].Attached && !Hits)flags|=128;
    if(frame==600)
    {
        UE_LOG(LogTemp,Display,TEXT("ARROW RESULT flags=%d"),flags);
        FPlatformMisc::RequestExit(false);
    }
    return;
}
if(Training && FParse::Param(FCommandLine::Get(),TEXT("MoonTour")))
{
#include "MoonTour.inl"
    return;
}
if(Training && FParse::Param(FCommandLine::Get(),TEXT("MoonClimb")))
{
#include "MoonClimb.inl"
    return;
}
if(Training && FParse::Param(FCommandLine::Get(),TEXT("MoonPark")))
{
#include "MoonPark.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonControl")))
{
#include "MoonControl.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonFlow")))
{
#include "MoonFlow.inl"
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonTurn")))
{
    const int tick=frame%90;
    if(tick==20)
    {
        runner->SetActorLocation(V(-10300,0,110));
        runner->GetCharacterMovement()->Velocity=V(1900,0,0);
        key(EKeys::D,true);
    }
    if(tick==29)
    {
        UE_LOG(LogTemp,Display,TEXT("TURN mode=%d yaw=%.1f speed=%.0f"),move->MomentumMode,move->Velocity.Rotation().Yaw,move->Velocity.Size2D());
        key(EKeys::D,false);
    }
    if(tick==75)key(EKeys::M,true);
    if(tick==77)key(EKeys::M,false);
    if(frame==260)FPlatformMisc::RequestExit(false);
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("MoonWild")))
{
    if(frame==1)ResetHunt(true);
    if(Prey.Y>6500.)flags|=1;
    if(Prey.X>9500.)flags|=2;
    if(Prey.Y< -6500.)flags|=4;
    if((flags&4) && Prey.X< -9500.)flags|=8;
    if(frame%60==0)UE_LOG(LogTemp,Display,TEXT("WILD %d wp=%d %.0f %.0f speed=%.0f flags=%d"),frame,Waypoint,Prey.X,Prey.Y,RunSpeed,flags);
    if(frame>=2400)FPlatformMisc::RequestExit(false);
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("AshPortrait")))
{
    if(frame==92 || frame==168)shot(6000+frame);
    if(frame>176)FPlatformMisc::RequestExit(false);
    return;
}
if(FParse::Param(FCommandLine::Get(),TEXT("AshBrake")))
{
    if(frame==1)runner->SetActorLocation(V(-10900,0,115));
    if(frame==17){key(EKeys::W,true);key(EKeys::LeftShift,true);}
    if(frame==84)key(EKeys::LeftShift,false);
    if(frame==97)key(EKeys::C,true);
    if(frame==101)key(EKeys::C,false);
    if(frame==154)key(EKeys::W,false);
    if(frame==164)shot(6164);
    if(frame%6==0)UE_LOG(LogTemp,Display,TEXT("COAST %d %.1f %.2f"),frame,move->Velocity.Size2D(),runner->Skid);
    if(frame>204)FPlatformMisc::RequestExit(false);
    return;
}
if(frame==1)FParse::Value(FCommandLine::Get(),TEXT("MoonReel="),capture);
if(!capture.IsEmpty() && !FParse::Param(FCommandLine::Get(),TEXT("NullRHI")) && frame>=37)
    FScreenshotRequest::RequestScreenshot(capture/FString::Printf(TEXT("run_%04d.png"),frame),true,false);
const bool hunt=FParse::Param(FCommandLine::Get(),TEXT("MoonBow"));
const bool ground=FParse::Param(FCommandLine::Get(),TEXT("MoonGround"));
if(frame==55) shot(55);
const bool wall=FParse::Param(FCommandLine::Get(),TEXT("MoonWall"));
const bool menuTest=FParse::Param(FCommandLine::Get(),TEXT("MoonMenu"));
const bool artTest=FParse::Param(FCommandLine::Get(),TEXT("MoonArt"));
const bool lanes=FParse::Param(FCommandLine::Get(),TEXT("MoonLanes"));
if(lanes)
{
    if(frame==48)
    {
        int count=0,miss=0,wrong=0;
        for(int i=-18;i<18;i++) for(int j=-18;j<18;j++)
        {
            V p(i*547.+12,j*546.-8,0);
            p.Z=Height(p.X,p.Y);
            FHitResult groundHit;
            bool found=GetWorld()->LineTraceSingleByChannel(groundHit,p+Up*90,p-Up*85,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(FloorCheck),false,runner));
            if(!found)miss++;
            if(found && FMath::Abs(groundHit.ImpactPoint.Z-p.Z)>11)wrong++;
            count++;
        }
        UE_LOG(LogTemp,Display,TEXT("PROBE samples=%d misses=%d deviations=%d"),count,miss,wrong);
    }
    if(frame==67 || frame==369 || frame==659)
    {
        const double lane=frame==67?-2270.:frame==369?2540.:2670.;
        const double start=frame==67?-9160.:frame==369?-7200.:660.;
        for(double offset:{0.,200.,500.,800.})
        {
            FHitResult contact;
            V p(start+offset,lane,0.);
            GetWorld()->LineTraceSingleByChannel(contact,p+Up*1890,p-Up*120,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(FloorCheck),false,runner));
            UE_LOG(LogTemp,Display,TEXT("PROBE x=%.0f y=%.0f height=%.0f found=%d z=%.0f on %s"),p.X,p.Y,Height(p.X,p.Y),int(contact.bBlockingHit),contact.ImpactPoint.Z,*GetNameSafe(contact.GetComponent()));
        }
        auto* body=CastChecked<UGroveMovement>(runner->GetCharacterMovement());
        body->ResetGrip();body->SetMovementMode(MOVE_Falling);
        body->Velocity=V::ZeroVector;
        runner->SetActorLocation(V(start,lane,Height(start,lane)+164),false,nullptr,ETeleportType::TeleportPhysics);
        pc->SetControlRotation(FRotator(-10,0,0));
        key(EKeys::W,true);key(EKeys::LeftShift,true);key(EKeys::E,true);
    }
    static bool go=false;
    if(move->Swinging())
    {
        flags|=1<<move->ActiveVine();
        if(move->Angle()>.37 && !go){key(EKeys::SpaceBar,true);go=true;}
    }
    else if(go){key(EKeys::SpaceBar,false);go=false;}
    if(frame==186 || frame==449 || frame==732)shot(frame);
}
else if(menuTest)
{
    if(frame==67)
    {
        key(EKeys::Escape,true);
        FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateWeakLambda(this,[this,shot,step=0](float) mutable
        {
            if(++step==25)
            {
                if(MenuOpen() && UGameplayStatics::IsGamePaused(this) && GetWorld()->GetFirstPlayerController()->bShowMouseCursor)flags|=1;
                bool sliders=true;
                for(int index=0;index<4;++index)
                {
                    const float old=Volume[index];
                    SetVolume(index,.12f);
                    sliders &= FMath::IsNearlyEqual(Volume[index],.12f);
                    SetVolume(index,old);
                }
                if(sliders)flags|=2;
                UE_LOG(LogTemp,Display,TEXT("AUDIO TEST sliders=%d assets=%d loop=%d"),int(sliders),
                    int(Ambience && Foot && Tension && Twang && Wind),int(ForestLoop && ForestLoop->IsPlaying()));
                shot(990);
            }
            if(step==42)
                FSlateApplication::Get().ProcessKeyDownEvent(FKeyEvent(EKeys::Escape,FModifierKeysState(),0,false,0,0));
            if(step==58)
            {
                if(!MenuOpen() && !UGameplayStatics::IsGamePaused(this))
                {
                    float saved[4];
                    for(int i=0;i<4;i++){saved[i]=Volume[i];Volume[i]=-1.f;}
                    LoadVolume();
                    bool loaded=true;
                    for(int i=0;i<4;i++)
                    {
                        loaded &= FMath::IsNearlyEqual(Volume[i],saved[i]);
                        SetVolume(i,saved[i]);
                    }
                    if(loaded && !GetWorld()->GetFirstPlayerController()->bShowMouseCursor) flags|=4;
                }
                else Resume();
                return false;
            }
            return true;
        }));
    }
    if(frame==69)key(EKeys::Escape,false);
}
else if(artTest)
{
    if(frame==64)pc->SetControlRotation(FRotator(-7,151,0));
    if(frame==90)shot(910);
    if(frame==105)pc->SetControlRotation(FRotator(-10,0,0));
    if(frame==125){key(EKeys::W,true);key(EKeys::LeftShift,true);}
    if(frame==184)key(EKeys::C,true);
    if(frame==188)key(EKeys::C,false);
    if(frame==192)shot(911);
    if(frame==207)key(EKeys::SpaceBar,true);
    if(frame==209)key(EKeys::SpaceBar,false);
    if(frame==225)shot(912);
    if(frame==261){key(EKeys::W,false);key(EKeys::LeftShift,false);}
    // Probe each jump target at the centre, then stand and jump between the
    // first two pads. Separate this test from the natural approach route.
    const V trunk(-9030,-725,Height(-9030,-725));
    auto pad=[&](int i){return trunk+Dir(2.52+1.24*i)*239.+Up*(107+111*i);};
    if(frame==289)
    {
        for(int i=0;i<8;i++)
        {
            FHitResult land;
            V p=pad(i);
            if(GetWorld()->LineTraceSingleByChannel(land,p+Up*35,p-Up*23,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(PlatformTest),false,runner)) && land.ImpactNormal.Z>.9 && FMath::Abs(land.ImpactPoint.Z-p.Z)<5)
                flags|=1<<i;
        }
        runner->SetActorLocation(pad(0)+Up*116,false,nullptr,ETeleportType::TeleportPhysics);
        runner->GetCharacterMovement()->Velocity=V::ZeroVector;
        pc->SetControlRotation(FRotator(-11,(pad(1)-pad(0)).Rotation().Yaw,0));
    }
    if(frame==320)shot(913);
    if(frame==326)key(EKeys::W,true);
    if(frame==333 || frame==335) key(EKeys::SpaceBar,frame==333);
    if(frame==363)key(EKeys::W,false);
    if(frame==391)
    {
        shot(914);
        if(move->IsMovingOnGround() && FMath::Abs(pos.Z-pad(1).Z-110)<4.) flags|=256;
    }
    if(frame==410)
    {
        runner->SetActorLocation(V(-8570,-2270,Height(-8570,-2270)+158),false,nullptr,ETeleportType::TeleportPhysics);
        pc->SetControlRotation(FRotator(-10,0,0));key(EKeys::W,true);key(EKeys::LeftShift,true);key(EKeys::E,true);
    }
    if(frame==450)shot(915);
    if(frame==506 && move->Swinging() && move->ActiveVine()==5) flags|=512;
    if(frame==518)shot(916);
}
else if(wall)
{
    if(frame==65) runner->SetActorLocation(V(-5600,0,110),false,nullptr,ETeleportType::TeleportPhysics);
    if(frame==70 || frame==72)key(EKeys::E,frame==70);
    if(frame==75 || frame==110)key(EKeys::Q,frame==75);
    if(frame==107 && move->Swinging() && pos.Z>388.)flags|=1;
    if(frame==109)shot(109);
    if(frame==113 || frame==115)key(EKeys::SpaceBar,frame==113);
    if(frame>=82 && frame<138 && move->IsFalling() && x>-5270. && pos.Z>235.)flags|=2;
    if(frame==150)
    {
        runner->SetActorLocation(V(1950,214,110),false,nullptr,ETeleportType::TeleportPhysics);
        runner->GetCharacterMovement()->Velocity=V(1100,0,0);
        key(EKeys::W,true);
        key(EKeys::LeftShift,true);
    }
    if(frame==155 || frame==164)key(EKeys::SpaceBar,true);
    if(frame==157 || frame==166)key(EKeys::SpaceBar,false);
    if(frame>164 && frame<185 && move->Velocity.Y<-420 && move->Velocity.X>810 && pos.Z>253) flags|=4;
    if(frame==180)shot(180);
    if(frame==233)
    {
        runner->SetActorLocation(V(1770,447,110),false,nullptr,ETeleportType::TeleportPhysics);
        runner->GetCharacterMovement()->Velocity=V(950,0,0);
    }
    if(frame==234 || frame==244)key(EKeys::SpaceBar,true);
    if(frame==236 || frame==246)key(EKeys::SpaceBar,false);
    if(frame>=245 && frame<268 && (move->Velocity.X<-10. || pos.Z>279.)) flags|=16;
    if(frame==254 && x>1795 && x<1850 && pos.Z>173.) flags|=8;
    if(frame==282)
    {
        key(EKeys::W,false);
        key(EKeys::LeftShift,false);
        key(EKeys::F,true);
    }
    if(frame==300 && x<-10100 && Prey.X>-7200) flags|=32;
}
else if(!hunt)
{
    if(frame==65)
    {
        key(EKeys::W,true);
        key(EKeys::LeftShift,true);
        if(!ground)key(EKeys::E,true);
    }
    if(at(-8540))key(EKeys::SpaceBar,true);
    if(at(-8310))key(EKeys::SpaceBar,false);
    if(at(-3440))key(EKeys::C,true);
    if(at(-3280))key(EKeys::C,false);
    if(!capture.IsEmpty())
    {
        if(at(-2440))key(EKeys::SpaceBar,true);
        if(at(-2120))key(EKeys::SpaceBar,false);
    }
    static double slideEntry=0.;
    if(runner->IsCrouched() && slideEntry<=0.)slideEntry=move->Velocity.Size2D();
    if(slideEntry>0. && !runner->IsCrouched())
    {
        UE_LOG(LogTemp,Display,TEXT("GLIDE speed-in=%.2f speed-out=%.2f"),slideEntry,move->Velocity.Size2D());
        slideEntry=0.;
    }
    static bool launching=false;
    if(move->Swinging())
    {
        flags|=1<<move->ActiveVine();
        if(move->Angle()>.37 && !launching) {key(EKeys::SpaceBar,true); launching=true;}
    }
    else if(launching){key(EKeys::SpaceBar,false);launching=false;}
    if(runner->IsCrouched() && FMath::Abs(x+2890.)<80.) flags|=32;
    if(move->IsMovingOnGround() && pos.Z>300.) flags|=64;
    for(int n:{-9430,-8160,-6700,-5790,-5420,-4620,-2870,-1830,35,3460,5730,8300})
        if(at(n)) shot(n);
}
else
{
    if(frame==67) key(EKeys::RightMouseButton,true);
    if(frame==81) key(EKeys::LeftMouseButton,true);
    if(frame>70 && frame<155)
    {
        V eye; FRotator look; pc->GetPlayerViewPoint(eye,look);
        pc->SetControlRotation((Stag->GetComponentTransform().TransformPosition(HeadCentre)-eye).Rotation());
    }
    if(frame==135 || frame==78 || frame==95 || frame==154) shot(frame);
    if(frame==151)key(EKeys::LeftMouseButton,false);
    if(frame==185)key(EKeys::RightMouseButton,false);
    if(frame==215)shot(215);
    if(frame==245)
    {
        pc->SetControlRotation(FRotator(-10,0,0));
        key(EKeys::W,true);
        key(EKeys::LeftShift,true);
    }
    if(at(-8540))key(EKeys::SpaceBar,true);
    if(at(-8310))key(EKeys::SpaceBar,false);
    if(Blood<=0. && Prey.X-x<840. && !(flags&1))
    {
        key(EKeys::W,false);
        key(EKeys::LeftShift,false);
        flags|=1;
    }
    if((flags&1) && !Claimed)
    {
        pc->SetControlRotation(FRotator(-16,(Prey-pos).Rotation().Yaw,0));
        if(V::Dist2D(pos,Prey)>238.) key(EKeys::W,true);
        else { key(EKeys::W,false); key(EKeys::E,true); }
    }
    if(Claimed && !(flags&2)) {shot(525); flags|=2;}
    if(frame==525 && !Claimed) shot(526);
}
lastX=x;
if(frame%15==0)UE_LOG(LogTemp,Display,TEXT("CHECK %d x=%.0f y=%.0f z=%.0f speed=%.0f vine=%d flags=%d stag=%.0f %.0f blood=%.2f"),frame,x,pos.Y,pos.Z,move->Velocity.Size2D(),move->ActiveVine(),flags,Prey.X,Prey.Y,Blood);
if((lanes && frame==937) || (menuTest && frame==96) || (artTest && frame==539) || (wall && frame==315) || (hunt && (frame==1040 || (frame>=540 && Claimed))) || (!hunt && (x>9400. || frame>=2450)))
{
    UE_LOG(LogTemp,Display,TEXT("MOON RESULT frame=%d x=%.0f flags=%d shots=%d hits=%d claimed=%d"),frame,x,flags,Shots,Hits,int(Claimed));
    FPlatformMisc::RequestExit(false);
}
