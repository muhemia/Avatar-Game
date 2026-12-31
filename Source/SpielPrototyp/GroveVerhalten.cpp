// Behaviour of the forest animals on top of the shared senses in GroveSinne. Only active on levels with LivingAnimals.
#include "GroveGameMode.h"
#include "GroveRunner.h"
#include "Atelier.h"
#include "GroveTier.h"
#include "Engine/World.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

using namespace GroveArt;

V AGroveGameMode::WindNow() const
{
    // The night wind comes down the valley and turns slowly, so a stalk can be planned.
    return FRotator(0,WindTurn+205.+38.*sin(Time*.021)+14.*sin(Time*.057+1.),0).Vector();
}

void AGroveGameMode::Perceive(AGroveRunner* runner,double dt)
{
    if(!Thicket.Ready)Thicket.Build(GetWorld());
    const auto hunter=FPresence::Read(*runner,WindNow(),ShotNoise);
    // Entries stay in place, the sickles remember an animal by its index.
    for(const auto& other:Herd)if(other.IsValid())other->Live(*this,hunter,Thicket,dt);
    struct FBody {FWildState* State;V Eye;double Facing,Busy;};
    const FBody bodies[]={
        {&Deer,Prey+Up*(200.-95.*Browse),Heading+HeadTurn,Browse},
        {&Hog,Pig+FRotator(0,Yaw,0).Vector()*120.+Up*140.,Yaw+Bulk.Look,Bulk.Root},
        {&Bird,FlightPos+Up*20.,FlightYaw+(Perched?Wing.Look:0.),Perched?0.:.8}};
    for(int i=0;i<3;++i)
    {
        auto& state=*bodies[i].State;auto& mind=state.Mind;
        if(state.Health<=0.){mind.Enter(EMood::Calm);mind.Suspicion=0;state.Alarm=0;continue;}
        // A hit raises the alarm from outside.
        if(state.Alarm>state.Told+.001)mind.Startle(state.Last);
        const EMood before=mind.Mood;
        mind.Update(GetWorld(),hunter,Thicket,bodies[i].Eye,bodies[i].Facing,Profile(i).Senses,dt,bodies[i].Busy,state.Boost>0.);
        if(mind.Mood==EMood::Alarm)
        {
            if(mind.Lost<=0.){state.Last=mind.Focus;state.Motion=mind.Sees?hunter.Motion:V::ZeroVector;}
            else if(before!=EMood::Alarm)state.Last=mind.Focus;
            // Alarm keeps its old meaning for the rest of the game: Memory right after a sign, falling while the hunter is lost.
            state.Alarm=FMath::Max(.5,state.Memory-mind.Lost);
        }
        else state.Alarm=0.;
        state.Told=state.Alarm;
        if(before!=mind.Mood)
        {
            if(i==0 && before==EMood::Alarm)Alert=0.;
            if(i==0 && mind.Mood==EMood::Alarm)ChooseFlight();
            UE_LOG(LogTemp,Display,TEXT("SINNE t=%.2f tier=%d stimmung=%d->%d verdacht=%.2f abstand=%.0f sieht=%d hoert=%d riecht=%d deckung=%.2f"),
                Time,i,int(before),int(mind.Mood),mind.Suspicion,V::Dist(hunter.At,bodies[i].Eye),int(mind.Sees),int(mind.Hears),int(mind.Smells),mind.Hidden);
        }
    }
}

// Cover from the animal being hunted. Far away it counts as seen from ten metres in that direction.
double AGroveGameMode::CoverNow(AGroveRunner* runner) const
{
    const auto hunter=FPresence::Read(*runner,V::ZeroVector,false);
    return Thicket.Cover(hunter.Feet,hunter.Height,AimPoint(Quarry));
}

// An arrow strikes wood or ground: animals nearby look there instead of at the hunter.
void AGroveGameMode::Crack(const V& at)
{
    if(!Alive())return;
    for(const auto& other:Herd)if(other.IsValid() && other->Health>0.)other->Mind.Sound(other->GetActorLocation()+Up*other->Eye,at,1300.,other->Senses);
    const V ears[]={Prey+Up*150.,Pig+Up*120.,FlightPos};
    FWildState* states[]={&Deer,&Hog,&Bird};
    for(int i=0;i<3;++i)if(states[i]->Health>0.)states[i]->Mind.Sound(ears[i],at,1300.,Profile(i).Senses);
}

