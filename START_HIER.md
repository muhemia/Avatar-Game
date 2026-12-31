# Mondhain · Leuchtwald

> Arbeitskopie mit dem neuen Ashen. [Aktueller Stand, Videos und Prüfungen](Documentation/STAND.md)

**Fertiges Spiel:** Im Ordner Windows/Mondhain die Datei **Mondhain.exe** doppelklicken. Aus dem Projekt heraus geht es auch: **[Start_Windows.cmd](Start_Windows.cmd)** öffnet das Hauptmenü. **Spiel beginnen** zeigt eine kurze Szene und führt dich dann Schritt für Schritt durch Laufen, Rutschen, Springen, Wandlauf, Liane, Klettern und Bogen. Danach warten Velis, Panzerkeiler und Türkisvogel. Gespeichert wird von selbst, **Weiterspielen** bringt dich zurück. Beim allerersten Start sind Bäume und Boden einige Minuten grau, bis die Shader fertig sind.

Esc öffnet die Pause. Dort kannst du den Einstieg überspringen, die Lautstärken ändern und auf Vollbild stellen. Nach einem Sturz im Einstieg bringt dich R an die letzte Stelle zurück.

**Drei Jäger:** **Spiel beginnen** oder **Jäger wählen** zeigt den Roten mit Bogen, den Gelben mit Speer und die Violette mit zwei Sicheln. Jeder hat eine eigene Reise mit eigenem Spielstand. Die Violette klickst du für einen Hieb kurz links. Hältst du links und lässt los, springt sie das markierte Tier an.

**Bewegen:** Ohne Shift gehst du, mit Shift rennst du, Strg links schaltet Schleichen an und aus, mit Shift schleichst du schneller. Z ist der Spürsinn: er markiert kurz alle Tiere im Umkreis. C ist zum Rutschen.

**Erste Jagd:** Velis grast rechts vor dir am Bach. Mit rechts fokussieren, mit links spannen und loslassen. Danach flieht er auf einer großen Runde durchs Tal. Folge dem Blut und den goldenen Farnblättern oder nimm die Astwege darüber und schneide ihm den Weg ab. Neben dem gefallenen Tier E drücken.

**Erster Weg:** Geradeaus führt ein bemooster Stamm nach oben. Mit W und Shift hinauf, mit C unter dem Wurzelbogen durchrutschen, an der Kante springen, an der Holzwand weiterlaufen, dann E für die Liane. Am großen Stumpf bringt dich Q auf den Hochweg. Fällst du herunter, landest du auf dem Waldboden und kommst über Rampen, Pilze und Stümpfe wieder hoch.

[Kronenpfad ansehen](Aufnahmen/Leuchtwald/Kronenpfad.mp4) · [Jagd ansehen](Aufnahmen/Leuchtwald/Jagd.mp4)

# Teststrecke Traverse

`Start_Windows.cmd -Traverse` öffnet die alte Messstrecke.

**[Start_Windows.cmd](Start_Windows.cmd)** öffnet die spielbare Messstrecke in Unreal Engine 5.9. Beim ersten Start prüft der Starter den Editor-Build. Sobald du Ashen siehst, ins Spielfenster klicken. H zeigt die Tasten, T die Messwerte, Esc pausiert und Alt + F4 schließt das Fenster.

[Laufprobe · 6,6 s](Aufnahmen/Ashen/Laufprobe.mp4) · [Ashen · Revision 2](Documentation/Ashen/Revision2/README.md) · [Spielprobe ansehen · 23,4 s](Aufnahmen/Ashen/Ashen.mp4) · [Porträt](Aufnahmen/Ashen/Portraet.png) · [Bogen](Aufnahmen/Ashen/Auszug.png) · [Griff](Aufnahmen/Ashen/Bogenhand.png) · [Zughand](Aufnahmen/Ashen/Zughand.png)

[Start](Aufnahmen/Ashen/Start.png) · [Aufstieg](Aufnahmen/Ashen/Aufstieg.png) · [Wandlauf](Aufnahmen/Ashen/Laufwand.png) · [Liane](Aufnahmen/Ashen/Griff.png) · [Flugschuss](Aufnahmen/Ashen/Flugschuss.png) · [Rutschen](Aufnahmen/Ashen/Slide.png)

