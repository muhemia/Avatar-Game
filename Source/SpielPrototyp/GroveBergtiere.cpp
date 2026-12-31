// The free animals of the mountains. AGroveTier decides what they do, this file only shows it.
#include "GroveBergtiere.h"
#include "GroveGameMode.h"
#include "GroveHabitat.h"
#include "GroveKlang.h"
#include "GrovePose.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "UObject/ConstructorHelpers.h"

using namespace GroveArt;
using VelisPose::Ease; using VelisPose::Pitch; using VelisPose::Middle;

namespace
{
// Tools/Berge/Tierimport.py rebuilds these assets and must not find them held by a class.
USkeletalMesh* Balg(const TCHAR* path)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("TiereImport")))return nullptr;
    ConstructorHelpers::FObjectFinder<USkeletalMesh> found(path);
    return found.Object;
}
}

AVierbeiner::AVierbeiner()
{
    Koerper=CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Koerper"));
    Koerper->SetupAttachment(GetRootComponent());
    Koerper->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Koerper->BoundsScale=1.6f;
}

void AVierbeiner::BeginPlay()
{
    Super::BeginPlay();
    if(!Haut)return;
    Koerper->SetSkinnedAssetAndUpdate(Haut);
    const auto& ref=Haut->GetRefSkeleton();
    for(int i=0;i<ref.GetNum();++i)
    {
        const int p=ref.GetParentIndex(i);
        Eltern.Add(p);Bind.Add(p<0?ref.GetRefBonePose()[i]:ref.GetRefBonePose()[i]*Bind[p]);Knochen.Add(ref.GetBoneName(i),i);
    }
    YawLast=Yaw;Phase=Dice.FRandRange(0.f,6.f);
}

double AVierbeiner::Nahe() const
{
    const auto* pc=GetWorld()->GetFirstPlayerController();
    return pc && pc->GetPawn()?V::Dist(pc->GetPawn()->GetActorLocation(),GetActorLocation()):1.e9;
}

