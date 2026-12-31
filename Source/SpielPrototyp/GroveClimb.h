#pragma once
#include "CoreMinimal.h"

// Custom movement mode 0 belongs to the rope. Positions refer to the collision capsule.
struct FClimbState
{
    enum Phase : uint8 { Hold=1, Rise, Ledge, Pull, Reach };
    Phase Mode=Hold;
    FVector Normal=FVector::ZeroVector, Goal=FVector::ZeroVector, Corner=FVector::ZeroVector;
    double Up=0., Side=0., Carry=0., RiseLeft=0., Age=0., Lost=0., Progress=0.;
    double Lean=0., Rest=0., Jam=0., JamZ=0.;  // Reach: round an overhang or out of a cleft to the next hold (Corner, then Goal). Jam: time since the height JamZ was noted. Lean: tilt of the face in degrees, 0 upright. Rest: pause until the next upward leap.
    bool Edge=false, Over=false, Low=false, Spent=false;
};
