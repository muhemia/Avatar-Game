"""Phase of the walking take against the jog: when is each left ankle furthest ahead? Prints WalkLead for AnimNode_Ashen."""
import unreal as u
u.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'],True); E=u.EditorAssetLibrary; D='/Game/Characters/Ashen/Neu/Motion/AS_'; X=u.AnimPoseExtensions
def track(n):
    s=E.load_asset(D+n); L=s.get_play_length(); o=u.AnimPoseEvaluationOptions(); r=[]
    for i in range(96):
        p=X.get_anim_pose_at_time(s,L*i/96,o); q=[X.get_bone_pose(p,b,u.AnimPoseSpaces.WORLD).translation for b in('foot_l','foot_r','pelvis')]; r.append([(q[k].y-q[2].y) for k in(0,1)]+[(q[k].x-q[2].x) for k in(0,1)]+[q[0].z,q[1].z])
    return L,r
for n in('Walk_Loop','Jog_Fwd_Loop','Sprint_Loop'):
    L,r=track(n); u.log('PROBE %s %.3f s '%(n,L)+' '.join('%s max@%.3f min@%.3f (%.0f..%.0f)'%(k,max(range(96),key=lambda i:r[i][j])/96,min(range(96),key=lambda i:r[i][j])/96,min(v[j] for v in r),max(v[j] for v in r)) for j,k in enumerate(('Ly','Ry','Lx','Rx','Lz','Rz'))))
u.log('PROBE DONE')
