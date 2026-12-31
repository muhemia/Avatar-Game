// Visible Panzerkeiler and Tuerkisvogel. Both read the state of GroveWild.cpp and GroveStag.cpp and pose their skeletons in code.
// In the forest the head volume of the bird follows the visible head, everything else is presentation.
#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "Atelier.h"
#include "GrovePose.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"

using namespace GroveArt;
using VelisPose::Ease; using VelisPose::Pitch; using VelisPose::Middle; using VelisPose::FBody;

UPoseableMeshComponent* AGroveGameMode::Beast(int32 i)
{
    if(!Habitat || Profile(i).Body || !BeastSkins.IsValidIndex(i) || !BeastSkins[i])return nullptr;
    Beasts.SetNum(3);
    if(Beasts[i])return Beasts[i];
    auto* skin=BeastSkins[i].Get();
    auto* body=NewObject<UPoseableMeshComponent>(Stag->GetOwner());
    body->SetSkinnedAssetAndUpdate(skin);
    body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    body->SetupAttachment(Stag->GetOwner()->GetRootComponent());
    body->BoundsScale=1.7f;
    body->RegisterComponent();
    const auto& ref=skin->GetRefSkeleton();
    auto& rig=Rigs[i];rig={};
    for(int b=0;b<ref.GetNum();++b)
    {
        const int p=ref.GetParentIndex(b);
        rig.Parent.Add(p);
        rig.Bind.Add(p<0?ref.GetRefBonePose()[b]:ref.GetRefBonePose()[b]*rig.Bind[p]);
        rig.Bone.Add(ref.GetBoneName(b),b);
    }
    return Beasts[i]=body;
}

void AGroveGameMode::ShowPose(int32 i,const TArray<V>& pos,const TArray<FQuat>& rot,const FTransform& frame)
{
    auto* body=Beasts[i].Get();auto& rig=Rigs[i];
    body->SetWorldTransform(frame);
    auto& out=body->BoneSpaceTransforms;
    if(out.Num()!=rig.Bind.Num())return;
    rig.World.SetNum(rig.Bind.Num());
    const int root=rig.Bone.FindRef(TEXT("root"));
    for(int b=0;b<rig.Bind.Num();++b)
    {
        const auto& rest=rig.Bind[b];
        rig.World[b]=rig.Parent[b]<0 || b==root?rest:FTransform((rot[b]*rest.GetRotation()).GetNormalized(),pos[b],rest.GetScale3D());
        out[b]=rig.Parent[b]<0?rig.World[b]:rig.World[b].GetRelativeTransform(rig.World[rig.Parent[b]]);
    }
    body->MarkRefreshTransformDirty();
    body->RefreshBoneTransforms();
    for(auto& w:rig.World)w*=frame;
}

