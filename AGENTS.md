# Mondhain_V1 · Projektregeln

Auftrag vom 30.12.2026: das ganze Spiel fertigstellen, Spielmechanik und Spielgefühl bleiben unverändert. Aktueller Stand in Documentation/STAND.md. Er geht den folgenden älteren Grenzen vor. Ursprünglich freigegeben waren Phase 1 und Phase 2, Schritte 1 bis 5 ausschließlich für Ashen. Siehe Documentation/Ashen/README.md. Nur hier bauen und prüfen. Die ursprünglichen Projekte und Sicherungen bleiben unverändert. Vor Änderungen START_HIER.md, Documentation/Tests.md sowie die betroffenen Kapitel in Vorlagen/Spiel_v_alpha/Phase_0 lesen. Kein Waldaufbau, keine neuen Figuren oder Mechaniken ohne neuen Auftrag. Subagenten nur wenige, effiziente und nur passend zur Aufgabe (Nutzer, 30.12.2026); nie zwei Prozesse gleichzeitig am selben Unreal-Projekt oder an derselben Blender-Datei. Vor zusätzlichen Installationen Rücksprache halten.

- Maßstab für die Steuerung ist gameplay-1.6. SpielPrototyp ist der erhaltene Modulname. Gemeinsame C++-Regeln für Referenzläufe und Traverse verwenden. Darstellung folgt der Spiellogik.
- Content/Maps/Traverse.umap ist maßgeblich. Im Unreal Editor bearbeiten und speichern. Tools/CreateTraverse.py war die Initialanlage. Niemals über eine bestehende Karte generieren. Tools/VerifyTraverse.py prüft das gespeicherte Level.
- Genau ein GroveHabitat im Level. Die alten Laufzeitwelten nur mit explizitem Referenzparameter und der zugehörigen Karte verwenden. In Traverse ist BP_Ashen mit ABP_Ashen und SK_Ashen die Spielfigur. B schaltet auf den Vergleichskörper um. Die Tierdarstellung bleibt temporär. Original und Vergleichsläufe erhalten.
- Native Unreal-Assets verwenden. Nur kostenlose Ressourcen mit dokumentierten Rechten. Sichtbare Ergebnisse mit echten Spielaufnahmen prüfen. Keine dauerhaften prozeduralen Ersatzfiguren.
- Nach Änderungen an Laufzeitcode die portablen Tests, Win64-Development-Builds und betroffenen Vergleichsläufe wiederholen. Keine Änderungen an Physik, um ein ungeeignetes Hindernis passend zu machen. Bedienung und Testbericht aktuell halten. Lokal versionieren.

## Oberste Regel des Nutzers · 30.12.2026

> vergiss niemals, ALLES KOSTENLOS, NIEMALS KOSTEN VERURSACHEN

- Keine bezahlten Assets, Dienste oder APIs, keine Guthaben- oder Verbrauchsabrechnung, keine Testphasen mit späterem Bezahlplan, nirgends Zahlungsdaten.
- Jedes Asset, Werkzeug und jede Lizenz muss auch für ein später verkauftes Spiel kostenlos nutzbar sein. Quelle und Lizenz in Documentation/Assets.md festhalten.
- Bei Unklarheit nicht verwenden und nachfragen.
