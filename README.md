# Geistreiche 2.0 – Bekämpft die Entgeisterung

**Das Hauptspiel.** Die Fantasykarte ist wieder das Spiel: zwei Reiche, 28 einnehmbare Stätten, zentrale Buchstabenblume, abwechselnde Expeditionen und Eroberung durch Lernaufgaben.

[Masterplan](ENTWICKLUNGSPLAN.md) · [Implementierungsstand](SPIELSTAND.md) · [Spiel herunterladen](Geistreiche.sb3)

Geistreiche.sb3 in Scratch 3 öffnen (Datei → Von deinem Computer laden) und die grüne Flagge anklicken. Es folgt die Wahl Einzelspieler, Hotseat oder vier Runden Schulmission und im Einzelspieler die unabhängig einstellbare Stärke Brokkolberts. Die Blume in der Kartenmitte ist neutral und zeigt die anklickbaren Buchstaben während des Kartenaufenthalts. Wörter können direkt auf der Karte zusammengesetzt und geprüft werden, ohne einen Zug zu verbrauchen. Ein erfolgreicher Wortfund bringt bis zu drei Honige pro Spieler; Honig wird nur für einen optionalen Aufgabentipp verwendet. Pro Spielerzug genau höchstens einen direkt verbundenen Nachbarort wählen. Ein eigener Nachbarort wird ohne Aufgabe betreten und verbraucht den Zug; ein fremder Ort wird durch eine richtige Antwort oder Lernhandlung erobert. Ein misslungener Angriff verbraucht den Zug, die Figur bleibt am Ausgangsort. Ein unterlegener Verteidiger wird nicht automatisch versetzt. Goldene Markierungen zeigen erreichbare Nachbarn. In der Muffinbank werden Muffins real auf Körbe verteilt. In der Paketgansenpost steuert man die Gans mit Pfeilen oder führt ihre native, im Scratch-Editor editierbare Prozedur Meine Gansenroute aus. Nach dem Wechsel ist die andere Seite dran. Burgsieg oder Gebietsvergleich nach 16 Runden; in der Schulmission Gebietsvergleich nach vier Runden ohne Burgangriff. Wiederholte Besuche gewöhnlicher Lernstätten wechseln die Aufgabenvariante.

## Geistschmiede und Schutzgeister

Die Geistschmiede ist eine freiwillige Nebenquest. Der direkte Einsteigerweg: Geist antippen, kleines Rätsel lösen, an einer eigenen Stätte einsetzen. Für den Lernweg im normalen Scratch-Editor nur einmal die Figur GEISTSCHMIEDE Blau bzw. Rot wählen. Im linken Codebereich stehen sieben nummerierte native Skripte: 1 Begrüßen, 2 Bewegen, 3 Tanzen, 4 Rechnen, 5 Eigene Frage, 6 Antwort prüfen, 7 Logikgeist. Die Bühne verwendet dieselben Nummern; technische Ereignisskripte stehen rechts abseits. Beide Spieler können ihre Vorlagen getrennt bearbeiten. Rechen- und Logikgeister sind in allen Modi verfügbar; Textfragegeister im Hotseat. Der Logikgeist verlangt zwei gleichzeitig erfüllte Bedingungen und erzeugt plausible falsche Antworten. Je eigener Lernstätte ist ein dauerhaft wirksamer Schutzgeist erlaubt, ohne Höchstzahl je Reich, Zuglimit oder Verbrauch. Burgen bleiben ausgenommen. Erst normale Aufgabe, dann Geistaufgabe. Misslungene Angriffe verändern weder Besitz noch Geist. Brokkolbert erschafft keine eigenen Schutzgeister. [Mechanik und weitere Entwicklung](SCHUTZGEISTER.md).

## Entgeisterung und Begeisterung

Im Einzelspiel und in der Schulmission entgeistert Brokkolbert eine Stätte durch ihre erfolgreiche Einnahme. Die Karte zeigt die Stätte verdunkelt und einen besiegten Schutzgeist als Ungeist. Die Rückeroberung begeistert die Stätte, die wieder ihre normale Gestalt erhält. Die Muffinbank beginnt entgeistert mit zwölf Muffins in einem Korb; die Gansenpost erhält eine verdorbene native Route, das Runenwerk eine durcheinandergebrachte Zuordnung. Andere Stätten nutzen zunächst ihre bestehende ortsbezogene Aufgabenrotation. Ein vorhandener Ungeist wird anschließend durch echte native Operator-Tests repariert und behält seine ursprünglich gespeicherten Parameter. Kein zusätzlicher Ressourcenmechanismus. Im Hotseat bleibt der Besitzwechsel symmetrisch; Textfragegeister werden dort wie bisher beim Verlust der Stätte entfernt.

## Entwicklung

