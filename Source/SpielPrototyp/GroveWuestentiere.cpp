#include "GroveWuestentiere.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

ASandlaeufer::ASandlaeufer()
{
    // The tall runner of the open plain: long sight, fast, shy.
    Form=ELaufvogelForm::Nebel;Herd=TEXT("Sandlaeufer");HerdRange=4800;Roam=3400;Leash=11000;
    if(FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Skin(TEXT("/Game/Characters/Wuestentiere/SK_Laufvogel_Sand.SK_Laufvogel_Sand"));
    Formen[int(ELaufvogelForm::Nebel)]=Skin.Object;
}

ASandfuchs::ASandfuchs()
{
    Form=EKleintierForm::Schleierfuchs;
    if(FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Skin(TEXT("/Game/Characters/Wuestentiere/SK_Kleintier_Sandfuchs.SK_Kleintier_Sandfuchs"));
    Formen[int(EKleintierForm::Schleierfuchs)]=Skin.Object;
}
