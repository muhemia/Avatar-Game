# Ashen · Revision 2

**[Laufprobe in Echtzeit](../../../Aufnahmen/Ashen/Laufprobe.mp4) · [Parkour und Flugschuss](../../../Aufnahmen/Ashen/Ashen.mp4) · [Spielen](../../../Start_Windows.cmd) · [Blender](../../../Art/Ashen/Ashen.blend)**

Arbeitsstand vom 29.12.2026. Nur Ashen auf Traverse. Das ursprüngliche Modell und die vorherigen Aufnahmen sind mit dem lokalen Git-Tag `ashen-phase2-v1` erreichbar. Der neue Stand liegt unter `ashen-phase2-v2`. Es wurden nur vorhandene Werkzeuge und eigene oder bereits im Projekt dokumentierte Inhalte verwendet. Keine neuen Käufe, Konten oder Installationen.

## Was an der ersten Fassung nicht gestimmt hat

Der erste Grifftest verglich die Handfläche mit einem aus derselben Position platzierten Bogen. Der gemessene Nullabstand sagte nichts darüber aus, ob der Pfeil die Finger durchdrang. Die Laufbewegung übernahm den Takt des Prototyps und zog den laufenden Körper auch im Sprint sehr gleichförmig über die Füße. Der damalige Streckentest prüfte das Erreichen der Stationen. Diese beiden Lücken sind der Grund für die neuen Nahansichten und Bewegungsmessungen.

## Lauf und Sprint

[Seitlicher Lauf](../../../Aufnahmen/Ashen/Lauf.png) · [Sprint](../../../Aufnahmen/Ashen/Sprint.png) · [Rückenansicht](../../../Aufnahmen/Ashen/Ruecken.png)

Ashens eigene Schrittfolge liegt in [AshenLocomotion.inl](../../../Source/SpielPrototyp/AshenLocomotion.inl). In der Stützphase bewegt sich der Fuß um die zurückgelegte Strecke relativ zum Körper nach hinten. Danach rollen die Zehen ab. Die Ferse schwingt zum Gesäß, das Knie zieht vor und der Fuß setzt zum nächsten Schritt auf. Die Hüfte sinkt bei Belastung. Schultern und Becken drehen gegeneinander. Die Arme beugen sich je nach Bewegungsphase, der Unterarm folgt dem Ellbogen mit kurzem Versatz. Beim Antritt neigt sich der Körper nach vorn. Die Laufgeschwindigkeit und die Physikregeln des Projekts bleiben erhalten.

Die beiden Clips `AS_Ashen_Jog` und `AS_Ashen_Run` stammen aus getrennten Abschnitten der flachen Sprintbahn mit den tatsächlichen Eingaben W und Shift. Der [Animationsknoten](../../../Source/SpielPrototyp/AnimNode_Ashen.cpp) mischt die Armbewegungen passend zum aktuellen Schritt und Tempo. Die Beinziele bleiben an die tatsächliche Strecke gebunden. Beim Griff, Schuss, Klettern oder Springen haben die jeweiligen Kontaktziele Vorrang. Beim Aufzeichnen der Rohdaten bleibt die Clipmischung aus, damit der vorherige Clip die Neufassung nicht beeinflusst.

### Vergleich mit anderen Spielen

