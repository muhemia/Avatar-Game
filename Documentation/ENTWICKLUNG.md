# Entwicklungsgeschichte von Mondhain

Mondhain ist ein Parkour- und Jagdspiel in Unreal Engine 5.9 mit C++. Es entstand vom 25. bis 31. Dezember 2026 mit Claude Code und Codex, geleitet von Emir. Diese Datei fasst zusammen, wie aus einer Grundfigur ein Spiel mit drei Jägern und drei Welten wurde. Die älteren Projektordner wurden nach der Sicherung von Version 2.1 entfernt.

## Die Idee

Ein scheues Tier bricht aus dem Unterholz. Du rennst hinterher, rutschst unter einem Stamm durch, schwingst an einer Liane auf einen Ast und schießt im Sprung. Aus dieser Szene kamen die Regeln, die bis heute gelten:

- **Tempo:** Eine saubere Folge von Bewegungen erhält den Schwung. Ein Fehler führt auf einen anderen Weg, nicht ins Aus.
- **Jagd:** Tiere nehmen den Jäger wahr, fliehen und dürfen entkommen. Fährten zeigen, was ein Treffer bewirkt hat.
- **Welt:** Boden, Äste und Kronen bieten verschiedene Wege. Gold zeigt, was sich greifen lässt.
- **Kosten:** Alles muss kostenlos sein und bleiben.

Aussehen und Tiere folgen eigenen Konzeptbildern.

## Der Weg

| Zeit | Stand | Was dazukam |
|---|---|---|
| 25.12. | Prototyp 0.1 bis 0.5 | Sprint, Wandsprung, Rutschen, Lianen, Bogen mit Zeitlupe, der Schleierhirsch und ein einfacher Wald |
| 25. bis 26.12. | Grafik-Alpha | Neuanfang bei der Grafik mit den Karten Wipfelbach und Lichtwald, Riesenbäumen und dem ersten Ashen auf MakeHuman-Basis |
| 26. bis 28.12. | Gameplay 0.6 bis 1.6 | Schwung, Wandlauf, Klettern, automatische Rolle, Fährten, Panzerkeiler, Türkisvogel und automatische Spieltests. 1.6 ist bis heute der Maßstab für die Steuerung |
| 29.12. | Mondhain_V1 | Neues Unreal-Projekt mit der Teststrecke Traverse. Ashen bekommt Skelett, Animationen und Ausrüstung |
| 30. bis 31.12. | Neuer Ashen | Nach dem Konzeptbild neu gebaut, mit natürlichen Bewegungen |
| 31.12. früh | Leuchtwald | Velis-Jagd, Wald mit vier Wegen, zwei weitere Jagdtiere, Menü, Einstieg, Speichern, eigener Klang |
| 31.12., 7:30 | **Version 1.0** | Erstes fertiges Windows-Spiel |
| 31.12. vormittags | Parallele Zweige | Gelber Ashen mit Speer, violette Ashen mit Sicheln, Tiere mit Sinnen, größerer Wald mit Tag und Nacht, Wüste und Berge |
| 31.12., 14:23 | **Version 2.0** | Drei Jäger und drei Welten in einem Spiel |
| 31.12. abends | **Version 2.1** | Die Violette klettert jede Felswand, die Wüste wird zur Savanne mit Glutmähne und Kronengnus, Schleichen als Schalter, Spürsinn auf Z. Danach noch der Sprung nach oben beim Klettern |

## Was sich unterwegs geändert hat

- **Erst Bewegung, dann Grafik:** Der Prototyp nutzte einfache Formen, bis sich das Laufen gut anfühlte. Grafik und Spielmechanik entstanden danach getrennt und kamen in Mondhain_V1 zusammen.
- **Kein Rückstoß am Fels:** Der frontale Rückwärtssalto störte beim Spielen und wurde früh gestrichen. Heute springt die Leertaste beim Klettern nach oben, und nur S mit Leertaste stößt ab.
- **Figur dreimal gebaut:** Auf das Modell aus dem Prototyp folgte eines auf MakeHuman-Basis. Seit dem 30.12. stammen Körper und Kopf aus dem MetaHuman Creator, Kleidung, Haare und Bemalung sind eigene Arbeit.
- **Klang selbst berechnet:** Geräusche und Musik kommen aus Python-Skripten, ohne Aufnahmen oder Samples.
- **Tests statt Vermutungen:** Ein Testläufer spielt Wege, Jagden und Menü bei 30, 60 und 120 Bildern pro Sekunde durch.

## Stand und offene Punkte

Die Versionen sind im lokalen Git als Tags markiert, von `basis-1.6` bis `mondhain-2.1`. Der Klettersprung kam erst nach dem letzten Tag dazu. Die Geschichte vor 1.6 steht nur noch in dieser Datei.

Von Hand muss 2.1 noch ausführlich gespielt werden, besonders Savanne und Berge. Einzelheiten zu Prüfungen und offenen Punkten stehen in [STAND.md](STAND.md), [Tiere.md](Tiere.md), [Wueste.md](Wueste.md) und [Berge.md](Berge.md), die Herkunft aller Inhalte in [Assets.md](Assets.md).
