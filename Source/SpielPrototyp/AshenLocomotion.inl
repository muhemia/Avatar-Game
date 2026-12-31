// Ashen only. Visual stride, independent of movement, camera and the historical comparison rig.
auto& f=Ashen;
if(dt<=0.){f.Phase=0.;f.Fabric=f.FabricRate=0.;f.PreviousSpeed=speed;}
const double h=FMath::Clamp(dt,0.,.08);
const double jog=EasePose((speed-160.)/520.);
const double fast=EasePose((speed-520.)/1040.);
// Walking keeps one foot on the ground, sneaking adds bent knees and a low back. Both only exist below running speed.
const auto& kind=Held::Of(Hero);
const auto* forest=GetWorld()->GetAuthGameMode<AGroveGameMode>();
const bool strolls=forest && forest->Habitat && forest->Habitat->LivingAnimals;
f.Sneak=SneakPose;
f.Walk=GroveMotion::Blend(f.Walk,strolls && floor && !Sneaking && speed>12.?1.-EasePose((speed-330.)/170.):0.,9.,h);
const double tread=FMath::Max(f.Walk,f.Sneak)*(1.-low);
const double size=kind.Groesse;
f.Weapon=int(kind.Waffe);f.Scale=size;
const double cadence=FMath::Min(2.31,.91+.69*jog+.61*fast+.10*EasePose((speed-1560.)/600.));
const double gaitStride=size*FMath::Lerp(FMath::Lerp(82.,178.,FMath::Clamp(speed/278.,0.,1.15)),FMath::Lerp(62.,158.,FMath::Clamp(speed/180.,0.,1.1))+24.*FMath::Clamp((speed-198.)/122.,0.,1.),f.Sneak/FMath::Max(.001,f.Walk+f.Sneak));
const double hz=FMath::Lerp(cadence*FMath::Min(1.,speed/190.)/(1.+(size-1.)*.8),speed/gaitStride,tread);
const double strideDistance=FMath::Clamp(speed/size/FMath::Max(.001,hz),0.,1100.);
f.Phase=FMath::Fmod(f.Phase+h*hz*(1.-hang)*(1.-gripPose),1.);
const double ph=f.Phase*2.*UE_PI;
const double active=EasePose(FMath::Lerp(Gait,FMath::Min(1.,speed/95.),tread))*(1.-AirPose)*(1.-low)*(1.-hang)*(1.-gripPose)*(1.-wall)*(1.-tuck)*(1.-Skid);
f.Ground=active;
f.Stride=ph;
f.Sprint=fast;
f.Curve=TurnLean;
f.Slide=dt<=0.?0.:GroveMotion::Blend(f.Slide,SlideTime>0.?1.:0.,20.,h);
f.Brace=brace;
f.Lead=Lead;
f.Floor=GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
f.PullUp=pullUp; f.Step=ClimbStep;
f.RollPhase=progress; f.RollPose=roll;
f.Recoil=FMath::Clamp(Recoil/.22,0.,1.);
if(speed>45. || !floor || Aiming || BowDraw>0.)KneelTime=0.;
KneelTime=FMath::Max(0.,KneelTime-h);
f.Kneel=dt<=0.?0.:GroveMotion::Blend(f.Kneel,KneelTime>0.?1.:0.,KneelTime>0.?7.5:9.,h);
f.Drive=Drive;
const double strideWidth=FMath::Lerp(FMath::Clamp(strideDistance*(.34-.15*fast),26.,84.+10.*fast),strideDistance*.55,tread);
const double support=FMath::Min(FMath::Lerp(.49,.55,tread),strideWidth/FMath::Max(strideDistance,1.));
const double leadDist=strideWidth*FMath::Lerp(.344-.06*fast,.47,tread);
const double weight=cos(ph-UE_PI*support);
const double load=.5+.5*cos(2.*ph-2.*UE_PI*support);
const double push=cos(ph+(.04-.28*fast));
const double freeBody=active*(1.-aim);
f.Hip=Mix(f.Hip,V(-.9-2.7*Drive,-3.3*weight+6.*TurnLean,-.7+1.9*fast-(6.6+2.4*fast)*load-8.*Landing-2.*FMath::Max(0.,Drive)),active);
f.Pelvis=FQuat::Slerp(f.Pelvis,FRotator(-5.-3.*fast, (7.+3.*fast)*push,3.*weight+TurnLean*6.).Quaternion(),active);
f.Spine=FQuat::Slerp(f.Spine,FRotator(-8.-4.*jog-11.*fast-10.*Drive-1.6*load-12.*Landing,
    -(10.+6.*fast)*cos(ph-.18)+TurnLean*11.,-2.7*weight+TurnLean*17.+Bank*9.).Quaternion(),freeBody);
