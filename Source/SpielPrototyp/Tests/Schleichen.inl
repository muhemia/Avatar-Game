// Senses and flight behaviour in the forest. Places the hunter beside an animal, everything after that is input. One line per case.
static const int hz=FMath::RoundToInt(1./dt);
static int step=0,since=0,good=0,total=0,seen=0;static double worst=0,from=0,start=0;static V mark;static bool fled=false,looked=false,called=false;
const int held=frame-since;
auto hold=[&](double seconds){return held>=int(seconds*hz);};
// Keys change only once per frame, otherwise a press and a release in the same frame cancel out.
static bool down[3]={};bool wish[3]={};
auto next=[&]{wish[0]=wish[1]=wish[2]=false;++step;since=frame;worst=0;seen=0;fled=looked=called=false;};
auto judge=[&](const TCHAR* name,bool ok,const FString& more){++total;good+=ok;UE_LOG(LogTemp,Display,TEXT("SCHLEICH %s %s %s"),ok?TEXT("OK"):TEXT("FALSCH"),name,*more);next();};
// Hunter at an angle and distance from an animal, looking at it. Angle 0: straight ahead of its nose.
auto place=[&](const V& beast,double facing,double angle,double distance,bool low)
{
    V p=beast+FRotator(0,facing+angle,0).Vector()*distance;p.Z=GroundZ(p.X,p.Y,beast.Z+250.)+(low?50.:98.);
    runner->SetActorLocation(p,false,nullptr,ETeleportType::TeleportPhysics);runner->GetCharacterMovement()->Velocity=V::ZeroVector;
    pc->SetControlRotation(FRotator(-6,(beast-p).Rotation().Yaw,0));mark=p;
};
auto calm=[&](FWildState& s){s.Mind=FSenses();s.Alarm=s.Told=s.Boost=0;};
auto sneak=[&]{wish[2]=wish[0]=true;};
auto blow=[&](double yaw){WindTurn=0.;WindTurn=yaw-WindNow().Rotation().Yaw;};
// A strip of open, fairly level floor behind an animal, so that no trunk decides the case.
auto lane=[&](const TArray<V>& spots,double length,V& beast,double& facing)
{
    for(const V& spot:spots)for(int a=0;a<360;a+=15)
    {
        const V back=FRotator(0,a+180.,0).Vector();V last=spot;last.Z=GroundZ(spot);bool open=true;
        for(double d=100.;d<=length && open;d+=100.)
        {
            V p=spot+back*d;p.Z=GroundZ(p.X,p.Y,last.Z+120.);
            open=FMath::Abs(p.Z-last.Z)<45. && p.Z>-15. && !GetWorld()->SweepTestByChannel(last+Up*115.,p+Up*115.,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(55.f),FCollisionQueryParams(NAME_None,false,runner));
            last=p;
        }
        if(open){beast=spot;beast.Z=GroundZ(spot);facing=a;UE_LOG(LogTemp,Display,TEXT("SCHLEICH BAHN %.0f %.0f %.0f richtung %d"),beast.X,beast.Y,beast.Z,a);return;}
    }
    UE_LOG(LogTemp,Display,TEXT("SCHLEICH BAHN fehlt"));
};
static V velisAt,hogAt;static double velisYaw=0,hogYaw=0;
auto stats=[&](const FWildState& s,const V& beast){return FString::Printf(TEXT("verdacht=%.2f abstand=%.0f stimmung=%d deckung=%.2f"),worst,V::Dist2D(pos,beast),int(s.Mind.Mood),s.Mind.Hidden);};
auto toward=[&](const V& beast){FRotator r=pc->GetControlRotation();r.Yaw=(beast-pos).Rotation().Yaw;pc->SetControlRotation(r);};
if(frame<30)return;
// Pictures for the eye, only with a renderer.
for(const auto& p:{FIntPoint(1,3),FIntPoint(3,3),FIntPoint(5,1),FIntPoint(5,4),FIntPoint(6,3),FIntPoint(8,1),FIntPoint(9,3),FIntPoint(9,5),FIntPoint(9,8),FIntPoint(9,12)})
    if(step==p.X && held==p.Y*hz)shot(2500+p.X*20+p.Y);
