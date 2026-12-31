#include "GroveRunner.h"
#include "GroveMovement.h"
#include "Atelier.h"
#include "GroveHeld.h"
#include "GroveGameMode.h"
#include "Components/CapsuleComponent.h"

namespace {
using namespace GroveArt;
double EasePose(double x)
{
    x=FMath::Clamp(x,0.,1.);return x*x*(3.-2.*x);
}
// Fixed bone lengths with independently controlled contact and pole.
V Bend(V start,V& end,V pole,double a,double b)
{
    const V d=(end-start).GetSafeNormal();
    const double r=FMath::Clamp((end-start).Size(),FMath::Abs(a-b)+1.,a+b-.16);
    end=start+d*r;
    const double h=(a*a-b*b+r*r)/(2*r);
    return start+d*h+V::VectorPlaneProject(pole,d).GetSafeNormal()*sqrt(FMath::Max(0.,a*a-h*h));
}
}
void AGroveRunner::PoseRunner(double dt)
{
    using namespace GroveArt;
    GroveArt::Mesh m;
    TOptional<Rig> rig;
    auto prototype=[]()->const Sculpture& {static const Sculpture model(TEXT("Ashen"));return model;};
    if(Figure->IsVisible())rig.Emplace(prototype());
    auto* move=CastChecked<UGroveMovement>(GetCharacterMovement());
    const V v=GetVelocity();
    const double speed=v.Size2D(), pace=FMath::Min(1.,speed/GroveMotion::Sprint);
    const bool floor=move->IsMovingOnGround(), swing=move->Swinging();
    if(floor && PreviousZ< -360.)Landing=FMath::Clamp(-PreviousZ/1150.,0.,1.);
    PreviousZ=v.Z;
    auto damp=[dt](double& value,double target,double rate){value=GroveMotion::Blend(value,target,rate,dt);};
    damp(Landing,0.,11.);
    damp(ClimbPose,move->OnWall()?1.:0.,19.);
    const auto& gripWall=move->GripWall;
    const bool ledge=gripWall.Mode==FClimbState::Ledge;
    const double pullUp=gripWall.Mode==FClimbState::Pull?gripWall.Progress:0.;
    const double gripPose=ClimbPose*(1.-EasePose((pullUp-.60)/.4));
    if(move->OnWall()) ClimbStep+=dt*FMath::Min(17.,v.Size()*.034);
    damp(Gait,move->OnWall()?0.:FMath::Min(1.,speed/442.),16.);
    damp(AirPose,move->IsFalling()?1.:0.,floor?22.:13.);
    damp(HangPose,swing?1.:0.,18.);
    damp(CrouchPose,(IsCrouched() && !Sneaking)||SlideTime>0.?1.:0.,24.);
    damp(SneakPose,Sneaking?1.:0.,11.);
    damp(Bank,FMath::Clamp(v.Dot(GetActorRightVector())/900.,-1.,1.),9.);
    damp(Twist,LastNormal.Dot(GetActorRightVector())*FMath::Clamp(KickCooldown/GroveMotion::KickLock,0.,1.),22.);
    Breath+=dt;
    const double low=CrouchPose,hang=HangPose,aim=EasePose(Equip),t=Breath;
    if(swing)ClimbStep+=dt*move->Climb*9.;
    const double climb=swing?move->Climb:0.,pull=sin(ClimbStep)*climb;
    damp(WallPose,move->WallRunning?1.:0.,move->WallRunning?19.:16.);
    if(move->WallRunning) WallPoseSide=move->WallSide;
    const double wall=WallPose*(1.-aim)*(1.-hang);
    const double run=Gait*FMath::Max(1.-AirPose,wall)*(1.-hang)*(1.-low);
    const double charge=(Rush*.54+Surge*.46)*(1.-aim)*(1.-hang)*(1.-low);
    const double brace=ApproachFloor*AirPose*(1.-wall);
    const double cycle=1.09+1.85*sqrt(pace)+.48*charge+.24*wall;
    Stride=FMath::Fmod(Stride+dt*2.*UE_PI*cycle*Gait,2*UE_PI);
    const double contact=cos(Stride), side=sin(Stride)*run;
    const double lift=FMath::Clamp(v.Z/920.,-1.,1.);
    if(swing || IsCrouched() || (Aiming && Trick!=Parkour::Front && Trick!=Parkour::Back
       && Trick!=Parkour::Side && Trick!=Parkour::Diagonal)) RollTime=0.;
    const double progress=1.-RollTime/RollLength;
    const double spin=2*UE_PI*EasePose(progress);
    const double tuck=RollTime<=0. || Trick==Parkour::Reach ? 0. :
        EasePose(progress/.32)*EasePose((1.-progress)/.32);
    const double roll=Trick==Parkour::Roll?tuck:0.;
    const double stretch=(Trick==Parkour::Reach && RollTime>0.?sin(UE_PI*progress):.58*charge)
        *AirPose*(1.-brace)*(1.-tuck)*(1.-wall);
    FQuat turn=FQuat::Identity;
    if(RollTime>0.)
    {
        switch(Trick)
        {
        case Parkour::Twist: turn=FQuat((Up+East*.24).GetSafeNormal(),RollSign*spin);break;
        case Parkour::Vault: turn=FQuat(Right,spin)*FQuat(East,RollSign*.44*tuck);break;
        case Parkour::Cork: turn=FQuat((East*RollSign+Right*.48+Up*.69).GetSafeNormal(),spin);break;
        case Parkour::Front: turn=FQuat(Right,spin);break;
        case Parkour::Back: turn=FQuat(Right,-spin);break;
        case Parkour::Side: turn=FQuat(East,-RollSign*spin);break;
        case Parkour::Diagonal: turn=FQuat((Right-East*RollSign*.83).GetSafeNormal(),spin)
                                        *FQuat(Up,RollSign*tuck*1.1);break;
        case Parkour::Roll: turn=FQuat((Right+East*.23*RollSign).GetSafeNormal(),spin);break;
        case Parkour::WallSpin: turn=FQuat(East,RollSign*spin);break;
        default: break;
        }
        // Finish the rotation smoothly on contact, even when the feet are already running.
        RollTime=FMath::Max(0.,RollTime-dt*(move->WallRunning?1.8:1.));
    }
    // Rotate only the skinned visual around its tucked centre. The capsule stays upright.
    Figure->SetRelativeLocationAndRotation(V(0,0,-roll*32.),turn*FQuat(East,wall*WallPoseSide*.44));
    const double phase=2*Stride-1.6;
    const double bob=(1.1*sin(2.5*t)-run*(7.+(4.+3.*pace)*cos(phase))-Landing*15.)*(1.-low);
    const double idle=(1.-Gait)*(1.-hang)*(1.-low)*(1.-AirPose)*(1.-aim);
    const double rest=idle*(.81+.16*sin(t*1.35));
    const V hip(-Skid*14,3.8*side-4.1*rest+TurnLean*7.*run,FMath::Lerp(6.+bob,-25.,low)-tuck*4-2.8*rest-Skid*19.-9.*brace-7.*charge*run);

    const FQuat pelvis=FRotator(-5*run,-9*rest+12*(contact*.79-sin(Stride)*.61)*run,4*side+5*rest).Quaternion();
    const FQuat spine=FRotator((-2.-gripPose*(10.+39.*pullUp)+Skid*41.-30.*pace-12.*Drive*run-14.*Landing-44.*tuck-12.*charge*run-9.*stretch-15.*brace)*(1.-aim)*(1.-hang)*(1.-low)+low*58+hang*lift*21,
        run*(-17.*contact+11*sin(Stride))+aim*(48+20*DrawPose)+rest*13+Twist*27+low*18+hang*pull*9,
        -4*rest+6*side+14*Bank+18*TurnLean+26*Twist+low*18).Quaternion();
    const V waist=hip+pelvis.RotateVector(Up*16.);
    auto body=[&](double x,double y,double z){return waist+spine.RotateVector(V(x,y,z-132.));};
    const V head=body(0,0,178);
    const FQuat gaze=FRotator(-4.*pace-48.*tuck+8.*charge+sin(2.1*t)*2+aim*FRotator::NormalizeAxis(GetBaseAimRotation().Pitch)*.78,
        4.*sin(1.34*t)*(1.-Gait)+TurnLean*21,2.1*side+5*TurnLean).Quaternion();
    if(rig){rig->Set(0,hip,pelvis);}
    if(rig){rig->Set(1,waist,spine);}
    if(rig){rig->Set(2,head,gaze);}
    if(rig){rig->Set(3,head+gaze.RotateVector(V(-9,0,21)),gaze*FQuat(Right,.036+.41*pace+.052*sin(t*5)+.12*AirPose-.14*lift)*FQuat(East,.16*sin(4*t)+TurnLean*.34));}
    if(rig){rig->Set(4,hip+pelvis.RotateVector(V(-9,0,10)),pelvis*FQuat(Right,.19+pace*.62+.14*sin(t*6)));}
    const V quiverBase=body(-14,-3,115);
    const V quiverAxis=spine.RotateVector(V(.01,.53,.85).GetSafeNormal());
    if(rig)
    {
        static const Sculpture quiver(TEXT("Quiver"));
        quiver.Stamp(m,quiverBase,FQuat::FindBetweenNormals(Up,quiverAxis),V(.9));
    }
    V nock=quiverBase+quiverAxis*83.;
    for(int k=0;k<5;k++)
    {
        const V axis=(quiverAxis+Right*(k-2)*.049+East*(sin(k*5.)*.059)).GetSafeNormal();
        const V top=quiverBase+axis*(76.+sin(k*1.7)*6);
        // Only the exposed rear part is visible outside the leather case.
        if(rig)ArrowMesh().Stamp(m,top,(-axis).ToOrientationQuat(),V(.51,.91,.91));
        if(!k)nock=top;
    }
    V palms[2];
    const double pitch=FMath::DegreesToRadians(GetBaseAimRotation().Pitch);
    const V forward(cos(pitch),0,sin(pitch));
    const V rack=body(-19,-8,142);
    const double take=EasePose(Equip/.43),present=EasePose((Equip-.35)/.65);
    const double reach=EasePose(Nock/.4),fit=EasePose((Nock-.39)/.61);
    // The string, arrow rest and eye line meet along the sight direction.
    const V cheek=head+Right*8.6+Up*6.8;
    const V grip=Mix(rack,cheek+forward*(70.+22.*DrawPose),present)-Right*37*sin(present*UE_PI);
    const V drawPoint=cheek+forward*(52.-47.*DrawPose);
    for(int i=0;i<2;++i)
    {
        const double s=i?1.:-1.,lead=s*Lead;
        const int j=5+i*6;
        const V socket=hip+pelvis.RotateVector(Right*s*10);
        // Stance, toe-off, folded heel recovery, knee drive and foot strike.
        const double phaseLeg=FMath::Fmod(Stride/(2.*UE_PI)+i*.5,1.);
        const double stance=FMath::Min(.37,119.*cycle/FMath::Max(1.,speed));
        const double back=FMath::Clamp(speed*stance/(2.*cycle),15.,58.);
        const double u=FMath::Clamp((phaseLeg-stance)/(1.-stance),0.,1.);
        double x=back*(1.-2.*phaseLeg/stance),z=0.;
        if(phaseLeg>=stance)
        {
            x=FMath::Lerp(-back,back,EasePose((u-.17)/.69))-25*sin(2*UE_PI*u);
            z=(39.+pace*42.)*sin(u*UE_PI)*(.96+.29*cos(u*UE_PI));
        }
        V ankle=V(-2.+x*Gait,s*(11.+Gait*2),-97.+z*Gait);
        ankle+=V(-s*10.4*rest,s*2.7*rest,0);
        ankle=Mix(ankle,V(17+s*29,s*18,-97),Skid);
        ankle=Mix(ankle,hip+V(lead*57-14*lift,s*16,-59+lead*17+10*lift),AirPose);
        ankle=Mix(ankle,hip+V(22+lead*14,s*17,-28+lead*8),tuck);
        ankle=Mix(ankle,hip+V(lift*41-20+14*s+22*s*pull,s*16,-76+9*s+23*s*pull),hang);
        ankle=Mix(ankle,hip+V(79-22*s,19*s,-9+2*s),low);
        ankle=Mix(ankle,hip+V(lead*57.-27.,s*17.,-49.+lead*13.),stretch);
        ankle=Mix(ankle,hip+V(23.+lead*21.,s*18.,-79.+lead*8.),brace*(1.-tuck));
        ankle=Mix(ankle,hip+V(x,WallPoseSide*(25.+14.*cos(Stride+i*UE_PI))+s*9.,-68.+z*.63),wall*(1.-tuck));
        const double step=s*sin(ClimbStep);
        ankle=Mix(ankle,hip+V(32.-11.*cos(ClimbStep)*s,21.*s,-55.+step*25.+pullUp*43.),gripPose);
        V knee=Bend(socket,ankle,East+Right*s*(.13+.5*tuck+.4*low),53,52);
        if(rig){rig->Link(j,socket,knee);rig->Link(j+1,knee,ankle);}
        PoseContacts.Add(i?TEXT("FootR"):TEXT("FootL"),ankle);
        if(rig){rig->Set(j+2,ankle,FRotator(-run*52*sin(u*UE_PI)-25*AirPose+low*33-hang*28,7*s,0).Quaternion());}
        Ashen.FootPitch[i]=-run*52*sin(u*UE_PI)-25*AirPose+low*33-hang*28;
        Ashen.Feet[i]=ankle;
        const V shoulder=body(0,21*s,166);
        const double drive=s*(-contact*.78+sin(Stride)*.62);
        // Opposite arm leads the supporting leg, elbow drives the recovery.
        const double driveWidth=37.+17.*pace+12.*charge;
        V hand=shoulder+V(6+run*(12-drive*driveWidth),s*(8+run*(2+5*drive)),-69+run*(36-drive*33));
        hand+=V((s*7+2.7*sin(t*1.63))*rest,-s*4.2*rest,(4.+s*2.8+1.5*sin(t*2))*rest);
        hand=Mix(hand,shoulder+V(-s*38,s*31,-43),Skid);
        hand=Mix(hand,shoulder+V(-lead*61,s*(27+FMath::Abs(Twist)*21),-9-lead*23+14*lift),AirPose);
        hand=Mix(hand,shoulder+V(lead*65.-6.,s*37.,-17.+lead*29.),stretch);
        hand=Mix(hand,shoulder+V(28.,s*58.,-31.),brace);
        const bool inside=s*WallPoseSide>0.;
        hand=Mix(hand,shoulder+V(inside?28.+drive*18.:drive*45.,s*(inside?18.:58.),inside?38.:-18.),wall);
        hand=Mix(hand,hip+V(42.+lead*8.,20*s,-2.+lead*7.),tuck);
        if(s*RollSign>0.)hand=Mix(hand,hip+V(58,26*s,-49),roll*EasePose((.54-progress)*5.));
        hand=Mix(hand,V(16,6*s,115+s*(6+18*pull)),hang);
        hand=Mix(hand,V(s*27,33*s,-37),low);
        const double palmHeight=ledge?93.:pullUp>0.?88.-pullUp*160.:65.-step*37.;
        hand=Mix(hand,V(43.,s*(29.+step*6.),palmHeight),gripPose);
        if(!i) hand=Mix(hand,grip,take);
        else
        {
            const V fetch=Mix(nock,drawPoint,fit)+Up*35*sin(fit*UE_PI)+Right*22*sin(fit*UE_PI);
            hand=Mix(hand,fetch,reach);
            hand=Mix(hand,head+V(-18,20,7),FMath::Clamp(Recoil/.22,0.,1.));
        }
        const V pole=Mix(V(-1,s*.33,-.77),i?V(-1,.52,-.72+.9*DrawPose):V(0,-.8,-.25),aim);
        // The procedural chains end at the wrist, eight centimetres behind the grip.
        const double lock=i?fit:present;
        const V offset=(forward*8.2-Right*s*4.4)*lock;
        hand-=offset;
        V elbow=Bend(shoulder,hand,pole,38,34);
        if(rig){rig->Link(j+3,shoulder,elbow);rig->Link(j+4,elbow,hand);}
        const FQuat relaxed=FQuat::FindBetweenNormals(-Up,(hand-elbow).GetSafeNormal());
        if(rig){rig->Set(j+5,hand,FQuat::Slerp(relaxed,FQuat(Right,-UE_HALF_PI-pitch),lock));}
        palms[i]=hand+offset;
    }
    LocalGrip=(palms[0]+palms[1])*.5;
    const V handle=Mix(rack,palms[0],present);
    PoseContacts.Add(TEXT("HandL"),palms[0]);
    PoseContacts.Add(TEXT("HandR"),palms[1]);
    PoseContacts.Add(TEXT("Bow"),handle);
    PoseContacts.Add(TEXT("Quiver"),quiverBase);
    PoseContacts.Add(TEXT("Head"),head);
    if(Nock>.28 && Recoil<=0.)
    {
        const FQuat arrowPose=FQuat::Slerp((-quiverAxis).ToOrientationQuat(),(handle-palms[1]).ToOrientationQuat(),fit);
        ArrowTip=palms[1]+arrowPose.RotateVector(East*117.);
    }
    // Publish the same timing and targets to the bound skeletal mesh.
    if(!rig)
    {
        Ashen.Ready=true;
        Ashen.Edge=move->OnWall() && gripWall.Edge;
        Ashen.LipHeight=Ashen.Edge?gripWall.Goal.Z-112.-GetActorLocation().Z:0.;
        Ashen.Turn=turn*FQuat(East,wall*WallPoseSide*.44);
        Ashen.SpinDrop=roll*32.;
        Ashen.Hip=hip; Ashen.Pelvis=pelvis; Ashen.Spine=spine; Ashen.Look=gaze;
        Ashen.Hands[0]=palms[0]; Ashen.Hands[1]=palms[1];
        Ashen.Aim=forward; Ashen.Pace=pace; Ashen.Low=low; Ashen.Run=run;
        Ashen.Hang=hang; Ashen.Climb=gripPose; Ashen.Wall=wall;
        Ashen.Time=t; Ashen.Stride=Stride; Ashen.Pull=pull;
        Ashen.Present=present; Ashen.Draw=DrawPose; Ashen.Take=take;
        Ashen.Fit=Recoil>0.?0.:fit; Ashen.Loaded=Nock>.28 && Recoil<=0.;
        Ashen.ArrowTip=ArrowTip; Ashen.Air=AirPose; Ashen.Tuck=tuck;
        Ashen.Lift=lift; Ashen.Side=WallPoseSide;
        static const bool recording=FParse::Param(FCommandLine::Get(),TEXT("AshenRecord"));
        Ashen.Bake=recording;
#include "AshenLocomotion.inl"
        return;
    }
    static const auto& hunter=prototype();
    static const Sculpture bow(TEXT("Thornbow"));
    const int32 start=m.P.Num();
    rig->Draw(m,Appearance);
    // Bend fingers progressively around the grip, string or vine. Keep knuckles planted.
    static const TArray<int32> fingers=[](){
        TArray<int32> ids;
        for(int32 k=0;k<hunter.Vert.Num();++k)
        {
            const auto& p=hunter.Vert[k];
            if((p.J==10 || p.J==16) && p.P.Z<90)ids.Add(k);
        }
        return ids;
    }();
    for(int32 k:fingers)
    {
        const auto& p=hunter.Vert[k];
        const double s=p.J==10?-1.:1.;
        const double curl=.19+.18*run+.68*FMath::Max(hang,s<0?take:fit);
        const double length=FMath::Max(0.,87.-p.P.Z);
        const double a=length*.32*curl;
        const double r=1./(.32*curl);
        const V delta(0,-s*r*(1.-cos(a)),length-r*sin(a));
        m.P[start+k]+=rig->Bones[p.J].TransformVector(delta);
    }
    const V axis=Mix(spine.RotateVector(V(0,.82,.57)),V(-sin(pitch),.32,cos(pitch)),present).GetSafeNormal();
    const FQuat rotation=FRotationMatrix::MakeFromZX(axis,forward).ToQuat();
    const int32 bowStart=m.P.Num();
    bow.Stamp(m,handle,rotation,V(1.,1.,.94-.069*DrawPose));
    for(int32 i=bowStart;i<m.P.Num();++i)
        m.P[i]-=rotation.RotateVector(East)*(13.*DrawPose*FMath::Square((m.P[i]-handle).Dot(axis)/72.));
    const V string=Mix(handle-rotation.RotateVector(East)*13,palms[1],Recoil>0.?0.:fit);
    for(double s:{-1.,1.})
        m.Rod(handle+rotation.RotateVector(V(-13-13*DrawPose,0,s*82*(.94-.069*DrawPose))),string,.26,.26,Dye(0xffdfad,.09),5);
    if(Nock>.28 && Recoil<=0.)
    {
        const FQuat liftArrow=FQuat::Slerp((-quiverAxis).ToOrientationQuat(),(handle-palms[1]).ToOrientationQuat(),fit);
        ArrowMesh().Stamp(m,palms[1],liftArrow);

    }
    // Stable material coordinates in rest space, independent of movement.
    const auto* old=Figure->GetProcMeshSection(0);
    if(old && old->ProcVertexBuffer.Num()==m.P.Num() && old->ProcIndexBuffer.Num()==m.I.Num())
        Figure->UpdateMeshSection(0,m.P,m.N,{},{},{},{},m.Colors,{});
    else
    {
        TArray<FVector2D> xy,zk;
        xy.SetNumZeroed(m.P.Num());zk.SetNumZeroed(m.P.Num());
        for(int32 i=0;i<hunter.Vert.Num();++i)
        {
            const auto& pt=hunter.Vert[i];
            xy[start+i]=FVector2D(pt.P.X,pt.P.Y);
            zk[start+i]=FVector2D(pt.P.Z,pt.Palette);
        }
        Figure->CreateMeshSection(0,m.P,m.I,m.N,xy,zk,{},{},m.Colors,{},false);
    }
}
