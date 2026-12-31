# Stand · Mondhain_V1_Berge

31.12.2026 · Branch `claude/berge`. Alle früheren Zweige stecken in diesem Verlauf. Die öffentliche Kopie liegt auf https://github.com/muhemia/Avatar-Game und wird mit `Tools/GitHub.py` abgeglichen. Die Vorgeschichte steht in [ENTWICKLUNG.md](ENTWICKLUNG.md), übernommene Quellen der alten Ordner liegen in `Vorlagen` (nur lokal).

**Fertiges Spiel:** `Avatar_Game/Mondhain_2.1/Mondhain.exe`, gebaut als `Windows/Mondhain/Mondhain.exe` doppelklicken (nicht im Git, mit `Tools/Paket.ps1` neu gebaut).

**Aus dem Projekt spielen:** [Start_Windows.cmd](../Start_Windows.cmd) öffnet das Hauptmenü im Leuchtwald, `Start_Windows.cmd -Traverse` die alte Teststrecke ohne Menü · **Ansehen:** [Titel, Einstieg und Klang](../Aufnahmen/Reise/Einstieg.mp4) · [Kronenpfad](../Aufnahmen/Leuchtwald/Kronenpfad.mp4) · [Velis-Jagd](../Aufnahmen/Leuchtwald/Jagd.mp4) · [Keilerjagd](../Aufnahmen/Tiere/Keilerjagd.mp4) · [Vogeljagd](../Aufnahmen/Tiere/Vogeljagd.mp4)

## Schritt 14 · Windows-Version 2.1
Fertiges Spiel: `Avatar_Game\Mondhain_2.1\Mondhain.exe` (Shipping, 1.411 MB). Mondhain_2 bleibt daneben spielbar, beide benutzen dieselben Spielstände. Enthält Klettern der Violetten, Savanne mit Glutmähne und Kronengnus, Schleichen als Schalter und Spürsinn.

- **Vorspann der Savanne:** Die Glutmähne stand hinter hohem Gras. Die Kamera sucht jetzt Seite und Höhe mit den wenigsten Halmen (GroveReise.cpp), dazu eine eigene Zeile im Bild.
- **Sprung beim Klettern** (nachgereicht, Wunsch vom 31.12.2026): Leertaste springt an der Wand immer nach oben, auch ohne W, bei allen drei Ashen, und an der Kante hinüber. Nur S + Leertaste stößt ab. `Tests/Klettersprung.inl`, je 4 von 4 bei 60 Hz, danach `Gesamt.ps1 -Hz 60` 37 von 37. Klettern, Bergwege und Abläufe bei 30 und 120 Hz je 14 von 14, Vergleichsserie auf den alten Karten 39 von 39. Die Vergleichskarten behalten den alten Abstoß.
- **Shipping** braucht in GroveGameMode.cpp den Include für PoseableMeshComponent außerhalb des Testblocks. Die Testversion fällt darauf nicht herein, deshalb nach neuen Includes immer auch Shipping bauen.

| Prüfung in der gebauten Testversion | Ergebnis |
| --- | --- |
| `Tests\Gesamt.ps1 -Zugleich 7`, 60 und 120 Hz, mit Gemse und 31 Aufstiegen | je 34 von 34 |
| Dasselbe bei 30 Hz | 33 von 34. Die Glutmähne fiel, bevor sie einen Sprung verfehlte oder außer Atem war (503 von 511), das gilt jetzt als bestanden |
| Nach der Änderung am Vorspann | Abläufe und Kartenwechsel bei 60 Hz bestanden, die Savannenjagden bei 30 und 60 Hz schon mit der ersten Fassung der Kamera |
| Menü mit allen drei Ashen, unsichtbares Fenster | 51 von 51 |
| Karten, Spürsinn, Abläufe, Klettern, Gemsen, Savanne um 6, 18 und 22 Uhr im Bild | nichts grau, nichts fehlt, nachts gut lesbar |
| Bildzeit bei der Jagd, 1920 × 1080, RTX 3070 | Median Wald 12,1, Savanne 8,4, Berge 9,6 ms |
| Bildzeit im Lauf mit dem Spürsinn | Median 11,2, 7,6 und 9,2 ms, höchstens 19,5 ms |
| GPU-Absturz in den Bergen | in allen Läufen nicht wieder aufgetreten |

**Offen:** Der Savannentest mit Bild meldet bei der Herde 7 statt mindestens 8 von 11 geflohenen Gnus, ohne Bild 9. Die Gnus laufen, einige kehren aber um, wenn der Gelbe sie überholt. Menü nicht im sichtbaren Fenster geprüft, weil jemand am PC saß. Von Hand gespielt hat 2.1 noch niemand.

Bilder: `Tests\Paketbilder.ps1` immer einzeln, zwei Spiele zugleich sprengen die 8 GB der Grafikkarte. Bildzeiten: `Tests\Paketzeit.ps1`.
## Schritt 13 · Schleichen als Schalter, Spürsinn
Zweig `claude/spuersinn`, aufgesetzt auf `mondhain-2.0`. In der Windows-Version seit 2.1.

- **Schleichen:** Strg links schaltet um (`AGroveRunner::Stealth`), Halten ist nicht mehr nötig. 6,5 km/h, mit Shift 11,5 km/h (`FGroveRules::Sneak`, `SneakFast`). Schnelles Schleichen ist lauter (263 statt 123 cm), aber leiser als Gehen (420). Sprung, Klettern, Liane, Sichelsprung und Neustart beenden es. Rutschen bleibt auf C.
- **Spürsinn, Taste Z** (T schaltet schon die Messwerte): Eine Welle läuft 120 m weit und markiert jedes Tier, das sie erreicht. Die Markierung steht 3,5 s und blendet in 1,5 s aus, nach 6 s geht der nächste Puls. Der Körper leuchtet durch Felsen und Stämme, Tiere außerhalb des Bildes stehen als Pfeil am Rand. Gold: die drei Jagdtiere, Blau: übrige Tiere, Rot: gefährliche. Die Tiere merken nichts davon.
- **Neue Arten** brauchen nichts: `AGroveSpuer` sucht selbst alle `AGroveTier` samt ihren Körpern. Raubtiere überschreiben nur `virtual bool Gefahr() const override {return true;}`, dann sind sie rot.
- Materialien: `Tools\Leuchtwald\Unreal.ps1 Spuersinn -Extra '-SpuerImport'`. Klang: eigene Synthese, `Tools/Klang/Effekte.py Spuersinn`.
- Testläufe: `stalk(true/false)` in MoonTest.inl schaltet das Schleichen, Strg gedrückt halten wirkt nicht mehr wie früher.

