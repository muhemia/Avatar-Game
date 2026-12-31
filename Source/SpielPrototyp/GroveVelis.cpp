// Visible Velis. Reads the pose that GroveStag.cpp computes for the hit volumes and never writes game state.
#include "GroveGameMode.h"
#include "Atelier.h"
#include "GrovePose.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"

namespace VelisPose {
const FBody Volume_[]={{TEXT("hips"),TEXT("spine"),15},{TEXT("fore_l"),TEXT("fore_r"),10},{TEXT("spine"),TEXT("chest"),17},{TEXT("chest"),TEXT("neck_1"),16},{TEXT("neck_1"),TEXT("neck_2"),9},
    {TEXT("neck_2"),TEXT("head"),7},{TEXT("head"),TEXT("head"),7},{TEXT("femur_l"),TEXT("tibia_l"),8},{TEXT("femur_r"),TEXT("tibia_r"),8},
    {TEXT("tibia_l"),TEXT("hock_l"),4},{TEXT("tibia_r"),TEXT("hock_r"),4},{TEXT("hock_l"),TEXT("pastern_l"),2.3},{TEXT("hock_r"),TEXT("pastern_r"),2.3},
    {TEXT("scapula_l"),TEXT("fore_l"),7},{TEXT("scapula_r"),TEXT("fore_r"),7},{TEXT("fore_l"),TEXT("knee_l"),4},{TEXT("fore_r"),TEXT("knee_r"),4},
    {TEXT("knee_l"),TEXT("cannon_l"),2.3},{TEXT("knee_r"),TEXT("cannon_r"),2.3}};
}

