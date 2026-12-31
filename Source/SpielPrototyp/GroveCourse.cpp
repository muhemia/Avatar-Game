#include "GroveCourse.h"
#include "GroveArt.h"
#include "GroveVine.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"

namespace GroveCourse
{
using namespace GroveArt;

const TCHAR* Name(int Station)
{
    static const TCHAR* names[]={
        TEXT("Sprint  ·  420 m"),TEXT("Kurven"),TEXT("Sprungweiten"),TEXT("Doppelsprung"),
        TEXT("Wandlauf"),TEXT("Wandwechsel"),TEXT("Korridore"),TEXT("Slide"),
        TEXT("Landungen"),TEXT("Lianen"),TEXT("Kombination"),TEXT("Freifläche"),
        TEXT("Kletterwand"),TEXT("Wandaufstieg"),TEXT("Hindernisse"),TEXT("Runde Stämme"),
        TEXT("Verzweigungen"),TEXT("Lianenstaffel"),TEXT("Griffwechsel"),TEXT("Liane zur Kante"),
        TEXT("Slide zur Wand"),TEXT("Engstellen"),TEXT("Höhenwege  ·  3 km"),TEXT("Baumkronen")};
    return names[Station];
}
const TCHAR* Hint(int Station)
{
    static const TCHAR* hints[]={
        TEXT("W + Shift halten    ·    Querstriche alle 10 m"),
        TEXT("Den goldenen Bögen folgen    ·    M wechselt das Profil"),
        TEXT("An Gold abspringen    ·    Lücken von 4 bis 11 m"),
        TEXT("Kurz vor der Kante springen    ·    am höchsten Punkt erneut springen"),
        TEXT("Rechts an Türkis springen    ·    W + Shift halten    ·    Leertaste zum Abstoß"),
        TEXT("W + Shift und Sprung    ·    mit Leertaste zur anderen Wand, dann A oder D"),
        TEXT("Links anlaufen    ·    4, 6 und 9 m Abstand"),
        TEXT("C oder Strg vor Orange    ·    hinter dem Tor springen"),
        TEXT("Über die Kante laufen    ·    bei tiefen Stürzen rollt Ashen automatisch"),
        TEXT("E halten    ·    beim Aufschwingen mit Leertaste lösen"),
        TEXT("Gold springen    ·    Türkis laufen    ·    E greifen    ·    Orange rutschen"),
        TEXT("Drehungen mit W, S, A oder D und zwei Sprüngen vergleichen"),
        TEXT("Q an der Wand    ·    WASD klettern    ·    an der Kante W halten"),
        TEXT("An Gold springen    ·    mit W + Shift + Q an die Wand"),
        TEXT("Mit W und Q über die goldenen Kanten"),
        TEXT("Q zum Greifen    ·    A / D um den Stamm    ·    W zur Krone"),
        TEXT("Am schrägen Stamm hochklettern und rechts zum Ast wechseln"),
        TEXT("E halten    ·    fünf Lianen im Aufschwung verbinden"),
        TEXT("Bis zum goldenen Band klettern    ·    rückwärts abspringen und E halten"),
        TEXT("Von der Liane zur rechten Wand    ·    abstoßen und mit Q die Kante greifen"),
        TEXT("C am Pfeil    ·    hinter dem Tor springen    ·    Salto und Wandlauf"),
        TEXT("Unter dem Dach nach rechts hangeln    ·    am Spalt die Kante mit Q greifen"),
        TEXT("Links flach    ·    Mitte Technik    ·    Rechts hoch    ·    Q an Gold    ·    E an Lianen"),
        TEXT("Q am Stamm    ·    A / D herum    ·    W auf den Ast    ·    E zur Liane")};
    return hints[Station];
}

// Local dimensions are in centimetres. Every solid uses the exact same bounds for mesh and collision.
struct Track
{
    AActor* actor;
    UMaterialInterface* material;
    Beams& gates;
    Mesh geometry;
    double y=0.;
    const C deck=Dye(0x263e50),edge=Dye(0x527080),gold=Dye(0xffbf4f,.55),
        sea=Dye(0x32e4dc,.49),orange=Dye(0xff6843,.54),ink=Dye(0x102635),white=Dye(0xc3e6ee,.18);

