// Measurements on the production pawn, separate from the gameplay bit mask.
if(phase==0)
{
    auto* visual=runner->GetMesh();
    const auto now=visual->GetBoneSpaceTransformsView();
    check(now.Num()==77);
    static bool validRig=true,measuredGrip=false,measuredDraw=false,measuredSlide=false;
    validRig &= visual->GetNumBones()==77 && visual->IsVisible() && visual->GetAnimInstance()!=nullptr;
    auto rel=[&](FName tag){return runner->GetActorTransform().InverseTransformPosition(visual->GetSocketLocation(tag));};
    const auto& rigFrame=runner->Ashen;
    if(rigFrame.Hang>.82 && move->Swinging())
    {
        const V l=rel("HandL"),r=rel("HandR");
        if(!measuredGrip)UE_LOG(LogTemp,Display,TEXT("ASHEN GRIP L=%s R=%s"),*l.ToString(),*r.ToString());
        measuredGrip |= l.Z>80 && r.Z>80 && FMath::Abs(l.Y-r.Y)<24 && V::Dist(l,r)<39;
    }
    if(!measuredDraw && runner->BowDraw>.5 && rigFrame.Loaded)
    {
#include "AshenArrow.inl"
        measuredDraw=contact;
    }
    if(!measuredSlide && move->Sliding && FMath::Abs(p.X-7130)<95)
    {
        const V headPos=rel("Head");
        UE_LOG(LogTemp,Display,TEXT("ASHEN SLIDE head=%s"),*headPos.ToString());
        measuredSlide=headPos.Z<72;
    }
    if(tick==9*rate)UE_LOG(LogTemp,Display,TEXT("ASHEN ROUTE rig=%d grip=%d draw=%d slide=%d"),int(validRig),int(measuredGrip),int(measuredDraw),int(measuredSlide));
}
