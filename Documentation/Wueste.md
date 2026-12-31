# Savanne · Rennstrecke des gelben Ashen

Karte `/Game/Maps/Wueste` (im Spiel „Glutsenke“), Zweig `claude/wueste` ab Tag `mondhain-2.0`. Auftrag vom 31.12.2026: Die Stärke des Gelben ist sein Tempo, die Karte wird eine breite, von oben eher rechteckige Rennstrecke mit wenig Klettern, der Dornpanzer fällt weg.

- **Strecke:** Runde von 1,47 km, 84 m breit, von oben ein gerundetes Rechteck von rund 710 × 320 m zwischen Felswänden. In der Mitte eine Insel mit Oase, Akazien und zwei Pässen als Abkürzung. Vier Felsbögen, zwei Aquädukte, fünf niedrige Steinbögen zum Rutschen, sechs Mauern zum Springen. Um jedes Hindernis führt ein freier Weg herum.
- **Gelber:** `Tempo` und `Antritt` in GroveHeld.h. 90 km/h ohne Bonus statt 69, auf jeder Karte. Rot und Violett sind unverändert.
- **Glutmähne** (Gepard, Löwe, Feuervogel) steht auf dem Platz des Keilers, eingeschaltet durch `Raubtier` im Habitat. Verhalten in GroveRaubtier.cpp: wittert bis 60 m mit dem Wind, schleicht an, sprintet 104 km/h, springt, ist nach rund neun Sekunden außer Atem. In engen Haken ist sie langsamer. Ohne Panzer.
- **Kronengnu** (Gnu, Kronenkranich): drei Herden, 29 Tiere, fliehen gemeinsam mit 81 km/h die Strecke entlang. `AKronengnu::Fluchtweg` in GroveWuestentiere.cpp.
- **Sahir** läuft auf der Flucht die ganze Runde. **Glutgeier** rastet auf vier Nadeln der Insel. Dazu Sandläufer und Sandfüchse.
- **Einstieg:** sechs kurze Aufgaben auf der Strecke statt acht mit Klettern. `Anzahl` und `Art` in GroveBiom.h, andere Karten bleiben gleich.

## Bauen
Reihenfolge nach Änderungen am Lageplan: Plan.py, Formen.py und Gewaechs.py (Blender 5.3), `Texturen.py mask`, Streuung.py, Pruefe.py, Laufweg.py, Reise.py (schreibt die Zeile in GroveBiom.cpp), Bau.ps1, dann
```powershell
.\Tools\Wueste\Sperre.ps1 '.\Tools\Wueste\Alles.ps1 -Wild -Klang'
```
`-Wild` und `-Klang` nur, wenn sich Tiere oder Stimmen geändert haben. **Die Karte wird dabei ersetzt.** Tiermodelle: Tools/Wueste/Tiere/Glutmaehne.py und Kronengnu.py. Prüfläufe: Tools/Wueste/Pruefen.ps1.

## Stand 31.12.2026, abends: bereit zum Zusammenführen
Enthält `spuersinn-v1`. Nach der Pause geändert: Hindernisse auf der Runde weiter verteilt, Sahir läuft um sie herum und ist mit 77 km/h (kurz nach einem Treffer 87) immer einzuholen, die Glutmähne geht nach einem Treffer sofort zum Angriff über und hält mehr aus.

| Prüfung ohne Bild | 30 Hz | 60 Hz | 120 Hz |
| --- | --- | --- | --- |
| Savanne (Tempo, Herde, Witterung, Hetze) | 6 von 6 | 6 von 6 | 6 von 6 |
| Weg M und ganze Runde R | bestanden | bestanden | bestanden |
| Jagd auf Sahir | 511 | 511 | 511 |
| Jagd auf die Glutmähne | 511 | 511 | 511 |
| Jagd auf den Glutgeier | 495 | 495 | 495 |
| Ganzer Einstieg und Ablauf (ReiseLauf) | 4095 | 4095 | 4095 |

495 heißt: auf der Nadel getroffen, erlegt und geborgen, aber der Testjäger hat den Schritt „Feder gefunden“ nicht geschafft. Tests/Gesamt.ps1 lässt das wie bisher gelten, Pruefen.ps1 meldet es als nicht bestanden.

Bei 60 Hz außerdem bestanden: Kartenwechsel, Spürsinn in der Savanne (12 von 12), Schleichen (12 von 12) und im Wald Ablauf, Weg M und alle drei Jagden.

**Offen:**
- Bildzeit der fertigen Karte. Am Abend lief ein anderes Programm auf der Grafikkarte, die 30 Messungen (Median 13 bis 116 ms) sind ungültig. Vor dem dichteren Gras waren es 7 bis 9,4 ms in 9 Ansichten.
- Berge, Menütest, alte Vergleichskarten und Windows-Version auf dem Gesamtstand.
- Abend und Nacht sind auf der neuen Karte nicht angesehen, die Lichtwerte sind unverändert.
- Von Hand gespielt hat die Karte noch niemand. Zu prüfen: Wirkt die Glutmähne fair, passen Lautstärke und Klang der neuen Stimmen?

`Pruefen.ps1` mit `powershell -Command` aufrufen, `-File` übergibt die Liste bei `-Was` als ein Wort.