void AVierbeiner::Pose(double dt)
{
    auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>();
    if(!game || !Bind.Num() || !Koerper->IsVisible())return;
    auto damp=[dt](double& value,double target,double rate){value+=(target-value)*(1.-FMath::Exp(-rate*dt));};
    const bool dead=Health<=0.;
    const double lie=dead?Ease(Fallen/.8):0.,live=1.-lie,t=GetWorld()->GetTimeSeconds()+Dice.GetInitialSeed()%97;
    damp(Lauf,Ease((Pace-Walk*1.5)/FMath::Max(1.,Run*.62-Walk*1.5)),7.);
    const double stride=FMath::Lerp(SchrittGehen,SchrittRennen,Lauf)*Groesse;
    Phase+=(Gait-GaitLast)/stride;GaitLast=Gait;
    const double moving=FMath::Clamp(Pace/(Walk*.6),0.,1.)*live;
    damp(Kopf,HeadTurn*live,9.);
    damp(Wach,Mind.Attentive() && !dead?1.:0.,6.);
    damp(Hoch,Aufrichten>0. && Pace<8. && Mind.Attentive() && !dead?1.:0.,8.);
    damp(Drehung,dt>0.?FMath::Clamp(FRotator::NormalizeAxis(Yaw-YawLast)/dt,-240.,240.):0.,6.);YawLast=Yaw;
    // Far away the legs still move, but nobody sees whether a hoof stands two centimetres too high.
    const double far=Nahe();
    const bool exact=far<4500.;
    const V at=GetActorLocation();
    const FQuat heading=FRotator(0,Yaw,0).Quaternion();
    auto floor=[&](double x,double y){const V p=at+heading.RotateVector(V(x,y,0)*Groesse);return (game->GroundZ(p)-at.Z)/Groesse;};
    auto find=[&](const TCHAR* name){const int* i=Knochen.Find(name);return i?*i:-1;};
    auto bind=[&](int i){return Bind[i].GetLocation();};
    TArray<V,TInlineAllocator<48>> pos;TArray<FQuat,TInlineAllocator<48>> rot;TArray<bool,TInlineAllocator<48>> set;
    pos.SetNumZeroed(Bind.Num());rot.Init(FQuat::Identity,Bind.Num());set.Init(false,Bind.Num());
    auto put=[&](int i,V p,FQuat q){pos[i]=p;rot[i]=q;set[i]=true;};
    auto child=[&](int i,int parent,FQuat q){put(i,pos[parent]+rot[parent].RotateVector(bind(i)-bind(parent)),q);};
    const int hips=find(TEXT("hips")),spine=find(TEXT("spine")),chest=find(TEXT("chest")),n1=find(TEXT("neck_1")),n2=find(TEXT("neck_2")),head=find(TEXT("head")),jaw=find(TEXT("jaw"));
    const V mid=bind(spine);
    const double front=bind(chest).X,back=bind(hips).X,length=front-back,height=mid.Z;
    if(Flug<=0. && (exact || Pace<1.))
    {
        const double f=floor(front,0),b=floor(back,0);
        damp(Neigung,FMath::Clamp(FMath::RadiansToDegrees(atan2(f-b,length)),Kraxeln?-58.:-34.,Kraxeln?58.:34.)*live,9.);
        damp(Rolle,FMath::Clamp(FMath::RadiansToDegrees(atan2(floor(0,-14.)-floor(0,14.),28.))*.35,-9.,9.)*live,7.);
    }

    if(Flug>0.)Neigung+=(Bahn-Neigung)*(1.-FMath::Exp(-14.*dt));

    // Trunk: walks with a small nod, gathers and stretches in the gallop, falls on its side.
    const double beat=Phase*UE_TWO_PI,bound=Lauf*moving,breath=dead?0.:sin(t*2.4)*.7;
    const double rise=(.35*(1.-Lauf)*FMath::Abs(sin(beat*2.))*moving+bound*sin(beat+.4))*Federn*.5-1.5*Feeding*live;
    const FQuat trunk=FQuat::Slerp(FRotator(Neigung+7.*bound*cos(beat)-3.*Feeding+Aufrichten*Hoch,0,Rolle+1.3*sin(beat)*moving*(1.-Lauf)-Drehung*.035*bound).Quaternion(),FRotator(0,0,82.).Quaternion(),lie);
    // Sitting up turns round the hind feet, everything else round the middle.
    const V pivot(back,0,height*.45);
    V centre=mid+Up*(rise+height*.02*breath*.2);
    if(Hoch>.001)centre=FMath::Lerp(centre,pivot+FRotator(Aufrichten*Hoch,0,0).RotateVector(mid-pivot),Hoch);
    centre.Z+=live*.5*(floor(0,0));
    centre.Z-=height*.24*Ducken*live;
    centre.Z=FMath::Lerp(centre.Z,height*.30,lie);
    auto rigid=[&](V p){return centre+trunk.RotateVector(p-mid);};
    const double flex=13.*bound*sin(beat+.5);
    put(spine,rigid(bind(spine)),trunk);
    put(chest,rigid(bind(chest)),trunk*Pitch(.5*flex+breath));
    put(hips,rigid(bind(hips)),trunk*Pitch(-flex));

    // Neck and head. Down to the grass while feeding, high and turned towards the sign when alert.
    const double down=Feeding*live*(1.-Hoch),chew=down*sin(t*7.)*FMath::Max(0.,sin(t*.7));
    const double lift=9.*Wach*(1.-Lauf)-10.*bound-Aufrichten*Hoch*.55-Neigung*.5-20.*Ducken;
    const FQuat aim=FRotator(0,Kopf*.5,0).Quaternion();
    if(n1>=0)child(n1,chest,rot[chest]*aim*Pitch(lift*.6-Beugen*down+3.*bound*sin(beat+1.)));
    if(n2>=0)child(n2,n1,rot[n1]*aim*Pitch(lift*.5-Beugen*.42*down));
    const int top=n2>=0?n2:n1;
    if(head>=0)
    {
        child(head,top,rot[top]);
        const FQuat gaze=FRotator(2.*breath+3.*chew-(n2>=0?46.:20.)*down+6.*Wach-4.*bound,Yaw+Kopf*live,0).Quaternion();
        rot[head]=FQuat::Slerp(FQuat::Slerp(rot[top],heading.Inverse()*gaze,.8),rot[top]*Pitch(-14.),lie);
        if(jaw>=0)child(jaw,head,rot[head]*Pitch(-5.*FMath::Abs(chew)-7.*bound*.5-6.*lie));
        for(int s=0;s<2;++s)
        {
            const int ear=find(s?TEXT("ear_r"):TEXT("ear_l"));if(ear<0)continue;
            const double side=s?1.:-1.,flick=FMath::Pow(FMath::Max(0.,sin(t*(1.2+.25*s)+s*2.)),15.)*24.*live;
            child(ear,head,rot[head]*FRotator(6.*Wach-26.*bound,side*(-16.*Wach*(1.-Lauf)+22.*bound+flick),0).Quaternion());
        }
    }

    // Legs. Walk in four beats, gallop with both hind legs close together. The foot stands still while it carries.
    static const double walk[4]={.25,.75,0.,.5},gallop[4]={.52,.62,0.,.09};  // fore left, fore right, hind left, hind right
    const double duty=FMath::Lerp(.64,.34,Lauf),reach=stride/Groesse*duty*.5;
    static const TCHAR* fore[2][5]={{TEXT("scapula_l"),TEXT("fore_l"),TEXT("knee_l"),TEXT("cannon_l"),TEXT("hoof_l")},{TEXT("scapula_r"),TEXT("fore_r"),TEXT("knee_r"),TEXT("cannon_r"),TEXT("hoof_r")}};
    static const TCHAR* hind[2][5]={{TEXT("femur_l"),TEXT("tibia_l"),TEXT("hock_l"),TEXT("pastern_l"),TEXT("toe_l")},{TEXT("femur_r"),TEXT("tibia_r"),TEXT("hock_r"),TEXT("pastern_r"),TEXT("toe_r")}};
    for(int leg=0;leg<4;++leg)
    {
        const bool f=leg<2;const int s=leg&1;const double side=s?1.:-1.;
        double u=FMath::Frac(Phase+FMath::Lerp(walk[leg],gallop[leg],Lauf));
        const bool carry=u<duty;
        const double swing=carry?0.:(u-duty)/(1.-duty);
        const double step=(carry?FMath::Lerp(1.,-1.,u/duty):FMath::Lerp(-1.,1.,Ease(swing)))*reach*moving;
        const double raised=(carry?0.:sin(swing*UE_PI))*moving,early=carry?0.:1.-Ease(swing);
        const auto* names=f?fore[s]:hind[s];
        const int a=f?find(names[0]):-1,upper=find(f?names[1]:names[0]),middle=find(f?names[2]:names[1]),lower=find(f?names[3]:names[2]);
        const int fetlock=f?-1:find(names[3]),toe=find(names[4]);
        if(upper<0 || middle<0 || lower<0)continue;
        const int last=toe>=0?toe:lower;
        V sole=bind(last);
        sole.X+=step;sole.Z+=raised*Heben*(1.+.7*Lauf);
        if(exact)sole.Z+=FMath::Clamp(floor(sole.X,sole.Y),Kraxeln?-85.:-26.,Kraxeln?85.:30.)*(carry?1.:.8);
        // In the air the forelegs reach for the next hold and the hind legs trail.
        if(Flug>0. && !dead)sole=FMath::Lerp(sole,rigid(bind(last)+V(f?length*.22:-length*.24,0,height*(f?.26:.12))),Flug);
        if(f && Hoch>.001)sole=FMath::Lerp(sole,rigid(bind(last)+V(length*.10,-side*1.,height*.30)),Hoch);  // forepaws in front of the belly
        sole=FMath::Lerp(sole,rigid(bind(last)+V(f?length*.12:-length*.10,0,height*.10)),lie);
        const FQuat foot=FQuat::Slerp(Pitch(-72.*raised*early-16.*raised+Neigung*(1.-raised)),trunk*Pitch(-28.),FMath::Max(lie,f?Hoch*.8:0.));
        V hip;
        if(a>=0){child(a,chest,rot[chest]*Pitch(14.*step/FMath::Max(reach,1.)*moving));hip=pos[a]+rot[a].RotateVector(bind(upper)-bind(a));}
        else {const int root=f?chest:hips;hip=pos[root]+rot[root].RotateVector(bind(upper)-bind(root));}
        const V pole=f?V(1,0,.1):V(1,side*.15,.1);
        const V bent=FMath::Lerp(pole,trunk.RotateVector(pole),FMath::Max(lie,Hoch));
        const V bone=(bind(lower)-bind(upper));
        // Knees bend the way they stand in the rest pose.
        const double way=(bind(middle)-(bind(upper)+bind(lower))*.5).X>=0.?1.:-1.;
        V end=sole;
        if(f && toe>=0)end=sole-foot.RotateVector(bind(toe)-bind(lower));
        FQuat shin=FQuat::Identity;
        if(!f && fetlock>=0)
        {
            end=sole-foot.RotateVector(bind(toe)-bind(fetlock));
            shin=FQuat::Slerp(Pitch(-26.*step/FMath::Max(reach,1.)*moving-30.*raised*early),trunk*Pitch(-20.),FMath::Max(lie,Hoch*.3));
            end-=shin.RotateVector(bind(fetlock)-bind(lower));
        }
        const V asked=end;
        const double la=(bind(middle)-bind(upper)).Size(),lb=(bind(lower)-bind(middle)).Size();
        const V knee=Middle(hip,end,bent*way,la,lb),miss=end-asked;
        put(upper,hip,FQuat::Slerp(rot[f?chest:hips],FQuat::FindBetweenVectors(bind(middle)-bind(upper),knee-hip),f?.95:.8));
        put(middle,knee,FQuat::FindBetweenVectors(bind(lower)-bind(middle),end-knee));
        if(!f && fetlock>=0)
        {
            const V ankle=sole-foot.RotateVector(bind(toe)-bind(fetlock))+miss;
            put(lower,end,shin);put(fetlock,ankle,FQuat::Slerp(shin,foot,.6));put(toe,sole+miss,foot);
        }
        else if(toe>=0){put(lower,end,FQuat::Slerp(rot[middle],foot,.6));put(toe,sole+miss,foot);}
        else put(lower,end,foot);
    }

    // Tail and long hair swing behind the movement.
    Welle+=dt*(1.6+6.*Lauf);
    for(int k=1,parent=hips;k<=5;++k)
    {
        const int i=find(*FString::Printf(TEXT("tail_%d"),k));if(i<0)break;
        child(i,parent,rot[parent]*FRotator((k==1?-8.*Lauf+8.*Wach:1.5*Lauf)+(1.2+2.4*Lauf)*sin(Welle*1.3-k*.8)*live-3.*lie,(3.2+2.*Lauf)*sin(Welle*.7-k*.75)*live-Drehung*.05*Lauf,0).Quaternion());
        if(lie>0.)pos[i].Z=FMath::Lerp(pos[i].Z,FMath::Max(3.,FMath::Min(pos[i].Z,8.)),lie);
        parent=i;
    }
    for(int i=0;i<Bind.Num();++i)if(!set[i] && Eltern[i]>=0 && set[Eltern[i]])
    {
        const bool hair=Haut->GetRefSkeleton().GetBoneName(i).ToString().StartsWith(TEXT("veil"));
        child(i,Eltern[i],hair?rot[Eltern[i]]*Pitch((1.5+3.*Lauf)*sin(Welle-i*.6)*live):rot[Eltern[i]]);
    }

    Koerper->SetRelativeScale3D(V(Groesse));
    auto& out=Koerper->BoneSpaceTransforms;
    if(out.Num()!=Bind.Num())return;
    TArray<FTransform,TInlineAllocator<48>> world;
    const int root=find(TEXT("root"));
    for(int i=0;i<Bind.Num();++i)
    {
        world.Add(!set[i] || i==root?Bind[i]:FTransform((rot[i]*Bind[i].GetRotation()).GetNormalized(),pos[i],Bind[i].GetScale3D()));
        out[i]=Eltern[i]<0?world[i]:world[i].GetRelativeTransform(world[Eltern[i]]);
    }
    Koerper->MarkRefreshTransformDirty();
    Koerper->RefreshBoneTransforms();
}

