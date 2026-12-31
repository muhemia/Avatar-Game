#include "GroveVine.h"
#include "GroveGameMode.h"
#include "Engine/World.h"

void UGroveVine::BeginPlay()
{
    Super::BeginPlay();
    if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
        Slot=game->Anchors.Add(FGroveVine{GetComponentLocation(),FMath::Clamp(Length,400.,2000.)});
}

void UGroveVine::RefreshAnchor()
{
    if(Slot==INDEX_NONE || !GetWorld())return;
    if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
        if(game->Anchors.IsValidIndex(Slot))
            game->Anchors[Slot]={GetComponentLocation(),FMath::Clamp(Length,400.,2000.)};
}

void UGroveVine::EndPlay(const EEndPlayReason::Type Reason)
{
    // Keep all other indices stable if a streamed component disappears.
    if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
        if(game->Anchors.IsValidIndex(Slot)) game->Anchors[Slot].Length=0.;
    Slot=INDEX_NONE;
    Super::EndPlay(Reason);
}

AGroveMount::AGroveMount()
{
    Anchor=CreateDefaultSubobject<UGroveVine>(TEXT("Anchor"));
    SetRootComponent(Anchor);
}
