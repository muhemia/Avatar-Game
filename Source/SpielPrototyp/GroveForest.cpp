#include "GroveArt.h"
#include "GroveMotion.h"
#include "Atelier.h"
#include "Engine/World.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Math/RandomStream.h"

namespace GroveArt
{
static double Ease(double a,double b,double v)
{
    const double t=FMath::Clamp((v-a)/(b-a),0.,1.);
    return t*t*(3.-2.*t);
}
static double Stream(double x) {return 1290.+230.*sin(x*.00091)+180.*sin(x*.00136);}
static double Bank(double x,double y){return FMath::Abs(y-Stream(x))-325.-94.*sin(x*.0021);}
static double West(double x){return -2270.-920.*Ease(-4020,1800,x)*(1.+sin(.00083*x));}
static double EastBank(double x){return 2590.+770.*Ease(4100,7600,x)*(1.+sin(.00078*x));}
static double Path(double x,double y)
{
    const double centre=FMath::Abs(y-98.*sin(x*.002)-72.*cos(x*.001));
    double edge=FMath::Min(FMath::Abs(y-West(x)),FMath::Abs(y-EastBank(x)));
    // Two diagonals from the starting glade plus crossings and an outer ring.
    const double start=FMath::Abs(x+9970-FMath::Abs(y)*.97);
    edge=FMath::Min(edge,start*.7+FMath::Max(0.,FMath::Abs(y)-2680.)+FMath::Max(0.,-10300.-x));
    for(double cross:{-6140.,-1870.,1440.,5610.,9370.})
            edge=FMath::Min(edge,FMath::Abs(x-cross-430*sin(y*.00093))+FMath::Max(0.,FMath::Abs(y)-7300.));
    const double ring=FMath::Abs(V(x*.70,y,0).Size()-6930.);
    return FMath::Min(centre,FMath::Min(ring*.77,edge*.77));
}

double Height(double x,double y)
{
    const double ridge=Ease(460,3600,FMath::Abs(y));
    const double r=FMath::Max(FMath::Abs(x),FMath::Abs(y));
    const double hill=210+155*sin(x*.0015+y*.00047)+108*cos(y*.0025)+34*sin(x*.0021-y*.0022);
    const double shore=Ease(-60,280,Bank(x,y));
    return -57.*(1.-shore)+shore*(hill*ridge*Ease(155.,640.,Path(x,y))*.68+Ease(260,820,FMath::Abs(y))*Ease(88.,415.,Path(x,y))*
            (10*cos(x*.0031+y*.002)))+Ease(10900,12450,r)*1350;
}

static void Ground(Mesh& soil,Mesh& river,FRandomStream& rng)
{
    constexpr int n=400;
    for(int i=0;i<=n;++i)
    for(int j=0;j<=n;++j)
    {
        const double x=62.5*i-12500,y=62.5*j-12500;
        const double z=Height(x,y);
        const V normal=V(Height(x-30,y)-Height(x+30,y),Height(x,y-30)-Height(x,y+30),60).GetSafeNormal();
        const double t=Path(x,y)+49*sin(x*.016)+rng.FRandRange(-32,32);
        C col=Mix(Dye(0x6a5246),Dye(0x213a32),Ease(105,340,t));
        col=Mix(col,Dye(0x59644b),Ease(260,350,t)*(.5+.5*cos(x*.004+y*.012)));
        col=Mix(Dye(0x2a3542),col,Ease(-20,110,Bank(x,y)));
        const int a=soil.Add({x,y,z},normal,Shade(col,rng.FRandRange(.76,1.18)));
        if(i && j) soil.Quad(a-n-2,a-n-1,a,a-1);
    }
    for(int i=0;i<=600;++i)
    for(int j=0;j<=22;++j)
    {
        const double x=40*i-12000, y=Stream(x)+(j-11)*60;
        const double wave=sin(y*.036+x*.021)+sin(y*.027-x*.019);
        C col=Mix(Dye(0x102e44,.03),Dye(0x2d6872,.04),Ease(-320,-20,Bank(x,y)));
        int a=river.Add({x,y,-18+wave},V(.05*cos(x*.12),.11*wave,1).GetSafeNormal(),col);
        if(i && j) river.Quad(a-24,a-23,a,a-1);
    }
}

struct Grove
{
    AActor* world;
    FRandomStream rng{854};
    Mesh wood,foliage,stone,bloom;
    const C bark=Dye(0x443336), moss=Dye(0x506a39), light=Dye(0xff8e26,.39);
    double R(double a,double b){return rng.FRandRange(a,b);}
    void Box(V p,V size,bool ignoreCamera=false)
    {
        auto* b=NewObject<UBoxComponent>(world);
        b->SetupAttachment(world->GetRootComponent());
        b->SetRelativeLocation(p); b->InitBoxExtent(size*.5);
        b->SetCollisionProfileName(TEXT("BlockAll"));
        if(ignoreCamera) b->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
        b->SetCanEverAffectNavigation(false);b->RegisterComponent();
    }
    void Lamp(V p,float intensity,float range)
    {
        auto* l=NewObject<UPointLightComponent>(world);
        l->SetMobility(EComponentMobility::Movable); l->SetCastShadows(false);
        l->SetWorldLocation(p); l->SetIntensity(intensity); l->SetAttenuationRadius(range);
        l->SetLightColor(Dye(0xff862d)); l->RegisterComponent();
    }
    void Herb(V p,double size,int count,bool ember)
    {
        double spin=R(0,6);
        const bool indigo=R(0,1)<.27;
        C c=indigo?Dye(0x342446):Dye(0x113335);
        C e=indigo?Dye(0x9b69b4):Dye(0x559966);
        for(int i=0;i<count;i++)
        {
            V d=Dir(spin+i*2.4);
            const double len=size*R(.61,1.12);
            const double rise=R(.3,1.08);
            const V mid=p+(d*.31+Up*1.12)*len,tip=p+(d+Up*rise)*len;
            const V across=Up.Cross(d)*len*R(.09,.24);
            foliage.Leaf(p,mid,tip,across,ember?Dye(0xa12818,.07):c,ember?light:e,3);
            if(ember) bloom.Rod(p+Up*len*.18,tip,.85,.23,light,4);
        }
    }
    void Fern(V p,double size)
    {
        for(int i=0;i<6;i++)
        {
            V d=Dir(i*2.4+p.X),side=d.Cross(Up);
            double len=size*R(.6,1.25);
            V mid=p+(d*.5+Up*.93)*len,tip=p+(d+Up*R(.05,.5))*len;
            C c=R(0,1)>.25?Dye(0x478766):Dye(0x8272b6);
            foliage.Leaf(p,mid,tip,side*len*.028,Dye(0x2a4540),c);
            for(int j=1;j<=7;++j)
            {
                double t=j/8.;
                V a=Mix(Mix(p,mid,t),Mix(mid,tip,t),t);
                for(double s:{-1.,1.})
                {
                    V b=a+(side*s*(.31-.23*t)+d*.18)*len;
                    foliage.Leaf(a,(a+b)*.5+Up*len*.09,b,d*len*.053,Dye(0x254338),c,2);
                }
            }
        }
    }
    void Mushroom(V p,double size)
    {
        const C top=Dye(0x824133);
        bloom.Tube({{p,size*.38,size*.38,Dye(0xad4f20,.10)},
            {p+Up*size*.15,size,size,light},{p+Up*size*.2,size,size,Dye(0xffc364,.35)},
            {p+Up*size*.27,size*.96,size*.96,top},{p+Up*size*.43,size*.64,size*.64,top},
            {p+Up*size*.5,size*.21,size*.21,Dye(0xb96537)}},14);
    }
    void Boulder(V p,V size,bool big=false)
    {
        const double a=R(-.26,.26);
        FQuat q=FRotator(a*42,R(-180,180),a*53).Quaternion();
        C rock=Shade(Dye(0x404552),R(.68,1.23));
        stone.Oval(p,size,rock,big?11:7,big?7:4,q,.22);
        if(size.Z>40) foliage.Oval(p+Up*size.Z*.71,size*V(.81,.8,.36),Shade(moss,R(.65,1.)),8,4,q,.19);
    }
    void Crown(V p,double radius,double angle)
    {
        static Sculpture cap(TEXT("Shelf"));
        for(int i=0;i<8;i++)
        {
            V d=Dir(angle+1.24*i);
            V pad=p+d*(radius+76.)+Up*(107+111*i);
            const double scale=i==7?1.39:1.13;
            cap.Stamp(bloom,pad,FQuat(Up,angle+1.24*i),V(scale,scale,1));
            Box(pad-Up*9,V(161*scale,161*scale,20),true);
            if(i%3==0)Lamp(pad+Up*48,278,249);
        }
        // A broad departure perch leads back out over the clearing.
        V d=Dir(angle+8*1.24);
        for(int k=0;k<4;k++)
        {
            V b=p+d*(radius+85.+k*161.)+Up*971;
            wood.Oval(b-Up*31,V(162,149,43),moss,12,5);
            Box(b-Up*15,V(218,218,38),true);
        }
    }
    void Tree(V p,double r,double h,bool close)
    {
        V drift=Dir(R(0,6.28))*r*R(.5,2.4);
        const C base=Dye(0x251f29);
        const C high=Shade(bark,R(.9,1.25));
        V toe=p-Up*85, trunk=p+Up*h*.32, fork=p+Up*h*.61+drift, top=p+Up*h+drift*.7;
        if(close)
        {
            static const Sculpture elder(TEXT("Elder"));
            elder.Stamp(wood,p,FQuat(Up,p.X*.01),V(r/103.,r/103.,h/2800.));
        }
        else wood.Tube({{toe,r*1.62,r*1.46,base},{p+Up*r*1.48,r,r,bark},
            {trunk,r*.84,r*.9,high},{fork,r*.63,r*.68,bark},{top,r*.28,r*.33,high}},close?14:8);
        if(p.GetAbsMax()<12350)
        {
            auto* b=NewObject<UCapsuleComponent>(world);
            b->SetupAttachment(world->GetRootComponent());
            b->SetRelativeLocation(p+Up*(h*.46));b->InitCapsuleSize(r*.94,h*.51);
            b->SetCollisionProfileName(TEXT("BlockAll"));b->SetCanEverAffectNavigation(false);b->RegisterComponent();
        }
        if(close)return;
        for(int i=0;i<(close?6:3);i++)
        {
            V d=Dir(p.Y+i*2.4);
            V a=Mix(trunk,fork,R(.21,1.));
            V b=a+d*r*2.29+Up*r*.92;
            V e=b+d*r*R(1.6,3.8)+Up*r*R(.1,2.61);
            wood.Tube({{a,r*.42,r*.51,base},{b,r*.31,r*.29,high},{e,r*.09,r*.12,bark}},7);
            for(int j=0;j<(close?5:3);j++)
            {
                const double k=r*R(1.25,2.86);
                V o=e+Dir(j*2.4)*r*1.7+Up*R(0.,r*1.27);
                foliage.Oval(o,V(k,k*.86,k*.51),Shade(Dye(0x16483d),R(.69,1.65)),8,4,FQuat::Identity,.33);
                if(close) for(int leaf=0;leaf<12;leaf++)
                {
                    V f=Dir(leaf*2.4);
                    foliage.Leaf(o+f*k*.39,o+f*k*.86,o+f*k*1.23-Up*k*R(.2,.76),
                        Up.Cross(f)*k*.19,Dye(0x1d403b),Dye(0x40836a),2);
                }
            }
            if(close && i%2==0)
            {
                V end=b-Up*R(244.,630.);
                if(FMath::Abs(b.Y)>450. && end.Z>320)
                {
                    wood.Rod(b,end,6,2,Dye(0x284032));
                    for(int j=1;j<16;j++)
                    {
                        V o=Mix(b,end,j/16.),f=Dir(j*2.4);
                        foliage.Leaf(o,o+f*32,o+f*43-Up*62,Up.Cross(f)*20,Dye(0x184236),Dye(0x497e47),3);
                    }
                }
            }
        }
        foliage.Oval(top,V(4*r,3.8*r,1.6*r),Dye(0x255347),10,5,FQuat::Identity,.26);
    }