AGratbock::AGratbock()
{
    static USkeletalMesh* skin=Balg(TEXT("/Game/Characters/Gratbock/SK_Gratbock.SK_Gratbock"));Haut=skin;
    Herd=TEXT("Gratbock");HerdRange=4200;Walk=125;Run=1500;Turn=210;Roam=1500;Leash=9500;Climb=1.6;Eye=165;Girth=42;Damage=.5;
    HitCentre=V(0,0,112);HitExtent=V(72,24,46);
    Senses.Sight=3600;Senses.Hearing=1.;Senses.Smell=2000;Senses.Safe=4200;
    SchrittGehen=100;SchrittRennen=330;Heben=17;Federn=13;Beugen=64;
}

bool AGratbock::Halt(AGroveGameMode& game,double want,double reach,bool hurry)
{
    const V here=GetActorLocation();
    const FCollisionQueryParams query(SCENE_QUERY_STAT(Gratsprung),false,this);
    const auto body=FCollisionShape::MakeSphere(float(Girth*.7));
    double best=-1.e9;
    for(double turn:{0.,24.,-24.,50.,-50.,80.,-80.})for(double far:{1.,.62})
    {
        const V dir=FRotator(0,want+turn,0).Vector();
        V to=here+dir*reach*far;to.Z=game.GroundZ(to.X,to.Y,here.Z+420.);
        const double rise=to.Z-here.Z;
        if(rise>390. || rise< -520.)continue;
        // Its hooves need a hold, not a level place.
        const double e=38.,gx=(game.GroundZ(to.X+e,to.Y,to.Z)-game.GroundZ(to.X-e,to.Y,to.Z))/(2.*e),gy=(game.GroundZ(to.X,to.Y+e,to.Z)-game.GroundZ(to.X,to.Y-e,to.Z))/(2.*e),steep=FMath::Sqrt(gx*gx+gy*gy);
        if(steep>2.3)continue;
        const double arc=60.+.16*reach*far+.10*FMath::Abs(rise);
        const V lift=Up*(Girth+42.),top=(here+to)*.5+lift+Up*arc;
        if(GetWorld()->SweepTestByChannel(here+lift,top,FQuat::Identity,ECC_Visibility,body,query) || GetWorld()->SweepTestByChannel(top,to+lift,FQuat::Identity,ECC_Visibility,body,query))continue;
        const double score=reach*far*FMath::Cos(FMath::DegreesToRadians(turn))-70.*steep+Dice.FRandRange(0.f,40.f);
        if(score>best){best=score;Nach=to;Bogen=arc;}
    }
    if(best< -1.e8)return false;
    Von=here;Sprung=0.;++Spruenge;
    Dauer=FMath::Clamp(V::Dist(Von,Nach)/(hurry?1180.:640.),.24,.62);
    return true;
}

