# AGENTS.md – Geistreiche

## Verbindlicher Projektvertrag

Geistreiche ist eine native, vollständig editierbare Scratch-Lernspielwelt. Die Scratch-Programmieroberfläche ist Teil des Produkts, nicht nur der technische Unterbau. Die kanonische Spielbeschreibung steht in [README.md](README.md), der technische Ist-Stand in [SPIELSTAND.md](SPIELSTAND.md), die Zielentwicklung in [ENTWICKLUNGSPLAN.md](ENTWICKLUNGSPLAN.md) und die Geistregeln in [SCHUTZGEISTER.md](SCHUTZGEISTER.md).

### Scratch-Code sichtbar und auffindbar halten

- Alle Programme bleiben im offiziellen Scratch-Editor vollständig als echte, bearbeitbare Blöcke zugänglich. Kein versteckter Interpreter, kein Fork, keine Erweiterung als Voraussetzung.
- Die ersten Figuren sind die Lernfiguren: 01 Hallo, 02 Bewegung, 03 Tanz, 04 Rechnen, 05 Frage, 06 Logik, jeweils Blau/Rot. Danach die Gansenpost als weitere programmierbare Lernfigur; technische Figuren folgen. Titel, Nummer, Farbe und Vorschau müssen mit den Aufgaben auf der Bühne übereinstimmen.
- Pro Figur bzw. Geisttyp ein übersichtlicher, kompakter Arbeitsbereich. Der relevante native Lernstapel beginnt bei (24,24); zugehörige Prüfprogramme sind verständlich benannt. Erklärende native Kommentare neben den Lernstapeln; keine riesigen Leerräume als Methode, technischen Code zu verstecken.
- Die Bühne enthält eine einzige zentrale Regie mit benannten eigenen Blöcken für fachlich zusammengehörige Aufgabenbereiche. Technische Skripte und Figuren bleiben auffindbar; nicht durch zusätzliche Zustandsmodelle oder unnötige Nachrichtenketten aufteilen.
- Eine Spielsituation kann im offiziellen Editor die Figur nicht selbst auswählen. Deshalb genaue Figur und Skript auf der Bühne angeben; keine Behauptung automatischer Editor-Navigation. Der erste Bearbeitungsschritt muss ohne Codesuche erreichbar sein.
- Übungen unterscheiden Ausführen, Verändern und Prüfen. Prüfe beobachtbares Verhalten, wo sinnvoll; eine erfolgreich ausgeführte Vorlage ist noch keine eigene Programmierleistung. Programme ohne unnötigen Neustart erneut testen.
- Stationierte Geister behalten ihre geprüften Parameter unabhängig von später bearbeiteten Vorlagen und Spielern. Nur tatsächlich native, spielwirksame Programmteile als solche bezeichnen. Übungen und stationierbare Geisttypen unterscheiden; neue Typen brauchen Angriff, unabhängige Prüfung und sinnvolle Reparatur.
- Ein gemeinsamer Generator, eine SB3, keine konkurrierende Regie. Erhalte bestehende Lerninhalte, beide Spieler, Schulmission, Entgeisterung, Wiederbegeisterung und produktive Installation. Generatoränderungen in einer Integrationsbahn koordinieren.

### Abnahme

Build reproduzierbar, fachliche Datenprüfungen, native Scratch-VM-Tests mit echten Blockänderungen, korrekte Stationierung/Angriffe/Reparatur und reale Editor-/Touch-Abnahme. Ziel: Lernfigur in fünf Sekunden auffindbar, Hauptstapel ohne Scrollen/Suchen, erneut ausführbar ohne Flaggen-Neustart. Diese Ziele nicht mit gemessener Kindererprobung verwechseln. Bei jeder Änderung der Codeorganisation Test und Dokumentation mitführen. Im offiziellen Editor prüfen, nicht allein über einen Player oder VM-Manipulation. Erst verifizierte Änderungen integrieren und installieren; Ist-Stand und offene Grenzen ehrlich dokumentieren.

### Entwicklung

`python3 build.py`, `python3 -m unittest test_schutzgeister test_logicals test_flower_bank`, `npm ci --ignore-scripts --no-audit --no-fund`, `npm test`. Browserharness: `tools/gui_proof.cjs`. Geistreiche.sb3 ist das kanonische Build-Artefakt, nicht unabhängig gepflegter Quellcode.
