#include "GroveGameMode.h"
#include "GroveKlang.h"
#include "GroveReise.h"
#include "GroveRunner.h"
#include "GroveHeld.h"
#include "GroveBiom.h"
#include "Engine/Texture2D.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SScaleBox.h"
#include "GroveMovement.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "UnrealEngine.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Components/AudioComponent.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Misc/ConfigCacheIni.h"
#include "Containers/Ticker.h"

namespace {
const TCHAR* Keys[]={TEXT("Master"),TEXT("Forest"),TEXT("Feet"),TEXT("Fx"),TEXT("Music")};
const TCHAR* Klangteil=TEXT("Mondhain.Klang");
const TCHAR* Handteil=TEXT("Mondhain.Steuerung");
const TCHAR* Bildteil=TEXT("Mondhain.Bild");
const FLinearColor Amber(.98f,.59f,.22f),Pale(.9f,.89f,.82f),Mist(.44f,.81f,.76f),Dim(.50f,.55f,.58f);
FSlateFontInfo Type(const TCHAR* face,int size,int spacing=0)
{
    FSlateFontInfo font=FCoreStyle::GetDefaultFontStyle(face,size);
    font.LetterSpacing=spacing;return font;
}
// Soft night shade behind the texts, dark on the left and open to the right.
class SNightShade final : public SLeafWidget
{
    float Reach=.6f,Depth=.9f;
public:
    SLATE_BEGIN_ARGS(SNightShade):_Reach(.6f),_Depth(.9f){} SLATE_ARGUMENT(float,Reach) SLATE_ARGUMENT(float,Depth) SLATE_END_ARGS()
    void Construct(const FArguments& a){Reach=a._Reach;Depth=a._Depth;SetVisibility(EVisibility::HitTestInvisible);}
    FVector2D ComputeDesiredSize(float) const override{return FVector2D(8,8);}
    int32 OnPaint(const FPaintArgs&,const FGeometry& g,const FSlateRect&,FSlateWindowElementList& out,int32 layer,const FWidgetStyle&,bool) const override
    {
        const FVector2D size=g.GetLocalSize();
        TArray<FSlateGradientStop> stops;
        for(int i=0;i<=8;++i)
        {
            const float u=i/8.f;
            stops.Add(FSlateGradientStop(FVector2D(size.X*Reach*u,0),FLinearColor(.003f,.009f,.02f,Depth*(1.f-FMath::SmoothStep(0.f,1.f,u)))));
        }
        stops.Add(FSlateGradientStop(FVector2D(size.X,0),FLinearColor(.003f,.009f,.02f,0.f)));
        FSlateDrawElement::MakeGradient(out,layer,g.ToPaintGeometry(),stops,Orient_Vertical,ESlateDrawEffect::None);
        return layer;
    }
};

class SMondhainMenu final : public SCompoundWidget
{
public:
    enum class EPage{Title,Pause,Sound,Controls,Book,Credits,Fresh,Heroes};
    SLATE_BEGIN_ARGS(SMondhainMenu){} SLATE_END_ARGS()
    bool SupportsKeyboardFocus() const override{return true;}
    void Construct(const FArguments&,AGroveGameMode* game,bool title)
    {
        Owner=game;Root=title?EPage::Title:EPage::Pause;
        ChildSlot
        [
            SNew(SOverlay)
            +SOverlay::Slot()[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.003f,.009f,.02f,title?.10f:.42f))]
            +SOverlay::Slot()[SNew(SNightShade).Reach(title?.66f:.80f).Depth(title?.93f:.90f)]
            +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)
            [SNew(SDPIScaler).DPIScale_Static(&SMondhainMenu::Zoom)[SAssignNew(Body,SBox).Padding(FMargin(76,0,40,0)).VAlign(VAlign_Center)]]
        ];
        Open(Root);
    }
    FReply OnPreviewKeyDown(const FGeometry& geometry,const FKeyEvent& key) override
    {
        if(key.GetKey()==EKeys::Escape && !key.IsRepeat()){Back();return FReply::Handled();}
        return FReply::Unhandled();
    }
    // Keeps arrow keys working after a click into the empty picture.
    FReply OnMouseButtonDown(const FGeometry&,const FPointerEvent&) override{return First.IsValid()?FReply::Handled().SetUserFocus(First.ToSharedRef()):FReply::Handled();}
    TSharedPtr<SWidget> First;
    EPage Page=EPage::Title;
    FVector2D Rested=FVector2D::ZeroVector;
    void Open(EPage page)
    {
        Page=page;First.Reset();Rested=FSlateApplication::Get().GetCursorPos();
        auto rows=SNew(SVerticalBox);Rows=&rows.Get();
        switch(page)
        {
        case EPage::Title:Title();break;
        case EPage::Pause:Pause();break;
        case EPage::Sound:Sound();break;
        case EPage::Controls:Controls();break;
        case EPage::Book:Book();break;
        case EPage::Credits:Credits();break;
        case EPage::Fresh:Fresh();break;
        case EPage::Heroes:Heroes();break;
        }
        Body->SetContent(rows);
        if(First.IsValid() && HasFocusedDescendants())FSlateApplication::Get().SetKeyboardFocus(First);
        else if(First.IsValid() && Shown)FSlateApplication::Get().SetKeyboardFocus(First);
        Shown=true;
    }

