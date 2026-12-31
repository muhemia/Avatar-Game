#include "GroveCameraArm.h"
#include "GroveView.h"
#include "Kismet/GameplayStatics.h"

void UGroveCameraArm::UpdateDesiredArmLocation(bool Trace, bool Lag, bool RotateLag, float Dt)
{
    const FVector pivot=GetComponentLocation()+TargetOffset;
    const FVector delta=pivot-LastPivot;
    if (!Initialized || !Lag || delta.SizeSquared()>FMath::Square(500.))
    {
        Trail=FVector::ZeroVector;
        Reach=1.;
    }
    else
    {
        Trail=Trail*std::exp(-GroveView::FollowRate*Dt)-delta*GroveView::TrailWeight(Dt);
        Trail=Trail.GetClampedToMaxSize(GroveView::MaxTrail);
    }
    Initialized=true;
    LastPivot=pivot;
    // Keep the trace origin at the pawn. Only the desired endpoint trails the movement.
    const FVector base=SocketOffset;
    SocketOffset+=GetTargetRotation().UnrotateVector(Trail);
    Super::UpdateDesiredArmLocation(Trace,false,RotateLag,Dt);
    SocketOffset=base;
}

FVector UGroveCameraArm::BlendLocations(const FVector& Desired, const FVector& Hit, bool Blocked, float Dt)
{
    const FVector ray=Desired-LastPivot;
    const double clear=Blocked ? FMath::Clamp((Hit-LastPivot).Dot(ray)/FMath::Max(1.,ray.SizeSquared()),0.,1.) : 1.;
    const double seconds=Dt/FMath::Max(.01f,UGameplayStatics::GetGlobalTimeDilation(this));
    Reach=GroveView::SafeReach(Reach,clear,seconds);
    return Reach==1. ? Desired : LastPivot+ray*Reach;
}
