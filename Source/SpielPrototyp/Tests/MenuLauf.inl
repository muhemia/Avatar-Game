// Operates the real menu the way a player does: mouse clicks on the visible words and key presses through Slate. Needs -Reise and a window.
// Choosing a hunter may open another map. The new game mode goes on with the step the old one had reached.
static TWeakObjectPtr<UObject> owner;static int step=0,good=0,wide=0;static float wait=0;static bool asked=false,near=false;
if(owner.Get()==this)return;
owner=this;wait=2.5f;
struct FStep{FString Do;FString Expect;};
static const TArray<FStep> steps={
    {TEXT("klick Einstellungen"),TEXT("seite 2")},
    {TEXT("klick Grafik"),TEXT("stufe")},{TEXT("klick Grafik"),TEXT("stufe")},{TEXT("klick Grafik"),TEXT("stufe")},{TEXT("klick Grafik"),TEXT("stufe 3")},
    {TEXT("klick Bild"),TEXT("fenster wechselt")},{TEXT("klick Bild"),TEXT("fenster wechselt")},
    {TEXT("klick Maus senkrecht"),TEXT("umgekehrt 1")},{TEXT("klick Maus senkrecht"),TEXT("umgekehrt 0")},
    {TEXT("klick Zurück"),TEXT("seite 0")},{TEXT("klick Steuerung"),TEXT("seite 3")},{TEXT("taste Escape"),TEXT("seite 0")},
    {TEXT("klick Mitwirkende"),TEXT("seite 5")},{TEXT("klick Zurück"),TEXT("seite 0")},
    {TEXT("taste Down"),TEXT("seite 0")},{TEXT("taste Enter"),TEXT("seite 3")},{TEXT("taste Escape"),TEXT("seite 0")},
    {TEXT("klick Spiel beginnen"),TEXT("seite 7")},{TEXT("klick Zurück"),TEXT("seite 0")},{TEXT("klick Spiel beginnen"),TEXT("seite 7")},{TEXT("klick Der Rote Ashen"),TEXT("teil 1")},{TEXT("taste Escape"),TEXT("teil 2")},
    {TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Weiterspielen"),TEXT("zu")},
    {TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Einstieg überspringen"),TEXT("teil 3")},
    {TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Jagdbuch"),TEXT("seite 4")},{TEXT("taste Escape"),TEXT("seite 1")},{TEXT("taste Escape"),TEXT("zu")},
    {TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Zum Hauptmenü"),TEXT("teil 0")},
    {TEXT("klick Neues Spiel"),TEXT("seite 6")},{TEXT("klick Nein, zurück"),TEXT("seite 0")},{TEXT("klick Jagdbuch"),TEXT("seite 4")},{TEXT("klick Zurück"),TEXT("seite 0")},
    {TEXT("klick Jäger wählen"),TEXT("seite 7")},{TEXT("klick Der Gelbe Ashen"),TEXT("held 1")},{TEXT("taste Escape"),TEXT("teil 2")},
    {TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Jäger wechseln"),TEXT("seite 7")},{TEXT("klick Die Violette Ashen"),TEXT("held 2")},{TEXT("taste Escape"),TEXT("teil 2")},
    {TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Jäger wechseln"),TEXT("seite 7")},{TEXT("klick Der Rote Ashen"),TEXT("teil 3")},{TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Zum Hauptmenü"),TEXT("teil 0")},
    {TEXT("klick Weiterspielen"),TEXT("teil 3")},{TEXT("taste Escape"),TEXT("seite 1")},{TEXT("klick Zum Hauptmenü"),TEXT("teil 0")},{TEXT("klick Beenden"),TEXT("ende")}};
FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateWeakLambda(this,[this](float dt)
{
    if((wait-=dt)>0.f || step>=steps.Num())return true;
    const FStep& s=steps[step];
    // Like a hand: first move there, then press.
    if(!asked && !near && s.Do.StartsWith(TEXT("klick "))){near=true;wait=.25f;MenuPress(s.Do.Mid(6),true);return true;}
    if(!asked)
    {
        asked=true;wait=s.Do.EndsWith(TEXT("Bild"))?2.f:.7f;wide=GSystemResolution.ResX*10+int(GSystemResolution.WindowMode);
        bool done=true;
        if(s.Expect==TEXT("ende"))UE_LOG(LogTemp,Display,TEXT("MENUE RESULT bestanden=%d von %d, Beenden folgt"),good,steps.Num()-1);
        if(s.Do.StartsWith(TEXT("klick ")))done=MenuPress(s.Do.Mid(6));
        else
        {
            const FKeyEvent e(FKey(*s.Do.Mid(6)),FModifierKeysState(),0,false,0,0);
            FSlateApplication::Get().ProcessKeyDownEvent(e);FSlateApplication::Get().ProcessKeyUpEvent(e);
        }
        if(!done)UE_LOG(LogTemp,Display,TEXT("MENUE FEHLT %s"),*s.Do);
        return true;
    }
    const int page=MenuNow(),part=int(Reise->Part),level=GEngine->GetGameUserSettings()->GetOverallScalabilityLevel(),now=GSystemResolution.ResX*10+int(GSystemResolution.WindowMode);
    bool ok=true;
    if(s.Expect.StartsWith(TEXT("seite")))ok=page==FCString::Atoi(*s.Expect.Mid(6));
    else if(s.Expect.StartsWith(TEXT("teil")))ok=part==FCString::Atoi(*s.Expect.Mid(5)) && (part==0)==(page>=0);
    else if(s.Expect.StartsWith(TEXT("held"))){auto* who=Cast<AGroveRunner>(GetWorld()->GetFirstPlayerController()->GetPawn());ok=who && who->Hero==FCString::Atoi(*s.Expect.Mid(5)) && page<0 && !UGameplayStatics::IsGamePaused(this);}
    else if(s.Expect==TEXT("zu"))ok=page<0 && !UGameplayStatics::IsGamePaused(this);
    else if(s.Expect==TEXT("stufe 3"))ok=level==3;
    else if(s.Expect==TEXT("fenster wechselt"))ok=now!=wide;
    else if(s.Expect.StartsWith(TEXT("umgekehrt")))ok=int(InvertLook)==FCString::Atoi(*s.Expect.Mid(10));
    good+=ok;
    UE_LOG(LogTemp,Display,TEXT("MENUE %s %s -> %s (seite=%d teil=%d stufe=%d bild=%dx%d modus=%d)"),ok?TEXT("ok"):TEXT("FALSCH"),*s.Do,*s.Expect,page,part,level,GSystemResolution.ResX,GSystemResolution.ResY,int(GSystemResolution.WindowMode));
    ++step;asked=near=false;wait=.25f;
    return true;
}));
