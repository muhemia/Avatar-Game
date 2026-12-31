#include "GroveTageslauf.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/LocalLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PointLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace {
double Rund(double h){h=FMath::Fmod(h,24.);return h<0.?h+24.:h;}
FLinearColor Ton(int r,int g,int b){return FLinearColor(FColor(r,g,b));}
}

AGroveTageslauf::AGroveTageslauf()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Uhr")));
    PrimaryActorTick.bCanEverTick=true;
    auto add=[this](float h,float light,FLinearColor lc,float sky,FLinearColor sc,float fill,FLinearColor fc,float fog,float glow,float bias,float white,float sat)
    {
        FTagesbild b;b.Stunde=h;b.Licht=light;b.LichtFarbe=lc;b.Himmel=sky;b.HimmelFarbe=sc;b.Gegenlicht=fill;b.GegenFarbe=fc;
        b.Nebel=fog;b.Leuchten=glow;b.Belichtung=bias;b.Weiss=white;b.Saettigung=sat;Bilder.Add(b);
    };
    const FLinearColor moon=Ton(188,214,255),night=Ton(222,226,240),cool=Ton(170,195,255);
    // The air reddens a low sun by itself, so the light colour here stays pale. Night exactly as the forest was built: 21 to 4 o'clock.
    add( 4.f, 9.5f,moon,8.6f,night,1.9f,cool,.036f,1.f,.55f,6500,1.f);
    add( 5.3f,7.f,Ton(255,206,176),10.5f,Ton(222,218,240),2.6f,Ton(196,192,255),.046f,.85f,.70f,6400,1.f);
    add( 6.8f,17.f,Ton(255,226,200),10.f,Ton(255,240,230),2.8f,Ton(206,204,255),.040f,.55f,.72f,6200,.98f);
    add( 8.5f,15.f,Ton(255,236,214),6.f,Ton(244,246,255),1.5f,Ton(200,215,255),.034f,.30f,.25f,6500,1.03f);
    add(12.5f,16.f,Ton(255,246,232),5.0f,Ton(240,246,255),1.1f,Ton(205,220,255),.022f,.22f,.15f,6500,1.02f);
    add(16.f, 15.5f,Ton(255,236,212),6.f,Ton(248,246,255),1.5f,Ton(200,212,255),.028f,.30f,.22f,6500,1.03f);
    add(18.2f,17.f,Ton(255,220,190),10.f,Ton(255,234,222),2.8f,Ton(204,198,255),.036f,.60f,.70f,6250,1.f);
    add(19.4f,6.f,Ton(255,190,160),10.f,Ton(226,212,242),2.5f,Ton(188,186,255),.042f,.90f,.68f,6500,1.f);
    add(21.f, 9.5f,moon,8.6f,night,1.9f,cool,.036f,1.f,.55f,6500,1.f);
}

AGroveTageslauf* AGroveTageslauf::Finde(const UWorld* world)
{
    if(world)for(TActorIterator<AGroveTageslauf> it(world);it;++it)return *it;
    return nullptr;
}
double AGroveTageslauf::Helligkeit(const UObject* object)
{
    const auto* world=GEngine?GEngine->GetWorldFromContextObject(object,EGetWorldErrorMode::ReturnNull):nullptr;
    const auto* day=Finde(world);
    return day?FMath::SmoothStep(-5.,12.,day->Hoehe()):0.;
}

// Height of the sun in degrees, below zero at night.
double AGroveTageslauf::Hoehe() const
{
    const double length=FMath::Clamp(Untergang-Aufgang,1.,23.),since=Rund(Stunde-Aufgang);
    return since<=length?Mittagshoehe*FMath::Sin(UE_DOUBLE_PI*since/length):-40.*FMath::Sin(UE_DOUBLE_PI*(since-length)/(24.-length));
}

FTagesbild AGroveTageslauf::Mische() const
{
    const int n=Bilder.Num();
    if(n==0)return {};
    int next=0;
    while(next<n && Bilder[next].Stunde<=Stunde)++next;
    const auto& a=Bilder[(next+n-1)%n];const auto& b=Bilder[next%n];
    const double span=Rund(b.Stunde-a.Stunde),t=span>0.?FMath::SmoothStep(0.,1.,Rund(Stunde-a.Stunde)/span):0.;
    auto f=[t](float x,float y){return float(FMath::Lerp(double(x),double(y),t));};
    auto c=[t](const FLinearColor& x,const FLinearColor& y){return FMath::Lerp(x,y,float(t));};
    FTagesbild m;
    m.Stunde=float(Stunde);m.Licht=f(a.Licht,b.Licht);m.LichtFarbe=c(a.LichtFarbe,b.LichtFarbe);
    m.Himmel=f(a.Himmel,b.Himmel);m.HimmelFarbe=c(a.HimmelFarbe,b.HimmelFarbe);
    m.Gegenlicht=f(a.Gegenlicht,b.Gegenlicht);m.GegenFarbe=c(a.GegenFarbe,b.GegenFarbe);
    m.Nebel=f(a.Nebel,b.Nebel);m.Leuchten=f(a.Leuchten,b.Leuchten);m.Belichtung=f(a.Belichtung,b.Belichtung);
    m.Weiss=f(a.Weiss,b.Weiss);m.Saettigung=f(a.Saettigung,b.Saettigung);
    return m;
}