| Prüfung, 60 Hz | Ergebnis |
| --- | --- |
| Spürsinn und Schleichschalter (`Lauf.ps1 Spuersinn`), Wald, Wüste, Berge | je 12 von 12, auch eine unbekannte Tierart wird gefunden |
| Schleichen, Herdenjagd | 12 von 12, 5 von 5 |
| Jagd Velis (Rot), Gratbock (Violett), Dornpanzer (Gelb) | je 511 |
| Glutgeier (Gelb) | 495, erlaubter Wert: Vogel fällt vor der ersten Feder |
| Ganzer Ablauf Rot und Violett | je 4095 |

Nicht geprüft: 30 und 120 Hz, Bildzeit während des Pulses, Menütest mit Klicks (braucht ein sichtbares Fenster), Vergleichsserie der alten Karten, Klang mit dem Ohr, Windows-Version. Danach änderten sich nur die Linien der Markierung und Bildnummern im Test.

## Schritt 12 · Windows-Version 2.0 mit allen drei Welten
Fertiges Spiel: `Avatar_Game\Mondhain_2\Mondhain.exe` (Shipping, 1.454 MB), gebaut mit `Tools/Paket.ps1`. Version 1.0 bleibt in den älteren Ordnern.

- **Materialien:** Wüstensand und Oase fehlten Nutzungsschalter, im gebauten Spiel wären sie grau gewesen. Nutzung.py prüft jetzt auch Wüste, Berge und Figuren.
- **Vogel:** Verletzt konnte er zwischen Stämmen auf der Stelle fliegen, jetzt sucht er freie Luft. Erlegt rollt er von Ästen herunter, statt unerreichbar oben zu liegen (GroveStag.cpp, nur LivingAnimals).
- **Vorspann:** Der Kristallbüffel stand hinter einem Fels, die Kamera wählt jetzt eine freie Seite. Titelzeile je Karte.
- **Menütest** läuft über Kartenwechsel weiter, Teststände werden nur einmal je Lauf gelöscht.

| Prüfung in der gebauten Testversion | Ergebnis |
| --- | --- |
| `Tests\Gesamt.ps1 -Hz 60`: Ablauf, Jagden, alle Wege, Wechsel, Schleichen, Herde | 30 von 30, letzter Codestand |
| Dasselbe bei 30 und 120 Hz, letzter Codestand | je 29 von 30, der Ausfall bei 30 Hz ist seitdem behoben |
| Vergleichsserie auf den alten Karten, Editorversion | 39 von 39, 36 davon zeilengenau gegen Stand 1.5 |
| Menü mit Klicks und Tasten, alle drei Ashen | 51 von 51 |
| 95 Ansichten der drei Karten | nichts grau, nichts fehlt |
| Bildzeit bei der Jagd, 1920 × 1080, RTX 3070 | Median Wald 12,2, Wüste 8,9, Berge 9,7 ms |
| Shipping: Start, Titel, sauberes Ende, alter Spielstand | in Ordnung |
| Tests/Token.py | nicht gefunden (ini-Dateien und Dateien unter 400 MB, der große Inhaltscontainer wird nicht durchsucht) |

**Geklärt:** Beim Einstieg der Violetten stand der Testläufer bei 30 Hz vor dem niedrigen Rutschtor zu früh auf und stieß mit dem Kopf an. Ducken (C) führt hindurch, der Test macht das jetzt selbst und besteht. **Offen:** Kletterweg Gb bei 120 Hz: der Testläufer verfehlt den Turm, fällt auf die Terrasse darunter und läuft dort weiter, bis er an einer Wand steht. Von Menschen gespielt wurden Wüste und Berge noch nicht.
## Schritt 11 · Violettgrat, die Bergwelt
Eigene Karte für die violette Ashen mit fünf neuen Tieren. Wege, Einstieg und Kartenwechsel bestehen bei 60 Hz. Prüfungen, offene Punkte und Bauanleitung in [Berge.md](Berge.md).

## Schritt 9 · Größerer Wald, neue Tiere, Tag und Nacht
Zweig `claude/wald-gross`, Ordner Mondhain_V1_Wald.

- **Karte:** rund dreimal so viel begehbare Fläche. Norden: offene Auen mit Weiher und hohem Gras (gibt Deckung). Süden: Farnschlucht. Vier Pässe mit Goldfarnen verbinden sie mit dem alten Tal. Dort hat sich nichts bewegt, geprüft mit Tools/Leuchtwald/Vergleich.py. Einstieg, Titelkamera und alle Wege bleiben gültig.
- **Neuer Astweg A** in den Auen: verschobene Kopie der geprüften Linie S, mit Rutschtor, Laufwand, Liane und Kletterstumpf.
- **Laufvögel** nach dem Konzeptbild in vier Formen: Flamme, Hengst, Nebel, Küken. Eigene Skelette und eigenes Tempo, 22 Tiere in sechs Gruppen. Dazu 16 Federhasen und 8 Schleierfüchse, deren Blätter nachts leuchten. Alle nutzen AGroveTier, lassen sich mit allen drei Waffen erlegen, mit E bergen und zählen im Jagdbuch.
- **Tag und Nacht:** GroveTageslauf, ein Tag dauert 24 Minuten. Neues Spiel beginnt am späten Nachmittag, die Uhrzeit wird gespeichert. Tags sehen Tiere 25 % weiter. 22 Uhr ist das bisherige Nachtbild. Für andere Karten: Aktor setzen, Liste `Bilder` anpassen, siehe GroveTageslauf.h.

| Prüfung, 60 Hz | Ergebnis |
| --- | --- |
| Wege M, K, N, S, A | bestanden |
| Jagd auf Velis, Keiler, Vogel | je 511 von 511 |
| Herdenjagd: ruhig, gemeinsame Flucht, erlegen, bergen | Rot, Gelb, Violett je 5 von 5 |
| Schleichen | 12 von 12 |
| Ganzer Ablauf | 4095 von 4095 |
| Bildzeit beim Laufen, 1920 × 1080, RTX 3070, Editorversion | Median 11,0 bis 11,7 ms, 99 % unter 15,4 ms, auch mit laufender Sonne |

