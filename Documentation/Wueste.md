# Wüste · Biom des gelben Ashen

Karte `/Game/Maps/Wueste`, Zweig `claude/wueste` ab Tag `mondhain-1.0`. Stand der Prüfungen siehe unten.

- **Gelände:** Talkessel von rund 340 × 270 m mit Dünen, Oase, Salzpfanne und Felswänden in drei Stufen.
- **Wege:** Linie M über eine Aquädukt-Ruine, N und S über Felsbrücken, K als Hochweg. Lücken, Wandläufe und Rankenabstände sind die geprüften Maße des Leuchtwalds, siehe Tools/Wueste/Plan.py. An Bewegung und Physik wurde nichts geändert.
- **Tiere:** Sahir (Fluchttier auf dem Skelett von Velis), Dornpanzer (Skelett des Panzerkeilers), Glutgeier (Skelett des Türkisvogels). Regeln, Trefferzonen und Verhalten kommen damit aus dem gemeinsamen Code.
- **Deckung:** Dornbüsche und hohes Gras stehen als gemalte Pflanzen in der Karte.
- **Klang:** eigene Kulisse Wuestenwind.

## Änderungen an gemeinsamen Dateien
- GroveHabitat.h: `Skins` (eigene Tiere des Bioms) und `Ambience` (Klangkulisse). Leer bleibt alles wie im Wald.
- GroveGameMode.cpp: zwei Zeilen in InitGame, die beides übernehmen.
- Tests/WaldLauf.inl: nimmt auf der Karte Wueste die Wege aus Wuestenroute.inl.

## Bauen
```powershell
.\Tools\Wueste\Sperre.ps1 '.\Tools\Wueste\Neu.ps1 -Tiere'
```
Reihenfolge nach Änderungen am Lageplan: Plan.py, Pruefe.py, Laufweg.py, Formen.py und Gewaechs.py (Blender 5.3), Texturen.py, Streuung.py, Editor-Build, Neu.ps1. **Neu.ps1 ersetzt die Karte.** Nach Handarbeit im Editor nur `-NurLicht`.

## Stand 31.12.2026
Zusammengeführt mit Figuren, Tierverhalten und Wald (a442f53). GroveBiom.h/.cpp ist die Tabelle je Karte und angeschlossen: Lektionen, Übungsblüte, Titelkamera, Tiernamen. Neues Biom: eine Zeile, dazu die Karte in GroveHeld.h und DefaultGame.ini. FlightHeight im Habitat muss über dem höchsten Weg liegen.

| Prüfung in der Wüste | Ergebnis |
| --- | --- |
| Wege M, K, N, S bei 30, 60, 120 Hz | 12 von 12 bestanden (60 Hz vor den letzten Codeänderungen) |
| Jagd auf Sahir mit Speer, 30, 60, 120 Hz | bestanden |
| Ganzer Ablauf mit dem gelben Ashen, 60 Hz | 4095 von 4095 |
| Kartenwechsel Wald und Wüste, Tests/Wechsel.inl | bestanden |
| Jagd auf den Dornpanzer mit Speer, mit der Aufprall-Korrektur | 30, 60, 120 Hz bestanden, 4 bis 8 Anstürme |
| Jagd auf den Glutgeier mit Speer | 60 und 120 Hz bestanden. 30 Hz: erlegt und geborgen, 495 von 511, der Testjäger erreichte die Federspur nicht in der vorgesehenen Zeit |
| Morgen, Abend, Nacht im Bild (6.2, 18.4, 22 Uhr) | geprüft, Nacht neu abgestimmt |
| Bildzeit, 27 feste Ansichten, 1600 x 900 | Median 7 bis 10 ms, 95 % unter 12 ms |

Wald auf diesem Stand, 60 Hz: ganzer Ablauf, Weg M und alle drei Jagden bestanden.

## Offen
Menütest, Vergleichsserie auf den alten Karten und Windows-Version laufen einmal auf dem Gesamtstand.
