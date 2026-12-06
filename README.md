# Geistreiche 2.0 – Bekämpft die Entgeisterung

**Entwicklungszweig des vollständigen konzeptionellen Neustarts.** Die Fantasykarte ist wieder das Spiel: zwei Reiche, zentrale Buchstabenblume, abwechselnde Expeditionen und Eroberung durch Lernaufgaben.

[Masterplan](ENTWICKLUNGSPLAN.md) · [Implementierungsstand](V2_STATUS.md) · [Erster neuer Scratch-Prototyp](Geistreiche_2_preview.sb3)

Den Prototyp in Scratch 3/TurboWarp öffnen und die grüne Flagge anklicken. Es folgt die gesprochene Lesewahl, die Wahl Einzelspieler oder Hotseat und im Einzelspieler die unabhängig einstellbare Stärke Brokkolberts. Die Blume in der Kartenmitte ist neutral. Ein erfolgreicher Wortfund bringt bis zu drei Honige pro Spieler; Honig wird nur für einen optionalen Aufgabentipp verwendet. Stätten entlang legaler Wege anklicken; richtige Antworten oder erfolgreich ausgeführte Lernhandlungen erobern die Stätte. In der Muffinbank werden Muffins real auf Körbe verteilt. In der Paketgansenpost steuert man die Gans mit Pfeilen oder führt ihre native, im Scratch-Editor editierbare Prozedur Meine Gansenroute aus. Nach dem Wechsel ist die andere Seite dran. Burgsieg oder Gebietsvergleich nach acht Runden.

## Entwicklung

\`\`\`sh
python3 build_v2.py --require-voice
npm ci --ignore-scripts --no-audit --no-fund
npm run test:v2
\`\`\`

Der Generator produziert ein editierbares, vollständig natives SB3 mit eingebetteter Sprache. Die versionierte Sprachbank voice_de.zip erlaubt identische Builds ohne Sprachrenderer. Bei geänderten gesprochenen Texten explizit mit python3 build_v2.py --refresh-voice --voice-renderer /pfad/zu/espeak-ng erneuern. Die synthetische Sprache dient allgemeinen Anweisungen und ersten Wortbeispielen; sie ist kein validierter Lautlehrgang. Die Spielgrafik, Leselernprogression, Aufgabenvielfalt, Balance, vollständige Schulmission und reale Kindererprobung bleiben Entwicklungsaufgaben.

## Legacy

Das alte Hauptspiel und seine Tests sind noch im Entwicklungsbaum, bis der neue Prototyp für den regulären Wechsel abgenommen ist. Sie sind nicht die Spielengine der neuen Version. Das bisherige Main (72df7f59) ist durch die Legacy-Referenz vom 6. Dezember 2026 identifiziert; historische Entwicklungsbranches und lokal gesicherte Arbeitsstände bleiben erhalten. Keine produktive Umschaltung auf den Preview-Stand.