Nicht geprüft: 30 und 120 Hz, gebaute Windows-Version, Spielen von Hand. Jagd, Wege M bis S liefen vor dem letzten Kartenbau, der nur Pilzstufen am neuen Stumpf H5 versetzt hat.

```powershell
.\Tests\Lauf.ps1 Herdenjagd 'HERDE RESULT 5 von 5' -Show 'HERDE ' -NoRender -Map /Game/Maps/Leuchtwald -Extra '-Held=0'
.\Tests\Tageszeiten.ps1 -Stunden 6.8,18.3 -Blicke 'Auen+Hochweg'
.\Tools\Tiere\Formen.ps1 Laufvogel Flamme,Hengst,Nebel,Kueken    # Modelle neu, danach Unreal.ps1 Import -Extra '-nur=Laufvogel_Flamme'
.\Tools\Tiere\Unreal.ps1 Herden                                   # Tiere neu verteilen, auch nach Handarbeit sicher
```
Tools/Bau.ps1 und Tools/Sperre.ps1 regeln, dass nie Bau und Unreal gleichzeitig laufen. Karte neu bauen wie bisher: Streuung.py, dann Karte, Revier, Herden.

**Offen:** Laufvögel sind nur Jagdtiere, Reiten ist nicht gebaut. Fährte und Bilanz fehlen für die neuen Tiere. Ihre Rufe sind umgestimmte vorhandene Klänge.

## Schritt 8 · Tiere mit Sinnen, neuer Keilerkampf
- **Sinne:** Velis, Keiler und Vogel müssen Ashen sehen, hören oder riechen. Ducken, Stillstehen, Farne und Stämme verbergen, der Wind trägt den Geruch. Über einem aufmerksamen Tier füllt sich ein Balken mit „?", beim Schleichen zeigt die Anzeige Deckung und Wind.
- **Verhalten:** aufmerken, nachsehen, fliehen bis der Jäger wirklich weg ist, dann zurückblicken und erst danach weiterfressen. Velis flieht in die Richtung, die vom Jäger wegführt. Pfeile im Holz lenken die Tiere ab.
- **Keiler:** droht zuerst und lässt ziehen, wer zurückweicht. Danach umkreist er, dreht im Laufen ein, lenkt im Anlauf nach und läuft ohne Halt in den nächsten Bogen. Die letzten 5,6 m lenkt er nicht mehr, deshalb lässt er sich gegen einen Stamm locken. Zwei Treffer wecken ihn aus der Betäubung, eine Betäubung reicht nicht mehr für den ganzen Kampf. Steht der Jäger auf einem Ast, bricht er aus.
- **Weitere Tiere:** AGroveTier als Basis mit Herde, Flucht, Treffern durch alle drei Waffen und Bergen. Anleitung: [Tiere.md](Tiere.md).
- Alles nur mit LivingAnimals, die Referenzkarten behalten die alten Regeln.

**Offen:** Wie schwer der Keiler von Hand ist, muss ein Mensch beurteilen (Anlaufweite 560, Betäubung 2,6 s in GroveVerhalten.cpp). Für weitere Tiere fehlen Bilanz, Fährte und Jagdbuch. Sichtweite nach Tageszeit (FPresence::Light) ist vorbereitet, wird aber noch nicht gesetzt.
### Nachgemessen auf aa04dd9

- Vergleichsserie auf den alten Karten: 39 von 39 Läufen bestanden, 36 Vergleiche gegen 1.5 bestanden.
- Schleichen mit 120 Hz: 12 von 12. Keilerjagd mit 30 Hz: flags=511.
- Schleichen mit 30 Hz: 12 von 12, gemessen vor der Aufprall-Korrektur in `StepHog`.
- **Behoben:** Keilerjagd mit 120 Hz scheiterte (flags=15, 40 Anstürme, 1 Aufprall). Bei kurzen Schritten geriet der Keiler ins Holz, wurde herausgeschoben und glitt am Stamm vorbei, ohne dass es als Aufprall zählte. `StepHog` meldet das jetzt im Ansturm als Aufprall. Dazu dreht er nicht mehr ab, wenn ein Stamm im Bremsweg steht (`FightKeiler`, Rush).
- Der Testjäger stand bis zu 170 cm neben seinem Platz vor dem Stamm, jetzt höchstens 70. Mit beidem zusammen: 120 Hz 1 Ansturm und 1 Aufprall, 60 Hz 5 und 2, 30 Hz 6 und 1, alle flags=511. Nur mit der Korrektur, ohne den genaueren Testjäger: 120 Hz 24 und 2, flags=511.
- Schleichlauf, Velis, Vogel und Vergleichsserie wurden nach dieser Korrektur nicht wiederholt.
## Schritt 7 · Drei spielbare Ashen, Gehen, Schleichen
- **Auswahl:** Im Hauptmenü führen „Spiel beginnen" und „Jäger wählen" zu drei Bildern nebeneinander. Das Bild unter Maus oder Pfeiltasten leuchtet auf, wird größer und zeigt Können und Fortschritt. Im Pausenmenü heißt derselbe Weg „Jäger wechseln".
- **Eigene Reise:** Jeder der drei hat einen eigenen Spielstand (Mondhain, Mondhain_Gelb, Mondhain_Violett). Der alte Spielstand gehört dem Roten.
- **Der Gelbe:** 8 % größer, längere Arme, größere Hände, Umhang, nach hinten gelegte Mähne aus spitzen Strähnen. Speer mit rechts zielen (Fokus), links ausholen, loslassen. Voll ausgeholt nach rund 0,6 s, der Bogen braucht rund 1,4 s. Der Speer fliegt langsamer (9.600 statt 13.400 cm/s) und fällt früher.
- **Die Violette:** 6 % kleiner, weiblicher Körper und Kopf, Silbermähne, ein dunkles Hosenbein, zwei Sicheln. Kurz klicken ist ein Hieb, drei verschiedene in Folge. Halten und loslassen ist der **Sichelsprung**: Das anvisierte Tier (bis 24 m) bekommt eine Raute, sie fliegt darauf zu, trifft mit beiden Klingen und federt mit neuem Luftsprung zurück. Treffer in Folge zählen mehr, ein ahnungsloses Tier nimmt fast doppelten Schaden, Wunden bluten stärker.
- **Gehen:** Ohne Shift geht jeder Ashen im Leuchtwald 10 km/h mit eigener Animation (vom Nutzer am 31.12.2026 bestätigt). Rennen, Springen, Klettern und Bogen sind gleich. Wer aus dem Rennen Shift loslässt, behält sein Tempo wie bisher. Die Referenzkarten behalten das alte Tempo.
- **Schleichen:** Strg links gedrückt halten, 6,5 km/h, eigene Haltung, Waffen bleiben benutzbar. Rutschen liegt nur noch auf C.

