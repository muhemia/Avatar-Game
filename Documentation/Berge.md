# Violettgrat, die Bergwelt der violetten Ashen

Stand 31.12.2026, Zweig `claude/berge`. Karte `/Game/Maps/Violettgrat`. Enthält Figuren, Tierverhalten, Wald und Wüste (bf85c6d, d7a3322).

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