// Velis runs along the trail in the direction that leads away from the hunter.
void AGroveGameMode::ChooseFlight()
{
    const int n=Escape.Num();
    if(n<3)return;
    const V away=(Prey-Deer.Mind.Focus).GetSafeNormal2D();
    auto step=[n](int i){return ((i%n)+n)%n;};
    auto pick=[&](int first,int way)
    {
        // A point underfoot has no direction yet, look at the one behind it.
        for(int k=0;k<n && V::Dist2D(Escape[first],Prey)<300.;++k)first=step(first+way);
        return first;
    };
    const int ahead=pick(Waypoint,Way),behind=pick(step(Waypoint-Way),-Way);
    const double a=(Escape[ahead]-Prey).GetSafeNormal2D().Dot(away),b=(Escape[behind]-Prey).GetSafeNormal2D().Dot(away);
    if(b>a+.3){Way=-Way;Waypoint=behind;}else Waypoint=ahead;
}

// Everything Velis does while it is not running away: feed, stroll, listen, go and look, look back.
void AGroveGameMode::IdleVelis(AGroveRunner* player,double dt)
{
    const auto& mind=Deer.Mind;
    const double bearing=(mind.Focus-Prey).Rotation().Yaw,off=FRotator::NormalizeAxis(bearing-Heading);
    double pace=0.,feed=0.,turn=0.,want=Heading;
    if(mind.Mood==EMood::Calm)
    {
        if(Rested>0.)
        {
            // Head down for a few seconds, then a short look around.
            Rested-=dt;
            const double phase=FMath::Fmod(Rested,8.);
            feed=phase>1.9?1.:0.;
            turn=feed>0.?0.:34.*sin(Time*1.4);
            if(Rested<=0.)Stroll=4.+2.*(Waypoint%3);
        }
        else
        {
            Stroll-=dt;pace=118.;want=(Escape[Waypoint]-Prey).Rotation().Yaw;feed=.12;
            if(V::Dist2D(Escape[Waypoint],Prey)<140.)Waypoint=(Waypoint+Way+Escape.Num())%Escape.Num();
            if(Stroll<=0.)Rested=11.+4.*(Waypoint%4);
        }
    }
    else
    {
        turn=FMath::Clamp(off,-75.,75.);
        // First only the head turns, then the body follows.
        if(mind.Age>.8 && FMath::Abs(off)>38.)want=bearing;
        if(mind.Mood==EMood::Search)
        {
            want=bearing;
            if(mind.Age>1.6 && mind.Age<4.2 && FMath::Abs(off)<50. && V::Dist2D(mind.Focus,Prey)>900.)pace=100.;
        }
        if(mind.Mood==EMood::Check)turn+=30.*sin(mind.Age*1.5)*FMath::Min(1.,mind.Age*.5);
        Rested=FMath::Max(Rested,3.);
    }
    Browse+=(feed-Browse)*(1.-FMath::Exp(-(feed>Browse?2.4:7.)*dt));
    HeadTurn+=(turn-HeadTurn)*(1.-FMath::Exp(-5.*dt));
    Heading=FMath::FixedTurn(Heading,want,dt*78.);
    if(FMath::Abs(FRotator::NormalizeAxis(want-Heading))>60.)pace=FMath::Min(pace,45.);
    RunSpeed=FMath::FInterpConstantTo(RunSpeed,pace,dt,RunSpeed>200.?900.:190.);
    if(RunSpeed<1.)return;
    V next=Prey+FRotator(0,Heading,0).Vector()*RunSpeed*dt;
    if(GetWorld()->SweepTestByChannel(Prey+Up*98,next+FRotator(0,Heading,0).Vector()*60.+Up*98,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(39.f),
        FCollisionQueryParams(SCENE_QUERY_STAT(VelisWalk),false,player))){RunSpeed=0.;Rested=FMath::Max(Rested,5.);Heading+=dt*50.;return;}
    Prey=next;
}