void AGroveGameMode::PoseVelis(double dt)
{
    using namespace GroveArt; using namespace VelisPose;
    if(!Habitat || Profile(0).Body)return;
    if(!Velis)
    {
        USkeletalMesh* skin=VelisSkin;
        if(!skin)return;
        Velis=NewObject<UPoseableMeshComponent>(Stag->GetOwner());
        Velis->SetSkinnedAssetAndUpdate(skin);
        Velis->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Velis->SetupAttachment(Stag->GetOwner()->GetRootComponent());
        Velis->BoundsScale=1.6f;
        Velis->RegisterComponent();
        const auto& ref=skin->GetRefSkeleton();
        VelisBind.Reset();VelisParent.Reset();VelisBone.Reset();
        for(int i=0;i<ref.GetNum();++i)
        {
            const int p=ref.GetParentIndex(i);
            VelisParent.Add(p);
            VelisBind.Add(p<0?ref.GetRefBonePose()[i]:ref.GetRefBonePose()[i]*VelisBind[p]);
            VelisBone.Add(ref.GetBoneName(i),i);
        }
    }
    Stag->SetVisibility(false);
    auto& L=Look;
    if(dt<=0.){L={};L.Yaw=Heading;Velis->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),0.f);}
    // The recovered animal dissolves into golden dust after the hunt has already been settled.
    if(Claimed)L.Dust=FMath::Min(1.3,L.Dust+dt/1.9);
    Velis->SetVisibility(!Claimed || L.Dust<1.);
    if(Claimed)Velis->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),float(FMath::Max(.002,L.Dust)));
    if(L.Dust>=1.)return;
    TArray<V> pos;TArray<FQuat> rot;
    pos.SetNum(VelisBind.Num());rot.Init(FQuat::Identity,VelisBind.Num());
    auto id=[&](const TCHAR* name){return VelisBone.FindChecked(name);};
    auto bind=[&](int i){return VelisBind[i].GetLocation();};
    auto child=[&](int i,int parent,FQuat q){pos[i]=pos[parent]+rot[parent].RotateVector(bind(i)-bind(parent));rot[i]=q;};

    const double t=Time;
    const bool dead=Blood<=0.;
    if(dead && L.Fall<=0.)L.Speed=RunSpeed;
    L.Fall=dead?L.Fall+dt:0.;
    const double front=Ease(L.Fall/.50),hind=Ease((L.Fall-.14)/.58),lie=Ease(L.Fall/.72),settle=Ease((L.Fall-.35)/.9);
    const double gait=FMath::Clamp(RunSpeed/1550.,0.,1.)*(1.-lie);
    const double alert=Alert>0. || (Alive() && Deer.Mind.Attentive())?1.:0.;
    auto damp=[dt](double& value,double target,double rate){value+=(target-value)*(1.-FMath::Exp(-rate*dt));};
    damp(L.Alert,alert,6.);damp(L.Run,gait,7.);
    const double turn=FMath::Clamp(FRotator::NormalizeAxis(Heading-L.Yaw)/FMath::Max(dt,.001),-300.,300.);
    L.Yaw=Heading;damp(L.Turn,dt>0.?turn:0.,6.);
    const double graze=(Alive()?Browse*(.86+.14*sin(Time*2.3)):Alert>0.?0.:FMath::Max(0.,sin(Time*1.1)))*(1.-lie);
    // Mechanical torso frame, handed over to the collapse.
    const double rise=((6.+9.*sin(Step))*FMath::Clamp(RunSpeed/1550.,0.,1.)+1.5*sin(3*Time)+8*Stagger)*(1.-lie);
    const double breath=dead?0.:sin(3.*t)*.6;
    const V centre(0,0,100+rise);
    const double sinkF=80.*front,sinkH=79.*hind;
    const double fallPitch=FMath::RadiansToDegrees(atan2(sinkH-sinkF,104.));
    const FQuat live=FRotator(FMath::Clamp(RunSpeed/1550.,0.,1.)*9*cos(Step)*(1.-lie),0,1.3*sin(Time*3)*(1.-lie)).Quaternion();
    const FQuat back=FRotator(fallPitch,-5.*settle,15.*settle).Quaternion()*live;
    const V sink(0,0,-.5*(sinkF+sinkH));
    auto rigid=[&](V p){return centre+sink+back.RotateVector(p-Up*100.);};
    const double flex=12.*gait*sin(Step+.5);
    const int hips=id(TEXT("hips")),spine=id(TEXT("spine")),chest=id(TEXT("chest"));
    pos[spine]=rigid(bind(spine));rot[spine]=back;
    rot[chest]=back*Pitch(.45*flex+breath);pos[chest]=rigid(bind(chest));
    rot[hips]=back*Pitch(-flex)*FQuat(East,.05*sin(Step));pos[hips]=rigid(bind(hips))+V(5.*gait*sin(Step+.5),0,2.*gait*cos(Step));

    // Neck and head: the skull stays inside the head volume.
    const int n1=id(TEXT("neck_1")),n2=id(TEXT("neck_2")),head=id(TEXT("head"));
    child(n1,chest,back);
    const double nod=gait*6.*cos(Step);
    FQuat skull=FRotator(-46.*graze+nod+13.*L.Alert*(1.-gait)+3.*breath,sin(Time*1.81)*9*(1.-.5*gait)+FMath::Clamp(L.Turn*.10,-22.,22.)+(Alive()?HeadTurn:0.),3*sin(Time)).Quaternion();
    skull=FQuat::Slerp(skull,FRotator(-9.,24.,6.).Quaternion(),lie);
    const V skullCentre(89,0,160);
    V crown=HeadCentre+skull.RotateVector(bind(head)-skullCentre)+V(0,0,3.*graze);
    crown=Mix(crown,V(93,10,27)-V(0,0,3.*sin(UE_PI*lie)),lie);
    const double a=(bind(n2)-bind(n1)).Size(),b=(bind(head)-bind(n2)).Size();
    V tipOfNeck=crown;
    pos[n2]=Middle(pos[n1],tipOfNeck,Mix(V(-.55,0,1),V(-.2,.3,1),lie),a,b);
    // Nothing visible moves when the last centimetres are shared between both neck joints.
    if((crown-tipOfNeck).Size()>.1){pos[n2]=Mix(pos[n1],crown,a/(a+b));}
    pos[head]=crown;rot[head]=skull;
    rot[n1]=FQuat::FindBetweenVectors(bind(n2)-bind(n1),pos[n2]-pos[n1]);
    rot[n2]=FQuat::FindBetweenVectors(bind(head)-bind(n2),pos[head]-pos[n2]);
    rot[n2]=FQuat::Slerp(rot[n2],skull,.25);
    child(id(TEXT("jaw")),head,skull*Pitch(-2.5*graze*FMath::Max(0.,sin(9.*t))-6.*gait-5.*lie));
    for(int s=0;s<2;++s)
    {
        const double side=s?1.:-1.;
        const double flick=FMath::Pow(FMath::Max(0.,sin(t*(1.3+.2*s)+s*2.)),14.)*22.*(1.-lie);
        // Listening forwards when alarmed, laid back at speed.
        child(id(s?TEXT("ear_r"):TEXT("ear_l")),head,skull*FRotator(9.*L.Alert*(1.-gait)+22.*gait*sin(.4)+14.*lie,side*(-20.*L.Alert*(1.-gait)+34.*gait+flick+16.*lie),0).Quaternion());
    }

    const FQuat course=FRotator(-Stagger*13*(1.-lie)+SlopePitch,Heading,SlopeRoll).Quaternion();
    const double size=Profile(0).Scale;
    for(int f=0;f<2;++f)for(int s=0;s<2;++s)
    {
        const int leg=2*f+s;
        const double side=s?1.:-1.;
        const double phase=Step+(s?.62:0.)+(f?2.36:0.);
        const double fold=FMath::Max(0.,cos(phase))*gait,reach=sin(phase)*gait,early=Ease(.5-.5*sin(phase)/FMath::Max(.2,1.));
        auto joint=[&](const TCHAR* l,const TCHAR* r){return id(s?r:l);};
        V hoof=Deer.Feet[leg];hoof.Y=side*(13.+(f?0.:1.5)*gait);
        if(lie<.01)
        {
            // Reach the real floor below this hoof. Zero on level ground.
            const V sole=Prey+course.RotateVector(V(hoof.X,hoof.Y,0)*size);
            hoof.Z+=FMath::Clamp((GroundZ(sole)-sole.Z)/size,-15.,17.)*(1.-.6*fold);
        }
        if(f)
        {
            const int scapula=joint(TEXT("scapula_l"),TEXT("scapula_r")),elbow=joint(TEXT("fore_l"),TEXT("fore_r")),knee=joint(TEXT("knee_l"),TEXT("knee_r")),fetlock=joint(TEXT("cannon_l"),TEXT("cannon_r")),toe=joint(TEXT("hoof_l"),TEXT("hoof_r"));
            // Pastern gives under load and curls while the leg swings through.
            FQuat sole=Pitch(-88.*fold*early-10.*fold+16.*FMath::Max(0.,reach)*(1.-fold)-20.*FMath::Max(0.,-reach)*(1.-early));
            V toeAt=hoof+V(4.,0,3.);
            const V drop=bind(toe)-bind(fetlock);
            V ankle=toeAt-sole.RotateVector(drop);
            child(scapula,chest,back*Pitch(20.*reach));
            V top=pos[scapula]+rot[scapula].RotateVector(bind(elbow)-bind(scapula))+Up*7.*fold;
            const double u=(bind(knee)-bind(elbow)).Size(),l=(bind(fetlock)-bind(knee)).Size(),full=(u+l)*1.04;
            if(lie<.01)
            {
                // Stay at the requested height and shorten the step instead of lifting a planted hoof.
                const double dz=ankle.Z-top.Z,room=sqrt(FMath::Max(4.,full*full-dz*dz));
                ankle.X=top.X+FMath::Clamp(ankle.X-top.X,-room,room);
            }
            ankle=Mix(ankle,V(41,side*17,7.5),Ease(lie*1.15));
            sole=FQuat::Slerp(sole,Pitch(-128.),lie);
            pos[knee]=Middle(top,ankle,Mix(V(1,0,.12),V(1,side*.22,-.25),lie),u,l);
            if(lie>0.)pos[knee].Z=FMath::Max(pos[knee].Z,4.5);
            pos[elbow]=top;
            rot[scapula]=FQuat::Slerp(rot[scapula],FQuat::FindBetweenVectors(bind(elbow)-bind(scapula),top-pos[scapula]),.8);
            rot[elbow]=FQuat::FindBetweenVectors(bind(knee)-bind(elbow),pos[knee]-top);
            pos[fetlock]=ankle;rot[knee]=FQuat::FindBetweenVectors(bind(fetlock)-bind(knee),ankle-pos[knee]);
            rot[fetlock]=FQuat::Slerp(rot[knee],sole,.6);pos[toe]=ankle+sole.RotateVector(drop);rot[toe]=sole;
        }
        else
        {
            const int femur=joint(TEXT("femur_l"),TEXT("femur_r")),stifle=joint(TEXT("tibia_l"),TEXT("tibia_r")),hock=joint(TEXT("hock_l"),TEXT("hock_r")),fetlock=joint(TEXT("pastern_l"),TEXT("pastern_r")),toe=joint(TEXT("toe_l"),TEXT("toe_r"));
            FQuat sole=Pitch(-70.*fold*early-8.*fold+14.*FMath::Max(0.,reach)*(1.-fold)-30.*FMath::Max(0.,-reach)*(1.-early));
            const V drop=bind(toe)-bind(fetlock);
            V ankle=hoof+V(1.5,0,3.)-sole.RotateVector(drop);
            child(femur,hips,rot[hips]);
            const V bone=bind(hock)-bind(fetlock);
            const double shin=bone.Size();
            // The cannon leans over a trailing foot and stays behind a leading one.
            const double lean=atan2(-bone.X,bone.Z)+FMath::DegreesToRadians(24.*reach-34.*fold*early);
            V dir(-sin(lean),0,cos(lean));
            ankle=Mix(ankle,V(-37,side*19,6.5),Ease(lie*1.1));
            dir=Mix(dir,V(-.985,side*.05,.10),lie).GetSafeNormal();
            sole=FQuat::Slerp(sole,Pitch(-24.),lie);
            const double u=(bind(stifle)-bind(femur)).Size(),l=(bind(hock)-bind(stifle)).Size();
            V heel=ankle+dir*shin;
            for(int n=0;n<3 && (heel-pos[femur]).Size()>(u+l)*1.03;++n)
            {
                heel=pos[femur]+(heel-pos[femur]).GetClampedToMaxSize((u+l)*1.03);
                ankle=heel+(ankle-heel).GetSafeNormal()*shin;
            }
            pos[stifle]=Middle(pos[femur],heel,Mix(V(1,side*.10,.1),V(.8,side*.75,.25),lie),u,l);
            pos[hock]=heel;pos[fetlock]=ankle;
            // The haunch follows only part of the way, loose skin covers the rest.
            rot[femur]=FQuat::Slerp(rot[hips],FQuat::FindBetweenVectors(bind(stifle)-bind(femur),pos[stifle]-pos[femur]),.72);
            rot[stifle]=FQuat::FindBetweenVectors(bind(hock)-bind(stifle),heel-pos[stifle]);
            rot[hock]=FQuat::FindBetweenVectors(-bone,ankle-heel);
            rot[fetlock]=FQuat::Slerp(rot[hock],sole,.6);pos[toe]=ankle+sole.RotateVector(drop);rot[toe]=sole;
        }
    }

    // Veil tail: hangs at rest, streams out at speed, waves travel towards the tips.
    const int tail=id(TEXT("tail"));
    child(tail,hips,rot[hips]*Pitch(-16.*L.Run-6.*L.Alert*(1.-L.Run)));
    const TCHAR* veil[3][4]={{TEXT("veil_c1"),TEXT("veil_c2"),TEXT("veil_c3"),TEXT("veil_c4")},{TEXT("veil_l1"),TEXT("veil_l2"),TEXT("veil_l3"),TEXT("veil_l4")},{TEXT("veil_r1"),TEXT("veil_r2"),TEXT("veil_r3"),TEXT("veil_r4")}};
    L.Wave+=dt*(1.7+7.6*L.Run);
    for(int c=0;c<3;++c)
    {
        int parent=tail;
        FQuat q=rot[tail];
        const double side=c==0?0.:c==1?-1.:1.;
        for(int j=0;j<4;++j)
        {
            const double wave=sin(L.Wave-j*.95+c*.7),sway=sin(L.Wave*.71-j*.8+c*1.9);
            const double lift=-(13.-1.2*j)*L.Run*(1.-lie)+(2.4+4.6*L.Run)*wave*(1.-.9*lie)*(.45+.35*j);
            q=q*FRotator(lift+lie*(j==0?-22.:-7.),(1.8+2.*L.Run)*sway*(1.-.9*lie)-L.Turn*.045*(j+1)*.5+side*(-3.*L.Run+3.*lie),0).Quaternion();
            const int i=id(veil[c][j]);
            child(i,parent,q);parent=i;
        }
    }
    // Rest the fins on the ground after the fall.
    if(lie>0.)for(int c=0;c<3;++c)for(int j=0;j<4;++j){auto& p=pos[id(veil[c][j])];p.Z=FMath::Lerp(p.Z,FMath::Max(p.Z,3.+c),lie);}

    const double travel=FMath::Min(150.,L.Speed*.13);
    const double slide=dead && travel>1.?travel*(1.-FMath::Exp(-L.Fall*L.Speed/travel)):0.;
    V ground=Prey+course.RotateVector(East)*slide;
    if(slide>0.)ground.Z=GroundZ(ground);
    Velis->SetWorldTransform(FTransform(course,ground,V(Profile(0).Scale)));
    auto& out=Velis->BoneSpaceTransforms;
    if(out.Num()!=VelisBind.Num())return;
    TArray<FTransform,TInlineAllocator<48>> world;
    for(int i=0;i<VelisBind.Num();++i)
    {
        // The import may keep a technical root. It and the ground bone stay where they were bound.
        const bool fixed=VelisParent[i]<0 || VelisBone.FindRef(TEXT("root"))==i;
        world.Add(fixed?VelisBind[i]:FTransform((rot[i]*VelisBind[i].GetRotation()).GetNormalized(),pos[i],VelisBind[i].GetScale3D()));
        out[i]=VelisParent[i]<0?world[i]:world[i].GetRelativeTransform(world[VelisParent[i]]);
    }
    Velis->MarkRefreshTransformDirty();
    Velis->RefreshBoneTransforms();
    VelisWorld.Reset();VelisWorld.Append(world);
    for(auto& w:VelisWorld)w*=Velis->GetComponentTransform();
}

