#include "GroveSpuer.h"
#include "GroveGameMode.h"
#include "GroveBiom.h"
#include "GroveKlang.h"
#include "GroveRunner.h"
#include "GroveTier.h"
#include "GroveWuestentiere.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

AGroveSpuer::AGroveSpuer()
{
    PrimaryActorTick.bCanEverTick=false;
    // Tools/Leuchtwald/Spuersinn.py makes both materials.
    // It must not find them held by this class.
    if(!FParse::Param(FCommandLine::Get(),TEXT("SpuerImport")))
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Wave(TEXT("/Game/Mondhain/Spuersinn/M_SpuerWelle.M_SpuerWelle"));
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Beast(TEXT("/Game/Mondhain/Spuersinn/M_SpuerTier.M_SpuerTier"));
        WellenStoff=Wave.Object;TierStoff=Beast.Object;
    }
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Ball(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    Welle=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Welle"));
    SetRootComponent(Welle);
    Welle->SetMobility(EComponentMobility::Movable);
    Welle->SetStaticMesh(Ball.Object);
    Welle->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Welle->SetCastShadow(false);
    Welle->SetVisibility(false);
    // Only a canvas around the camera, the ring itself is computed from the depth of the picture.
    Welle->SetWorldScale3D(FVector((Reichweite+4000.)/50.));
}

bool AGroveSpuer::Puls(AGroveGameMode& game,const AGroveRunner& runner)
{
    if(!Bereit())return false;
    Ende();
    Alter=0;++Genutzt;
    const FVector here=runner.GetActorLocation();
    SetActorLocation(here);
    auto add=[&](FMal& m){const double away=FVector::Dist(here,m.Ort);if(away<=Reichweite){m.Ab=away/Tempo;Male.Add(MoveTemp(m));}};
    for(TActorIterator<AGroveTier> it(GetWorld());it;++it)
    {
        // The cat of the savanna is one of the three quarries below.
        if(it->IsHidden() || it->Taken || it->IsA<AGlutmaehne>())continue;
        FMal m;m.Tier=*it;m.Name=it->Anzeige();m.Gefahr=it->Gefahr();m.Ort=it->GetActorLocation()+FVector(0,0,it->Eye+45.);
        TInlineComponentArray<UMeshComponent*> parts(*it);
        for(auto* part:parts)m.Leib.Add(part);
        add(m);
    }
    const auto& biom=Biom::Of(GetWorld());
    for(int32 i=0;i<3;++i)
    {
        if(!game.Anwesend(i))continue;
        FMal m;m.Beute=i;m.Name=biom.Tier[i].Name;m.Gefahr=i==1;m.Ort=game.AimPoint(i);
        if(auto* body=game.Koerper(i))m.Leib.Add(body);
        add(m);
    }
    Male.Sort([](const FMal& a,const FMal& b){return a.Ab<b.Ab;});
    if(WellenStoff && !WellenBild){WellenBild=UMaterialInstanceDynamic::Create(WellenStoff,this);Welle->SetMaterial(0,WellenBild);}
    if(WellenBild)WellenBild->SetVectorParameterValue(TEXT("Mitte"),FLinearColor(here));
    game.Klang->Play(TEXT("Spuersinn"),.8);
    if(!Male.Num()){game.Notice=TEXT("Kein Tier in der Nähe");game.NoticeTime=2.6;}
    return true;
}

void AGroveSpuer::Leuchte(FMal& m,bool on,UMaterialInstanceDynamic* look)
{
    for(const auto& part:m.Leib)if(auto* body=part.Get())
    {
        body->SetOverlayMaterial(on?look:nullptr);
        // Custom depth keeps the renderer from dropping an animal that stands behind a rock.
        body->SetRenderCustomDepth(on);
    }
}

void AGroveSpuer::Ende()
{
    for(auto& m:Male)Leuchte(m,false,nullptr);
    Male.Reset();
    Welle->SetVisibility(false);
}

void AGroveSpuer::Update(AGroveGameMode& game,double dt)
{
    Alter+=dt;
    const double way=Alter*Tempo,out=1.-FMath::SmoothStep(.72,1.,way/double(Reichweite));
    Welle->SetVisibility(WellenBild && way<Reichweite);
    if(WellenBild && way<Reichweite)
    {
        WellenBild->SetScalarParameterValue(TEXT("Radius"),float(way));
        WellenBild->SetScalarParameterValue(TEXT("Kraft"),float(out));
    }
    for(int32 i=Male.Num()-1;i>=0;--i)
    {
        auto& m=Male[i];
        const double t=Alter-m.Ab;
        const bool there=m.Beute!=INDEX_NONE?game.Anwesend(m.Beute):m.Tier.IsValid() && !m.Tier->IsHidden();
        if(!there || t>Dauer+Ausklang){Leuchte(m,false,nullptr);Male.RemoveAt(i);continue;}
        if(m.Beute!=INDEX_NONE){m.Ort=game.AimPoint(m.Beute)+FVector(0,0,m.Beute==2?70:120);m.Tot=game.Fallen(m.Beute);}
        else {m.Ort=m.Tier->GetActorLocation()+FVector(0,0,m.Tier->Eye+45.);m.Tot=m.Tier->Health<=0.;}
        const bool before=m.Kraft>0.;
        m.Kraft=t<=0.?0.:FMath::SmoothStep(0.,.18,t)*(1.-FMath::SmoothStep(Dauer,Dauer+Ausklang,t));
        if(m.Kraft<=0. || !TierStoff)continue;
        // The number of marks only shrinks during a pulse, an index would change its owner. The look stays with the animal.
        UMaterialInstanceDynamic* look=nullptr;
        if(before && m.Leib.Num() && m.Leib[0].IsValid())look=Cast<UMaterialInstanceDynamic>(m.Leib[0]->GetOverlayMaterial());
        if(!look && m.Leib.Num())
        {
            look=UMaterialInstanceDynamic::Create(TierStoff,this);
            look->SetVectorParameterValue(TEXT("Farbe"),m.Gefahr?FLinearColor(1.f,.20f,.08f):m.Beute!=INDEX_NONE?FLinearColor(1.f,.66f,.20f):FLinearColor(.18f,.85f,1.f));
            Leuchte(m,true,look);
        }
        // Brighter for a moment when the wave arrives.
        if(look)look->SetScalarParameterValue(TEXT("Kraft"),float(m.Kraft*(1.+1.2*FMath::Exp(-3.5*t))));
    }
}
