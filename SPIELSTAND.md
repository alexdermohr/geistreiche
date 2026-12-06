# Geistreiche 2.0 – Entwicklungsstand

Geistreiche.sb3 ist das einzige Hauptspiel. build.py erzeugt die vollständig native Kartenstrategie. Historische Spielversionen sind ausschließlich über die Legacy-Referenzen im Repository verfügbar.

## Inhalt

- Zwei Burgen, 28 Lernstätten, gemeinsame Karte, echte graphbasierte Erreichbarkeit mit Transit durch eigene Stätten; sichtbare Heldenreise und Zugwechsel.
- Solo, Hotseat und vier Runden Schulmission (gleiche Welt, geschützte Burgen, Gebietsvergleich nach vier Gegenzügen), je Spieler Lesewahl und Honig, Besitz, Fehlversuch ohne Besitzwechsel, Pass, 16 Runden oder Burgsieg; eindeutiger Endbildschirm. Brokkolbert mit eigener Figur, drei separat wählbaren Schwierigkeitsstufen, graphbasierter Zielwahl und eigener Antwortlogik (Rechenregeln/Wissensannahmen, kein Zugriff auf den Lösungsschlüssel zur Antwortwahl).
- Zentrale Buchstabiene mit permanent sichtbaren, anklickbaren Buchstaben auf der Karte, auch während Lernhandlungen erreichbar; individuelle Wortfunde und maximal drei Honige für optionale Hilfen, kein Wort-XP. Sprachbeispiele beim Antippen im Anfängerpfad, Rücklesen gebildeter Wörter.
- Gesprochenes Onboarding, Aufgaben, Rückmeldung und Wortbeispiele aus versionierter Offline-Sprachbank. Sechs Einstiegsaufgaben: drei gehörte Anfangslaute (ohne eingeblendetes Lösungswort), zwei Silbenzuordnungen und ein gelesenes Wort mit Bildauswahl. Fehlerkorrektur und überspringbare Einführung. WAVs im SB3, kein Sprachrenderer zur Laufzeit oder für normale Builds. Signalton nur mit explizitem --no-voice zur Diagnose. Keine fachlich validierte Lautaufnahme, keine Mikrofonpflicht.
- Muffinbank: zwölf Muffins real auf drei Körbe verteilen, zurücknehmen, prüfen, korrigieren; Wortblume unterbricht, ohne die Verteilung zurückzusetzen.
- Paketgansenpost: tatsächliche Hindernisse und Bewegung, direkt steuerbar; native Scratch-Prozedur Meine Gansenroute mit editierbaren Aufrufen nach Norden/Osten/Süden/Westen. Das Ausgangsprogramm scheitert am Felsen; ein geändertes gültiges Programm führt zur Eroberung. Kein künstlicher Interpreter. Die VM-Prüfung verändert echte native Prozeduraufrufe und führt das Programm erneut aus. Die GUI-Prüfung führt das blockierte Programm aus und navigiert anschließend manuell zum Ziel.
- Sonstige Stätten: 18 zusätzliche Aufgabenvarianten (44 Aufgaben inklusive sechs Einstiegsübungen), wechselnd pro Spieler und begonnenem Stättenbesuch. Bei den zwei nativen Lernhandlungen bleiben die Aufgaben vorerst gleich. Individuelle Ortsbeschreibungen werden vorgelesen; Besitzflaggen unterscheiden sich auch durch ihre Form. Noch kein vollständiger systematischer Leselernlehrgang, keine adaptive Progression oder weitere Schutzgeisttypen/Heldenentwicklung. Weitere Gestaltung, Aufgabenvarianten und Balance sind erforderlich; tatsächlicher Lerntransfer wurde nicht gemessen.

