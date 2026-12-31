// Space on the wall, for all three hunters. -Klettersprung -Held=0..2 on the Leuchtwald, at the high stump. Keys only after being put in front of the bark.
static const int hz=FMath::RoundToInt(1./dt);
static int step=0,since=0,good=0,total=0,leaps=0;static double z0=0,gap0=0;static bool on=false;
const int held=frame-since;
auto next=[&]{++step;since=frame;on=false;leaps=0;for(const FKey& k:{EKeys::S,EKeys::C,EKeys::SpaceBar,EKeys::Q})key(k,false);};
auto judge=[&](const TCHAR* name,bool ok,const FString& more){++total;good+=ok;UE_LOG(LogTemp,Display,TEXT("KSPRUNG %s %s %s"),ok?TEXT("OK"):TEXT("FALSCH"),name,*more);next();};
auto tap=[&](FKey k,int when){if(held==when)key(k,true);if(held==when+2)key(k,false);};
const V tower(4640,-600,0);
const double gap=V::Dist2D(pos,tower);
auto grip=[&]
{
    // In front of the bark a good way above the ground, then Q.
    const V in=(tower-V(3159,102,0)).GetSafeNormal2D();V from=tower-in*1500.;from.Z=620.;FHitResult wall;
    if(held==1 && GetWorld()->LineTraceSingleByChannel(wall,from,from+in*1500.,ECC_Visibility,FCollisionQueryParams(NAME_None,false,runner)))
    {
        runner->SetActorLocation(wall.ImpactPoint-in*70.,false,nullptr,ETeleportType::TeleportPhysics);
        auto* legs=runner->GetCharacterMovement();legs->SetMovementMode(MOVE_Falling);legs->Velocity=V::ZeroVector;
        pc->SetControlRotation(FRotator(5,in.Rotation().Yaw,0));
    }
    tap(EKeys::Q,2);
};
if(frame<60){since=frame;return;}
if(step==0)
{
    grip();
    if(held==hz){on=move->OnWall();z0=pos.Z;gap0=gap;}
    tap(EKeys::SpaceBar,hz+1);
    if(held==hz*4/3)shot(3201);
    if(held==hz*17/10)judge(TEXT("Leertaste allein springt nach oben"),on && move->OnWall() && pos.Z-z0>220. && FMath::Abs(gap-gap0)<90.,FString::Printf(TEXT("an=%d hoch=%.0f abstand=%.0f"),int(on),pos.Z-z0,gap-gap0));
}
else if(step==1)
{
    // Again and again until standing on top, never touching W.
    const int beat=held%(hz*9/10);const bool up=move->IsMovingOnGround() && pos.Z>1000.;
    if(beat==1 && !up){key(EKeys::SpaceBar,true);++leaps;}
    if(beat==4)key(EKeys::SpaceBar,false);
    if(up || held>hz*9)judge(TEXT("Nur mit Leertaste bis oben"),up,FString::Printf(TEXT("z=%.0f spruenge=%d"),pos.Z,leaps));
}
else if(step==2)
{
    grip();
    if(held==hz){on=move->OnWall();gap0=gap;key(EKeys::S,true);}
    tap(EKeys::SpaceBar,hz+2);
    if(held==hz*3/2)judge(TEXT("S und Leertaste stoesst ab"),on && !move->OnWall() && gap-gap0>250.,FString::Printf(TEXT("an=%d weg=%.0f"),int(on),gap-gap0));
}
else if(step==3)
{
    grip();
    if(held==hz){on=move->OnWall();z0=pos.Z;}
    tap(EKeys::C,hz+1);
    if(held==hz*4/3)judge(TEXT("C laesst los"),on && !move->OnWall() && pos.Z<z0,FString::Printf(TEXT("an=%d tiefer=%.0f"),int(on),z0-pos.Z));
}
else {UE_LOG(LogTemp,Display,TEXT("KSPRUNG RESULT %d von %d held=%d hz=%d"),good,total,runner->Hero,hz);FPlatformMisc::RequestExit(false);}