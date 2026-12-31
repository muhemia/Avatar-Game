// Runs one line of the forest with keys only. -Weg=M starts at the level spawn, K N S start at the head of their line.
#include "Waldroute.inl"
#include "Wuestenroute.inl"
#include "Bergroute.inl"
static int mark=0,passed=0,wrong=0,stuck=0,pulse=0,grips=0,walls=0,slides=0,climbs=0;
static bool gripping=false,wasSwing=false,wasWall=false,wasSlide=false,wasClimb=false;
static double peakPace=0,lowPace=1.e9;
static V lastPos=pos;
const int hz=FMath::RoundToInt(1./dt);
FString line=TEXT("M");FParse::Value(FCommandLine::Get(),TEXT("Weg="),line);
const bool dune=GetWorld()->GetMapName().EndsWith(TEXT("Wueste"));
TConstArrayView<FMark> way=dune?(line==TEXT("K")?TConstArrayView<FMark>(WuesteK):line==TEXT("N")?TConstArrayView<FMark>(WuesteN):line==TEXT("S")?TConstArrayView<FMark>(WuesteS):TConstArrayView<FMark>(WuesteM)):line==TEXT("K")?TConstArrayView<FMark>(WegK):line==TEXT("N")?TConstArrayView<FMark>(WegN):line==TEXT("S")?TConstArrayView<FMark>(WegS):line==TEXT("A")?TConstArrayView<FMark>(WegA):TConstArrayView<FMark>(WegM);
for(const auto& w:Bergwege)if(line==w.Name)way=w.Way;
auto press=[&](FKey button){key(button,true);pulse=2;};
if(pulse && !--pulse){key(EKeys::SpaceBar,false);key(EKeys::Q,false);}
if(frame==2 && line!=TEXT("M"))runner->SetActorLocation(V(way[0].x,way[0].y,way[0].z+125),false,nullptr,ETeleportType::TeleportPhysics);
if(FParse::Param(FCommandLine::Get(),TEXT("MoonFilm")))
{
    capture=TEXT("Wald");
    if(frame>hz/2)FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Wald%s%05d.png"),*line,frame),true,false);
}
if(frame>hz && mark<way.Num())
{
    if(frame==hz+1){key(EKeys::W,true);key(EKeys::LeftShift,true);mark=1;}
    const bool swing=move->Swinging(),climb=move->OnWall();
    if(swing && !wasSwing){++grips;shot(2000+grips);}
    if(move->WallRunning && !wasWall)++walls;
    if(move->Sliding && !wasSlide)++slides;
    if(climb && !wasClimb)++climbs;
    wasWall=move->WallRunning;wasSlide=move->Sliding;wasClimb=climb;
    if(!swing && !climb && frame>hz*3){peakPace=FMath::Max(peakPace,move->Velocity.Size2D());lowPace=FMath::Min(lowPace,move->Velocity.Size2D());}
    // A mark counts once the runner crosses the line through it, square to the way in.
    while(mark<way.Num())
    {
        const V goal(way[mark].x,way[mark].y,way[mark].z),from(way[mark-1].x,way[mark-1].y,0);
        const V dir=(goal-from).GetSafeNormal2D();
        const bool top=mark+1==way.Num() || FMath::Abs(way[mark].z-way[mark-1].z)>300;
        if(top?V::Dist2D(goal,pos)>170. || climb:(pos-goal).Dot(dir)<0.)break;
        const double off=FMath::Abs((pos-goal).Cross(dir).Z),dz=pos.Z-108.-goal.Z;
        const bool ok=off<260. && dz>-75. && dz<650.;
        ++passed;if(!ok)++wrong;
        UE_LOG(LogTemp,Display,TEXT("WALD %s %d t=%.2f pos=%.0f %.0f %.0f off=%.0f dz=%.0f v=%.0f act=%d %s"),*line,mark,Time,pos.X,pos.Y,pos.Z,off,dz,move->Velocity.Size2D(),way[mark].act,ok?TEXT("ok"):TEXT("WRONG"));
        const int act=way[mark].act;
        if(act==1)press(EKeys::SpaceBar);
        if(act==2){key(EKeys::E,true);gripping=true;}
        if(act==3)key(EKeys::C,true);
        if(act==4)key(EKeys::C,false);
        if(act==5)press(EKeys::Q);
        ++mark;stuck=0;
    }
    if(swing && move->Angle()>.37 && move->Velocity.Z>0.)press(EKeys::SpaceBar);
    // Keep E down for a second vine ahead, let go once back on wood.
    if(gripping && grips && move->IsMovingOnGround()){gripping=false;key(EKeys::E,false);}
    wasSwing=swing;
    if(mark<way.Num())
    {
        const V goal(way[mark].x,way[mark].y,0);
        FRotator now=pc->GetControlRotation();
        now.Yaw=FMath::FixedTurn(now.Yaw,(goal-pos).Rotation().Yaw,420.*dt);now.Pitch=-9;
        if(!swing)pc->SetControlRotation(now);
        stuck=V::Dist(pos,lastPos)<60.*dt?stuck+1:stuck;
    }
    if(mark==way.Num()){key(EKeys::W,false);key(EKeys::LeftShift,false);}
}
lastPos=pos;
static const bool fine=FParse::Param(FCommandLine::Get(),TEXT("Fein"));
if(frame%(fine?hz/10:hz)==0)UE_LOG(LogTemp,Display,TEXT("WEG %s t=%.1f mark=%d/%d pos=%.0f %.0f %.0f v=%.0f z=%.0f mode=%d.%d"),*line,Time,mark,way.Num(),pos.X,pos.Y,pos.Z,move->Velocity.Size2D(),move->Velocity.Z,int(move->MovementMode),int(move->CustomMovementMode));
if(mark==way.Num() || stuck>hz*3 || frame>hz*70)
{
    static int rest=0;
    if(mark<way.Num() || ++rest>hz/2)
    {
        UE_LOG(LogTemp,Display,TEXT("WALD RESULT line=%s hz=%d marks=%d/%d wrong=%d grips=%d walls=%d slides=%d climbs=%d time=%.1f peak=%.1f low=%.1f km/h %s"),*line,hz,passed,way.Num()-1,wrong,grips,walls,slides,climbs,Time,peakPace*.036,lowPace*.036,passed==way.Num()-1 && !wrong?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
}