- Geistschmiede als Nebenquest: eigene native Scratch-Schutzgeistfiguren je Spieler, drei angeleitete Schritte, editierbare Ereignis-/Schleifen-/Variablen-/Operator-/Bedingungsblöcke, richtige und falsche Antwort prüfen. Ein validierter Rechengeist kann pro Zug an einer eigenen unbewachten Lernstätte stationiert werden. Die Zusatzaufgabe verhindert Besitzwechsel bei Misserfolg; bei Erfolg beider Aufgaben wechselt der Besitz und der bisherige Geist wird entfernt. Brokkolbert löst Rechengeister, setzt selbst noch keine ein. Die native VM hat ein tatsächliches Ändern der Programmvorlage von Plus zu Mal und die zweistufige Eroberung nachgewiesen.

## Prüfung und Entwicklung

- python3 build.py --require-voice (kein Renderer nötig, reproduzierbarer Build mit voice_de.zip).
- npm ci --ignore-scripts --no-audit --no-fund; npm test.
- Native Scratch-VM: vollständige Hotseat-Partie inklusive Wegregeln, Abbruch, falsche Antwort, persönliche Ressourcen, realer Verteilung, korrigiertem nativem Gansenprogramm und Spielende; vollständige Solo-Partie mit Leselern-Einstieg und Brokkolbert. Zusätzlich Vier-Runden-Schulmission mit vier tatsächlichen Expeditionen, geschützten Burgen und variierter Wiederholungsaufgabe bestanden. VM-Test ohne Rendering-/Audioengine.
- Echte Touchprüfung mit tools/gui_proof.cjs im TurboWarp-Browser; PLAYWRIGHT_MODULE und CHROMIUM können auf vorhandene Installationen verweisen. Die Prüfung umfasst tatsächlich abgespielte Audiopuffer bei laufendem Audiokontext, Leselern-Einstieg, Wortbildung, Honig, Eroberung, Spielerwechsel, blockiertes Gansenprogramm, gültigen manuellen Weg, Muffinverteilung und Korrektur. Nach Ausbau: 20 dokumentierte Bildschirmzustände, 51 gestartete Audiopuffer bei laufendem Audiokontext, sechs Einstiegsaufgaben. Schulmission vollständig in VM geprüft, nicht separat im Browser. Keine menschliche Hör-/Grafik-/Kindererprobung.
- Die neue Version ersetzt die alte Hauptversion. Alte Quelle und Artefakte befinden sich ausschließlich in den Legacy-Zweigen; keine parallele Engine, alte Geistschmiede oder Vorschauinstallation.

- Vereinfachter Werkstatteinstieg: Geist antippen, kleines Plusrätsel aus nativer Vorlage, automatische Vorführung des falschen Falls, richtige Zahl wählen, stationieren. Optionaler echter Scratch-Editorpfad zunächst mit einer Textänderung, danach einer Zahlenänderung; fortgeschrittene manuelle Tests bleiben. Keine eigenständige Programmierleistung allein durch Benutzen der Vorlage.

- Native Geistschmiede mit exponierten Begrüßungs-, Bewegungs-, Schleifen-, Rechen- und Fragefiguren; eigene Textfragegeister ausschließlich im lesenden Hotseat, native Scratch-Eingabe, gemeinsame Eroberungsregie. Keine TurboWarp-spezifischen Blöcke.

- Offizieller Scratch-Webeditor: lokaler SB3-Import, Auswahl der ersten Lernfigur, sichtbarer Begrüßungsblock, tatsächliche Textänderung erfolgreich geprüft. Native VM: Bewegung 40→80, Schleife 3→5, eigener Textfragegeist mit veränderter Frage und Lösung, Testantwort, Stationierung und Eroberung bestanden.

## Gemeinsamer nummerierter Geistschmiede-Codebereich
Je Spieler eine Lernfigur mit sechs nummerierten nativen Skripten in zwei linken Spalten. Technische Ereignisregie steht rechts. Die Bühne verwendet dieselben Nummern. Beide Vorlagen bleiben getrennt editierbar; kein programmgesteuerter Editorwechsel.
