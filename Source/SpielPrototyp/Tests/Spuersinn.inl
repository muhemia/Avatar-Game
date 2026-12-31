// Stalking as a switch and the sense on Z, only by keys. One line per case. Works on every map.
static const int hz=FMath::RoundToInt(1./dt);
static int step=0,since=0,good=0,total=0,near0=0;static double top=0,low=0;static bool seen=false,odd=false;static TWeakObjectPtr<AGroveTier> guest;static V mark;
const int held=frame-since;
auto next=[&]{++step;since=frame;top=low=0;seen=odd=false;};
auto judge=[&](const TCHAR* name,bool ok,const FString& more){++total;good+=ok;UE_LOG(LogTemp,Display,TEXT("SPUER %s %s %s"),ok?TEXT("OK"):TEXT("FALSCH"),name,*more);next();};
auto tap=[&](FKey k,int when){if(held==when)key(k,true);if(held==when+2)key(k,false);};
const double pace=runner->GetVelocity().Size2D();
// A new kind of animal that no list knows.
auto lit=[&](const AGroveSpuer::FMal& a){int n=0;for(const auto& p:a.Leib)n+=p.IsValid() && p->GetOverlayMaterial();return n;};
if(frame<30)return;
if(step==0){if(!guest.IsValid()){guest=GetWorld()->SpawnActor<AGroveTier>(pos+V(0,900,0),FRotator::ZeroRotator);mark=pos;}if(held>hz)next();}
else if(step==1)
{
    // One tap, then hands off the key.
    tap(EKeys::LeftControl,1);if(held==hz/2)key(EKeys::W,true);
    if(held>hz)top=FMath::Max(top,pace);
    if(held==2*hz)judge(TEXT("Strg einmal, bleibt geduckt"),runner->Sneaking && top>120. && top<195.,FString::Printf(TEXT("tempo=%.0f laut=%.0f"),top,runner->StepNoise));
}
else if(step==2)
{
    if(held==1)key(EKeys::LeftShift,true);
    if(held>hz/2)top=FMath::Max(top,pace);
    if(held==hz*5/4)judge(TEXT("Shift schleicht schneller"),runner->Sneaking && top>250. && top<335.,FString::Printf(TEXT("tempo=%.0f laut=%.0f"),top,runner->StepNoise));
}
else if(step==3)
{
    if(held==1)key(EKeys::LeftShift,false);
    if(held==hz)judge(TEXT("Ohne Shift wieder langsam"),runner->Sneaking && pace<195.,FString::Printf(TEXT("tempo=%.0f"),pace));
}
else if(step==4)
{
    tap(EKeys::LeftControl,1);
    if(held==hz)judge(TEXT("Strg noch einmal, steht auf"),!runner->Sneaking && !runner->IsCrouched() && pace>200.,FString::Printf(TEXT("tempo=%.0f"),pace));
}
else if(step==5)
{
    if(held==1)key(EKeys::W,false);
    tap(EKeys::LeftControl,hz/2);if(held==hz)seen=runner->Sneaking;tap(EKeys::SpaceBar,hz+4);odd|=held>hz+4 && move->IsFalling();
    if(held==hz*3)judge(TEXT("Sprung beendet das Schleichen"),seen && odd && !runner->Stealth && !runner->IsCrouched(),FString());
}
else if(step==6)
{
    if(held==1){runner->SetActorLocation(mark,false,nullptr,ETeleportType::TeleportPhysics);guest->SetActorLocation(mark+V(0,900,0));}
    if(held==5)
    {
        near0=0;for(TActorIterator<AGroveTier> it(GetWorld());it;++it)near0+=!it->IsHidden() && V::Dist(pos,it->GetActorLocation()+V(0,0,it->Eye+45.))<=AGroveSpuer::Reichweite;
        for(int i=0;i<3;++i)near0+=Anwesend(i) && V::Dist(pos,AimPoint(i))<=AGroveSpuer::Reichweite;
        for(const auto& t:Herd)if(t.IsValid())odd|=t->Mind.Mood==EMood::Alarm;
    }
    tap(EKeys::Z,6);
    if(held>8)for(const auto& a:Spuer->Male)seen|=a.Tier==guest;
    // Counted at once: a marmot may slip into its burrow while it is marked.
    if(held==8)top=Spuer->Male.Num();
    if(held==hz/8+8)shot(3901);
    if(held==hz/2)shot(3902);
    if(held==hz*2)
    {
        shot(3903);int full=0,bodies=0;for(const auto& a:Spuer->Male){full+=a.Kraft>.95;bodies+=lit(a)>0;}
        judge(TEXT("Puls markiert jedes Tier, auch neue"),seen && near0>1 && int(top)==near0 && full==Spuer->Male.Num() && full>1 && bodies>=full-1,FString::Printf(TEXT("im_umkreis=%d markiert=%d voll=%d leuchtend=%d"),near0,int(top),full,bodies));
    }
}
else if(step==7)
{
    // Pressed again while the marks still stand: nothing starts anew.
    const int before=Spuer->Genutzt;static int used=0;if(held==1)used=before;tap(EKeys::Z,2);
    if(held==10)judge(TEXT("Kein zweiter Puls dazwischen"),before==used,FString());
}
else if(step==8)
{
    // The mark stays for 3 to 4 seconds and then fades instead of vanishing.
    for(const auto& a:Spuer->Male)if(a.Tier==guest)
    {
        if(a.Kraft>.95)top=Spuer->Alter;
        if(a.Kraft>.1 && a.Kraft<.9)seen=true;
        if(a.Kraft>0.)low=Spuer->Alter;
    }
    if(Spuer->Alter>4.3 && !odd){odd=true;shot(3904);}
    if(Spuer->Alter>5.5 || held>hz*8)judge(TEXT("Markierung haelt und blendet aus"),top>3. && top<4.2 && seen && low-top>.8,FString::Printf(TEXT("voll_bis=%.2f sichtbar_bis=%.2f"),top,low));
}
else if(step==9)
{
    if(Spuer->Alter>6.5)
    {
        int left=0;for(TActorIterator<AGroveTier> it(GetWorld());it;++it){TInlineComponentArray<UMeshComponent*> parts(*it);for(auto* p:parts)left+=p->GetOverlayMaterial() || p->bRenderCustomDepth;}
        for(int i=0;i<3;++i)if(auto* p=Koerper(i))left+=p->GetOverlayMaterial() || p->bRenderCustomDepth;
        judge(TEXT("Danach ist alles wie vorher"),!left && !Spuer->Male.Num(),FString::Printf(TEXT("reste=%d"),left));
    }
}
else if(step==10)
{
    // Right after a pulse one of the marked animals disappears from the level.
    tap(EKeys::Z,2);if(held==hz/2 && guest.IsValid())guest->Destroy();
    if(held==hz){for(const auto& a:Spuer->Male)odd|=a.Beute==INDEX_NONE && !a.Tier.IsValid();judge(TEXT("Verschwundenes Tier"),Spuer->Male.Num()>0 && !odd,FString::Printf(TEXT("markiert=%d"),Spuer->Male.Num()));}
}
else if(step==11)
{
    // Far above everything: no mark, but a word.
    if(held==1){runner->SetActorLocation(mark+V(0,0,60000),false,nullptr,ETeleportType::TeleportPhysics);runner->GetCharacterMovement()->Velocity=V::ZeroVector;}
    if(held<8*hz){runner->SetActorLocation(mark+V(0,0,60000),false,nullptr,ETeleportType::TeleportPhysics);runner->GetCharacterMovement()->Velocity=V::ZeroVector;}
    tap(EKeys::Z,7*hz);
    if(held==7*hz+8)judge(TEXT("Nichts im Umkreis"),!Spuer->Male.Num() && Notice.StartsWith(TEXT("Kein Tier")) && NoticeTime>0.,Notice);
}
else if(step==12)
{
    // Off and on again after a restart: nobody stays crouched by accident.
    if(held==1)runner->SetActorLocation(mark,false,nullptr,ETeleportType::TeleportPhysics);
    tap(EKeys::LeftControl,hz);if(held==2*hz)seen=runner->Stealth;tap(EKeys::R,2*hz+2);
    if(held==3*hz)judge(TEXT("Neustart steht aufrecht"),seen && !runner->Stealth && !runner->IsCrouched(),FString());
}
else {UE_LOG(LogTemp,Display,TEXT("SPUER RESULT %d von %d hz=%d"),good,total,hz);FPlatformMisc::RequestExit(false);}
