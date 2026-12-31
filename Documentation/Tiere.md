# Tiere: Sinne und Verhalten

Gilt auf Karten mit dem Schalter LivingAnimals im GroveHabitat. Die alten Vergleichskarten behalten ihre Regeln.

## Aufbau
| Datei | Aufgabe |
| --- | --- |
| GroveSinne.h/.cpp | Sehen, Hören, Riechen, Deckung, Stimmung. Kennt keine Tierart |
| GroveTier.h/.cpp | Basis für jedes weitere Tier: fressen, wandern, Herde warnen, fliehen, umsehen, Pfeiltreffer |
| GroveVerhalten.cpp | Velis, Panzerkeiler, Türkisvogel |
| Tests/Schleichen.inl | Prüflauf für alles hier |

## Sinne
- **Sehen:** scharf nach vorn, schwach zur Seite, blind nach hinten. Ducken, Stillstehen und Farne zwischen Jäger und Auge verkürzen die Sichtweite, Stämme verdecken ganz.
- **Hören:** Lautstärke der Schritte, durch Pflanzen hindurch, nur ungefähre Richtung. Ein Pfeil im Holz lenkt den Blick dorthin.
- **Riechen:** nur wenn der Wind vom Jäger zum Tier weht. Der Wind dreht langsam, beim Ducken zeigt ihn die Anzeige.

Stimmungen (EMood): Calm frisst, Listen hebt den Kopf, Search geht nachsehen, Alarm flieht oder kämpft, Check bleibt mit Abstand stehen und sieht sich um.

## Neues Tier anschließen
1. Klasse von AGroveTier ableiten, im Konstruktor die Zahlen setzen: Senses, Herd, Walk, Run, Turn, Roam, Leash, Eye, Girth, HitCentre, HitExtent, Damage.
2. Sichtbaren Körper anhängen und Pose(Dt) überschreiben. Verfügbar sind Pace, Yaw, Gait (Weg in cm, damit Füße nicht rutschen), HeadTurn, Feeding, Mind.Mood, Health, Fallen.
3. In die Karte setzen oder spawnen. Der Ursprung liegt am Boden, +X ist vorn. Es meldet sich selbst an, der Spielmodus ruft Live auf.

```cpp
ASandlaeufer::ASandlaeufer()
{
    Herd=TEXT("Sandlaeufer");Run=1700;Walk=150;Eye=210;Roam=3000;
    Senses.Sight=3600;Senses.Hearing=.9;Senses.Smell=1200;
}
```

Zum Einrichten: Climb erlaubt steilere Hänge (Berge etwa 1,5). Deckung geben Instanzen, deren Mesh mit fern, nettle, Busch oder Gras beginnt. FPresence::Light verändert die Sichtweite nach Tageszeit, wird aber noch nicht gesetzt.

## Spürsinn
GroveSpuer.h findet jedes AGroveTier und lässt alle seine Körper leuchten, dafür ist nichts einzutragen. Angezeigt wird `Anzeige()`. Raubtiere überschreiben `Gefahr()` mit true, dann sind sie rot markiert.

## Anschluss an die Figur
FPresence::Read in GroveSinne.cpp ist die einzige Stelle, die Ashen fragt (Sneaking über die geduckte Haltung, StepNoise). Pfeil, Speer und Sicheln treffen jedes AGroveTier, auch der Sichelsprung kann es anvisieren. Gefallene Tiere lassen sich mit E bergen. Bilanz, Fährte und Jagdbuch gibt es bisher nur für die drei Haupttiere.

## Prüfen
```powershell
.\Tests\Lauf.ps1 Schleichen 'SCHLEICH RESULT 12 von 12' -Show 'SCHLEICH' -NoRender -Hz 60 -Map /Game/Maps/Leuchtwald
```