    void Trail()
    {
        for(int i=0;i<UE_ARRAY_COUNT(GroveMotion::VineX);i++)
        {
            const double x=GroveMotion::VineX[i], side=i%2 ? 1. : -1.;
            const double lane=GroveMotion::VineY[i];
            V p(x,lane+side*870,0);
            Tree(V(x,p.Y,Height(x,p.Y)),165,2850,true);
            wood.Tube({{p+Up*760,130,160,bark},{V(x,lane+side*510,990),103,90,bark},
                {V(x,lane+side*40,1040),61,75,moss},{V(x,lane-side*290,1090),21,33,moss}},11,East);
            for(double s:{-1.,1.})
                for(int j=0;j<7;j++)
                    Herb(V(x-600+j*70,lane+s*(215+25*cos(j)),0),R(24,56),6,true);
            Lamp(V(x,lane,180),670,420);
        }
        // Fallen cedar, duck-under arch, and a wall with a broken basalt edge.
        wood.Rod(V(-8100,-290,18),V(-8100,275,28),53,44,bark,14);
        Box(V(-8100,0,33),V(90,540,66));
        for(int j=0;j<7;j++) Mushroom(V(-8125,-225+j*79,57),R(14,32));
        wood.Tube({{V(-2890,-570,0),120,127,bark},{V(-2890,-310,189),85,85,bark},
                {V(-2890,0,213),83,78,moss},{V(-2890,310,204),85,85,bark},
                {V(-2890,550,72),98,115,bark}},13,East);
        Box(V(-2890,0,197),V(153,635,156),true);
        for(double s:{-1.,1.})
        {
            Box(V(-2890,s*415,92),V(157,226,210));
            for(int j=0;j<4;j++) Mushroom(V(-2950,s*(265+j*55),200-j*35),47);
            Box(V(3010,s*523,306),V(2320,446,635));
            for(int j=0;j<12;j++)
            {
                double x=1950+196*j;
                V a(x,s*545,-42),b=a+Up*R(660,870);
                stone.Tube({{a,265,185,Dye(0x282f41)}, {Mix(a,b,.65),250,179,Dye(0x455362)},
                    {b,217,152,Dye(0x506365)}},8,Right);
                foliage.Oval(b,V(172,216,54),moss,9,4,FQuat::Identity,.22);
                V mark(x,s*288,212+40*sin(j*.45));
                if(j%3==0)
                {
                    for(double dz:{-1.,1.})
                        bloom.Leaf(mark-East*43-Up*dz*29,mark-Up*18*dz,mark+East*3,Up*5,
                            Dye(0x128678,.15),Dye(0x9fe5dc,.43),7);
                }
                for(int n=0;n<4;++n)
                {
                    V root=mark+V(36+n*6,s*17,22-14*n);
                    V tip=root+V(10+8*sin(n+j),-s*24.,-35+9*sin(2*n+j));
                    bloom.Leaf(root,root-Right*s*35,tip,East*9,Dye(0x18564b),Dye(0x73c6bb,.11),5);
                }
            }
            for(int j=0;j<5;j++) Herb(V(1690-j*116,211*s,1),44,6,false);
        }
        // A wide, walkable branch after each swing. An uninterrupted route below.
        for(double x:{-4530.,1260.,8040.})
        {
            V a(x,-1020,211);
            Tree(V(x,-1020,Height(x,-1020)),176,2810,true);
            wood.Tube({{a,218,139,bark},{V(x,-488,302),290,95,bark},
                {V(x,0,307),345,41,moss},{V(x,315,310),270,30,moss}},12,East);
            Box(V(x,-55,306),V(595,699,66),true);
            for(int j=0;j<6;j++) Herb(V(x+R(-236,236),-280+j*23,335),47,7,false);
            for(int j=0;j<8;j++) Mushroom(V(x-290,-257+j*71,311),24);
        }
    }

