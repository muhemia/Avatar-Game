#include "AnimNode_Ashen.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "GroveRunner.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"

void FAnimNode_Ashen::PreUpdate(const UAnimInstance* Instance)
{
    auto* Runner=Cast<AGroveRunner>(Instance->GetOwningActor());
    Frame=Runner ? Runner->Ashen : FAshenFrame{};
}

void FAnimNode_Ashen::CacheBones_AnyThread(const FAnimationCacheBonesContext& Context)
{
    const auto& Bones=Context.AnimInstanceProxy->GetRequiredBones();
    Index.Reset(); Rest.Reset(); Parents.Reset();
    for(int32 I=0;I<Bones.GetCompactPoseNumBones();++I)
    {
        const FCompactPoseBoneIndex Bone(I);
        const auto Parent=Bones.GetParentBoneIndex(Bone);
        const auto MeshIndex=Bones.MakeMeshPoseIndex(Bone);
        Index.Add(Bones.GetReferenceSkeleton().GetBoneName(MeshIndex.GetInt()),I);
        Parents.Add(Parent.GetInt());
        const auto& Local=Bones.GetRefPoseTransform(Bone);
        const FTransform Facing(FRotator(0,-90,0));
        Rest.Add(Local*(Parent.GetInt()==INDEX_NONE ? Facing : Rest[Parent.GetInt()]));
    }
    Twin.SetNum(Rest.Num());
    for(const auto& Pair:Index)
    {
        FString Name=Pair.Key.ToString();
        if(Name.EndsWith(TEXT("_l")))Name=Name.LeftChop(1)+TEXT("r");
        else if(Name.EndsWith(TEXT("_r")))Name=Name.LeftChop(1)+TEXT("l");
        const int32* Other=Index.Find(FName(*Name));
        Twin[Pair.Value]=Other?*Other:Pair.Value;
    }
}

// Rotation of every bone relative to its rest pose, in the solver's forward-X frame.
FAnimNode_Ashen::FGuide FAnimNode_Ashen::Sample(const FPoseContext& Context,FName Take,double Phase,bool Loop) const
{
    FGuide G;
    const auto* Found=Takes.Find(Take);
    const UAnimSequence* Seq=Found?Found->Get():nullptr;
    if(!Seq || Seq->GetPlayLength()<=0.f || Seq->GetSkeleton()!=Context.Pose.GetBoneContainer().GetSkeletonAsset())return G;
    FPoseContext Clip(Context);
    Clip.ResetToRefPose();
    FAnimationPoseData Data(Clip);
    const double Unit=Loop?Phase-FMath::FloorToDouble(Phase):FMath::Clamp(Phase,0.,1.);
    Seq->GetAnimationPose(Data,FAnimExtractContext(Unit*Seq->GetPlayLength(),false,{},Loop));
    TArray<FTransform,TInlineAllocator<80>> World;
    G.Turn.SetNum(Rest.Num());
    for(int32 I=0;I<Rest.Num();++I)
    {
        const FTransform& Local=Clip.Pose[FCompactPoseBoneIndex(I)];
        World.Add(Local*(Parents[I]==INDEX_NONE?FTransform(FRotator(0,-90,0)):World[Parents[I]]));
        G.Turn[I]=(World[I].GetRotation()*Rest[I].GetRotation().Inverse()).GetNormalized();
    }
    G.Hip=World[Index.FindChecked("pelvis")].GetLocation()-FVector(0,0,108);
    G.Valid=true;
    return G;
}

void FAnimNode_Ashen::Mix(FGuide& Into,const FGuide& Other,double Weight)
{
    if(!Other.Valid || Weight<=.001)return;
    if(!Into.Valid){Into=Other;return;}
    for(int32 I=0;I<Into.Turn.Num();++I)Into.Turn[I]=FQuat::Slerp(Into.Turn[I],Other.Turn[I],Weight).GetNormalized();
    Into.Hip=FMath::Lerp(Into.Hip,Other.Hip,Weight);
}

FAnimNode_Ashen::FGuide FAnimNode_Ashen::Mirror(const FGuide& Source) const
{
    FGuide G=Source;
    if(!G.Valid)return G;
    for(int32 I=0;I<G.Turn.Num();++I)
    {
        const FQuat& Q=Source.Turn[Twin[I]];
        G.Turn[I]=FQuat(-Q.X,Q.Y,-Q.Z,Q.W);
    }
    G.Hip.Y*=-1.;
    return G;
}