void AGroveTageslauf::BeginPlay()
{
    Super::BeginPlay();
    auto* world=GetWorld();
    for(TActorIterator<ADirectionalLight> it(world);it;++it)
    {
        auto* light=it->FindComponentByClass<UDirectionalLightComponent>();
        if(!light)continue;
        if(light->bAtmosphereSunLight && !Haupt.IsValid())Haupt=light;
        else if(!Gegen.IsValid())Gegen=light;
    }
    for(TActorIterator<ASkyLight> it(world);it && !Himmel.IsValid();++it)Himmel=it->GetLightComponent();
    for(TActorIterator<AExponentialHeightFog> it(world);it && !Nebel.IsValid();++it)Nebel=it->FindComponentByClass<UExponentialHeightFogComponent>();
    for(TActorIterator<APostProcessVolume> it(world);it && !Bild.IsValid();++it)if(it->bUnbound)Bild=*it;
    for(TActorIterator<APointLight> it(world);it;++it)
        if(auto* light=it->FindComponentByClass<ULocalLightComponent>())Scheine.Add({light,light->Intensity});
    Bilder.Sort([](const FTagesbild& a,const FTagesbild& b){return a.Stunde<b.Stunde;});
    const TCHAR* line=FCommandLine::Get();
    Steht=FParse::Param(line,TEXT("MoonTest")) && !FParse::Param(line,TEXT("Tageslauf"));
    double hour=Beginn;
    FParse::Value(line,TEXT("Stunde="),hour);
    UE_LOG(LogTemp,Display,TEXT("TAGESLAUF Stunde=%.2f steht=%d Licht=%d Gegen=%d Himmel=%d Nebel=%d Bild=%d Scheine=%d"),hour,int(Steht),int(Haupt.IsValid()),int(Gegen.IsValid()),int(Himmel.IsValid()),int(Nebel.IsValid()),int(Bild.IsValid()),Scheine.Num());
    Stelle(hour);
}

void AGroveTageslauf::Stelle(double hour)
{
    Stunde=Rund(hour);
    Zeige(true);
}

void AGroveTageslauf::Tick(float dt)
{
    Super::Tick(dt);
    if(Steht)return;
    Stunde=Rund(Stunde+dt*24./(FMath::Max(.1,Minuten)*60.));
    Zeige(false);
}

void AGroveTageslauf::Zeige(bool now)
{
    const FTagesbild m=Mische();
    const double sun=Hoehe();
    // Share of the main light while sun and moon change places. The eye adapts, so dusk is dim but never black.
    double dim=1.;
    if(auto* light=Haupt.Get())
    {
        // One light plays both parts. It is weak while it jumps from one to the other, so hardly anybody sees it move.
        const bool day=sun>-5.;
        const double length=FMath::Clamp(Untergang-Aufgang,1.,23.);
        FRotator turn;double strength=m.Licht;
        if(day)
        {
            double since=Rund(Stunde-Aufgang);if(since>12.+length*.5)since-=24.;
            // Never quite level: grazing light would need endless shadows.
            turn=FRotator(-FMath::Max(7.,sun),Mittagsrichtung+170.*(since/length-.5),0);
            dim=FMath::Lerp(.2,1.,FMath::SmoothStep(-5.,1.5,sun));
        }
        else
        {
            const double from=Rund(Stunde-22.),hours=from>12.?from-24.:from,high=FMath::SmoothStep(5.,24.,-sun);
            turn=FRotator(Mond.Pitch*FMath::Lerp(.45,1.,FMath::Clamp(high,0.,1.)),Mond.Yaw+5.*hours,0);
            dim=FMath::Lerp(.2,1.,FMath::SmoothStep(5.,11.,-sun));
        }
        const double off=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(turn.Vector().Dot(Gesetzt.Vector()),-1.,1.)));
        if(now || off>=Schritt){light->SetWorldRotation(turn);Gesetzt=turn;}
        light->SetIntensity(float(strength*dim));light->SetLightColor(m.LichtFarbe);
    }
    // Light, fog and picture change slowly. Ten times a second is smooth enough and spares the render thread.
    const double time=GetWorld()->GetRealTimeSeconds();
    if(!now && time-Zuletzt<.1)return;
    Zuletzt=time;
    if(auto* light=Gegen.Get()){light->SetIntensity(m.Gegenlicht);light->SetLightColor(m.GegenFarbe);}
    if(auto* light=Himmel.Get()){light->SetIntensity(float(m.Himmel*FMath::Pow(dim,-.35)));light->SetLightColor(m.HimmelFarbe);}
    if(auto* fog=Nebel.Get())fog->SetFogDensity(m.Nebel);
    if(auto* volume=Bild.Get())
    {
        auto& s=volume->Settings;
        s.bOverride_AutoExposureBias=s.bOverride_WhiteTemp=s.bOverride_ColorSaturation=true;
        s.AutoExposureBias=float(m.Belichtung-.80*FMath::Log2(dim));s.WhiteTemp=m.Weiss;s.ColorSaturation=FVector4(m.Saettigung,m.Saettigung,m.Saettigung,1);
    }
    if(now || FMath::Abs(Leuchtet-m.Leuchten)>.01)
    {
        Leuchtet=m.Leuchten;
        for(const auto& s:Scheine)if(auto* light=s.Licht.Get())light->SetIntensity(s.Kraft*m.Leuchten);
    }
}