    void Populate()
    {
        Trail();
        // Spiral ascents around seven old trees.
        for(V p:{V(-9030,-725,2.52),V(-7200,807,3.54),V(-6080,-3150,2.16),
            V(-2310,3440,3.71),V(420,-1170,2.54),V(5190,-2590,.24),V(7900,1220,3.61)})
        {
            double phi=p.Z;
            p.Z=Height(p.X,p.Y);
            Tree(p,163,3180,true);
            Crown(p,163,phi);
        }
        // Willow pools, outcrops and stepping stones alongside the new paths.
        static const Sculpture fan(TEXT("Fan"));
        for(int i=0;i<370;i++)
        {
            V p(R(-11200,11200),R(-8350,8350),0);
            if(i<110)p.Y=(i%2?EastBank(p.X):West(p.X))+(i%3?-1.:1.)*R(256.,632.);
            if(Path(p.X,p.Y)<211. || Bank(p.X,p.Y)<34.)continue;
            p.Z=Height(p.X,p.Y);
            fan.Stamp(foliage,p,FQuat(Up,R(0,6.28)),V(R(.52,1.23)));
        }
        for(double cross:{-9490.,-6000.,-1900.,1400.,5650.,9310.})
        {
            for(int j=-2;j<=2;++j)
            {
                V pad(cross+55*cos(j*2.7),Stream(cross)+j*185,-29);
                Boulder(pad,V(144,132,51));
                Box(pad,V(194,182,76),true);
            }
        }
        for(int i=0;i<46;i++)
        {
            V p(R(-10300,10300),(i%2?1:-1)*R(3900.,9780.),0);
            if(Path(p.X,p.Y)<380)continue;
            p.Z=Height(p.X,p.Y);
            double size=R(111.,245.);
            for(int j=-2;j<=2;++j)
            {
                V b=p+V(0,j*136.,-68);
                double h=size*(1.9-.45*FMath::Abs(j));
                Boulder(b,V(size,166,h),true);
                Box(b,V(size*1.45,218.,1.62*h));
            }
        }
        // Keep two long clearings for the trails on opposite sides of the creek.
        for(int i=0;i<16;++i)
        for(double side:{-1.,1.})
        {
            double x=R(-11760,11600),y=side<0 ? R(-1670,-990):R(2400,3110);
            if(Path(x,y)<388)continue;
            Tree({x,y,Height(x,y)},R(103,206),R(2180,3870),true);
        }
        for(V p:{V(-9590,1030,0),V(-7620,-1230,0),V(-550,1800,0),V(4650,-934,0)})
            Tree(V(p.X,p.Y,Height(p.X,p.Y)),183,3250,true);
        for(int i=0;i<263;++i)
        {
            double x=R(-13300,13300),y=i%2?R(-13600,-2020):R(3260,13400);
            if(Path(x,y)<310.)continue;
            Tree({x,y,Height(x,y)-36},R(80,244),R(1800,4100),false);
        }
        // Glacial outcrops and high banks hide the edge of the playable area.
        for(int k=0;k<4;k++)
        {
            V n=Dir(.5*UE_PI*k),t=n.Cross(Up);
            Box(n*12500+Up*1600,V(800,800,5400)+t.GetAbs()*24600);
            for(int j=-13;j<=13;j++)
            {
                V p=n*12900+t*(935*j);
                double h=R(1150,3020);
                Boulder(p,V(R(840,1550),R(930,1750),h),true);
                Tree(p+Up*840,R(148,274),R(2800,4660),false);
            }
        }
        for(int i=0;i<2100;i++)
        {
            double x=R(-11300,11300),y=i<670?Stream(x)+(i%2?1:-1)*R(206,590):R(-4100,4250);
            if(FMath::Abs(y)<330. || Path(x,y)<187.) continue;
            const double z=Height(x,y),size=R(6.,i%10==0?83.:35.);
            Boulder({x,y,z-4},V(1.47,1.14,.91)*size);
        }
        for(int i=0;i<8100;i++)
        {
            double x=R(-11500,11500),y=R(-10700,10700);
            if(i<2040)y=(i%2?1:-1)*R(180,820);
            else if(i<4550)y=(i%2?West(x):EastBank(x))+(i%3?1:-1)*R(229,881);
            if(Bank(x,y)<10 || Path(x,y)<157) continue;
            V p(x,y,Height(x,y)-4);
            bool lantern=i%15==0;
            double size=R(18.,y>530||y<-530?104.:54.);
            if(i%18==0) Fern(p,size*1.41);
            else Herb(p,size,6,lantern);
            if(lantern && i%10==0 && FMath::Abs(y)<680.) Lamp(p+Up*44,208,223);
        }
        for(int i=0;i<7400;i++)
        {
            double x=R(-11400,11400),y=R(-670,720);
            V p(x,y,Height(x,y)+2.);
            if(i%8==0 || Path(x,y)<185)
            {
                V d=Dir(i*2.4)*R(8,21);
                foliage.Leaf(p-d,p+Up*3.,p+d,Up.Cross(d)*.35,Dye(0x5c3726),Dye(0xb67632),2);
            }
            else for(int j=0;j<5;j++)
            {
                V d=Dir(j*2.4+i);
                foliage.Leaf(p,p+Up*21,p+d*R(13,28)+Up*R(11,42),Up.Cross(d)*3,
                    Dye(0x2a4639),Dye(0x759448),2);
            }
        }
    }
};

void Forest(UWorld* world,UMaterialInterface* earth,UMaterialInterface* river,UMaterialInterface* glow,UMaterialInterface* bark,UMaterialInterface* leaf)
{
    auto* a=world->SpawnActor<AActor>();
    auto* root=NewObject<USceneComponent>(a);
    a->SetRootComponent(root); root->RegisterComponent();
    Grove g{a};
    Mesh soil,water;
    Ground(soil,water,g.rng);
    // Each patch has a local index buffer and a shared row with its
    // neighbours. Keep collision and visible faces on exactly the same grid.
#if WITH_DEV_AUTOMATION_TESTS
    int tested=0,bad=0;
#endif
    for(int u=0;u<400;u+=100)
    for(int v=0;v<400;v+=100)
    {
        Mesh patch;
        for(int i=0;i<=100;++i)
        for(int j=0;j<=100;++j)
        {
            int k=(u+i)*401+v+j;
            int id=patch.P.Add(soil.P[k]);
            patch.N.Add(soil.N[k]); patch.Colors.Add(soil.Colors[k]);
            if(i && j)patch.Quad(id-102,id-101,id,id-1);
        }
        auto* terrain=NewMesh(a,earth,true);
        patch.Commit(terrain,true);
#if WITH_DEV_AUTOMATION_TESTS
        if(FParse::Param(FCommandLine::Get(),TEXT("MoonTest")) && FParse::Param(FCommandLine::Get(),TEXT("MoonLanes")))
        {
            // Trace the exported terrain alone. The visible triangle diagonal
            // goes from the cell's low-low corner to its high-high corner.
            for(int i=-18;i<18;i++) for(int j=-18;j<18;j++)
            {
                V sample(i*547.+12,j*546.-8,0);
                double x=(sample.X+12500)/62.5-u,y=(sample.Y+12500)/62.5-v;
                if(x<0. || y<0. || x>=100. || y>=100.)continue;
                int index=int(x)*101+int(y);
                double dx=FMath::Frac(x),dy=FMath::Frac(y);
                sample.Z=patch.P[index].Z*(1.-FMath::Max(dx,dy))+patch.P[index+102].Z*FMath::Min(dx,dy)
                    +patch.P[index+(dx>dy?101:1)].Z*FMath::Abs(dx-dy);
                FHitResult ground;
                tested++;
                if(!terrain->LineTraceComponent(ground,sample+Up*90,sample-Up*90,FCollisionQueryParams::DefaultQueryParam)
                   || FMath::Abs(ground.ImpactPoint.Z-sample.Z)>.5)bad++;
            }
        }
#endif
    }
#if WITH_DEV_AUTOMATION_TESTS
    if(tested)UE_LOG(LogTemp,Display,TEXT("TERRAIN triangles sampled=%d errors=%d"),tested,bad);
#endif
    auto* waterMesh=NewMesh(a,river);
    waterMesh->SetCastShadow(false);
    water.Commit(waterMesh);
    g.Populate();
#include "GrovePerch.inl"
#include "GroveIntercept.inl"
    g.wood.Commit(NewMesh(a,bark));
    g.stone.Commit(NewMesh(a,earth));
    g.foliage.Commit(NewMesh(a,leaf));
    g.bloom.Commit(NewMesh(a,glow));
}
}
