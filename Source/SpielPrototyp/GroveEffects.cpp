#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "GameFramework/PawnMovementComponent.h"
#include "Sound/SoundWave.h"
#include "Kismet/GameplayStatics.h"
#include "Atelier.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "InputCoreTypes.h"

void AGroveGameMode::DrawHunt(AGroveRunner* runner)
{
    using namespace GroveArt;
    const V here=runner->GetActorLocation();
    Mesh m;
    for(auto& arrow:Arrows)
    {

        const auto& pose=Bodies[arrow.Animal];
        if((arrow.Animal==1 && Hog.Taken)||(arrow.Animal==2 && Bird.Taken))continue;
        const bool beast=arrow.Attached && arrow.Animal>0 && Beasts.IsValidIndex(arrow.Animal) && Beasts[arrow.Animal] && Rigs[arrow.Animal].World.Num();
        V point=arrow.Attached?pose.TransformPosition(arrow.Point):arrow.Point;
        V dir=(arrow.Attached?pose.TransformVector(arrow.Velocity):arrow.Velocity).GetSafeNormal();
        if(arrow.Attached && arrow.Animal==0 && Velis && VelisWorld.Num())
        {
            if(Claimed)continue;
            if(arrow.Bone==INDEX_NONE)SeatArrow(arrow);
            const FTransform frame(VelisWorld[arrow.Bone].GetRotation(),VelisWorld[arrow.Bone].GetLocation());
            point=frame.TransformPosition(arrow.Seat);dir=frame.TransformVector(arrow.Lay);
        }
        else if(beast)
        {
            if(arrow.Bone==INDEX_NONE)SeatArrow(arrow);
            const auto& seat=Rigs[arrow.Animal].World[arrow.Bone];
            const FTransform frame(seat.GetRotation(),seat.GetLocation());
            point=frame.TransformPosition(arrow.Seat);dir=frame.TransformVector(arrow.Lay);
        }
        if(arrow.Kind==1)
        {
            // The thrown spear, blade buried a hand deep once it sticks.
            const V tip=point+dir*(arrow.Fixed?22.:0.),flat=dir.Cross(Up).GetSafeNormal(1.e-6,Right);
            const C shaft=Dye(0x3a2418),gold=Dye(0xc98a34,.12),steel=Dye(0x5b534c),bind=Dye(0x5a3a22);
            m.Rod(tip-dir*232.,tip-dir*36.,1.3,1.6,shaft,8);
            m.Rod(tip-dir*152.,tip-dir*118.,2.1,2.1,bind,8);m.Rod(tip-dir*48.,tip-dir*36.,2.4,2.,gold,8);
            m.Oval(tip-dir*19.,V(20.,4.7,1.1),steel,10,5,FRotationMatrix::MakeFromXY(dir,flat).ToQuat());
            for(double s:{-1.,1.})m.Rod(tip-dir*38.,tip-dir*46.+flat*s*4.2,.9,.15,gold,5);
            if(!arrow.Fixed)m.Rod(tip-dir*420.,tip-dir*234.,.08,1.1,Dye(0xffdb94,.24));
            continue;
        }
        Arrow(m,point,dir);
        if(!arrow.Fixed)m.Rod(point-dir*205,point-dir*112,.08,.92,Dye(0xffdb94,.28));
    }
    for(int i=0;i<Prints.Num();i++)
    {
        if(Prints[i].Species!=Quarry)continue;
        V p=Prints[i].Point;p.Z=FloorOf(Prints[i])+5.;
        const bool blood=Prints[i].Red;
        if(blood || runner->Aiming || V::Dist2D(p,here)<640.)
        {
            // Same places and visibility as before. Splashes and leaves point along the flight.
            Track& print=Prints[i];
            const V forward=print.Direction.GetSafeNormal2D(1.e-6,East),side=forward.Cross(Up);
            FRandomStream dice(int32(print.Born*997.)+i*0);
            const double left=FMath::Clamp((print.Duration-(Time-print.Born))/2.5,0.,1.);
            const FQuat along=FRotationMatrix::MakeFromXZ(forward,Up).ToQuat();
            p.Z-=3.8;
            if(blood && print.Species==2 && Beasts.IsValidIndex(2) && Beasts[2])
            {
                // The wounded bird loses golden feathers that sail down and stay on the ground.
                const double age=Time-print.Born,high=FMath::Max(0.,FMath::Min(print.Point.Z-p.Z,2200.)-age*230.);
                const double turn=dice.FRandRange(0.f,6.3f),sway=high>0.?sin(age*3.4+turn):.4*sin(turn);
                const V at=p+Up*(high+2.)+Dir(turn+age*(high>0.?1.7:0.))*(high>0.?22.*sway:9.);
                const V vane=Dir(turn+(high>0.?age*2.2:0.)),across=vane.Cross(Up);
                m.Leaf(at-vane*13.,at+Up*(3.+5.*sway),at+vane*15.+Up*sway*3.,(across+Up*.5*sway).GetSafeNormal()*4.2,Dye(0xb9670f,.30*left+.04),Dye(0xffd25c,.75*left+.06),5);
                if(high<=0. && p.Z<print.Point.Z)m.Oval(p+vane.Cross(Up)*7.,V(4.5,3.4,1.),Dye(0xc20f18,.40*left+.05),7,3);
                continue;
            }
            if(blood)
            {
                const C fresh=Dye(0xc20f18,.42*left+.06),drop=Dye(0xff2a26,.62*left+.06);
                // From afar a splash is a speck of a few pixels, there a simpler shape does.
                const double gap=V::DistSquared2D(p,here);
                if(gap>FMath::Square(4500.)){m.Oval(p,V(12.,7.,1.4)*(.55+.45*left),fresh,6,2,along);continue;}
                m.Oval(p,V(8.5,6,1.4)*(.55+.45*left),fresh,9,4,along,.12);
                if(gap>FMath::Square(2200.))continue;
                double reach=9.;
                for(int k=0;k<6;++k)
                {
                    // Droplets thin out towards the direction of travel.
                    reach+=dice.FRandRange(4.f,8.5f);
                    const double r=(3.6-.45*k)*dice.FRandRange(.7f,1.2f)*(.5+.5*left);
                    m.Oval(p+forward*reach+side*dice.FRandRange(-7.f,7.f)*(1.-.12*k),V(r*1.7,r*.8,.9),drop,6,3,along);
                }
            }
            else
            {
                const C hollow=Dye(0x2f6f86,.30*left+.04);
                if(print.Species==1 && Beasts.IsValidIndex(1) && Beasts[1])
                {
                    // Broad paw with three claw marks, pressed deep into the litter.
                    const C pressed=Dye(0x7a3a12,.22*left+.03),claw=Dye(0xff9a3c,.55*left+.05);
                    for(double sign:{-1.,1.})
                    {
                        const V at=p+side*sign*44.+forward*sign*26.;V foot=at;double& deep=print.Paw[sign>0.];if(deep==UE_BIG_NUMBER)deep=GroundZ(at);foot.Z=deep+1.2;
                        m.Oval(foot,V(15.,12.,1.1),pressed,10,3,along);
                        for(int k=-1;k<=1;++k)
                        {
                            const V nail=foot+forward*(20.-2.*FMath::Abs(k))+side*k*8.5;
                            m.Oval(nail,V(6.5,3.6,1.1),pressed,7,3,along*FQuat(Up,k*.12));
                            m.Rod(nail+forward*5.+Up*.8,nail+forward*13.+side*k*1.5+Up*.4,1.5,.3,claw,4);
                        }
                    }
                    continue;
                }
                for(double sign:{-1.,1.})m.Oval(p+side*sign*3.4,V(8.,2.7,1.),hollow,8,3,along*FQuat(Up,sign*.10));
                // Golden fern leaves open where the hoof touched the ground.
                const double open=FMath::SmoothStep(0.,.7,Time-print.Born)*(.35+.65*left);
                for(int k=0;k<5;++k)
                {
                    const double a=(k-2)*.52+dice.FRandRange(-.12f,.12f),size=(25.-3.6*FMath::Abs(k-2))*open*dice.FRandRange(.85f,1.15f);
                    const V out=forward*cos(a)+side*sin(a);
                    m.Leaf(p+out*3.,p+out*size*.6+Up*(size*.34),p+out*size+Up*(size*.16),out.Cross(Up)*size*.17,Dye(0xd87412,.22*left+.03),Dye(0xffc04a,.60*left+.05),5);
                }
            }
        }
    }
    if(Claimed && Velis && Look.Dust>0. && Look.Dust<1.28)
    {
        // Gold dust rises from the animal and flows to the hunter.
        const V axis=FRotator(0,Heading,0).Vector();
        FRandomStream dice(77);
        for(int k=0;k<110;++k)
        {
            const double born=dice.FRandRange(0.f,.72f),age=(Look.Dust-born)/.55;
            const V from=Prey+axis*dice.FRandRange(-70.f,190.f)+axis.Cross(Up)*dice.FRandRange(-34.f,34.f)+Up*dice.FRandRange(8.f,58.f);
            const double turn=dice.FRandRange(0.f,6.3f),grain=dice.FRandRange(.7f,1.9f);
            if(age<=0. || age>=1.)continue;
            const V air=from+Up*(105.*age)+Dir(turn+5.*age)*(26.*sin(UE_PI*age));
            const V dust=Mix(air,here+Up*22.,FMath::SmoothStep(.35,1.,age));
            m.Oval(dust,V(grain*sin(UE_PI*FMath::Min(1.,age*1.15+.05))+.05),Dye(k%4?0xffb63d:0xfff0c0,.85),5,3);
        }
    }
    // The other two animals dissolve in the same way.
    for(int id=1;id<3;++id)
    {
        const double rest=id==1?Bulk.Dust:Wing.Dust;
        if(rest<=0. || rest>=1.28 || !Beasts.IsValidIndex(id) || !Beasts[id])continue;
        const V axis=FRotator(0,id==1?Yaw:FlightYaw,0).Vector(),heart=id==1?Pig:V(FlightPos.X,FlightPos.Y,GroundZ(FlightPos));
        const double wide=id==1?1.25:.5;
        FRandomStream dice(77+id);
        for(int k=0;k<(id==1?130:70);++k)
        {
            const double born=dice.FRandRange(0.f,.72f),age=(rest-born)/.55;
            const V from=heart+axis*dice.FRandRange(-150.f,170.f)*wide+axis.Cross(Up)*dice.FRandRange(-60.f,60.f)*wide+Up*dice.FRandRange(6.f,95.f)*wide;
            const double turn=dice.FRandRange(0.f,6.3f),grain=dice.FRandRange(.7f,2.f);
            if(age<=0. || age>=1.)continue;
            const V dust=Mix(from+Up*(105.*age)+Dir(turn+5.*age)*(26.*sin(UE_PI*age)),here+Up*22.,FMath::SmoothStep(.35,1.,age));
            m.Oval(dust,V(grain*sin(UE_PI*FMath::Min(1.,age*1.15+.05))+.05),Dye(k%4?0xffb63d:0xfff0c0,.85),5,3);
        }
    }
    // A small local cloud of drifting spores, wrapped around the player.
    for(int j=0;!Habitat && j<175;j++)
    {
        const double x=FMath::GridSnap(here.X-j*1351.,4200.)+j*1351.;
        const double y=FMath::GridSnap(here.Y-j*719.,4200.)+j*719.;
        V p(x+48*sin(Time+j*7.),y+87*cos(j+Time*.63),0);
        p.Z=GroundZ(p.X,p.Y)+104+((j*57)%545)+61*sin(Time*1.1+j);
        const double size=1.6*(.68+.32*cos(Time*2.+j));
        m.Oval(p,V(size),Dye(j%3==0?0x85e9fb:0xffad48,.75),4,2);
    }
    DrawGround(runner,m);
}