// One way of moving for the boar: it accelerates, leans into turns and looks for a gap before it reaches a trunk.
bool AGroveGameMode::StepHog(AGroveRunner* player,double want,double turn,double pace,double push,double dt,bool blind)
{
    const FCollisionQueryParams query(SCENE_QUERY_STAT(Boar),false,player);
    // The cat clears the low walls of the race track, the boar goes round them.
    const double chest=Hetzer()?205.:120.;
    const auto body=FCollisionShape::MakeSphere(75.f);
    auto open=[&](double yaw,double far)
    {
        V p=Pig+FRotator(0,yaw,0).Vector()*far;p.Z=GroundZ(p);
        return !GetWorld()->SweepTestByChannel(Pig+Up*chest,p+Up*chest,FQuat::Identity,ECC_Visibility,body,query);
    };
    if(!blind && pace>1.)
    {
        const double far=FMath::Clamp(HogPace*.45,150.,Hetzer()?1050.:380.);
        if(!open(want,far))for(double a:{28.,-28.,56.,-56.,88.,-88.,125.,-125.})if(open(want+Side*a,far)){want+=Side*a;turn=FMath::Max(turn,260.);break;}
    }
    Yaw=FRotator::NormalizeAxis(FMath::FixedTurn(Yaw,want,dt*turn));
    const double limit=Hog.Pace(Hog.Top*(1.-.6*Hog.Limp)*(.6+.4*Hog.Health));
    HogPace=FMath::FInterpConstantTo(HogPace,FMath::Min(pace,limit),dt,pace>HogPace?push:push*1.35);
    if(HogPace<1.)return false;
    V next=Pig+FRotator(0,Yaw,0).Vector()*HogPace*dt;next.Z=GroundZ(next);
    FHitResult wedge;
    if(GetWorld()->SweepSingleByChannel(wedge,Pig+Up*chest,Pig+Up*(chest+1.),FQuat::Identity,ECC_Visibility,body,query) && wedge.bStartPenetrating)
    {
        // Pressed against wood: every sweep from here would count as blocked, so step out of it first.
        Pig+=wedge.Normal.GetSafeNormal2D(1.e-4,-FRotator(0,Yaw,0).Vector())*FMath::Max(4.,double(wedge.PenetrationDepth)+2.);
        Pig.Z=GroundZ(Pig);
        // Short steps at high frame rates end up here instead of in the sweep below. Head-on it is the same impact.
        return blind && wedge.Normal.Dot(FRotator(0,Yaw,0).Vector())<-.35;
    }
    if(GetWorld()->SweepTestByChannel(Pig+Up*chest,next+Up*chest,FQuat::Identity,ECC_Visibility,body,query))
    {
        if(blind)return true;
        // Brushed a trunk: slide past it.
        for(double a:{45.,-45.,90.,-90.,135.,-135.})
        {
            V p=Pig+FRotator(0,Yaw+Side*a,0).Vector()*FMath::Min(HogPace,260.)*dt;p.Z=GroundZ(p);
            if(!GetWorld()->SweepTestByChannel(Pig+Up*chest,p+Up*chest,FQuat::Identity,ECC_Visibility,body,query)){Pig=p;Yaw+=Side*a*FMath::Min(1.,dt*6.);HogPace=FMath::Min(HogPace,320.);return false;}
        }
        HogPace=0.;Yaw+=Side*140.*dt;
        return true;
    }
    Pig=next;
    return false;
}

