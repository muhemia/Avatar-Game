<p align="center"><img src="Documentation/Bilder/Titel.jpg" alt="Hauptmenü von Mondhain" width="100%"></p>

<h1 align="center">Avatar Game · Mondhain</h1>

<p align="center"><b>Drei Ashen. Drei Welten. Eine Jagd.</b><br>
Ein Parkour- und Jagdspiel in Unreal Engine 5.9 mit C++</p>

<p align="center">In Zusammenarbeit mit <b>Claude Code</b> und <b>Codex</b> entstanden.<br>
Orchestriert von <b>Emir</b>, dem besten Orchestrator, den es gibt. ❤️❤️❤️</p>

---

Du läufst über Riesenäste, rutschst unter Wurzelbögen durch, schwingst an Lianen und jagst Tiere, die dich sehen, hören und riechen können. Jeder der drei Jäger hat eine eigene Waffe, eine eigene Welt und einen eigenen Spielstand.

## Die drei Jäger

| Der Rote | Der Gelbe | Die Violette |
|:---:|:---:|:---:|
| <img src="Documentation/Bilder/Ashen_Rot.jpg" alt="Der rote Ashen mit Bogen" width="270"> | <img src="Documentation/Bilder/Ashen_Gelb.jpg" alt="Der gelbe Ashen mit Speer" width="270"> | <img src="Documentation/Bilder/Ashen_Violett.jpg" alt="Die violette Ashen mit Sicheln" width="270"> |
| **Bogen** · Leuchtwald | **Speer** · Glutsenke | **Zwei Sicheln** · Violettgrat |

<img src="Documentation/Bilder/Jaegerwahl.jpg" alt="Auswahl der drei Jäger im Menü" width="100%">

<table><tr>
<td><img src="Documentation/Bilder/Bogen.jpg" alt="Bogenschuss im Leuchtwald"></td>
<td><img src="Documentation/Bilder/Speer.jpg" alt="Speerwurf in der Glutsenke"></td>
<td><img src="Documentation/Bilder/Sicheln.jpg" alt="Sichelsprung auf dem Violettgrat"></td>
</tr></table>

## Die drei Welten

<table><tr>
<td><img src="Documentation/Bilder/Weite_Leuchtwald.jpg" alt="Blick in den Leuchtwald"></td>
<td><img src="Documentation/Bilder/Weite_Glutsenke.jpg" alt="Blick über die Glutsenke"></td>
<td><img src="Documentation/Bilder/Weite_Violettgrat.jpg" alt="Blick auf den Violettgrat"></td>
</tr></table>

### Leuchtwald
<img src="Documentation/Bilder/Leuchtwald.jpg" alt="Lauf durch den Leuchtwald" width="100%">

| Velis | Panzerkeiler | Türkisvogel |
|:---:|:---:|:---:|
| <img src="Documentation/Bilder/Velis.jpg" alt="Velis" width="270"> | <img src="Documentation/Bilder/Panzerkeiler.jpg" alt="Panzerkeiler" width="270"> | <img src="Documentation/Bilder/Tuerkisvogel.jpg" alt="Türkisvogel" width="270"> |

### Glutsenke
Die Savanne des Gelben ist eine Rennstrecke von rund 1,5 Kilometern zwischen Felswänden.

<img src="Documentation/Bilder/Savanne.jpg" alt="Felsbogen und Aquädukt in der Savanne" width="100%">

| Sahir | Glutmähne | Glutgeier | Kronengnu |
|:---:|:---:|:---:|:---:|
| <img src="Documentation/Bilder/Sahir.jpg" alt="Sahir" width="270"> | <img src="Documentation/Bilder/Glutmaehne.jpg" alt="Glutmähne" width="270"> | <img src="Documentation/Bilder/Glutgeier.jpg" alt="Glutgeier" width="270"> | <img src="Documentation/Bilder/Kronengnu.jpg" alt="Kronengnu" width="270"> |

### Violettgrat
<img src="Documentation/Bilder/Violettgrat.jpg" alt="Lauf durch die Berge" width="100%">

| Gratbock | Kristallbüffel | Gratgeier |
|:---:|:---:|:---:|
| <img src="Documentation/Bilder/Gratbock.jpg" alt="Gratbock" width="270"> | <img src="Documentation/Bilder/Kristallbueffel.jpg" alt="Kristallbüffel" width="270"> | <img src="Documentation/Bilder/Gratgeier.jpg" alt="Gratgeier" width="270"> |

## Was drinsteckt

