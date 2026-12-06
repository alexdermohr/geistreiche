# Geistreiche 2.0 – Bekämpft die Entgeisterung

**Das Hauptspiel.** Die Fantasykarte ist wieder das Spiel: zwei Reiche, 28 einnehmbare Stätten, zentrale Buchstabenblume, abwechselnde Expeditionen und Eroberung durch Lernaufgaben.

[Masterplan](ENTWICKLUNGSPLAN.md) · [Implementierungsstand](SPIELSTAND.md) · [Spiel herunterladen](Geistreiche.sb3)

Geistreiche.sb3 in Scratch 3 öffnen (Datei → Von deinem Computer laden) und die grüne Flagge anklicken. Es folgt die gesprochene Lesewahl, die Wahl Einzelspieler, Hotseat oder vier Runden Schulmission und im Einzelspieler die unabhängig einstellbare Stärke Brokkolberts. Die Blume in der Kartenmitte ist neutral und zeigt die anklickbaren Buchstaben während des Kartenaufenthalts. Wörter können direkt auf der Karte zusammengesetzt und geprüft werden, ohne einen Zug zu verbrauchen. Ein erfolgreicher Wortfund bringt bis zu drei Honige pro Spieler; Honig wird nur für einen optionalen Aufgabentipp verwendet. Pro Spielerzug genau höchstens einen direkt verbundenen Nachbarort wählen. Ein eigener Nachbarort wird ohne Aufgabe betreten und verbraucht den Zug; ein fremder Ort wird durch eine richtige Antwort oder Lernhandlung erobert. Ein misslungener Angriff verbraucht den Zug, die Figur bleibt am Ausgangsort. Ein unterlegener Verteidiger wird nicht automatisch versetzt. Goldene Markierungen zeigen erreichbare Nachbarn. In der Muffinbank werden Muffins real auf Körbe verteilt. In der Paketgansenpost steuert man die Gans mit Pfeilen oder führt ihre native, im Scratch-Editor editierbare Prozedur Meine Gansenroute aus. Nach dem Wechsel ist die andere Seite dran. Burgsieg oder Gebietsvergleich nach 16 Runden; in der Schulmission Gebietsvergleich nach vier Runden ohne Burgangriff. Wiederholte Besuche gewöhnlicher Lernstätten wechseln die Aufgabenvariante. Der Leselern-Einstieg führt von Anlauten über Silben zur ersten Wort-Bild-Zuordnung.

## Geistschmiede und Schutzgeister

Die Geistschmiede ist eine freiwillige Nebenquest. Der direkte Einsteigerweg: Geist antippen, kleines Rätsel lösen, an einer eigenen Stätte einsetzen. Für den Lernweg im normalen Scratch-Editor nur einmal die Figur GEISTSCHMIEDE Blau bzw. Rot wählen. Links stehen sechs nummerierte native Skripte: 1 Begrüßen, 2 Bewegen, 3 Tanzen, 4 Rechnen, 5 Eigene Frage, 6 Antwort prüfen. Die Bühne verwendet dieselben Nummern; technische Ereignisskripte stehen rechts abseits. Beide Spieler können ihre Vorlagen getrennt bearbeiten. Der Rechengeist ist in allen Modi verfügbar. Textfragegeister sind auf zwei lesende Kinder im Hotseat begrenzt. Stationierung höchstens einmal pro Zug an einer eigenen unbewachten Stätte; Eroberung erst nach normaler Aufgabe und Schutzgeistaufgabe.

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

### Geistschmiede: die sechs Übungen
Im Scratch-Editor links Code öffnen und eine der beiden ersten Figuren GEISTSCHMIEDE Blau oder Rot wählen. Nummer 1: Gruß verändern. Nummer 2: 40 → 80. Nummer 3: Wiederhole 3 → 5. Nummer 4: Zufallsgrenzen ändern und testen. Nummer 5: eine eigene Frage und Lösung im Hotseat erfinden. Nummer 6: die native Wenn-dann-sonst-Antwortprüfung untersuchen. Nicht alle Übungen sind vor dem ersten Schutzgeist erforderlich. Auf kleineren Bildschirmen mit der normalen Scratch-Minus-Schaltfläche herauszoomen. Keine Editorerweiterung.

