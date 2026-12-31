# Violettgrat, die Bergwelt der violetten Ashen

Stand 31.12.2026, Zweig `claude/berge`. Karte `/Game/Maps/Violettgrat`. Enthält Figuren, Tierverhalten, Wald und Wüste (bf85c6d, d7a3322).

## Klettern und Gratböcke, 31.12.2026
Auftrag nach dem Spielen von 2.0: Die Violette soll den Berg hochklettern können, Klettern ist ihre Stärke. Die Gratböcke sollen ihn auch selbst hochklettern.

**Ursache:** Hänge zwischen 45 und 64 Grad waren zu steil zum Gehen und zu flach zum Greifen, abseits des Pfads 34,5 % der Flanke. Im Nachbau mit den alten Regeln (Held=0, vier Richtungen) endete jeder Aufstieg unter 6,2 m. Die alten Testläufe folgten nur den festen Wegen.

**Fertig**
- Violette (GroveHeld.h: Klettern, Krallen): hält sich an jeder Fläche, die zu steil zum Gehen ist. W gegen den Fels reicht, Q geht auch. Shift klettert schneller, W + Leertaste springt nach oben, C lässt los. Rot und Gelb klettern wie vorher.
- GroveClimb.cpp: gleitet an Kanten entlang, steigt über runde Kuppen aus, greift um Überhänge herum (Reach, NextHold, Tried, Escape). Der Körper liegt am Hang an, die Sicheln bleiben in den Händen.
- Gratböcke (GroveBergtiere.cpp): springen von Halt zu Halt, fliehen bergauf, vier neue Herden am Hang. Der gejagte Bock läuft zweimal über die Flanke (Tools/Berge/Gams.py, danach Tiere.py).
- Schleichen und Spürsinn (03631cd) sind zusammengeführt und kompiliert, danach aber noch nicht geprüft.

**Geprüft**, Stand vor dem Zusammenführen mit der Savanne
| Prüfung | Ergebnis |
| --- | --- |
| Frei auf den Gipfel aus 31 Richtungen, 30, 60, 120 Hz | 93 von 93, im Mittel 23 s |
| Ga, Gb, Gc, Ta, Aa, Gemse, Jagden, Einstieg, Kartenwechsel, Spürsinn, Schleichen, 60 Hz | bestanden, Gratgeier 495 von 511 wie in 2.0 |
| Dieselben Wege und Gemse bei 30 und 120 Hz | bestanden vor dem Zusammenführen (c45f62f) |

`Tests/Bergserie.ps1` wiederholt das alles. Findet sie über sich keinen Griff, klettert sie aus der Nische zurück und daneben weiter. Das dauert bis etwa 8 s.

**Gesamtstand mit Savanne** (fd72b1d enthält 167636a und 03631cd), Editorversion, 60 Hz
- `Tests/Gesamt.ps1 -Editor`: 32 von 32 bestanden, alle drei Karten mit ihrer Figur. Glutgeier und Gratgeier dürfen dabei 495 oder 491 statt 511 haben. Dazu Gemse und 31 von 31 Aufstiegen.
- Bildzeit 1600 × 900, RTX 3070, Median je Kamera: Berge 7,5 bis 8,7 ms, Savanne 6,8 bis 8,9 ms, Wald 9,0 bis 13,3 ms (am höchsten in der Sicht von oben).

**Offen**
1. 30 und 120 Hz sind für den Gesamtstand nicht wiederholt, die Teile liefen einzeln damit.
2. Die Windows-Version ist mit diesem Stand noch nicht gebaut und geprüft.
3. Savanne am Abend und in der Nacht, Menütest und alte Vergleichskarten sind offen, siehe Wueste.md.
4. Von Hand gespielt hat das neue Klettern noch niemand.

Die Abschnitte darunter beschreiben den Stand von 2.0.

## Inhalt
- Berg mit 584 m Pfad bis zum Gipfel. Darüber die Kletterlinie in drei Etappen (Ga, Gb, Gc), eine Schlucht im Norden (Ta), ein Abstieg im Osten (Aa). Unter jedem Sprung liegt begehbarer Boden.
- Beute: Gratbock, Kristallbüffel, Gratgeier (Habitat Skins). Dazu Herden von Gratböcken, Schneeluchse und Pfeifmurmel (GroveBergtiere). Das Murmel pfeift und warnt alle Tiere im Umkreis von 38 m.
- Einstieg entlang der ersten Etappe. Weil sie gebogen ist und steigt, misst Biom::Fortschritt an einer Kurve statt an einer Geraden.
- Habitat FlightRing hält den fliehenden Vogel auf einer Runde um den Berg. 0 schaltet das ab, Wald und Wüste bleiben gleich.

## Geprüft, 60 Hz
| Prüfung | Ergebnis |
| --- | --- |
| Wege Ga, Gb, Gc, Ta, Aa | 5 von 5 bestanden |
| Jagd auf Gratbock und Kristallbüffel, Sicheln | bestanden, 511 von 511 |
| Jagd auf den Gratgeier, Sicheln | 495 von 511: getroffen und geborgen. Die Federspur fehlt, weil er nach dem ersten Treffer schon verblutet. Im Wald ist es mit der violetten Ashen genauso |
| Einstieg bis Ende, Kartenwechsel | bestanden, 4095 und 7 |
| Wald: Weg M, Einstieg, Velis, Türkisvogel. Wüste: Einstieg, Glutgeier | bestanden |
| Bildzeit 1600 × 900, RTX 3070, acht feste Kameras | Median 8,0 bis 9,0 ms |

## Offen
1. 30 und 120 Hz sind in den Bergen nicht geprüft.
2. Jagd auf den Gratgeier mit dem Bogen: der Testlauf verliert ihn. Im Menü startet hier nur die violette Ashen.
3. Freie Tiere: Die Herde ist im Bild geprüft, Schneeluchs und Pfeifmurmel in Bewegung noch nicht. Bergwind und Pfiff wurden nur berechnet, nie gehört.
4. Von Menschen gespielt wurde die Karte noch nicht.

## Bauen und prüfen
`Tools\Berge\Neu.ps1` baut die Karte, macht Bilder und testet die Wege. `-Jagden`, `-Reise` und `-Wald` prüfen mehr, `-OhneBau` nur prüfen. Nach Änderungen an Plan.py: Pruefe.py, Formen.py und Natur.py (Blender), Streuung.py, Laufweg.py, Biom.py, Tools\Bau.ps1, Neu.ps1. Karte.py ersetzt die Karte, danach immer Tiere.py. Config/DefaultEngine.ini nie committen, Unreal schreibt ein Token hinein.