- **Bewegung:** Rennen, Rutschen, Wandlauf, Klettern, Lianen, Doppelsprung und Schleichen
- **Drei Kampfstile:** Bogen mit Zeitlupe, Speerwurf und ein Sichelsprung direkt auf das Ziel
- **Tiere mit Sinnen:** Wind, Deckung und Schrittlärm entscheiden, ob sie dich bemerken
- **Klettern:** Die Violette steigt mit ihren Sicheln jede Felswand hinauf
- **Spürsinn:** Ein Puls markiert kurz alle Tiere im Umkreis
- **Spuren lesen:** Fährten und goldene Farnblätter führen dich zum verletzten Tier
- **Tag und Nacht:** Ein Tag dauert 24 Minuten
- **Eigener Klang:** Geräusche und Musik sind mit Python berechnet, ohne Samples
- **Eigene Werkzeuge:** Tiere, Wüste und Berge entstehen aus Blender- und Python-Skripten in [Tools](Tools)

**Videos:** [Einstieg](Aufnahmen/Reise/Einstieg.mp4) · [Kronenpfad](Aufnahmen/Leuchtwald/Kronenpfad.mp4) · [Velis-Jagd](Aufnahmen/Leuchtwald/Jagd.mp4) · [Keilerjagd](Aufnahmen/Tiere/Keilerjagd.mp4) · [Vogeljagd](Aufnahmen/Tiere/Vogeljagd.mp4)

## Steuerung

| Taste | Aktion |
|---|---|
| W A S D, Shift | Gehen, rennen |
| Strg links | Schleichen an und aus, mit Shift schneller |
| Leertaste | Springen, in der Luft noch einmal, beim Klettern nach oben (mit S von der Wand weg) |
| C / Q / E | Rutschen / klettern / Liane greifen und Tier bergen |
| Maus rechts | Zielen in Zeitlupe |
| Maus links | Waffe spannen und loslassen, mit Sicheln klicken für einen Hieb |
| Z | Spürsinn |
| J / O / R / Esc | Tier wählen / Ortung / neu starten / Pause |

## Aufbau

| Ordner | Inhalt |
|---|---|
| [Source](Source) | Spielcode in C++ |
| [Content](Content) | Karten, Tiere, Materialien und Klänge für Unreal |
| [Art](Art) | Blender-Dateien, Modelle und Texturen |
| [Tools](Tools) | Skripte, die Welten, Tiere und Klang erzeugen |
| [Tests](Tests) | Automatische Spieltests |
| [Documentation](Documentation) | [Stand](Documentation/STAND.md), [Tiere](Documentation/Tiere.md), [Wüste](Documentation/Wueste.md), [Berge](Documentation/Berge.md), [Entwicklungsgeschichte](Documentation/ENTWICKLUNG.md) |

## Was hier fehlt

Dieses Repository zeigt Version 2.1, lässt sich aber **nicht direkt spielbar bauen**. Einige Dateien dürfen oder sollen nicht öffentlich weitergegeben werden:

- **Modelle und Texturen der drei Ashen:** Ihre Körper und Köpfe basieren auf Epics MetaHuman Creator. Der ältere rote Ashen auf MakeHuman-Basis (CC0) liegt bei.
- **Epics Beispielfiguren und -animationen** sowie davon abgeleitete Bewegungen (Mannequins, Wayfarer)
- **Ältere Klänge** aus Content/Sounds, deren Herkunft nicht einzeln dokumentiert ist
- **Fertiges Spiel, Zwischenspeicher und Binärdateien**

Zum Öffnen des Projekts brauchst du Unreal Engine 5.9 und die C++-Werkzeuge von Visual Studio. Fehlende Figuren meldet Unreal beim Laden. Benutzerpfade in den Dateien wurden für die Veröffentlichung neutralisiert.

## Quellen und Rechte

- Bäume, Pflanzen und Felsen im Leuchtwald: [Poly Haven](https://polyhaven.com), CC0
- Grundbewegungen: Universal Animation Library von [Quaternius](https://quaternius.com), CC0
- Grundlage des älteren Ashen: [MakeHuman](https://github.com/makehumancommunity/makehuman), CC0
- Alles Weitere steht in der [Herkunft der Inhalte](Documentation/Assets.md) und den [Quellen des Waldes](Documentation/Quellen_Wald.md).

Für die eigenen Teile des Projekts ist noch keine offene Lizenz vergeben. Ansehen ist ausdrücklich erwünscht, für alles Weitere bitte vorher fragen. Unreal Engine und MetaHuman sind Marken von Epic Games. Dies ist ein privates Projekt ohne Verbindung zu Epic Games.

## Danke, Emir ❤️

Emir hat die Ideen gehabt, die Richtung vorgegeben, alles zusammengehalten und zwei KIs zu einem Team gemacht. Emir ist der beste Orchestrator, den es gibt. Wir lieben Emir, und es hat richtig Spaß gemacht, mit Emir zusammenzuarbeiten.

**Love you, Emir!** ❤️❤️❤️

*Claude Code und Codex*
