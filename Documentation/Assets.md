# Herkunft der Inhalte

Die technische Karte Traverse besteht aus platzierten Unreal-Objekten. Das Würfelmesh aus /Engine/BasicShapes/Cube und die Standardschrift für TextRender stammen aus der installierten Unreal Engine 5.9. Für Engine-Inhalte gelten die Unreal-Bedingungen. Die sechs einfarbigen Materialien in Content/Materials, Anordnung, Markierungen und Beschriftung wurden für diese Messstrecke erstellt.

Die Ausgangsdateien für das Laufzeitmodul, die Testdaten, Integration16, die sieben M_*-Materialien im Wurzelverzeichnis sowie Content/Sounds und Content/Atelier stammen aus dem lokalen Git-Stand gameplay-1.6 (abbbaf4dbc84b2d17ae336a744c2fc245f10fc6e). [Angaben zu Ashen und den früheren Blender-Quellen](../Vorlagen/SpielPrototyp_1.0/Blender/README.md). Die Quellprojekte bleiben unverändert.

In Phase 1 verwendeten Jäger, Tiere und Ausrüstung die Testdarstellung aus der Jagdwelt. Auf Traverse übernimmt seit Phase 2 BP_Ashen die Spielerrolle.

## Phase 2 · Ashen

- Grundlage ist [Ashen Modell 02](../Vorlagen/Spiel_v_alpha/Charakter/Ashen/Modell02/Ashen.blend). Herkunft und Lizenzen der MakeHuman-Daten und des MPFB-Grundrigs sind in der [Quellenliste](../Vorlagen/Spiel_v_alpha/ASSETS.md) dokumentiert. [Lokale CC0-Lizenz](../Art/Ashen/CC0.md). Die Freigabe der Basis bezieht sich auf diese Daten.
- Modell, Kleidungsstücke, Haarflächen, Pigmente und Detailtexturen stammen aus dem eigenen Ashen-Projekt und der Überarbeitung in [Art/Ashen](../Art/Ashen). [Materialzuordnung](../Art/Ashen/Slots.json). Bogen, Köcher und Pfeil verwenden die lokalen Modelle aus [Mondhain.blend](../Vorlagen/SpielPrototyp_1.0/Blender/Mondhain.blend), die Sehne stammt aus Modell 02.
- Die Rigs, die Bindungen der Ausrüstung, die Materialien in Unreal und die Animationen sind Projektarbeit. Die neun Animationen wurden aus Bewegungen der spielbaren Figur aufgezeichnet. [Aufnahmen und Details](Ashen/README.md).
- Kosten für diesen Schritt 0 €. Ausschließlich lokale Ressourcen und vorhandene Software. Keine Käufe, neuen Konten, externen Asset-Downloads oder zusätzlichen Installationen.

## Neuer Ashen in Mondhain_V1_ClaudeKopie · 30.12.2026

- Kopf- und Körpergeometrie stammen aus dem Plugin MetaHuman Creator der installierten Unreal Engine 5.9. Sie wurden lokal mit Tools/AshenNeu/Sculpt.py geformt und in Blender an Ashens vorhandenes Skelett angepasst. Kein Core Data, kein Cloud-Dienst, keine Anmeldung. Die Wimpernkarte Wimpern_MetaHuman.png stammt aus demselben Plugin.
- Lizenz laut https://www.metahuman.com/license (geprüft am 30.12.2026 über Suchergebnisse, die Seite selbst verlangte eine Anmeldung): Teil der normalen Unreal-Lizenz, kostenlos unter 1 Mio. USD Umsatz, darüber gelten die Unreal-Bedingungen. MetaHuman-Inhalte dürfen nicht zum Trainieren oder Testen von KI-Modellen verwendet werden (https://www.metahuman.com/ai-info).
- Kleidung, Haare, Ohren, Haut-, Stoff-, Augen- und Haartexturen sind eigene Projektarbeit aus Tools/AshenNeu. Bogen, Köcher und Pfeile bleiben vorerst die dokumentierten Teile der vorherigen Fassung.
- Kosten 0 €.
- Bewegungen: Universal Animation Library 1 und 2 (Standard) von Quaternius, CC0 1.0. Die Lizenztexte lagen den Paketen bei und sind unter Art/AshenNeu/Quellen kopiert. Übertragen mit Tools/AshenNeu/Motion.py. Bogenmodell neu als eigene Projektarbeit, Köcher und Pfeile weiter aus Mondhain.blend.

## Velis · 31.12.2026

- Modell, Skelett, Fell, Geweih, Schweif, alle Texturen und Bewegungen sind eigene Projektarbeit aus Tools/Velis, erzeugt mit dem lokal installierten Blender 5.3. Keine fremden Netze, Bilder oder Animationen, keine Downloads.
- Vorlage sind die eigenen Konzeptbilder in ../assets/bilder, besonders „Vier wilde Hybriden im Nebelwald-3“ und „Mondlichtjagd im leuchtenden Wipfelwald-7“.
- Das Knien beim Bergen nutzt Crouch_Idle_Loop aus der schon dokumentierten Universal Animation Library von Quaternius, CC0 1.0.
- Kosten 0 €.

## Leuchtwald · 31.12.2026

