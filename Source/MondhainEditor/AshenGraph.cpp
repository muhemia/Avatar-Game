#include "AshenGraph.h"
#include "AnimGraphNode_Root.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimBlueprint.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/SkeletalMeshSocket.h"
#include "GroveRunner.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, MondhainEditor)

bool UAshenSetup::ConnectPose(UAnimBlueprint* Anim,USkeletalMesh* Skin)
{
    if(!Anim || !Skin || Anim->TargetSkeleton!=Skin->GetSkeleton()) return false;
    TArray<UAnimGraphNode_Root*> Roots;
    FBlueprintEditorUtils::GetAllNodesOfClass(Anim,Roots);
    if(Roots.Num()!=1) return false;
    auto* Root=Roots[0];
    auto* Graph=Root->GetGraph();
    UEdGraphPin* Input=nullptr;
    for(auto* P:Root->Pins) if(P->Direction==EGPD_Input && !P->bHidden) {Input=P; break;}
    if(!Input || Input->LinkedTo.Num()) return false;
    FGraphNodeCreator<UAnimGraphNode_Ashen> Creator(*Graph);
    auto* Node=Creator.CreateNode();
    Node->NodePosX=Root->NodePosX-390;
    Node->NodePosY=Root->NodePosY;
    Creator.Finalize();
    bool Connected=false;
    for(auto* P:Node->Pins)
        if(P->Direction==EGPD_Output && Graph->GetSchema()->TryCreateConnection(P,Input)){Connected=true;break;}
    if(!Connected) return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(Anim);
    FKismetEditorUtilities::CompileBlueprint(Anim);
    if(Anim->Status==BS_Error) return false;
    return AddSockets(Skin);
}

// Contact points used by the C++ movement. Shared by every Ashen mesh.
bool UAshenSetup::AddSockets(USkeletalMesh* Skin)
{
    if(!Skin)return false;
    Skin->Modify();
    auto Socket=[Skin](FName Name,FName Bone){
        if(Skin->FindSocket(Name))return;
        auto* S=NewObject<USkeletalMeshSocket>(Skin,NAME_None,RF_Transactional);
        S->SocketName=Name; S->BoneName=Bone;
        Skin->AddSocket(S);
    };
    Socket("HandL","palm_l"); Socket("HandR","palm_r");
    Socket("FootL","ball_l"); Socket("FootR","ball_r");
    Socket("Bow","bow_grip"); Socket("Quiver","quiver_base");
    Socket("Vine","palm_l"); Socket("Arrow","tip_marker");
    return true;
}

bool UAshenSetup::FitRunner(UBlueprint* Blueprint,UAnimBlueprint* Anim,USkeletalMesh* Skin)
{
    if(!Blueprint || !Blueprint->GeneratedClass || !Skin || !Anim || !Anim->GeneratedClass) return false;
    auto* Runner=Cast<AGroveRunner>(Blueprint->GeneratedClass->GetDefaultObject());
    if(!Runner)return false;
    Runner->Modify();
    auto* Mesh=Runner->GetMesh();
    Mesh->Modify();
    Mesh->SetSkeletalMeshAsset(Skin);
    Mesh->SetRelativeLocationAndRotation(FVector(0,0,-108),FRotator(0,-90,0));
    Mesh->SetAnimInstanceClass(Anim->GeneratedClass);
    Mesh->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetBoundsScale(1.6f);
    FBlueprintEditorUtils::MarkBlueprintAsModified(Blueprint);
    return true;
}