void AGroveGameMode::PoseKeiler(double dt)
{
    auto* body=Beast(1);
    if(!body)return;
    Boar->SetVisibility(false);
    auto& L=Bulk;auto& rig=Rigs[1];
    if(Hog.Taken)L.Dust=FMath::Min(1.3,L.Dust+dt/2.1);
    body->SetVisibility(L.Dust<1.);
    body->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),Hog.Taken?float(FMath::Max(.002,L.Dust)):0.f);
    if(L.Dust>=1.)return;
    TArray<V> pos;TArray<FQuat> rot;pos.SetNum(rig.Bind.Num());rot.Init(FQuat::Identity,rig.Bind.Num());
    auto id=[&](const TCHAR* name){return rig.Bone.FindChecked(name);};
    auto bind=[&](int i){return rig.Bind[i].GetLocation();};
    auto child=[&](int i,int parent,FQuat q){pos[i]=pos[parent]+rot[parent].RotateVector(bind(i)-bind(parent));rot[i]=q;};
    auto damp=[dt](double& value,double target,double rate){value+=(target-value)*(1.-FMath::Exp(-rate*dt));};

    const double t=Time;
    const bool dead=Hog.Health<=0.,warn=Charge==ECharge::Warn && !dead,rush=Charge==ECharge::Rush && !dead,hook=Charge==ECharge::Hook && !dead;
    const bool wary=Alive() && Hog.Mind.Attentive(),calm=Hog.Alarm<=0. && !dead && (!wary || (Hog.Mind.Mood!=EMood::Listen && HogPace<12.)) && (Charge==ECharge::Guard || Charge==ECharge::Retreat);
    if(dead && L.Fall<=0.)L.Speed=FMath::Min(HogSpeed,1300.);
    L.Fall=dead?L.Fall+dt:0.;
    const double buckle=Ease(L.Fall/.42),roll=Ease((L.Fall-.26)/.62),lie=Ease(L.Fall/.85);
    const double live=1.-lie;
    damp(L.Run,FMath::Clamp(HogSpeed/1100.,0.,1.)*live,8.);
    damp(L.Rage,warn || rush || hook?1.:Hog.Alarm>0. && !dead?.35:0.,7.);
    damp(L.Spread,dead?.15:Dazed?1.:warn?.62:rush?.18:0.,Dazed?14.:9.);
    damp(L.Root,calm && HogSpeed<12. && Charge==ECharge::Guard?1.:0.,2.6);
    damp(L.Sway,Dazed && !dead?1.:0.,6.);
    damp(L.Paw,warn?1.:0.,16.);
    const double windup=hook?Ease((.82-Clock)/.30):0.,strike=hook?Ease((.50-Clock)/.16)*(1.-Ease((.16-Clock)/.16)):0.;
    damp(L.Hook,hook?-windup*(1.-strike)+strike*1.35:0.,hook?30.:8.);
    const double dip=(warn?23.:rush?15.:Charge==ECharge::Rest && !dead?10.:0.);
    damp(L.Low,dip,14.);
    body->SetScalarParameterValueOnMaterials(TEXT("Spreizen"),float(L.Spread*(1.+.10*sin(23.*t)*L.Rage)));
    body->SetScalarParameterValueOnMaterials(TEXT("Zorn"),float(L.Rage*live));
    double gaze=0.;
    if((Hog.Alarm>0. || wary) && !dead)gaze=FMath::Clamp(FRotator::NormalizeAxis(((Hog.Alarm>0.?Hog.Last:Hog.Mind.Focus)-Pig).Rotation().Yaw-Yaw),-32.,32.);
    damp(L.Look,gaze*(1.-.7*L.Run),7.);

    const double beat=Alive()?HogStep:Time*17.,run=L.Run;
    // The heavy trunk pitches with the stride and sinks when braking or rooting.
    const double breath=dead?0.:sin(2.3*t)*(1.+1.4*L.Sway);
    const double rise=(-2.2*FMath::Abs(sin(beat))*FMath::Min(1.,run*2.2)-7.*L.Root-6.*L.Paw-7.*L.Sway+.7*breath-3.*run)*live;
    const double sink=48.*(.55*buckle+.45*roll);
    const V centre(0,0,96.+rise-sink);
    const FQuat trunk=FRotator((-4.5*L.Root-3.5*L.Paw+5.*run*sin(beat*2.+.6)*.55)*live-9.*buckle*(1.-roll),3.2*sin(beat)*run*live+4.*L.Sway*sin(2.6*t),2.*sin(beat)*FMath::Min(1.,run*3.)*live+3.*L.Sway*sin(2.1*t)+78.*roll).Quaternion();
    auto rigid=[&](V p){return centre+trunk.RotateVector(p-Up*96.);};
    const int hips=id(TEXT("hips")),spine=id(TEXT("spine")),chest=id(TEXT("chest")),neck=id(TEXT("neck")),head=id(TEXT("head")),jaw=id(TEXT("jaw"));
    const double flex=5.*run*sin(beat*2.);
    rot[spine]=trunk;pos[spine]=rigid(bind(spine));
    rot[hips]=trunk*FRotator(-flex,-4.*run*sin(beat),0).Quaternion();pos[hips]=rigid(bind(hips));
    rot[chest]=trunk*FRotator(.6*flex+.5*breath,3.*run*sin(beat),0).Quaternion();pos[chest]=rigid(bind(chest));
    // Skull inside the head volume (103, 0, 84-dip).
    const double sniff=L.Root*(.5+.5*sin(1.15*t)),dig=L.Root*FMath::Max(0.,sin(.62*t+1.))*sin(8.5*t);
    const FQuat skull=FQuat::Slerp(FRotator(-6.-30.*L.Root-9.*sniff+7.*dig-15.*L.Paw-9.*run*L.Rage+44.*L.Hook+4.*L.Paw*sin(19.*t)-9.*L.Sway+1.5*breath,
        L.Look+Side*-26.*L.Hook+13.*L.Sway*sin(2.9*t)+10.*L.Root*sin(.8*t),6.*L.Sway*sin(2.2*t+1.)+Side*14.*L.Hook).Quaternion(),trunk*FRotator(-12.,-6.,0.).Quaternion(),lie);
    const V centreOfSkull(103,0,84),wanted(103.+3.*L.Hook,4.*sin(L.Look*.03),84.-L.Low-24.*L.Root-5.*sniff+15.*FMath::Max(0.,L.Hook)+rise);
    V crown=Mix(wanted+skull.RotateVector(bind(head)-centreOfSkull),rigid(bind(head)),lie);
    child(neck,chest,rot[chest]);
    // The throat hides behind plates, so the neck may give a few centimetres.
    const V free=pos[neck]+rot[neck].RotateVector(bind(head)-bind(neck));
    crown=free+(crown-free).GetClampedToMaxSize(30.);
    pos[head]=crown;rot[head]=skull;rot[neck]=FQuat::Slerp(rot[chest],skull,.45);
    child(jaw,head,skull*Pitch(-7.*L.Paw*(.5+.5*sin(16.*t))-9.*run*L.Rage-5.*L.Root*FMath::Max(0.,sin(7.*t))-8.*L.Sway-9.*lie));
    for(int s=0;s<2;++s)
    {
        const double side=s?1.:-1.,flick=FMath::Pow(FMath::Max(0.,sin(t*(1.1+.3*s)+s*2.)),16.)*30.*live;
        child(id(s?TEXT("ear_r"):TEXT("ear_l")),head,skull*FRotator(26.*L.Rage+9.*L.Sway,side*(16.*L.Rage+flick),side*10.*L.Sway).Quaternion());
    }

    const FQuat course=FRotator(Alive()?HogPitch:0.,Yaw,Alive()?HogRoll*live:0.).Quaternion();
    const double size=Profile(1).Scale,reach=(21.+24.*FMath::Clamp(HogSpeed/size/800.,0.,1.));
    for(int f=0;f<2;++f)for(int s=0;s<2;++s)
    {
        const double fore=f?1.:-1.,side=s?1.:-1.;
        auto joint=[&](const TCHAR* l,const TCHAR* r){return id(s?r:l);};
        const int leg=2*s+f;
        const double phase=beat+(side*fore<0.?UE_PI:0.),stride=FMath::Min(1.,HogStride/.5)*live;
        const double forward=sin(phase)*stride,swing=FMath::Max(0.,cos(phase))*stride,early=Ease(.5-.5*sin(phase));
        const int toe=f?joint(TEXT("toe_l"),TEXT("toe_r")):joint(TEXT("heel_l"),TEXT("heel_r"));
        const int upper=f?joint(TEXT("fore_l"),TEXT("fore_r")):joint(TEXT("femur_l"),TEXT("femur_r"));
        const int middle=f?joint(TEXT("elbow_l"),TEXT("elbow_r")):joint(TEXT("tibia_l"),TEXT("tibia_r"));
        const int ankle=f?joint(TEXT("wrist_l"),TEXT("wrist_r")):joint(TEXT("hock_l"),TEXT("hock_r"));
        V sole=bind(toe)+V(forward*reach,0,swing*(12.+9.*run)+(leg==Hog.Sore?Hog.Limp*13.*live:0.));
        // Before the charge one forepaw scrapes the ground.
        const double scrape=f && (Side>0.)==(s==1)?L.Paw*live:0.;
        sole+=V(scrape*(12.*sin(15.*t)-4.),0,scrape*9.*FMath::Max(0.,cos(15.*t)));
        sole.Y+=side*(4.*L.Sway+3.*L.Paw);
        FQuat paw=Pitch(-46.*swing*early-9.*swing+13.*FMath::Max(0.,forward)*(1.-FMath::Min(1.,swing))-18.*FMath::Max(0.,-forward)*(1.-early)-24.*scrape*FMath::Max(0.,cos(15.*t)));
        if(lie<.01)
        {
            const V at=Pig+course.RotateVector(V(sole.X,sole.Y,0)*size);
            sole.Z+=FMath::Clamp((GroundZ(at)-at.Z)/size,-13.,15.)*(1.-.5*FMath::Min(1.,swing));
        }
        // Lying on the side the legs stretch away from the belly.
        V rest=rigid(bind(toe)+V(f?13.:-10.,0,f?9.:7.+3.*side));rest.Z=FMath::Max(rest.Z,7.);
        sole=Mix(sole,rest,FMath::Max(roll,.4*buckle));
        paw=FQuat::Slerp(paw,trunk*Pitch(f?-34.:-20.),roll);
        if(f)
        {
            const int scapula=joint(TEXT("scapula_l"),TEXT("scapula_r"));
            child(scapula,chest,rot[chest]*Pitch(13.*forward));
        }
        V hip;
        if(f)
        {
            const int scapula=joint(TEXT("scapula_l"),TEXT("scapula_r"));
            hip=pos[scapula]+rot[scapula].RotateVector(bind(upper)-bind(scapula));
        }
        else hip=pos[hips]+rot[hips].RotateVector(bind(upper)-bind(hips));
        const double a=(bind(middle)-bind(upper)).Size(),b=(bind(ankle)-bind(middle)).Size();
        const V foot=bind(toe)-bind(ankle);
        // The lower leg leans with the step, the paw stays where it was placed.
        V heel=sole-(paw*Pitch(f?0.:FMath::Clamp(16.*forward-30.*swing*early,-40.,30.))).RotateVector(foot);
        const V asked=heel;
        const V pole=Mix(f?V(-1,side*.18,-.1):V(1,side*.25,.1),trunk.RotateVector(f?V(-1,side*.2,0):V(1,side*.2,0)),lie);
        pos[middle]=Middle(hip,heel,pole,a,b);
        sole+=heel-asked;
        pos[upper]=hip;pos[ankle]=heel;pos[toe]=sole;
        const FQuat above=f?rot[joint(TEXT("scapula_l"),TEXT("scapula_r"))]:rot[hips];
        rot[upper]=FQuat::Slerp(above,FQuat::FindBetweenVectors(bind(middle)-bind(upper),pos[middle]-hip),.85);
        rot[middle]=FQuat::FindBetweenVectors(bind(ankle)-bind(middle),heel-pos[middle]);
        rot[ankle]=FQuat::FindBetweenVectors(foot,sole-heel);rot[toe]=paw;
    }
    const TCHAR* chain[]={TEXT("tail_1"),TEXT("tail_2"),TEXT("tail_3"),TEXT("tail_4"),TEXT("tail_5")};
    int parent=hips;FQuat q=rot[hips];
    L.Tail+=dt*(1.5+7.*run+3.*L.Rage);
    for(int j=0;j<5;++j)
    {
        const double drop=lie*(j?-4.:-10.);
        q=q*FRotator(-(5.*L.Rage+4.*run)*(j<3?1.:-.5)+(1.5+3.*run)*sin(L.Tail*1.3-j*.8)*live+drop,(2.5+3.5*run+5.*L.Sway)*sin(L.Tail-j*.7)*live,0).Quaternion();
        const int i=id(chain[j]);
        child(i,parent,q);parent=i;
        if(lie>0.)pos[i].Z=FMath::Max(pos[i].Z,FMath::Lerp(-99.,10.-1.4*j,lie));
    }
    const double slide=dead && L.Speed>1.?L.Speed*.17*(1.-FMath::Exp(-L.Fall*5.)):0.;
    V at=Pig+course.RotateVector(East)*slide;
    if(slide>1.)
    {
        FHitResult wall;
        if(GetWorld()->LineTraceSingleByChannel(wall,Pig+Up*70,at+Up*70+course.RotateVector(East)*150,ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(BoarSlide),false)))at=Pig;
        else at.Z=GroundZ(at);
    }
    ShowPose(1,pos,rot,FTransform(course,at,V(size)));
}