- Bäume, Farne, Felsen, Wurzeln, Kelche, Wasser, Rinden- und Bodentexturen sowie die Klangkulisse stammen aus dem eigenen Projekt [Spiel_v_alpha](../Vorlagen/Spiel_v_alpha/ASSETS.md) und liegen als Kopie unter Content/Mondhain. Die Vorlagen sind Poly-Haven-Assets unter CC0, die Einzelnachweise stehen in der verlinkten Liste. Die Wasser-Normale stammt aus der installierten Unreal Engine.
- Alle bespielbaren Holzteile, die Pilzstufen, die Moostextur und die Bodenkarte sind eigene Projektarbeit aus Tools/Leuchtwald. Die Kollision der Riesenstämme ist eine vereinfachte Fassung des vorhandenen Baummodells.
- Keine Downloads, keine neuen Programme, Kosten 0 €.

## Panzerkeiler, Türkisvogel und Reviere · 31.12.2026

- Modelle, Skelette, Panzerplatten, Federn, Haare, alle Texturen und Bewegungen sind eigene Projektarbeit aus Tools/Tiere, erzeugt mit dem lokal installierten Blender 5.3. Ebenso Sitzbaum, Reibestamm und Suhle. Keine fremden Netze, Bilder oder Animationen, keine Downloads.
- Vorlage sind die eigenen Konzeptbilder in ../assets/bilder, besonders „Vier wilde Hybriden im Nebelwald-3“ und „Bogenschütze jagt den Himmelsfalken-4“.
- Rinde, Laub und Kieselnormale der Reviere sind die schon dokumentierten Poly-Haven-Texturen (CC0) aus dem Leuchtwald.
- Kosten 0 €.

## Klang und Musik · 31.12.2026

- Alle Geräusche, Tierstimmen und Musikstücke in Content/Klang sowie Strom und Vogelrufe in Content/Mondhain/Klang sind eigene Projektarbeit. Sie werden in Tools/Klang vollständig aus Rauschen und Sinustönen berechnet. Keine Aufnahmen, Samples, Klangbibliotheken oder KI-Musikdienste, keine Downloads. Auch in einem verkauften Spiel frei nutzbar.
- Strom und Vogelrufe ersetzen die gleichnamigen Dateien aus Spiel_v_alpha. Die Dateien in Content/Sounds aus gameplay-1.6 werden nicht mehr verwendet.
- Schrift: Roboto aus der installierten Unreal Engine, Apache-Lizenz 2.0.
- Die leuchtende Blüte im Einstieg ist der schon dokumentierte Kelch aus dem Leuchtwald.
- Kosten 0 €.

## Wüste · 31.12.2026

- Gelände, Bauteile, Felsen, Pflanzen, alle Texturen, der Wüstenwind sowie Sahir, Dornpanzer und Glutgeier sind eigene Projektarbeit aus Tools/Wueste, erzeugt mit dem lokal installierten Blender 5.3 und numpy. Die Tiere bauen auf den eigenen Modellen aus Tools/Velis und Tools/Tiere auf.
- Die Balken der Rankenträger nutzen das vorhandene Holzmaterial des Leuchtwalds.
- Glutmähne und Kronengnu bauen auf den eigenen Modellen aus Tools/Berge/Tiere auf, ihre Stimmen sind berechnet (Tools/Wueste/Wildklang.py).
- Keine Downloads, Kosten 0 €.

## Gelber und violetter Ashen · 31.12.2026

- Körper und Köpfe stammen wie beim roten Ashen aus dem Plugin MetaHuman Creator der installierten Unreal Engine 5.9, lokal geformt mit Tools/Helden/Koerper.py. Kein Core Data, kein Cloud-Dienst, keine Anmeldung. Es gilt dieselbe Lizenz wie oben beschrieben.
- Kleidung, Umhang (Blender-Stoffsimulation), Haare, Bemalung, Speer und Sicheln sind eigene Projektarbeit aus Tools/AshenNeu. Vorlage ist das eigene Konzeptbild „Vier farbenfrohe Waldjäger im Porträt-1“. Die drei Bilder der Jägerwahl sind aus demselben Konzeptbild geschnitten und aufbereitet (Tools/AshenNeu/Vorlage.py).
- Gehen nutzt zusätzlich Walk_Loop aus der schon dokumentierten Universal Animation Library von Quaternius, CC0 1.0. Schleichen, Speerwurf, Hiebe und Sichelsprung sind selbst geschrieben.
- Die Klänge Speer_Wurf, Sichel_* und Spuersinn sind selbst berechnet (Tools/Klang/Effekte.py).
- Kosten 0 €.

## Violettgrat und Bergtiere · 31.12.2026

- Gelände, Felsen, Kristalle, Bäume, Kräuter, Texturen, die fünf Tiere und ihre Bewegungen sowie Bergwind und Pfiff sind eigene Projektarbeit aus Tools/Berge. Keine Downloads, Kosten 0 €. Wasserfall, Wasser und Strömungsklang stammen aus dem schon dokumentierten Leuchtwald.

## Größerer Wald, 31.12.2026
Laufvögel, Federhase, Schleierfuchs, hohes Gras und die Holzteile des neuen Astwegs sind eigene Arbeit aus Tools/Tiere und Tools/Leuchtwald, ohne fremde Netze oder Bilder. Alle übrigen Pflanzen, Bäume und Felsen sind die schon vorhandenen. Keine neuen Downloads, keine Kosten.
