#pragma once
#include "CoreMinimal.h"

// Snapshot after GroveMovement. All distances in centimetres relative to the capsule centre.
struct FAshenFrame
{
    bool Bake=false;
    double Ground=0, Phase=0, Sprint=0, Drive=0, Curve=0;
    double Fabric=0, FabricRate=0, PreviousSpeed=0, Blink=0, Focus=0;
    bool Edge=false;
    double LipHeight=0.;
    bool Ready=false, Loaded=false;
    FQuat Pelvis=FQuat::Identity, Spine=FQuat::Identity, Look=FQuat::Identity, Turn=FQuat::Identity;
    FVector Hip{}, Feet[2]{}, Hands[2]{}, Aim{1,0,0}, ArrowTip{};
    double FootPitch[2]{}, SpinDrop=0, Pace=0, Run=0, Low=0, Hang=0, Wall=0, Climb=0;
    // Drives the authored takes only. Never read by movement, aiming or contacts.
    double Slide=0, Brace=0, Lead=1, Floor=108;
    double PullUp=0, Step=0, RollPhase=0, RollPose=0, Recoil=0, Trail=0, TrailRate=0, Kneel=0;
    // Walking and sneaking gait, and everything the other two weapons need. Weapon like Held::EWaffe.
    double Walk=0, Sneak=0;
    int Weapon=0;
    double Scale=1, Base=-108;
    double Arms=0, Throw=0, Spent=0, Slash=0, SlashAt=0, Leap=0;
    int SlashKind=0;
    double Time=0, Stride=0, Pull=0, Present=0, Draw=0, Fit=0, Take=0, Air=0, Tuck=0, Lift=0, Side=0;
};
