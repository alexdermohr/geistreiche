# Geistreiche 2.0 – Bekämpft die Entgeisterung

**Das Hauptspiel.** Die Fantasykarte ist wieder das Spiel: zwei Reiche, 28 einnehmbare Stätten, zentrale Buchstabenblume, abwechselnde Expeditionen und Eroberung durch Lernaufgaben.

[Masterplan](ENTWICKLUNGSPLAN.md) · [Implementierungsstand](SPIELSTAND.md) · [Spiel herunterladen](Geistreiche.sb3)

Geistreiche.sb3 in Scratch 3/TurboWarp öffnen und die grüne Flagge anklicken. Es folgt die gesprochene Lesewahl, die Wahl Einzelspieler, Hotseat oder vier Runden Schulmission und im Einzelspieler die unabhängig einstellbare Stärke Brokkolberts. Die Blume in der Kartenmitte ist neutral und zeigt die anklickbaren Buchstaben während des Kartenaufenthalts. Wörter können direkt auf der Karte zusammengesetzt und geprüft werden, ohne einen Zug zu verbrauchen. Ein erfolgreicher Wortfund bringt bis zu drei Honige pro Spieler; Honig wird nur für einen optionalen Aufgabentipp verwendet. Stätten entlang legaler Wege anklicken; richtige Antworten oder erfolgreich ausgeführte Lernhandlungen erobern die Stätte. In der Muffinbank werden Muffins real auf Körbe verteilt. In der Paketgansenpost steuert man die Gans mit Pfeilen oder führt ihre native, im Scratch-Editor editierbare Prozedur Meine Gansenroute aus. Nach dem Wechsel ist die andere Seite dran. Burgsieg oder Gebietsvergleich nach 16 Runden; in der Schulmission Gebietsvergleich nach vier Runden ohne Burgangriff. Wiederholte Besuche gewöhnlicher Lernstätten wechseln die Aufgabenvariante. Der Leselern-Einstieg führt von Anlauten über Silben zur ersten Wort-Bild-Zuordnung.

## Geistschmiede und Schutzgeister

Die Geistschmiede ist eine freiwillige Nebenquest über den Kartenknopf Schmiede, keine einnehmbare Stätte. Wähle im normalen Scratch-/TurboWarp-Editor die Figur 1 HALLO Blau bzw. 2 HALLO Rot für die Begrüßung, 3 RÄTSEL Blau bzw. 4 RÄTSEL Rot für die Aufgaben. Native Blöcke dem direkt sichtbaren Sage-Block, Meine Aufgabe und Meine Antwortprüfung vermitteln Ereignisse, Schleifen, Variablen, Zufall, Rechenoperatoren und Bedingungen. Die in der Werkstatt erzeugte Aufgabe muss mit einer richtigen und einer falschen Antwort geprüft werden. Der gültige Aufgabenstand wird an einer eigenen unbewachten Stätte stationiert (höchstens eine Stationierung pro Zug); ein gegnerischer Angriff muss die normale Aufgabe und danach die Schutzgeistaufgabe lösen. Der bestehende Schutzgeist bleibt bei Misserfolg erhalten und wird bei Besitzwechsel entfernt. Der erste Geisttyp ist ein Rechengeist mit Addition oder Multiplikation ganzer Zahlen 1–9. Die native Programmvorlage ist frei editierbar, der stationierte Aufgabenstand bleibt stabil. Noch keine freie Ausführung beliebigen fremden Codes, keine anderen Geisttypen und keine KI-Stationierung.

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

### Erster Einstieg in die Geistschmiede
Tippe den Geist an. Wähle Rätsel, finde die richtige Zahl und stationiere ihn. Der Geist führt den falschen Testfall selbst vor. Code ändern ist freiwillig: Öffne im echten Scratch-Editor die Figur deines Schutzgeistes und ändere zunächst nur den lila Sage-Block oben in der HALLO-Figur. Teste deinen Geist erneut. Als nächsten Schritt kannst du in Meine Aufgabe die obere Grenze der ersten Zufallszahl (3 zu 4) ändern. Anschließend ausprobieren und beide Antworten testen. Die fertigen Aufgaben bleiben an ihren Stätten erhalten.
