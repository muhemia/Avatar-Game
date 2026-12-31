# Phase 1 · Prüfbericht zu Traverse

Stand 29.12.2026 · Mondhain_V1 · ursprüngliche Serie am Git-Tag `phase-1-traverse`

**39 von 39 bisherigen Läufen übernommen und bestanden.** Kein Vergleichslauf offen. Dazu kommen sechs bestandene Läufe zur neuen Karte und zur Seitensteuerung. Die [Ergebnistabelle](Ergebnisse.csv) enthält je Test die Karte, die feste Simulationsrate, den Grafikmodus und eine Ergebniszeile. [Messwerte](Messwerte.txt) enthält die Orts- und Tempowerte der Zusatzprüfungen. Lokale Rohprotokolle liegen in Saved/Logs.

[Spiel starten](../Start_Windows.cmd) · [Bedienung](../START_HIER.md) · [Film, 7,7 Sekunden](../Aufnahmen/Traverse.mp4)

## Umbenennung zu Mondhain_V1

Der Tag `mondhain-v1-phase1` enthält den neuen Projektnamen. Projekt-ID und Modul SpielPrototyp bleiben erhalten. Beide Win64-Development-Ziele, Motion.cmd, die Kartenprüfung und der Windows-Starttest waren erfolgreich. TraverseTest, MoonLab und Main wurden bei 60 Hz mit dem Präfix Mondhain erneut ausgeführt und bestanden. Die Auswertung der 45 älteren Protokolle wurde wiederholt. Der frühere Tag enthält weiterhin die ursprünglichen Dateinamen.

## Was du im Film siehst

Ein durchgehender Lauf ab dem normalen Startpunkt mit dynamischer Lenkung. Die Teststeuerung sendet Eingaben an den Spieler. Der Weg führt über den 3,30 m hohen Absatz, entlang der Wand, an die Liane und nach dem Absprung in den Flugschuss. Nach der Landung rutscht der Spieler unter dem Tor hindurch und überquert die 80-m-Marke mit mehr als 12 m/s. Die Aufnahme stammt aus dem 30-Hz-Lauf in Unreal, 1280 × 720, 231 Einzelbilder, ohne Ton. Blender hat die Bilder nachträglich als H.264 gespeichert.

| Simulationsrate | Erster Messpunkt am Seil | Erster Bodenmesspunkt nach Flugschuss | Tempo im Tor |
|---|---:|---:|---:|
| 30 Hz | 40,97 m | 63,94 m | 72,2 km/h |
| 60 Hz | 41,11 m | 64,59 m | 73,4 km/h |
| 120 Hz | 41,36 m | 61,86 m | 74,6 km/h |

X relativ zum Start. Die Stichproben liegen etwa 1/6 s auseinander. Die exakten Kontaktzeitpunkte können dazwischen liegen. Im Protokoll stehen Positionen in cm, Geschwindigkeiten in cm/s und t in Simulationsschritten. Die Eingaben und Grenzwerte stehen in [Traverse.inl](../Source/SpielPrototyp/Tests/Traverse.inl). Alle drei Läufe erreichen 262143 und vier Anker.

## Was zusätzlich geprüft wurde

- **Jagd und Neustart** · Nach R wird das Ziel für den Test automatisch an der Brust anvisiert. Der Treffer löst Blutung, Flucht über fünf Meter und eine neue rote Spur aus. Ein weiteres R setzt Schüsse, Treffer, Position und Griffzustand zurück. Der Film zeigt die Schussabgabe in der Luft. Ein erfolgreicher Flugtreffer mit anschließender Bergung in derselben Fahrt bleibt offen.
- **Fehler und Weiterweg** · Ein zweiter Sprung frontal gegen die Wand erzeugt keinen Wandkick. Bei 30 Hz lag der erste Prüfzeitpunkt noch vor der Landung. Der Test beobachtet nun den Kontakt bis zum Aufsetzen. Die Physik blieb unverändert. Wer E absichtlich zu spät hält, landet unten und kommt mit Q wieder auf die Plattform.
- **A und D** · [Lateral.inl](../Source/SpielPrototyp/Tests/Lateral.inl) prüft 21 Schritte bei 60 Hz aus dem Stand, bei 625 und bei 1170,9 cm/s. A, D, W+A und W+D erreichen jeweils über 65 cm seitlich, diagonal zusätzlich über 50 cm vorwärts. In Traverse, Jagdreferenz und Training bestehen alle 36 Varianten. Jagdreferenz und Training liefern dieselben Werte. Beim schnellen diagonalen Anlauf vor dem ersten Absatz misst Traverse 320,7 cm vorwärts und 262,9 cm seitlich, die beiden Vergleichswelten 336,9 und 263,5 cm. Links und rechts sind spiegelgleich. Die Ursache des früher gemeldeten Aussetzers an einer realen Tastatur ist offen.
- **Referenz** · 36 Läufe auf Entry mit ausdrücklichem Referenzmodus erfüllen die Funktionsprüfungen und enthalten jeweils die erwartete Zeile der aus gameplay-1.6 übernommenen Referenz15.txt. Dazu kommen drei Läufe auf Integration16 mit jeweils 8191, zwei Ankern und passender Rate. Diese Koordinaten gelten nur für die Vergleichskarten. Die Serie lief vor der letzten Änderung an Aufnahme und Frontaltest. Alle drei Traverse-Läufe wurden danach wiederholt.
- **Kompilierung und Start** · Der portable C++-Test besteht mit 17.220 Wandabsprüngen, 181 Winkeln und 45,045 km/h nach einer Sekunde. Win64 Development für Editor und Spiel erfolgreich. Start_Windows.cmd -Starttest lädt Traverse mit genau einem Habitat und deaktivierter Referenzwelt. Menüprüfung 7, Regler, Audioassets und Schleife jeweils 1. Vier parallele Referenzläufe meldeten zeitweise leere Audiopuffer bei MoonBird, MoonBow, MoonFauna und MoonMenu. Der einzelne Starttest blieb ohne diese Meldung.

