#pragma once
#include "CoreMinimal.h"

// Custom movement mode 0 belongs to the rope. Positions refer to the collision capsule.
struct FClimbState
{
    enum Phase : uint8 { Hold=1, Rise, Ledge, Pull };
    Phase Mode=Hold;
    FVector Normal=FVector::ZeroVector, Goal=FVector::ZeroVector, Corner=FVector::ZeroVector;
    double Up=0., Side=0., Carry=0., RiseLeft=0., Age=0., Lost=0., Progress=0.;
    bool Edge=false, Over=false, Low=false, Spent=false;
};
