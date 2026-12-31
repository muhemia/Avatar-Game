// The herd in the meadows on the real map: stays calm at a distance, flees together, can be hit and recovered. One line per case.
static const int hz=FMath::RoundToInt(1./dt);
static int step=0,since=0,good=0,total=0,count=0;static TWeakObjectPtr<AWaldtier> prey;static TArray<TWeakObjectPtr<AWaldtier>> herd;static TArray<V> from;static double deep=0;static V press;
const int held=frame-since;
auto next=[&]{++step;since=frame;};
auto judge=[&](const TCHAR* name,bool ok,const FString& more){++total;good+=ok;UE_LOG(LogTemp,Display,TEXT("HERDE %s %s %s"),ok?TEXT("OK"):TEXT("FALSCH"),name,*more);next();};
auto stand=[&](const V& beast,double yaw,double distance)
{
    V p=beast+FRotator(0,yaw,0).Vector()*distance;p.Z=GroundZ(p.X,p.Y,beast.Z+400.)+104.;
    runner->SetActorLocation(p,false,nullptr,ETeleportType::TeleportPhysics);runner->GetCharacterMovement()->Velocity=V::ZeroVector;
    pc->SetControlRotation(FRotator(-4,(beast-p).Rotation().Yaw,0));press=p;
};
if(frame<20)return;
if(step==0)
{
    int birds=0,hares=0,foxes=0;
    for(const auto& t:Herd)if(auto* a=Cast<AWaldtier>(t.Get()))
    {
        const FName kind=a->Buch();birds+=kind==TEXT("Laufvogel");hares+=kind==TEXT("Federhase");foxes+=kind==TEXT("Schleierfuchs");
        if(a->Herd==TEXT("Auenherde")){herd.Add(a);if(!prey.IsValid() && a->Groesse>.8)prey=a;}
    }
    judge(TEXT("Tiere auf der Karte"),birds>=20 && hares>=12 && foxes>=6 && herd.Num()>=6 && prey.IsValid(),FString::Printf(TEXT("laufvoegel=%d hasen=%d fuechse=%d herde=%d"),birds,hares,foxes,herd.Num()));
    if(!prey.IsValid())step=99;
}
else if(step==1)
{
    // Six seconds at 80 metres: nobody is startled, everybody stands on the floor.
    if(held==1)stand(prey->GetActorLocation(),prey->Yaw+180.,8000.);
    if(held==6*hz)
    {
        int alarm=0;double off=0;for(const auto& t:herd)if(auto* a=t.Get()){alarm+=a->Mind.Mood==EMood::Alarm;const V p=a->GetActorLocation();off=FMath::Max(off,FMath::Abs(p.Z-GroundZ(p)));}
        judge(TEXT("Herde bleibt ruhig"),alarm==0 && off<12.,FString::Printf(TEXT("alarm=%d bodenabstand=%.1f"),alarm,off));
    }
}
else if(step==2)
{
    if(held==1){stand(prey->GetActorLocation(),prey->Yaw+180.,2600.);from.Reset();for(const auto& t:herd)from.Add(t.IsValid()?t->GetActorLocation():V::ZeroVector);key(EKeys::W,true);key(EKeys::LeftShift,true);deep=0;}
    if(prey.IsValid()){FRotator r=pc->GetControlRotation();r.Yaw=(prey->GetActorLocation()-pos).Rotation().Yaw;pc->SetControlRotation(r);}
    for(const auto& t:herd)if(auto* a=t.Get()){const V p=a->GetActorLocation();deep=FMath::Max(deep,FMath::Abs(p.Z-GroundZ(p)));}
    if(held==9*hz)
    {
        key(EKeys::W,false);key(EKeys::LeftShift,false);
        int fled=0;double least=1.e9,near=1.e9;for(int i=0;i<herd.Num();++i)if(auto* a=herd[i].Get()){const double way=V::Dist2D(a->GetActorLocation(),from[i]);fled+=way>2500.;least=FMath::Min(least,way);near=FMath::Min(near,V::Dist2D(a->GetActorLocation(),pos));}
        judge(TEXT("Herde flieht gemeinsam"),fled>=herd.Num()-1 && near>1200. && deep<25.,FString::Printf(TEXT("geflohen=%d von %d kuerzester=%.0f naechstes=%.0f bodenabstand=%.1f"),fled,herd.Num(),least,near,deep));
    }
}
else if(step==3)
{
    // One bird, held still by the test, from twelve metres with whatever this hunter carries. The blade needs to stand close.
    const bool blade=Held::Of(runner->Hero).Waffe!=Held::EWaffe::Bogen && Held::Of(runner->Hero).Waffe!=Held::EWaffe::Speer;
    const int beat=held%60;
    if(prey->Health>0.)
    {
        prey->Pace=0.;prey->Mind=FSenses();
        if(beat==1)stand(prey->GetActorLocation(),prey->Yaw+70.,blade?190.:1200.);
        const V aim=prey->GetActorLocation()+FRotator(0,prey->Yaw,0).RotateVector(prey->HitCentre);
        V eye;FRotator view;pc->GetPlayerViewPoint(eye,view);pc->SetControlRotation((aim-eye).Rotation());
        if(beat==45){++count;if(blade)key(EKeys::LeftMouseButton,true);else Shoot(runner,1.);}
        if(beat==48 && blade)key(EKeys::LeftMouseButton,false);
    }
    if((prey->Health<=0. && prey->Fallen>1.2) || held>60*9)judge(TEXT("Laufvogel erlegt"),prey->Health<=0. && count<=6,FString::Printf(TEXT("pfeile=%d leben=%.2f"),count,prey->Health));
}
else if(step==4)
{
    if(held==1)stand(prey->GetActorLocation(),prey->Yaw+90.,150.);
    if(held==hz/2)UE_LOG(LogTemp,Display,TEXT("HERDE Hinweis %s"),*Notice);
    if(held==hz/2)key(EKeys::E,true);
    if(held==hz/2+3)key(EKeys::E,false);
    if(held==hz)judge(TEXT("Laufvogel geborgen"),prey->Taken && Notice.Contains(TEXT("geborgen")),Notice);
}
else
{
    UE_LOG(LogTemp,Display,TEXT("HERDE RESULT %d von %d"),good,total);
    FPlatformMisc::RequestExit(false);
}
