#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

namespace GroveArt
{
using V = FVector;
using C = FLinearColor;
inline const V Up(0,0,1), East(1,0,0), Right(0,1,0);
inline V Dir(double a) { return V(cos(a),sin(a),0); }
inline C Dye(uint32 rgb,double glow=0)
{
    C c = C::FromSRGBColor(FColor(rgb>>16,(rgb>>8)&255,rgb&255));
    c.A=float(glow);
    return c;
}
inline C Shade(C c,double m) { return C(c.R*m,c.G*m,c.B*m,c.A); }
inline C Mix(C x,C y,double t) { return x+(y-x)*float(t); }
inline V Mix(V x,V y,double t) { return x+(y-x)*t; }

struct Ring
{
    V p;
    double width,depth;
    C color;
    Ring(V a,double w,double d,C c):p(a),width(w),depth(d),color(c){}
};

// Swept cross-sections share vertices for smooth shading. The longitudinal
// frame is transported along a curve, so a lock of hair cannot flip at a pole.
struct Mesh
{
    TArray<V> P,N;
    TArray<int32> I;
    TArray<FColor> Colors;
    int32 Add(V p,V n,C c)
    {
        N.Add(n); Colors.Add(c.ToFColor(false)); return P.Add(p);
    }
    void Face(int a,int b,int c) { I.Add(a); I.Add(b); I.Add(c); }
    void Quad(int a,int b,int c,int d){Face(a,b,c);Face(a,c,d);}
    void Tube(std::initializer_list<Ring> rings,int sides=8,V across=Right);
    void Rod(V a,V b,double r,double tip,C c,int sides=7);
    void Oval(V p,V size,C c,int sides=9,int rows=6,FQuat q=FQuat::Identity,double rough=0);
    void Leaf(V base,V mid,V tip,V breadth,C c,C end,int steps=4);
    void Commit(UProceduralMeshComponent* part,bool collision=false,bool animate=false);
};
UProceduralMeshComponent* NewMesh(AActor* actor,UMaterialInterface* material,bool solid=false);
double Height(double x,double y);
void Forest(UWorld* world,UMaterialInterface* earth,UMaterialInterface* river,UMaterialInterface* glow,UMaterialInterface* bark,UMaterialInterface* leaf);
}
