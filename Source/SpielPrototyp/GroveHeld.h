#pragma once
#include "CoreMinimal.h"

// The three playable Ashen. Everything that tells them apart in play stands here.
// Movement rules are the same for all three. The red one keeps the measured numbers of the bow.
namespace Held
{
enum EHeld : int32 {Rot,Gelb,Violett,Zahl};
enum class EWaffe : int32 {Bogen,Speer,Sicheln};
struct FHeld
{
    const TCHAR* Key;       // asset names, command line -Held=
    const TCHAR* Name;
    const TCHAR* Rolle;     // one line under the name
    const TCHAR* Text;      // two short lines on the card
    const TCHAR* Slot;      // suffix of the save game, each of them has a journey of its own
    const TCHAR* Karte;     // where the journey starts. Give another map here once the biome exists.
    EWaffe Waffe;
    double Groesse;         // visible size only, the capsule stays the same
    // Raising the weapon, laying on, drawing (per second) and the pause after the shot
    double Heben,Anlegen,Spannen,Nachhall;
    // Speed of the projectile without and with full draw. Voll and Wunde 0: value of the habitat.
    double Leicht,Voll,Wunde;
    double Wucht,Blut;      // damage and bleeding compared with the bow
    const TCHAR* Schuss;    // word for the count: Schüsse, Würfe, Angriffe
    const TCHAR* Zielhilfe; // hint while aiming
};
inline const FHeld& Of(int32 I)
{
    static const TCHAR* Wald=TEXT("/Game/Maps/Leuchtwald");
    static const TCHAR* Wueste=TEXT("/Game/Maps/Wueste");
    static const FHeld All[]={
        {TEXT("Rot"),TEXT("Der Rote Ashen"),TEXT("Bogenjäger"),TEXT("Lautlos auf weite Entfernung.\nVoll gespannt trifft sein Pfeil am härtesten."),TEXT(""),Wald,
            EWaffe::Bogen,1.,2.75,2.6,1.02,.33,4900.,0.,0.,1.,1.,TEXT("Schüsse"),TEXT("Linke Maustaste spannen und loslassen")},
        {TEXT("Gelb"),TEXT("Der Gelbe Ashen"),TEXT("Speerwerfer"),TEXT("Groß und kräftig. Wirft schnell hintereinander,\nder Speer fliegt langsamer und fällt früher."),TEXT("_Gelb"),Wueste,
            EWaffe::Speer,1.08,6.,7.,2.7,.30,4200.,9600.,7600.,1.12,1.25,TEXT("Würfe"),TEXT("Linke Maustaste ausholen und loslassen")},
        {TEXT("Violett"),TEXT("Die Violette Ashen"),TEXT("Sichelkämpferin"),TEXT("Springt das Tier aus der Ferne an.\nJeder Treffer federt sie zurück in den nächsten Sprung."),TEXT("_Violett"),TEXT("/Game/Maps/Violettgrat"),
            EWaffe::Sicheln,.94,6.,7.,2.9,.30,0.,0.,0.,1.,2.7,TEXT("Angriffe"),TEXT("Linke Maustaste halten, Tier anvisieren, loslassen zum Sichelsprung")}};
    return All[FMath::Clamp(I,0,Zahl-1)];
}
}