**Schnittstellen für die nächsten Schritte**
- Alles, was die drei unterscheidet, steht in GroveHeld.h. **Eigenes Biom:** dort bei `Karte` den Pfad der neuen Karte eintragen. Die Auswahl öffnet sie dann mit `?Los=1` und setzt die Reise dort fort. Dieser Kartenwechsel ist geschrieben, aber mangels zweiter Karte noch nicht gelaufen. Die Karte braucht ein GroveHabitat mit LivingAnimals. Die Orte in GroveReise.cpp (Lessons, BlossomFloor, Titles) gelten nur für den Leuchtwald.
- Für die Sinne der Tiere: `AGroveRunner::Sneaking` und `AGroveRunner::StepNoise` (Hörweite der Schritte in cm). FWildState::Sense benutzt beides noch nicht.
- Pose der Waffen: AshenWaffen.inl (Arme) und AshenGeraet.inl (Speer, Sicheln). Gang und Schleichen: AshenLocomotion.inl.

**Modelle neu bauen** (HELD=Gelb oder Violett, ohne HELD der Rote)
```powershell
sh Tools/AshenNeu/Bau.sh "Gelb Violett"              # Kleidung, Haare, Bemalung, FBX (vorher einmal Fit.py, siehe dort)
.\Tools\AshenNeu\Unreal.ps1 Import -Held Gelb,Violett
.\Tools\AshenNeu\Bilder.ps1                          # Auswahlbilder aus der Vorlage schneiden und importieren
.\Tests\Lauf.ps1 HeldStudie 'HELD STUDIE 1 fertig' -Show HELD -Width 720 -Height 720 -Extra '-Held=1'
```
Jeder Testlauf nimmt mit `-Held=0`, `1` oder `2` eine andere Figur.

| Prüfung, Tag `figuren-v1` | Ergebnis |
| --- | --- |
| Velis-Jagd nur über Eingaben, 60 Hz | Rot, Gelb, Violett bestanden, je 511 von 511 |
| Keilerjagd, 60 Hz | alle drei bestanden, je 511 von 511 |
| Vogeljagd, 60 Hz | Rot und Gelb 511 von 511. Violett erlegt und birgt den Vogel, 491 von 511: Sie braucht nur einen Treffer, dadurch entfallen zwei Zwischenschritte des Tests |
| Ganzer Ablauf vom Titel bis zum Ende, 60 Hz | alle drei 4095 von 4095, vor der letzten Änderung am Bluten (2,4 auf 2,7) |
| Waldwege M (Gelb) und K (Violett) | bestanden |
| Menü mit Auswahl und Wechsel, Klicks im unsichtbaren Fenster | 51 von 51 |
| Vergleichsserie auf den alten Karten, Rot | 39 von 39 bestanden, 36 davon zeilengenau gegen Stand 1.5 |
| Motion.cmd | bestanden |
| Fußstand beim Gehen | Standfuß wandert je Bild genau um das Lauftempo zurück, kein Rutschen |

Nur bei 60 Hz geprüft, nicht bei 30 und 120. Bildzeit mit den neuen Figuren nicht gemessen. Windows-Version nicht neu gebaut, die im Ordner Windows ist noch mondhain-1.0.

### Offen
1. Von Hand spielen: Schwierigkeit von Speer und Sichelsprung, Klang der neuen Waffen (nur gemessen, nie gehört).
2. Klettern und Liane mit den neuen Figuren liefen im Test, wurden aber nicht im Bild geprüft.
3. Umhang und lange Haare bewegen sich an Knochen, bei extremen Haltungen kann Stoff den Körper leicht schneiden.

## Schritt 6 · Feinschliff und Windows-Version
- **Windows-Version:** `Windows/Mondhain`, rund 880 MB, Shipping, eigenes Symbol, startet im Vollbild. Spielstand und Einstellungen liegen dort unter %LOCALAPPDATA%\Mondhain_V1\Saved.
- **Materialien:** Farnen, Kelchen und anderen Pflanzen fehlten Nutzungsschalter (Nanite, Instanzen). Der Editor ergänzt sie still, das gebaute Spiel hätte graue Pflanzen gezeigt. Tools/Leuchtwald/Nutzung.py setzt und prüft sie. Nach neuen Materialien erneut ausführen.
- **Bildrate:** Jede Spur suchte in jedem Bild ihren Boden neu, dadurch wurde eine lange Jagd immer langsamer. Der Boden wird jetzt einmal je Spur gemerkt, mit gleichem Ergebnis. Blutspritzer ab 22 m sind einfacher gezeichnet. Config/DefaultScalability.ini spart bei "sehr hoch" rund 1,5 ms.
- **Grafikstufen:** alle vier im Bild geprüft. "Niedrig" behält Mondschatten. Der erste Start setzt "sehr hoch", höchstens 120 Bilder je Sekunde (bis dahin ist die Bewegung geprüft).
- **Menü:** Vollbild und Fenster wechseln zuverlässig, es leuchtet immer nur eine Zeile.
- **Wald:** Rutschtore sind gewachsene Wurzelbögen, Stümpfe tragen Kletterwurzeln und gerissene Rinde, Rinde hat feine Struktur und Flechten, die gestreckte Rinde der Reibestämme ist behoben, die Hänge am Talrand sind bewachsen. Die neuen Formen haben keine Kollision.
- **Hängenbleiben unter M1 und S3:** Schuld waren nicht die Wurzeln, sondern zu dicke Stämme. Die Decke lag unter Körpergröße. Beide Astwege sind unten schlanker, die Lauffläche ist gleich.
- **Token:** Tests/Token.py entpackt die Konfiguration des gebauten Spiels und sucht nach dem Token. Ergebnis: nicht enthalten.

An Bewegung, Bogen und Jagdregeln wurde nichts geändert.