### Rätselwerkstatt 0.1

Toms 22 humorvolle Quizfragen rotieren an passenden Lernorten nach den vorhandenen Leseraufgaben; Lösungen und fachliche Erklärungen bleiben erhalten. Die Muffinbank erhält das Gänsefest-Motiv. Die drei weiteren alten Muffinrunden (Gänsealarm, Muffin-Murks, Gänsepost) werden nicht als Altcontroller wieder eingeführt. Sie bleiben Ideen für spätere eigenständige Lernhandlungen.

Die Rätselwerkstatt 2.0 überarbeitet zusätzlich 36 bestehende Leseraufgaben; die 22 Varianten aus 0.1 bleiben in der Aufgabenrotation erhalten.

### Rätselvielfalt 3.0

Zwei neue, ortsbezogene Leser-Rätsel für jeden der 30 Kartenorte (28 Lernstätten und zwei Burgen). Jede Leserrotation enthält mindestens drei verschiedene Herausforderungen, einschließlich der nativen Muffin- und Gansenaufgabe bei ihrem ersten Besuch; die Einsteigerrotation enthält mindestens zwei. Pro Spieler und Ort wird bis zum Ende der jeweiligen Aufgabenbank ohne Wiederholung rotiert. Ein Leser-Rätsel aus einer anderen Stätte wird nicht mehr als Ersatz für die eigene Aufgabenbank verwendet. Die neuen Aufgaben kombinieren Sachrechnen, Größen, Geometrie, Rechtschreibung, Textverständnis, Logik, Natur und Technik; mit kurzen Hilfen und Erklärungen. 

### Logicals 1.0

Zwölf neue, eindeutig geprüfte Reihenfolge- und Zuordnungsrätsel in Bibliothek, Runenwerk, Wortdorf, Rätselhöhle, Kartenwald und Märcheneck, je zwei zusätzliche Varianten in der bestehenden Leserrotation. Zwei Karten antippen, um sie zu tauschen; die obere Zeile benennt die Position oder die Figur. Prüfen und Tipp markieren bei einem Fehler die erste verletzte Regel, ohne die Lösung zu verraten. Bei korrekter Zuordnung ermöglicht Prüfen die reguläre Eroberung einschließlich Schutzgeist. Die Blume kann ohne Verlust der Zuordnung geöffnet werden. Brokkolbert testet unabhängig gemischte Kandidaten anhand derselben Hinweise. Keine zweite Engine oder Auswahl vorgefertigter Reihenfolgen. 

Daten- und Eindeutigkeitstests: `python3 -m unittest test_logicals`; nativer Test: `node test_vm.cjs logical`. Die 3–4 Karten sind der Einstieg; mehrdimensionale Einsteinraster und Ausschlussmarkierungen folgen später.

### Operation Honigwabe und Wissenskompass – erster Ausbauschritt

12 persönlich wechselbare Buchstabenblüten, 631 verschiedene kuratierte Wortformen (707 Blütenzuordnungen). Mitte muss vorkommen, mindestens drei Buchstaben, Wiederholungen erlaubt. Ein Wort gibt pro Spieler und Partie nur einmal Honig, unabhängig von der Blüte; maximal drei Honige gleichzeitig. Fehlende Mitte und unbekannte Wörter werden unterschieden; unbekannt bedeutet nicht falsch geschrieben. Fehlerhafte Eingabe bleibt korrigierbar. Der Einsteigerpfad bleibt vorerst unverändert. Persönlicher Fundzähler in der Blume. Die bestehende Sprachbank wird nicht erweitert; neue Wörter sind textbasiert. 

Wissenskompass-Grundlage: pro Spieler und Aufgabe getrennte Listen für Prüfungen, Erfolge, selbstständige Erfolge (keine frühere Fehlprüfung oder Hilfe in der Begegnung) und Hilfen. Erfolge werden beim fachlichen Aufgabenabschluss verbucht, nicht beim Besitzwechsel. Nur menschliche Spieler, nur innerhalb der Partie, keine Noten oder Diagnostik; noch keine adaptive Aufgabenauswahl. 

Tests: `python3 -m unittest test_flower_bank`, `node test_vm.cjs flower`.