private:
    FSlateBrush Pictures[Held::Zahl];
    TWeakObjectPtr<AGroveGameMode> Owner;
    TSharedPtr<SBox> Body;
    SVerticalBox* Rows=nullptr;
    EPage Root=EPage::Title;
    bool Shown=false;
    static const FSlateBrush* White(){return FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));}
    static float Zoom()
    {
        FVector2D size(1280,720);
        if(GEngine && GEngine->GameViewport)GEngine->GameViewport->GetViewportSize(size);
        return float(FMath::Clamp(FMath::Min(size.X/1320.,size.Y/742.),.6,4.));
    }
    UGroveReise* Story() const {return Owner.IsValid()?Owner->Reise.Get():nullptr;}
    AGroveRunner* Runner() const {auto* pc=Owner.IsValid()?Owner->GetWorld()->GetFirstPlayerController():nullptr;return pc?Cast<AGroveRunner>(pc->GetPawn()):nullptr;}
    void Ping(const TCHAR* name) const {if(Owner.IsValid())Owner->Klang->Play(name,1.,1.,UGroveKlang::Fx);}
    void Back()
    {
        if(Page!=Root){Ping(TEXT("Ui_Klick"));Open(Root);return;}
        if(Root==EPage::Pause && Owner.IsValid())Owner->Resume();
    }
    TSharedRef<STextBlock> Label(const FString& text,const FSlateFontInfo& font,FLinearColor tint) const
    {
        return SNew(STextBlock).Text(FText::FromString(text)).Font(font).ColorAndOpacity(tint).ShadowOffset(FVector2D(1,1)).ShadowColorAndOpacity(FLinearColor(0,0,0,.65f));
    }
    void Row(TSharedRef<SWidget> widget,FMargin pad=FMargin(0)){Rows->AddSlot().AutoHeight().Padding(pad)[widget];}
    void Head(const TCHAR* small,const TCHAR* big)
    {
        Row(Label(small,Type(TEXT("Regular"),12,420),Amber),FMargin(26,0,0,6));
        Row(Label(big,Type(TEXT("Light"),38,30),Pale),FMargin(24,0,0,26));
    }
    // A line of text with a small diamond that lights up under mouse or keyboard.
    void Choice(const FString& text,TFunction<void()> action,const FString& note=FString(),TFunction<FString()> value=nullptr)
    {
        TSharedPtr<SButton> button;
        TWeakPtr<SMondhainMenu> self=SharedThis(this);
        SAssignNew(button,SButton).ButtonStyle(FCoreStyle::Get(),"NoBorder").ContentPadding(FMargin(0,7))
            .OnClicked_Lambda([self,action]
            {
                auto keep=self.Pin();
                if(keep){keep->Ping(TEXT("Ui_Klick"));action();}
                return FReply::Handled();
            });
        TWeakPtr<SButton> weak=button;
        // The mouse takes the keyboard mark along, so only one line is ever lit. A mouse at rest does not count when a new page appears below it.
        button->SetOnHovered(FSimpleDelegate::CreateLambda([self,weak]{auto keep=self.Pin();auto b=weak.Pin();if(keep && b && !FSlateApplication::Get().GetCursorPos().Equals(keep->Rested,1.)){keep->Ping(TEXT("Ui_Wahl"));FSlateApplication::Get().SetKeyboardFocus(b);}}));
        auto lit=[weak]{auto b=weak.Pin();return b && b->HasKeyboardFocus();};
        button->SetContent(
            SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(26)
                [SNew(STextBlock).Text(FText::FromString(TEXT("◆"))).Font(Type(TEXT("Regular"),14)).ColorAndOpacity_Lambda([lit]{return FSlateColor(Amber.CopyWithNewOpacity(lit()?1.f:0.f));})]]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [SNew(STextBlock).Text(FText::FromString(text)).Font(Type(TEXT("Regular"),19,20)).ShadowOffset(FVector2D(1,1)).ShadowColorAndOpacity(FLinearColor(0,0,0,.7f))
                .ColorAndOpacity_Lambda([lit]{return FSlateColor(lit()?Amber:Pale);})]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(18,2,0,0)
            [SNew(STextBlock).Font(Type(TEXT("Regular"),13)).ColorAndOpacity(value?Mist:Dim).ShadowOffset(FVector2D(1,1)).ShadowColorAndOpacity(FLinearColor(0,0,0,.7f))
                .Text_Lambda([note,value]{return FText::FromString(value?value():note);})]);
        Row(button.ToSharedRef());
        if(!First.IsValid())First=button;
    }
    void Bar(const TCHAR* name,TFunction<float()> get,TFunction<void(float)> set,TFunction<FString()> show)
    {
        Row(SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(232)[Label(name,Type(TEXT("Regular"),15),Pale)]]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(300)
                [SNew(SSlider).SliderBarColor(FLinearColor(.16f,.27f,.3f)).SliderHandleColor(Amber).StepSize(.05f).Value_Lambda([get]{return get();}).OnValueChanged_Lambda([set](float v){set(v);})]]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(18,0,0,0)
            [SNew(STextBlock).Font(Type(TEXT("Regular"),14)).ColorAndOpacity(Mist).Text_Lambda([show]{return FText::FromString(show());})],FMargin(26,5,0,5));
    }
    void Space(float h){Rows->AddSlot().AutoHeight()[SNew(SBox).HeightOverride(h)];}

    FString Untertitel() const
    {
        const FString map=Owner.IsValid()?Owner->GetWorld()->GetMapName():FString();
        return map.EndsWith(TEXT("Wueste"))?TEXT("DIE JAGD IN DER GLUTSENKE"):map.EndsWith(TEXT("Violettgrat"))?TEXT("DIE JAGD AM VIOLETTGRAT"):TEXT("DIE JAGD IM LEUCHTWALD");
    }
    void Title()
    {
        auto* story=Story();
        Row(Label(TEXT("M O N D H A I N"),Type(TEXT("Light"),62,60),Pale),FMargin(22,0,0,0));
        Row(Label(Untertitel(),Type(TEXT("Regular"),13,520),Amber),FMargin(28,4,0,46));
        if(story && story->CanContinue())
        {
            const auto* s=story->Save.Get();
            const FString where=!s->Taught?FString::Printf(TEXT("Einstieg, Schritt %d von %d"),s->Lesson+1,story->LessonCount()):s->Ended?FString(TEXT("Freie Jagd")):FString::Printf(TEXT("%d von 3 Tieren geborgen"),story->Done());
            Choice(TEXT("Weiterspielen"),[this]{auto* g=Owner.Get();g->CloseMenu();g->Reise->Continue();},where);
            Choice(TEXT("Jäger wählen"),[this]{Open(EPage::Heroes);},Held::Of(Owner->Hero).Name);
            Choice(TEXT("Neues Spiel"),[this]{Open(EPage::Fresh);});
            Choice(TEXT("Jagdbuch"),[this]{Open(EPage::Book);});
        }
        else Choice(TEXT("Spiel beginnen"),[this]{Open(EPage::Heroes);},TEXT("Drei Jäger stehen zur Wahl"));
        Choice(TEXT("Steuerung"),[this]{Open(EPage::Controls);});
        Choice(TEXT("Einstellungen"),[this]{Open(EPage::Sound);});
        Choice(TEXT("Mitwirkende"),[this]{Open(EPage::Credits);});
        Choice(TEXT("Beenden"),[this]{Quit();});
    }
    void Quit() const
    {
        auto* g=Owner.Get();if(!g)return;
        if(g->Reise)g->Reise->Keep();
        g->SaveSettings();
        UKismetSystemLibrary::QuitGame(g,g->GetWorld()->GetFirstPlayerController(),EQuitPreference::Quit,false);
    }
    void Pause()
    {
        auto* story=Story();
        Head(TEXT("MONDHAIN"),TEXT("Pause"));
        Choice(TEXT("Weiterspielen"),[this]{Owner->Resume();},TEXT("Esc"));
        if(story && story->Teaching())
        {
            Choice(TEXT("Schritt wiederholen"),[this]{auto* g=Owner.Get();g->Resume();g->Reise->Return();},TEXT("R"));
            Choice(TEXT("Einstieg überspringen"),[this]{auto* g=Owner.Get();g->Resume();g->Reise->SkipLessons();},TEXT("Direkt zur Jagd"));
        }
        else if(story)Choice(TEXT("Jagdbuch"),[this]{Open(EPage::Book);});
        if(story)Choice(TEXT("Jäger wechseln"),[this]{Open(EPage::Heroes);},Held::Of(Owner->Hero).Name);
        Choice(TEXT("Steuerung"),[this]{Open(EPage::Controls);});
        Choice(TEXT("Einstellungen"),[this]{Open(EPage::Sound);});
        if(story)Choice(TEXT("Zum Hauptmenü"),[this]{auto* g=Owner.Get();g->Resume();g->Reise->ToTitle();},TEXT("Der Fortschritt wird gespeichert"));
        else Choice(TEXT("Beenden"),[this]{Quit();});
    }
    void Fresh()
    {
        Head(TEXT("NEUES SPIEL"),TEXT("Von vorn beginnen?"));
        Row(Label(TEXT("Der bisherige Fortschritt und das Jagdbuch dieses Jägers werden dabei gelöscht."),Type(TEXT("Regular"),15),Pale),FMargin(26,0,0,24));
        Choice(TEXT("Nein, zurück"),[this]{Open(EPage::Title);});
        Choice(TEXT("Ja, neu beginnen"),[this]{auto* g=Owner.Get();g->CloseMenu();g->Reise->NewGame();});
    }
    // Three pictures side by side. The one under the mouse or the arrow keys lights up, grows and tells about itself.
    void Heroes()
    {
        Head(TEXT("MONDHAIN"),TEXT("Wähle deinen Jäger"));
        auto cards=SNew(SHorizontalBox);
        TWeakPtr<SMondhainMenu> self=SharedThis(this);
        const FLinearColor tints[]={FLinearColor(.92f,.20f,.12f),FLinearColor(.98f,.66f,.10f),FLinearColor(.66f,.42f,.95f)};
        for(int i=0;i<Held::Zahl;++i)
        {
            const auto& hero=Held::Of(i);
            auto* picture=Owner.IsValid() && Owner->HeldBilder.IsValidIndex(i)?Owner->HeldBilder[i].Get():nullptr;
            Pictures[i]=FSlateBrush();
            if(picture){Pictures[i].SetResourceObject(picture);Pictures[i].ImageSize=FVector2D(picture->GetSizeX(),picture->GetSizeY());}
            else Pictures[i]=*White();
            TSharedPtr<SButton> button;
            SAssignNew(button,SButton).ButtonStyle(FCoreStyle::Get(),"NoBorder").ContentPadding(FMargin(0)).OnClicked_Lambda([self,i]
            {
                if(auto keep=self.Pin();keep && keep->Owner.IsValid())
                {
                    keep->Ping(TEXT("Ui_Klick"));
                    auto* g=keep->Owner.Get();
                    // Resume also ends the pause when the page was opened from there.
                    g->Resume();g->Reise->Choose(i);
                }
                return FReply::Handled();
            });
            TWeakPtr<SButton> weak=button;
            button->SetOnHovered(FSimpleDelegate::CreateLambda([self,weak]{auto keep=self.Pin();auto b=weak.Pin();if(keep && b && !FSlateApplication::Get().GetCursorPos().Equals(keep->Rested,1.)){keep->Ping(TEXT("Ui_Wahl"));FSlateApplication::Get().SetKeyboardFocus(b);}}));
            auto lit=[weak]{auto b=weak.Pin();return b && b->HasKeyboardFocus();};
            // Glides towards its goal, so the change between the three feels like one movement.
            auto glow=MakeShared<float>(0.f);
            auto move=[lit,glow]{*glow=FMath::FInterpTo(*glow,lit()?1.f:0.f,FMath::Min(.05f,float(FApp::GetDeltaTime())),9.f);return *glow;};
            const FLinearColor tint=tints[i];
            button->SetContent(
                SNew(SBox).WidthOverride_Lambda([move]{return FOptionalSize(300.f+44.f*move());}).HeightOverride_Lambda([glow]{return FOptionalSize(400.f+44.f* *glow);})
                [
                    SNew(SOverlay)
                    +SOverlay::Slot()[SNew(SBorder).BorderImage(White()).BorderBackgroundColor_Lambda([glow,tint]{return FSlateColor(FMath::Lerp(FLinearColor(.02f,.03f,.05f,.8f),tint.CopyWithNewOpacity(.95f),*glow));})]
                    +SOverlay::Slot().Padding(2)
                    [SNew(SScaleBox).Stretch(EStretch::ScaleToFill).Clipping(EWidgetClipping::ClipToBounds)[SNew(SImage).Image(&Pictures[i])
                        .ColorAndOpacity_Lambda([glow]{const float g=.30f+.70f* *glow;return FSlateColor(FLinearColor(g,g,g,1.f));})]]
                    +SOverlay::Slot().VAlign(VAlign_Bottom).Padding(2)
                    [SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.003f,.009f,.02f,.74f)).Padding(FMargin(14,8,10,9))
                    [
                        SNew(SVerticalBox)
                        +SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Text(FText::FromString(hero.Name)).Font(Type(TEXT("Regular"),18,20)).ColorAndOpacity_Lambda([lit]{return FSlateColor(lit()?Amber:Pale);})]
                        +SVerticalBox::Slot().AutoHeight().Padding(0,2,0,0)[SNew(STextBlock).Text(FText::FromString(hero.Rolle)).Font(Type(TEXT("Regular"),12,60)).ColorAndOpacity(Mist)]
                    ]]
                ]);
            cards->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(i?18:0,0,0,0)[button.ToSharedRef()];
            Cards[i]=button;
            if(!First.IsValid() || (Owner.IsValid() && Owner->Hero==i))First=button;
        }
        Row(SNew(SBox).HeightOverride(446).VAlign(VAlign_Center)[cards],FMargin(26,0,0,14));
        // What the lit one can do and how far he has come.
        TArray<FString> far;
        for(int i=0;i<Held::Zahl;++i)far.Add(Story()?Story()->Progress(i):FString());
        auto now=[self]{int at=0;if(auto keep=self.Pin()){at=keep->Lit;for(int i=0;i<Held::Zahl;++i)if(auto b=keep->Cards[i].Pin();b && b->HasKeyboardFocus())at=i;keep->Lit=at;}return at;};
        Lit=Owner.IsValid()?Owner->Hero:0;
        Row(SNew(SBox).HeightOverride(48)[SNew(STextBlock).Font(Type(TEXT("Regular"),15)).ColorAndOpacity(Pale).ShadowOffset(FVector2D(1,1)).ShadowColorAndOpacity(FLinearColor(0,0,0,.7f)).Text_Lambda([now]{return FText::FromString(Held::Of(now()).Text);})],FMargin(26,0,0,4));
        Row(SNew(STextBlock).Font(Type(TEXT("Regular"),14)).ColorAndOpacity(Mist).Text_Lambda([now,far]{return FText::FromString(far[now()]);}),FMargin(26,0,0,8));
        Choice(TEXT("Zurück"),[this]{Back();},TEXT("Esc"));
    }
    TWeakPtr<SButton> Cards[Held::Zahl];
    int Lit=0;
    void Sound()
    {
        Head(TEXT("MONDHAIN"),TEXT("Einstellungen"));
        const TCHAR* names[]={TEXT("Gesamt"),TEXT("Wald & Tiere"),TEXT("Schritte & Rutschen"),TEXT("Waffen & Wind"),TEXT("Musik")};
        for(int i:{0,4,1,2,3})Bar(names[i],[this,i]{return Owner.IsValid()?Owner->Volume[i]:0.f;},[this,i](float v){if(Owner.IsValid())Owner->SetVolume(i,v);},
            [this,i]{return FString::Printf(TEXT("%d %%"),Owner.IsValid()?FMath::RoundToInt(Owner->Volume[i]*100):0);});
        Space(12);
        Bar(TEXT("Maus"),[this]{auto* r=Runner();return r?float((r->LookScale-.5)/7.5):0.f;},[this](float v){if(auto* r=Runner())r->LookScale=FMath::GridSnap(.5+7.5*v,.25);},
            [this]{auto* r=Runner();return FString::Printf(TEXT("%.2f×"),r?r->LookScale:1.);});
        Space(8);
        Choice(TEXT("Maus senkrecht"),[this]{Owner->InvertLook=!Owner->InvertLook;},FString(),[this]{return FString(Owner.IsValid() && Owner->InvertLook?TEXT("umgekehrt"):TEXT("normal"));});
        Choice(TEXT("Bild"),[]
        {
            // One frame later: a window that changes its size in the middle of a click swallows the next one.
            FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float)
            {
                if(auto* s=GEngine?GEngine->GetGameUserSettings():nullptr)
                {
                    // Settings of an unknown version are thrown away here. That must happen before the new values go in.
                    s->ValidateSettings();
                    const bool full=GSystemResolution.WindowMode!=EWindowMode::Windowed;
                    s->SetFullscreenMode(full?EWindowMode::Windowed:EWindowMode::WindowedFullscreen);
                    s->SetScreenResolution(full?FIntPoint(1280,720):s->GetDesktopResolution());
                    s->ApplyResolutionSettings(false);s->SaveSettings();
                }
                return false;
            }));
        },FString(),[]{return FString(GSystemResolution.WindowMode!=EWindowMode::Windowed?TEXT("Vollbild"):TEXT("Fenster"));});
        Choice(TEXT("Grafik"),[]
        {
            if(auto* s=GEngine->GetGameUserSettings())
            {
                const int now=s->GetOverallScalabilityLevel();
                s->SetOverallScalabilityLevel(now<0?3:(now+3)%4);
                s->ApplyNonResolutionSettings();s->SaveSettings();
            }
        },FString(),[]{auto* s=GEngine->GetGameUserSettings();const int q=s?s->GetOverallScalabilityLevel():3;const TCHAR* n[]={TEXT("niedrig"),TEXT("mittel"),TEXT("hoch"),TEXT("sehr hoch")};return FString(q>=0 && q<4?n[q]:TEXT("Standard"));});
        Space(10);
        Choice(TEXT("Zurück"),[this]{Back();},TEXT("Esc"));
    }
    void Pairs(TArray<TPair<FString,FString>> list,float left=260)
    {
        for(const auto& p:list)
            Row(SNew(SHorizontalBox)
                +SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(left)[Label(p.Key,Type(TEXT("Regular"),15),Amber)]]
                +SHorizontalBox::Slot().AutoWidth()[Label(p.Value,Type(TEXT("Regular"),15),Pale)],FMargin(26,3,0,3));
    }
    void Controls()
    {
        Head(TEXT("MONDHAIN"),TEXT("Steuerung"));
        Pairs({{TEXT("W A S D"),TEXT("Gehen")},{TEXT("Shift"),TEXT("Rennen, an Wänden weiterlaufen")},{TEXT("Leertaste"),TEXT("Springen, in der Luft noch einmal, beim Klettern nach oben")},
            {TEXT("C"),TEXT("Rutschen, unter Hindernisse ducken, loslassen")},{TEXT("Strg links"),TEXT("Schleichen an und aus, mit Shift schneller")},{TEXT("Q"),Owner->Hero==Held::Violett?TEXT("Klettern. Am Berg reicht W gegen den Fels"):TEXT("Klettern, Kante greifen")},{TEXT("E"),TEXT("Liane greifen, Tier bergen")},
            {TEXT("Maus rechts"),TEXT("Zielen mit Zeitlupe")},{TEXT("Maus links"),Owner->Hero==Held::Violett?TEXT("Klicken: Hieb. Halten und loslassen: Sichelsprung"):Owner->Hero==Held::Gelb?TEXT("Speer ausholen, loslassen zum Werfen"):TEXT("Bogen spannen, loslassen zum Schießen")},{TEXT("J"),TEXT("Tier wählen")},{TEXT("Z"),TEXT("Spürsinn, markiert alle Tiere im Umkreis")},{TEXT("O"),TEXT("Ortung, zeigt die Richtung zum Tier")},
            {TEXT("R"),TEXT("Neu starten, im Einstieg den Schritt wiederholen")},{TEXT("M"),TEXT("Laufgefühl: Dynamisch, Schwer, Direkt")},{TEXT("1 bis 4"),TEXT("Farben des Jägers")},{TEXT("H und T"),TEXT("Hilfe und Messwerte einblenden")}},190);
        Space(20);
        Choice(TEXT("Zurück"),[this]{Back();},TEXT("Esc"));
    }
    void Book()
    {
        Head(TEXT("MONDHAIN"),TEXT("Jagdbuch"));
        const auto* s=Story()?Story()->Save.Get():nullptr;
        const auto& biom=Biom::Of(Owner->GetWorld());
        if(s)for(int i=0;i<3;++i)
        {
            const bool known=s->Taken[i]>0;
            Row(Label(FString::Printf(TEXT("%s   %s"),known?TEXT("◆"):TEXT("◇"),biom.Tier[i].Name),Type(TEXT("Regular"),19),known?Amber:Pale),FMargin(26,6,0,0));
            Row(Label(biom.Tier[i].Notiz,Type(TEXT("Regular"),13),Dim),FMargin(54,2,0,0));
            Row(Label(known?FString::Printf(TEXT("%d-mal geborgen   ·   schnellste Jagd %s"),s->Taken[i],*UGroveReise::Clock(s->Best[i])):FString(TEXT("Noch nicht geborgen")),Type(TEXT("Regular"),13),known?Mist:Dim),FMargin(54,2,0,10));
        }
        if(s)
        {
            FString line;
            for(const auto& a:biom.Weitere)if(a.Key){const int32* n=s->Weitere.Find(a.Key);line+=FString::Printf(TEXT("%s%s %d"),line.IsEmpty()?TEXT(""):TEXT("     "),a.Name,n?*n:0);}
            Row(Label(biom.WeitereTitel,Type(TEXT("Regular"),16),Pale),FMargin(26,4,0,0));
            Row(Label(line,Type(TEXT("Regular"),13),Mist),FMargin(54,2,0,8));
        }
        if(s)Row(Label(FString::Printf(TEXT("Spielzeit %s     Weg %.1f km     %d %s, %d Treffer     %d entkommen"),*UGroveReise::Clock(s->Seconds),s->Metres*.001,s->Shots,Held::Of(Owner->Hero).Schuss,s->Hits,s->Escaped),Type(TEXT("Regular"),13),Pale),FMargin(26,10,0,22));
        Choice(TEXT("Zurück"),[this]{Back();},TEXT("Esc"));
    }
    void Credits()
    {
        Head(TEXT("MONDHAIN"),TEXT("Mitwirkende"));
        Pairs({{TEXT("Idee und Leitung"),TEXT("DeinVater")},{TEXT("Umsetzung"),TEXT("Claude")},{TEXT("Musik, Klang, Tiere"),TEXT("Eigene Arbeit für dieses Spiel")},
            {TEXT("Bewegungsclips"),TEXT("Universal Animation Library von Quaternius, CC0")},{TEXT("Pflanzen und Texturen"),TEXT("Poly Haven, CC0, für Mondhain überarbeitet")},
            {TEXT("Figur"),TEXT("Grundform aus MetaHuman, Epic Games")},{TEXT("Technik"),TEXT("Unreal Engine 5.9, Blender 5.3")}});
        Space(24);
        Choice(TEXT("Zurück"),[this]{Back();},TEXT("Esc"));
    }
};
}
void AGroveGameMode::SetVolume(int32 index,float value)
{
    Volume[index]=FMath::Clamp(value,0.f,1.f);
    if(ForestLoop)ForestLoop->SetVolumeMultiplier(Volume[0]*Volume[1]);
    // Audible at once, also while the game stands still.
    Klang->Conduct(0.);
}
void AGroveGameMode::LoadVolume()
{
    for(int i=0;i<5;i++)
    {
        float v;
        if(GConfig->GetFloat(Klangteil,Keys[i],v,GGameUserSettingsIni))SetVolume(i,v);
    }
}
void AGroveGameMode::LoadHand(AGroveRunner* runner)
{
    float look;
    if(GConfig->GetFloat(Handteil,TEXT("Maus"),look,GGameUserSettingsIni))runner->LookScale=FMath::Clamp(double(look),.5,8.);
    GConfig->GetBool(Handteil,TEXT("Umgekehrt"),InvertLook,GGameUserSettingsIni);
}
void AGroveGameMode::SaveSettings()
{
    for(int i=0;i<5;i++)GConfig->SetFloat(Klangteil,Keys[i],Volume[i],GGameUserSettingsIni);
    auto* pc=GetWorld()->GetFirstPlayerController();
    if(auto* runner=Reise && pc?Cast<AGroveRunner>(pc->GetPawn()):nullptr)
    {
        GConfig->SetFloat(Handteil,TEXT("Maus"),float(runner->LookScale),GGameUserSettingsIni);
        GConfig->SetBool(Handteil,TEXT("Umgekehrt"),InvertLook,GGameUserSettingsIni);
    }
    GConfig->Flush(false,GGameUserSettingsIni);
}
void AGroveGameMode::ShowMenu(APlayerController* pc,bool title)
{
    auto* viewport=GetWorld()->GetGameViewport();
    if(!viewport || Menu.IsValid())return;
    auto menu=SNew(SMondhainMenu,this,title);
    Menu=menu;
    viewport->AddViewportWidgetContent(menu,100);
    pc->SetShowMouseCursor(true);
    pc->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(menu->First.IsValid()?menu->First:Menu).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
}
void AGroveGameMode::OpenTitle(APlayerController* pc)
{
    static bool first=true;
    if(first)
    {
        first=false;
        if(auto* runner=Cast<AGroveRunner>(pc->GetPawn()))LoadHand(runner);
        const bool replay=FParse::Param(FCommandLine::Get(),TEXT("MoonTest"));
        if(auto* s=GEngine->GetGameUserSettings();s && (!replay || FParse::Param(FCommandLine::Get(),TEXT("MenuLauf"))))
        {
            // The very first start gets a definite level instead of the undefined engine state.
            s->ValidateSettings();
            bool known=false;GConfig->GetBool(Bildteil,TEXT("Eingerichtet"),known,GGameUserSettingsIni);
            if(!known){s->SetOverallScalabilityLevel(3);GConfig->SetBool(Bildteil,TEXT("Eingerichtet"),true,GGameUserSettingsIni);}
            // Movement is proven between 30 and 120 frames per second. A steady limit also keeps the graphics card quiet.
            if(s->GetFrameRateLimit()<=0.f || s->GetFrameRateLimit()>120.f)s->SetFrameRateLimit(120.f);
            s->ApplyNonResolutionSettings();s->SaveSettings();
        }
    }
    ShowMenu(pc,true);
}
void AGroveGameMode::PauseMenu(APlayerController* pc)
{
    if(Menu.IsValid() || !GetWorld()->GetGameViewport())return;
    if(Reise)Reise->Keep();
    ShowMenu(pc,false);
    UGameplayStatics::SetGamePaused(this,true);
}
void AGroveGameMode::CloseMenu()
{
    if(!Menu.IsValid())return;
    SaveSettings();
    auto* pc=GetWorld()->GetFirstPlayerController();
    GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Menu.ToSharedRef());
    Menu.Reset();
    pc->SetShowMouseCursor(false);
    pc->SetInputMode(FInputModeGameOnly());
}
void AGroveGameMode::Resume()
{
    CloseMenu();
    UGameplayStatics::SetGamePaused(this,false);
}
#if WITH_DEV_AUTOMATION_TESTS
void AGroveGameMode::MenuPage(int32 page){if(Menu.IsValid())StaticCastSharedPtr<SMondhainMenu>(Menu)->Open(SMondhainMenu::EPage(page));}
int32 AGroveGameMode::MenuNow() const {return Menu.IsValid()?int32(StaticCastSharedPtr<SMondhainMenu>(Menu)->Page):-1;}
bool AGroveGameMode::MenuPress(const FString& Word,bool Hover)
{
    // Finds the visible word and clicks its middle through the normal hit test.
    TSharedPtr<SWidget> found;
    TFunction<void(TSharedRef<SWidget>)> look=[&](TSharedRef<SWidget> w)
    {
        if(found)return;
        if(w->GetType()==TEXT("STextBlock") && StaticCastSharedRef<STextBlock>(w)->GetText().ToString()==Word){found=w;return;}
        FChildren* all=w->GetChildren();
        for(int32 i=0;all && i<all->Num();++i)look(all->GetChildAt(i));
    };
    if(Menu.IsValid())look(Menu.ToSharedRef());
    if(!found)return false;
    auto& app=FSlateApplication::Get();
    const FGeometry g=found->GetTickSpaceGeometry();
    const FVector2D at=g.LocalToAbsolute(g.GetLocalSize()*.5f);
    TSharedPtr<SWindow> window=app.FindWidgetWindow(found.ToSharedRef());
    if(!window)return false;
    const FWidgetPath under=app.LocateWindowUnderMouse(at,app.GetInteractiveTopLevelWindows());
    if(!under.IsValid() || !under.ContainsWidget(&found.ToSharedRef().Get()))
        UE_LOG(LogTemp,Display,TEXT("MENUE Klick daneben %s at=%s fenster=%s %s unten=%s"),*Word,*at.ToString(),*window->GetPositionInScreen().ToString(),*window->GetClientSizeInScreen().ToString(),under.IsValid()?*under.GetLastWidget()->GetTypeAsString():TEXT("nichts"));
    TSet<FKey> none,held;held.Add(EKeys::LeftMouseButton);
    app.SetCursorPos(at);
    app.ProcessMouseMoveEvent(FPointerEvent(0,at,at-FVector2D(2,0),none,EKeys::Invalid,0,FModifierKeysState()));
    if(Hover)return true;
    app.ProcessMouseButtonDownEvent(window->GetNativeWindow(),FPointerEvent(0,at,at,held,EKeys::LeftMouseButton,0,FModifierKeysState()));
    app.ProcessMouseButtonUpEvent(FPointerEvent(0,at,at,none,EKeys::LeftMouseButton,0,FModifierKeysState()));
    return true;
}
#endif