void AGroveGameMode::FightKeiler(AGroveRunner* player,double dt)
{
    const auto& mind=Hog.Mind;
    const V at=player->GetActorLocation();
    const V target=Hog.Last;
    const V aim=target+Hog.Motion*.30-Pig;
    const double gap=V::Dist2D(target,Pig),bearing=aim.Rotation().Yaw,off=FRotator::NormalizeAxis(bearing-Yaw);
    const bool engaged=mind.Mood==EMood::Alarm && V::Dist2D(target,Den)<(Habitat?Habitat->Radius*.94:3650.);
    const bool hurt=Hunts[1].Struck>Counted;
    if(hurt){Counted=Hunts[1].Struck;Provoked=true;if(Dazed)++DazeHits;}
    auto enter=[&](ECharge c,double seconds){Charge=c;Clock=seconds;};
    auto circle=[&](double seconds){++Passes;Orbit=seconds;Side=aim.Cross(FRotator(0,Yaw,0).Vector()).Z>0.?1.:-1.;enter(ECharge::Flank,9.);};
    // Out of reach on a branch: no charge, it paces below and leaves when shot at.
    const bool above=at.Z-player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-Pig.Z>210. && mind.Sees;
    Above=above && engaged?Above+dt:FMath::Max(0.,Above-dt*2.);
    auto clear=[&]{
        const V end=target+Up*20.;
        return !GetWorld()->SweepTestByChannel(Pig+Up*120,V(end.X,end.Y,FMath::Max(end.Z,Pig.Z+90.)),FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(60.f),FCollisionQueryParams(SCENE_QUERY_STAT(BoarLane),false,player));};
    Clock-=dt;Orbit-=dt;LockTime-=dt;
    Hog.Energy=FMath::Min(1.,Hog.Energy+dt*(Charge==ECharge::Rest?.42:engaged?.05:.19));

    switch(Charge)
    {
    case ECharge::Guard:
        if(engaged)
        {
            if(!Provoked && gap>450.){CallWild(1);enter(ECharge::Warn,1.35);Gap0=gap;}
            else circle(.9);
        }
        break;
    case ECharge::Retreat:
        if(Clock<=0. || V::Dist2D(Pig,Refuge)<160.)enter(ECharge::Guard,0);
        break;
    case ECharge::Warn:
        if(Clock>0.)break;
        if(!engaged){enter(ECharge::Guard,0);break;}
        // The first threat is an offer: whoever backs away is left alone.
        if(!Provoked && gap>Gap0+220. && gap>1300.){enter(ECharge::Warn,.8);Gap0=FMath::Min(Gap0,gap-220.);if(gap>2600.){Hog.Mind.Enter(EMood::Check,5.);Hog.Mind.Suspicion=.4;Hog.Alarm=Hog.Told=0.;enter(ECharge::Guard,0);}break;}
        Provoked=true;
        if(above || !clear() || gap>2300.){circle(.8);break;}
        enter(ECharge::Rush,2.1-(Hog.Boost>0.?0.:Hog.Fatigue*3.));Committed=false;
        Hog.Energy-=.30*Profile(1).FatigueRate+Hog.Fatigue*.6;
        break;
    case ECharge::Flank:
        if(!engaged){enter(ECharge::Guard,0);break;}
        if(Above>7. || (above && hurt)){FleeHog();break;}
        if(Hog.Energy<.16){enter(ECharge::Rest,1.9);Winded=true;break;}
        if(!above && Orbit<=0. && gap<440. && FMath::Abs(off)<75.){CallWild(1);enter(ECharge::Hook,.82);break;}
        if(!above && Orbit<=0. && gap>560. && gap<2100. && FMath::Abs(off)<115. && clear()){CallWild(1);enter(ECharge::Warn,gap>1200.?.38:.46);break;}
        if(Orbit<-2.6){Side*=-1.;Orbit=.7;}
        break;
    case ECharge::Rush:
        // It cannot turn on the spot at full speed. Past the hunter the run leads into the next bow.
        if(!Committed && (gap<560. || FMath::Abs(off)>80.)){Committed=true;LockTime=.48;}
        if((Committed && LockTime<=0. && FMath::Abs(off)>100. && gap>330.) || Clock<=0. || V::Dist2D(Pig,Den)>(Habitat?Habitat->Radius:3900.))
        {
            // A trunk within the braking distance comes too late: at full weight it no longer turns away.
            V p=Pig+FRotator(0,Yaw,0).Vector()*FMath::Min(HogPace*.38,480.);p.Z=GroundZ(p);
            const bool late=Committed && HogPace>620. && GetWorld()->SweepTestByChannel(Pig+Up*120,p+Up*120,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(75.f),FCollisionQueryParams(SCENE_QUERY_STAT(BoarBrake),false,player));
            if(!late)
            {
                UE_LOG(LogTemp,Display,TEXT("KEILER vorbei t=%.2f gap=%.0f tempo=%.0f uhr=%.2f fest=%d"),Time,gap,HogPace,Clock,int(Committed));
                circle(1.5+.5*(Passes%3));
            }
        }
        break;
    case ECharge::Hook:
        if(Clock<=0.)circle(1.9);
        break;
    case ECharge::Rest:
        // Two hits wake it from the daze, one clean strike is not the whole fight.
        if(Dazed && DazeHits>=2)Clock=FMath::Min(Clock,.35);
        if(Winded && hurt)Clock=FMath::Min(Clock,.2);
        if(Clock<=0.){Winded=false;DazeHits=0;if(engaged)circle(1.);else enter(ECharge::Guard,0);}
        break;
    }
    if(Charge!=ECharge::Rest)Dazed=false;

    bool blocked=false;
    switch(Charge)
    {
    case ECharge::Guard:IdleHog(player,dt);break;
    case ECharge::Rest:StepHog(player,Yaw,0.,0.,2600.,dt);break;
    case ECharge::Retreat:StepHog(player,(Refuge-Pig).Rotation().Yaw,190.,900.,1100.,dt);break;
    // Turning in while still rolling. Only the very first threat is made standing.
    case ECharge::Warn:StepHog(player,bearing,Provoked?300.:210.,Provoked?210.:0.,900.,dt);break;
    case ECharge::Flank:
    {
        const double ring=above?1150.:840.;
        const double lead=90.-FMath::Clamp((gap-ring)/ring*95.,-55.,78.);
        StepHog(player,(target-Pig).Rotation().Yaw+Side*lead,185.,gap>1700.?980.:above?430.:640.,850.,dt);
        break;
    }
    case ECharge::Rush:
    {
        const double steer=Committed?0.:FMath::GetMappedRangeValueClamped(FVector2D(300.,1500.),FVector2D(170.,62.),HogPace);
        blocked=StepHog(player,bearing,steer,Hog.Top+280.,1750.,dt,true);
        break;
    }
    case ECharge::Hook:
        if(Clock>.48)StepHog(player,bearing,330.,130.,2200.,dt);
        else blocked=StepHog(player,Yaw+Side*30.,120.,Clock>.18?820.:300.,5200.,dt,true);
        break;
    }

    const V dir=FRotator(0,Yaw,0).Vector();
    const bool rush=Charge==ECharge::Rush,strike=Charge==ECharge::Hook && Clock<.48;
    if((rush && HogPace>500.) || strike)
    {
        const auto* capsule=player->GetCapsuleComponent();
        const double half=capsule->GetScaledCapsuleHalfHeight()-capsule->GetScaledCapsuleRadius();
        V a,b;
        FMath::SegmentDistToSegment(Pig+Up*104-dir*86,Pig+Up*104+dir*168,at-Up*half,at+Up*half,a,b);
        if(!blocked && V::Distance(a,b)<80+capsule->GetScaledCapsuleRadius() &&
            !GetWorld()->LineTraceTestByChannel(a,b,ECC_Visibility,FCollisionQueryParams(NAME_None,false,player)))
        {
            player->LaunchCharacter(dir*(rush?680.:520.)+Up*260,true,true);
            Notice=TEXT("Gerammt   ·   seitlich ausweichen");NoticeTime=1.;
            // It runs on and comes round again, the hunter has time to get up.
            circle(2.4);
            return;
        }
    }
    if(rush && blocked)
    {
        const bool crash=HogPace>620.;
        HogPace=0.;DazeHits=0;
        enter(ECharge::Rest,crash?2.6:.5);
        if(crash)
        {
            Dazed=true;CallWild(1);Notice=TEXT("Aufprall   ·   Panzer offen, jetzt in die Flanke");NoticeTime=2.2;
            for(int i=0;i<34;++i)Leaves.Add({Pig+dir*190.+Up*(70.+i*4.)+Dir(i*2.4)*24.,(Dir(i*2.4)-dir*.7)*(130.+9.*(i%11))+Up*(120.+16.*(i%9)),Time,false,i%3==0});
        }
    }
}