Für die Analyse dienten die [Parkour-Beispiele von Ubisoft zu Assassin’s Creed Shadows](https://www.ubisoft.com/en-us/game/assassins-creed/news/4TA6gKaTvtOC1mOjZIxCZd/assassins-creed-shadows-parkour-system-overview) und die [Laufansicht aus Tomb Raider](https://www.youtube.com/watch?v=KvFV_bXMfjA) als visuelle Referenzen für Antritt, Silhouette und Armschwung. Die Erläuterungen von [Jonathan Colin zu Horizon Zero Dawn](https://80.lv/articles/animation-details-in-character-movements) waren besonders hilfreich für die Trennung von Oberkörper, Fußkontakt und Bogenführung. [Der Fachbeitrag über Uncharted 4](https://www.gameanim.com/2018/03/09/interactive-cinematics-in-uncharted-4/) beschreibt das Zusammenspiel von Animationsebenen und gezielten Handkontakten. Für Ashen wurden eigene Bewegungen erstellt. Inhalte anderer Spiele sind im Projekt nicht enthalten.

## Bogen und Ausrüstung

[Auszug](../../../Aufnahmen/Ashen/Auszug.png) · [Bogenhand außen](../../../Aufnahmen/Ashen/Bogenhand.png) · [Gegenwinkel](../../../Aufnahmen/Ashen/Gegenseite.png) · [Sehne und Zugfinger](../../../Aufnahmen/Ashen/Zughand.png) · [Flugschuss](../../../Aufnahmen/Ashen/Flugschuss.png)

Bogenhand, Griffmitte, Auflage und Nockpunkt haben verschiedene Positionen. Die Links-Rechts-Ausrichtung der Finger leitet sich aus der Handfläche und der Linie zwischen den Grundgelenken von Zeige- und kleinem Finger ab. Der Griffkern ist schmaler. Die obere Wicklung trägt die Auflage. Die Federn beginnen mit etwas Abstand zur Zughand. Der Ankerpunkt liegt seitlich am Gesicht. Die Schulterplatte bewegt sich mit dem rechten Oberarm nach oben. Änderungen an der optischen Position der Pfeilspitze können den Startpunkt des Schusses verschieben. Die Geschwindigkeits-, Zeitlupen-, Schwerkraft- und Trefferregeln sind unverändert.

Der [neue Grifftest](../../../Source/SpielPrototyp/Tests/AshenArrow.inl) misst den Abstand des Schafts von Griff und Fingerknochen, den Kontakt der Sehnenhälften am Nockpunkt und die Länge des Pfeils. Das sind Stichproben an Knochen. Für die sichtbaren Oberflächen sind die Nahaufnahmen aus entgegengesetzten Richtungen entscheidend.

## Gesicht, Stoff und Detailstufen

[Porträt](../../../Aufnahmen/Ashen/Portraet.png) · [Lidschluss](../../../Aufnahmen/Ashen/Blinzeln.png) · [Profil](../../../Aufnahmen/Ashen/Profil.png)

Die Ohren wurden direkt am bestehenden Kopfmodell gekürzt. Am äußersten Punkt reicht die Spitze jetzt etwa 4,4 cm über den Ansatz hinaus, vorher etwa 10,8 cm. Der obere Rand ist leicht angehoben, die innere Ohrfalte erhalten. Beide Gesichtsformen sind einzeln in Blender und auf dem Skeletal Mesh in Unreal verfügbar. `Blink` steuert den Lidschluss, `Focus` die Anspannung von Brauen und Augen beim Zielen. Die maximale Verschiebung wird beim Export getrennt gemessen, damit die Formen einander nicht überlagern.

Eine gedämpfte Feder steuert das Nachschwingen am Schal bei Beschleunigung, Bremsung und Landung. Die Schöße reagieren zusätzlich auf die Beine. Das ist eine vereinfachte Simulation an Knochen. Das Mesh hat drei Detailstufen mit unverändertem Skelett. Die beiden vereinfachten Stufen werden für die Kontrolle der Rück- und Profilansicht kurz im Aufnahmetest erzwungen. Im normalen Spiel wählt Unreal die Stufe nach Bildschirmgröße. Die Aufhellung bei der Laufprobe und den Modellaufnahmen gehört ebenfalls nur zur Prüfung.

## Prüfung

[45 Laufprotokolle](Ergebnisse.csv) · [Strecke und Bogen](Messwerte.txt) · [Schrittanalyse](Schritte.txt) · [Laden und Kontakte](Kontakte.txt)

Die Vergleichsserie umfasst 36 historische Abläufe und drei Laborläufe. In einem weiteren Durchlauf wurden die drei Seitensteuerungen und die drei Durchquerungen von Traverse gemessen. Die 39 Referenzläufe liefen vor dem letzten Export der Gesichtsausdrücke und dem Speichern der neuen Clips. Sie überprüfen die bestehenden Spielregeln. Die sechs Zusatzläufe, die Modellaufnahmen und die Sprintmessung verwenden die neu geladenen Assets.

Die [Schrittmessung](../../../Tests/Footwork.ps1) betrachtet die flache Bahn bei 60 festen Zeitschritten pro Sekunde. Für die Standphase wird der Längsversatz eines Fußballens zwischen zwei aufeinanderfolgenden Bildern gezählt, solange er in beiden Bildern auf Stützhöhe ist. Der Test wartet auf die fertige Skelettberechnung. Gemessen wird eine Knochenposition in Laufrichtung. Daraus lässt sich keine allgemeine Rutschfreiheit für Schuhsohlen, Steigungen, Kurven oder Landungen ableiten.

Die getrennten Prüfungen auf Traverse verwenden 30, 60 und 120 Simulationsschritte pro Sekunde. Diese Werte sind keine Messung der erzielten Bildrate. Bei der FBX-Übernahme meldete Unreal eine unvollständige Bindepose und wählte anschließend eine gültige Pose. Beim separaten Laden der gespeicherten Assets bestanden die Prüfungen für 77 Knochen, 17 Materialien, vier Ziele des Control Rig, drei Mesh-Stufen, beide Gesichtsausdrücke und alle zehn Clips. Die portable Bewegungsprüfung und die Win64-Development-Builds von Editor und Spiel bestanden.

| Abschnitt | Mitteltempo | Schritte pro Sekunde | Beckenhub | Maximaler Längsversatz pro Messpaar | Gegenarm vorne |
|---|---:|---:|---:|---:|---:|
| Lauf | 22,5 km/h | 3,19 | 6,67 cm | 0,06 cm | 4 von 4 |
| Sprint | 50,8 km/h | 4,35 | 8,87 cm | 0,07 cm | 5 von 5 |

Die Werte stammen aus 15 Messpaaren im Lauf und sieben im Sprint. Bei vollem Auszug liegen in der gemessenen Standpose 8,31 cm Höhenunterschied zwischen Griffmitte und Pfeilschaft. Beide Sehnenhälften treffen sich am Nockpunkt. In der Flugpose beträgt die Höhendifferenz rund 8,2 cm.

### Grenzen dieser Fassung

- Die eigens erstellte Laufbewegung ist eine erste Überarbeitung anhand von Bewegungsphasen und Gelenkzielen. Die übrigen Parkouraktionen basieren weiterhin auf der dynamischen Pose. Bei sehr schnellen Wechseln und eng geführtem Oberarm sind Überschneidungen zwischen Rüstung und Körper möglich.
- Die Gesichtsanimation deckt Augenlider und Brauen ab. Es gibt keine Sprachmimik. Der Schal verwendet eine Feder am Knochen. Für eine vollständige Stoffsimulation mit Eigenkollision fehlen noch ein Stoffnetz und Kollisionskörper.
- Die neue Laufprobe ist eine zeitlich exakt abgespielte Bildfolge. Die festen Simulationsraten und die beiden reduzierten Detailstufen ersetzen keinen Leistungstest auf einer fertigen Welt.
- Sechs parallel ausgeführte Referenztests protokollierten kurzzeitig leere Audiopuffer. Der separate Starttest mit Audioreglern, Assets und Wiedergabeschleife verlief ohne diese Meldung. Die beiden MP4-Aufnahmen sind absichtlich stumm.

### Erneut messen

Im Projektordner mit PowerShell 7. Für eine erneute Messung sind weder Modellimport noch erneute Clip-Erstellung erforderlich. Der Aufnahmemodus erstellt PNG-Dateien in Saved. Die beiden optionalen Blender-Aufrufe erzeugen die stummen Spielproben aus diesen Bildern.

```powershell
.\Tests\Motion.cmd
.\Start_Windows.cmd -Starttest
.\Tests\Serie.ps1 -Prefix R2 -Parallelism 1
.\Tests\AshenRoute.ps1 -Prefix R2Local -Film
.\Tests\Report.ps1 -Reference R2 -Local R2Local -Ashen
.\Tests\Ashen.ps1 -Width 1920 -Height 1080
.\Tests\AshenRun.ps1
.\Tests\Footwork.ps1
.\Tests\AshenSide.ps1
.\Tests\AshenShots.ps1
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Ashen/Film.py -- --lane
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Ashen/Film.py
```

[Verify.py](../../../Tools/Ashen/Verify.py) prüft in einem Unreal-Editor-Prozess die gespeicherte Figur. [AshenRecord.ps1](../../../Tests/AshenRecord.ps1) zeichnet die Rohdaten der drei Bewegungsstudien auf. [Motion.py](../../../Tools/Ashen/Motion.py) schützt gespeicherte Clips vor versehentlicher Neuanlage. Das explizite Kommandozeilenargument `-RefreshAshenClips` ersetzt die zehn Clips mit den aufgezeichneten Posen und verbindet Idle, Jog und Run im Animationsgraphen. Zuvor manuelle Änderungen sichern und gleichzeitig laufende Tests beenden.
