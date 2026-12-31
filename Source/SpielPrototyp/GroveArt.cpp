#include "GroveArt.h"
#include "GameFramework/Actor.h"

namespace GroveArt
{
void Mesh::Tube(std::initializer_list<Ring> rings,int sides,V across)
{
    for (auto r=rings.begin();r!=rings.end();++r)
    {
        auto a=r==rings.begin()?r:r-1;
        auto b=r+1==rings.end()?r:r+1;
        const V axis=(b->p-a->p).GetSafeNormal();
        across=V::VectorPlaneProject(across,axis).GetSafeNormal();
        if (across.IsNearlyZero()) across=axis.Cross(FMath::Abs(axis.Z)>.8?East:Up).GetSafeNormal();
        const V depth=axis.Cross(across);
        const double inv=1./FMath::Max(.01,V::Distance(b->p,a->p));
        const int base=P.Num();
        for (int j=0;j<sides;j++)
        {
            const double angle=2*UE_PI*j/sides,x=cos(angle),y=sin(angle);
            const V normal=across*x/FMath::Max(.01,r->width)+depth*y/FMath::Max(.01,r->depth);
            const V slope=axis*inv*((b->width-a->width)*x*x/FMath::Max(.01,r->width)+(b->depth-a->depth)*y*y/FMath::Max(.01,r->depth));
            Add(r->p+across*x*r->width+depth*y*r->depth,(normal-slope).GetSafeNormal(),r->color);
            if(r!=rings.begin())
            {
                const int u=base+j,v=base+(j+1)%sides;
                Quad(u-sides,u,v,v-sides);
            }
            if(j>=2)
            {
                if(r==rings.begin()) Face(base,base+j-1,base+j);
                if(r+1==rings.end()) Face(base,base+j,base+j-1);
            }
        }
    }
}

void Mesh::Rod(V a,V b,double r,double tip,C c,int sides)
{
    if (!a.Equals(b,.001)) Tube({{a,r,r,c},{b,tip,tip,c}},sides);
}

void Mesh::Oval(V p,V size,C c,int sides,int rows,FQuat q,double rough)
{
    for(int k=0;k<=rows;k++)
    {
        const double lat=UE_PI*(double(k)/rows-.5);
        const int base=P.Num();
        for(int j=0;j<sides;j++)
        {
            const double a=2*UE_PI*(j+.22*(k%2))/sides;
            const V d=Dir(a)*cos(lat)+Up*sin(lat);
            const double m=1+rough*(.6*sin(j*14.77+k*27.33+p.X)+.4*cos(j*22.+p.Y));
            Add(p+q.RotateVector(d*size*m),q.RotateVector((d/size).GetSafeNormal()),Shade(c,m*(.87+.13*d.Z)));
            const int u=base+j,v=base+(j+1)%sides;
            if(k) Quad(u-sides,u,v,v-sides);
        }
    }
}

void Mesh::Leaf(V base,V mid,V tip,V breadth,C c,C end,int steps)
{
    for(int i=0;i<=steps;i++)
    {
        const double t=double(i)/steps;
        const V p=Mix(Mix(base,mid,t),Mix(mid,tip,t),t);
        const V n=Mix(mid-base,tip-mid,t).Cross(breadth).GetSafeNormal();
        const V w=breadth*(.009+sin(UE_PI*t)*(1.26-.6*t));
        const C color=Mix(c,end,t);
        const int a=Add(p-w,n,Shade(color,.8));
        Add(p+n*w.Size()*.37,n,Shade(color,1.22));
        Add(p+w,n,Shade(color,.96));
        if(i){Quad(a-3,a-2,a+1,a); Quad(a-2,a-1,a+2,a+1);}
    }
}

void Mesh::Commit(UProceduralMeshComponent* part,bool collision,bool animate)
{
    const auto* old=part->GetProcMeshSection(0);
    if(P.IsEmpty()) { if(old) part->ClearMeshSection(0); return; }
    if(animate && old && old->ProcVertexBuffer.Num()==P.Num() && old->ProcIndexBuffer.Num()==I.Num())
        part->UpdateMeshSection(0,P,N,{},Colors,{});
    else
        part->CreateMeshSection(0,P,I,N,{},Colors,{},collision);
}
UProceduralMeshComponent* NewMesh(AActor* actor,UMaterialInterface* material,bool solid)
{
    auto* part=NewObject<UProceduralMeshComponent>(actor);
    part->SetupAttachment(actor->GetRootComponent());
    part->bUseComplexAsSimpleCollision=true;
    part->SetCollisionProfileName(solid ? TEXT("BlockAll") : TEXT("NoCollision"));
    part->SetGenerateOverlapEvents(false);
    part->SetCanEverAffectNavigation(false);
    part->SetMaterial(0,material);
    part->RegisterComponent();
    return part;
}
}
