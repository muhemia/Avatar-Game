#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "GroveMovement.h"
#include "GroveArt.h"
#include "GroveCourse.h"
#include "GroveReise.h"
#include "GroveSpuer.h"
#include "GroveHeld.h"
#include "GroveBiom.h"
#include "CanvasItem.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/SlateRenderer.h"
#include "Engine/Font.h"
#include "UObject/ConstructorHelpers.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

AGroveHUD::AGroveHUD()
{
    static ConstructorHelpers::FObjectFinder<UFont> Roboto(TEXT("/Engine/EngineFonts/Roboto.Roboto"));
    Letters=Roboto.Object;
}

void AGroveHUD::DrawHUD()
{
    Super::DrawHUD();
#if WITH_DEV_AUTOMATION_TESTS
    if(FParse::Param(FCommandLine::Get(),TEXT("MoonTest")) && (FParse::Param(FCommandLine::Get(),TEXT("AshenStudy")) || FParse::Param(FCommandLine::Get(),TEXT("AshenSide")) || FParse::Param(FCommandLine::Get(),TEXT("AshenRun")) || FParse::Param(FCommandLine::Get(),TEXT("AshenForm")) || FParse::Param(FCommandLine::Get(),TEXT("VelisStudy")) || FParse::Param(FCommandLine::Get(),TEXT("TierStudie")) || FParse::Param(FCommandLine::Get(),TEXT("HeldStudie")) || FParse::Param(FCommandLine::Get(),TEXT("HeldBild"))))return;
#endif
    using namespace GroveArt;
    auto* pc=GetOwningPlayerController();
    auto* runner=pc?Cast<AGroveRunner>(pc->GetPawn()):nullptr;
    auto* h=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    const auto& biom=Biom::Of(GetWorld());
    if(!Canvas || !runner || !h || h->MenuOpen()) return;
    const auto* move=CastChecked<UGroveMovement>(runner->GetCharacterMovement());
    const float w=Canvas->ClipX,height=Canvas->ClipY,mx=w*.5f,my=height*.5f;
    const float k=FMath::Clamp(FMath::Min(w/1280.f,height/720.f),.76f,2.1f);
    const C amber=Dye(0xffc97e,1),pale=Dye(0xfff1d7,1),blue=Dye(0x9fe5e1,1);
    const C panel(.006f,.011f,.022f,.78f);
    constexpr float FontScale=1.16f;
    // Vector type at the real pixel size, so texts stay sharp at every resolution.
    auto type=[&](float scale,const TCHAR* face=TEXT("Regular"),int spacing=0)
    {
        FSlateFontInfo font(Letters.Get(),FMath::Max(6.f,10.2f*scale*k),face);
        font.LetterSpacing=spacing;return font;
    };
    auto extent=[&](const FString& s,const FSlateFontInfo& font){return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(s,font);};
    auto write=[&](const FString& s,float x,float y,const FSlateFontInfo& font,C color,float align=0.f)
    {
        if(align>0.f)x-=float(extent(s,font).X)*align;
        FCanvasTextItem item(FVector2D(FMath::RoundToFloat(x),FMath::RoundToFloat(y)),FText::FromString(s),font,color);
        item.EnableShadow(C(0,0,0,.8f*color.A),FVector2D(FMath::Max(1.f,k*.8f)));
        Canvas->DrawItem(item);
    };
    auto label=[&](FString s,float x,float y,float scale,C color,float align=0.f){write(s,x,y,type(scale*FontScale),color,align);};
    auto diamond=[&](float x,float y,float r,C c)
    {
        for(int i:{-1,1}) for(int j:{-1,1}) DrawLine(x+i*r,y,x,y+j*r,c,1.35f*k);
    };
    auto hint=[&](FString text)
    {
        const float width=float(extent(text,type(.91f*FontScale)).X);
        DrawRect(panel,mx-width*.5f-25*k,height-72*k,width+50*k,38*k);
        diamond(mx-width*.5f-13*k,height-53*k,4*k,amber);
        label(text,mx,height-63*k,.91f,pale,.5f);
    };
    auto* story=h->Reise.Get();
    if(story && story->Holding())
    {
        // Wide picture with one thought at a time.
        if(story->Part==UGroveReise::EPart::Title)return;
        // The texts stand in the lower bar, never on top of the animals.
        const float bar=height*.20f,line=height-bar+22*k,foot=height-26*k;
        DrawRect(C::Black,0,0,w,height*.075f);
        const double t=story->PartTime;
        auto shown=[&](double from,double to){return float(FMath::SmoothStep(from,from+1.,t)*(1.-FMath::SmoothStep(to-.7,to,t)));};
        if(story->Part==UGroveReise::EPart::Opening)
        {
            const TCHAR* big[]={biom.Auftakt,biom.Tier[0].Vorspann,biom.Tier[1].Vorspann,biom.Tier[2].Vorspann,h->Hero==Held::Violett?TEXT("Du bist Ashen, Jägerin von Mondhain."):TEXT("Du bist Ashen, Jäger von Mondhain.")};
            const TCHAR* small[]={TEXT("Wer hier jagt, folgt der Spur bis zum Ende."),TEXT("Schnell wie das Wasser, und nie zweimal am selben Ort."),h->Hetzer()?TEXT("Lauf, bevor sie zum Sprung ansetzt."):TEXT("Kein Pfeil durchdringt ihn, solange er steht."),TEXT("Wer rennt, sieht nur noch seine Federn."),TEXT("Drei Spuren warten. Lern zuerst den Weg.")};
            DrawRect(C::Black,0,height-bar,w,bar);
            const int i=FMath::Clamp(story->Slide,0,4);
            const float a=shown(.35,i?5.4:6.4);
            write(big[i],mx,line,type(2.05f,TEXT("Light"),20),pale.CopyWithNewOpacity(a),.5f);
            write(small[i],mx,line+42*k,type(1.2f),amber.CopyWithNewOpacity(a*.95f),.5f);
            write(TEXT("Leertaste   Weiter      ·      Esc   Überspringen"),w-34*k,foot,type(.95f),C(.6f,.64f,.66f,.8f),1.f);
        }
        else
        {
            const auto* s=story->Save.Get();
            const float a=shown(1.,8.5),b=shown(9.,17.5),c=float(FMath::SmoothStep(18.,19.5,t));
            DrawRect(C(0,0,0,.62f*c),0,0,w,height-bar);
            DrawRect(C::Black,0,height-bar,w,bar);
            write(TEXT("Drei Spuren. Drei Gaben."),mx,line,type(2.3f,TEXT("Light"),20),pale.CopyWithNewOpacity(a),.5f);
            write(biom.Gabe,mx,line+46*k,type(1.25f),amber.CopyWithNewOpacity(a),.5f);
            write(biom.Schluss,mx,line+10*k,type(2.05f,TEXT("Light"),20),pale.CopyWithNewOpacity(b),.5f);
            write(TEXT("M O N D H A I N"),mx,height*.36f,type(4.4f,TEXT("Light"),60),pale.CopyWithNewOpacity(c),.5f);
            write(FString::Printf(TEXT("Spielzeit %s      %.1f km      %d %s, %d Treffer"),*UGroveReise::Clock(s->Seconds),s->Metres*.001,s->Shots,Held::Of(h->Hero).Schuss,s->Hits),mx,height*.36f+88*k,type(1.25f),amber.CopyWithNewOpacity(c),.5f);
            write(TEXT("Eine Jagd von DeinVater und Claude"),mx,height*.36f+120*k,type(1.05f),pale.CopyWithNewOpacity(c*.8f),.5f);
            if(t>5.)write(TEXT("Leertaste   Zum Hauptmenü"),w-34*k,foot,type(.95f),C(.6f,.64f,.66f,.8f),1.f);
        }
        return;
    }
    const bool teaching=story && story->Teaching();
    const V here=runner->GetActorLocation();
    const double x=here.X;
    const auto& hunt=h->Hunts[h->Quarry];
    const TCHAR* animal=biom.Tier[FMath::Clamp(h->Quarry,0,2)].Name;
    if(!teaching)
    {
        DrawRect(panel,24*k,23*k,236*k,72*k);
        DrawRect(amber,24*k,23*k,2*k,72*k);
    }
    if(teaching)
    {
        // One task at a time: key, what to do, how it works best.
        const auto task=story->Task();
        const bool praise=story->DoneFlash>0.;
        const float in=float(FMath::SmoothStep(0.,.5,story->StepAge));
        const FSlateFontInfo keyFont=type(1.18f,TEXT("Bold"),40),textFont=type(1.5f),moreFont=type(1.f);
        const float keyWide=float(extent(task.Key,keyFont).X)+26*k,wide=keyWide+18*k+float(extent(task.Text,textFont).X);
        const float full=FMath::Max(wide,float(extent(task.More,moreFont).X))+56*k,left=mx-full*.5f,top=height-158*k;
        DrawRect(C(panel.R,panel.G,panel.B,panel.A*in),left,top,full,92*k);
        DrawRect(amber.CopyWithNewOpacity(in),left,top,2*k,92*k);
        DrawRect(C(amber.R,amber.G,amber.B,.20f*in),mx-wide*.5f,top+15*k,keyWide,30*k);
        write(task.Key,mx-wide*.5f+13*k,top+20*k,keyFont,amber.CopyWithNewOpacity(in));
        write(task.Text,mx-wide*.5f+keyWide+18*k,top+17*k,textFont,pale.CopyWithNewOpacity(in));
        write(task.More,mx,top+57*k,moreFont,blue.CopyWithNewOpacity(in*.95f),.5f);
        const int count=story->LessonCount();
        for(int i=0;i<count;++i)
        {
            const float at=mx+(i-(count-1)*.5f)*22*k;
            if(i<story->LessonIndex())DrawRect(amber,at-6*k,top-14*k,12*k,3*k);
            else DrawRect(i==story->LessonIndex()?pale:C(1,1,1,.25f),at-6*k,top-14*k,12*k,3*k);
        }
        if(praise)write(story->DoneText,mx,top-50*k,type(1.45f),amber.CopyWithNewOpacity(float(FMath::Min(1.,story->DoneFlash*1.4))),.5f);
        V goal;
        if(story->Marker(goal))
        {
            // The place to go, pinned to the edge while it is out of view.
            V at=Project(goal);
            const bool front=at.Z>0. && at.X>40*k && at.X<w-40*k && at.Y>60*k && at.Y<height-190*k;
            const double angle=FRotator::NormalizeAxis((goal-here).Rotation().Yaw-pc->GetControlRotation().Yaw);
            if(!front){at.X=mx+FMath::Clamp(angle/60.,-1.,1.)*(mx-70*k);at.Y=FMath::Clamp(at.Z>0.?at.Y:my,70.*k,double(height-200*k));}
            const float pulse=float(1.+.16*sin(GetWorld()->GetRealTimeSeconds()*4.2));
            diamond(at.X,at.Y,9*k*pulse,amber);diamond(at.X,at.Y,4*k,pale);
            label(FString::Printf(TEXT("%.0f m"),V::Distance(goal,here)*.01),at.X,at.Y+13*k,.86f,pale,.5f);
        }
    }
    else if(h->Training)
    {
        label(FString::Printf(TEXT("P A R K O U R     /     %02d"),runner->Station+1),41*k,31*k,.74f,blue);
        label(GroveCourse::Name(runner->Station),41*k,55*k,.96f,pale);
        if(runner->Station==22)
        {
            DrawRect(panel,mx-157*k,62*k,314*k,30*k);
            label(x>=300000.?TEXT("Ziel erreicht   ·   R für neue Runde"):
                FString::Printf(TEXT("Ziel in %.0f m    ·    Abschnitt %d/10"),(300000.-x)*.01,
                    FMath::Clamp(int(x/30000.)+1,1,10)),mx,67*k,.8f,amber,.5f);
        }
        label(TEXT("Tab    ·    1 – 0    ·    Shift + 1 – 0    ·    G Tour    ·    B Bäume"),mx,33*k,.81f,blue,.5f);
    }
    else
    {
        label(FString::Printf(TEXT("J   %s    ·    O   %s"),animal,h->Locator?TEXT("Radar"):TEXT("Spur")),39*k,32*k,.78f,amber);
        // One diamond for each animal, filled once it has been brought home.
        if(story)for(int i=0;i<3;++i)
        {
            const float at=(40+17*i)*k,y=84*k;
            if(story->Save->Taken[i]>0)for(int r=0;r<=5;++r)diamond(at,y,r*k,amber);
            else diamond(at,y,5*k,i==h->Quarry?pale:C(1,1,1,.38f));
        }
        const bool known=h->Time-hunt.Clue<22;
        const TCHAR* state=hunt.Done?(hunt.Lost?TEXT("Entkommen"):TEXT("Geborgen")):
            h->Fallen(h->Quarry)?TEXT("Bergung"):hunt.Visible?(h->Quarry==2 && h->Perched?biom.Rast:TEXT("In Sicht")):
            known?(hunt.Clue>hunt.Seen?TEXT("Frische Spur"):TEXT("Zuletzt gesehen")):hunt.Start>=0?TEXT("Spur verloren"):TEXT("Ausschau halten");
        label(state,40*k,55*k,.96f,pale);
        // What the animals have noticed: a bar fills above them, a question mark while they look for the hunter.
        for(int i=0;i<3;++i)
        {
            const auto* mind=h->MindOf(i);
            if(!mind || (mind->Suspicion<.04 && !mind->Attentive()) || (mind->Mood==EMood::Alarm && mind->Age>1.6))continue;
            const V from=h->AimPoint(i);
            if(V::Dist(from,here)>6500.)continue;
            const V on=Project(from+V(0,0,i==2?70:150));
            if(on.Z<=0. || on.X<20*k || on.X>w-20*k || on.Y<20*k)continue;
            const float full=float(mind->Mood==EMood::Alarm?1.:mind->Suspicion),wide=46*k;
            const C tint=mind->Mood==EMood::Alarm?C(1.f,.25f,.16f):mind->Suspicion>.6?C(1.f,.55f,.2f):amber;
            DrawRect(panel,on.X-wide*.5f,on.Y,wide,4*k);
            DrawRect(tint,on.X-wide*.5f,on.Y,wide*full,4*k);
            if(mind->Attentive())label(mind->Mood==EMood::Alarm?TEXT("!"):TEXT("?"),on.X,on.Y-22*k,1.05f,tint,.5f);
        }
        if(runner->IsCrouched() && !move->Sliding && h->MindOf(h->Quarry))
        {
            // While sneaking: how well the undergrowth hides, and which way the scent drifts.
            const double cover=h->CoverNow(runner);
            const float left=mx-92*k,top=height-112*k;
            label(cover>.6?TEXT("Gut verborgen"):cover>.25?TEXT("Halb verborgen"):TEXT("Ohne Deckung"),left,top-20*k,.76f,pale);
            DrawRect(panel,left,top,110*k,4*k);DrawRect(blue,left,top,110*k*float(cover),4*k);
            const double a=FMath::DegreesToRadians(FRotator::NormalizeAxis(h->WindNow().Rotation().Yaw-pc->GetControlRotation().Yaw));
            const float cx=mx+70*k,cy=top-4*k,dx=float(sin(a))*13*k,dy=float(-cos(a))*13*k;
            DrawLine(cx-dx,cy-dy,cx+dx,cy+dy,pale,1.6f*k);
            for(int s:{-1,1})DrawLine(cx+dx,cy+dy,cx+dx*.35f+s*dy*.45f,cy+dy*.35f-s*dx*.45f,pale,1.6f*k);
            label(TEXT("Wind"),cx+22*k,cy-8*k,.76f,pale);
        }
        if(h->Warning())label(biom.Warnung,mx,my-110*k,.97f,amber,.5f);
        if(!hunt.Done && (known || h->Locator))
        {
            V to=(h->Locator?h->AimPoint(h->Quarry):hunt.Last)-here;
            double angle=FRotator::NormalizeAxis(to.Rotation().Yaw-pc->GetControlRotation().Yaw);
            float at=mx+FMath::Clamp(angle/55.,-1.,1.)*146*k;
            DrawLine(mx-146*k,42*k,mx+146*k,42*k,C(1,1,1,.28f),k);
            diamond(at,42*k,k*7,hunt.Visible?amber:blue);
            label(FString::Printf(TEXT("%s%.0f m%s"),angle<-55.?TEXT("‹  "):TEXT(""),to.Size()*.01,angle>55.?TEXT("  ›"):TEXT("")),at,54*k,.84f,pale,.5f);
        }
    }
    label(h->Training?TEXT("T   Werte     ·     H   Hilfe     ·     Esc   Pause"):TEXT("Z   Spürsinn     ·     T   Werte     ·     H   Hilfe     ·     Esc   Pause"),w-34*k,33*k,.82f,pale,1);
    if(const auto* sense=h->Spuer.Get())
    {
        // Marks of the sense. Names only for the nearest, animals out of view are pinned to the side they are on.
        int named=0,side[2]={0,0};
        TArray<FVector4f> taken;
        // Dark below bright, so the marks also read on sand and snow.
        auto mark=[&](float x0,float y0,float x1,float y1,C c,bool dark){DrawLine(x0,y0,x1,y1,dark?C(0,0,0,.6f*c.A):c,(dark?3.4f:2.f)*k);};
        for(const auto& m:sense->Male)
        {
            const float a=float(m.Kraft);
            if(a<=.01f)continue;
            const C tint=(m.Tot?C(.62f,.66f,.7f):m.Gefahr?C(1.f,.36f,.2f):m.Beute!=INDEX_NONE?amber:blue).CopyWithNewOpacity(a);
            const FString far=FString::Printf(TEXT("%.0f m"),V::Dist(m.Ort,here)*.01);
            const V on=Project(m.Ort);
            if(on.Z>0. && on.X>24*k && on.X<w-24*k && on.Y>70*k && on.Y<height-90*k)
            {
                const float r=(8.f+8.f*(1.f-a))*k,mid=on.X,high=on.Y;
                for(bool dark:{true,false})for(int i:{-1,1})for(int j:{-1,1})mark(mid+i*r,high,mid,high+j*r,tint,dark);
                const bool tell=named<5;named+=tell;
                const FString text=tell?m.Name+TEXT("   ")+far:far;
                const float size=tell?.8f:.7f,half=float(extent(text,type(size*FontScale)).X)*.5f+4*k;
                float y=high-26*k;
                // Animals side by side: the next name stands one line higher.
                for(int again=0;again<6;++again)for(const auto& b:taken)if(FMath::Abs(mid-b.X)<half+b.Z && FMath::Abs(y-b.Y)<16*k)y=b.Y-17*k;
                taken.Add(FVector4f(mid,y,half,0));
                label(text,mid,y,size,pale.CopyWithNewOpacity(a),.5f);
                continue;
            }
            const double turn=FRotator::NormalizeAxis((m.Ort-here).Rotation().Yaw-pc->GetControlRotation().Yaw);
            const int s=turn>0.;
            if(side[s]>=3)continue;
            const float y=my-60*k+30*k*side[s]++,at=s?w-30*k:30*k;
            for(bool dark:{true,false})for(int j:{-1,1})mark(at,y+j*7*k,at+(s?7:-7)*k,y,tint,dark);
            label(m.Name+TEXT("   ")+far,at+(s?-9:9)*k,y-9*k,.76f,pale.CopyWithNewOpacity(a),s?1.f:0.f);
        }
    }
    if(GetWorld()->GetRealTimeSeconds()-runner->LastMouseChange<2.)
        label(FString::Printf(TEXT("Maus   %.2f×"),runner->LookScale),w-34*k,56*k,.84f,blue,1);

    const double speed=runner->GetVelocity().Size2D();
    label(FString::Printf(TEXT("%.0f"),speed*.036f),36*k,height-87*k,1.52f,pale);
    const TCHAR* mode=move->MomentumMode==0?TEXT("Direkt"):move->MomentumMode==1?TEXT("Dynamisch"):TEXT("Schwer");
    label(FString::Printf(TEXT("M   %s"),mode),37*k,height-36*k,.72f,pale);
    label(TEXT("km/h"),94*k,height-75*k,.74f,pale);
    DrawRect(panel,37*k,height-46*k,128*k,4*k);
    DrawRect(amber,37*k,height-46*k,FMath::Min(1.,speed/move->Spitze)*128*k,4*k);
    if(story && story->SavedFlash>0. && !teaching)label(TEXT("Gespeichert"),w-34*k,56*k,.8f,blue.CopyWithNewOpacity(float(FMath::Min(1.,story->SavedFlash))),1);
    if(!h->Training)
    {
    label(TEXT("F O K U S"),w-34*k,height-76*k,.71f,blue,1);
    DrawRect(panel,w-172*k,height-46*k,138*k,4*k);
    DrawRect(blue,w-172*k,height-46*k,138*k*runner->Focus,4*k);
    }
    const double extra=FMath::Max(0.,speed-move->Spitze);
    if(extra>1.)
    {
        DrawRect(blue,37*k,height-50*k,128*k*FMath::Min(1.,extra/FMath::Max(100.,GroveMotion::Peak-move->Spitze)),4*k);
        label(FString::Printf(TEXT("ZONE   +%.1f"),extra*.036),36*k,height-109*k,.78f,blue);
    }
    if(h->Telemetry)
    {
        const TCHAR* state=move->OnWall()?
            (move->GripWall.Mode==FClimbState::Pull?TEXT("Hochziehen"):move->GripWall.Mode==FClimbState::Rise?
             TEXT("Aufstieg"):move->GripWall.Edge?TEXT("Kantengriff"):TEXT("Klettern")):move->Swinging()?TEXT("Liane"):move->WallRunning?
            (move->WallSide>0.?TEXT("Wand rechts"):TEXT("Wand links")):
            move->Sliding?TEXT("Slide"):runner->IsCrouched()?TEXT("Tief"):move->IsFalling()?TEXT("Flug"):
            speed>1920.?TEXT("Zone"):speed>625.?TEXT("Sprint"):speed>1.?TEXT("Lauf"):TEXT("Stand");
        const TCHAR* tricks[]={TEXT("–"),TEXT("Wanddrehung"),TEXT("Überschlag"),TEXT("Schraube"),
            TEXT("360°"),TEXT("Frontflip"),TEXT("Backflip"),TEXT("Sideflip"),TEXT("Schrägsalto"),
            TEXT("Rolle"),TEXT("Strecksprung")};
        DrawRect(panel,24*k,105*k,236*k,209*k);
        DrawRect(blue,24*k,105*k,2*k,209*k);
        label(FString::Printf(TEXT("%s   ·   %s"),state,tricks[runner->ActiveTrick()]),41*k,114*k,.76f,blue);
        label(runner->Flight.air?TEXT("Luftsprung   bereit"):TEXT("Luftsprung   verbraucht"),41*k,140*k,.78f,pale);
        label(FString::Printf(TEXT("Bestwert   %.1f km/h"),.036*runner->PeakPace),41*k,166*k,.78f,pale);
        label(FString::Printf(TEXT("Kette   ×%d"),runner->Rhythm.count),41*k,192*k,.8f,amber);
        DrawRect(amber,41*k,219*k,188*k*runner->Rhythm.time/Parkour::ChainTime,2*k);
        label(FString::Printf(TEXT("Höhe %.1f m    ·    Z %.1f m/s"),here.Z*.01,move->Velocity.Z*.01),41*k,232*k,.75f,pale);
        label(FString::Printf(TEXT("Weg %.0f m    ·    Flug %.1f m"),runner->Trip*.01,
            (move->IsFalling()?runner->AirDistance:runner->LastFlight)*.01),41*k,256*k,.75f,pale);
        const FString info=runner->TouchTime>0.?FString::Printf(TEXT("%s   %.1f m"),runner->HighLanding?TEXT("Rolle"):TEXT("Landung"),runner->LastDrop*.01):
            move->Swinging()?FString::Printf(TEXT("Griff   %d"),move->ActiveVine()+1):runner->Prompt>=0?TEXT("E   Liane erreichbar"):
            move->OnWall() && move->GripWall.Edge?TEXT("W   Kante frei"):TEXT("Q   Wandgriff");
        label(info,41*k,280*k,.77f,blue);
    }
    if(runner->Aiming || runner->BowDraw>.01f)
    {
        float gap=(16.-10.*runner->BowDraw)*k;
        for(int s:{-1,1})
        {
            DrawLine(mx+s*gap,my,mx+s*(gap+6*k),my,pale,1.75f*k);
            DrawLine(mx,my+s*gap,mx,my+s*(gap+6*k),pale,1.75f*k);
        }
        DrawRect(amber,mx-1.6f*k,my-1.6f*k,3.2f*k,3.2f*k);
        DrawRect(panel,mx-42*k,my+33*k,84*k,3*k);
        DrawRect(amber,mx-42*k,my+33*k,84*k*runner->BowDraw,3*k);
        if(!h->Training && !hunt.Done && !h->Fallen(h->Quarry) && runner->Focus>0. && pc->IsInputKeyDown(EKeys::RightMouseButton))
        {
            V target=h->AimPoint(h->Quarry);
            FHitResult block;
            V eye; FRotator view;pc->GetPlayerViewPoint(eye,view);
            V screen=Project(target);
            if(screen.Z>0. && !GetWorld()->LineTraceSingleByChannel(block,eye,target,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(Sense),false,runner)))
                diamond(screen.X,screen.Y,7*k,blue);
        }
    }
    if(V mark;runner->Marked!=INDEX_NONE && h->MarkedPlace(runner->Marked,mark))
    {
        // In reach of the leap: the diamond closes in while she gathers.
        const V at=Project(mark);
        if(at.Z>0.)
        {
            const float r=(24.f-12.f*float(runner->BowDraw))*k;
            diamond(at.X,at.Y,r,amber);diamond(at.X,at.Y,r*.45f,pale);
            label(FString::Printf(TEXT("%.0f m"),V::Distance(mark,here)*.01),at.X,at.Y+r+5*k,.84f,amber,.5f);
        }
    }
    if(runner->Chain>1)label(FString::Printf(TEXT("%d Treffer in Folge"),runner->Chain),mx,my+92*k,.95f,amber,.5f);
    if(runner->Sneaking && !runner->Aiming)label(TEXT("S C H L E I C H E N     Shift  schneller     Strg  aufstehen"),37*k,height-109*k,.71f,blue);
    if(h->NoticeTime>0.) label(h->Notice,mx,my+65*k,.91f,amber,.5f);

    // Streaks accelerate towards the edge. Keep the centre and the aiming reticle clear.
    const double rush=(runner->Rush*.62+runner->Surge*.38)*(1.-runner->AimBlend);
    if(rush>.015 && !move->Swinging())
    {
        const double phase=h->Time;
        for(int i=0;i<48;++i)
        {
            const double a=i*2.39996;
            const double f=FMath::Frac(phase*(2.+.19*(i%5))+i*.613);
            const double dx=mx*cos(a),dy=my*sin(a);
            const double r=.79+.35*f*f+.06*(i%3);
            const double end=r+(.04+.19*rush)*(.4+.6*f);
            const double opacity=rush*(.25+.21*runner->Surge)*sin(f*UE_PI);
            const C tint=i%3?C(.89f,1.f,1.f,opacity):C(.35f,1.f,.88f,opacity);
            const float length=FMath::Sqrt(dx*dx+dy*dy)*(end-r);
            const float rotation=FMath::RadiansToDegrees(FMath::Atan2(dy,dx));
            Canvas->K2_DrawTexture(nullptr,{mx+dx*r,my+dy*r},{length,k*(.9+1.55*f*rush)},
                FVector2D::ZeroVector,FVector2D::UnitVector,tint,BLEND_Translucent,rotation,FVector2D::ZeroVector);
        }
    }
    if(runner->Rhythm.flash>0. && runner->Rhythm.count>1 && !runner->Aiming)
        label(FString::Printf(TEXT("×%d   KETTE"),runner->Rhythm.count),36*k,height-136*k,.81f,amber);

    if(teaching){}
    else if(move->OnWall() && move->Krallen)hint(TEXT("WASD   Klettern    ·    Shift   schneller    ·    Leertaste   Sprung nach oben    ·    C   Loslassen"));
    else if(move->OnWall())hint(TEXT("WASD   Klettern    ·    Leertaste   Sprung nach oben    ·    S + Leertaste   Abstoß    ·    C   Loslassen"));
    else if(h->Training)
    {
        if(move->Swinging())hint(TEXT("Leertaste   Abstoß     ·     Q / C   Klettern     ·     E   Loslassen"));
        else if(move->WallRunning)hint(TEXT("Leertaste   Wandabsprung     ·     Shift lösen zum Ausstieg"));
        else hint(GroveCourse::Hint(runner->Station));
    }
    else if(hunt.Done && h->Time<h->TrophyUntil)
    {
        // Above the hunter, so the recovery stays visible.
        const float top=FMath::Max(100*k,my-262*k)+81*k;
        DrawRect(panel,mx-230*k,top-81*k,460*k,162*k);
        label(FString::Printf(TEXT("%s   ·   %s"),animal,hunt.Lost?TEXT("Entkommen"):TEXT("Geborgen")),mx,top-65*k,1.12f,amber,.5f);
        label(FString::Printf(TEXT("%.1f s     ·     %.0f m     ·     %.1f km/h Spitze"),hunt.Duration,hunt.Path,hunt.Peak),mx,top-24*k,.89f,pale,.5f);
        label(FString::Printf(TEXT("%d %s     ·     %d Treffer"),hunt.Fired,Held::Of(h->Hero).Schuss,hunt.Struck),mx,top+3*k,.88f,pale,.5f);
        FString after=TEXT("R   Neustart      ·      J   Tier wechseln");
        if(story && !hunt.Lost)
        {
            const TCHAR* names[]={biom.Tier[0].Artikel,biom.Tier[1].Artikel,biom.Tier[2].Artikel};
            for(int i=1;i<3;++i)if(story->Save->Taken[(h->Quarry+i)%3]==0){after=FString::Printf(TEXT("Als Nächstes wartet %s"),names[(h->Quarry+i)%3]);break;}
        }
        label(after,mx,top+42*k,.83f,blue,.5f);
    }
    else if(h->Recoverable(here)) hint(TEXT("E    Tier bergen"));
    else if(move->Swinging()) hint(TEXT("Leertaste   Abstoß      ·      Q / C   Klettern      ·      E   Fallenlassen"));
    else if(runner->Prompt!=INDEX_NONE) hint(TEXT("E    Liane greifen"));
    else if(runner->Aiming) hint(Held::Of(h->Hero).Zielhilfe);
    else if(h->Habitat && GetWorld()->GetMapName().EndsWith(TEXT("Traverse")))
    {
        if(here.Y < -3260) hint(TEXT("Sprint   /   Markierungen alle 10 m"));
        else if(here.Y < -1350) hint(TEXT("E halten    ·    Im Aufschwung Leertaste drücken"));
        else if(here.Y > 600) hint(TEXT("J   Ziel wechseln    ·    Rechts zielen    ·    Links spannen"));
        else if(x<1010) hint(TEXT("W + Shift   Anlauf    ·    Q am Absatz    ·    W halten"));
        else if(x<2490) hint(TEXT("Am goldenen Streifen springen    ·    W + Shift halten"));
        else if(x<4230) hint(TEXT("E halten und zur Liane laufen"));
        else if(x<7130 && here.Z>290) hint(TEXT("C   Unter dem Tor durchrutschen"));
        else hint(TEXT("R   Neustart    ·    Links Lianen    ·    Rechts Jagd"));
    }
    else if(h->Habitat)
    {
        // The hints further down belong to places of the old reference world.
        const FString guide=story?story->Guide(runner):FString();
        if(!guide.IsEmpty() && (story->Save->Taken[h->Quarry]>0 || h->Quarry==0 || h->Time-h->QuarryTip>=9.))hint(guide);
        else if(h->Time-h->QuarryTip<9. && !hunt.Done && !runner->Aiming)
            hint(biom.Tier[FMath::Clamp(h->Quarry,0,2)].Hinweis);
        else if(h->BoarDazed())hint(TEXT("Panzer offen   ·   Jetzt auf Schulter oder Flanke schießen"));
        else if(h->Time<14. && !story)hint(TEXT("W + Shift   Laufen   ·   Leertaste   Springen   ·   C   Rutschen   ·   Q   Klettern   ·   E   Liane"));
        else if(hunt.Struck && !hunt.Done && !hunt.Visible && h->Time-hunt.Clue>7.)hint(h->Quarry==2?TEXT("Den goldenen Federn folgen   ·   O   Ortung"):h->Quarry==1?TEXT("Den Krallenspuren folgen   ·   O   Ortung"):TEXT("Dem Blut und den goldenen Blättern folgen   ·   O   Ortung"));
    }
    else if(FMath::Abs(here.Y)>510. && FMath::Abs(here.Y)<1240. && x<-8600.) hint(TEXT("Goldene Baumpilze    ·    Spring von Kappe zu Kappe"));
    else if(x<-8880) hint(TEXT("Links   Pilzaufstieg      ·      Mitte   Lianen      ·      Rechts   Bach"));
    else if(x<-8000 && move->IsMovingOnGround() && FMath::Abs(here.Y)<360.)
    {
        const double gap=-8100.-x;
        if(gap>speed*.45+65.) hint(TEXT("Gleich mit Leertaste über den Stamm"));
        else hint(TEXT("Jetzt springen    ·    Leertaste"));
    }
    else if(x>-4170 && x<-2820 && FMath::Abs(here.Y)<385. && !runner->IsCrouched())
        hint(-2890.-x>speed*.61+85.?TEXT("Gleich unter dem Ast durchrutschen"):TEXT("Jetzt rutschen    ·    C"));
    else if(x>1520 && x<4200 && FMath::Abs(here.Y)<464.) hint(TEXT("Seitlich an der Wand    ·    In der Luft erneut springen"));
    else for(int i=0;i<UE_ARRAY_COUNT(GroveMotion::VineX);i++)
        if(FMath::Abs(GroveMotion::VineX[i]-x)<1390 && FMath::Abs(here.Y-GroveMotion::VineY[i])<520)
            { hint(TEXT("E    Liane greifen      ·      Leertaste    Absprung"));break; }
    if(h->Help)
    {
        const TCHAR* lines[]={TEXT("WASD    Laufen      ·      Shift    Sprint"), TEXT("Leertaste    Sprung, Salto, Wandkick"),
            TEXT("C    Rutschen      ·      Strg    Schleichen an / aus"),TEXT("E    Greifen / fallen lassen / bergen"),
            TEXT("Q / C    Klettern      ·      W A S D    Schwung"),
            h->Training?TEXT("1 – 4    Tempo, Kurven, Sprünge"):TEXT("Maus rechts    Zeitlupe und Zielhilfe"),h->Training?TEXT("5 – 7    Wände      ·      8    Slide"):h->Hero==Held::Violett?TEXT("Maus links    Hieb  /  halten: Sprung"):TEXT("Maus links    Spannen / loslassen"),
            h->Training?TEXT("9    Landen      ·      0    Lianen"):TEXT("1 – 4    Farben des Jägers"),TEXT("Pfeil hoch / runter    Maus"),
            h->Training?TEXT("Z / X    Kombi / Frei    ·    G / B    Tour / Baum"):TEXT("F    Neu mit fliehendem Hirsch"),TEXT("M    Momentum wechseln"),
            TEXT("W + Shift    Wandlauf im Sprung"),TEXT("Q    Klettern / Kante greifen"),
            TEXT("Z    Spürsinn, zeigt Tiere"),TEXT("R    Neu starten      ·      H    Schließen")};
        DrawRect(panel,w-387*k,102*k,362*k,516*k);
        label(TEXT("S T E U E R U N G"),w-365*k,120*k,.9f,amber);
        int i=0;
        for(auto line:lines)label(line,w-365*k,(164+29*i++)*k,.86f,pale);
    }
}