bool UAshenSetup::BakeMotion(UAnimSequence* Sequence,USkeletalMesh* Skin,bool Studio,int32 First,int32 Last,bool Cycle)
{
    if(!Sequence || !Skin || Sequence->GetSkeleton()!=Skin->GetSkeleton() || First<1 || Last<=First)return false;
    const auto& rig=Skin->GetRefSkeleton();
    const int bones=rig.GetNum(),stride=bones*10+1;
    const bool lane=Sequence->GetName()==TEXT("AS_Ashen_Run") || Sequence->GetName()==TEXT("AS_Ashen_Jog");
    const int samples=Studio?402:lane?396:490;
    const FString file=FPaths::ProjectSavedDir()/(Studio?TEXT("AshenLook.keys"):lane?TEXT("AshenRun.keys"):TEXT("AshenRoute.keys"));
    TArray<uint8> buffer;
    if(bones!=77 || !FFileHelper::LoadFileToArray(buffer,*file) || buffer.Num()!=samples*stride*sizeof(float) || Last>samples)return false;
    TArray<float> values;
    values.SetNumUninitialized(buffer.Num()/sizeof(float));
    FMemory::Memcpy(values.GetData(),buffer.GetData(),buffer.Num());
    for(float value:values)if(!FMath::IsFinite(value) || FMath::Abs(value)>10000.f)return false;
    auto& ctrl=Sequence->GetController();
    ctrl.OpenBracket(FText::FromString(TEXT("Ashen performance")),false);
    ctrl.ResetModel(false);
    ctrl.SetFrameRate(FFrameRate(60,1),false);
    ctrl.SetNumberOfFrames(FFrameNumber(Last-First),false);
    bool ok=true;
    for(int i=0;i<bones;++i)
    {
        const FName bone=rig.GetBoneName(i);
        TArray<FVector3f> pos,scales;
        TArray<FQuat4f> rotations;
        for(int j=First;j<=Last;++j)
        {
            const auto* k=values.GetData()+(j-1)*stride+1+i*10;
            FVector3f p(k[0],k[1],k[2]),s(k[7],k[8],k[9]);
            FQuat4f q(k[3],k[4],k[5],k[6]);
            if(Cycle && j>First)
            {
                const float f=FMath::Clamp(1.f-(Last-j)/(Studio?28.f:2.f),0.f,1.f);
                p=FMath::Lerp(p,pos[0],f);
                q=FQuat4f::Slerp(q,rotations[0],f);
                s=FMath::Lerp(s,scales[0],f);
            }
            pos.Add(p);rotations.Add(q.GetNormalized());scales.Add(s);
        }
        ok=ctrl.AddBoneCurve(bone,false) && ctrl.SetBoneTrackKeys(bone,pos,rotations,scales,false) && ok;
    }
    ctrl.NotifyPopulated();
    ctrl.CloseBracket(false);
    return ok;
}

bool UAshenSetup::ApplyCycles(UAnimBlueprint* Anim,UAnimSequence* Stand,UAnimSequence* Sprint,UAnimSequence* Jog)
{
    if(!Anim || !Stand || !Sprint)return false;
    TArray<UAnimGraphNode_Ashen*> Nodes;
    FBlueprintEditorUtils::GetAllNodesOfClass(Anim,Nodes);
    if(Nodes.Num()!=1)return false;
    Nodes[0]->Modify();
    Nodes[0]->Node.RestCycle=Stand;
    Nodes[0]->Node.RunCycle=Sprint;
    Nodes[0]->Node.JogCycle=Jog;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(Anim);
    FKismetEditorUtilities::CompileBlueprint(Anim);
    return Anim->Status!=BS_Error;
}

bool UAshenSetup::ApplyTakes(UAnimBlueprint* Anim,const TMap<FName,UAnimSequence*>& Takes)
{
    if(!Anim || !Takes.Num())return false;
    TArray<UAnimGraphNode_Ashen*> Nodes;
    FBlueprintEditorUtils::GetAllNodesOfClass(Anim,Nodes);
    if(Nodes.Num()!=1)return false;
    Nodes[0]->Modify();
    Nodes[0]->Node.Takes.Reset();
    for(const auto& Pair:Takes)
    {
        if(!Pair.Value || Pair.Value->GetSkeleton()!=Anim->TargetSkeleton)return false;
        Nodes[0]->Node.Takes.Add(Pair.Key,Pair.Value);
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(Anim);
    FKismetEditorUtilities::CompileBlueprint(Anim);
    return Anim->Status!=BS_Error;
}

// Hair, bow and quiver consist of many thin islands. Keep more triangles and switch late.
bool UAshenSetup::TuneDetail(USkeletalMesh* Skin)
{
    if(!Skin || Skin->GetLODNum()<3)return false;
    const float Size[]={1.f,.28f,.11f},Keep[]={1.f,.62f,.42f};
    Skin->Modify();
    for(int32 I=0;I<3;++I)
    {
        auto* Info=Skin->GetLODInfo(I);
        if(!Info)return false;
        Info->ScreenSize=FPerPlatformFloat(Size[I]);
        if(!I)continue;
        auto& R=Info->ReductionSettings;
        R.TerminationCriterion=SkeletalMeshTerminationCriterion::SMTC_NumOfTriangles;
        R.NumOfTrianglesPercentage=Keep[I];
        R.BaseLOD=0;
        R.SilhouetteImportance=SMOI_Highest;
        R.TextureImportance=SMOI_High;
        R.bLockEdges=true;
    }
    return true;
}
