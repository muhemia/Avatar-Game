#include "GroveBiom.h"
#include "Engine/World.h"

namespace Biom
{
const FBiom& Of(const UWorld* world)
{
    // The forest first. Lessons follow the middle line of each map, see Plan.py in Tools/Leuchtwald and Tools/Wueste.
    static const FBiom All[]={
    {TEXT("Leuchtwald"),TEXT("Leuchtwald"),{-6700,-760},0,
        {
        {TEXT("Maus"),TEXT("Sieh dich um"),TEXT("Der Leuchtwald schläft nie"),TEXT("Gut"),{-8200,-800,35},0,{}},
        {TEXT("W + Shift"),TEXT("Lauf den bemoosten Stamm hinauf"),TEXT("Shift gedrückt halten, mit der Maus lenken"),TEXT("Schnell wie der Bach"),{-8200,-800,35},0,{-5700,-638,330}},
        {TEXT("C"),TEXT("Rutsch unter dem Wurzelbogen durch"),TEXT("Im vollen Lauf kurz vor dem Bogen antippen"),TEXT("Sauber durch"),{-6160,-694,154},7,{-5250,-588,400}},
        {TEXT("Leertaste"),TEXT("Spring an der goldenen Kante"),TEXT("Shift halten. In der Luft geht ein zweiter Sprung"),TEXT("Guter Sprung"),{-4798,-529,374},7,{-3200,-372,470}},
        {TEXT("Leertaste, dann W + Shift"),TEXT("Lauf an der Holzwand entlang"),TEXT("An der Kante abspringen und nah an der Wand bleiben"),TEXT("Die Wand trägt dich"),{-2685,-315,397},6,{-900,-262,560}},
        {TEXT("E halten"),TEXT("Greif im Sprung die Liane"),TEXT("Im Aufschwung nach vorn mit der Leertaste abspringen"),TEXT("Weit geflogen"),{-35,-172,385},14,{1580,215,650}},
        {TEXT("Q, dann W"),TEXT("Kletter auf den großen Stumpf"),TEXT("Anlaufen, an der Rinde Q drücken und W halten"),TEXT("Jetzt bist du auf dem Hochweg"),{3159,102,373},-14,{4540,-600,1010}},
        {TEXT("Maus rechts, dann links"),TEXT("Triff die leuchtende Blüte"),TEXT("Rechts zielen, links gedrückt halten, bei voller Spannung loslassen"),TEXT("Ruhige Hand"),{4640,-600,1150},150,{}}},
        {3347,166,1259},
        {
        {{-8960,-985,330},{-8790,-930,275},{-3,17,0},{-3,15,0},74,17},
        {{3700,340,1480},{3150,300,1455},{-7,172,0},{-6,177,0},76,15},
        {{8350,-330,190},{8560,-260,215},{6,8,0},{8,3,0},70,14},
        {{-3700,-330,300},{-3640,-200,360},{12,52,0},{15,44,0},72,14}},
        {-7400,-2500,1500},{60,35,-55},{-2600,-200,520},
        TEXT("Wenn der Mond tief steht, wacht der Leuchtwald auf."),
        TEXT("Der Leuchtwald kennt jetzt deinen Schritt, Ashen."),
        TEXT("Der Wald gibt, wer ihm folgt, bekommt."),
        {
            {TEXT("Velis"),TEXT("Velis"),TEXT("Velis zieht am Bach entlang."),TEXT("Velis   ·   Zieht am Bach entlang, ruhig nähern, danach der Fährte folgen"),TEXT("Zieht am Bach entlang und flieht weit. Seine Hufe lassen goldene Farnblätter zurück.")},
            {TEXT("Panzerkeiler"),TEXT("der Panzerkeiler"),TEXT("Der Panzerkeiler wühlt an der Suhle."),TEXT("Panzerkeiler   ·   Wühlt im Südwesten. Vor einen Stamm locken, ausweichen, dann in die Flanke"),TEXT("Wühlt im Südwesten. Prallt er gegen einen Stamm, öffnet sich sein Panzer.")},
            {TEXT("Türkisvogel"),TEXT("der Türkisvogel"),TEXT("Der Türkisvogel ruft aus den Kronen."),TEXT("Türkisvogel   ·   Rastet auf Ästen am Hochweg. Langsam gehen, im Flug weit vorhalten"),TEXT("Rastet auf hohen Ästen und ruft nach der Landung. Verliert goldene Federn.")}},
        TEXT("Finde Velis am Bach   ·   Die Raute oben zeigt die Richtung"),
        TEXT("Er flieht   ·   Dranbleiben, über die Astwege den Weg abschneiden"),
        TEXT("Stell dich vor einen Stamm   ·   Wenn er losstürmt, zur Seite springen"),
        TEXT("Keiler   ·   Seitlich ausweichen"),
        TEXT("Auf dem Ast"),
        TEXT("Weitere Tiere im Wald"),
        {{TEXT("Laufvogel"),TEXT("Laufvögel")},{TEXT("Federhase"),TEXT("Federhasen")},{TEXT("Schleierfuchs"),TEXT("Schleierfüchse")}}},
    {TEXT("Wueste"),TEXT("Glutsenke"),{-9000,-1500},5,
        {
        {TEXT("Maus"),TEXT("Sieh dich um"),TEXT("Unter der Sonne bleibt nichts lange verborgen"),TEXT("Gut"),{-10900,-1950,38},11,{}},
        {TEXT("W + Shift"),TEXT("Lauf die alte Rampe hinauf"),TEXT("Shift gedrückt halten, mit der Maus lenken"),TEXT("Schnell wie der Wind"),{-10900,-1950,38},11,{-8002,-1381,258}},
        {TEXT("C"),TEXT("Rutsch unter dem Steinbogen durch"),TEXT("Im vollen Lauf kurz vor dem Bogen antippen"),TEXT("Sauber durch"),{-8464,-1436,159},5,{-7037,-1299,415}},
        {TEXT("Leertaste"),TEXT("Spring an der Kante mit den Agaven"),TEXT("Shift halten. In der Luft geht ein zweiter Sprung"),TEXT("Guter Sprung"),{-7112,-1303,373},5,{-5514,-1191,471}},
        {TEXT("Leertaste, dann W + Shift"),TEXT("Lauf an der Ziegelwand entlang"),TEXT("An der Kante abspringen und nah an der Wand bleiben"),TEXT("Die Wand trägt dich"),{-4993,-1124,397},5,{-3222,-994,560}},
        {TEXT("E halten"),TEXT("Greif im Sprung die Ranke"),TEXT("Im Aufschwung nach vorn mit der Leertaste abspringen"),TEXT("Weit geflogen"),{-2352,-904,384},5,{-751,-778,650}},
        {TEXT("Q, dann W"),TEXT("Kletter auf den Felsturm"),TEXT("Anlaufen, am Fels Q drücken und W halten"),TEXT("Jetzt bist du auf dem Hochweg"),{812,-675,373},5,{2197,-520,1010}},
        {TEXT("Maus rechts, dann links"),TEXT("Triff die leuchtende Blüte"),TEXT("Rechts zielen, links gedrückt halten, bei voller Spannung loslassen"),TEXT("Ruhige Hand"),{2356,-506,1150},63,{}}},
        {3080,943,1259},
        {
        {{-6200,2300,310},{-5900,2500,334},{-3,24,0},{-3,30,0},74,17},
        {{4600,-5200,278},{4400,-4900,290},{8,166,0},{9,172,0},78,15},
        {{-11500,-5200,2300},{-11000,-5000,2200},{-13,26,0},{-12,22,0},80,17},
        {{-7300,6500,240},{-7450,6700,262},{5,128,0},{6,134,0},76,14}},
        {-11500,-5200,2500},{60,35,-55},{-2600,600,420},
        TEXT("Wenn die Sonne hoch steht, flirrt die Glutsenke."),
        TEXT("Die Glutsenke kennt jetzt deinen Schritt, Ashen."),
        TEXT("Die Wüste gibt, wer ihr folgt, bekommt."),
        {
            {TEXT("Sahir"),TEXT("Sahir"),TEXT("Sahir zieht zwischen den Dünen."),TEXT("Sahir   ·   Zieht seine Runde um die Oase, ruhig nähern, danach der Fährte folgen"),TEXT("Zieht eine weite Runde um die Oase und flieht weit. Seine Fährte bleibt im Sand stehen.")},
            {TEXT("Dornpanzer"),TEXT("der Dornpanzer"),TEXT("Der Dornpanzer wühlt in der Salzpfanne."),TEXT("Dornpanzer   ·   Wühlt im Südosten. Vor einen Reibestein locken, ausweichen, dann in die Flanke"),TEXT("Wühlt in der Salzpfanne. Prallt er gegen einen Fels, öffnet sich sein Panzer.")},
            {TEXT("Glutgeier"),TEXT("der Glutgeier"),TEXT("Der Glutgeier kreist über den Felsnadeln."),TEXT("Glutgeier   ·   Rastet auf den Felsnadeln. Langsam gehen, im Flug weit vorhalten"),TEXT("Rastet auf hohen Felsnadeln und ruft nach der Landung. Verliert glühende Federn.")}},
        TEXT("Finde Sahir bei der Oase   ·   Die Raute oben zeigt die Richtung"),
        TEXT("Er flieht   ·   Dranbleiben, über die Felsbrücken den Weg abschneiden"),
        TEXT("Stell dich vor einen Felsen   ·   Wenn er losstürmt, zur Seite springen"),
        TEXT("Dornpanzer   ·   Seitlich ausweichen"),
        TEXT("Auf der Felsnadel"),
        TEXT("Weitere Tiere der Wüste"),
        {{TEXT("Sandlaeufer"),TEXT("Sandläufer")},{TEXT("Sandfuchs"),TEXT("Sandfüchse")}}},
    {TEXT("Violettgrat"),TEXT("Violettgrat"),{-10905,-887},-75,
        {
        {TEXT("Maus"),TEXT("Sieh dich um"),TEXT("Dort oben auf dem Gipfel endet der Pfad"),TEXT("Gut"),{-14300,300,81},-19,{}},
        {TEXT("W + Shift"),TEXT("Lauf die Felsrippe hinauf"),TEXT("Shift gedrückt halten, mit der Maus lenken"),TEXT("Schnell wie der Bergwind"),{-10982,-603,123},-75,{-10571,-1902,490}},
        {TEXT("C"),TEXT("Rutsch unter dem Felsbogen durch"),TEXT("Im vollen Lauf kurz vor dem Bogen antippen"),TEXT("Sauber durch"),{-10772,-1359,250},-72,{-10405,-2275,602}},
        {TEXT("Leertaste"),TEXT("Spring zwischen den goldenen Kristallen ab"),TEXT("Shift halten. In der Luft geht ein zweiter Sprung"),TEXT("Guter Sprung"),{-10256,-2578,628},-63,{-9579,-3784,869}},
        {TEXT("Leertaste, dann W + Shift"),TEXT("Lauf an der Felswand entlang"),TEXT("An der Kante abspringen und nah an der Wand bleiben"),TEXT("Die Wand trägt dich"),{-9269,-4327,840},-60,{-8335,-5804,1111}},
        {TEXT("E halten"),TEXT("Greif im Sprung das Seil"),TEXT("Im Aufschwung nach vorn mit der Leertaste abspringen"),TEXT("Weit geflogen"),{-7732,-6601,968},-50,{-6602,-7736,1318}},
        {TEXT("Q, dann W"),TEXT("Kletter auf die Felsnadel"),TEXT("Anlaufen, am Fels Q drücken und W halten"),TEXT("Jetzt bist du über dem Pfad"),{-5329,-8684,1110},-31,{-3880,-9376,1885}},
        {TEXT("Maus rechts, dann links"),TEXT("Triff die leuchtende Blüte"),TEXT("Rechts zielen, links gedrückt halten, bei voller Spannung loslassen"),TEXT("Ruhige Hand"),{-3880,-9376,2025},-17,{}}},
        {-2335,-9760,2070},
        {
        {{-15300,900,420},{-14950,700,400},{4,-12,0},{6,-9,0},74,17},
        {{-900,-900,4760},{-650,-1050,4740},{-6,-130,0},{-5,-122,0},80,15},
        {{-9900,12300,420},{-9600,13300,440},{6,64,0},{5,58,0},78,14},
        {{-6900,-9800,260},{-7100,-9950,300},{2,212,0},{4,218,0},76,14}},
        {-17000,-7500,3600},{60,35,-55},{-1500,0,2600},
        TEXT("Wo die Wolken an Stein stoßen, beginnt der Violettgrat."),
        TEXT("Der Violettgrat kennt jetzt deinen Schritt, Ashen."),
        TEXT("Der Berg gibt, wer ihm folgt, bekommt."),
        {
            {TEXT("Gratbock"),TEXT("der Gratbock"),TEXT("Der Gratbock zieht rund um den Berg."),TEXT("Gratbock   ·   Zieht im Tal um den Berg, ruhig nähern, danach der Fährte folgen"),TEXT("Zieht seine Runde um den Fuß des Berges und flieht weit. Seine Hörner sind aus Amethyst.")},
            {TEXT("Kristallbüffel"),TEXT("der Kristallbüffel"),TEXT("Der Kristallbüffel wacht im Nordwesten."),TEXT("Kristallbüffel   ·   Wacht im Nordwesten. Vor einen Felsen locken, ausweichen, dann in die Flanke"),TEXT("Wacht zwischen den Reibefelsen. Prallt er gegen Stein, öffnen sich seine Platten.")},
            {TEXT("Gratgeier"),TEXT("der Gratgeier"),TEXT("Der Gratgeier kreist um den Gipfel."),TEXT("Gratgeier   ·   Rastet auf den Felsnadeln am Pfad. Langsam gehen, im Flug weit vorhalten"),TEXT("Rastet auf hohen Felsnadeln neben dem Pfad und ruft nach der Landung. Verliert helle Federn.")}},
        TEXT("Finde den Gratbock im Tal   ·   Die Raute oben zeigt die Richtung"),
        TEXT("Er flieht   ·   Dranbleiben, er läuft im Kreis um den Berg"),
        TEXT("Stell dich vor einen Felsen   ·   Wenn er losstürmt, zur Seite springen"),
        TEXT("Kristallbüffel   ·   Seitlich ausweichen"),
        TEXT("Auf der Felsnadel"),
        TEXT("Weitere Tiere der Berge"),
        {{TEXT("Gratbock"),TEXT("Gratböcke")},{TEXT("Schneeluchs"),TEXT("Schneeluchse")},{TEXT("Pfeifmurmel"),TEXT("Pfeifmurmel")}},
        {{-10905,-887,-62},{-9928,-3178,391},{-9629,-3698,391},{-8668,-5336,556},{-8001,-6272,556},{-6819,-7559,658},{-5894,-8313,658},{-3880,-9376,875}}}
    };
    const FString map=world?world->GetMapName():FString();
    for(const auto& b:All)if(map.EndsWith(b.Karte))return b;
    return All[0];
}
void Fortschritt(const FBiom& biom,const FVector& at,double& way,double& ground)
{
    way=(at-FVector(biom.Weg.X,biom.Weg.Y,0)).Dot(FRotator(0,biom.Wegrichtung,0).Vector());ground=0;
    if(biom.Kurve[0].IsZero())return;
    static const double Stationen[]={0,2800,3400,5200,6350,8000,9195,11400};
    double best=1.e18;
    for(int i=0;i<7;++i)
    {
        const FVector a=biom.Kurve[i],b=biom.Kurve[i+1],d=(b-a)*FVector(1,1,0);
        // The first and the last piece go on beyond their ends.
        const double t=FMath::Clamp((at-a).Dot(d)/d.SizeSquared(),i==0?-2.:0.,i==6?2.:1.),off=FVector::DistSquared2D(at,a+d*t);
        if(off<best){best=off;way=FMath::Lerp(Stationen[i],Stationen[i+1],t);ground=FMath::Lerp(a.Z,b.Z,FMath::Clamp(t,0.,1.));}
    }
}
}
