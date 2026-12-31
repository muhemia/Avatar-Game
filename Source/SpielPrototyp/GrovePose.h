#pragma once
#include "Atelier.h"

// Small pose helpers shared by the visible animals.
namespace VelisPose
{
using namespace GroveArt;
inline double Ease(double x){x=FMath::Clamp(x,0.,1.);return x*x*(3.-2.*x);}
inline FQuat Pitch(double Degrees){return FRotator(Degrees,0,0).Quaternion();}
// Middle joint of a two-bone chain. The far end is pulled in when it is out of reach.
inline V Middle(V start,V& end,V pole,double a,double b)
{
    const V d=(end-start).GetSafeNormal(1.e-6,-Up);
    const double r=FMath::Clamp((end-start).Size(),FMath::Abs(a-b)+.5,(a+b)*1.045);
    end=start+d*r;
    const double h=FMath::Min(a,(a*a-b*b+r*r)/(2.*r));
    return start+d*h+V::VectorPlaneProject(pole,d).GetSafeNormal()*sqrt(FMath::Max(0.,a*a-h*h));
}
struct FBody {const TCHAR* A;const TCHAR* B;double R;};
}
