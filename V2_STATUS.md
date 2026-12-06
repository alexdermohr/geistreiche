# Geistreiche 2.0 – erster vertikaler Schnitt

Der neue Generator build_v2.py ist eine unabhängige native Scratch-Implementierung. Das Artefakt Geistreiche_2_preview.sb3 ist ausdrücklich ein Entwicklungsprototyp; die alte Geistreiche.sb3 und der alte Generator bleiben bis zur neuen Abnahme unverändert. Legacy ist separat gesichert.

- 2 Burgen, 8 Stätten, echte graphbasierte Erreichbarkeit mit Transit durch eigene Stätten; sichtbare Heldenreise und Zugwechsel.
- Solo und Hotseat, je Spieler Lesewahl und Honig, Besitz, Fehlversuch ohne Besitzwechsel, Pass, Rundenlimit und Burgsieg.
- Zentrale Buchstabiene, auch während einer Herausforderung erreichbar. Reader-Wörter oder erste einfache Wörter; Honig auf drei begrenzt, für einen optionalen Tipp.
- Gesprochenes Onboarding, Aufgaben, Rückmeldung und Wortbeispiele aus versionierter Offline-Sprachbank. Drei Einstiegsaufgaben mit Fehlerkorrektur und überspringbarer Einführung. WAVs werden eingebettet; normale Builds erfordern die vollständige Bank, aber keinen Renderer. Signalton nur mit explizitem --no-voice zur Diagnose. Keine fachlich validierte Lautaufnahme, keine Mikrofonpflicht.
- 8 fachlich unterschiedliche Beispielstätten mit je zwei Aufgabenvarianten; noch kein vollständiger Leselernlehrgang, keine adaptive Progression, keine native Kinderwerkstatt, kein nachgewiesener Lerntransfer. Aufgabe pro Ort ist im Prototyp begrenzt und muss für Wiederholung und Eroberungsbalance erweitert werden.
- Regelgegner wählt legale Ziele anhand Besitz/Erreichbarkeit, Rechenantwort beim Muffinort unabhängig, sonst zunächst begrenzte Antwortwahl. Keine Lösungsschlüsselabfrage bei Auswahl; Bewertung gemeinsam.
- Tests: python3 build_v2.py --require-voice; node test_v2.cjs mit Scratch-VM und Scratch-Storage. Browser-, Audio- und Kindererprobung gesondert.

## Verifizierter Zwischenstand

Die native Scratch-VM hat eine vollständige Hotseat-Partie (inkl. Gebietseroberung, ungültigem Ziel, Abbruch, Fehlschlag, persönlichem Honig und Rundenende) und einen Solo-Einstieg ohne Lesekenntnisse inklusive tatsächlichem Gegenzug bestanden. Offline-Sprachbank mit lokal vorhandenem eSpeak NG erzeugt; nachfolgender Build ohne Renderer ergab denselben SHA-256. Die erweiterte VM-Prüfung umfasst falsche und korrigierte Lautzuordnung. Echte Browserprüfung (tools/gui_v2.cjs): 13 Bildschirmaufnahmen, tatsächliche Touch-Eingaben, Lautaufgaben mit Korrektur, Hotseat, MAMA-Wortfund und Honig, Muffinaufgabe mit Tipp und Eroberung, Spielerwechsel; 23 gestartete Audiopuffer bei laufendem Audiokontext, keine Browserfehler. Keine menschliche Hör-, Grafik- oder Kindererprobung. Reproduzierbarkeit: Build zweimal ausführen, Hash vergleichen.
