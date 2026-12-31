// The whole journey: title, opening, all lessons along the first path with keys only, saving, going on, three recoveries, ending, title.
// Needs -Reise. The animals are laid down beside the hunter here, the hunts themselves have their own replays.
#include "Waldroute.inl"
#include "Wuestenroute.inl"
#include "Bergroute.inl"
static const TConstArrayView<FMark> path=GetWorld()->GetMapName().EndsWith(TEXT("Violettgrat"))?TConstArrayView<FMark>(BergReise):GetWorld()->GetMapName().EndsWith(TEXT("Wueste"))?TConstArrayView<FMark>(WuesteM):TConstArrayView<FMark>(WegM);
enum EStage{Menu0,Open0,Path,Bow,Repeat,Saved,Again,Take,End0,Over};
static int stage=Menu0,since=0,mark=0,pulse=0,grips=0,stuck=0,taken=0,jams=0,slideSeen=-1;
static bool gripping=false,menuSeen=false;
static V stood{},lastAt=pos;
static const int hz=FMath::RoundToInt(1./dt); // fixed, aiming slows the game down
const bool blind=FParse::Param(FCommandLine::Get(),TEXT("NullRHI"));
static const bool filming=FParse::Param(FCommandLine::Get(),TEXT("MoonFilm"));
if(filming){Klang->Taping=true;if(frame==hz)Klang->Clock=0;}
if(filming && frame>hz){capture=TEXT("Reise");FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Reise%05d.png"),frame),true,false);}
auto go=[&](int next){UE_LOG(LogTemp,Display,TEXT("REISE stage %d->%d t=%.1f flags=%d lehre=%d pos=%.0f %.0f %.0f"),stage,next,Time,flags,Reise->LessonIndex(),pos.X,pos.Y,pos.Z);stage=next;since=frame;};
auto slate=[](FKey button){auto& app=FSlateApplication::Get();const FKeyEvent e(button,FModifierKeysState(),0,false,0,0);app.ProcessKeyDownEvent(e);app.ProcessKeyUpEvent(e);};
const int held=frame-since;
if(!Reise){UE_LOG(LogTemp,Display,TEXT("REISE RESULT flags=0 keine Reise"));FPlatformMisc::RequestExit(false);return;}
auto tap=[&](FKey button){key(button,true);pulse=3;};
if(pulse && !--pulse)for(const FKey& b:{EKeys::SpaceBar,EKeys::Q,EKeys::R,EKeys::E})if(!(b==EKeys::E && gripping))key(b,false);
if(stage==Menu0)
{
    if(MenuOpen())menuSeen=true;
    if(!blind && !filming)
    {
        // Every page once, for the pictures.
        for(int i=0;i<6;++i)
        {
            const int pages[]={0,2,3,4,5,6};
            if(held==hz*(2+i))MenuPage(pages[i]);
            if(held==hz*(2+i)+hz/2)shot(3000+i);
        }
        if(held==hz*8)MenuPage(0);
    }
    if(held==hz*9)
    {
        if((menuSeen || blind) && Holding() && !Reise->CanContinue())flags|=1;
        static int from=0;FParse::Value(FCommandLine::Get(),TEXT("Schritt="),from);
        if(from){CloseMenu();Reise->Save->Lesson=from;Reise->Continue();flags|=7;mark=path.Num();go(Path);return;}
        if(MenuOpen())slate(EKeys::Enter);
        else Reise->NewGame();
    }
    // Beginning leads to the choice of the hunter first, the present one is marked there.
    if(held==hz*9+hz/2 && MenuNow()==7)shot(3009);
    if(held==hz*10 && MenuNow()==7)slate(EKeys::Enter);
    if(held>hz*9 && Reise->Part==UGroveReise::EPart::Opening && !MenuOpen())go(Open0);
}
else if(stage==Open0)
{
    if(held==hz/2 && V::Dist(pos,SpawnPoint)<60.)flags|=2;
    if(Reise->Slide!=slideSeen && Reise->PartTime>2.6){slideSeen=Reise->Slide;shot(3010+slideSeen);}
    // The first pictures by key, the rest runs by itself.
    if(!filming && Reise->Slide==3 && Reise->PartTime>4.)tap(EKeys::SpaceBar);
    if(Reise->Teaching()){flags|=4;go(Path);}
}
else if(stage==Path)
{
    const TConstArrayView<FMark> way=path;
    if(Reise->LessonIndex()==0)
    {
        FRotator now=pc->GetControlRotation();
        now.Yaw+=(held<hz*3/2?0.:held<hz*5/2?44.:held<hz*7/2?-44.:0.)*dt;pc->SetControlRotation(now);
        if(held==hz)shot(3020);
    }
    else if(mark<way.Num())
    {
        static bool begun=false;static int wait=0;
        if(!begun && ++wait>hz){begun=true;key(EKeys::W,true);key(EKeys::LeftShift,true);mark=1;}
        if(begun)
        {
            const bool swing=move->Swinging(),climb=move->OnWall();
            static int lesson=-1;if(Reise->LessonIndex()!=lesson){lesson=Reise->LessonIndex();shot(3020+lesson);}
            while(mark<way.Num())
            {
                const V goal(way[mark].x,way[mark].y,way[mark].z),from(way[mark-1].x,way[mark-1].y,0);
                const V dir=(goal-from).GetSafeNormal2D();
                const bool top=mark+1==way.Num() || FMath::Abs(way[mark].z-way[mark-1].z)>300;
                if(top?V::Dist2D(goal,pos)>170. || climb:(pos-goal).Dot(dir)<0.)break;
                const int act=way[mark].act;
                if(act==1)tap(EKeys::SpaceBar);
                if(act==2){key(EKeys::E,true);gripping=true;}
                if(act==3)key(EKeys::C,true);
                if(act==4)key(EKeys::C,false);
                if(act==5)tap(EKeys::Q);
                ++mark;stuck=0;
            }
            // Stands still although the keys say run: name what is in the way, then do what a player would do under a low gate: duck.
            static int duck=0;if(duck && !--duck)key(EKeys::C,false);
            stuck=move->Velocity.Size()<5. && !swing && !climb?stuck+1:0;
            if(stuck==hz)
            {
                FHitResult wall;const V ahead=FRotator(0,pc->GetControlRotation().Yaw,0).Vector()*60.;
                float wide=0,tall=0;runner->GetSimpleCollisionCylinder(wide,tall);
                const bool hit=GetWorld()->SweepSingleByChannel(wall,pos+Up*2.,pos+Up*2.+ahead,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(wide,tall),FCollisionQueryParams(NAME_None,false,runner));
                UE_LOG(LogTemp,Display,TEXT("REISE HAENGT %d mark=%d pos=%s geduckt=%d mode=%d w=%d hit=%d start=%d %s n=%s bei=%s"),++jams,mark,*pos.ToCompactString(),int(runner->IsCrouched()),int(move->MovementMode),int(pc->IsInputKeyDown(EKeys::W)),int(hit),int(wall.bStartPenetrating),*GetNameSafe(wall.GetActor()),*wall.ImpactNormal.ToCompactString(),*wall.ImpactPoint.ToCompactString());
                key(EKeys::C,true);duck=hz*3/2;stuck=0;
            }
            if(swing){++grips;if(move->Angle()>.37 && move->Velocity.Z>0.)tap(EKeys::SpaceBar);}
            if(gripping && grips && move->IsMovingOnGround()){gripping=false;key(EKeys::E,false);}
            if(mark<way.Num())
            {
                FRotator now=pc->GetControlRotation();
                now.Yaw=FMath::FixedTurn(now.Yaw,(V(way[mark].x,way[mark].y,0)-pos).Rotation().Yaw,420.*dt);now.Pitch=-9;
                if(!swing)pc->SetControlRotation(now);
            }
        }
    }
    if(mark>=way.Num()){key(EKeys::W,false);key(EKeys::LeftShift,false);}
    if(Reise->LessonIndex()==Reise->LessonCount()-1 && move->IsMovingOnGround() && mark>=way.Num())go(Repeat);
}
else if(stage==Repeat)
{
    if(held==hz)tap(EKeys::R);
    if(held==hz*2){if(Reise->LessonIndex()==Reise->LessonCount()-1 && V::Dist2D(pos,Biom::Of(GetWorld()).Lektion[Reise->LessonCount()-1].Stand)<60.)flags|=1024;go(Bow);}
}
else if(stage==Bow)
{
    const V aim=Biom::Of(GetWorld()).Bluete+Up*115.;V eye;FRotator view;pc->GetPlayerViewPoint(eye,view);
    if(held>hz/2){const FRotator want=(aim-eye).Rotation();FRotator now=pc->GetControlRotation();now.Yaw=FMath::FixedTurn(now.Yaw,want.Yaw,120*FApp::GetDeltaTime());now.Pitch=FMath::FixedTurn(now.Pitch,want.Pitch,120*FApp::GetDeltaTime());pc->SetControlRotation(now);}
    if(held==hz*2)key(EKeys::RightMouseButton,true);
    if(held==hz*2+hz/4)key(EKeys::LeftMouseButton,true);
    if(held>hz*3 && runner->BowDraw>.98){shot(3028);key(EKeys::LeftMouseButton,false);}
    if(held==hz*5)
    {
        FHitResult block;const bool hit=GetWorld()->LineTraceSingleByChannel(block,eye,aim,ECC_Visibility,FCollisionQueryParams(NAME_None,false,runner));
        UE_LOG(LogTemp,Display,TEXT("REISE SCHUSS shots=%d arrows=%d point=%s sicht=%d %s bei %s draw=%.2f"),Shots,Arrows.Num(),Arrows.Num()?*Arrows[0].Point.ToCompactString():TEXT("-"),int(!hit),*GetNameSafe(block.GetActor()),*block.ImpactPoint.ToCompactString(),runner->BowDraw);
    }
    if(Reise->Hunting()){key(EKeys::RightMouseButton,false);flags|=8;if(Reise->Save->Taught && !Hits && Quarry==0 && Blood>=1. && V::Dist2D(Prey,Escape[0])<400.)flags|=16;go(Saved);}
}
else if(stage==Saved)
{
    if(held==hz*2)shot(3030);
    if(filming && held==hz*5){FFileHelper::SaveStringArrayToFile(Klang->Tape,*(FPaths::ProjectSavedDir()/TEXT("Klang/Tonspur.txt")));UE_LOG(LogTemp,Display,TEXT("REISE FILM fertig"));FPlatformMisc::RequestExit(false);return;}
    if(held==hz*3){key(EKeys::W,true);key(EKeys::LeftShift,true);}
    if(held==hz*4){key(EKeys::W,false);key(EKeys::LeftShift,false);}
    if(held==hz*5)
    {
        stood=pos;runner->Appearance=2;
        if(!blind)
        {
            // Pause by key, picture, then back to the title by the same way as the button.
            key(EKeys::Escape,true);
            FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateWeakLambda(this,[this,shot,step=0](float) mutable
            {
                ++step;
                if(step==30)shot(3031);
                if(step==45){Resume();Reise->ToTitle();return false;}
                return true;
            }));
        }
        else Reise->ToTitle();
    }
    if(held==hz*5+2)key(EKeys::Escape,false);
    if(held>hz*6 && Reise->Part==UGroveReise::EPart::Title)
    {
        const auto* file=Cast<UGroveSpielstand>(UGameplayStatics::LoadGameFromSlot(Reise->SlotOf(Hero),0));
        if(file && file->Taught && V::Dist(file->Place,stood)<40. && file->Appearance==2 && file->Shots==0)flags|=32;
        // Start again from the file alone.
        Reise->Begin(this);runner->Appearance=0;
        go(Again);
    }
}
else if(stage==Again)
{
    if(held==hz && MenuOpen())shot(3032);
    if(held==hz*2){if(MenuOpen())slate(EKeys::Enter);if(!Reise->Hunting()){CloseMenu();Reise->Continue();}}
    if(held==hz*4){if(Reise->Hunting() && V::Dist(pos,stood)<60. && runner->Appearance==2 && !MenuOpen())flags|=64;go(Take);}
}
else if(stage==Take)
{
    const V beside=pos+FRotator(0,runner->GetActorRotation().Yaw,0).Vector()*150.;
    // R during a hunt: back to the start with the same animal chosen and nothing lost.
    if(taken==1 && held==5)tap(EKeys::R);
    if(taken==1 && held==hz/2-2 && Quarry==1 && V::Dist2D(pos,SpawnPoint)<60. && Reise->Save->Taken[0]==1)flags|=2048;
    if(held==hz/2)
    {
        if(Quarry!=taken)UE_LOG(LogTemp,Display,TEXT("REISE falsches Tier %d statt %d"),Quarry,taken);
        Hunts[taken].Start=Time;
        if(taken==0){Prey=beside;Prey.Z=GroundZ(beside);Blood=Deer.Health=0;}
        if(taken==1){Pig=beside;Pig.Z=GroundZ(beside);Hog.Health=0;}
        if(taken==2){FlightPos=beside;Bird.Health=0;}
    }
    if(held==hz*2)tap(EKeys::E);
    if(held==hz*3)shot(3040+taken);
    if(held==hz*4 && Reise->Save->Taken[taken]!=1)UE_LOG(LogTemp,Display,TEXT("REISE nicht gezaehlt %d"),taken);
    if(taken<2 && held>hz*4 && Quarry==taken+1){++taken;go(Take);}
    if(taken==2 && Reise->Part==UGroveReise::EPart::Ending){if(Reise->Done()==3 && Reise->Save->Ended)flags|=128;go(End0);}
}
else if(stage==End0)
{
    for(int s:{4,13,24})if(held==hz*s)shot(3050+s);
    if(held==hz*26)flags|=256;
    if(held==hz*27)tap(EKeys::SpaceBar);
    if(held>hz*28 && Reise->Part==UGroveReise::EPart::Title){flags|=512;go(Over);}
}
else if(held==hz*2)
{
    shot(3060);
    FString cues;for(const auto& h:Klang->Heard)cues+=FString::Printf(TEXT("%s=%d "),*h.Key.ToString(),h.Value);
    UE_LOG(LogTemp,Display,TEXT("REISE KLANG geladen=%d %s"),Klang->Loaded(),*cues);
}
else if(FParse::Param(FCommandLine::Get(),TEXT("Titelbilder")) && held<hz*54){if(held==hz*21 || held==hz*36 || held==hz*50)shot(3060+held/hz);}
else if(held>=hz*2+5)
{
    UE_LOG(LogTemp,Display,TEXT("REISE RESULT flags=%d hz=%d zeit=%.0f"),flags,hz,Reise->Save->Seconds);
    FPlatformMisc::RequestExit(false);
}
if(frame%(hz*5)==0 && GetWorld()->GetAudioDeviceRaw())UE_LOG(LogTemp,Display,TEXT("REISE TON %s"),*Klang->Report());
if(frame%(hz*5)==0)UE_LOG(LogTemp,Display,TEXT("REISE %d stage=%d lehre=%d mark=%d pos=%.0f %.0f %.0f v=%.0f"),frame/hz,stage,Reise->LessonIndex(),mark,pos.X,pos.Y,pos.Z,move->Velocity.Size2D());
if(frame>hz*230 || held>hz*(stage==Over?60:45)){UE_LOG(LogTemp,Display,TEXT("REISE RESULT flags=%d hz=%d TIMEOUT stage=%d"),flags,hz,stage);FPlatformMisc::RequestExit(false);}
