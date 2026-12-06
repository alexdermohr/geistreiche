# Geistreiche 2.0 – Bekämpft die Entgeisterung

**Das Hauptspiel.** Die Fantasykarte ist wieder das Spiel: zwei Reiche, 28 einnehmbare Stätten, zentrale Buchstabenblume, abwechselnde Expeditionen und Eroberung durch Lernaufgaben.

[Masterplan](ENTWICKLUNGSPLAN.md) · [Implementierungsstand](SPIELSTAND.md) · [Spiel herunterladen](Geistreiche.sb3)

Geistreiche.sb3 in Scratch 3 öffnen (Datei → Von deinem Computer laden) und die grüne Flagge anklicken. Es folgt die gesprochene Lesewahl, die Wahl Einzelspieler, Hotseat oder vier Runden Schulmission und im Einzelspieler die unabhängig einstellbare Stärke Brokkolberts. Die Blume in der Kartenmitte ist neutral und zeigt die anklickbaren Buchstaben während des Kartenaufenthalts. Wörter können direkt auf der Karte zusammengesetzt und geprüft werden, ohne einen Zug zu verbrauchen. Ein erfolgreicher Wortfund bringt bis zu drei Honige pro Spieler; Honig wird nur für einen optionalen Aufgabentipp verwendet. Pro Spielerzug genau höchstens einen direkt verbundenen Nachbarort wählen. Ein eigener Nachbarort wird ohne Aufgabe betreten und verbraucht den Zug; ein fremder Ort wird durch eine richtige Antwort oder Lernhandlung erobert. Ein misslungener Angriff verbraucht den Zug, die Figur bleibt am Ausgangsort. Ein unterlegener Verteidiger wird nicht automatisch versetzt. Goldene Markierungen zeigen erreichbare Nachbarn. In der Muffinbank werden Muffins real auf Körbe verteilt. In der Paketgansenpost steuert man die Gans mit Pfeilen oder führt ihre native, im Scratch-Editor editierbare Prozedur Meine Gansenroute aus. Nach dem Wechsel ist die andere Seite dran. Burgsieg oder Gebietsvergleich nach 16 Runden; in der Schulmission Gebietsvergleich nach vier Runden ohne Burgangriff. Wiederholte Besuche gewöhnlicher Lernstätten wechseln die Aufgabenvariante. Der Leselern-Einstieg führt von Anlauten über Silben zur ersten Wort-Bild-Zuordnung.

## Geistschmiede und Schutzgeister

Die Geistschmiede ist eine freiwillige Nebenquest über den Kartenknopf Schmiede. Der direkte Einsteigerweg: Geist antippen, kleines Rätsel lösen, an einer eigenen Stätte einsetzen. Der Lernweg führt in den normalen Scratch-Editor: HALLO (Begrüßung), BEWEGUNG (Schrittzahl), TANZ (Wiederholung), RÄTSEL (Rechenprogramm), FRAGE (eigene Frage und Lösung). Die relevanten Skripte stehen in den ersten acht Figuren. Jede Programmänderung kann unmittelbar getestet werden. Die Werkstatt prüft richtige und falsche Antworten; der gültige Aufgabenstand wird an einer eigenen unbewachten Stätte stationiert (höchstens eine Stationierung pro Zug). Besitzwechsel erst nach normaler Aufgabe und Schutzgeistaufgabe. Der Rechengeist ist in allen Modi verfügbar. Textfragegeister sind auf Hotseat mit zwei lesenden Kindern begrenzt; faire, eindeutige Fragen und akzeptierte Schreibweisen sind zu vereinbaren. Brokkolbert stationiert noch keine eigenen Geister. Keine TurboWarp-Erweiterung, kein zweiter Editor.

## Entwicklung