## Die erste Minute

**Geradeaus** führt eine zusammenhängende Linie über die nummerierten Stationen. Du steuerst Ashen aus Phase 2. Velis hat sein endgültiges Modell, Keiler und Vogel behalten die Testmodelle der ersten Phase.

1. **Aufstieg** · Mit W und Shift anlaufen. Kurz vor dem türkisfarbenen Absatz Q antippen. W halten, bis Ashen oben steht. Auch direkt am Absatz kannst du mit Q einsteigen.
2. **Laufwand** · In der Mitte bleiben. Am gelben Querstreifen springen. W und Shift parallel zur hellen Wand halten. Zum ersten Versuch reicht der Wandlauf ohne zweiten Absprung.
3. **Liane** · E schon im Anflug halten. Sobald du nach vorn schwingst und gerade wieder aufsteigst, mit der Leertaste abspringen und E lösen. Für einen Flugschuss rechts fokussieren, links spannen und links loslassen. Dann rechts lösen.
4. **Landung** · W und Shift weiter halten. Kurz vor dem dunklen Tor C antippen. Hinter dem goldenen Zielstreifen kannst du frei weiterlaufen. Bei einem verpassten Griff unten bis an die nächste Kante laufen und mit Q und W wieder hochziehen.

**Links** liegt die Linie mit drei Lianen. Weiter links führt die lange Sprintbahn geradeaus. Die Querstriche liegen zehn Meter auseinander. A und D steuern seitlich. M wechselt zwischen Dynamisch, Schwer und Direkt. Lasse Shift los und halte W, um das Tempo weiterzutragen. Löse alle Richtungstasten zum Bremsen.

**Rechts** steht Velis. Drehe dich am Start leicht nach rechts, ziele mit rechts und spanne mit links. Lass links für den Schuss los. Nach einem Brusttreffer flieht er meist noch weit. Folge dem Blut und den goldenen Farnblättern an seinen Hufabdrücken und schieße ein zweites Mal. Neben dem gefallenen Tier drückst du E zum Bergen. [Die Jagd im Film](Aufnahmen/Velis/Jagd.mp4) J wechselt das beobachtete Tier, O die Ortung. F beginnt die Verfolgung, R setzt den Lauf zurück. B wechselt in dieser Testkarte zum einfachen Vergleichskörper und zurück.

## Bearbeiten

[Mondhain_V1.uproject](Mondhain_V1.uproject) öffnet [Traverse](Content/Maps/Traverse.umap). Im Outliner unter Gameplay das Habitat oder einen Griff auswählen und F drücken. Die sichtbaren Plattformen, Torbögen, Beschriftungen, Materialien und die Beleuchtung sind im Editor gespeichert. Das Habitat verweist unter Hunter auf BP_Ashen. Mesh, Materialien, Rigs und Animationen liegen im Inhaltsbrowser unter /Game/Characters/Ashen. Die [Blender-Datei](Art/Ashen/Ashen.blend) enthält das bearbeitbare Modell. Der GameMode setzt Ashen und die Tiere ins Level und verwaltet schwingende Seile sowie Effekte. Der bisherige Modulname SpielPrototyp hält die Klassenpfade des Vergleichslabors gültig. Zum Spielen ist die alte Projektkopie nicht erforderlich.

Bei einem gesperrten Build den Editor dieses Projekts schließen. Die Diagnose steht in Build-Windows.log. Der Starter verwendet UnrealEditor im Spielmodus und erfordert die lokale 5.9-Installation und C++-Build-Werkzeuge.

[Ashen und aktuelle Prüfungen](Documentation/Ashen/README.md) · [Prüfbericht Phase 1](Documentation/Tests.md) · [Herkunft der Assets](Documentation/Assets.md) · [Spezifikation](Vorlagen/Spiel_v_alpha/Phase_0/START_HIER.md) · [Technische Regeln](AGENTS.md)
