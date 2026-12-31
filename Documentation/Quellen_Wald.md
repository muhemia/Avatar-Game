# Quellen für Wipfelbach

Alle externen Modelle und Texturen stammen von Poly Haven. Die [Lizenz](https://polyhaven.com/license) ist CC0. Die Metadaten in Quellen dienen nur als lokaler Herkunftsnachweis. Keine Käufe, keine zusätzlich installierten Programme.

| Original | Urheber laut Anbieter | Abruf lokal |
|---|---|---|
| [Dead Tree Trunk 02](https://polyhaven.com/a/dead_tree_trunk_02) | Jenelle van Heerden, Rico Cilliers | 2026-12-25 |
| [Dry Branches Medium 01](https://polyhaven.com/a/dry_branches_medium_01) | Rico Cilliers | 2026-12-25 |
| [Fern 02](https://polyhaven.com/a/fern_02) | Rob Tuytel, Rico Cilliers | 2026-12-25 |
| [Forest Leaves 02](https://polyhaven.com/a/forest_leaves_02) | Rob Tuytel | 2026-12-25 |
| [Island Tree 01](https://polyhaven.com/a/island_tree_01) | Rob Tuytel, Rico Cilliers | 2026-12-25 |
| [Island Tree 02](https://polyhaven.com/a/island_tree_02) | Rob Tuytel, Rico Cilliers | 2026-12-25 |
| [Jacaranda Tree](https://polyhaven.com/a/jacaranda_tree) | Rob Tuytel, Rico Cilliers | 2026-12-25 |
| [Moss 01](https://polyhaven.com/a/moss_01) | Rob Tuytel | 2026-12-25 |
| [Nettle Plant](https://polyhaven.com/a/nettle_plant) | Rob Tuytel, Rico Cilliers | 2026-12-25 |
| [River Small Rocks](https://polyhaven.com/a/river_small_rocks) | Rob Tuytel, Rico Cilliers | 2026-12-25 |
| [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) | Kless Gyzen | 2026-12-25 |
| [Tree Stump 01](https://polyhaven.com/a/tree_stump_01) | Rob Tuytel | 2026-12-25 |

Die Originale liegen je Quelle in Quellen/<Kennung>. files.json nennt Download-URLs und Prüfsummen. Die glTF-Vorschaukugeln der beiden Bodentexturen wurden nicht in die Karte übernommen. Blender hat die Pflanzen und Felsen in Varianten getrennt, die drei Baumkronen samt Stamm auf je rund 540.000 Dreiecke reduziert und die Meshes als FBX exportiert. Unreal verwendet eigene Materialien mit invertiertem Grünkanal für OpenGL-Normalen, separaten Blattmasken und einer goldenen Farnvariante. Moossprosse sitzen auf der Stammbrücke. Die sichtbaren Moosflächen stammen vor allem aus den Fels- und Bodentexturen.

Epic liefert die Projektvorlage TP_BlankBP, die Wasser-Normale water_n und die Trägerfläche für das Bachmaterial aus der lokalen Unreal-Installation. Dafür gelten die Unreal-Bedingungen. Die CC0-Angabe betrifft nur die Poly-Haven-Assets.

## Lichtwald · Erweiterung vom 26.12.2026

| Original | Urheber | Verwendung |
|---|---|---|
| [Root Cluster 01](https://polyhaven.com/a/root_cluster_01) | Jenelle van Heerden und Rico Cilliers | Wurzelgeflecht am Stammfuß |
| [Root Cluster 02](https://polyhaven.com/a/root_cluster_02) | Jenelle van Heerden | Ausläufer und Wurzelflächen |
| [Metasequoia Bark](https://polyhaven.com/a/metasequoia_bark) | Charlotte Baglioni | Rindenstruktur, Ranken und feine Oberflächenvariation |

Alle drei Poly-Haven-Ressourcen stehen unter [CC0](https://polyhaven.com/license). Download im Projektordner Quellen, Dateinamen und Prüfsummen in der jeweiligen files.json. Ursprüngliches Jacaranda-Modell mit hochaufgelöstem Stamm und vereinfachter Krone in Blender neu verbunden, verbreitert und gestreckt. Die Astbrücken und Strebwurzeln sind Verformungen von Dead Tree Trunk 02. Die Blend-Dateien befinden sich in Import/Lichtwald. Eigene Kelche und Konsolen mit gefalteten Unterteilungsflächen, Lianen mit geflochtenen Blender-Kurven. Die beiden neuen Bildtafeln des Nutzers dienen als Entwurfsreferenzen.

Die Klangkulisse entstand mit der integrierten Sound-Funktion. Zwei generierte Naturaufnahmen wurden in Mono gewandelt, mit einer zweisekündigen Überblendung zu Schleifen verarbeitet und in Unreal als Sound Waves importiert. Keine Musik, Drittanbieter-Soundbibliothek oder kostenpflichtigen Zusätze.

## Ashen · Entwurf

Zwei Konzeptbilder mit Imagegen nach den vorhandenen Projektbildern 1, 4 und 6. Die Blender-Studie enthält eine Skelettreferenz aus Epics lokal installiertem SKM_Manny_Simple. Die isolierte Analyse verwendet die lokalen UE-5.9-TemplateResources für Characters. Epic-Inhalte unter den Unreal-Bedingungen, keine CC0-Freigabe. Keine Fremdfigur oder externen Animationsclips in Mondhain importiert.

## Ashen · Modell 01

Körper, Morphs und Augen stammen aus den [MakeHuman-Daten](https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data). Hautvorlage young_lightskinned_male_diffuse, Augenfarbe brownlight, Augenbrauen eyebrow005 und Wimpern eyelashes01 stammen aus dem [MakeHuman-Systempaket CC0](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html). Die Dateiköpfe von Basismesh, Morphs, Materialien und Zubehör enthalten Freigaben der jeweiligen Urheber. Die lokale Sammlung liegt unter Quellen/Ashen. Der Build nutzt ausschließlich die im Skript Tools/ashen.py referenzierten Teile.

Das Grundskelett und die Gewichte stammen aus [MPFB Standardrigs](https://github.com/makehumancommunity/mpfb2/tree/master/src/mpfb/data/rigs/standard), Dateien rig.game_engine.json und weights.game_engine.json. [Asset-Lizenz CC0](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.ASSETS.md) auch unter Quellen/Ashen/CC0.md. Das Add-on wurde nicht installiert. Körperform, Hautfarbe, Ohrform und Gesichtsproportionen angepasst. Kleidung, Haarflächen, Goldlinien, 13 zusätzliche Gelenke und Posen wurden für Ashen in Blender erstellt. Keine kostenpflichtigen Assets.

## Ashen · Modell 02

Die CC0-Grundlagen aus Modell 01 werden weiterverwendet. Für die Brauen wird eyebrow001 aus demselben MakeHuman-Systempaket verwendet. Sable, Hide, Twill und Suede unter Quellen/Ashen/Details sind eigene Texturen aus Tools/ashen_maps.py. Unreal Control Rig und IK Rig stammen aus der lokalen Engine. Keine zusätzlichen Käufe oder Installationen.

## Erstes Reh
[Deer von Quaternius auf Poly Pizza](https://poly.pizza/m/T6Cs7tmMHJ) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Bearbeitung und kommerzielle Nutzung erlaubt. Original und Seitennachweis unter Quellen/Reh. Blender-Bearbeitung in Tools/reh.py mit verbundenen Nähten, Unterteilung und vier Animationsspuren. Unreal-Import über Tools/reh_import.py mit eigenen Materialien. Im Spiel werden Eating und Gallop verwendet.
