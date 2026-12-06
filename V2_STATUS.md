# Geistreiche 2.0 – spielbare Vorschau

Der Generator build_v2.py ist eine unabhängige native Scratch-Implementierung, kein Umbau der Paketgans-Region. Geistreiche_2_preview.sb3 ist eine separat installierbare Vorschau; die bisherige Hauptversion bleibt erhalten.

## Inhalt

- Zwei Burgen, acht Lernstätten, gemeinsame Karte, echte graphbasierte Erreichbarkeit mit Transit durch eigene Stätten; sichtbare Heldenreise und Zugwechsel.
- Solo und Hotseat, je Spieler Lesewahl und Honig, Besitz, Fehlversuch ohne Besitzwechsel, Pass, acht Runden oder Burgsieg; eindeutiger Endbildschirm. Brokkolbert mit eigener Figur, drei separat wählbaren Schwierigkeitsstufen, graphbasierter Zielwahl und eigener Antwortlogik (Rechenregeln/Wissensannahmen, kein Zugriff auf den Lösungsschlüssel zur Antwortwahl).
- Zentrale Buchstabiene, auch während Lernhandlungen erreichbar; individuelle Wortfunde und maximal drei Honige für optionale Hilfen, kein Wort-XP. Sprachbeispiele beim Antippen im Anfängerpfad, Rücklesen gebildeter Wörter.
- Gesprochenes Onboarding, Aufgaben, Rückmeldung und Wortbeispiele aus versionierter Offline-Sprachbank. Drei Einstiegsaufgaben mit Fehlerkorrektur und überspringbarer Einführung. WAVs im SB3, kein Sprachrenderer zur Laufzeit oder für normale Builds. Signalton nur mit explizitem --no-voice zur Diagnose. Keine fachlich validierte Lautaufnahme, keine Mikrofonpflicht.
- Muffinbank: zwölf Muffins real auf drei Körbe verteilen, zurücknehmen, prüfen, korrigieren; Wortblume unterbricht, ohne die Verteilung zurückzusetzen.
- Paketgansenpost: tatsächliche Hindernisse und Bewegung, direkt steuerbar; native Scratch-Prozedur Meine Gansenroute mit editierbaren Aufrufen nach Norden/Osten/Süden/Westen. Das Ausgangsprogramm scheitert am Felsen; ein geändertes gültiges Programm führt zur Eroberung. Kein künstlicher Interpreter. Die VM-Prüfung verändert echte native Prozeduraufrufe und führt das Programm erneut aus. Die GUI-Prüfung führt das blockierte Programm aus und navigiert anschließend manuell zum Ziel.
- Sonstige Stätten: je zwei exemplarische Aufgabenvarianten. Noch kein vollständiger systematischer Leselernlehrgang, keine adaptive Progression, keine vollständige Schulmission oder differenzierte Schutzgeister/Heldenentwicklung. Weitere Aufgabenvarianten, Gestaltung und Balance sind erforderlich; tatsächlicher Lerntransfer wurde nicht gemessen.

## Prüfung und Entwicklung

- python3 build_v2.py --require-voice (kein Renderer nötig, reproduzierbarer Build mit voice_de.zip).
- npm ci --ignore-scripts --no-audit --no-fund; npm run test:v2.
- Native Scratch-VM: vollständige Hotseat-Partie inklusive Wegregeln, Abbruch, falsche Antwort, persönliche Ressourcen, realer Verteilung, korrigiertem nativem Gansenprogramm und Spielende; vollständige Solo-Partie mit Leselern-Einstieg und Brokkolbert. VM-Test ohne Rendering-/Audioengine.
- Echte Touchprüfung mit tools/gui_v2.cjs im TurboWarp-Browser; PLAYWRIGHT_MODULE und CHROMIUM können auf vorhandene Installationen verweisen. Die Prüfung umfasst tatsächlich abgespielte Audiopuffer bei laufendem Audiokontext, Leselern-Einstieg, Wortbildung, Honig, Eroberung, Spielerwechsel, blockiertes Gansenprogramm, gültigen manuellen Weg, Muffinverteilung und Korrektur. Keine menschliche Hör-/Grafik-/Kindererprobung.
- Die alte Spielengine bleibt bis zur vollständigen V2-Abnahme Referenz im Entwicklungszweig. Der historische Main-Stand ist im Legacy-Branch gesichert. Kein Produktionswechsel durch die Vorschau.
