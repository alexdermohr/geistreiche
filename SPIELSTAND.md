# Geistreiche 2.0 – Entwicklungsstand

Geistreiche.sb3 ist das einzige Hauptspiel. build.py erzeugt die vollständig native Kartenstrategie. Historische Spielversionen sind ausschließlich über die Legacy-Referenzen im Repository verfügbar.

## Inhalt

- Zwei Burgen, 28 Lernstätten, gemeinsame Karte, direkte graphbasierte Nachbarschaft: höchstens eine Kante je Spielerzug, auch auf eigenem Gebiet und für Brokkolbert; kein automatischer Rückzug des Verteidigers. Sichtbare Heldenreise, goldene Zielmarkierung und Zugwechsel. Organische Wege, kompakte Stätten und eigene HUD-Figuren statt Variablenmonitore.
- Solo, Hotseat und vier Runden Schulmission (gleiche Welt, geschützte Burgen, Gebietsvergleich nach vier Gegenzügen), je Spieler Honig, Besitz, Fehlversuch ohne Besitzwechsel, Pass, 16 Runden oder Burgsieg; eindeutiger Endbildschirm. Brokkolbert mit eigener Figur, drei separat wählbaren Schwierigkeitsstufen, graphbasierter Zielwahl und eigener Antwortlogik (Rechenregeln/Wissensannahmen, kein Zugriff auf den Lösungsschlüssel zur Antwortwahl).
- Zentrale Buchstabiene mit permanent sichtbaren, anklickbaren Buchstaben auf der Karte, auch während Lernhandlungen erreichbar; individuelle Wortfunde und maximal drei Honige für optionale Hilfen, kein Wort-XP.
- Muffinbank: zwölf sichtbare Muffins real auf drei Körbe verteilen, mit separaten Plus-/Minus-Tasten zurücknehmen oder hinzufügen, prüfen, korrigieren; Wortblume unterbricht, ohne die Verteilung zurückzusetzen.
- Paketgansenpost: tatsächliche Hindernisse und Bewegung, direkt steuerbar; native Scratch-Prozedur Meine Gansenroute mit editierbaren Aufrufen nach Norden/Osten/Süden/Westen. Das Ausgangsprogramm scheitert am Felsen; ein geändertes gültiges Programm führt zur Eroberung. Kein künstlicher Interpreter. Die VM-Prüfung verändert echte native Prozeduraufrufe und führt das Programm erneut aus. Die GUI-Prüfung führt das blockierte Programm aus und navigiert anschließend manuell zum Ziel.
- Sonstige Stätten: gemeinsame ortsbezogene Aufgabenrotation für beide Spieler, darunter humorvolle Fragen und Logicals. Individuelle Ortsbeschreibungen und Besitzflaggen, die sich auch durch ihre Form unterscheiden. Tatsächlicher Lerntransfer wurde nicht gemessen.

- Geistschmiede: native Vorlagen für Rechnen, eigene Hotseat-Textfragen und den Logikgeist. Letzterer erzeugt Zahlen, die zwei Bedingungen erfüllen müssen, aus einer echten Scratch-Schleife und UND-Verknüpfung. Je eigener Lernstätte ein dauerhafter Schutzgeist, ohne globale oder zugbezogene Höchstzahl. Misslungene Angriffe ändern den Besitz und die Schutzgeister nicht. Brokkolbert löst gegnerische Logikgeister anhand öffentlicher Regeln; er erschafft keine eigenen. Bei seiner erfolgreichen Einnahme bleiben die Parameter des besiegten Geistes erhalten und der Marker zeigt einen Ungeist. Bei menschlicher Rückeroberung in Solo/Schulmission wird die Stätte begeistert und der vorhandene Geist nach Reparatur wieder Schutzgeist. Drei konkrete Reparaturstätten nutzen vorhandene native Aktivitäten. Hotseat bleibt symmetrisch.

## Prüfung und Entwicklung

- python3 build.py (reproduzierbarer Build).
- npm ci --ignore-scripts --no-audit --no-fund; npm test.
- Native Scratch-VM: Regressionstests für Hotseat, Solo, Schulmission, Wegregeln, Ressourcen, Lernhandlungen, Schutzgeister, Rätselrotation und Logicals.
- Browser-Touchtest mit tools/gui_proof.cjs im TurboWarp-Browser; PLAYWRIGHT_MODULE und CHROMIUM können auf vorhandene Installationen verweisen. Erneute grafische Abnahme nach Änderungen separat erforderlich. Keine menschliche Kindererprobung.
- Die neue Version ersetzt die alte Hauptversion. Alte Quelle und Artefakte befinden sich ausschließlich in den Legacy-Zweigen; keine parallele Engine, alte Geistschmiede oder Vorschauinstallation.

- Vereinfachter Werkstatteinstieg: Geist antippen, kleines Plusrätsel aus nativer Vorlage, automatische Vorführung des falschen Falls, richtige Zahl wählen, stationieren. Optionaler echter Scratch-Editorpfad zunächst mit einer Textänderung, danach einer Zahlenänderung; fortgeschrittene manuelle Tests bleiben. Keine eigenständige Programmierleistung allein durch Benutzen der Vorlage.

- Native Geistschmiede mit exponierten Begrüßungs-, Bewegungs-, Schleifen-, Rechen- und Fragefiguren; eigene Textfragegeister ausschließlich im Hotseat, native Scratch-Eingabe, gemeinsame Eroberungsregie. Keine TurboWarp-spezifischen Blöcke.

- Offizieller Scratch-Webeditor: lokaler SB3-Import, Auswahl der ersten Lernfigur, sichtbarer Begrüßungsblock, tatsächliche Textänderung erfolgreich geprüft. Native VM: Bewegung 40→80, Schleife 3→5, eigener Textfragegeist mit veränderter Frage und Lösung, Testantwort, Stationierung und Eroberung bestanden.

## Gemeinsamer nummerierter Geistschmiede-Codebereich
Je Spieler eine Lernfigur mit sechs nummerierten nativen Skripten im linken Codebereich. Technische Ereignisregie steht rechts. Die Bühne verwendet dieselben Nummern. Beide Vorlagen bleiben getrennt editierbar; kein programmgesteuerter Editorwechsel.
