#include "Atelier.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"

namespace GroveArt {
Sculpture::Sculpture(const TCHAR* name)
{
    static_assert(sizeof(Point)==32);
    TArray<uint8> buffer;
    FString path=FPaths::ProjectContentDir()/TEXT("Atelier")/(FString(name)+TEXT(".grove"));
    if(!FFileHelper::LoadFileToArray(buffer,*path) || buffer.Num()<16)
    {
        UE_LOG(LogTemp,Error,TEXT("Missing Blender export %s"),*path);return;
    }
    FMemoryReader in(buffer);
    uint32 tag,n,t,b; in<<tag<<n<<t<<b;
    if(tag!=0x34484e4d || b>24 || n>100000 || t>900000 || 16+12*b+32*n+4*t!=uint32(buffer.Num()))
    {
        UE_LOG(LogTemp,Error,TEXT("Invalid Blender export %s"),*path);return;
    }
    for(uint32 i=0;i<b;++i)
    {
        float x,y,z;in<<x<<y<<z;Bind.Add(V(x,y,z));
    }
    Vert.SetNumUninitialized(n); Index.SetNumUninitialized(t);
    in.Serialize(Vert.GetData(),32*n);in.Serialize(Index.GetData(),4*t);
    for(auto& p:Vert)
    {
        check(p.J<24 && p.K<24);
        FColor c(p.Pigment.B,p.Pigment.G,p.Pigment.R,p.Pigment.A);
        p.Pigment=C::FromSRGBColor(c).ToFColor(false);
    }
    for(int id:Index) check(uint32(id)<n);
    UE_LOG(LogTemp,Display,TEXT("Atelier %s, %d points"),name,n);
}
void Sculpture::Stamp(Mesh& dst,V at,FQuat q,V size) const
{
    int start=dst.P.Num();
    for(const Point& p:Vert)
    {
        dst.P.Add(at+q.RotateVector(V(p.P)*size));
        dst.N.Add(q.RotateVector((V(p.N)/size).GetSafeNormal()));
        dst.Colors.Add(p.Pigment);
    }
    for(int a:Index)dst.I.Add(start+a);
}
void Rig::Draw(Mesh& dst,int style) const
{
    int start=dst.P.Num();
    const C tones[]={Dye(0xa26dbd),Dye(0xb482db),Dye(0xeb9f41),Dye(0x73a265)};
    const C locks[]={Dye(0xebe2fe),Dye(0xeee2fc),Dye(0x482f24),Dye(0x18373b)};
    for(const auto& p:Shape.Vert)
    {
        V v=Bones[p.J].TransformPosition(V(p.P));
        V n=Bones[p.J].TransformVector(V(p.N));
        if(p.Weight)
        {
            double t=p.Weight/255.;
            v=Mix(v,Bones[p.K].TransformPosition(V(p.P)),t);
            n=Mix(n,Bones[p.K].TransformVector(V(p.N)),t).GetSafeNormal();
        }
        dst.P.Add(v);dst.N.Add(n);
        FColor c=p.Pigment;
        if(style>0 && p.Palette)
            c=Shade(p.Palette==1?tones[style]:locks[style],(p.Palette==1 ? c.R/115. : c.R/25.)).ToFColor(false);
        dst.Colors.Add(c);
    }
    for(int a:Shape.Index)dst.I.Add(start+a);
}
const Sculpture& ArrowMesh(){static Sculpture briar(TEXT("Briar"));return briar;}
void Arrow(Mesh& dst,V tip,V forward,double scale)
{
    ArrowMesh().Stamp(dst,tip-forward*117*scale,forward.ToOrientationQuat(),V(scale));
}
}
