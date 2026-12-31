// One complete hunt on Velis from the level spawn. Controller input only: no teleport, no direct damage.
// Outside direct sight the replay only knows what the HUD shows, the last clue.
static const int hz=FMath::RoundToInt(1./dt);
enum EPlan{Look,Close,Draw,Lose,Follow_,Fetch,Finish};
static int plan=Look,since=0,tries=0,clues=0,lastStruck=0;
static double lastClue=-100,found=-1,firstHit=-1,fell=-1;
static bool forced=false;
if(FParse::Param(FCommandLine::Get(),TEXT("MoonFilm")))
{
    capture=TEXT("Jagd");
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Jagd%05d.png"),frame),true,false);
}
const auto& h=Hunts[0];
const double gap=V::Dist2D(pos,Prey);
auto go=[&](int next){UE_LOG(LogTemp,Display,TEXT("JAGD t=%.2f plan=%d->%d gap=%.0f blood=%.2f speed=%.0f visible=%d"),Time,plan,next,gap*.01,Blood,RunSpeed,int(h.Visible));plan=next;since=frame;};
auto run=[&](bool on){key(EKeys::W,on);key(EKeys::LeftShift,on);};
V eye;FRotator view;pc->GetPlayerViewPoint(eye,view);
auto face=[&](V target,double rate){
    const FRotator want=(target-eye).Rotation();FRotator now=pc->GetControlRotation();
    now.Yaw=FMath::FixedTurn(now.Yaw,want.Yaw,rate*FApp::GetDeltaTime());
    now.Pitch=FMath::FixedTurn(now.Pitch,want.Pitch,rate*FApp::GetDeltaTime());
    pc->SetControlRotation(now);
};
// In the forest a straight line ends at a trunk. Look for the nearest open direction like a player would.
static const bool woods=FParse::Param(FCommandLine::Get(),TEXT("Wald"));
static int jammed=0,freeing=0,jams=0;static double freeTurn=1.;
auto chase=[&](V target,double rate){
    if(!woods){face(target,rate);return;}
    // A player follows the drops and leaves lying ahead, not only the last marker.
    double best=1.e9;
    if(!h.Visible && !Fallen(0))for(const auto& t:Prints)
    {
        if(t.Species!=0 || t.Born<=h.Clue || Time-t.Born>t.Duration)continue;
        const double d=V::Dist(t.Point,pos);
        if(d>2600. || d>=best || GetWorld()->LineTraceTestByChannel(eye,t.Point+Up*25,ECC_Visibility,FCollisionQueryParams(NAME_None,false,runner)))continue;
        best=d;target=t.Point+t.Direction*120.;
    }
    // Held up at a root: jump and step aside, as a player would.
    jammed=move->Velocity.Size2D()<60. && pc->IsInputKeyDown(EKeys::W)?jammed+1:0;
    if(freeing>0){--freeing;if(freeing==hz/2)key(EKeys::SpaceBar,false);face(eye+(target-pos).GetSafeNormal2D().RotateAngleAxis(110.*freeTurn,Up)*1000.,720.);return;}
    if(jammed>hz/2){jammed=0;++jams;freeTurn*=-1.;freeing=hz*3/4;key(EKeys::SpaceBar,true);UE_LOG(LogTemp,Display,TEXT("JAGD JAM %d pos=%.0f %.0f %.0f"),jams,pos.X,pos.Y,pos.Z);}
    const V want=(target-pos).GetSafeNormal2D();
    const double reach=FMath::Clamp(V::Dist2D(target,pos)-90.,60.,620.);
    V way=want;
    for(double a:{0.,18.,-18.,36.,-36.,58.,-58.,85.,-85.,120.,-120.})
    {
        const V d=want.RotateAngleAxis(a,Up);
        if(!GetWorld()->SweepTestByChannel(pos+Up*15,pos+Up*35+d*reach,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(52.f),FCollisionQueryParams(NAME_None,false,runner))){way=d;break;}
    }
    face(eye+way*1000.+Up*FMath::Clamp((target.Z-eye.Z)*1000./FMath::Max(300.,V::Dist2D(target,eye)),-250.,250.),rate);
};
const int held=frame-since;
if(Alert>0)flags|=2;
if(h.Clue>h.Seen && h.Clue>lastClue+.01 && plan==Follow_){lastClue=h.Clue;++clues;flags|=16;}
if(h.Struck>lastStruck){lastStruck=h.Struck;if(firstHit<0)firstHit=Time;UE_LOG(LogTemp,Display,TEXT("JAGD HIT %d t=%.2f blood=%.2f bleed=%.3f %s"),lastStruck,Time,Blood,Deer.Bleed,*Notice);shot(1902);}
if(frame>5 && Fallen(0) && fell<0){fell=Time;flags|=32;run(false);key(EKeys::LeftMouseButton,false);key(EKeys::RightMouseButton,false);go(Fetch);}
if(plan==Look)
{
    // Turn slowly like a player searching the course.
    if(frame>hz/2){FRotator r=pc->GetControlRotation();r.Yaw+=62*dt;r.Pitch=-6;pc->SetControlRotation(r);}
    // The race track is long: after one look round follow the direction shown by the radar.
    if(GetWorld()->GetMapName().EndsWith(TEXT("Wueste")) && frame>hz*2){if(frame==hz*2+1)run(true);chase(Prey,240);}
    if(h.Visible && frame>hz){flags|=1;found=Time;shot(1900);go(Close);}
}
else if(plan==Close)
{
    if(held==1)run(true);
    chase(h.Visible?ChestPosition():h.Last,240);
    if(h.Visible && gap<2300 && held>hz/3){run(false);go(Draw);}
}
else if(plan==Draw)
{
    if(held==1){key(EKeys::RightMouseButton,true);key(EKeys::LeftMouseButton,true);++tries;}
    const V drift=FRotator(0,Heading,0).Vector()*RunSpeed;
    face(ChestPosition()+drift*(V::Distance(eye,ChestPosition())/13000.),900);
    if(held>3 && runner->BowDraw>.98 && held>hz/2){shot(1901);key(EKeys::LeftMouseButton,false);}
    if(held>3 && (Arrows.Num() || (runner->Hero==2 && !runner->Leaping)) && Shots>=tries && !pc->IsInputKeyDown(EKeys::LeftMouseButton))
    {
        key(EKeys::RightMouseButton,false);
        if(h.Struck)flags|=4;
        if(held>hz*3/2 || h.Struck){run(false);go(h.Struck && !forced?Lose:Close);}
    }
    else if(held>hz*8){key(EKeys::LeftMouseButton,false);key(EKeys::RightMouseButton,false);go(Close);}
}
else if(plan==Lose)
{
    // Look away on purpose, then recover the hunt from the trail alone.
    forced=true;
    FRotator r=pc->GetControlRotation();r.Yaw=FMath::FixedTurn(r.Yaw,(Prey-pos).Rotation().Yaw+180.,300*dt);pc->SetControlRotation(r);
    if(held>3*hz && !h.Visible)
    {
        if(Prints.ContainsByPredicate([](const Track& t){return t.Red && t.Species==0;}))flags|=8;
        go(Follow_);
    }
}
else if(plan==Follow_)
{
    if(held==1)run(true);
    // First search where the animal was hit, afterwards follow the newest clue.
    chase(h.Last+V(0,0,-60),200);
    if(held==hz)shot(1903);
    if(clues>=2 && h.Visible && gap<2300){run(false);go(Draw);}
    if(held>20*hz){run(false);go(Close);}
}
else if(plan==Fetch)
{
    if(held==1)run(true);
    chase(Prey+Up*20,300);
    // Overshot while braking: walk back to the animal.
    if(held>hz*3 && gap>=215 && move->Velocity.Size2D()<30.)key(EKeys::W,true);
    if(gap<420)key(EKeys::LeftShift,false);
    if(gap<215){run(false);if(Recoverable(pos))flags|=64;if(move->Velocity.Size2D()<60){shot(1904);go(Finish);}}
}
else if(plan==Finish)
{
    if(held==hz/2)key(EKeys::E,true);
    if(held==hz/2+3)key(EKeys::E,false);
    if(held>hz/2 && held<hz*2 && held%(hz/4)==0)shot(1910+held/(hz/4));
    if(Claimed && h.Done && !h.Lost)flags|=128;
    if(held==hz*5/2)
    {
        shot(1906);
        UE_LOG(LogTemp,Display,TEXT("JAGD BILANZ found=%.2f hit=%.2f fell=%.2f time=%.2f path=%.0f peak=%.1f fired=%d struck=%d clues=%d"),found,firstHit,fell,h.Duration,h.Path,h.Peak,h.Fired,h.Struck,clues);
    }
    if(held==hz*3)key(EKeys::R,true);
    if(held==hz*3+2)key(EKeys::R,false);
    if(held==hz*3+8)
    {
        if(!Claimed && Blood>=1 && !Shots && !Hits && Prints.Num()==0 && Hunts[0].Start<0 && V::Dist2D(pos,SpawnPoint)<5)flags|=256;
        UE_LOG(LogTemp,Display,TEXT("JAGD RESULT flags=%d hz=%d"),flags,hz);
        FPlatformMisc::RequestExit(false);
    }
}
if(frame%hz==0)UE_LOG(LogTemp,Display,TEXT("JAGD %.1f p=%.0f %.0f %.0f prey=%.0f %.0f gap=%.1f v=%.0f/%.0f blood=%.2f bleed=%.3f vis=%d clue=%.1f plan=%d"),Time,pos.X,pos.Y,pos.Z,Prey.X,Prey.Y,gap*.01,move->Velocity.Size2D(),RunSpeed,Blood,Deer.Bleed,int(h.Visible),Time-h.Clue,plan);
if(Time>150 || h.Lost){UE_LOG(LogTemp,Display,TEXT("JAGD RESULT flags=%d hz=%d lost=%d TIMEOUT"),flags,hz,int(h.Lost));FPlatformMisc::RequestExit(false);}
