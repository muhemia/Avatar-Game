#pragma once
#include "CoreMinimal.h"

// What differs from map to map in words and places: lessons, practice blossom, title views, names of the animals.
// One row per map in GroveBiom.cpp. A new biome adds its row and nothing else. Unknown maps use the first row, the Leuchtwald.
namespace Biom
{
inline constexpr int32 Schritte=8;
// Stand: where the hunter returns to after a fall, floor height. Goal: marker for the eye.
// Art: what the lesson asks for, see UGroveReise::Teach. -1: the one with the number of its place.
struct FLektion {const TCHAR* Key;const TCHAR* Text;const TCHAR* More;const TCHAR* Praise;FVector Stand;double Yaw;FVector Goal;int32 Art=-1;};
struct FFahrt {FVector From,To;FRotator A,B;double Lens,Time;};
struct FTierText
{
    const TCHAR* Name;      // Velis
    const TCHAR* Artikel;   // der Panzerkeiler
    const TCHAR* Vorspann;  // line in the opening film
    const TCHAR* Hinweis;   // display, after choosing it with J
    const TCHAR* Notiz;     // journal
};
struct FWeitere {const TCHAR* Key;const TCHAR* Name;};
struct FBiom
{
    const TCHAR* Karte;     // name of the level without path
    const TCHAR* Name;
    // Foot of the first ramp and its direction. The lessons measure how far the hunter has come along this line.
    // Distances are the same on every map: ramp to 2800, jump, 3400 to 5200, wall, 6350 to 8000, vine, landing 9195, tower 11400.
    FVector2D Weg;double Wegrichtung;
    FLektion Lektion[Schritte];
    FVector Bluete;
    FFahrt Titel[4];
    FVector Flug,FlugDrift,FlugZiel;    // first view of the opening film
    const TCHAR* Auftakt;
    const TCHAR* Schluss;
    const TCHAR* Gabe;
    FTierText Tier[3];
    const TCHAR* Suche;     // first hint for the fleeing animal
    const TCHAR* Verfolge;
    const TCHAR* Locke;     // hint for the fighter
    const TCHAR* Warnung;
    const TCHAR* Rast;      // the bird sits
    const TCHAR* WeitereTitel;
    FWeitere Weitere[3];    // journal of the other animals, key as in AWaldtier::Buch
    // For a first path that bends or climbs: its points at the distances of Stationen, z is the height of the trail below.
    // Empty: a straight line along Wegrichtung at height 0.
    FVector Kurve[8]={};
    int32 Anzahl=Schritte;  // lessons used, the last one is always the blossom
};
const FBiom& Of(const UWorld* World);
const FBiom& Von(const FString& Map);
// How far the hunter has come along the first path, and the height of the trail there.
void Fortschritt(const FBiom& Biom,const FVector& At,double& Way,double& Ground);
}
