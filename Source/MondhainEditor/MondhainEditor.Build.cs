using UnrealBuildTool;

public class MondhainEditor : ModuleRules
{
    public MondhainEditor(ReadOnlyTargetRules target) : base(target)
    {
        PrivateIncludePaths.Add(System.IO.Path.Combine(ModuleDirectory, "..", "SpielPrototyp"));
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[]{ "Core","CoreUObject","Engine","SpielPrototyp","UnrealEd","AnimGraph","BlueprintGraph","KismetCompiler","Kismet" });
    }
}