| Prüfung | Ergebnis |
| --- | --- |
| Wege M, K, N, S, drei Jagden, ganzer Ablauf in der gebauten Version, 30, 60, 120 Hz | 24 von 24 bestanden |
| Menü mit echten Klicks und Tasten im Fenster | 36 von 36 Schritten, Beenden sauber |
| Bildzeit 1920 × 1080, RTX 3070, Laufen und Jagen in der gebauten Version | Median rund 12 ms, 99 % unter 16,1 ms, beim Keiler 97 % unter 16,7 ms, größter Wert 25 ms |
| Motion.cmd | bestanden |
| Vergleichsserie auf den alten Karten | 39 von 39 bestanden, 36 davon zeilengenau gegen Stand 1.5. Danach änderte sich nur die Markierung im Menü |

Gemessen wird mit der Testversion (Development) aus demselben Stand. Die Shipping-Version versteht keine Testschalter, dort sind Start, Vollbild, Hauptmenü und Einstellungen geprüft.

### Bauen und testen
```powershell
.\Tools\Paket.ps1            # fertiges Spiel nach Windows\Mondhain
.\Tools\Paket.ps1 -Probe     # Testversion nach Windows\Probe, mit -OhneKochen schneller nach reinen Codeänderungen
.\Tests\Paket.ps1 -Hz 60     # alle Wege, Jagden und der Ablauf in der Testversion, vier gleichzeitig
.\Tests\Lauf.ps1 MenuLauf 'MENUE RESULT bestanden=36 von 36' -Show MENUE -Fenster -Width 1280 -Height 720 -Map /Game/Maps/Leuchtwald -Extra '-Reise' -Paket
.\Tests\Lauf.ps1 Jagd 'RESULT' -Show 'MESSUNG|RUCKLER' -Width 1920 -Height 1080 -Map /Game/Maps/Leuchtwald -Extra '-Wald -Messen' -Paket
```

### Offen
1. **Von Menschen spielen lassen:** Einstieg, Schwierigkeit des Keilers (Dauer 2,7 in GroveWild.cpp) sowie Klang und Musik kann nur ein Mensch beurteilen.
2. Haut an der Keule von Velis faltet sich im weitesten Galoppschritt leicht, vereinzelte dunkle Haarbüschel.
3. Getestet nur auf diesem PC. Voraussetzung sind DirectX 12 und Shader Model 6.
4. Das Spiel ist nicht signiert, Windows kann beim ersten Start auf fremden PCs warnen.

## Schritt 5 · Menü, Einstieg, Speichern, Klang
Aus Wald und drei Jagden ist ein zusammenhängendes kleines Spiel geworden: Titel, kurze Filmszene, Einstieg, drei Jagden, Ende, danach freie Jagd.

- **Hauptmenü** vor dem lebenden Wald: Weiterspielen, Neues Spiel, Jagdbuch, Steuerung, Einstellungen, Mitwirkende, Beenden. Bedienbar mit Maus oder Pfeiltasten und Enter.
- **Pause (Esc)** mit Schritt wiederholen und Einstieg überspringen, Jagdbuch, Einstellungen, Hauptmenü.
- **Einstellungen:** fünf Lautstärken, Mausempfindlichkeit, Maus umkehren, Vollbild, Grafikstufe.
- **Einstieg:** acht Schritte auf der vorhandenen Mittellinie M: umsehen, laufen, rutschen, springen, Wandlauf, Liane, klettern, Bogen. Jeder Schritt zählt erst, wenn man ihn ausgeführt hat. Nach einem Sturz bringt R an den Anfang des Schritts zurück. Er endet auf dem Hochweg, der zurück zu Velis führt.
- **Jagden:** Drei Rauten oben links zeigen, was geborgen ist. Nach einer Bergung wird das nächste offene Tier gewählt, J geht weiterhin jederzeit. Entkommt ein Tier, kann man es nach der Bilanz erneut suchen.
- **Speichern** geschieht von selbst: nach jedem Schritt und jeder Bergung, bei Pause, beim Beenden und alle 20 s. Gespeichert werden Fortschritt, Ort, Bestzeiten, Farbe und Laufgefühl. Eine laufende Jagd beginnt nach dem Laden neu. Datei: Saved/SaveGames/Mondhain.sav.
- **Klang:** Schritte nach Untergrund (Moos, Holz, Wasser), Landungen, Rutschen, Rinde, Liane, Fahrtwind, Bogen, Treffer. Tierstimmen, Hufe und Flügel kommen aus der Richtung des Tiers und werden mit der Entfernung dumpfer. Velis röhrt alle 32 bis 58 s, daran kann man ihn finden.
- **Musik:** Titelthema, zwei ruhige Waldstücke mit Pausen, Jagdmusik aus zwei Schichten nach Gefahr, Finale und vier kurze Zeichen.

**An Bewegung, Bogen und Jagdregeln wurde nichts geändert.** Menü und Einstieg gibt es nur auf Karten mit LivingAnimals und nie in Testläufen (`-MoonTest`), außer mit `-Reise`. Probeläufe schreiben in einen eigenen Spielstand (MondhainProbe).

**Technik:** GroveReise.cpp (Ablauf, Einstieg, Spielstand), GroveKlang.cpp (liest nur den Spielzustand, eigener Zufallsstrom), GroveMenu.cpp, Anzeige in GroveHUD.cpp. Klangquellen in Tools/Klang, reines numpy.

| Prüfung | Ergebnis |
| --- | --- |
| Ganzer Ablauf vom Titel bis zum Ende, 30, 60, 120 Hz | bestanden, 4095 von 4095. Einstieg nur über Tasten. Die drei Tiere werden dabei neben den Jäger gelegt, Teile der Menüführung ruft der Test direkt auf |
| Speichern, neu laden, am selben Ort weiterspielen | bestanden, Teil desselben Laufs |
| Jagd auf Velis, Keiler und Vogel im Wald, 60 Hz | bestanden, je 511 von 511, Velis mit gleicher Bilanz wie vorher |
| Waldwege M, K, N, S und Traverse mit Jagd, 60 Hz | bestanden |
| Vergleichsserie auf den alten Karten | 39 von 39 bestanden, 36 davon zeilengenau gegen Stand 1.5 |
| Motion.cmd, Editor- und Spiel-Build, Starttest | bestanden |
| Normaler Start ohne Testschalter, 45 s im Hauptmenü | läuft, keine Fehler im Log |
| Klang | 97 Klänge im Code geladen, Schleifen laufen, Mischung im Film ohne Übersteuerung |

Nach der Vergleichsserie änderten sich nur R im Wald, Lautstärken, die Tonspur für den Film und der Testlauf. Ganzer Ablauf, alle drei Jagden, Starttest und Spiel-Build liefen danach noch einmal, der Starttest vor den letzten Lautstärken.

