// The savanna with the yellow hunter: his speed without any bonus, the herds, the scent of the cat, her sprint and her breath. One line per case.
static const int hz=FMath::RoundToInt(1./dt);
static int step=0,since=0,good=0,total=0;static double best=0,held0=0,least=1.e9,far=0,wide=0;static TArray<TWeakObjectPtr<AKronengnu>> herd;static TArray<V> from;static V mark;static bool sprang=false,tired=false,saw=false,caught=false;static double begun=0;static bool shot0=false;
const int held=frame-since;
auto next=[&]{++step;since=frame;best=held0=far=wide=0;least=1.e9;sprang=tired=saw=caught=false;begun=0;for(const FKey& k:{EKeys::W,EKeys::LeftShift})key(k,false);};
auto judge=[&](const TCHAR* name,bool ok,const FString& more){++total;good+=ok;UE_LOG(LogTemp,Display,TEXT("SAVANNE %s %s %s"),ok?TEXT("OK"):TEXT("FALSCH"),name,*more);next();};
auto stand=[&](V p,double yaw){p.Z=GroundZ(p.X,p.Y,400.)+104.;runner->SetActorLocation(p,false,nullptr,ETeleportType::TeleportPhysics);runner->GetCharacterMovement()->Velocity=V::ZeroVector;pc->SetControlRotation(FRotator(-6,yaw,0));mark=p;};
auto run=[&]{key(EKeys::W,true);key(EKeys::LeftShift,true);};
auto look=[&](double yaw,double rate){FRotator r=pc->GetControlRotation();r.Yaw=FMath::FixedTurn(r.Yaw,yaw,rate*dt);r.Pitch=-6;pc->SetControlRotation(r);};
const double speed=move->Velocity.Size2D();
// Point on the track ahead of a place, in the direction of the route.
auto ahead=[&](const V& p,double way){int i=0;double b=1.e18;for(int k=0;k<Escape.Num();++k){const double d=V::DistSquared2D(Escape[k],p);if(d<b){b=d;i=k;}}return Escape[(i+FMath::Max(1,FMath::RoundToInt(way/1600.)))%Escape.Num()];};
if(frame<30){since=frame;return;}
if(step==0)
{
    if(held<=1){stand(V(-8300,10500,0),180.);}
    if(held==2)run();
    look(180.,300.);
    if(speed>2440. && !begun)begun=double(held)/hz;
    if(begun)held0+=dt;best=FMath::Max(best,speed);
    if(held==hz*6)judge(TEXT("Tempo ohne Bonus"),begun>0. && begun<4.2 && best<2560. && runner->Rhythm.count==0,FString::Printf(TEXT("90 km/h nach %.1f s, Spitze %.0f km/h, danach %.1f s gehalten"),begun,best*.036,held0));
}
else if(step==1)
{
    if(held==1)
    {
        herd.Reset();int all=0;
        for(const auto& t:Herd)if(auto* a=Cast<AKronengnu>(t.Get())){++all;if(a->Herd==TEXT("Nordherde"))herd.Add(a);}
        UE_LOG(LogTemp,Display,TEXT("SAVANNE Gnus %d, Nordherde %d"),all,herd.Num());
        if(herd.Num()<8){judge(TEXT("Herde vorhanden"),false,TEXT(""));return;}
        stand(ahead(herd[0]->GetActorLocation(),-1.)+V(8200,0,0),180.);
    }
    if(held==5*hz){int calm=0;for(const auto& a:herd)calm+=a->Mind.Mood==EMood::Calm;judge(TEXT("Herde ruhig auf 80 m"),calm>=herd.Num()-1,FString::Printf(TEXT("ruhig=%d von %d"),calm,herd.Num()));}
}
else if(step==2)
{
    if(held==1){stand(herd[0]->GetActorLocation()+V(3600,0,0),180.);from.Reset();for(const auto& a:herd)from.Add(a->GetActorLocation());run();}
    V middle=V::ZeroVector;for(const auto& a:herd)middle+=a->GetActorLocation()/herd.Num();
    look((middle-pos).Rotation().Yaw,240.);
    double near=1.e9;for(const auto& a:herd){best=FMath::Max(best,a->Pace);near=FMath::Min(near,V::Dist2D(a->GetActorLocation(),pos));const V p=a->GetActorLocation();double off=1.e9;for(int i=0;i<Escape.Num();++i)off=FMath::Min(off,FMath::PointDistToSegment(V(p.X,p.Y,0),Escape[i]*V(1,1,0),Escape[(i+1)%Escape.Num()]*V(1,1,0)));wide=FMath::Max(wide,off);far=FMath::Max(far,FMath::Abs(p.Z-GroundZ(p)));}
    least=FMath::Min(least,near);
    if(held==hz*3)shot(2701);
    if(held==hz*7)shot(2702);
    if(held==hz*14)
    {
        int fled=0;double way=0;for(int i=0;i<herd.Num();++i){const double w=V::Dist2D(herd[i]->GetActorLocation(),from[i]);fled+=w>9000.;way+=w/herd.Num();}
        double spread=0;for(const auto& a:herd)spread=FMath::Max(spread,V::Dist2D(a->GetActorLocation(),middle));
        judge(TEXT("Herde flieht ueber die Strecke"),fled>=herd.Num()-3 && best>2100. && wide<4700. && far<30. && least<2600.,FString::Printf(TEXT("geflohen=%d von %d weg=%.0f m tempo=%.0f km/h seitlich=%.0f streuung=%.0f naechstes=%.0f boden=%.0f"),fled,herd.Num(),way*.01,best*.036,wide,spread,least,far));
    }
}
else if(step==3)
{
    // The wind carries the scent to her resting place, the hunter stands still on the track, 45 metres away and too far to be seen.
    if(held==1){Hog.Mind=FSenses();Hog.Alarm=Hog.Told=0.;Hog.Energy=1.;Charge=ECharge::Guard;Pig=Den;Yaw=90.;HogPace=0.;stand(Den+V(4500,0,0),0.);WindTurn=0.;WindTurn=(Den-mark).Rotation().Yaw-WindNow().Rotation().Yaw;}
    if(Hog.Mind.Smells)saw=true;
    if(held%(hz/2)==1)UE_LOG(LogTemp,Display,TEXT("SAVANNE WIND %.1f s d=%.0f winkel=%.2f riecht=%d verdacht=%.2f stimmung=%d reichweite=%.0f hoehe=%.0f"),double(held)/hz,V::Dist(pos,Pig),(Pig-pos).GetSafeNormal2D().Dot(WindNow()),int(Hog.Mind.Smells),Hog.Mind.Suspicion,int(Hog.Mind.Mood),Profile(1).Senses.Smell,pos.Z-Pig.Z);
    if(Hog.Mind.Mood==EMood::Alarm || held==hz*12)judge(TEXT("Katze wittert"),saw && Hog.Mind.Mood==EMood::Alarm,FString::Printf(TEXT("nach %.1f s, riecht=%d sieht=%d abstand=%.0f"),double(held)/hz,int(saw),int(Hog.Mind.Sees),V::Dist2D(pos,Pig)));
}
else if(step==4)
{
    // Running straight away on the open track: she comes closer, leaps, and runs out of breath.
    if(held==1){stand(V(18500,-10500,0),180.);Hog.Mind.Startle(mark);Hog.Energy=1.;Charge=ECharge::Guard;Pig=mark+V(4200,300,0);Pig.Z=GroundZ(Pig);Yaw=180.;HogPace=0.;run();}
    V goal=V(-26000,-10500,0);
    double yaw=(goal-pos).Rotation().Yaw;if(pos.X>6000. && pos.X<15000.)yaw=(V(pos.X-1500.,-12800,0)-pos).Rotation().Yaw;
    look(yaw,200.);
    best=FMath::Max(best,HogPace);const double gap=V::Dist2D(pos,Pig);if(Charge==ECharge::Rush)least=FMath::Min(least,gap);
    if(Charge==ECharge::Hook)sprang=true;if(sprang && Committed)caught=true;
    if(held==hz*4)shot(2703);
    if(sprang && !shot0){shot0=true;shot(2704);}
    if(Winded && !tired){tired=true;begun=double(held)/hz;}
    if(tired || held==hz*22)judge(TEXT("Hetze"),tired && best>2600. && begun>5. && begun<20.,FString::Printf(TEXT("Spitze %.0f km/h, ausser Atem nach %.1f s, engster Abstand %.0f, gesprungen=%d erwischt=%d"),best*.036,begun,least,int(sprang),int(caught)));
}
else if(step==5)
{
    // Standing still is no way out.
    if(held==1){stand(V(16000,-10500,0),0.);Hog.Mind.Startle(mark);Hog.Energy=1.;Winded=false;Charge=ECharge::Guard;Orbit=0.;Pig=mark+V(2600,0,0);Pig.Z=GroundZ(Pig);Yaw=180.;HogPace=0.;}
    if(Charge==ECharge::Hook)sprang=true;if(Notice.StartsWith(TEXT("Umgerissen")))caught=true;
    if(caught || held==hz*12)judge(TEXT("Stehenbleiben wird bestraft"),caught,FString::Printf(TEXT("nach %.1f s gesprungen=%d"),double(held)/hz,int(sprang)));
}
else
{
    UE_LOG(LogTemp,Display,TEXT("SAVANNE RESULT %d von %d hz=%d"),good,total,hz);
    FPlatformMisc::RequestExit(false);
}