// Seat an arrow in the visible body. The hit itself was decided by the anatomy volumes before.
void AGroveGameMode::SeatArrow(FGroveArrow& arrow) const
{
    using namespace GroveArt; using namespace VelisPose;
    if(arrow.Animal){SeatInBeast(arrow);return;}
    const V from=Bodies[0].TransformPosition(arrow.Point),dir=Bodies[0].TransformVector(arrow.Velocity).GetSafeNormal();
    const double scale=Profile(0).Scale;
    double best=1.e9;V at=from;int bone=0;
    for(double s=-20.;s<=95.;s+=2.5)
    {
        const V p=from+dir*s;
        for(const auto& part:Volume_)
        {
            const int i=VelisBone.FindRef(part.A),j=VelisBone.FindRef(part.B);
            const double d=FMath::PointDistToSegment(p,VelisWorld[i].GetLocation(),VelisWorld[j].GetLocation())-part.R*scale;
            if(d<best-.01){best=d;at=p;bone=i;}
        }
        if(best<=0.)break;
    }
    if(best<=0.)at+=dir*24.;
    else
    {
        // Grazed the volume only: move sideways into the nearest part.
        for(const auto& part:Volume_)if(VelisBone.FindRef(part.A)==bone)
        {
            const V near=FMath::ClosestPointOnSegment(at,VelisWorld[bone].GetLocation(),VelisWorld[VelisBone.FindRef(part.B)].GetLocation());
            at+=(near-at).GetSafeNormal()*(best+9.);break;
        }
    }
    UE_LOG(LogTemp,Verbose,TEXT("VELIS ARROW bone=%d gap=%.1f"),bone,best);
    arrow.Bone=bone;
    const FTransform frame(VelisWorld[bone].GetRotation(),VelisWorld[bone].GetLocation());
    arrow.Seat=frame.InverseTransformPosition(at);
    arrow.Lay=frame.InverseTransformVector(dir);
}
