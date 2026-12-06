# Geistreiche 2.0 – Bekämpft die Entgeisterung

**Das Hauptspiel.** Die Fantasykarte ist wieder das Spiel: zwei Reiche, zentrale Buchstabenblume, abwechselnde Expeditionen und Eroberung durch Lernaufgaben.

[Masterplan](ENTWICKLUNGSPLAN.md) · [Implementierungsstand](SPIELSTAND.md) · [Spiel herunterladen](Geistreiche.sb3)

Geistreiche.sb3 in Scratch 3/TurboWarp öffnen und die grüne Flagge anklicken. Es folgt die gesprochene Lesewahl, die Wahl Einzelspieler, Hotseat oder vier Runden Schulmission und im Einzelspieler die unabhängig einstellbare Stärke Brokkolberts. Die Blume in der Kartenmitte ist neutral. Ein erfolgreicher Wortfund bringt bis zu drei Honige pro Spieler; Honig wird nur für einen optionalen Aufgabentipp verwendet. Stätten entlang legaler Wege anklicken; richtige Antworten oder erfolgreich ausgeführte Lernhandlungen erobern die Stätte. In der Muffinbank werden Muffins real auf Körbe verteilt. In der Paketgansenpost steuert man die Gans mit Pfeilen oder führt ihre native, im Scratch-Editor editierbare Prozedur Meine Gansenroute aus. Nach dem Wechsel ist die andere Seite dran. Burgsieg oder Gebietsvergleich nach acht Runden; in der Schulmission Gebietsvergleich nach vier Runden ohne Burgangriff. Wiederholte Besuche gewöhnlicher Lernstätten wechseln die Aufgabenvariante. Der Leselern-Einstieg führt von Anlauten über Silben zur ersten Wort-Bild-Zuordnung.

## Entwicklung

\`\`\`sh
python3 build.py --require-voice
npm ci --ignore-scripts --no-audit --no-fund
npm test
\`\`\`

Der Generator produziert ein editierbares, vollständig natives SB3 mit eingebetteter Sprache. Die versionierte Sprachbank voice_de.zip erlaubt identische Builds ohne Sprachrenderer. Bei geänderten gesprochenen Texten explizit mit python3 build.py --refresh-voice --voice-renderer /pfad/zu/espeak-ng erneuern. Die synthetische Sprache dient allgemeinen Anweisungen und ersten Wortbeispielen; sie ist kein validierter Lautlehrgang. Die Spielgrafik, Leselernprogression, Aufgabenvielfalt, Balance, Schutzgeister und reale Kindererprobung bleiben Entwicklungsaufgaben.

## Installation unter Linux
Mit installiertem TurboWarp Desktop: python3 tools/install.py. Das Spiel liegt danach unter ~/.local/share/geistreiche/Geistreiche.sb3; im Anwendungsmenü heißt es Geistreiche – Bekämpft die Entgeisterung. Kein zweiter Launcher, kein Netzwerk zur Laufzeit. Scratch kann die Datei ebenfalls direkt öffnen und bearbeiten.

## Legacy

Die alte Spielengine und alle alten Tests sind aus dem aktiven Quellbaum entfernt. Historischer Quellstand: [legacy/geistreiche-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/geistreiche-20261206). Bytegenaue frühere Installationsartefakte: [legacy/installed-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/installed-20261206). Die neue Version ist das einzige Hauptspiel. Weitere Entwicklungsarbeiten folgen dem Masterplan.
