// Sample local transforms in the native skeleton order, only in a dedicated editor replay.
if (FParse::Param(FCommandLine::Get(),TEXT("AshenRecord")))
{
    const bool study=FParse::Param(FCommandLine::Get(),TEXT("AshenStudy"));
    const bool lane=FParse::Param(FCommandLine::Get(),TEXT("AshenRun"));
    const int last=study?402:lane?396:490;
    static TArray<float> keys;
    auto* skin=runner->GetMesh();
    if(frame<=last)
    {
        const auto bones=skin->GetBoneSpaceTransformsView();
        check(bones.Num()==77);
        keys.Add(float(runner->Ashen.Stride));
        for(auto& bone:bones)
        {
            const V P=bone.GetLocation(),S=bone.GetScale3D();
            const FQuat Q=bone.GetRotation();
            keys.Append({float(P.X),float(P.Y),float(P.Z),float(Q.X),float(Q.Y),float(Q.Z),float(Q.W),float(S.X),float(S.Y),float(S.Z)});
        }
        if(frame==last)
        {
            const FString file=FPaths::ProjectSavedDir()/(study?TEXT("AshenLook.keys"):lane?TEXT("AshenRun.keys"):TEXT("AshenRoute.keys"));
            const bool ok=FFileHelper::SaveArrayToFile(TArrayView<const uint8>(reinterpret_cast<const uint8*>(keys.GetData()),keys.Num()*sizeof(float)),*file);
            UE_LOG(LogTemp,Display,TEXT("ASHEN RECORD frames=%d saved=%d"),last,int(ok));
        }
    }
}