if(step==0)
{
    lane(Escape,2700.,velisAt,velisYaw);
    TArray<V> places;for(const auto& p:Habitat->Territory)places.Add(Habitat->GetActorLocation()+p);
    lane(places,1500.,hogAt,hogYaw);next();
}
else if(step==1)
{
    // Sneaking up from behind against the wind: nothing happens down to four metres.
    if(held==1){calm(Deer);Rested=30.;Prey=velisAt;Heading=velisYaw;blow(Heading+180.);place(Prey,Heading,180.,1300.,true);}
    sneak();toward(Prey);worst=FMath::Max(worst,Deer.Mind.Suspicion);
    if(V::Dist2D(pos,Prey)<400. || Deer.Mind.Mood==EMood::Alarm || hold(25))judge(TEXT("Velis von hinten geduckt"),Deer.Mind.Mood!=EMood::Alarm && V::Dist2D(pos,Prey)<420.,stats(Deer,Prey));
}
else if(step==2)
{
    // The same path upright in a sprint: heard long before.
    if(held==1){calm(Deer);Rested=30.;place(Prey,Heading,180.,2600.,false);from=0;}
    wish[0]=wish[1]=true;toward(Prey);worst=FMath::Max(worst,Deer.Mind.Suspicion);
    if(Deer.Mind.Mood==EMood::Alarm || V::Dist2D(pos,Prey)<200. || hold(8))judge(TEXT("Velis hoert Sprint"),Deer.Mind.Mood==EMood::Alarm && V::Dist2D(pos,Prey)>500.,stats(Deer,Prey));
}
else if(step==3)
{
    // Now it really leaves, looks back from a safe distance and only then feeds again.
    if(held==1){start=Time;from=V::Dist2D(Prey,pos);mark=Prey;}
    if(V::Dist2D(Prey,mark)>3000.)fled=true;
    if(Deer.Mind.Mood==EMood::Check && !looked){looked=true;worst=V::Dist2D(Prey,pos);}
    if((looked && Deer.Mind.Mood==EMood::Calm) || hold(60))judge(TEXT("Velis flieht und prueft"),fled && looked && Deer.Mind.Mood==EMood::Calm,FString::Printf(TEXT("dauer=%.1f abstand_beim_umsehen=%.0f gelaufen=%.0f"),Time-start,worst,V::Dist2D(Prey,mark)));
}
else if(step==4)
{
    // Upright in front of its eyes: seen within two seconds.
    if(held==1){calm(Deer);RunSpeed=0;Alert=0;Rested=30.;Browse=0;Prey=velisAt;Heading=velisYaw+180.;blow(Heading+180.);place(Prey,Heading,0.,1000.,false);}
    worst=FMath::Max(worst,Deer.Mind.Suspicion);
    if(Deer.Mind.Mood==EMood::Alarm || hold(6))judge(TEXT("Velis sieht von vorn"),Deer.Mind.Mood==EMood::Alarm,stats(Deer,Prey)+FString::Printf(TEXT(" nach=%.1f"),held*dt));
}
else if(step==5)
{
    // Behind it but with the wind: the scent makes it raise its head.
    if(held==1){calm(Deer);RunSpeed=0;Alert=0;Rested=30.;Prey=velisAt;Heading=velisYaw;blow(Heading);place(Prey,Heading,180.,900.,true);}
    wish[2]=true;if(Deer.Mind.Smells)called=true;worst=FMath::Max(worst,Deer.Mind.Suspicion);
    if(hold(7))judge(TEXT("Velis riecht mit dem Wind"),called && Deer.Mind.Attentive(),stats(Deer,Prey));
}
else if(step==6)
{
    // An arrow in the undergrowth draws its eyes away from the hunter.
    if(held==1){calm(Deer);RunSpeed=0;Alert=0;Rested=30.;Prey=velisAt;Heading=velisYaw;blow(Heading+180.);place(Prey,Heading,180.,2600.,true);mark=Prey+FRotator(0,Heading+80.,0).Vector()*700.;Crack(mark);}
    wish[2]=true;
    if(held>1 && V::Dist2D(Deer.Mind.Focus,mark)<5. && Deer.Mind.Mood==EMood::Search)looked=true;
    if(hold(4))judge(TEXT("Velis schaut zum Pfeil"),looked && Deer.Mind.Mood!=EMood::Alarm && FMath::Abs(FRotator::NormalizeAxis((mark-Prey).Rotation().Yaw-Heading))<45.,stats(Deer,Prey));
}
else if(step==7)
{
    if(held==1){calm(Hog);Charge=ECharge::Guard;RootTime=60.;Pig=hogAt;Yaw=hogYaw;blow(Yaw+180.);place(Pig,Yaw,180.,1300.,true);}
    sneak();toward(Pig);worst=FMath::Max(worst,Hog.Mind.Suspicion);
    if(V::Dist2D(pos,Pig)<500. || Hog.Mind.Mood==EMood::Alarm || hold(25))judge(TEXT("Keiler von hinten geduckt"),Hog.Mind.Mood!=EMood::Alarm && V::Dist2D(pos,Pig)<520.,stats(Hog,Pig));
}
else if(step==8)
{
    // Threatens first. Whoever backs away is left alone.
    if(held==1){calm(Hog);Provoked=false;Charge=ECharge::Guard;RootTime=60.;HogPace=0;Pig=hogAt;Yaw=hogYaw+180.;blow(Yaw+180.);place(Pig,Yaw,0.,1250.,false);}
    if(Charge==ECharge::Warn && !looked){looked=true;}
    if(looked){pc->SetControlRotation(FRotator(-6,(pos-Pig).Rotation().Yaw,0));wish[0]=wish[1]=true;}
    if(Charge==ECharge::Rush)++seen;
    if(hold(9))judge(TEXT("Keiler droht und laesst ziehen"),looked && !seen,stats(Hog,Pig)+FString::Printf(TEXT(" zustand=%d"),int(Charge)));
}
else if(step==9)
{
    // Standing still in the open while it fights: longest pause without movement, number of charges.
    if(held==1){calm(Hog);Charge=ECharge::Guard;Provoked=true;Hog.Energy=1.;HogPace=0;Pig=hogAt;Yaw=hogYaw+180.;place(Pig,Yaw,0.,1000.,false);from=worst=0;start=0;seen=0;}
    toward(Pig);
    if(Charge==ECharge::Flank)looked=true;
    from=looked && HogSpeed<60. && !Dazed && !Winded?from+dt:0.;worst=FMath::Max(worst,from);
    static ECharge last=ECharge::Guard;if(Charge==ECharge::Rush && last!=ECharge::Rush)++seen;last=Charge;
    if(held%(hz/2)==0)UE_LOG(LogTemp,Display,TEXT("KEILER %.1f zustand=%d tempo=%.0f abstand=%.0f kraft=%.2f"),held*dt,int(Charge),HogSpeed,V::Dist2D(pos,Pig),Hog.Energy);
    if(hold(25))judge(TEXT("Keiler kaempft fluessig"),seen>=3 && worst<1.6,FString::Printf(TEXT("anlaeufe=%d laengster_stillstand=%.2f"),seen,worst));
}
else if(step==10)
{
    // Resting bird: quiet below, then a sprint.
    if(!called){if(Perched && PerchTime>8.){called=true;since=frame;calm(Bird);V p=FlightPos+V(900,0,0);p.Z=GroundZ(p.X,p.Y,FlightPos.Z)+50.;runner->SetActorLocation(p,false,nullptr,ETeleportType::TeleportPhysics);runner->GetCharacterMovement()->Velocity=V::ZeroVector;}
        else {runner->SetActorLocation(V(0,9500,GroundZ(0.,9500.,3000.)+98.));if(hold(80))judge(TEXT("Vogel rastet"),false,TEXT("kein Rastplatz"));}}
    else {wish[2]=true;worst=FMath::Max(worst,Bird.Mind.Suspicion);if(hold(4))judge(TEXT("Vogel bleibt bei Stille"),Bird.Mind.Mood!=EMood::Alarm,stats(Bird,FlightPos));}
}
else if(step==11)
{
    if(held==1)PerchTime=9.;  // it must not leave by its own timetable
    wish[0]=wish[1]=true;if(held<5)toward(FlightPos);worst=FMath::Max(worst,Bird.Mind.Suspicion);
    // High up on a branch the noise first makes it uneasy, close by it takes off at once.
    if(Bird.Mind.Mood==EMood::Search || (Bird.Mind.Mood==EMood::Alarm && !Perched))fled=true;
    if(fled || hold(5))judge(TEXT("Vogel bemerkt Laerm unter dem Ast"),fled,stats(Bird,FlightPos));
}
else if(step==12)
{
    // A small herd of the common base: feeds, warns each other, runs off, looks back, falls when hit.
    static TArray<AGroveTier*> group;
    if(held==1){for(int i=0;i<3;++i){auto* t=GetWorld()->SpawnActor<AGroveTier>(velisAt+V(0,i*180.,0),FRotator(0,velisYaw,0));t->Herd=TEXT("Probe");group.Add(t);}Prey=velisAt+V(9000,0,0);place(velisAt,velisYaw,180.,2400.,false);blow(velisYaw+180.);}
    if(held==hz){called=true;for(auto* t:group)called&=t->Mind.Mood==EMood::Calm;}
    if(held>hz && !fled){wish[0]=wish[1]=true;}
    int off=0,back=0,quiet=0;for(auto* t:group){off+=t->Mind.Mood==EMood::Alarm;back+=t->Mind.Mood==EMood::Check;quiet+=t->Mind.Mood==EMood::Calm;}
    if(off==3 && !fled){fled=true;mark=group[0]->GetActorLocation();}
    if(back)looked=true;
    if((fled && looked && quiet==3) || hold(45))
    {
        const double run=V::Dist2D(mark,group[0]->GetActorLocation());double part=1.;
        const V aim=group[0]->GetActorTransform().TransformPosition(group[0]->HitCentre);
        const bool hit=group[0]->Meets(aim+Up*400.,aim-Up*10.,part);
        group[0]->Struck(pos,1.);group[0]->Struck(pos,1.);
        judge(TEXT("Herde flieht gemeinsam"),called && fled && looked && quiet==3 && run>1800. && hit && group[0]->Health<=0.,FString::Printf(TEXT("ruhig=%d flucht=%d umsehen=%d weg=%.0f treffer=%d"),int(called),int(fled),int(looked),run,int(hit)));
    }
}
else {UE_LOG(LogTemp,Display,TEXT("SCHLEICH RESULT %d von %d hz=%d"),good,total,hz);FPlatformMisc::RequestExit(false);}
{
    const FKey keys[]={EKeys::W,EKeys::LeftShift,EKeys::LeftControl};
    for(int i=0;i<3;++i)if(down[i]!=wish[i]){down[i]=wish[i];key(keys[i],wish[i]);}
}