void AGroveGameMode::PoseVogel(double dt)
{
    auto* body=Beast(2);
    if(!body)return;
    Kite->SetVisibility(false);
    auto& L=Wing;auto& rig=Rigs[2];
    if(Bird.Taken)L.Dust=FMath::Min(1.3,L.Dust+dt/1.8);
    body->SetVisibility(L.Dust<1.);
    body->SetScalarParameterValueOnMaterials(TEXT("Aufloesen"),Bird.Taken?float(FMath::Max(.002,L.Dust)):0.f);
    if(L.Dust>=1.)return;
    TArray<V> pos;TArray<FQuat> rot;pos.SetNum(rig.Bind.Num());rot.Init(FQuat::Identity,rig.Bind.Num());
    auto id=[&](const FString& name){return rig.Bone.FindChecked(FName(*name));};
    auto bind=[&](int i){return rig.Bind[i].GetLocation();};
    auto damp=[dt](double& value,double target,double rate){value+=(target-value)*(1.-FMath::Exp(-rate*dt));};
    const bool dead=Bird.Health<=0.;
    const double t=Time,speed=BodySpeeds[2];
    if(dead)
    {
        L.Fall+=dt;
        if(L.Fall>.15 && FlightPos.Z-GroundZ(FlightPos)<60.)L.Floor=true;
        if(!L.Floor)L.Spin+=dt*(150.+260.*FMath::Min(1.,L.Fall));
    }
    damp(L.Down,L.Floor?1.:0.,9.);
    const double sit=Ease(Fold)*(1.-L.Down),drop=dead?Ease(L.Fall/.3)*(1.-L.Down):0.,air=(1.-sit)*(1.-L.Down);
    const auto& stop=Airways[FlightLeg];
    const double approach=!dead && !Perched && stop.Rest>0. && Bird.Alarm<=0.?1.-FMath::Clamp((V::Dist(FlightPos,stop.Destination)-60.)/330.,0.,1.):0.;
    damp(L.Land,approach,6.);
    const double turn=Facing.Roll/25.;

    // Whole body: upright on the branch, level in the air, tumbling when hit for good, flat on the ground.
    FQuat trunk=Pitch(40.*sit+34.*L.Land*air);
    trunk=FQuat::Slerp(trunk,(FRotator(-38.,0,0).Quaternion()*FQuat(East,FMath::DegreesToRadians(L.Spin))),drop);
    trunk=FQuat::Slerp(trunk,FRotator(4.,24.,28.).Quaternion(),L.Down);
    const V centre(0,0,air*2.2*WingEffort*-sin(WingPhase)+L.Down*(FMath::Clamp(GroundZ(FlightPos)-FlightPos.Z,-60.,20.)+12.));
    auto rigid=[&](V p){return centre+trunk.RotateVector(p);};
    const int torso=id(TEXT("body")),neck=id(TEXT("neck")),head=id(TEXT("head")),beak=id(TEXT("beak")),tail=id(TEXT("tail"));
    pos[torso]=rigid(bind(torso));rot[torso]=trunk;
    // The head stays level and turns in quick, separate glances.
    const double step=FMath::FloorToDouble(t*.85),glance=sit*62.*sin(step*2.4+1.3);
    double look=glance;
    if((Bird.Alarm>0. || (Alive() && Bird.Mind.Attentive())) && !dead)look=FMath::Clamp(FRotator::NormalizeAxis(((Bird.Alarm>0.?Bird.Last:Bird.Mind.Focus)-FlightPos).Rotation().Yaw-FlightYaw),-95.,95.)*(.35+.65*sit);
    damp(L.Look,look,13.);
    const FQuat level=FQuat::Slerp(FRotator(-5.*air-6.*sit+5.*sit*sin(step*4.1),L.Look+9.*turn*air,-Facing.Roll*.75*air).Quaternion(),trunk*Pitch(-24.),FMath::Max(L.Down,drop));
    rot[neck]=FQuat::Slerp(trunk,level,.5);pos[neck]=rigid(bind(neck));
    pos[head]=pos[neck]+rot[neck].RotateVector(bind(head)-bind(neck));rot[head]=level;
    pos[beak]=pos[head]+level.RotateVector(bind(beak)-bind(head));
    rot[beak]=level*Pitch(-10.*(Bird.Alarm>0. && !dead?.5+.5*sin(9.*t):0.)-14.*FMath::Max(drop,L.Down));
    BirdHead=Alive()?pos[head]+level.RotateVector(V(3.5,0,.5)):V(24,0,9);

    // Wings. Plane angles from the front towards the tip, as in Tools/Tiere/Vogel.py.
    const double beat=WingPhase,effort=WingEffort*air*(1.-drop)+L.Land*.35;
    const double lift=FMath::Max(0.,cos(beat))*effort;
    for(int s=0;s<2;++s)
    {
        const TCHAR* end=s?TEXT("_r"):TEXT("_l");
        const double side=s?1.:-1.;
        // The wounded side hangs and beats out of time.
        const double sore=s?Bird.Limp*(1.-sit)*(1.-L.Down):0.;
        double fold=FMath::Clamp(sit+.26*lift+.20*sore+.45*drop+.62*L.Down*(s?1.:.45),0.,1.);
        const double e1=FMath::Lerp(9.+30.*effort*sin(beat)-16.*sore+24.*L.Land+drop*(46.+18.*sin(t*21.+s)),s?-34.:-6.,L.Down);
        const double e2=-7.+13.*effort*sin(beat-.65)-7.*sore+drop*10.*sin(t*17.+s),e3=11.*air+17.*effort*sin(beat-1.25)+drop*20.;
        const double hang=78.*sit;
        const FQuat wing=trunk*Pitch((9.*effort*-cos(beat)+16.*L.Land)*air);
        auto plane=[&](double elevation){return wing*FQuat(East,side*FMath::DegreesToRadians(elevation));};
        const FQuat P1=plane((e1)*(1.-sit)-hang),P2=plane((e1+e2)*(1.-sit)-hang),P3=plane((e1+e2+e3)*(1.-sit)-hang);
        auto swing=[&](const FQuat& p,double degrees){return p*FQuat(Up,side*FMath::DegreesToRadians(degrees));};
        const int arm=id(FString(TEXT("arm"))+end),ulna=id(FString(TEXT("ulna"))+end),hand=id(FString(TEXT("hand"))+end);
        // Rest angles 115.6, 60.0 and 104.9 degrees; folded, the bones lie in a Z against the flank.
        pos[arm]=rigid(bind(arm)+V(-9.*fold*sit,-side*1.5*sit,1.5*sit));rot[arm]=swing(P1,(169.-115.6)*fold);
        pos[ulna]=pos[arm]+rot[arm].RotateVector(bind(ulna)-bind(arm));rot[ulna]=swing(P2,(9.-60.)*fold);
        pos[hand]=pos[ulna]+rot[ulna].RotateVector(bind(hand)-bind(ulna));rot[hand]=swing(P3,(174.-104.9)*fold);
        for(int i=0;i<25;++i)
        {
            const int quill=id(FString::Printf(TEXT("q%02d%s"),i,end));
            double rest,shut;const FQuat* p;int bone;double bend=0.;
            if(i<10){rest=101.+62.*FMath::Pow(i/9.,.86);shut=177.+.35*i;p=&P3;bone=hand;bend=(1.-i/9.)*(6.*sin(beat-2.)*effort+3.*turn*side);}
            else if(i<21){const double u=(i-10+.5)/11.;rest=166.+11.*u;shut=181.+u*2.;p=&P2;bone=ulna;}
            else {rest=179.+3.*(i-21+.6)/4.;shut=184.;p=&P1;bone=arm;}
            pos[quill]=pos[bone]+rot[bone].RotateVector(bind(quill)-bind(bone));
            // Neighbouring planes blend where the wing bends.
            FQuat base=*p;
            if(i>=7 && i<13)base=FQuat::Slerp(P3,P2,(i-6.)/7.);
            else if(i>=18 && i<24)base=FQuat::Slerp(P2,P1,(i-17.)/7.);
            rot[quill]=base*FQuat(East,side*FMath::DegreesToRadians(bend))*FQuat(Up,side*FMath::DegreesToRadians((shut-rest)*fold+L.Land*air*(i<10?-3.:0.)));
        }
        // Legs: stretched along the tail in flight, forward for the landing, standing on the branch.
        const int leg=id(FString(TEXT("leg"))+end),foot=id(FString(TEXT("foot"))+end);
        const double reach=FMath::Max(sit,L.Land);
        pos[leg]=rigid(bind(leg));
        rot[leg]=FQuat::Slerp(trunk*Pitch(-68.),trunk*Pitch(22.),L.Land*(1.-sit));
        pos[foot]=pos[leg]+rot[leg].RotateVector(bind(foot)-bind(leg));rot[foot]=FQuat::Slerp(rot[leg]*Pitch(-34.),Pitch(-12.),reach);
        if(sit>0.)
        {
            const V stand(1.5,side*7.,-23.5);
            pos[foot]=Mix(pos[foot],stand,sit);
            rot[leg]=FQuat::Slerp(rot[leg],FQuat::FindBetweenVectors(bind(foot)-bind(leg),stand-pos[leg]),sit);
        }
    }
    // Tail fan: a rudder in turns, wide open as a brake.
    damp(L.Spread,FMath::Max(L.Land,dead?.5:FMath::Abs(turn)*.7+.15*LiftOff),6.);
    rot[tail]=trunk*FRotator(-6.*air-20.*L.Land*air-13.*sit+3.*sin(t*1.7),0,-10.*turn*air).Quaternion();pos[tail]=rigid(bind(tail));
    FTransform upright(dead?FRotator(0,FlightYaw,0):Facing,FlightPos,V(Profile(2).Scale));
    for(int s=0;s<2;++s)
    {
        const TCHAR* end=s?TEXT("_r"):TEXT("_l");const double side=s?1.:-1.;
        for(int k=0;k<3;++k)
        {
            const int fan=id(FString::Printf(TEXT("fan%d%s"),k,end));
            pos[fan]=pos[tail]+rot[tail].RotateVector(bind(fan)-bind(tail));
            rot[fan]=rot[tail]*FQuat(Up,-side*FMath::DegreesToRadians((4.+9.*k)*L.Spread-(3.+3.4*k)*sit));
        }
        // Golden ribbons trail behind in world space and hang down below the branch.
        const int first=id(FString::Printf(TEXT("band0%s"),end));
        const V anchor=pos[tail]+rot[tail].RotateVector(bind(first)-bind(tail));
        V last=upright.TransformPosition(anchor);
        const V back=upright.TransformVector(rot[tail].RotateVector(V(-1,side*.05,0))).GetSafeNormal();
        if(!L.Tied)for(int k=0;k<8;++k)L.Band[s][k]=last+back*(24.*k);
        L.Band[s][0]=last;
        V heading=back;
        for(int k=1;k<8;++k)
        {
            V& p=L.Band[s][k];
            const double wave=sin(t*(2.1+.004*speed)-k*.9+s*1.7);
            p+=(Up*(-150.-40.*k*sit)*(1.-.75*FMath::Min(1.,speed/600.))+upright.TransformVector(V(0,1,0))*(26.+.03*speed)*wave+Up*(20.+.03*speed)*sin(t*2.7-k*1.1+s))*dt;
            V d=(p-last).GetSafeNormal(1.e-6,heading);
            // Stiff at the root, loose at the tip.
            d=Mix(d,heading,FMath::Clamp(.50-.055*k,0.,1.)*FMath::Min(1.,dt*(k==1?60.:22.))).GetSafeNormal();
            p=last+d*24.;
            if(L.Down>.5)p.Z=FMath::Max(p.Z,GroundZ(FlightPos)+2.);
            heading=(p-last).GetSafeNormal();last=p;
        }
        for(int k=0;k<7;++k)
        {
            const int band=id(FString::Printf(TEXT("band%d%s"),k,end));
            pos[band]=upright.InverseTransformPosition(L.Band[s][k]);
            const V dir=upright.InverseTransformVector(L.Band[s][k+1]-L.Band[s][k]).GetSafeNormal();
            const V sideways=(rot[tail].RotateVector(Right)-dir*dir.Dot(rot[tail].RotateVector(Right))).GetSafeNormal(1.e-6,Right);
            // Column frame: the ribbon points along -X in the bind pose.
            rot[band]=FRotationMatrix::MakeFromXY(-dir,sideways).ToQuat();
        }
    }
    L.Tied=true;
    ShowPose(2,pos,rot,upright);
}

