// Isolate each entrance in the same authored map, then use normal inputs.
if(!Habitat){UE_LOG(LogTemp,Error,TEXT("Missing habitat"));FPlatformMisc::RequestExit(false);return;}
static const int hz=FMath::RoundToInt(1./dt);
const V base=Habitat->GetActorLocation(),p=pos-base;
const int stage=(frame-1)/(4*hz), tick=(frame-1)%(4*hz);
static bool tapped=false,kicked=false;
if(tapped){key(EKeys::SpaceBar,false);key(EKeys::Q,false);tapped=false;}
auto tap=[&](FKey button){key(button,true);tapped=true;};
if(tick==0)
{
    key(EKeys::W,false);key(EKeys::LeftShift,false);key(EKeys::E,false);
    key(EKeys::R,true);
}
if(tick==1)key(EKeys::R,false);
if(tick==4)
{
    if(stage==0 && V::Dist2D(pos,SpawnPoint)<5 && Anchors.Num()==2)flags|=1;
    if(stage==0)key(EKeys::B,true);
    if(stage>=1 && stage<=5)
    {
        if(stage==5)
        {
            for(TActorIterator<AGroveMount> it(GetWorld());it;++it)
                if(FMath::Abs(it->GetActorLocation().X-base.X-1400)<1)
                {
                    it->SetActorLocation(base+V(1400,-4700,970));
                    it->Anchor->RefreshAnchor();
                }
        }
        const double lane=stage==5?-4700.:stage==1?900.:stage==2?-2535.:-3700.;
        runner->SetActorLocation(base+V(stage==4?1740:0,lane,112));
        pc->SetControlRotation(FRotator(-10,0,0));
    }
}
if(tick==6)key(EKeys::B,false);
if(stage==0)
{
    if(tick>8 && runner->Proxy && runner->Proxy->IsVisible())flags|=2;
    if(tick==hz/2)shot(1601);
    if(tick==hz)key(EKeys::LeftMouseButton,true);
    if(tick>=hz/2 && tick<3*hz)
    {
        V eye;FRotator look;pc->GetPlayerViewPoint(eye,look);
        pc->SetControlRotation((ChestPosition()-eye).Rotation());
        if(V::Distance(eye,pos)>140 && V::Distance(eye,pos)<650)flags|=4;
    }
    if(tick==hz*5/2)key(EKeys::LeftMouseButton,false);
    if(Hits && Deer.Bleed>0)flags|=8;
    if(Hits && V::Dist2D(Prey,Escape[0])>500 && Prints.ContainsByPredicate([](const Track& t){return t.Red;}))flags|=16;
}
if(stage==1 && tick==7)key(EKeys::B,true);
if(stage==1 && tick==9)key(EKeys::B,false);
if(stage>=1 && stage<=5 && tick==10){key(EKeys::W,true);key(EKeys::LeftShift,stage!=1);}
if(stage==1)
{
    if(p.X>=470 && lastX<470)tap(EKeys::Q);
    if(move->OnWall() && !(flags&32)){flags|=32;shot(1602);}
    if(p.Z>460 && move->IsMovingOnGround() && p.X>600)flags|=64;
}
if(stage==2)
{
    if(p.X>=700 && lastX<700)tap(EKeys::SpaceBar);
    if(move->WallRunning)flags|=128;
    if(move->WallRunning && move->WallAge>.19 && !kicked){tap(EKeys::SpaceBar);kicked=true;}
    if(kicked && move->Velocity.Y>200 && move->Velocity.Z>300)flags|=256;
}
if(stage>=3 && stage<=5)
{
    if(tick==12)key(EKeys::E,true);
    if(move->Swinging())
    {
        if(!(flags&512))shot(1603);
        if(stage==5)
        {
            if(V::Distance(Anchors[move->ActiveVine()].Top,base+V(1400,-4700,970))<1)flags|=4096;
        }
        else if(FMath::Abs(Anchors[move->ActiveVine()].Top.X-base.X-(stage==3?1400.:3000.))<1)
            flags|=stage==3?512:1024;
        if(move->Angle()>.4){key(EKeys::E,false);tap(EKeys::SpaceBar);}
    }
}
if(stage==6 && tick==10)
{
    if(V::Dist2D(pos,SpawnPoint)<5 && !Shots && !Hits && !move->Swinging() && !move->OnWall())flags|=2048;
    UE_LOG(LogTemp,Display,TEXT("LAB RESULT flags=%d hz=%d anchors=%d"),flags,hz,Anchors.Num());
    FPlatformMisc::RequestExit(false);
}
if(tick%(hz/3)==0)UE_LOG(LogTemp,Display,TEXT("LAB %d tick%d %.0f %.0f %.0f flags%d"),stage,tick,p.X,p.Y,p.Z,flags);
lastX=p.X;
