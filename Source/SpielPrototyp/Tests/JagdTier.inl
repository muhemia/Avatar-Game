// Complete hunts on the boar (-Tier=1) and the bird (-Tier=2) in the forest. Controller input only: no teleport, no direct damage.
static const int hz=FMath::RoundToInt(1./dt);
static int who=0,plan=0,since=0,shotsAt=0,crashes=0,rammed=0,rushes=0,lastStruck=0,tries=0;
static bool wasRush=false,wasDazed=false,away=false;static double fell=-1,escape=1.,firstHit=-1,sat=0;
if(frame==1)FParse::Value(FCommandLine::Get(),TEXT("Tier="),who);
if(FParse::Param(FCommandLine::Get(),TEXT("MoonFilm")))
{
    capture=TEXT("Jagd");
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Tierjagd%05d.png"),frame),true,false);
}
const auto& h=Hunts[who];auto& beast=who==1?Hog:Bird;
const V prey=who==1?Pig+Up*110:FlightPos;
const double gap=V::Dist2D(pos,prey);
auto go=[&](int next){UE_LOG(LogTemp,Display,TEXT("TIERJAGD t=%.2f plan=%d->%d gap=%.0f health=%.2f charge=%d vis=%d"),Time,plan,next,gap*.01,beast.Health,int(Charge),int(h.Visible));plan=next;since=frame;};
auto run=[&](bool on,bool fast=true){key(EKeys::W,on);key(EKeys::LeftShift,on && fast);};
auto release=[&]{key(EKeys::LeftMouseButton,false);key(EKeys::RightMouseButton,false);};
V eye;FRotator view;pc->GetPlayerViewPoint(eye,view);
auto face=[&](V target,double rate){
    const FRotator want=(target-eye).Rotation();FRotator now=pc->GetControlRotation();
    now.Yaw=FMath::FixedTurn(now.Yaw,want.Yaw,rate*FApp::GetDeltaTime());now.Pitch=FMath::FixedTurn(now.Pitch,want.Pitch,rate*FApp::GetDeltaTime());
    pc->SetControlRotation(now);
};
static int jammed=0,freeing=0,jams=0;static double freeTurn=1.;
auto chase=[&](V target,double rate){
    jammed=move->Velocity.Size2D()<60. && pc->IsInputKeyDown(EKeys::W)?jammed+1:0;
    if(freeing>0){--freeing;if(freeing==hz/2)key(EKeys::SpaceBar,false);face(eye+(target-pos).GetSafeNormal2D().RotateAngleAxis(110.*freeTurn,Up)*1000.,720.);return;}
    if(jammed>hz/2){jammed=0;++jams;freeTurn*=-1.;freeing=hz*3/4;key(EKeys::SpaceBar,true);UE_LOG(LogTemp,Display,TEXT("TIERJAGD JAM %d pos=%.0f %.0f %.0f"),jams,pos.X,pos.Y,pos.Z);}
    const V want=(target-pos).GetSafeNormal2D();const double reach=FMath::Clamp(V::Dist2D(target,pos)-90.,60.,620.);V way=want;
    for(double a:{0.,18.,-18.,36.,-36.,58.,-58.,85.,-85.,120.,-120.})
    {
        const V d=want.RotateAngleAxis(a,Up);
        if(!GetWorld()->SweepTestByChannel(pos+Up*15,pos+Up*35+d*reach,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(52.f),FCollisionQueryParams(NAME_None,false,runner))){way=d;break;}
    }
    face(eye+way*1000.-Up*60,rate);
};
const int held=frame-since;
if(frame==30 || (who==2 && frame==50))key(EKeys::J,true);
if(frame==33 || (who==2 && frame==53))key(EKeys::J,false);
if(h.Struck>lastStruck){lastStruck=h.Struck;if(firstHit<0)firstHit=Time;UE_LOG(LogTemp,Display,TEXT("TIERJAGD HIT %d t=%.2f health=%.2f bleed=%.3f dazed=%d perched=%d %s"),lastStruck,Time,beast.Health,beast.Bleed,int(Dazed),int(Perched),*Notice);if(who==1 && (Dazed || Hetzer()))flags|=16;if(who==2 && Perched)flags|=4;shot(1922);}
if(frame>5 && beast.Health<=0 && fell<0){fell=Time;flags|=32;run(false);release();go(9);}
const bool rushing=Charge==ECharge::Rush;
if(who==1)
{
    if(rushing && !wasRush){++rushes;escape=(pos-Pig).Cross(FRotator(0,Yaw,0).Vector()).Z>0?-1.:1.;}
    if(Dazed && !wasDazed){++crashes;flags|=8;shot(1921);UE_LOG(LogTemp,Display,TEXT("TIERJAGD CRASH t=%.2f gap=%.0f"),Time,gap);}
    if(Notice.StartsWith(TEXT("Gerammt")) && NoticeTime>.99)++rammed;
    if(wasRush && !rushing && !Notice.StartsWith(TEXT("Gerammt")))flags|=4;
    if(Hetzer())
    {
        // The cat: a leap that missed, and the moment it is out of breath.
        static bool leapt=false,tired=false;static int leaps=0;
        if(Charge==ECharge::Hook && !leapt)++leaps;
        if(leapt && Charge!=ECharge::Hook){if(!Committed)flags|=4;else ++rammed;UE_LOG(LogTemp,Display,TEXT("TIERJAGD SPRUNG %d t=%.2f treffer=%d gap=%.0f"),leaps,Time,int(Committed),gap);}
        // The opening after a leap that missed counts like the one when it pants.
        if(leapt && Charge==ECharge::Rest)flags|=8;
        if(Winded && !tired){++crashes;flags|=8;UE_LOG(LogTemp,Display,TEXT("TIERJAGD KEUCHT t=%.2f gap=%.0f"),Time,gap);}
        leapt=Charge==ECharge::Hook;tired=Winded;
    }
    wasRush=rushing;wasDazed=Dazed;
    if(Hog.Alarm>0)flags|=2;
}
if(plan==0)
{
    if(frame>=60)
    {
        // First to the hunting ground the hint names, then by sight.
        const V ground=who==1?Den:GetWorld()->GetMapName().EndsWith(TEXT("Violettgrat"))?V(-11150,-2250,60):GetWorld()->GetMapName().EndsWith(TEXT("Wueste"))?V(-3750,-4850,150):V(800,-6350,60);
        if(held==60)run(true);
        chase(h.Visible && who==1?prey:ground,260);
        if(h.Visible){flags|=1;}
        if(who==1 && Hetzer() && (Hog.Alarm>0. || gap<2200.)){shot(1920);run(false);go(2);}
        else if(who==1 && !Hetzer() && h.Visible && gap<2600){shot(1920);run(false);go(1);}
        if(who==2 && V::Dist2D(pos,ground)<260){run(false);go(5);}
    }
}
else if(plan==1)
{
    // Boar: stand in front of a trunk, step aside when it charges, shoot while it is dazed or gathers itself.
    V tree=V::ZeroVector;double best=1.e9;
    for(TActorIterator<AStaticMeshActor> it(GetWorld());it;++it)
    {
        const auto* part=it->GetStaticMeshComponent()->GetStaticMesh().Get();
        if(!part || (part->GetName()!=TEXT("Reibestamm") && part->GetName()!=TEXT("Reibestein") && part->GetName()!=TEXT("Horst")))continue;
        const double d=V::Dist2D(it->GetActorLocation(),pos)+.5*V::Dist2D(it->GetActorLocation(),Pig);
        if(d<best){best=d;tree=it->GetActorLocation();}
    }
    const V stand=tree+(Pig-tree).GetSafeNormal2D()*330.;
    // How far the locked lane passes the trunk and how well the hunter stood.
    static bool locked=false;
    if(rushing && Committed && !locked)
    {
        const V lane=FRotator(0,Yaw,0).Vector(),to=(tree-Pig)*V(1,1,0);
        UE_LOG(LogTemp,Display,TEXT("TIERJAGD BAHN t=%.2f gap=%.0f voraus=%.0f daneben=%.0f vomStand=%.0f tempo=%.0f laeufer=%.0f"),Time,gap,to.Dot(lane),lane.Cross(to).Z,V::Dist2D(pos,stand),HogPace,move->Velocity.Size2D());
    }
    locked=rushing && Committed;
    const bool danger=rushing || (Charge==ECharge::Warn && Clock<.10) || (Charge==ECharge::Hook && gap<700);
    static int aimAt=0;
    if(danger && gap<(rushing?640.:1700.))
    {
        release();aimAt=0;
        const V aside=FRotator(0,Yaw,0).Vector().Cross(Up)*-escape;
        face(eye+(aside+(pos-Pig).GetSafeNormal2D()*.25)*1000.,2600);run(true);away=true;
    }
    else
    {
        if(away){run(false);away=false;}
        const bool chance=h.Visible && gap<2600 && (Dazed || ((crashes || Time>80) && Charge==ECharge::Rest) || (crashes && gap>1100 && Charge!=ECharge::Flank && Charge!=ECharge::Warn));
        if(chance)
        {
            run(false);
            if(!aimAt){aimAt=frame;key(EKeys::RightMouseButton,true);key(EKeys::LeftMouseButton,true);}
            const V flank=Pig+FRotator(0,Yaw,0).RotateVector(V(18,0,128));face(flank,1500);
            if(frame-aimAt>3 && runner->BowDraw>.97){key(EKeys::LeftMouseButton,false);aimAt=0;}
        }
        else
        {
            if(aimAt){release();aimAt=0;}
            const bool there=V::Dist2D(pos,stand)<70.;
            if(there || Charge==ECharge::Warn){run(false);face(prey,700);}
            else{run(true);chase(stand,600);}
        }
    }
}
else if(plan==2)
{
    // The cat: stand still while it comes, run aside when it is close, throw while it circles, stalks or pants.
    static int aimAt=0;
    const bool danger=Hog.Health>0. && (Charge==ECharge::Hook || (rushing && gap<FMath::Max(900.,HogPace*.55)));
    if(danger)
    {
        release();aimAt=0;
        if(!away)escape=(pos-Pig).Cross(FRotator(0,Yaw,0).Vector()).Z>0?-1.:1.;
        const V aside=FRotator(0,Yaw,0).Vector().Cross(Up)*-escape;
        face(eye+(aside+(pos-Pig).GetSafeNormal2D()*.2)*1000.,2600);run(true);away=true;
    }
    else
    {
        if(away){run(false);away=false;}
        const bool chance=h.Visible && gap<2300. && (Winded || Charge==ECharge::Flank || Charge==ECharge::Rest || Charge==ECharge::Retreat || (Charge==ECharge::Guard && gap<1900.));
        if(chance)
        {
            run(false);
            if(!aimAt){aimAt=frame;key(EKeys::RightMouseButton,true);key(EKeys::LeftMouseButton,true);}
            const V chest=Bodies[1].TransformPosition(KatzeBrust);
            face(chest+FRotator(0,Yaw,0).Vector()*HogPace*gap/9000.,1500);
            if(frame-aimAt>3 && runner->BowDraw>.97){key(EKeys::LeftMouseButton,false);aimAt=0;}
        }
        else
        {
            if(aimAt){release();aimAt=0;}
            if(gap>2100. && !rushing){run(true);chase(prey,600);}else{run(false);face(prey,700);}
        }
    }
}
else if(plan==5)
{
    // Bird: wait quietly until it rests, shoot from the ground, follow the feathers.
    static int aimAt=0;
    const double range=V::Distance(eye,prey);
    if(h.Visible)flags|=1;
    if(h.Visible && Perched)flags|=2;
    static bool ducked=false;stalk(ducked);
    if(h.Struck && !away){ducked=false;away=true;go(6);}
    const bool chance=h.Visible && range<3800 && (Perched || h.Struck || Time>70);
    if(chance)
    {
        run(false);
        if(!aimAt){aimAt=frame;key(EKeys::RightMouseButton,true);key(EKeys::LeftMouseButton,true);}
        static V lastPrey=prey;const V drift=(prey-lastPrey)/FMath::Max(dt,.001);lastPrey=prey;
        face(prey+(Perched?V::ZeroVector:drift*(range/12800.)),1500);
        if(frame-aimAt>3 && runner->BowDraw>.97){key(EKeys::LeftMouseButton,false);aimAt=0;}
    }
    else
    {
        if(aimAt){release();aimAt=0;}
        if(h.Struck)
        {
            if(Prints.ContainsByPredicate([](const Track& t){return t.Red && t.Species==2;}))flags|=8;
            // The next feather lying ahead, otherwise the last marker on the display.
            V next=h.Last;double best=1.e9;
            if(!h.Visible)for(const auto& t:Prints)
            {
                if(t.Species!=2 || t.Born<=h.Clue || Time-t.Born>t.Duration)continue;
                const double d=V::Dist2D(t.Point,pos);
                if(d>2600. || d>=best)continue;
                best=d;next=t.Point+t.Direction*160.;
            }
            run(true);chase(next,300);
        }
        // By day in the open the hunter waits crouched in the thicket.
        else {if(GetWorld()->GetMapName().EndsWith(TEXT("Wueste")))ducked=true;run(false);face(GetWorld()->GetMapName().EndsWith(TEXT("Violettgrat"))?V(-10430,-3667,1252):GetWorld()->GetMapName().EndsWith(TEXT("Wueste"))?V(-1100,-3900,1050):V(853,-4656,820),200);}
    }
}
else if(plan==6)
{
    // Look away on purpose, then pick up the hunt from the feathers below the branch.
    if(held==1){release();run(false);}
    if(held<hz*5/2){FRotator r=pc->GetControlRotation();r.Yaw=FMath::FixedTurn(r.Yaw,(prey-pos).Rotation().Yaw+180.,400*dt);r.Pitch=-10;pc->SetControlRotation(r);}
    else
    {
        V next=V::ZeroVector;double best=1.e9;
        for(const auto& t:Prints)if(t.Species==2 && t.Born>h.Clue && Time-t.Born<t.Duration && V::Dist2D(t.Point,pos)<best){best=V::Dist2D(t.Point,pos);next=t.Point;flags|=8;}
        if(held==hz*5/2)run(true);
        if(best<1.e8)chase(next,400);
        if((h.Clue>h.Seen+.05 && Time-h.Seen>.5) || held>22*hz)
        {
            if(h.Clue>h.Seen+.05){flags|=16;UE_LOG(LogTemp,Display,TEXT("TIERJAGD FEATHER found t=%.1f age=%.1f"),Time,Time-h.Clue);}
            shot(1923);go(5);
        }
    }
}
else if(plan==9)
{
    // Walk up to the fallen animal.
    const V body=who==1?Pig:FlightPos;
    if(held==hz/2)run(true);
    if(held>hz/2)chase(body,400);
    if(V::Dist2D(pos,body)<620)key(EKeys::LeftShift,false);
    // Overshot while braking: walk back, as in Jagd.inl.
    if(held>hz*2 && V::Distance(pos,body)>=235 && move->Velocity.Size2D()<30.)key(EKeys::W,true);
    if(V::Distance(pos,body)<235){run(false);if(Recoverable(pos))flags|=64;if(move->Velocity.Size2D()<60){shot(1924);go(10);}}
}
else if(plan==10)
{
    if(held==hz/2)key(EKeys::E,true);
    if(held==hz/2+3)key(EKeys::E,false);
    if(held==hz || held==hz*3/2)shot(1925+held/hz);
    if(beast.Taken && h.Done && !h.Lost)flags|=128;
    if(held==hz*3)UE_LOG(LogTemp,Display,TEXT("TIERJAGD BILANZ tier=%d hit=%.1f fell=%.1f time=%.1f path=%.0f fired=%d struck=%d rushes=%d crashes=%d rammed=%d jams=%d"),who,firstHit,fell,h.Duration,h.Path,h.Fired,h.Struck,rushes,crashes,rammed,jams);
    if(held==hz*7/2)key(EKeys::R,true);
    if(held==hz*7/2+2)key(EKeys::R,false);
    if(held==hz*7/2+8)
    {
        if(!beast.Taken && beast.Health>=1 && !Shots && Prints.Num()==0 && h.Start<0 && V::Dist2D(pos,SpawnPoint)<5)flags|=256;
        UE_LOG(LogTemp,Display,TEXT("TIERJAGD RESULT tier=%d flags=%d hz=%d"),who,flags,hz);
        FPlatformMisc::RequestExit(false);
    }
}
if(frame%hz==0)UE_LOG(LogTemp,Display,TEXT("TIERJAGD %.0f p=%.0f %.0f %.0f prey=%.0f %.0f %.0f gap=%.1f health=%.2f energy=%.2f charge=%d vis=%d perched=%d leg=%d alarm=%.1f plan=%d"),Time,pos.X,pos.Y,pos.Z,prey.X,prey.Y,prey.Z,gap*.01,beast.Health,beast.Energy,int(Charge),int(h.Visible),int(Perched),FlightLeg,beast.Alarm,plan);
if(Time>150 || h.Lost){UE_LOG(LogTemp,Display,TEXT("TIERJAGD RESULT tier=%d flags=%d hz=%d lost=%d TIMEOUT rushes=%d crashes=%d rammed=%d blocks=%d"),who,flags,hz,int(h.Lost),rushes,crashes,rammed,FlightBlocks);FPlatformMisc::RequestExit(false);}
