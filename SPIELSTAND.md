# Geistreiche – technischer Spielstand

Das einzige Hauptspiel ist Geistreiche.sb3. Die [Spielbeschreibung](README.md) ist die maßgebliche Darstellung der tatsächlichen Spielregeln; der [Entwicklungsplan](ENTWICKLUNGSPLAN.md) trennt offene Ziele vom Ist-Stand.

## Implementiert

- 30 Kartenorte (zwei Burgen, 28 Lernstätten), 38 Wege, native Nachbarschaft und sichtbare Bewegung. Solo, Hotseat, vier Runden Schulmission; 16 Runden bzw. Burgsieg im Hauptspiel.
- Buchstabiene mit zwölf persönlich wechselbaren Blüten und 631 kuratierten Wortformen, persönlichen Funden, Korrekturmöglichkeit und maximal drei Honigen für Tipps. Wissenskompass-Grundlage innerhalb einer Partie, keine adaptive Auswahl.
- Normale ortsbezogene Aufgabenrotation mit humorvollen Fragen und zwölf Logicals; Muffinverteilung und Gansenroute als native interaktive Lernhandlungen. Keine Audio-/Lesemodusfunktion.
- Geistschmiede als zentraler Spielmechanismus, jederzeit freiwillig auf der Karte nutzbar. Sechs nummerierte native Lernfiguren je Spieler, darunter Rechen-, Logik- und Hotseat-Textfragegeister. Eigene Antwortprüfungen in den jeweiligen Rätselgeistfiguren. Unbegrenzte Zahl bewachter eigener Stätten, ein Geist je Stätte, keine Burggeister; keine Zuggrenze oder Verbrauch. Die Stationierung speichert die Parameter.
- Antibald entgeistert eingenommene Lernstätten, bewahrte Geistparameter werden als Ungeist dargestellt. Rückeroberung begeistert die Stätte und stellt den ursprünglichen Geist durch native Reparaturtests wieder her. Hotseat bleibt symmetrisch. Keine Erzeugung eigener Geister durch den Bot.
- Alle 28 Lernstätten besitzen einen ortsspezifischen Entgeisterungstext und eine zugeordnete Reparaturaufgabe. Muffinbank, Gansenpost und Runenwerk nutzen konkrete interaktive Handlungen; die übrigen 25 verwenden eigens formulierte Korrekturfragen. Normale Besuchsrotation bleibt unabhängig.
- Sichtbare Gegnerzüge auf der Karte; die interne Aufgabenbearbeitung und Rückmeldung bleiben verborgen.

## Prüfung und Grenzen

Build: `python3 build.py`. Datenprüfungen: `python3 -m unittest test_schutzgeister test_logicals test_flower_bank`. Native Spieltests: `npm test`. Browser-Touch: `node tools/gui_proof.cjs --entgeisterung` (bei Bedarf PLAYWRIGHT_MODULE und CHROMIUM setzen). Die VM-Prüfungen führen echte Scratch-Blöcke aus; der Browserharness wartet auf das geladene Projekt und verwendet reale GUI- und Touch-Eingaben. GitHub-CI und Installationshash sind separat zu prüfen.

Frühere Prüfungen bestätigten den Import im offiziellen Scratch-Webeditor und die Änderung echter Scratch-Blöcke. Eine erneute grafische Abnahme nach Änderungen ist erforderlich; automatisierte Tests ersetzen keine Kindererprobung.

Offen: mehr interaktive Reparaturformen, zusätzliche sinnvolle Geisttypen, Variation wiederholter Reparaturen, gemessene strategische Balance und tatsächliche Lernwirkung. Keine Behauptung, dass alle Reparaturfragen interaktive Programme wären.
## Scratch-Editor-Organisation

Lernfiguren stehen am Anfang der Figurenliste, Hauptprogramme bei (24,24), native Kommentare an den Lernprogrammen. Die Bühne enthält benannte eigene Blöcke für die Spielregie; Kartenaktionen verwenden einen gemeinsamen Handler statt duplizierter ortsspezifischer Handler. Die Bewegungs- und Tanzübungen prüfen beobachtbare Ergebnisse. Siehe [AGENTS.md](AGENTS.md). Die Spielregie verwendet auch echte eigene Blöcke mit Eingabeparametern (Szene, Phase, Erfolg, Fehler) anstelle mehrfach erzeugter Szenen- und Ergebnislogik. Technische Skripte und Lernstapel sind mit konservativen Abständen angeordnet. `node tools/editor_proof.cjs` prüft im offiziellen Scratch-Webeditor die sichtbaren Lernstapel, eine echte Blockänderung und die tatsächlichen Überschneidungen der Bühnen- und Lernskripte. `node tools/editor_proof.cjs --all-targets` prüft zusätzlich sämtliche Figurenarbeitsbereiche. Die Bildschirmfläche der Bühne ist eine navigierbare Arbeitsfläche, keine Behauptung, dass alle technischen Programme gleichzeitig in ein Fenster passen. Eine VM-Ausführung und ein automatisierter Editor-Test ersetzen keine Kindererprobung.