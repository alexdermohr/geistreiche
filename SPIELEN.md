# Hirnreiche spielen – erste spielbare Fassung

## Start

1. Datei [Hirnreiche.sb3](Hirnreiche.sb3) herunterladen.
2. In [Scratch](https://scratch.mit.edu/projects/editor/) oder TurboWarp Desktop über **Datei → Von deinem Computer laden** öffnen.
3. Grüne Flagge anklicken. Schulmission (1, vier Runden) oder Kampagne (2, bis 24 Runden) wählen.
4. Namen, Gestalt und Klasse bestimmen. Die Karte öffnet sich anschließend.

## Karte

- Klicke eine Stätte an. Der Held läuft über das Wegnetz; fremde und neutrale Stätten blockieren den Weiterweg, bis sie eingenommen sind. Klicke zuerst auf die Stätte unmittelbar neben deiner Burg.
- In der Übersicht befinden sich 32 Stätten und zwei Burgen. Während einer Reise zeigt das Spiel den lokalen Kartenausschnitt. **KARTE** schaltet zwischen Übersicht und Ausschnitt um; Pfeiltasten verschieben den Ausschnitt, nicht die logische Heldenposition.
- Lies das Briefing beliebig lange. 1 = Aufgabe beginnen, 2 = zurück, 3 = Honigbeispiel, 4 = zusätzliche Reparaturaufgabe.
- Antworten eingeben, mit Enter bestätigen. Bei Aufgaben mit Optionen stehen die Ziffern auf der Karte. Bei Reihenfolgen und Mehrfachaufgaben die verlangte Ziffernfolge ohne Leerzeichen eingeben. h = Tipp.
- Nach einer abgeschlossenen Herausforderung macht Brokkolbert genau einen Gegenzug. Neutral: drei Aufgaben, zwei richtige; Wächter: vier, drei richtige; verstärkter Wächter: fünf, vier richtige. In der Schulmission jeweils eine Aufgabe weniger.
- Die beiden Orientierungsstätten enthalten außerdem echte Parcours. Pfeiltasten oder benachbartes Feld anklicken. Eine Mauer ist nicht passierbar. Schritte statt Zeit zählen; Leertaste gibt auf.

## Buchstabiene

Klicke den Bienenhain bei der eigenen Burg oder die Taste HAIN. Er ist exklusiv für dich.
- E in der Mitte muss in jedem Wort enthalten sein, außen K, A, R, T, N, S.
- Mindestens drei Buchstaben; Wiederholungen erlaubt.
- Jedes neu akzeptierte Wort gibt einen Honig und einen XP. Groß-/Kleinschreibung zählt nicht als neuer Fund.
- ? zeigt bisher gefundene Wörter; 0 schließt den Hain. Kein Gegnerzug.
- Einmal je Runde: 1 Honig = fachliches Beispiel, 2 = zweite Reparatur, 3 = eigenen Standardwächter verstärken (eigene Stätte anklicken).
- Die erste Fassung enthält eine feste, eigene handverlesene Blüte. Nicht gelistete Wörter können trotzdem korrekt sein.

## Held und Ausrüstung

100 XP ergeben eine Stufe und einen freien Skillpunkt. Beute öffnet das Inventar. 1–6 rüsten vorhandene Artefakte aus; 7 verteilt eine Fertigkeit, 8 öffnet die Rechenwerkstatt, 9 die Lernübersicht, 0 schließt. Ein Gegenstand je Kopf-, Hand- und Fußslot; der erste passende Gegenstand wird automatisch ausgerüstet. Die Klassen, Fertigkeiten und Artefakte liefern zusätzliche Hinweise, Routenmarkierung oder Parcoursvorteile. Die Werkstatt erlaubt eigene Plus- und Malaufgaben ohne zusätzliche XP oder Gegenzug.

## Ziel

Ab Runde 9 kann die feindliche Burg angegriffen werden, wenn mindestens sechs Stätten aus mindestens drei Kernfächern gehalten werden und der Weg frei ist. Bei Rundenlimit gewinnt die größere Gebietsanzahl. Die Schulmission endet nach vier Runden. Am Ende erscheint die Lernübersicht und ein versionierter Profilcode. Der Code ist für spätere Karten gedacht; Import und Fortsetzung über mehrere Sitzungen sind noch nicht implementiert.

## Entwicklung und Tests

`python3 build.py` erzeugt die SB3 aus den eigenen Quellen. Python-Standardbibliothek genügt. Für Headless-Scratch-VM-Tests: Node.js und `npm install`, dann `npm test`. Alternativ können die Umgebungsvariablen SCRATCH_VM und SCRATCH_STORAGE auf bereits installierte Module zeigen.

| Datei | Aufgabe |
|---|---|
| build.py | Karten-, Grafik-, Zustands-, Aufgaben- und SB3-Generator |
| content.py | Fachfamilien, 176 eigene Aufgaben, Buchstabenwortliste |
| Hirnreiche.sb3 | Vollständig editierbare Scratch-Datei |
| test_vm.cjs | Vier vollständige Schulrunden, Wortprüfung, Abbruch, Reparatur |
| test_guardian.cjs | Gezielte Wächter- und Gegenangriffsfixtures, Honig, XP und Inventar |
| test_course.cjs | Parcours, Kollision, Rechenwerkstatt und Profilcode |

Die VM-Tests simulieren Eingaben und verkürzen Animationswartezeiten. Die Wächter- und Parcours-Tests setzen definierte Zwischenstände, um bestimmte Spielpfade gezielt zu prüfen. Sie sind kein Ersatz für einen menschlichen vollständigen Kampagnendurchlauf oder einen Test von Darstellung und Tonausgabe im grafischen Scratch-Editor.

## Abgrenzung zum Konzept

Umgesetzt: 64 × 48 Weltkoordinaten, 16 Ausschnitte, 32 Orte, zwei Burgen, Wegnetz und BFS, gegnerischer Zug, Besitz und Wächter, 176 kuratierte Aufgaben, 20 mathematische Vorlagen, zwei Parcours-Stätten, eine Blüte mit 86 eigenen Wortlisteneinträgen, Charakterwahl, XP, Inventar, 6 Artefakte, 3 Fertigkeiten, einfache Rechenwerkstatt, Lernübersicht und Profilcode-Export. Keine externen Erweiterungen oder APIs.

Noch offen: weitere Blüten, tiefergehende fachliche Wissenswerkstatt, differenzierte Lernprofile, vollständiges Kampagnenbalancing und alle vorgesehenen Generator- und GUI-Tests, Profilimport, fachliche Stichprobe mit Lehrkraft sowie die tatsächliche Präsentationsdauer. Das Konzept bleibt Zielbeschreibung, nicht Behauptung vollständiger Implementierung. Die Spielgrafiken sind eine erste eigene Vektorgrafikfassung. Keine Lizenz für Veröffentlichung unter einer bestimmten Open-Source-Lizenz festgelegt.