// Arrows sit in the visible body. The hit itself was decided by the anatomy volumes before.
void AGroveGameMode::SeatInBeast(FGroveArrow& arrow) const
{
    static const FBody Tusker[]={{TEXT("hips"),TEXT("spine"),36},{TEXT("spine"),TEXT("chest"),37},{TEXT("chest"),TEXT("neck"),34},{TEXT("neck"),TEXT("head"),27},{TEXT("head"),TEXT("jaw"),19},{TEXT("fore_l"),TEXT("elbow_l"),15},{TEXT("fore_r"),TEXT("elbow_r"),15},
        {TEXT("elbow_l"),TEXT("wrist_l"),10},{TEXT("elbow_r"),TEXT("wrist_r"),10},{TEXT("femur_l"),TEXT("tibia_l"),18},{TEXT("femur_r"),TEXT("tibia_r"),18},{TEXT("tibia_l"),TEXT("hock_l"),10},{TEXT("tibia_r"),TEXT("hock_r"),10},{TEXT("hock_l"),TEXT("heel_l"),8},{TEXT("hock_r"),TEXT("heel_r"),8},{TEXT("wrist_l"),TEXT("toe_l"),8},{TEXT("wrist_r"),TEXT("toe_r"),8}};
    static const FBody Raptor[]={{TEXT("tail"),TEXT("body"),9},{TEXT("body"),TEXT("neck"),11},{TEXT("neck"),TEXT("head"),7},{TEXT("arm_l"),TEXT("ulna_l"),4},{TEXT("ulna_l"),TEXT("hand_l"),4},{TEXT("hand_l"),TEXT("q00_l"),4},{TEXT("arm_r"),TEXT("ulna_r"),4},{TEXT("ulna_r"),TEXT("hand_r"),4},{TEXT("hand_r"),TEXT("q00_r"),4}};
    static const FBody Cat[]={{TEXT("hips"),TEXT("spine"),12},{TEXT("spine"),TEXT("chest"),12},{TEXT("chest"),TEXT("neck_1"),14},{TEXT("neck_1"),TEXT("head"),10},{TEXT("head"),TEXT("jaw"),8},{TEXT("fore_l"),TEXT("knee_l"),5},{TEXT("fore_r"),TEXT("knee_r"),5},{TEXT("knee_l"),TEXT("hoof_l"),4},{TEXT("knee_r"),TEXT("hoof_r"),4},
        {TEXT("femur_l"),TEXT("tibia_l"),9},{TEXT("femur_r"),TEXT("tibia_r"),9},{TEXT("tibia_l"),TEXT("hock_l"),5},{TEXT("tibia_r"),TEXT("hock_r"),5},{TEXT("hock_l"),TEXT("toe_l"),4},{TEXT("hock_r"),TEXT("toe_r"),4}};
    const int id=arrow.Animal;const auto& rig=Rigs[id];
    const TConstArrayView<FBody> parts=id==1 && Hetzer()?TConstArrayView<FBody>(Cat):id==1?TConstArrayView<FBody>(Tusker):TConstArrayView<FBody>(Raptor);
    const V from=Bodies[id].TransformPosition(arrow.Point),dir=Bodies[id].TransformVector(arrow.Velocity).GetSafeNormal();
    const double scale=Profile(id).Scale;
    double best=1.e9;V at=from;int bone=0,other=0;
    for(double s=-20.;s<=(id==1?120.:40.);s+=2.)
    {
        const V p=from+dir*s;
        for(const auto& part:parts)
        {
            const int i=rig.Bone.FindRef(part.A),j=rig.Bone.FindRef(part.B);
            const double d=FMath::PointDistToSegment(p,rig.World[i].GetLocation(),rig.World[j].GetLocation())-part.R*scale;
            if(d<best-.01){best=d;at=p;bone=i;other=j;}
        }
        if(best<=0.)break;
    }
    if(best>0.)
    {
        const V near=FMath::ClosestPointOnSegment(at,rig.World[bone].GetLocation(),rig.World[other].GetLocation());
        at+=(near-at).GetSafeNormal()*(best+3.);
    }
    else at+=dir*(id==1?14.:9.);
    arrow.Bone=bone;
    const FTransform frame(rig.World[bone].GetRotation(),rig.World[bone].GetLocation());
    arrow.Seat=frame.InverseTransformPosition(at);
    arrow.Lay=frame.InverseTransformVector(dir);
}
