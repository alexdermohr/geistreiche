# Geistreiche 2.0 – erster vertikaler Schnitt

Der neue Generator build_v2.py ist eine unabhängige native Scratch-Implementierung. Das Artefakt Geistreiche_2_preview.sb3 ist ausdrücklich ein Entwicklungsprototyp; die alte Geistreiche.sb3 und der alte Generator bleiben bis zur neuen Abnahme unverändert. Legacy ist separat gesichert.

- 2 Burgen, 8 Stätten, echte graphbasierte Erreichbarkeit mit Transit durch eigene Stätten; sichtbare Heldenreise und Zugwechsel.
- Solo und Hotseat, je Spieler Lesewahl und Honig, Besitz, Fehlversuch ohne Besitzwechsel, Pass, Rundenlimit und Burgsieg.
- Zentrale Buchstabiene, auch während einer Herausforderung erreichbar. Reader-Wörter oder erste einfache Wörter; Honig auf drei begrenzt, für einen optionalen Tipp.
- Gesprochenes Onboarding und Aufgaben, wenn espeak-ng/espeak im Build verfügbar ist. WAVs werden eingebettet; ohne Renderer nur Signalton, ausdrücklich kein barrierefreier Release. Die Sprachsynthese ist keine fachlich validierte Lautaufnahme. Keine Mikrofonpflicht.
- 8 fachlich unterschiedliche Beispielstätten mit je zwei Aufgabenvarianten; noch kein vollständiger Leselernlehrgang, keine adaptive Progression, keine native Kinderwerkstatt, kein nachgewiesener Lerntransfer. Aufgabe pro Ort ist im Prototyp begrenzt und muss für Wiederholung und Eroberungsbalance erweitert werden.
- Regelgegner wählt legale Ziele anhand Besitz/Erreichbarkeit, Rechenantwort beim Muffinort unabhängig, sonst zunächst begrenzte Antwortwahl. Keine Lösungsschlüsselabfrage bei Auswahl; Bewertung gemeinsam.
- Tests: python3 build_v2.py [--require-voice]; node test_v2.cjs mit Scratch-VM und Scratch-Storage. Browser-, Audio- und Kindererprobung gesondert.

## Verifizierter Zwischenstand

Die native Scratch-VM hat eine vollständige Hotseat-Partie (inkl. Gebietseroberung, ungültigem Ziel, Abbruch, Fehlschlag, persönlichem Honig und Rundenende) und einen Solo-Einstieg ohne Lesekenntnisse inklusive tatsächlichem Gegenzug bestanden. Offline-Sprachbuild über nix shell nixpkgs#espeak-ng erfolgreich. Noch keine reale grafische Touch- oder Höraufnahme; keine Kindererprobung.
