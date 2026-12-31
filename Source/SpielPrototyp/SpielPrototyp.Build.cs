using UnrealBuildTool;

public class SpielPrototyp : ModuleRules
{
    public SpielPrototyp(ReadOnlyTargetRules target) : base(target)
    {
        bUseUnity=false;
        PCHUsage= PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "ProceduralMeshComponent", "Slate", "SlateCore", "RHI", "RenderCore" });
    }
}
