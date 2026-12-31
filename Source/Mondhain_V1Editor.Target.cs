using UnrealBuildTool;

public class Mondhain_V1EditorTarget : TargetRules
{
    public Mondhain_V1EditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.AddRange(new[] { "SpielPrototyp", "MondhainEditor" });
    }
}

