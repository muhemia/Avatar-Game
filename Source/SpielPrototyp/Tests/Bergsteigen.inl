// Straight up the mountain away from every route, keys only. -Bergsteigen -Held=2 [-Richtungen=12]. Held up for a while it steps aside like a player would.
// -Gemse: walks up to a herd of Gratbock from the valley side instead and watches where they flee.
static const int hz=FMath::RoundToInt(1./dt);
static int leg=0,since=0,helps=0,freeing=0,done=0,catches=0,total=12;static double bestR=1.e9,bestZ=-1.e9,idle=0,wallTime=0,sum=0;static bool was=false;
if(frame==1)FParse::Value(FCommandLine::Get(),TEXT("Richtungen="),total),FParse::Value(FCommandLine::Get(),TEXT("Ab="),leg);
if(FParse::Param(FCommandLine::Get(),TEXT("Gemse")))
{
    static TWeakObjectPtr<AGratbock> goat;static double low=0;
    if(frame==60)
    {
        double best=1.e9;
        for(const auto& t:Herd)if(auto* g=Cast<AGratbock>(t.Get())){const double d=FMath::Abs(g->GetActorLocation().Z-60.);if(d<best){best=d;goat=g;}}
        if(goat.IsValid()){const V p=goat->GetActorLocation(),out=p.GetSafeNormal2D();V place=p+out*2300.;place.Z=GroundZ(place)+130.;low=p.Z;runner->SetActorLocation(place,false,nullptr,ETeleportType::TeleportPhysics);}
    }
    if(frame>70 && goat.IsValid())
    {
        pc->SetControlRotation(FRotator(-6,(goat->GetActorLocation()-pos).Rotation().Yaw,0));
        key(EKeys::W,true);key(EKeys::LeftShift,true);
        // Pictures from beside the leaping animal.
        static TWeakObjectPtr<ACameraActor> beside;static int photo=0,nextPhoto=0;
        if(!FParse::Param(FCommandLine::Get(),TEXT("NullRHI")))
        {
            if(!beside.IsValid()){beside=GetWorld()->SpawnActor<ACameraActor>();beside->GetCameraComponent()->bConstrainAspectRatio=false;beside->GetCameraComponent()->SetFieldOfView(60.f);pc->SetViewTarget(beside.Get());}
            const V aim=goat->GetActorLocation()+Up*80.,side=FRotator(0,goat->Yaw+(photo%2?115.:-65.),0).Vector();
            const V from=aim+side*520.+Up*170.;beside->SetActorLocationAndRotation(from,(aim-from).Rotation());
            if(goat->Spruenge>1 && frame>nextPhoto && photo<8){shot(3100+photo++);nextPhoto=frame+hz*37/60;}
        }
        if(frame%hz==0)UE_LOG(LogTemp,Display,TEXT("GEMSE t=%.0f z=%.0f r=%.0f jaeger z=%.0f abstand=%.0f spruenge=%d stimmung=%d"),Time,goat->GetActorLocation().Z,goat->GetActorLocation().Size2D(),pos.Z,V::Dist(pos,goat->GetActorLocation()),goat->Spruenge,int(goat->Mind.Mood));
    }
    if(frame>hz*28)
    {
        int n=0,up=0,leaps=0;double top=-1.e9;
        for(const auto& t:Herd)if(auto* g=Cast<AGratbock>(t.Get())){++n;leaps+=g->Spruenge;top=FMath::Max(top,g->Hoechster);if(g->Hoechster>1100.)++up;}
        const bool ok=goat.IsValid() && goat->Hoechster>low+900. && goat->Spruenge>5;
        UE_LOG(LogTemp,Display,TEXT("GEMSE RESULT hz=%d tiere=%d ueber11m=%d spruenge=%d hoechstes=%.0f verfolgt=%.0f/%d %s"),hz,n,up,leaps,top,goat.IsValid()?goat->Hoechster:0.,goat.IsValid()?goat->Spruenge:0,ok?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
    return;
}
if(frame>60)
{
    const double angle=360.*leg/total+7.;const V out=FRotator(0,angle,0).Vector();
    if(!since)
    {
        V place=out*10700.;place.Z=GroundZ(place.X,place.Y)+130.;auto* legs=runner->GetCharacterMovement();
        legs->SetMovementMode(MOVE_Falling);legs->Velocity=V::ZeroVector;runner->SetActorLocation(place,false,nullptr,ETeleportType::TeleportPhysics);
        bestR=1.e9;bestZ=-1.e9;idle=wallTime=0;helps=freeing=catches=0;was=false;
        key(EKeys::W,true);key(EKeys::LeftShift,true);
    }
    if(++since<8)return;
    const V in=(-pos).GetSafeNormal2D();const double r=pos.Size2D();
    pc->SetControlRotation(FRotator(8,in.Rotation().Yaw+(freeing>0 && !move->OnWall()?(helps%4==3?180.:helps%2?70.:-70.):0.),0));
    key(helps%2?EKeys::D:EKeys::A,freeing>1 && move->OnWall());
    // After stepping aside only the height from here on counts, otherwise it would step aside for ever.
    if(freeing>0 && !--freeing){bestR=r;bestZ=pos.Z;idle=0;}
    // Longest time on one spot, whatever the keys: nobody may get trapped.
    static V anchor=V::ZeroVector;static double still=0,trapped=0;
    if(since<12){anchor=pos;still=trapped=0;}
    if(V::Dist(pos,anchor)>90.){anchor=pos;still=0;}else still+=dt;
    trapped=FMath::Max(trapped,still);
    if(r<bestR-40. || pos.Z>bestZ+40.){bestR=FMath::Min(r,bestR);bestZ=FMath::Max(pos.Z,bestZ);idle=0;}else idle+=dt;
    static int photo=0;if(move->OnWall() && !leg && wallTime>.7+.9*photo && photo<8)shot(3000+photo++);
    if(move->OnWall()){wallTime+=dt;if(!was)++catches;}was=move->OnWall();
    if(idle>1.6 && !freeing){++helps;freeing=FMath::RoundToInt(hz*FMath::Min(2.4,.7+.25*helps));idle=0;
        UE_LOG(LogTemp,Display,TEXT("STEIGEN %.0f fest bei %.0f %.0f %.0f mode=%d.%d wand=%d kante=%d v=%.0f lean=%.0f"),angle,pos.X,pos.Y,pos.Z,int(move->MovementMode),int(move->CustomMovementMode),int(move->OnWall()),int(move->GripWall.Edge),move->Velocity.Size(),move->GripWall.Lean);}
    const bool top=r<1500. && pos.Z>4000.;
    if(top || since>hz*75)
    {
        done+=top;sum+=since*dt;
        UE_LOG(LogTemp,Display,TEXT("STEIGEN %.0f %s t=%.1f kletternd=%.1f griffe=%d hilfen=%d starr=%.1f z=%.0f r=%.0f"),angle,top?TEXT("oben"):TEXT("NICHT"),since*dt,wallTime,catches,helps,trapped,pos.Z,r);
        since=0;if(++leg>=total){UE_LOG(LogTemp,Display,TEXT("STEIGEN RESULT hz=%d held=%d oben=%d/%d mittel=%.1f s %s"),hz,Hero,done,total,sum/total,done==total?TEXT("PASS"):TEXT("FAIL"));FPlatformMisc::RequestExit(false);}
    }
}