### Offen
1. **Klang nur gemessen, nicht gehört:** Lautheit, Frequenzen, Schleifennähte und Abspielen sind geprüft. Ob Rufe und Musik gefallen, muss ein Mensch entscheiden. Einzelne Klänge lassen sich in Tools/Klang/Effekte.py und Musik.py ändern.
2. **Einstieg von Hand ausprobieren:** Der Testlauf kennt den Weg und läuft ihn im Sprint. Wie gut Anfänger mit den Texten zurechtkommen, ist nicht getestet.
3. **Grafikstufen** sind einstellbar, aber nur der Standard ist auf Aussehen und Bildzeit geprüft.
4. Content/Sounds enthält noch die alten Klänge. Nichts verweist mehr darauf.
5. Fertige Windows-Version, Leistung im freien Spiel und die offenen Punkte der früheren Schritte gehören zum Feinschliff.

### Bauen und testen
```powershell
.\Tests\Lauf.ps1 ReiseLauf 'REISE RESULT flags=4095' -Show 'REISE' -NoRender -Hz 60 -Map /Game/Maps/Leuchtwald -Extra '-Reise'
.\Tools\Klang\Unreal.ps1
```
Ohne `-NoRender` entstehen Bilder aller Seiten (Moon30xx.png), mit `-Ton` spielt der Klang mit und die Schleifen stehen im Log. Nur den Schluss prüfen: `-Extra '-Reise -Schritt=7'`. Klänge neu erzeugen: Effekte.py und Musik.py mit dem Python von Blender 5.3 (zusammen unter einer Minute), dann Unreal.ps1. Film mit Ton: Anleitung am Anfang von Tools/Klang/Film.py.

## Schritt 4 · Panzerkeiler und Türkisvogel
Beide Tiere haben ein eigenes Modell nach dem Konzeptbild, eigene Bewegungen und eine eigene Jagd, vom Finden bis zum Bergen. Mit **J** wählt man das Tier, ein Hinweis erklärt kurz, wie man es jagt.

**Panzerkeiler**
- **Finden:** Er wandert im Südwesten zwischen fünf Wühlstellen rund um die Suhle und hinterlässt Krallenspuren.
- **Kampf:** Drohen, Sturm, Flankieren und Hauerstoß stammen unverändert aus der bisherigen Mechanik. Beim Drohen glühen die Augen, er scharrt und stellt die Platten auf.
- **Neu, nur im Wald:** Endet ein Sturm an einem Stamm oder Fels, ist er 2,7 s benommen. Dann zählen Treffer in Schulter, Flanke und Lauf ohne Panzerabzug. Kopf und Rückenplatte bleiben geschützt.

**Türkisvogel**
- **Finden:** Er fliegt eine Runde über vier Sitzbäume und rastet dort je 13 bis 16 s. Nach der Landung ruft er, wenn der Jäger näher als 65 m ist.
- **Jagd:** Rennen und zu große Nähe verscheuchen ihn. Angeschossen flieht er durch das Tal, verliert goldene Federn als Spur und sucht danach den nächsten Ast abseits des Jägers.
- **Nur im Wald geändert:** Kopf-Trefferzone folgt dem sichtbaren Kopf, er bleibt nicht mehr zwischen Ästen hängen, Federn liegen 12 s länger als Blutspuren.

Alle neuen Regeln hängen am Schalter LivingAnimals im GroveHabitat. Er ist nur im Leuchtwald an. Auf Traverse und den Referenzkarten gelten die alten Regeln.

**Technik:** GroveTiere.cpp bewegt beide Skelette im Code (Keiler 32 Knochen, Vogel 86, jede Schwungfeder einzeln). Quellen in Tools/Tiere und Art/Keiler, Art/Vogel, Art/Tiere.

| Prüfung | Ergebnis |
| --- | --- |
| Komplette Keilerjagd nur über Eingaben, 30, 60, 120 Hz | bestanden, 511 von 511, 9 bis 12 s Kampf |
| Komplette Vogeljagd nur über Eingaben, 30, 60, 120 Hz | bestanden, 511 von 511, 24 bis 37 s, rund 240 bis 340 m Verfolgung |
| Velis-Jagd im Wald und auf Traverse, 60 Hz | bestanden, 511 von 511 |
| Waldwege M, K, N, S, 60 Hz | 4 von 4 bestanden |
| Referenzserie auf den alten Karten | 39 von 39 bestanden, 36 davon zeilengenau gegen Stand 1.5 |
| Motion.cmd, Editor- und Spiel-Build, Starttest | bestanden |
| Bildzeit 1920 × 1080, RTX 3070, neun feste Ansichten mit den Tieren | Median 11 bis 13 ms, 95 % unter 16 ms |

Nach der Referenzserie änderten sich nur Licht, Sitzbaum-Netz und Testkameras. Alle Jagden im Wald und die vier Wege liefen danach noch einmal.

### Offen bei den Tieren
1. **Schwierigkeit des Keilers:** Ein gut platzierter Aufprall reicht dem Testlauf für den ganzen Kampf. Von Hand ausprobieren, Stellschraube ist die Dauer 2,7 in GroveWild.cpp.
2. **Vogel wirkt klein:** Spannweite rund 2,6 m, aus 20 m schwer zu erkennen. Größe steckt im Profil (Scale) und vergrößert auch die Trefferzonen, deshalb nicht verändert.
3. **Wurzeln unter den Astwegen:** Der Testlauf bleibt unter M1 bei (-4620, -620) und S3 bei (130, -3730) und (760, -3990) kurz hängen und kommt mit einem Sprung frei. Kein Festsitzen, aber störend.
4. **Rinde der Reibestämme** ist aus der Nähe stellenweise gestreckt. Der Südrand hinter der Suhle bleibt eher dunkel.
5. **Rufe der Tiere:** erledigt, siehe Schritt 5.