\`\`\`sh
python3 build.py --require-voice
npm ci --ignore-scripts --no-audit --no-fund
npm test
\`\`\`

Der Generator produziert ein editierbares, vollständig natives SB3 mit eingebetteter Sprache. Die versionierte Sprachbank voice_de.zip erlaubt identische Builds ohne Sprachrenderer. Bei geänderten gesprochenen Texten explizit mit python3 build.py --refresh-voice --voice-renderer /pfad/zu/espeak-ng erneuern. Die synthetische Sprache dient allgemeinen Anweisungen und ersten Wortbeispielen; sie ist kein validierter Lautlehrgang. Die Spielgrafik, Leselernprogression, Aufgabenvielfalt, Balance, Schutzgeister und reale Kindererprobung bleiben Entwicklungsaufgaben.

## Installation unter Linux
Für den lokalen optionalen Desktop-Start: python3 tools/install.py (mit vorhandenem TurboWarp Desktop als kompatiblem Player). Für die Schulpräsentation die SB3 direkt im offiziellen Scratch-Editor öffnen. Das Spiel liegt danach unter ~/.local/share/geistreiche/Geistreiche.sb3; im Anwendungsmenü heißt es Geistreiche – Bekämpft die Entgeisterung. Kein zweiter Launcher, kein Netzwerk zur Laufzeit. Scratch kann die Datei ebenfalls direkt öffnen und bearbeiten.

## Legacy

Die alte Spielengine und alle alten Tests sind aus dem aktiven Quellbaum entfernt. Historischer Quellstand: [legacy/geistreiche-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/geistreiche-20261206). Bytegenaue frühere Installationsartefakte: [legacy/installed-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/installed-20261206). Die neue Version ist das einzige Hauptspiel. Weitere Entwicklungsarbeiten folgen dem Masterplan.

### Erster Einstieg in die Geistschmiede
Tippe den Geist an. Wähle Rätsel, finde die richtige Zahl und stationiere ihn. Der Geist führt den falschen Testfall selbst vor. Code ändern ist freiwillig: Öffne im echten Scratch-Editor die Figur deines Schutzgeistes und ändere zunächst nur den lila Sage-Block oben in der HALLO-Figur. Teste deinen Geist erneut. Als nächsten Schritt kannst du in Meine Aufgabe die obere Grenze der ersten Zufallszahl (3 zu 4) ändern. Anschließend ausprobieren und beide Antworten testen. Die fertigen Aufgaben bleiben an ihren Stätten erhalten.

### Scratch-Lernwerkstatt
Das Projekt ist eine gewöhnliche Scratch-3-SB3 ohne Erweiterungen. Öffne den Code einer der ersten acht Figuren. HALLO: einen eigenen Gruß schreiben. BEWEGUNG: x um 40 → 80 ändern. TANZ: Wiederhole 3 → 5 ändern. RÄTSEL: eine Zahl oder Rechenregel ändern und beide Antwortfälle testen. FRAGE: im Hotseat zweier lesender Kinder eine eigene Frage und kurze eindeutige Lösung schreiben, in Scratch eingeben und als Schutzgeist einsetzen. Keine Pflicht, alle Übungen vor dem ersten Schutzgeist zu absolvieren. Textfragegeister sind nicht für den Einzelspielermodus vorgesehen.

### Rätselwerkstatt 0.1

Toms 22 humorvolle Quizfragen rotieren an passenden Lernorten nach den vorhandenen Leseraufgaben; Lösungen und fachliche Erklärungen bleiben erhalten. Die Muffinbank erhält das Gänsefest-Motiv. Die drei weiteren alten Muffinrunden (Gänsealarm, Muffin-Murks, Gänsepost) werden nicht als Altcontroller wieder eingeführt. Sie bleiben Ideen für spätere eigenständige Lernhandlungen.

Die Rätselwerkstatt 2.0 überarbeitet zusätzlich 36 bestehende Leseraufgaben; die 22 Varianten aus 0.1 bleiben in der Aufgabenrotation erhalten.

### Rätselvielfalt 3.0

Zwei neue, ortsbezogene Leser-Rätsel für jeden der 30 Kartenorte (28 Lernstätten und zwei Burgen). Jede Leserrotation enthält mindestens drei verschiedene Herausforderungen, einschließlich der nativen Muffin- und Gansenaufgabe bei ihrem ersten Besuch; die Einsteigerrotation enthält mindestens zwei. Pro Spieler und Ort wird bis zum Ende der jeweiligen Aufgabenbank ohne Wiederholung rotiert. Ein Leser-Rätsel aus einer anderen Stätte wird nicht mehr als Ersatz für die eigene Aufgabenbank verwendet. Die neuen Aufgaben kombinieren Sachrechnen, Größen, Geometrie, Rechtschreibung, Textverständnis, Logik, Natur und Technik; mit kurzen Hilfen und Erklärungen. 
