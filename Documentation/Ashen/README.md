# Ashen · Phase 2, Schritte 1 bis 5

Stand vom 29.12.2026 · Mondhain_V1 · Unreal Engine 5.9 · Blender 5.3.1 · Lokaler Git-Tag `ashen-phase2-v2`

**[Laufprobe in Echtzeit](../../Aufnahmen/Ashen/Laufprobe.mp4) · [Revision 2 und Messwerte](Revision2/README.md) · [Spielen](../../Start_Windows.cmd) · [Steuerung](../../START_HIER.md) · [Spielprobe, 23,4 Sekunden](../../Aufnahmen/Ashen/Ashen.mp4) · [Modell in Blender](../../Art/Ashen/Ashen.blend)**

Ashen ist auf Traverse die steuerbare Figur. Die separate Laufprobe zeigt 6,6 Sekunden vom Antritt bis zum Stillstand mit 60 Bildern pro Sekunde. Die längere Spielprobe beginnt mit der normalen Spielkamera. Ab Sekunde 7,7 zeigt der Film den Bewegungsablauf in halber Geschwindigkeit von der Seite. Die 701 Bilder stammen aus zwei echten Unreal-Läufen bei festen Zeitschritten. Für die Seitenansicht kam Aufhelllicht hinzu, für die Modellansichten auch eine Hintergrundfläche. Diese Hilfen sind auf die Aufnahmetests beschränkt. Der Film ist stumm.

[Porträt](../../Aufnahmen/Ashen/Portraet.png) · [Blinzeln](../../Aufnahmen/Ashen/Blinzeln.png) · [Vorne](../../Aufnahmen/Ashen/Front.png) · [Profil](../../Aufnahmen/Ashen/Profil.png) · [Rücken](../../Aufnahmen/Ashen/Ruecken.png) · [Bogen](../../Aufnahmen/Ashen/Bogen.png) · [Auszug](../../Aufnahmen/Ashen/Auszug.png) · [Griff links](../../Aufnahmen/Ashen/Bogenhand.png) · [Gegenwinkel](../../Aufnahmen/Ashen/Gegenseite.png) · [Zughand](../../Aufnahmen/Ashen/Zughand.png)

[Start](../../Aufnahmen/Ashen/Start.png) · [Lauf](../../Aufnahmen/Ashen/Lauf.png) · [Aufstieg](../../Aufnahmen/Ashen/Aufstieg.png) · [Wandlauf](../../Aufnahmen/Ashen/Laufwand.png) · [Griff](../../Aufnahmen/Ashen/Griff.png) · [Flugschuss](../../Aufnahmen/Ashen/Flugschuss.png) · [Rutschen](../../Aufnahmen/Ashen/Slide.png)

## 1 · Gestaltung

Stilisierter Realismus nach den bisherigen Ansichten (nicht in diesem Repository) und der Parkour-Studie (nicht in diesem Repository). Die rote Haut, die bernsteinfarbenen Augen und die kurzen, nach hinten geschwungenen Ohrspitzen prägen die Nahansicht. Aus der Spielkamera sollen die dunkle Mähne, das safranfarbene Tuch, die helle Schulterplatte und der geschwungene Bogen die Bewegung lesbar machen. Die Umsetzung ist eine erste spielbare Interpretation der Vorlagen.

## 2 · Körper und Herkunft

Das vorhandene Modell 02 besitzt bereits Ashens Proportionen, ein gewichtetes Skelett und bearbeitbare Kleidung. Die MakeHuman- und MPFB-Grundlagen sind lokal als CC0 dokumentiert. [Herkunft der Bestandteile](../Assets.md). Ausgaben 0 €. Keine externe Beschaffung, keine neuen Installationen. Die älteren Projekte bleiben unverändert.

## 3 · Blender

Die bearbeitbare Kopie liegt unter [Art/Ashen](../../Art/Ashen). Überarbeitet wurden unter anderem Ohren, Wangen, Kinn, Gesichtsschattierung, Haaransatz, Leder, Tuch, Säume und Stiefel. Bogen, Sehne, Pfeil und Köcher sind mit dem Skelett verbunden. Zehn zusätzliche Knochen für die Handflächen und die Ausrüstung ergänzen die 67 vorhandenen Knochen. Der [FBX-Export](../../Art/Ashen/SK_Ashen.fbx) fasst die Teile für Unreal zusammen. [Slots.json](../../Art/Ashen/Slots.json) ordnet die Materialien zu.