### Tiere bauen und testen
```powershell
.\Tests\Lauf.ps1 JagdTier 'TIERJAGD RESULT tier=1 flags=511' -Show 'TIERJAGD' -NoRender -Hz 60 -Map /Game/Maps/Leuchtwald -Extra '-Tier=1'
.\Tests\Lauf.ps1 JagdTier 'TIERJAGD RESULT tier=2 flags=511' -Show 'TIERJAGD' -NoRender -Hz 60 -Map /Game/Maps/Leuchtwald -Extra '-Tier=2'
.\Tests\Lauf.ps1 TierStudie 'TIER STUDIE' -Extra '-Tier=1'
.\Tools\Tiere\Unreal.ps1 Import
.\Tools\Tiere\Unreal.ps1 Revier
```
Modelle neu erzeugen: Keiler.py, Vogel.py und Reviere.py in Blender 5.3, danach Import und Revier. **Revier** ersetzt nur den Ordner „Tiere" der Karte und die Tier-Einstellungen im Habitat, ist also auch nach Handarbeit an der Karte sicher. Neu.ps1 ruft es selbst auf.

## Schritt 3 · Leuchtwald
- **Karte** /Game/Maps/Leuchtwald, Tal von rund 240 × 190 m mit Bach, Wasserfall und 21 Riesenbäumen. Grundlage sind die Bäume, Pflanzen und Texturen aus Spiel_v_alpha.
- **Drei Ebenen:** Waldboden mit Velis' Fluchtweg, Astwege auf 3,5 bis 4 m, Hochweg auf 11,5 bis 14,5 m. Hoch geht es über Rampen, Kanten, Klettern an vier Baumstümpfen, Pilzstufen und Lianen. Unter jedem Weg liegt begehbarer Boden, ein Fehlsprung endet nie im Nichts.
- **Maße nach der Mechanik:** Wandabstand, Lianenpunkte und Landungen sind von Traverse übernommen, Lücken und Breiten aus WORLD_RULES.md. An Bewegung, Physik und Jagdregeln wurde nichts geändert.
- **Vier Linien:** M Mitte am Bach, K Hochweg, N Norden, S Süden. Goldfarne markieren die Absprungkanten und den Fluchtweg.
- **Fluchtweg:** geschlossene Runde, 716 m. Velis kann entkommen, wenn man die Spur verliert.
- **Boden unter Ästen:** GroundZ sucht den Boden jetzt ab der Höhe von Tier oder Spur statt vom Himmel.
- **Velis am Hang:** Körper und Trefferzonen neigen sich mit dem Boden, die Hufe suchen den echten Untergrund. Auf ebenem Boden ist alles wie vorher.
- **Nur Optik:** Wasserspritzer im Bach für Ashen und Velis, eigene Tastenhinweise für den Wald.

| Prüfung im Wald | Ergebnis |
| --- | --- |
| Linien M, K, N, S nur über Eingaben, 30, 60, 120 Hz | 12 von 12 bestanden, alle Wegpunkte getroffen |
| Komplette Jagd nur über Eingaben, 30, 60, 120 Hz | bestanden, 511 von 511, 35 bis 37 s, rund 500 m |
| Bildzeit 1920 × 1080, RTX 3070, neun feste Ansichten | Median 11 bis 14 ms, 95 % unter 16 ms |
| Traverse, Strecke 30, 60, 120 Hz und Jagd 60 Hz | bestanden, gleiche Jagdbilanz wie vorher |
| Vergleichsserie auf den alten Karten | 39 von 39 bestanden, 36 davon zeilengenau gegen Stand 1.5 |
| Seitensteuerung auf drei Karten, 60 Hz | 3 von 3 bestanden |
| Motion.cmd, Editor- und Spiel-Build, Starttest | bestanden |

Nach der Vergleichsserie änderten sich nur noch Tastenhinweise und Licht. Die vier Linien und die Jagd bei 60 Hz, Strecke, Seitensteuerung und Starttest liefen danach noch einmal.

Die Bildzeiten sind feste Kameras ohne schnelle Bewegung, keine Messung im freien Spiel.

### Wald bauen und testen
```powershell
.\Tests\Wald.ps1 -Raten 60
.\Tests\Lauf.ps1 Jagd 'JAGD RESULT flags=511' -Show 'JAGD' -NoRender -Hz 60 -Map /Game/Maps/Leuchtwald -Extra '-Wald'
.\Tests\Lauf.ps1 WaldBlicke 'BLICKE DONE' -Show 'BLICK' -Width 1920 -Height 1080 -Map /Game/Maps/Leuchtwald
```
Layout ändern: Tools/Leuchtwald/Plan.py bearbeiten, dann Pruefe.py, Laufweg.py, Formen.py (Blender), Streuung.py, Editor-Build und Neu.ps1 -Laeufe. **Neu.ps1 ersetzt die Karte.** Nach Handarbeit im Editor nur noch `Unreal.ps1 Karte -Extra '-nurlicht'` verwenden, das setzt nur Licht und Nebel neu. Traces im Commandlet sehen die Holzteile nicht, Kollision immer im Spiel prüfen.

### Offen im Wald
1. **Keiler und Vogel:** erledigt, siehe Schritt 4.
2. **Rutschtore** sehen wie Ringe aus und dürfen wilder wachsen. Baumstümpfe und Laufwände wirken aus der Nähe noch etwas glatt.
3. **Talrand** ist von oben teilweise kahl.
4. **Lange Spielproben von Hand** fehlen, besonders Kameraführung an den Stämmen und Hängenbleiben zwischen Wurzeln. Der Testlauf kam dort einmal zum Stehen und mit einem Sprung wieder frei.
5. **Neue Rendereinstellungen** gelten fürs ganze Projekt: Shader Model 6, virtuelle Schatten, Distanzfelder. Lumen ist nur im Wald eingeschaltet.

## Schritt 2 · Erste komplette Jagd auf Velis
- **Ablauf auf Traverse:** finden, verfolgen, treffen, Fährte aufnehmen, zweiter Treffer, bergen, Bilanz, Neustart. Regeln, Zahlen und Steuerung stammen unverändert aus der bisherigen Mechanik.
- **Velis:** eigenes Modell nach dem Konzeptbild, 43 Knochen, rund 117.000 Dreiecke in der höchsten Stufe, drei Detailstufen. Asset /Game/Characters/Velis/SK_Velis.
- **Bewegung:** GroveVelis.cpp liest die Pose, die GroveStag.cpp für die Trefferzonen berechnet, und schreibt nie in den Spielzustand. Beim ausgestreckten Galoppschritt kann der sichtbare Huf einige Zentimeter von der Trefferzone abweichen.
- **Fährte:** gleiche Orte, Dauer und Sichtbarkeit wie vorher. Blut als Spritzer in Laufrichtung, Hufabdrücke mit goldenen Farnblättern nach dem Konzeptbild.
- **Bergung:** zählt sofort wie bisher. Danach kniet Ashen und Velis löst sich in Goldstaub auf. Jede Bewegung bricht das Knien ab. Die Bilanz steht jetzt über der Figur.
- **Ashen:** Bogen und Schurz bleiben beim Rutschen über dem Boden. Zweite Wandlaufseite, Klettern an der Wand und Seil im Bild geprüft, keine Änderung nötig.