f.Look=FQuat::Slerp(f.Look,FRotator(-2.-fast+.82*cos(2*ph-.48),TurnLean*24.+1.7*sin(ph),TurnLean*5.-.8*weight).Quaternion(),freeBody);
if(tread>.001)
{
    // Highest over the standing leg, lowest with both feet down. The chest stays upright, the look calm.
    const double w=f.Walk*(1.-low)*active,vault=cos(2.*ph-2.*UE_PI*support);
    f.Hip=Mix(f.Hip,V(-1.5,-2.7*weight,-.8+3.1*vault-8.*Landing),w);
    f.Pelvis=FQuat::Slerp(f.Pelvis,FRotator(-2.,6.5*cos(ph),2.4*weight).Quaternion(),w);
    f.Spine=FQuat::Slerp(f.Spine,FRotator(-3.5+.8*vault,-7.*cos(ph-.12)+TurnLean*8.,-1.5*weight).Quaternion(),w*(1.-aim));
    f.Look=FQuat::Slerp(f.Look,FRotator(-1.5,2.4*sin(t*.7),-.4*weight).Quaternion(),w*(1.-aim));
    const double s=f.Sneak*(1.-low);
    f.Hip=Mix(f.Hip,V(-13.+2.*active*sin(2.*ph),-3.4*weight*active,-37.+1.8*vault*active+.8*sin(t*1.8)),s);
    f.Pelvis=FQuat::Slerp(f.Pelvis,FRotator(-19.,7.*cos(ph)*active,3.*weight*active).Quaternion(),s);
    const double crouched=s*(1.-aim);
    f.Spine=FQuat::Slerp(f.Spine,FRotator(-43.+1.5*vault*active,-6.*cos(ph-.2)*active+7.*sin(t*.55)*(1.-active),-2.*weight*active).Quaternion(),crouched);
    f.Look=FQuat::Slerp(f.Look,FRotator(-3.+1.5*sin(t*1.1),17.*sin(t*.55)*(1.-.6*active),0).Quaternion(),crouched);
}
// Non-uniform Hermite keys of the swing leg. End tangents match ground speed at toe-off and touch.
for(int i=0;i<2;++i)
{
    const double sideSign=i?1.:-1.;
    const double leg=FMath::Fmod(f.Phase+.5*i,1.);
    const double footY=sideSign*(9.6-2.*fast);
    const double rise=EasePose((leg/support-.42)/.58);
    const double rollOff=-(32.+13.*fast)*rise;
    const double pitchOff=FMath::DegreesToRadians(-rollOff);
    V foot(leadDist-strideDistance*leg+15.3*(1.-cos(pitchOff))+8.5*sin(pitchOff),
        footY,-101.25+15.3*sin(pitchOff)-8.5*(1.-cos(pitchOff))+4.6*rise);
    double angle=rollOff;
    // Walking lands on the heel and rolls over it, sneaking sets the ball down first.
    const double heel=(15.*f.Walk-9.*f.Sneak)*(1.-low);
    if(heel!=0.){const double in=1.-EasePose(leg/support/.17);angle+=heel*in;foot.Z+=.09*FMath::Abs(heel)*in;}
    if(leg>support)
    {
        const double u=(leg-support)/(1.-support);
        const double length=FMath::Min(690.,strideDistance*(1.-support));
        const double k=FMath::Lerp(FMath::Clamp(.21+.51*jog+.28*fast,0.,1.),.05+.30*f.Sneak,tread);
        const V p[]={
            V(leadDist-strideWidth+15.3*(1.-cos(pitchOff))+8.5*sin(pitchOff),-96.65+15.3*sin(pitchOff)-8.5*(1.-cos(pitchOff)),rollOff),
            V(-32.-39.*k,-84.+27.*k,-42.-21.*k),
            V(-26.-20.*k,-76.+52.*k,-56.-14.*k),
            V(-4.+17.*k,-80.+38.*k,-31.-9.*k),
            V(20.+24.*k,-93.+19.*k,-4.),
            V(leadDist+FMath::Min(17.,.037*length),-99.+6.*k,6.+.9*heel),
            V(leadDist,-101.25+.09*FMath::Abs(heel),heel)};
        const double time[]={0.,.138,.32,.56,.78,.926,1.};
        int j=0;
        while(j<5 && u>time[j+1])++j;
        auto tangent=[&](int n){
            if(n==0)return V(-length,108.,-155.);
            if(n==6)return V(-length,-32.,-44.);
            V vel=(p[n+1]-p[n-1])/(time[n+1]-time[n-1]);
            for(int d=0;d<3;d++)if((p[n+1][d]-p[n][d])*(p[n][d]-p[n-1][d])<=0.)vel[d]=0.;
            return vel;
        };
        const double span=time[j+1]-time[j];
        const V swingKey=FMath::CubicInterp(p[j],tangent(j)*span,p[j+1],tangent(j+1)*span,(u-time[j])/span);
        foot=V(swingKey.X,footY+sideSign*(2.5+fast)*sin(UE_PI*u),swingKey.Y);
        angle=swingKey.Z;
    }
    f.Feet[i]=Mix(f.Feet[i],foot+Up*3.6,active);
    f.FootPitch[i]=FMath::Lerp(f.FootPitch[i],angle,active);
    if(wall>.001)
    {
        // Wall run: the stance foot presses into the wall, the recovering knee drives clear of it.
        const double clear=FMath::Clamp((foot.Z+101.25)/62.,0.,1.);
        const V step=f.Hip+V(foot.X*.82+6.,WallPoseSide*(9.-20.*clear)+sideSign*5.,-80.+clear*46.);
        f.Feet[i]=Mix(f.Feet[i],step,wall*(1.-tuck));
        f.FootPitch[i]=FMath::Lerp(f.FootPitch[i],angle*.7-8.,wall*(1.-tuck));
    }
    if(hang>.001)
    {
        // Vine: the legs trail the swing, tuck through the bottom and kick out on the way up.
        const double kick=FMath::Clamp(f.Trail,-1.,1.),up=FMath::Max(0.,kick),back=FMath::Max(0.,-kick);
        V rope=f.Hip+V(-7.-11.*pace+62.*up-22.*back+sideSign*(5.+4.*up),sideSign*8.5,-84.+25.*up+9.*back+sideSign*4.);
        // Climbing the rope: both feet clamp it and push alternately with the pull.
        rope=Mix(rope,f.Hip+V(17.,sideSign*6.,-60.+17.*pull+sideSign*3.),FMath::Min(1.,FMath::Abs(climb)));
        f.Feet[i]=Mix(f.Feet[i],rope,hang);
        f.FootPitch[i]=FMath::Lerp(f.FootPitch[i],-34.+30.*up,hang);
    }
    if(aim>.001 && active<.5)
    {
        // Archer's stance, bow side forward. Only the feet move, the sight line stays put.
        f.Feet[i]+=V(sideSign<0.?15.:-13.,sideSign*4.,0.)*(aim*(1.-Gait)*(1.-AirPose)*(1.-low)*(1.-hang)*(1.-wall)*(1.-gripPose));
    }
}
// Damped angular response of the loose scarf to gravity, drag and acceleration.
const double inertial=FMath::Clamp((speed-f.PreviousSpeed)/FMath::Max(.001,h)/2600.,-1.,1.);
f.PreviousSpeed=speed;
const int steps=FMath::Max(1,FMath::CeilToInt(h*120.));
const double delta=h/steps;
for(int n=0;n<steps;++n)
{
    const double target=.11+.98*pace+.27*inertial+.14*lift+.10*active*sin(ph*2.-.72);
    f.FabricRate+=delta*(138.*(target-f.Fabric)-13.*f.FabricRate);
    f.Fabric=FMath::Clamp(f.Fabric+delta*f.FabricRate,-.08,1.34);
}
// The legs lag behind the swing like a loose pendulum.
for(int n=0;n<steps;++n)
{
    f.TrailRate+=delta*(330.*(hang*(lift*(lift>0.?2.7:1.1)+.12*sin(t*2.1))-f.Trail)-27.*f.TrailRate);
    f.Trail=FMath::Clamp(f.Trail+delta*f.TrailRate,-1.2,1.2);
}
if(gripPose>.001)
{
    // Climbing: weight moves over the supporting leg, the shoulders answer the reaching arm.
    const double reachSide=sin(ClimbStep)*(1.-pullUp),still=(1.-FMath::Min(1.,v.Size()/60.));
    f.Hip+=V(1.5*still*sin(t*1.7),-5.5*reachSide,2.4*FMath::Abs(cos(ClimbStep))*(1.-still))*gripPose;
    f.Pelvis=f.Pelvis*FQuat(FRotator(0,8.*reachSide*gripPose,7.*reachSide*gripPose).Quaternion());
    f.Spine=f.Spine*FQuat(FRotator(0,-7.*reachSide*gripPose,-5.*reachSide*gripPose).Quaternion());
    f.Look=FQuat::Slerp(f.Look,FRotator(24.*(1.-pullUp)-10.*pullUp,-14.*reachSide,0).Quaternion(),gripPose*.8);
}
// Spear and sickles: how far the arms are raised, thrown or cutting. The trunk turns into the throw and into each cut.
if(f.Weapon)
{
    f.Arms=EasePose(Equip);f.Draw=DrawPose;f.Spent=Spent;f.Aim=forward;
    f.Throw=f.Weapon==1?(Recoil>0.?EasePose((1.-Recoil/kind.Nachhall)*2.6):f.Throw*FMath::Exp(-9.*h)):0.;
    f.Leap=GroveMotion::Blend(f.Leap,Leaping?1.:0.,18.,h);
    f.SlashKind=SlashKind;f.SlashAt=Slash>0.?1.-Slash/SlashLength:1.;
    f.Slash=Slash>0.?EasePose(f.SlashAt/.16)*EasePose((1.-f.SlashAt)/.30):0.;
    if(f.Weapon==1)
        f.Spine=FQuat::Slerp(f.Spine,FRotator(-17.+.5*GetBaseAimRotation().Pitch,-26.,3.).Quaternion(),f.Throw*f.Arms);
    else
    {
        f.Spine=FQuat::Slerp(f.Spine,FRotator(-24.+.35*GetBaseAimRotation().Pitch,16.+14.*f.Draw,0.).Quaternion(),f.Arms*(1.-low));
        const double cut=EasePose((f.SlashAt-.18)/.40);
        const double yaw=f.SlashKind==0?FMath::Lerp(38.,-40.,cut):f.SlashKind==1?FMath::Lerp(-38.,40.,cut):0.;
        f.Spine=FQuat::Slerp(f.Spine,FRotator(f.SlashKind==2?FMath::Lerp(16.,-34.,cut):-14.,yaw,-.12*yaw).Quaternion(),f.Slash);
        f.Spine=FQuat::Slerp(f.Spine,FRotator(-26.,0.,0.).Quaternion(),f.Leap);
    }
}
const double blinkTime=FMath::Fmod(t,8.7);
auto blink=[&](double start){
    const double u=blinkTime-start;
    return EasePose(u/.061)*EasePose((.176-u)/.104);
};
f.Blink=FMath::Max(blink(1.16),FMath::Max(blink(4.76),blink(7.7)))*(1.-.94*aim);
f.Focus=FMath::Clamp(.84*aim+.38*active*fast+.2*Landing,0.,1.);
