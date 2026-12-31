#include "GroveBiom.h"
#include "Engine/World.h"

namespace Biom
{
const FBiom& Of(const UWorld* world) {return Von(world?world->GetMapName():FString());}
const FBiom& Von(const FString& map)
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
    {TEXT("Wueste"),TEXT("Glutsenke"),{-21000,-10500},0,
        {
        {TEXT("Maus"),TEXT("Sieh dich um"),TEXT("Unter der Sonne bleibt nichts lange verborgen"),TEXT("Gut"),{-21000,-10500,43},0,{},0},
        {TEXT("W + Shift"),TEXT("Lauf durch den Felsbogen"),TEXT("Shift gedrückt halten, mit der Maus lenken"),TEXT("Schnell wie der Wind"),{-21000,-10500,43},0,{-18700,-10500,205},8},
        {TEXT("C"),TEXT("Rutsch unter dem Steinbogen durch"),TEXT("Im vollen Lauf kurz vor dem Bogen antippen"),TEXT("Sauber durch"),{-17400,-10500,19},0,{-14800,-10500,144},9},
        {TEXT("Leertaste"),TEXT("Spring über die Mauer"),TEXT("Shift halten und kurz vor der Mauer abspringen"),TEXT("Guter Sprung"),{-13900,-10500,38},0,{-11600,-10500,188},10},
        {TEXT("Shift halten"),TEXT("Lauf dich auf volles Tempo"),TEXT("Geradeaus durch das Aquädukt. Niemand rennt so schnell wie der Gelbe"),TEXT("Dich holt kaum einer ein"),{-11100,-10500,50},0,{-3300,-10500,232},11},
        {TEXT("Maus rechts, dann links"),TEXT("Triff die leuchtende Blüte"),TEXT("Rechts zielen, links gedrückt halten, bei voller Spannung loslassen"),TEXT("Ruhige Hand"),{-2300,-9000,48},65,{},7}},
        {-1500,-7300,148},
        {
        {{-24500,-10900,259},{-23300,-10700,289},{-2,4,0},{-2,-3,0},74,17},
        {{-39000,-15500,6200},{-36500,-15000,5900},{-15,28,0},{-14,24,0},80,17},
        {{-6300,-3300,505},{-5900,-3500,519},{3,118,0},{4,112,0},76,15},
        {{33200,2600,302},{32700,3600,308},{2,150,0},{2,157,0},76,14}},
        {-38000,-17500,7000},{140,60,-150},{-3000,0,300},
        TEXT("Wenn die Sonne hoch steht, flirrt die Glutsenke."),
        TEXT("Die Glutsenke kennt jetzt deinen Schritt, Ashen."),
        TEXT("Die Savanne gibt, wer ihr folgt, bekommt."),
        {
            {TEXT("Sahir"),TEXT("Sahir"),TEXT("Sahir läuft seine Runden um die Oase."),TEXT("Sahir   ·   Läuft die große Runde. Ruhig nähern oder ihn einholen"),TEXT("Läuft die große Runde um die Oase. Nur ein sehr schneller Jäger holt ihn ein.")},
            {TEXT("Glutmähne"),TEXT("die Glutmähne"),TEXT("Die Glutmähne wittert jeden, der ihr zu nahe kommt."),TEXT("Glutmähne   ·   Ruht im Osten. Sie jagt dich: Haken schlagen, werfen, wenn sie keucht"),TEXT("Ruht im Schatten der Felsen im Osten. Sie wittert weit und sprintet schneller als du, aber nur kurz.")},
            {TEXT("Glutgeier"),TEXT("der Glutgeier"),TEXT("Der Glutgeier kreist über den Felsnadeln."),TEXT("Glutgeier   ·   Rastet auf den Felsnadeln der Insel. Langsam gehen, im Flug weit vorhalten"),TEXT("Rastet auf den hohen Felsnadeln der Insel und ruft nach der Landung. Verliert glühende Federn.")}},
        TEXT("Folge Sahir auf der Strecke   ·   Die Raute oben zeigt die Richtung"),
        TEXT("Er flieht   ·   Shift halten und einholen, die Pässe über die Insel kürzen ab"),
        TEXT("Sie jagt dich   ·   Haken schlagen, wenn sie springt   ·   Werfen, wenn sie keucht"),
        TEXT("Glutmähne   ·   Gleich springt sie"),
        TEXT("Auf der Felsnadel"),
        TEXT("Weitere Tiere der Savanne"),
        {{TEXT("Kronengnu"),TEXT("Kronengnus")},{TEXT("Sandlaeufer"),TEXT("Sandläufer")},{TEXT("Sandfuchs"),TEXT("Sandfüchse")}},{},6},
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
