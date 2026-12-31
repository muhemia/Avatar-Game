#pragma once
#include "CoreMinimal.h"
class UMaterialInterface;
class UProceduralMeshComponent;
struct FGroveVine;
#include "GroveMotion.h"

namespace GroveCourse
{
    constexpr int Stations=24;
    inline double Lane(int station){return station<22?(station-5)*4600.:station==22?87000.:100000.;}
    inline FVector Start(int station)
    {
        return FVector(0,Lane(station),GroveMotion::StartHeight+(station==8?850.:0.));
    }
    inline FVector Anchor(bool lab,int i)
    {
        if(!lab) return FVector(GroveMotion::VineX[i],GroveMotion::VineY[i],GroveMotion::AnchorZ);
        const double x[]={2900.,4750.,6650.,8600.,7600.,9530.};
        return FVector(x[i],Lane(i<4?9:10),GroveMotion::AnchorZ);
    }
    inline int Count(bool lab){return lab?6:UE_ARRAY_COUNT(GroveMotion::VineX);}
    const TCHAR* Name(int Station);
    const TCHAR* Hint(int Station);
    using Beams=TArray<TWeakObjectPtr<UProceduralMeshComponent>>;
    void Build(UWorld* World, UMaterialInterface* Material, Beams& Gates, TArray<FGroveVine>& Anchors);
}
