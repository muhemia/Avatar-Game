using UnrealBuildTool;

public class Mondhain_V1Target : TargetRules
{
    public Mondhain_V1Target(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("SpielPrototyp");
    }
}

