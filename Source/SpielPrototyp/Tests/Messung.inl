// -Messen: wall clock per frame during any replay. The last MESSUNG line covers the whole run after the first two seconds.
{
    static TArray<float> all;
    static double before=0,game=0,render=0,gpu=0;static int slow=0;
    const double wall=FPlatformTime::Seconds(),ms=(wall-before)*1000.;
    before=wall;
    static const int look=[]{int n=0;FParse::Value(FCommandLine::Get(),TEXT("Profil="),n);return n;}();
    if(look && frame==look)GEngine->Exec(GetWorld(),TEXT("ProfileGPU"));
    if(frame>120)
    {
        all.Add(float(ms));
        game+=FPlatformTime::ToMilliseconds(GGameThreadTime);render+=FPlatformTime::ToMilliseconds(GRenderThreadTime);gpu+=FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
        if(ms>25. && ++slow<=40)UE_LOG(LogTemp,Display,TEXT("RUCKLER frame=%d %.1f ms game=%.1f render=%.1f pos=%.0f %.0f %.0f"),frame,ms,FPlatformTime::ToMilliseconds(GGameThreadTime),FPlatformTime::ToMilliseconds(GRenderThreadTime),pos.X,pos.Y,pos.Z);
        if(frame%300==0)
        {
            TArray<float> s=all;s.Sort();const int n=s.Num();
            UE_LOG(LogTemp,Display,TEXT("MESSUNG n=%d median=%.2f p95=%.2f p99=%.2f max=%.1f ueber16.7=%d ueber25=%d game=%.2f render=%.2f gpu=%.2f"),n,s[n/2],s[n*95/100],s[n*99/100],s[n-1],
                n-int(Algo::UpperBound(s,16.7f)),n-int(Algo::UpperBound(s,25.f)),game/n,render/n,gpu/n);
        }
    }
}