void FAnimNode_Ashen::Evaluate_AnyThread(FPoseContext& Output)
{
    Output.ResetToRefPose();
    if(!Frame.Ready || Rest.Num()!=Output.Pose.GetNumBones() || Rest.Num()!=77 || !Index.Contains("bow_grip"))return;
    using V=FVector;
    const V X(1,0,0),Y(0,1,0),Z(0,0,1);
    // Spear and sickles replace the poses of the bow. For the red Ashen nothing changes here.
    FAshenFrame F=Frame;
    const bool spear=F.Weapon==1,blades=F.Weapon==2;
    if(F.Weapon){F.Present=F.Fit=F.Take=F.Recoil=0.;F.Loaded=false;}
    // Places measured at the capsule, seen from the scaled body.
    auto real=[&](V P){return F.Scale==1. && F.Base==-108.?P:V(P.X/F.Scale,P.Y/F.Scale,(P.Z-F.Base)/F.Scale-108.);};
    const double armed=F.Weapon?FMath::Clamp(FMath::Max(F.Arms,FMath::Max(F.Slash,F.Leap)),0.,1.):0.;
    // Solve in forward-X centimetres. The game thread publishes targets only.
    TArray<FQuat,TInlineAllocator<80>> Rot;
    TArray<V,TInlineAllocator<80>> Pos;
    Rot.Init(FQuat::Identity,Rest.Num());
    Pos.Init(V::ZeroVector,Rest.Num());
    auto id=[&](FName Name){return Index.FindChecked(Name);};
    auto bind=[&](int i){return Rest[i].GetLocation();};
    auto origin=[&](int i){
        const int p=Parents[i];
        return Pos[p]+Rot[p].RotateVector(bind(i)-bind(p));
    };
    auto fk=[&](int i,FQuat Q){
        Pos[i]=origin(i);Rot[i]=Q.GetNormalized();
    };
    auto blend=[](FQuat A,FQuat B,double W){return FQuat::Slerp(A,B,W).GetNormalized();};
    auto align=[](V A,V B){return FQuat::FindBetweenVectors(A,B).GetNormalized();};
    // Authored takes. Every weight fades out for ropes, ledges, wall runs, flips and the bow.
    const bool authored=!F.Bake && Takes.Num()>0;
    // Hands reach their contact exactly, well before the contact pose has fully settled.
    auto release=[](double contact){return FMath::Clamp(1.-contact*1.6,0.,1.);};
    const double loose=release(F.Hang)*release(F.Climb)*release(F.Wall);
    const double flying=authored?FMath::Clamp(F.Air*loose*(1.-F.Tuck)*(1.-F.Low)*(1.-.75*F.Brace),0.,1.):0.;
    const double sliding=authored?FMath::Clamp(F.Low*F.Slide*loose*(1.-F.Tuck),0.,1.):0.;
    const double standing=authored?FMath::Clamp((1.-F.Air)*(1.-F.Low)*loose*(1.-F.Tuck)*(1.-F.Run)*(1.-F.Ground)*(1.-F.Sneak)*FMath::Clamp(1.-F.Pace*12.,0.,1.),0.,1.):0.;
    const double running=authored?FMath::Clamp(F.Ground*loose*FMath::Clamp(FMath::Max(F.Pace*3.1,F.Walk),0.,1.)*(1.-F.Sneak),0.,1.):0.;
    const double unarmed=release(F.Take)*(1.-armed);
    FGuide guide;
    // Weights of the finished guide per body part.
    double torsoW=0.,hipW=0.,limbW=0.,legW=0.,armW=0.;
    if(running>.01)
    {
        const double cycle=F.Stride/(2.*UE_PI);
        guide=Sample(Output,"Jog",cycle+.065,true);
        Mix(guide,Sample(Output,"Sprint",cycle+.050,true),F.Sprint);
        Mix(guide,Sample(Output,"Walk",cycle+WalkLead,true),F.Walk);
        torsoW=.72*running; limbW=.30*running; armW=.92*running;
    }
    auto overlay=[&](const FGuide& G,double w,double legs)
    {
        if(!G.Valid || w<=.01)return;
        Mix(guide,G,w/FMath::Max(w,w+torsoW*(1.-w)));
        torsoW=FMath::Lerp(torsoW,.92,w); limbW=FMath::Lerp(limbW,.92,w); armW=FMath::Lerp(armW,.94,w);
        hipW=FMath::Lerp(hipW,.92,w); legW=FMath::Lerp(legW,legs,w);
    };
    if(standing>.01)overlay(Sample(Output,"Idle",F.Time/2.5,true),standing,.96);
    const double kneeling=authored?F.Kneel*standing:0.;
    if(kneeling>.01)overlay(Sample(Output,"Kneel",F.Time/3.2,true),kneeling,.97);
    if(flying>.01)
    {
        // Rising plays the push-off and knee drive, falling settles into the glide.
        FGuide jump=Sample(Output,"JumpStart",FMath::Lerp(.52,.22,FMath::Clamp(F.Lift*1.35,0.,1.)),false);
        Mix(jump,Sample(Output,"JumpLoop",F.Time/2.5,true),FMath::Clamp(.25-F.Lift*2.4,0.,1.));
        FGuide other=Mirror(jump);
        Mix(jump,other,FMath::Clamp(.5-.5*F.Lead,0.,1.));
        jump.Hip=F.Hip;
        overlay(jump,flying,.80);
    }
    if(sliding>.01)
    {
        FGuide slide=Sample(Output,"Slide",F.Time/2.,true);
        // The crouched capsule is shorter. Rest the seat on its floor.
        slide.Hip.Z+=108.-F.Floor+11.;
        overlay(slide,sliding,.94);
    }
    // Wall run: sprinting torso and outer arm. The solver keeps both feet on the wall.
    const double walled=authored?FMath::Clamp(F.Wall*release(F.Hang)*release(F.Climb)*(1.-F.Tuck),0.,1.):0.;
    if(walled>.01)
    {
        const double cycle=F.Stride/(2.*UE_PI)+.05;
        overlay(Sample(Output,"Sprint",cycle,true),walled,0.);
        torsoW=FMath::Lerp(torsoW,.62,walled); limbW=FMath::Lerp(limbW,.40,walled); hipW*=1.-walled;
    }
    // Pull-up: the knees follow the authored vault while both palms stay on the measured lip.
    const double vaulting=authored?FMath::Clamp(F.PullUp*4.,0.,1.)*F.Climb*(1.-F.Tuck):0.;
    if(vaulting>.01)
    {
        overlay(Sample(Output,"Mantle",.25+.50*F.PullUp,false),vaulting,.74);
        torsoW=FMath::Lerp(torsoW,.50,vaulting); limbW=FMath::Lerp(limbW,.45,vaulting); hipW*=1.-vaulting;
    }
    // Ground roll: game logic turns the body once. The take contributes the limbs relative to the hips.
    const double rolling=authored?FMath::Clamp(F.RollPose,0.,1.):0.;
    if(rolling>.01)
    {
        FGuide ball=Sample(Output,"Roll",.12+.56*F.RollPhase,false);
        if(ball.Valid)
        {
            const FQuat Local=F.Pelvis*ball.Turn[id("pelvis")].Inverse();
            for(FQuat& Q:ball.Turn)Q=(Local*Q).GetNormalized();
            ball.Hip=F.Hip;
            overlay(ball,rolling,.90);
            hipW*=1.-rolling;
        }
    }
    legW*=1.-.999*(1.-unarmed)*standing;
    torsoW*=unarmed; limbW*=unarmed; armW*=unarmed; hipW*=unarmed;
    auto lead=[&](int i,FQuat Q,double w){return guide.Valid && w>.001?FQuat::Slerp(Q,guide.Turn[i],w).GetNormalized():Q.GetNormalized();};
    const int hip=id("pelvis"),chest=id("spine_03");
    Pos[hip]=F.Hip-V(14.*F.Climb,0,2.4+F.Run*2.5);
    if(guide.Valid)Pos[hip]=FMath::Lerp(Pos[hip],guide.Hip,hipW*(1.-flying));
    Rot[hip]=lead(hip,F.Pelvis,limbW);
    for(const auto& Part:{TPair<FName,FQuat>("spine_01",blend(F.Pelvis,F.Spine,.34)),TPair<FName,FQuat>("spine_02",blend(F.Pelvis,F.Spine,.68)),TPair<FName,FQuat>("spine_03",F.Spine)})
        fk(id(Part.Key),lead(id(Part.Key),Part.Value,torsoW));
    fk(id("neck_01"),lead(id("neck_01"),blend(F.Spine,F.Look,.47),torsoW*.75));
    fk(id("head"),lead(id("head"),F.Look,torsoW*.35));
    const double t=F.Time;
    Output.Curve.Set(TEXT("Blink"),float(F.Blink));
    Output.Curve.Set(TEXT("Focus"),float(F.Focus));
    fk(id("mane"),F.Look*FQuat(Y,HairMotion*(.2*F.Pace+.054*sin(7*t)-.1*F.Lift)));
    fk(id("scarf"),F.Spine*FQuat(Y,ScarfMotion*F.Fabric)*FQuat(X,(.08*sin(F.Stride-.6)+.28*F.Curve)*ScarfMotion));
    if(blades)
    {
        // Her long mane hangs by its own weight instead of following every nod, and streams out when she runs.
        auto level=[&](FQuat Q,double w){return blend(Q,FRotator(0,Q.Rotator().Yaw,0).Quaternion(),w);};
        const double stream=.42*F.Pace+.05*sin(3.1*t)-.12*F.Lift;
        fk(id("mane"),level(Rot[id("head")],.80)*FQuat(Y,HairMotion*stream));
        fk(id("scarf"),level(Rot[chest],.55)*FQuat(Y,ScarfMotion*(.42*F.Fabric+.10*F.Pace))*FQuat(X,.05*sin(F.Stride-.6)+.2*F.Curve));
    }
    // Fixed-length limbs. Map the rest bend plane to the target bend plane to avoid axial flips.
    auto solve=[&](int a,int b,int c,V Goal,V Pole,V restPole){
        const V A=origin(a);
        const V U=bind(b)-bind(a),L=bind(c)-bind(b);
        const double u=U.Size(),l=L.Size();
        const V axis=(Goal-A).GetSafeNormal(1.e-6,-Z);
        const double d=FMath::Clamp((Goal-A).Size(),FMath::Abs(u-l)+.5,u+l-.09);
        const double q=(d*d+u*u-l*l)/(2*d);
        const V norm=V::CrossProduct(axis,Pole).GetSafeNormal(1.e-6,Y);
        const V B=A+q*axis+V::CrossProduct(norm,axis)*sqrt(FMath::Max(0.,u*u-q*q));
        const V C=A+d*axis;
        const V reference=V::CrossProduct(U+L,restPole).GetSafeNormal();
        auto orient=[&](V r,V v){
            auto Q=FRotationMatrix::MakeFromXY(v,norm).ToQuat()*FRotationMatrix::MakeFromXY(r,reference).ToQuat().Inverse();
            return Q.GetNormalized();
        };
        Pos[a]=A;Pos[b]=B;Pos[c]=C;
        Rot[a]=orient(U,B-A);Rot[b]=orient(L,C-B);
    };
    const double ready=F.Present;
    const V sightUp=V::CrossProduct(F.Aim,Y).GetSafeNormal(1.e-6,Z);
    V stowed=F.Spine.RotateVector(V(0,-.7-F.Low*.42,.714-F.Low*.51)).GetSafeNormal();
    if(F.Low>.01)
    {
        // The crouched capsule leaves little room. Lay the stowed bow flat enough to clear the floor.
        const V rack=Pos[chest]+F.Spine.RotateVector(V(-32+F.Low*16,-4,9+F.Low*18));
        const double room=FMath::Clamp((rack.Z+F.Floor-9.)/92.,.04,1.);
        if(FMath::Abs(stowed.Z)>room)
        {
            V flat=stowed.GetSafeNormal2D(1.e-6,-Y)*sqrt(1.-room*room);
            flat.Z=stowed.Z<0.?-room:room;
            stowed=FMath::Lerp(stowed,flat,F.Low).GetSafeNormal();
        }
    }
    const V axis=FMath::Lerp(stowed,sightUp+Y*.145,ready).GetSafeNormal();
    const FQuat bowQ=FRotationMatrix::MakeFromZX(axis,F.Aim).ToQuat();
    // Distinct contact points in the bow frame. The arrow sits on the upper winding.
    const V shelf=bowQ.RotateVector(V(0,-2.94,7.99));
    const V hold=bowQ.RotateVector(V(.06,-3.15,-.32));
    const V hook=F.Aim*(-5.55)+Y*2.78-sightUp*2.52;
    const V anchor=Pos[id("head")]+Y*10.4+F.Aim*12.-sightUp*3.20;
    // Follow-through after the arrow has left: the bow arm gives, then settles again.
    const double loosed=F.Recoil*(1.-F.Fit);
    const V riser=anchor+F.Aim*(69.+5.*F.Draw+3.5*loosed)-sightUp*(5.*loosed)-Y*(2.5*loosed)-shelf;
    const V serving=anchor+F.Aim*(49.*(1.-F.Draw));
    const V quiver=Pos[chest]+F.Spine.RotateVector(V(-19,-16,-26));
    const V qAxis=F.Spine.RotateVector(V(0,.54,.84).GetSafeNormal());
    V hand[2];
    for(int i=0;i<2;++i)
    {
        const double s=i?1.:-1.;
        auto lr=[&](FName left,FName right){return id(i?right:left);};
        const int thigh=lr("thigh_l","thigh_r"),knee=lr("calf_l","calf_r"),foot=lr("foot_l","foot_r");
        V ankle=F.Feet[i];
        const double floor=1.-FMath::Max(F.Air,FMath::Max(F.Low,FMath::Max(F.Climb,F.Hang)));
        ankle.Z-=floor*3.6;
        ankle.Z=FMath::Lerp(ankle.Z,-38.,F.Low);
        ankle.Z=FMath::Max(ankle.Z,-101.4);
        ankle.X=FMath::Lerp(ankle.X,12.+5*s,F.Climb);
        // Stance: ankle follows the metatarsal through toe-off.
        double pitch=F.FootPitch[i];
        if(floor>.5)pitch=FMath::Lerp(FMath::Max(pitch,-FMath::Max(0.,ankle.Z+99.)*3.),pitch,F.Ground);
        solve(thigh,knee,foot,ankle,X+Y*s*(.14+.22*F.Sneak+.59*F.Low+.41*F.Tuck+.62*F.Climb),X);
        Rot[foot]=FRotator(pitch,s*7,0).Quaternion();
        fk(lr("ball_l","ball_r"),blend(Rot[foot],FRotator(0,s*7,0).Quaternion(),floor*FMath::Lerp(.6,FMath::Clamp(1.-(ankle.Z+89.)/18.,0.,1.),F.Ground)));

        if(guide.Valid && legW>.001)
        {
            // Free legs follow the take. Planted running feet never reach this branch.
            const int toe=lr("ball_l","ball_r");
            for(int j:{thigh,knee,foot,toe})fk(j,lead(j,Rot[j],legW));
        }
        const int clav=lr("clavicle_l","clavicle_r"),arm=lr("upperarm_l","upperarm_r");
        const int elbow=lr("lowerarm_l","lowerarm_r"),wrist=lr("hand_l","hand_r");
        const int palm=lr("palm_l","palm_r");
        const double lock=i?F.Fit:F.Take;
        const double raise=F.Hang*.47+F.Climb*.24+ready*.07;
        fk(clav,F.Spine*FQuat(X,s*raise));
        const V shoulder=origin(arm);
        V grip=F.Hands[i];
        // Keep the relaxed hands off the tassets, and the draw hand beside the jaw.
        grip.Y+=s*9.*(1.-F.Run)*(1.-F.Hang)*(1.-F.Climb)*(1.-F.Air)*(1.-F.Low)*(1.-F.Take);
        grip.Y+=F.Fit*(i?11.:3.);
        grip.X+=F.Fit*(i?8.:0.);
        grip.Z+=F.Fit*(i?4.:-2.);
        grip.Z=FMath::Lerp(grip.Z,-30.,F.Low);
        // Keep the palms at the measured lip while the body travels up and over it.
        if(F.Edge)
        {
            const double press=F.Climb*FMath::Clamp((F.LipHeight+49.)/31.,0.,1.);
            grip=FMath::Lerp(grip,real(V(43.,s*24,FMath::Clamp(F.LipHeight+3.,-23.,112.))),press);
        }
        // On the rope both palms close on its centreline, one above the other.
        grip=FMath::Lerp(grip,real(V(14,0,114+s*(6.+12*F.Pull))),F.Hang);
        const V palmRay=bind(palm)-bind(wrist);
        V reach=(grip-shoulder).GetSafeNormal();
        reach=FMath::Lerp(reach,Z,F.Hang*.73);
        reach=FMath::Lerp(reach,X,F.Climb*.72);
        const double arch=i?F.Fit:ready;
        grip=FMath::Lerp(grip,i?serving+hook:riser+hold,arch);
        reach=FMath::Lerp(reach,F.Aim,arch).GetSafeNormal(1.e-6,X);
        V goal=grip-reach*palmRay.Size();
        // Contralateral drive. The elbow leads the wrist, and folds on recovery.
        const double stepping=FMath::Max(F.Ground,F.Sneak*(1.-F.Low)*(1.-F.Air)*(1.-F.Hang)*(1.-F.Climb))*(1.-F.Take);
        const double phase=F.Stride+(i?0.:UE_PI);
        const double swing=cos(phase-.04);
        // Walking swings nearly straight arms, sneaking holds them bent before the chest.
        const double upper=FMath::DegreesToRadians(FMath::Lerp(FMath::Lerp(-16.-4.*F.Drive+(42.+10.*F.Sprint)*swing,-3.+21.*swing,F.Walk),11.+11.*swing*F.Ground,F.Sneak));
        const double lower=FMath::DegreesToRadians(FMath::Lerp(FMath::Lerp(78.+(42.+6.*F.Sprint)*cos(phase-.22)+6.*swing,17.+28.*cos(phase-.20),F.Walk),83.+10.*swing*F.Ground,F.Sneak));
        const V humerus=V(sin(upper),s*.21,-cos(upper)).GetSafeNormal();
        const V radius=V(sin(lower),-s*(.19+.23*swing),-cos(lower)).GetSafeNormal();
        const V elbowKey=shoulder+humerus*(bind(elbow)-bind(arm)).Size();
        const V wristKey=elbowKey+radius*(bind(wrist)-bind(elbow)).Size();
        goal=FMath::Lerp(goal,wristKey,stepping);
        V pole(-1,s*.52,-.65);
        pole=FMath::Lerp(pole,(elbowKey-shoulder).GetSafeNormal(),stepping);
        pole=FMath::Lerp(pole,V(-.62,s*1.,-.3),F.Hang+F.Climb);
        pole=FMath::Lerp(pole,i?V(-1,.74,-.47+F.Draw*.86):V(-.1,-.68,-.71),ready);
#include "AshenWaffen.inl"
        solve(arm,elbow,wrist,goal,pole,V(-1,s*.32,-.35));
        const V forearm=(Pos[wrist]-Pos[elbow]).GetSafeNormal();
        FQuat relaxed=align(palmRay,forearm);
        const V knuckle=bind(lr("index_01_l","index_01_r"))-bind(lr("pinky_01_l","pinky_01_r"));
        const FQuat basis=FRotationMatrix::MakeFromXZ(palmRay,knuckle).ToQuat().Inverse();
        const V across=V::CrossProduct(forearm,Y).GetSafeNormal(1.e-6,Z);
        relaxed=blend(relaxed,FRotationMatrix::MakeFromXZ(forearm,across-Y*s*.18).ToQuat()*basis,stepping);
        const FQuat gripRotation=FRotationMatrix::MakeFromXZ(F.Aim,i?sightUp-Y*.06:axis+Y*.10).ToQuat()*basis;
        const double close=FMath::Max(lock,FMath::Max(F.Hang,F.Climb));
        Rot[wrist]=blend(blend(relaxed,align(palmRay,reach),close),gripRotation,arch);
        // The wall-side palm keeps gliding along the surface.
        const double inner=walled*(s*F.Side>0.?1.:0.);
        if(F.Weapon && holding>.001)Rot[wrist]=blend(Rot[wrist],FRotationMatrix::MakeFromZX(shaft,forearm).ToQuat()*basis,holding);
        const double freeArm=armW*(1.-close)*(1.-.85*inner)*(1.-handled);
        if(guide.Valid && freeArm>.001)
        {
            fk(clav,lead(clav,Rot[clav],freeArm));
            for(int j:{arm,elbow,wrist})fk(j,lead(j,Rot[j],freeArm));
        }
        fk(palm,Rot[wrist]);
        hand[i]=Pos[palm];
        const double curl=FMath::Lerp(.23+.35*F.Run*(1.-.7*F.Walk)+.73*close,1.12,fist);
        for(const TCHAR* digit:{TEXT("index"),TEXT("middle"),TEXT("ring"),TEXT("pinky"),TEXT("thumb")})
        {
            const bool thumb=digit[0]=='t';
            for(int j=1;j<=3;++j)
            {
                const FName fingerName(*FString::Printf(TEXT("%s_0%d_%c"),digit,j,i?'r':'l'));
                const int joint=id(fingerName);
                const V dir=bind(joint)-bind(Parents[joint]);
                const V flexAxis=V::CrossProduct(dir,thumb?V(-1,0,-.6):V(.28,-s,.03)).GetSafeNormal();
                const bool index=digit[0]=='i';
                const bool little=digit[0]=='p';
                const bool third=digit[0]=='r';
                const double amount=(thumb?.41:.87)*curl;
                double key=amount;
                if(thumb)key=(j==1?.24:j==2?.43:.37);
                else if(!i)key=j==1?(index?.76:little?.68:.84):j==2?(little?.88:1.13):.68;
                else key=j==1?(index?.28:little?.63:.36):j==2?(little?1.3:1.04):.86;
                const double flex=FMath::Lerp(amount,key,arch);
                FQuat rotation=Rot[Parents[joint]]*FQuat(flexAxis,flex);
                if(j==1 && !thumb)
                {
                    const double split=i?(index?.06:third?-.025:little?-.03:.068):(index?-.23:little?.34:.08);
                    rotation=FQuat(Y,-arch*split*(i?1.:.22))*rotation;
                }
                fk(joint,rotation);
            }
        }
        if(i)
        {
            const double lift=FMath::Clamp((Pos[elbow].Z-shoulder.Z+24)/54.,0.,1.);
            fk(id("shell_r"),Rot[clav]*FQuat(X,.05+.78*lift));
            // The rigid plate rides up over the humerus in overhead and shooting poses.
            Pos[id("shell_r")]+=Z*(lift*5.2+ready*4.)+F.Spine.RotateVector(Y*(2.5*lift)+X*(2.*ready));
            fk(id("wing_r"),Rot[id("shell_r")]*FQuat(X,.05+.2*lift));
        }
    }
    // Each tab follows the nearer thigh. Keep the rear panels clear of the legs.
    for(int j=0;j<10;++j)
    {
        const double a=j*UE_PI/5.,c=cos(a),s=sin(a);
        const int thigh=id(s>0?"thigh_l":"thigh_r");
        const int knee=id(s>0?"calf_l":"calf_r");
        const V step=(Pos[knee]-Pos[thigh]).GetSafeNormal();
        const double flex=atan2(step.X,-step.Z);
        // Front and side tabs ride on the thigh, rear tabs lie back on the ground in a slide.
        const double front=FMath::Clamp((c+.35)/.95,0.,1.);
        const double swing=-FMath::Max(0.,flex)*front*1.04+FMath::Max(0.,-flex)*FMath::Max(0.,-c)+1.12*F.Low*F.Slide*FMath::Max(0.,-c);
        const double flare=ClothMotion*(.045*sin(F.Stride+j)+.24*F.Fabric+.012*F.FabricRate);
        const int leaf=id(*FString::Printf(TEXT("leaf_%02d"),j));
        const FQuat splay(X,-s*(.035+F.Low*.24+.16*FMath::Clamp(flex,0.,1.4)));
        double lay=swing+flare*(c<0?1.:.1);
        fk(leaf,F.Pelvis*FQuat(Y,lay)*splay);
        // Seated in a slide, the tips rest on the ground instead of passing through it.
        for(int n=0;n<14 && F.Low>.5 && Pos[leaf].Z-Rot[leaf].RotateVector(Z*46.).Z<1.5-F.Floor;++n)
        {
            lay+=c<.1?.11:-.11;
            fk(leaf,F.Pelvis*FQuat(Y,lay)*splay);
        }
    }

    auto place=[&](FName Name,V P,FQuat Q){
        const int i=id(Name); Pos[i]=P; Rot[i]=Q.GetNormalized();
    };
    place("quiver_base",quiver,F.Spine);
    const V bow=FMath::Lerp(Pos[chest]+F.Spine.RotateVector(V(-32+F.Low*16,-4,9+F.Low*18)),hand[0]-hold*ready,F.Take);
    place("bow_grip",bow,bowQ);
    const V drawn=hand[1]-hook*F.Fit;
    const V string=FMath::Lerp(bow-bowQ.RotateVector(X*13)+shelf,drawn,F.Fit);
    double length[2];
    for(int i=0;i<2;++i)
    {
        const double s=i?1.:-1.;
        const FQuat limb=bowQ*FQuat(Y,-s*.17*F.Draw);
        place(i?"bow_top":"bow_bottom",bow,limb);
        const V span=bow+limb.RotateVector(V(-13,0,s*82))-string;
        place(i?"string_top":"string_bottom",string,align(Z*s,span));
        length[i]=span.Size()/82.;
    }
    const V nock=F.Loaded?drawn:quiver+qAxis*78.-F.Spine.RotateVector(X*4.);
    const V line=F.Loaded?FMath::Lerp(-qAxis,(bow+shelf-drawn).GetSafeNormal(),F.Fit).GetSafeNormal(1.e-6,X):-qAxis;
    place("arrow_nock",nock,align(-Z,line));
    fk(id("tip_marker"),Rot[id("arrow_nock")]);
#include "AshenGeraet.inl"


    // Root stays in place. Apply acrobatics around the capsule centre and write local transforms.
    const FTransform MeshToBody(FRotator(0,-90,0),V(0,0,-108));
    for(int i=1;i<Rest.Num();++i)
    {
        const int p=Parents[i];
        const FQuat Q=Rot[i]*Rest[i].GetRotation();
        FTransform Local;
        if(p==0)
            Local=FTransform(F.Turn*Q,F.Turn.RotateVector(Pos[i])-Z*F.SpinDrop).GetRelativeTransform(MeshToBody);
        else
            Local=FTransform(Q,Pos[i]).GetRelativeTransform(FTransform(Rot[p]*Rest[p].GetRotation(),Pos[p]));
        Local.NormalizeRotation();
        Output.Pose[FCompactPoseBoneIndex(i)]=Local;
    }
    // The stowed shaft fits the 58 cm case. Unfold it only during the reach.
    Output.Pose[FCompactPoseBoneIndex(id("arrow_nock"))].SetScale3D(V(1,F.Loaded?1.:.54,1));
    for(int i=0;i<2;++i)
        Output.Pose[FCompactPoseBoneIndex(id(i?"string_top":"string_bottom"))].SetScale3D(V(1,length[i],1));
    if(spear)Output.Pose[FCompactPoseBoneIndex(id("bow_grip"))].SetScale3D(V(F.Spent>.17?.001:1.));
    // Sample authored local keys at the current foot phase. This never contributes root motion.
    // Torso, feet and equipment retain live targets during stepping and all contacts take priority.
    const double free=1.-FMath::Clamp(F.Take+F.Air+F.Wall+F.Climb+F.Hang+F.Low+F.Tuck,0.,1.);
    const double idleWeight=free*FMath::Clamp(1.-F.Pace*12.,0.,1.)*(1.-F.Run);
    const double runWeight=free*F.Ground*.68*FMath::Clamp(F.Pace*3.1,0.,1.);
    const bool resting=idleWeight>.01;
    const auto* seq=resting?RestCycle.Get():(F.Sprint<.5 && JogCycle?JogCycle.Get():RunCycle.Get());
    const double weight=F.Bake?0.:CycleStrength*(resting?idleWeight:runWeight);
    if(!authored && seq && seq->GetPlayLength()>0.f && weight>.01 && seq->GetSkeleton()==Output.Pose.GetBoneContainer().GetSkeletonAsset())
    {
        FPoseContext clip(Output);
        clip.ResetToRefPose();
        FAnimationPoseData data(clip);
        const double seconds=resting?FMath::Fmod(F.Time,seq->GetPlayLength()):F.Stride*seq->GetPlayLength()/(2.*UE_PI);
        seq->GetAnimationPose(data,FAnimExtractContext(seconds,false,{},true));
        if(!resting && JogCycle && RunCycle && F.Sprint>.005 && F.Sprint<.995)
        {
            const auto* other=F.Sprint<.5?RunCycle.Get():JogCycle.Get();
            if(other->GetSkeleton()==seq->GetSkeleton() && other->GetPlayLength()>0.f)
            {
                FPoseContext layer(Output);
                layer.ResetToRefPose();
                FAnimationPoseData layerData(layer);
                other->GetAnimationPose(layerData,FAnimExtractContext(F.Stride*other->GetPlayLength()/(2.*UE_PI),false,{},true));
                for(int n=1;n<Rest.Num();++n)
                {
                    const FCompactPoseBoneIndex k(n);
                    clip.Pose[k].BlendWith(layer.Pose[k],float(FMath::Min(F.Sprint,1.-F.Sprint)));
                }
            }
        }
        const int left=id("upperarm_l"),right=id("upperarm_r");
        const int scarf=id("scarf"),mane=id("mane");
        for(int i=1;i<Rest.Num();++i)
        {
            if(i==scarf || i==mane)continue;
            // The whole idle is editable. Only the free arm chains use the run cycle.
            if(!resting)
            {
                int ancestor=i;
                while(ancestor>0 && ancestor!=left && ancestor!=right)ancestor=Parents[ancestor];
                if(ancestor<=0)continue;
            }
            const FCompactPoseBoneIndex k(i);
            Output.Pose[k].BlendWith(clip.Pose[k],float(weight));
        }
    }
}
