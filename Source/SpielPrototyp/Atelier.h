#pragma once
#include "GroveArt.h"

// Direct bridge for the Blender sources in /Blender. Bind locations are
// in centimetres, +X forward. Each vertex blends at most two joints.
namespace GroveArt {
struct Sculpture
{
    struct Point { FVector3f P,N; FColor Pigment; uint8 J,K,Weight,Palette; };
    TArray<Point> Vert;
    TArray<int32> Index;
    TArray<V> Bind;
    explicit Sculpture(const TCHAR* Name);
    void Stamp(Mesh& dst,V at,FQuat q=FQuat::Identity,V size=V(1.)) const;
};
struct Rig
{
    const Sculpture& Shape;
    FTransform Bones[24];
    explicit Rig(const Sculpture& shape):Shape(shape){}
    void Set(int i,V origin,FQuat q)
    {
        if(Shape.Bind.IsValidIndex(i)) Bones[i]=FTransform(q,origin-q.RotateVector(Shape.Bind[i]));
    }
    void Link(int i,V a,V b) {Set(i,a,FQuat::FindBetweenNormals(-Up,(b-a).GetSafeNormal()));}
    void Draw(Mesh& dst,int style=0) const;
};
const Sculpture& ArrowMesh();
void Arrow(Mesh& dst,V tip,V forward,double scale=1.);
}