// Shot at from above, the boar does not stand there: it breaks away to the place farthest from the hunter.
void AGroveGameMode::FleeHog()
{
    Refuge=Den;double best=-1.;
    for(const auto& p:Habitat->Territory)
    {
        const V q=Habitat->GetActorLocation()+p;
        const double d=V::Dist2D(q,Hog.Last)-.3*V::Dist2D(q,Pig);
        if(d>best){best=d;Refuge=q;}
    }
    Above=0.;Charge=ECharge::Retreat;Clock=6.;
    Notice=TEXT("Er bricht aus   ·   Komm vom Ast herunter");NoticeTime=2.;
}

void AGroveGameMode::IdleHog(AGroveRunner* player,double dt)
{
    const auto& mind=Hog.Mind;
    if(mind.Mood==EMood::Calm)
    {
        Provoked=Provoked && mind.Wary>0.;
        const auto& places=Habitat->Territory;
        if(places.Num()<2 || RootTime>0.){RootTime-=dt;StepHog(player,Yaw,0.,0.,500.,dt);return;}
        const V goal=Habitat->GetActorLocation()+places[Ground%places.Num()];
        if(V::Dist2D(goal,Pig)<90.){Ground=(Ground+1)%places.Num();RootTime=5.5+1.5*(Ground%3);return;}
        if(StepHog(player,(goal-Pig).Rotation().Yaw,62.,195.,260.,dt)){Ground=(Ground+1)%places.Num();RootTime=2.;}
        return;
    }
    const double bearing=(mind.Focus-Pig).Rotation().Yaw,off=FMath::Abs(FRotator::NormalizeAxis(bearing-Yaw)),gap=V::Dist2D(mind.Focus,Pig);
    RootTime=FMath::Max(RootTime,1.5);
    if(mind.Mood==EMood::Listen){StepHog(player,bearing,mind.Age>.7 && off>25.?85.:0.,0.,700.,dt);return;}
    // Go to where the sign came from and sniff there from side to side.
    const bool arrived=gap<230.;
    StepHog(player,arrived?Yaw+40.*sin(mind.Age*1.7):bearing,arrived?45.:110.,arrived || mind.Age<.6?0.:mind.Mood==EMood::Check?330.:240.,420.,dt);
}