## Projekt und Werkzeuge

Unreal 5.9.0, MSVC 14.44, SDK 10.0.26100.0, Ryzen 7 5700X, RTX 3070. Der Build meldet fehlende Visual-Studio-Editorintegration und eine fehlende ToolsetRegistry-Abhängigkeitsangabe im Engine-Plugin Fab. Beide Ziele kompilieren. Blender MCP wurde geprüft. Für den Film lief Blender 5.3.1 lokal im Hintergrund. Eine aktive Unreal-MCP-Verbindung stand hier nicht zur Verfügung. Die einmalige Anlage und das erneute Laden liefen über die Python-Schnittstelle des Unreal Editors mit Projekt- und Kartenprüfung. Keine Installation.

[VerifyTraverse.py](../Tools/VerifyTraverse.py) hat in einem frischen Prozess 203 statische Objekte, acht Schilder, vier Anker, ein Habitat, die Lichtquellen und die Materialzuweisungen geprüft. Die gespeicherte Karte wird direkt geladen. Figuren, Ausrüstung, Pendel und Effekte sind die temporäre Laufzeitdarstellung. Der alte Wald erscheint nur mit ausdrücklicher Vergleichsauswahl. [Herkunft der Inhalte](Assets.md).

## Wiederholen mit PowerShell 7 im Projektordner

```powershell
.\Tests\Motion.cmd
.\Start_Windows.cmd -BuildOnly
$ue = "$env:USERPROFILE\Epic Games\UE_5.9\Engine"
& "$ue\Build\BatchFiles\Build.bat" Mondhain_V1 Win64 Development "-Project=$PWD\Mondhain_V1.uproject" -WaitMutex
& "$ue\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\Mondhain_V1.uproject" -run=pythonscript "-script=$PWD\Tools\VerifyTraverse.py" -nullrhi -unattended -NoSound -nop4
.\Tests\Serie.ps1 -Prefix P1 -Parallelism 1
foreach ($test in 'SideMap','SideTraining','SideReference') {
    .\Tests\Replay.ps1 $test 60 -Prefix Proof
}
.\Tests\Replay.ps1 TraverseTest 30 -Prefix Proof -Film
.\Tests\Replay.ps1 TraverseTest 60 -Prefix Proof
.\Tests\Replay.ps1 TraverseTest 120 -Prefix Proof
.\Tests\Report.ps1
.\Start_Windows.cmd -Starttest
```

Der Bericht aktualisiert die beiden Ergebnisdateien. Optional nach dem Filmlauf mit Blender im Hintergrund neu kodieren. Das ersetzt die vorhandene Aufnahme.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 -P Tools/Film.py
```

## Rücksprung und Abnahme

Der lokale Tag `basis-1.6` markiert die Übernahme vor dem Kartenbau. `phase-1-traverse` markiert diese spielbare Fassung. Mit `git switch -c probe-traverse phase-1-traverse` lässt sie sich bei sauberem Arbeitsverzeichnis als eigener Zweig öffnen. Die früheren Projekte bleiben davon unabhängig.

Bitte am eigenen Gerät vor allem das Einlenken, das Griffzeitfenster und den Schwung nach der Landung vergleichen. Für die spätere Waldstrecke bleiben die Astwechsel bei mehreren Tempostufen, Sicht und Eingabeverzögerung sowie die Leistungsmessung im freien Spiel offen. Die festen Simulationsraten sind keine FPS-Messung. Ein eigenständig verpacktes Spiel mit Cook wurde in dieser Phase noch nicht erstellt.