bool AGratbock::Step(AGroveGameMode& game,double want,double rate,double speed,double dt)
{
    Hoechster=FMath::Max(Hoechster,GetActorLocation().Z);
    if(Sprung>=0.)
    {
        const V before=GetActorLocation();
        Sprung=FMath::Min(1.,Sprung+dt/Dauer);
        const V at=FMath::Lerp(Von,Nach,Sprung)+Up*(4.*Bogen*Sprung*(1.-Sprung));
        const V way=Nach-Von;
        Yaw=FRotator::NormalizeAxis(FMath::FixedTurn(Yaw,way.Rotation().Yaw,dt*620.));
        Flug=FMath::Min(1.,FMath::Min(Sprung,1.-Sprung)*5.);
        Bahn=FMath::Clamp(FMath::RadiansToDegrees(atan2(way.Z+4.*Bogen*(1.-2.*Sprung),way.Size2D())),-50.,62.);
        Pace=way.Size2D()/Dauer;Gait+=V::Dist2D(before,at);
        SetActorLocation(at);
        if(Sprung>=1.){Sprung=-1.;Flug=0.;Pace=FMath::Min(Pace,speed>Walk*3.?420.:40.);}
        return true;
    }
    Rast-=dt;
    const V here=GetActorLocation(),ahead=FRotator(0,want,0).Vector();
    double grade=0.;
    for(double d:{90.,210.})grade=FMath::Max(grade,FMath::Abs(game.GroundZ(here.X+ahead.X*d,here.Y+ahead.Y*d,here.Z+2.6*d)-here.Z)/d);
    Kraxeln=grade>.55;
    if(speed<=1. || !Kraxeln)
    {
        if(speed<=1.)Kraxeln=true;  // stands on the slope as it is
        return AVierbeiner::Step(game,want,rate,speed,dt);
    }
    const bool hurry=speed>Walk*3.;
    if(Rast>0.)
    {
        // Gathers for a moment, looks for the next hold.
        Yaw=FRotator::NormalizeAxis(FMath::FixedTurn(Yaw,want,dt*(hurry?520.:160.)));
        Pace=FMath::FInterpConstantTo(Pace,0.,dt,3200.);
        return true;
    }
    Rast=hurry?Dice.FRandRange(.05f,.14f):Dice.FRandRange(.5f,1.7f);
    if(Halt(game,want,hurry?Dice.FRandRange(290.f,400.f):Dice.FRandRange(170.f,260.f),hurry))return true;
    return AVierbeiner::Step(game,want,rate,FMath::Min(speed,hurry?500.:Walk),dt);
}