## Geprüft
| Prüfung | Ergebnis |
| --- | --- |
| Komplette Jagd nur über Eingaben, 30, 60, 120 Hz | bestanden, 511 von 511, rund 10,3 s, 2 Schüsse, 2 Treffer |
| Jagd bei 60 Hz vor und nach dem neuen Velis | gleiche Bilanz |
| Komplette Referenzserie, 45 Läufe | 45 bestanden, 36 davon zeilengenau gegen Stand 1.5 |
| Strecke 30, 60, 120 Hz gegen ashen-neu-v2 | je 91 Messzeilen, 0 Abweichungen |
| Motion.cmd, Spiel- und Editor-Build, Starttest | bestanden |
| Bildzeit 1080p, RTX 3070, Traverse | Median 4,8 ms, 95 % unter 5,5 ms |

Die Serie lief mit dem fertigen Spielcode. Danach änderten sich nur das Fellmaterial und das Laden des Modells. Jagd, Strecke bei 60 Hz und MoonBow wurden damit wiederholt.

## Bauen und testen
Es darf immer nur ein Unreal-Prozess an diesem Projekt laufen. Alle Aufrufe im Projektordner, Windows PowerShell 5.1 genügt.
```powershell
.\Start_Windows.cmd -BuildOnly
.\Tests\Lauf.ps1 Jagd 'JAGD RESULT flags=511' -Show 'JAGD' -NoRender -Hz 60
.\Tests\Lauf.ps1 VelisStudy 'VELIS STUDY'
.\Tests\Lauf.ps1 AshenForm 'ASHEN FORM DONE'
.\Tests\Lauf.ps1 Bildzeit 'BILDZEIT 1' -Show 'BILDZEIT' -Width 1920 -Height 1080
.\Tests\Serie.ps1 -Prefix Neu -Parallelism 1
```
Bilder liegen danach in Saved/Screenshots/WindowsEditor. Velis neu erzeugen: Tools/Velis/Form.py, Model.py, Paint.py, Export.py in Blender 5.3, danach Import.py als Unreal-Commandlet mit `-VelisImport` (ohne den Schalter bricht der Editor ab). Die Aufrufe stehen am Anfang der Skripte. Farben stehen in Coat.py.

## Offene Punkte aus Schritt 2
1. **Haltung im Galopp:** Haut an der Keule faltet sich beim weitesten Schritt leicht.
2. **Fell:** auf hellen Stellen liegen vereinzelt dunklere Haarbüschel.
3. Der weiche Bodenschatten unter Velis bleibt beim Sturz am Trefferort, das Tier rutscht bis zu 1,5 m weiter.

## Ashen, fertig seit ashen-neu-v2
- Neuer Ashen: Gesicht, Körper, Haare, Flossenohren, Kleidung, Schuhe, Köcher, Recurvebogen. Asset /Game/Characters/Ashen/Neu/SK_AshenNeu an BP_Ashen, dasselbe Skelett mit 77 Knochen.
- Bewegungen aus CC0-Clips: Stand, Lauf, Sprint, Sprung, Rutschen, Hochziehen, Rolle.
- Eigene Bewegungen im Code: Wandlauf, Klettern an der Wand, Lianenschwung mit nachschwingenden Beinen, Schützenstand und Nachgeben des Bogenarms nach dem Schuss.

## Ashen, geprüft
| Prüfung | Ergebnis |
| --- | --- |
| Komplette Referenzserie, 45 Läufe | 45 bestanden, alle Ergebniszeilen wie Revision 2 |
| Vergleich.ps1, 36 Läufe gegen Stand 1.5 | bestanden |
| Strecke 30, 60, 120 Hz | je 60 Messzeilen, 0 Abweichungen |
| Lianengriff und Bogenauszug 30, 60, 120 Hz | identisch |
| Seitensteuerung auf drei Karten | 0 Abweichungen |
| Fußversatz Lauf / Sprint | 0,06 / 0,07 cm, wie vorher |
| Start_Windows.cmd -Starttest | bestanden |
| Ältere Projekte | seit Beginn 0 geänderte Dateien |

Die Serie lief mit dem endgültigen Code. Danach änderte sich nur noch das Aussehen (Ohren, Tuch, Goldlinien). Mit dieser Endfassung wurden Strecke 30/60/120 Hz, MoonBow, Seitenlauf, Bogenstudie und Starttest wiederholt. Bildzeit vor dem zweiten Durchgang: Median 5,3 ms bei 1080p im Stand auf Traverse (RTX 3070), danach nicht neu gemessen.

## Wichtige Entscheidungen
- MetaHuman-Geometrie aus dem installierten Unreal, lokal geformt. Kein Core Data, keine Anmeldung, keine Cloud.
- Für Wandlauf, Liane und Bogen enthalten die freien Pakete keine Clips. Diese Bewegungen sind deshalb selbst geschrieben, siehe AshenLocomotion.inl und AnimNode_Ashen.cpp. Hände, Pfeil und aufgesetzte Füße haben immer Vorrang.
- Tuch und Haare schwingen an Knochen, keine Stoffsimulation.
- Leichte Eigenaufhellung der Materialien, damit Ashen im Schatten lesbar bleibt.
- Alter Ashen bleibt im Projekt: in BP_Ashen beim Mesh SK_Ashen wählen.

## Weitere Hinweise
- Direkt nach einer Materialänderung ist die Figur beim ersten Start einige Sekunden grau, bis die Shader fertig sind.
- Config/DefaultEngine.ini enthält eine schon vorher vorhandene, nicht eingecheckte Android-Einstellung mit Token. Absichtlich nicht eingecheckt.
- Optional und nur mit Zustimmung: MetaHuman Core Data. Kostenlos, benötigt Download und eventuell Anmeldung.

## Bauen
Tools/AshenNeu: Fit, Model, Cloth, Paint, Export in Blender 5.3, danach Import, Motion, Takes als Unreal-Commandlet. Die Aufrufe stehen am Anfang der Skripte.