    void Block(V centre,V size,C color,bool solid=false,bool ignoreCamera=false)
    {
        centre.Y+=y;
        const V half=size*.5;
        if(solid)
        {
            auto* box=NewObject<UBoxComponent>(actor);
            box->SetupAttachment(actor->GetRootComponent());
            box->SetRelativeLocation(centre);
            box->InitBoxExtent(half);
            box->SetCollisionProfileName(TEXT("BlockAll"));
            if(ignoreCamera)box->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
            box->SetCanEverAffectNavigation(false);
            box->RegisterComponent();
        }
        for(const V& n:{Up,-Up,East,-East,Right,-Right})
        {
            const V a=n.Z==0.?Up:East;
            const V b=a.Cross(n);
            const V p=centre+half*n;
            const C tint=Shade(color,n.Z>.5?1.:n.X!=0.?.73:.87);
            int k=geometry.Add(p-(a+b)*half,n,tint);
            geometry.Add(p+(a-b)*half,n,tint);
            geometry.Add(p+(a+b)*half,n,tint);
            geometry.Add(p+(b-a)*half,n,tint);
            geometry.Quad(k,k+1,k+2,k+3);
        }
    }
    void Pad(double start,double end,double z=0.,double width=1950.)
    {
        const double mid=(start+end)*.5;
        Block({mid,0,z-66},{end-start,width,132},deck,true);
        for(double s:{-1.,1.})
        {
            Block({mid,s*(width*.5-26),z+.5},{end-start,14,1},edge);
            Block({mid,s*width*.5,z-34},{end-start,4,9},sea);
        }
        for(double x=FMath::CeilToDouble(start/500.)*500.;x<end-12.;x+=500.)
        {
            Block({x,0,z+.55},{3,width-70.,1},ink);
            for(double s:{-1.,1.})
                Block({x,s*(width*.5-80),z+1},{9,110,1},white);
        }
        Block({end-28,0,z+1},{24,width-55,2},gold);
        Block({start+18,0,z+1},{13,width-55,2},sea);
    }
    void Mark(double x,C tint)
    {
        for(double s:{-1.,1.})
            for(int j=0;j<3;++j)
                geometry.Rod({x+j*48.-78.,y+105.*s,3.},{x+j*48.,y,3.},6,6,tint,5);
    }
    void Wall(double start,double end,double face)
    {
        const double sign=face>0.?1.:-1.,mid=(start+end)*.5;
        Block({mid,face+sign*50,405},{end-start,100,810},Dye(0x176370),true);
        for(double z:{50.,188.,790.})
            Block({mid,face-sign*1.5,z},{end-start,3.,z==188.?15.:6.},sea);
        for(double x=start+60.;x<end;x+=400.)
        {
            Block({x,face-sign,405},{6.,2.,804},ink);
            for(double s:{-1.,1.})
                geometry.Rod({x-32,y+face-sign*4.,296.+s*47.},{x+24,y+face-sign*4.,296.},6,6,sea,5);
        }
    }
    void Gate(double x)
    {
        Mesh deckMesh;
        Swap(deckMesh,geometry);
        Block({x,0,179},{145,910,121},orange,true,true);
        Block({x-73,0,181},{4,870,63},ink);
        for(int i=-3;i<=3;++i)
            for(double s:{-1.,1.})
                geometry.Rod({x-78.,y+i*110.+s*34.,205.},{x-78.,y+i*110.,166.},5,5,orange,5);
        auto* beam=NewMesh(actor,material);
        geometry.Commit(beam);
        gates.Add(beam);
        Swap(deckMesh,geometry);
        for(double s:{-1.,1.})
            Block({x,480.*s,120},{145,70,240},edge,true);
        Mark(x-520.,orange);
    }
};

#include "GroveCourseClimb.inl"
#include "GroveBranches.inl"
#include "GroveTour.inl"

void Build(UWorld* world,UMaterialInterface* material,Beams& gates,TArray<FGroveVine>& anchors)
{
    auto* a=world->SpawnActor<AActor>();
    auto* root=NewObject<USceneComponent>(a);
    a->SetRootComponent(root);root->RegisterComponent();
    Track t{a,material,gates};
    for(int lane=0;lane<12;lane++)
    {
        t.y=Lane(lane);
        if(lane==2 || lane==3)
        {
            double x=-1100.;
            for(double gap:{400.,620.,850.,1100.})
            {
                const double end=x+3200.;
                t.Pad(x,end,0.,1250.);
                t.Mark(end-255,t.gold);
                x=end+gap+(lane==3?690.:0.);
            }
            t.Pad(x,x+4000.,0.,1250.);
        }
        else if(lane==8)
        {
            t.Pad(-1100,1900,850); t.Pad(1900,4200,400); t.Pad(4200,6500,230);
            t.Pad(6500,9200); t.Pad(9200,12800,-550);
        }
        else t.Pad(-1100,lane==0?42000.:lane==11?9200.:lane==10?26500.:18000.,0.,lane==11?4100.:lane==1?3400.:1950.);
        if(lane==0)
        {
            for(int i=1;i<=41;++i)
            {
                t.Block({i*1000.,0,1.2},{11,1270,1},i%5?t.edge:t.gold);
                for(double s:{-1.,1.})
                {
                    t.Block({i*1000.,s*850.,165},{24,24,330},t.edge);
                    t.Block({i*1000.,s*850.,315},{28,28,44},i%5?t.sea:t.gold);
                }
            }
        }
        if(lane==1)
        {
            auto point=[&](double x){return V(x,t.y+910.*sin(.00055*x+.000000037*x*x),4);};
            for(double x=0;x<17800;x+=36.)
                for(double s:{-1.,1.})
                    t.geometry.Rod(point(x)+Right*s*223,point(x+36)+Right*s*223,6,6,t.gold,5);
        }
        if(lane==4 || lane==5)
        {
            t.Wall(1120.,lane==4?11100.:14500.,61.);
            if(lane==5)t.Wall(1120.,14500.,-439.);
            t.Mark(1290.,t.sea);
        }
        if(lane==6)
        {
            int n=0;
            for(double gap:{400.,600.,900.})
            {
                const double x=1150+n*4880.;
                t.Wall(x,x+2150.+n*600.,-61.);
                t.Wall(x,x+2150.+n*600.,gap-61.);
                t.Mark(x+200.,t.sea);
                ++n;
            }
        }
        if(lane==7)for(double x:{2500.,4990.,7050.,9600.,12900.})t.Gate(x);
        if(lane==10)
        {
            t.Block({1850,0,46},{100,1090,92},t.gold,true);
            t.Mark(1340,t.gold);
            t.Wall(2440,5630,61.);
            t.Wall(3050,5750,-440.);
            t.Gate(12500.);
            t.Gate(15500.);
        }
    }
    for(int i=0;i<Count(true);++i)
    {
        const V anchor=Anchor(true,i);
        t.y=anchor.Y;
        t.Block({anchor.X,0,1010},{52,1820,80},t.gold);
        for(double s:{-1.,1.})t.Block({anchor.X,900.*s,500},{45,45,1000},t.edge,true);
    }
    BuildClimbLanes(t,anchors);
    BuildTour(t,anchors);
    BuildBranches(t,anchors);
    BuildCanopyLab(t,anchors);
    t.geometry.Commit(NewMesh(a,material));
}
}