## 4 · Unreal

Die gespeicherte Karte [Traverse](../../Content/Maps/Traverse.umap) enthält ein GroveHabitat. Dessen Feld Hunter verwendet BP_Ashen mit der C++-Basisklasse GroveRunner. Im Inhaltsbrowser unter **/Game/Characters/Ashen** liegen die dauerhaft bearbeitbaren Assets.

| Asset | Aufgabe |
| --- | --- |
| BP_Ashen, SK_Ashen | Spielfigur, ein Skeletal Mesh mit 77 Knochen, 17 Materialinstanzen und Texturen |
| IK_Ashen | Vier Arm- und Beinketten mit Zielpunkten |
| CR_Ashen | Verschiebbare Hand- und Fußsteuerungen im Control Rig |
| ABP_Ashen | Animationsgraph mit dem C++-Knoten FAnimNode_Ashen |
| Motion/AS_Ashen_* | Zehn gespeicherte Animationssequenzen |

Python half bei der Bearbeitung der Blender-Kopie, beim Import, bei der Einrichtung und bei Prüfungen. Zum Spielen wird kein Python-Skript zur Erzeugung der Figur ausgeführt. Die Skripte in [Tools/Ashen](../../Tools/Ashen) dokumentieren die Herstellung. Für weitere Änderungen die vorhandenen Assets und die Blender-Datei öffnen. Die Ersteinrichtung ist kein Startschritt.

## 5 · Bewegung und Integration

Der bestehende Bewegungscode bestimmt weiterhin Tempo, Kletterzeit, Schwung und Schussphysik. Es gibt keinen zusätzlichen Versatz durch Root Motion. Die sichtbare Hand liefert den Lianenkontakt, die Pfeilspitze den Schussursprung. Dadurch kann sich der Abschusspunkt gegenüber der alten Darstellung geringfügig verschieben. Die Taste B schaltet im Testlevel auf den einfachen Vergleichskörper und zurück. R setzt den Lauf zurück.

Im freien Stand mischt der Animationsgraph den Idle-Clip ein. Im Lauf werden die Arme aus dem Jog- und dem Run-Clip im Takt der Schritte und abhängig vom Tempo gemischt. Der Bodenlauf besitzt eine eigene Schrittkurve für Stützphase, Abrollen, Rückholen der Ferse und Kniehub. Das Becken federt über dem Standbein ab. Oberkörper und Schultern bewegen sich gegenläufig zur Hüfte. Die übrigen sieben Clips Climb, WallRun, Swing, AirShot, LandSlide, BowDraw und Release sind editierbare Aufnahmen der Aktionen. Im Spiel werden diese Aktionen aus aktuellen Bewegungsdaten, Gelenkwinkeln und Griffzielen berechnet. Damit können sich Richtung, Tempo und Auslösezeitpunkt während der Bewegung ändern. Mähne und Kleidung folgen animierten Knochen. Eine gedämpfte Feder bewegt den Schal und die Schöße. Die Augenlider und Brauen haben zwei separate Morph Targets für Blinzeln und Anspannung. Die Steuerungen des Control Rig dienen der Bearbeitung im Editor.

## Prüfen und weiterarbeiten

[Revision 2 mit Tests und Grenzen](Revision2/README.md) · [Erste Fassung vom selben Tag](Ergebnisse.csv) · [Erster Streckenbericht](../Tests.md)

Die Ausgangsfassung liegt am Git-Tag `ashen-phase2-v1`. Das Rig hat weiter 77 Knochen. Die Bedienung bleibt wie in [START_HIER](../../START_HIER.md) beschrieben. Beim Durchsehen der Nahaufnahmen auf Schaft, Zeigefinger, Daumen und die Auflage an der oberen Wicklung achten. Die Laufprobe zeigt zunächst die seitliche und anschließend die rückwärtige Perspektive.