// A mountain in the middle of the level is refuge: up into the rock, round it if the hunter stands above.
V AGratbock::Fluchtweg(AGroveGameMode& game,const V& way)
{
    if(!game.Habitat || game.Habitat->FlightRing<=0.)return way;
    const V here=GetActorLocation(),centre=game.Habitat->GetActorLocation()-here;
    const double far=centre.Size2D();
    if(far<2300. || far>game.Habitat->FlightRing*1.15)return way;
    const V in=centre.GetSafeNormal2D(),away=way.GetSafeNormal2D();
    V round=in.Cross(Up);if(round.Dot(away)<0.)round*=-1.;
    const double blocked=FMath::Clamp(-in.Dot(away)*1.3,0.,1.);  // hunter between the animal and the summit
    return (away*.45+in*1.25*(1.-blocked)+round*(.15+1.1*blocked)).GetSafeNormal2D(1.e-4,way);
}

V AGratbock::Weide(AGroveGameMode& game)
{
    V to=AVierbeiner::Weide(game);
    // Now and then a few leaps up the slope even without a reason.
    if(game.Habitat && game.Habitat->FlightRing>0. && Dice.FRand()<.45f)to=GetActorLocation()+(game.Habitat->GetActorLocation()-GetActorLocation()).GetSafeNormal2D().RotateAngleAxis(Dice.FRandRange(-55.f,55.f),Up)*Dice.FRandRange(500.f,1200.f);
    if(V::Dist2D(to,Home)>Roam*1.6)to=Home;
    return to;
}