\`\`\`sh
python3 build.py
npm ci --ignore-scripts --no-audit --no-fund
npm test
\`\`\`

Der Generator produziert ein editierbares, vollständig natives und reproduzierbares SB3 ohne externe Laufzeitabhängigkeiten. Die Spielgrafik, Aufgabenvielfalt, Balance, Schutzgeister und reale Kindererprobung bleiben Entwicklungsaufgaben.

## Installation unter Linux
Für den lokalen optionalen Desktop-Start: python3 tools/install.py (mit vorhandenem TurboWarp Desktop als kompatiblem Player). Für die Schulpräsentation die SB3 direkt im offiziellen Scratch-Editor öffnen. Das Spiel liegt danach unter ~/.local/share/geistreiche/Geistreiche.sb3; im Anwendungsmenü heißt es Geistreiche – Bekämpft die Entgeisterung. Kein zweiter Launcher, kein Netzwerk zur Laufzeit. Scratch kann die Datei ebenfalls direkt öffnen und bearbeiten.

## Legacy

Die alte Spielengine und alle alten Tests sind aus dem aktiven Quellbaum entfernt. Historischer Quellstand: [legacy/geistreiche-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/geistreiche-20261206). Bytegenaue frühere Installationsartefakte: [legacy/installed-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/installed-20261206). Die neue Version ist das einzige Hauptspiel. Weitere Entwicklungsarbeiten folgen dem Masterplan.

### Geistschmiede: die sieben Übungen
Im Scratch-Editor links Code öffnen und eine der beiden ersten Figuren GEISTSCHMIEDE Blau oder Rot wählen. Nummer 1: Gruß verändern. Nummer 2: 40 → 80. Nummer 3: Wiederhole 3 → 5. Nummer 4: Zufallsgrenzen ändern und testen. Nummer 5: eine eigene Frage und Lösung im Hotseat erfinden. Nummer 6: die native Wenn-dann-sonst-Antwortprüfung untersuchen. Nummer 7: die Zufallsgrenzen des Logikgeistes verändern, die Schleife mit UND-Bedingung verstehen und richtige/falsche Antworten testen. Nicht alle Übungen sind vor dem ersten Schutzgeist erforderlich. Auf kleineren Bildschirmen mit der normalen Scratch-Minus-Schaltfläche herauszoomen. Keine Editorerweiterung.

### Rätselwerkstatt 0.1

Toms 22 humorvolle Quizfragen rotieren an passenden Lernorten nach den vorhandenen Aufgaben; Lösungen und fachliche Erklärungen bleiben erhalten. Die Muffinbank erhält das Gänsefest-Motiv. Die drei weiteren alten Muffinrunden (Gänsealarm, Muffin-Murks, Gänsepost) werden nicht als Altcontroller wieder eingeführt. Sie bleiben Ideen für spätere eigenständige Lernhandlungen.

Die Rätselwerkstatt 2.0 überarbeitet zusätzlich 36 bestehende Aufgaben; die 22 Varianten aus 0.1 bleiben in der Aufgabenrotation erhalten.

### Rätselvielfalt 3.0

Zwei neue, ortsbezogene Rätsel für jeden der 30 Kartenorte (28 Lernstätten und zwei Burgen). Jede Aufgabenrotation enthält mindestens drei verschiedene Herausforderungen, einschließlich der nativen Muffin- und Gansenaufgabe bei ihrem ersten Besuch. Pro Spieler und Ort wird bis zum Ende der jeweiligen Aufgabenbank ohne Wiederholung rotiert. Ein Rätsel aus einer anderen Stätte wird nicht mehr als Ersatz für die eigene Aufgabenbank verwendet. Die neuen Aufgaben kombinieren Sachrechnen, Größen, Geometrie, Rechtschreibung, Textverständnis, Logik, Natur und Technik; mit kurzen Hilfen und Erklärungen.

### Logicals 1.0

Zwölf neue, eindeutig geprüfte Reihenfolge- und Zuordnungsrätsel in Bibliothek, Runenwerk, Wortdorf, Rätselhöhle, Kartenwald und Märcheneck, je zwei zusätzliche Varianten in der bestehenden Aufgabenrotation. Zwei Karten antippen, um sie zu tauschen; die obere Zeile benennt die Position oder die Figur. Prüfen und Tipp markieren bei einem Fehler die erste verletzte Regel, ohne die Lösung zu verraten. Bei korrekter Zuordnung ermöglicht Prüfen die reguläre Eroberung einschließlich Schutzgeist. Die Blume kann ohne Verlust der Zuordnung geöffnet werden. Brokkolbert testet unabhängig gemischte Kandidaten anhand derselben Hinweise. Keine zweite Engine oder Auswahl vorgefertigter Reihenfolgen.

Daten- und Eindeutigkeitstests: `python3 -m unittest test_logicals`; nativer Test: `node test_vm.cjs logical`. Die 3–4 Karten sind der Einstieg; mehrdimensionale Einsteinraster und Ausschlussmarkierungen folgen später.

### Operation Honigwabe und Wissenskompass – erster Ausbauschritt

12 persönlich wechselbare Buchstabenblüten, 631 verschiedene kuratierte Wortformen (707 Blütenzuordnungen). Mitte muss vorkommen, mindestens drei Buchstaben, Wiederholungen erlaubt. Ein Wort gibt pro Spieler und Partie nur einmal Honig, unabhängig von der Blüte; maximal drei Honige gleichzeitig. Fehlende Mitte und unbekannte Wörter werden unterschieden; unbekannt bedeutet nicht falsch geschrieben. Fehlerhafte Eingabe bleibt korrigierbar. Persönlicher Fundzähler in der Blume. Alle Blüten sind textbasiert und in allen Spielmodi verfügbar.

Wissenskompass-Grundlage: pro Spieler und Aufgabe getrennte Listen für Prüfungen, Erfolge, selbstständige Erfolge (keine frühere Fehlprüfung oder Hilfe in der Begegnung) und Hilfen. Erfolge werden beim fachlichen Aufgabenabschluss verbucht, nicht beim Besitzwechsel. Nur menschliche Spieler, nur innerhalb der Partie, keine Noten oder Diagnostik; noch keine adaptive Aufgabenauswahl.

Tests: `python3 -m unittest test_flower_bank`, `node test_vm.cjs flower`.
