# Geistreiche – Bekämpft die Entgeisterung

Eine native Scratch-3-Fantasy-Lernspielwelt für die vierte Klasse. Der aktuelle Entwicklungsstand beginnt mit der kleinen Mission **Die verlorene Paketgans**. Kinder wenden Mathematik handelnd an, bilden Wörter, planen eine echte Paketroute und können ihre Figuren und Programme im Scratch-Editor verändern.

## Spielen

- [Geistreiche.sb3](Geistreiche.sb3) herunterladen, in Scratch 3 oder TurboWarp öffnen und die grüne Flagge anklicken.
- **Paketgans · sofort** startet ohne Einrichtung. **Paketgans · eigener Held** erlaubt die Wahl der Spielfigur.
- Die Muffinbank enthält vier Lernhandlungen; die zentrale Buchstabenblume bleibt während der Aufgabe benutzbar. Ein neuer Wortfund gibt bis zum Vorratsmaximum von drei genau einen Honig, keine XP. Bis zu drei gestufte Hilfen je Aufgabe kosten je einen Honig, Wiederaufrufe nichts.
- Die gepackten Boxen werden tatsächlich verbraucht: drei ins Dorf oder zwei ins Dorf und eine zum Weiler. Ohne neue Ladung keine weitere Zustellung.
- Klicke die Paketgans auf der Route. Ihr eigener Scratch-Block **Meine Paketgansroute** bestimmt die Wegpunkte. Der native Prüfer kontrolliert gültige Nachbarfelder, das Hindernis und das Ziel.
- Im echten Scratch-Editor lassen sich Kostüme, die Begrüßung und die Routenblöcke verändern. Die separate [native Geistschmiede](Geistreiche_Geistschmiede.sb3) bleibt als frei editierbares Übungsprojekt erhalten.

Die bisherige Schulmission, Kampagne und Hotseat sind weiterhin als Übergangs-/Vergleichsbestand verfügbar. Sie nutzen noch die alte Karten- und Hain-Oberfläche, aber nicht mehr die künstliche Blockmagie. Die neue Paketgans-Region ist noch nicht mit dem Gegner- und Hotseat-Spielkern vereinheitlicht. Eine menschliche Unterrichtserprobung steht aus.

## Entwicklung

\`\`\`sh
python3 build.py
npm ci --ignore-scripts --no-audit --no-fund
npm test
npm run test:campaign:hotseat
\`\`\`

Der gemeinsame Generator erzeugt beide SB3-Dateien deterministisch, ohne Scratch-Erweiterungen oder Laufzeit-Skriptimport. Die VM-Tests prüfen die native Laufzeit; die lokale Browserprüfung in \`tools/gui_proof.py\` verwendet echte Touch-Ereignisse und Playwright/Chromium/TurboWarp. Sie erfordert eine funktionierende Browserinstallation und Netzwerkzugang zu TurboWarp. Die Browserprüfung ist keine Kindererprobung.

[Spielanleitung](SPIELEN.md) · [Native Werkstatt](WERKSTATT.md) · [Konsolidierter Masterplan](ENTWICKLUNGSPLAN.md) · [Historische Balanceanalyse](BALANCE.md)