void AGroveGameMode::DrawGround(AGroveRunner* runner,GroveArt::Mesh& m)
{
    using namespace GroveArt;
    const V here=runner->GetActorLocation();
    // Each burst stays where a moving foot disturbed leaf litter or the ford.
    double speed=runner->GetVelocity().Size2D();
    const double terrain=Training?here.Z-runner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-2.:GroundZ(here-Up*FloorProbe::Headroom);
    const double rush=runner->Rush+runner->Surge;
    if(rush>.3 && !runner->Aiming)
    {
        const V axis=runner->GetVelocity().GetSafeNormal2D();
        const V cross=Up.Cross(axis);
        for(double sign:{-1.,1.})
        for(int k=0;k<8;++k)
        {
            double u=FMath::Frac(Time*(1.9+.43*runner->Surge)+k*.618+.07*sign);
            V start=here+axis*(415.-u*785.)+cross*sign*(222.+k*29.)+Up*(21.+94.*sin(4.3*k+Time));
            const C hue=Mix(Dye(0xe4dd9e,.34),Dye(0x56f5e1,.74),runner->Surge);
            m.Rod(start,start-axis*(32.+64.*rush),.08,.72*rush*sin(UE_PI*u)+.04,hue,4);
        }
    }
    if(Time>=NextBurst && here.Z-terrain<126. && speed>300. && !runner->Sneaking && (!Training || runner->GetMovementComponent()->IsMovingOnGround()))
    {
        const bool splash=!Training && terrain< -21.;
        const bool slide=runner->IsCrouched() || runner->Skid>.16;
        NextBurst=Time+(slide?.043:.102)/(1.+rush*.7);
        for(int i=0;i<(splash?9:slide?5:3)+int(rush*3.);++i)
        {
            double theta=Time*43.+i*2.39;
            const V origin=V(here.X,here.Y,splash?-15.:terrain+4.)+Dir(theta)*23;
            Leaves.Add({origin,Dir(theta)*(67.+44*cos(theta*3.))*(1.+rush*.65)+Up*((splash?224.:128.)+59*sin(theta*1.9)),Time,splash,slide && !splash});
        }
    }
    // Velis throws up water in the fords of the forest. Looks only.
    static double nextSpray=0.;
    if(nextSpray>Time+1.)nextSpray=0.;
    if(Habitat && Prey.Z< -21. && RunSpeed>400. && Blood>0. && Time>=nextSpray)
    {
        nextSpray=Time+.045;
        const V run=FRotator(0,Heading,0).Vector();
        for(int i=0;i<9;++i)
        {
            const double theta=Time*37.+i*2.39;
            Leaves.Add({V(Prey.X,Prey.Y,-15.)+Dir(theta)*34.+run*(i%2?70.:-60.),Dir(theta)*(90.+50.*cos(theta*3.))+run*RunSpeed*.16+Up*(240.+80.*sin(theta*1.9)),Time,true,false});
        }
    }
    // The boar tears up the ground: a wake of earth in the charge, clods while pawing and rooting, water in the ford.
    static double nextClod=0.;
    if(nextClod>Time+1.)nextClod=0.;
    if(Habitat && Hog.Health>0 && Beasts.IsValidIndex(1) && Beasts[1] && Time>=nextClod)
    {
        const V run=FRotator(0,Yaw,0).Vector(),aside=run.Cross(Up);
        const bool wet=Pig.Z< -21.,charge=HogSpeed>520.,paw=Charge==ECharge::Warn;
        const bool dig=Bulk.Root>.8 && sin(.62*Time+1.)>.25;
        nextClod=Time+(charge?.045:paw?.07:.16);
        if(charge || paw || dig)for(int i=0;i<(charge?8:paw?4:3);++i)
        {
            const double theta=Time*41.+i*2.39;
            const V origin=charge?Pig+run*(i%2?90.:-95.)+aside*(i%4<2?50.:-50.):paw?Pig+run*80.+aside*50.*Side:Pig+run*205.;
            const V drift=(charge?run*HogSpeed*.10-run*160.:paw?run*-260.:run*60.)+Dir(theta)*(60.+34.*cos(theta*3.))+Up*((wet?250.:charge?170.:120.)+70.*sin(theta*1.9));
            Leaves.Add({V(origin.X,origin.Y,wet?-15.:origin.Z+6.),drift,Time,wet,!wet && i%3!=0});
        }
    }
    // Golden down bursts from the bird where an arrow struck.
    if(Habitat && Beasts.IsValidIndex(2) && Beasts[2])for(auto& arrow:Arrows)
    if(arrow.Attached && arrow.Animal==2 && arrow.Life>49.97)
        for(int i=0;i<16;++i)Leaves.Add({FlightPos+Dir(i*2.4)*12.,Dir(i*2.4)*(90.+11.*(i%5))+Up*(40.+22.*(i%6)),Time,false,false});
    Leaves.RemoveAll([this](const Fleck& v){return Time-v.Born>.62;});
    for(const Fleck& v:Leaves)
    {
        double age=Time-v.Born;
        V p=v.Origin+v.Drift*age-Up*(425.*age*age);
        if(p.Z<v.Origin.Z-2.)continue;
        if(v.Dust)m.Oval(p,V(2.+age*9.,2.+age*9.,1.4+age*4.),Dye(0xa08263),5,3);
        else if(v.Splash)m.Oval(p,V(1.8,1.8,4.),Dye(0xbde9f9,.19),5,3);
        else
        {
            V side=Dir(age*19+v.Origin.X);
            m.Leaf(p-side*8,p+Up*4,p+side*9,(Up*cos(age*21)+side.Cross(Up)*sin(age*21))*4,
                Dye(0xa04319),Dye(0xffcc66,.095),3);
        }
    }
    m.Commit(Effects,false,false);

    // Low-cost occlusion follows both characters into shade. Orient the
    // footprint to the normal of the terrain, fallen timber or landing branch.
    Mesh shade;
    auto shadow=[&](V origin,V axis,double length,double width,double centreHeight)
    {
        FHitResult ground;
        if(!GetWorld()->LineTraceSingleByChannel(ground,origin,origin-Up*650.,ECC_Visibility,
            FCollisionQueryParams(SCENE_QUERY_STAT(ContactShadow),false,runner))) return;
        V n=ground.ImpactNormal;
        if(n.Z<.5) return;
        const double lift=FMath::Clamp((ground.Distance-centreHeight)/530.,0.,1.);
        const V a=V::VectorPlaneProject(axis,n).GetSafeNormal()*length*(1.+lift*.57);
        const V b=n.Cross(a).GetSafeNormal()*width*(1.+lift*.57);
        const V centre=ground.ImpactPoint+n*2.;
        const float strength=.6f*(1.f-lift);
        const int hub=shade.Add(centre,n,C(0,0,.002f,strength));
        constexpr int count=22;
        for(int i=1;i<=5;i++)
        {
            double t=i*.2;
            for(int j=0;j<count;j++)
            {
                double angle=j*(2.*UE_PI/count);
                shade.Add(centre+(a*cos(angle)+b*sin(angle))*t,n,C(0,0,.002f,strength*FMath::Square(1.-t*t)));
                int v=hub+1+(i-1)*count+j, w=hub+1+(i-1)*count+(j+1)%count;
                if(i==1) shade.Face(hub,v,w);
                else shade.Quad(v-count,v,w,w-count);
            }
        }
    };
    shadow(here,runner->GetActorForwardVector(),runner->IsCrouched()?92.:57.,39.,runner->IsCrouched()?48.:92.);
    if(!Training && !(Velis && Claimed && Look.Dust>.6))shadow(Prey+Up*88,FRotator(0,Heading,0).Vector(),131.,54.,88.);
    if(!Training && Beasts.IsValidIndex(1) && Beasts[1] && Bulk.Dust<.6)shadow(Pig+Up*88,FRotator(0,Yaw,0).Vector(),215.,96.,88.);
    if(!Training && Beasts.IsValidIndex(2) && Beasts[2] && Perched && Wing.Dust<.6)shadow(FlightPos+Up*4,FRotator(0,FlightYaw,0).Vector(),34.,24.,30.);
    shade.Commit(Contact,false,true);
}