ASchneeluchs::ASchneeluchs()
{
    static USkeletalMesh* skin=Balg(TEXT("/Game/Characters/Schneeluchs/SK_Schneeluchs.SK_Schneeluchs"));Haut=skin;
    Herd=TEXT("Schneeluchs");Walk=105;Run=1650;Turn=260;Roam=2600;Leash=8000;Climb=1.8;Eye=80;Girth=34;Damage=.8;
    HitCentre=V(0,0,58);HitExtent=V(58,18,26);
    Senses.Sight=4200;Senses.Hearing=1.45;Senses.Smell=1500;Senses.Nerve=1.4;Senses.Safe=5200;Senses.LookBack=7;
    SchrittGehen=78;SchrittRennen=300;Heben=10;Federn=11;Beugen=30;
}

APfeifmurmel::APfeifmurmel()
{
    static USkeletalMesh* skin=Balg(TEXT("/Game/Characters/Pfeifmurmel/SK_Pfeifmurmel.SK_Pfeifmurmel"));Haut=skin;
    Herd=TEXT("Pfeifmurmel");HerdRange=2200;Walk=70;Run=520;Turn=420;Roam=420;Leash=900;Climb=1.4;Eye=45;Girth=16;Damage=2;
    HitCentre=V(0,0,16);HitExtent=V(26,12,16);
    Senses.Sight=3000;Senses.Hearing=1.1;Senses.Smell=700;Senses.Safe=2600;Senses.Patience=9;
    Groesse=1.35;SchrittGehen=20;SchrittRennen=52;Heben=2.6;Federn=4;Beugen=18;Aufrichten=66;
}

void APfeifmurmel::Pose(double dt)
{
    const bool alarm=Mind.Mood==EMood::Alarm && Health>0.;
    if(alarm && Vorher!=EMood::Alarm)
        if(auto* game=GetWorld()->GetAuthGameMode<AGroveGameMode>())
        {
            // One whistle and the whole slope knows.
            if(game->Klang && Nahe()<9000.)game->Klang->PlayAt(TEXT("Murmel_Pfiff"),GetActorLocation()+Up*40.,.9,Dice.FRandRange(.94f,1.08f),UGroveKlang::Forest,9000);
            for(const auto& other:game->Herd)if(other.IsValid() && other.Get()!=this && V::Dist(other->GetActorLocation(),GetActorLocation())<3800.)other->Warned(Mind.Focus);
        }
    Vorher=Mind.Mood;
    // It runs for a moment, then it is gone. It comes up again once the alarm is over.
    Bau=FMath::Clamp(Bau+dt*(alarm && Mind.Age>1.1?2.2:Mind.Mood==EMood::Alarm?0.:-.5),0.,1.);
    if(Health<=0.)Bau=0.;
    Super::Pose(dt);
    Koerper->SetRelativeLocation(V(0,0,-46.*Ease(Bau)));
    SetActorHiddenInGame(Bau>=1.);
}
