# Sprachliche Qualität der Geistreiche-Rätsel

Gilt für alle Lernhandlungen, Ortsrätsel, Reparaturen, Logicals und Geistschmiede-Aufträge. Zielgruppe: vierte Klasse. Der Denkaufwand gehört dem Lerngegenstand; Sprach- und Bedienhürden sind nicht das Lernziel (außer bei ausdrücklich sprachlichen Aufgaben).

## Redaktioneller Vertrag

- Schreibe natürliches, korrektes, idiomatisches Deutsch. Keine künstliche Telegrammsprache, keine unklaren Pronomen, keine unnötigen Fachwörter oder unaufgelösten Abkürzungen.
- Ein Kind muss ohne Lösungsschlüssel oder Entwicklerwissen erkennen, was vorliegt, was zu tun ist und woran es die Lösung erkennt. Bei Antwortwahl steht eine vollständige Frage; bei Karten oder Programmaufgaben eine vollständige Handlungsanweisung. Eindeutige Referenten und nötige Einheiten nennen.
- Ein mathematisches oder logisches Modell muss durch den Wortlaut eindeutig bestimmt sein. Beispielsweise Anzahl der Bewegungen von Entfernung zum Start, Farbe einer Truhe von ihrer Füllung, möglichst restloses Verteilen von beliebigem Verteilen unterscheiden. Bei Zeiträumen Anfang und Ende eindeutig behandeln.
- Antwortoptionen sind grammatisch passend, plausibel, unterscheidbar und dürfen nicht mehrere vertretbare Lösungen enthalten. Richtige Antwort, Kandidat des Gegners, Erklärung und sichtbare Aufgabe müssen übereinstimmen.
- Fehlerhafte Beispielsätze ausdrücklich als Zitat oder Behauptung einer Figur kennzeichnen. Rechtschreib- und Grammatikaufgaben dürfen die Lösung nicht versehentlich in der Frage verraten.
- Humor entsteht durch Handlungen, überraschende Folgen, Wortwitz oder Figurenpersönlichkeiten. Keine bloßen Fantasy-Substantive als Ersatz für einen guten Einfall. Nicht jede Aufgabe benötigt eine Geschichte; eine kurze klare Aufgabe ist besser als Ballast.
- Hinweise sollen einen Lösungsweg eröffnen (Strategie, Zwischenschritt, Vergleich), nicht nur „Überlege“ sagen oder die Antwort wiederholen. Erklärungen begründen die Lösung. Bei einem Fehler möglichst erst den Denkweg unterstützen; richtige Antwort nur als ausdrückliche Auflösung zeigen.
- Begriffe und Namen über die Spielwelt hinweg konsistent verwenden. Ein Satz muss auch vorgelesen verständlich sein. Zahlen, Einheiten, Zeichen und Koordinaten kontextgerecht einführen.
- Text nicht wegen einer festen Zeilenbegrenzung entstellen. Bei Platzmangel natürliche Sätze erhalten; der gemeinsame Generator soll Zeilenumbrüche, Textflächen und gegebenenfalls mehrere kurze Dialogseiten angemessen bereitstellen. Keine konkurrierende Regie. Schriftgröße und Touch-Ziele in der echten Scratch-Oberfläche prüfen.

## Abnahme vor Integration

1. Rätsel einschließlich sichtbarer Elemente ohne Kenntnis der Lösung unabhängig lösen. Prüfe Gegeninterpretationen und alle Optionen. Logicals: Eine eindeutige Lösung mathematisch nachweisen und alle benötigten Zuordnungsbedingungen im sichtbaren Text erklären.
2. Sprachprüfung von Frage, Antwortoptionen, Hinweis und Rückmeldung als Einheit. Sachfehler und inkonsistente Schlüssel sofort korrigieren.
3. Generator- und native VM-Tests einschließlich betroffener Orts- und Reparaturmechaniken; zusätzlich tatsächliche Textdarstellung und Lesbarkeit auf Desktop und Tablet prüfen.
4. Eine Kindererprobung ist eigener Nachweis; grüne Tests oder eine redaktionelle Einschätzung ersetzen sie nicht.

## Quellen und Zuständigkeit

Die Kataloge `raetselvielfalt.py`, `raetselwerkstatt.py`, `entgeisterung.py`, `korrumpierung.py` und `logicals.py` enthalten die maßgeblichen redaktionellen Inhalte. Der gemeinsame Generator `build.py` stellt sie auf der Scratch-Bühne dar und erzeugt `Geistreiche.sb3`. Der Generator und sein Artefakt werden nur in der gemeinsamen Integrationsbahn zusammengeführt. Diese Richtlinie ist bei weiteren Katalogänderungen anzuwenden und im Projektvertrag (`AGENTS.md`) zu verlinken.

## Erste Korrekturprioritäten

- Fehlende Fragen und falsche Lösungsschlüssel (Muffin-Reparatur: 11 − 3 × 3 = 2; Glocken-Reparatur: erstes gemeinsames Läuten nach 12 Minuten).
- Semantisch falsche oder missverständliche Sätze (Gold in Truhen, Entfernung vom Start, Umlauf der Erde).
- Textlayout und Rückmeldungen (insbesondere Antwortverrat nach Fehlern) in der gemeinsamen Generatorbahn überarbeiten; keine vorschnelle Behauptung vollständiger visueller oder pädagogischer Abnahme.

## Lektorat Dezember 2026 (umgesetzt)

Die frühere Honigregel wurde in der Reifung abgelöst: fachliche Hilfen sind grundsätzlich kostenlos; die Wortfunde bleiben unabhängig. Die folgenden älteren Prüfnachweise beschreiben den historischen Stand.

- Fehlerschleife für Antwortwahlaufgaben (nur Menschen): Beim ersten Fehlversuch zeigt „Noch nicht gelöst“ den Tipp, und beim nächsten Besuch derselben Stätte kommt dieselbe Aufgabe wieder (die Rotation wird für diesen Spieler einen Schritt zurückgesetzt). Ab dem zweiten Fehlversuch an dieser Aufgabe zeigt „Auflösung“ die richtige Option und die Erklärung; danach rotiert die Stätte normal weiter. Die Fehlerzahl stammt aus der bestehenden Lernstatistik (`LernPruefungen` − `LernErfolge`), kein neuer Zustand. Reparaturaufgaben rotieren ohnehin nicht und erhalten nur Tipp bzw. Auflösung. Logicals, Muffin- und Gansenaufträge sind unverändert. Antibald rotiert wie bisher. Native Prüfung: `node test_vm.cjs humor` (Tipp, Wiederholung, Auflösung, Rotation) und `school`.
- Zweiter Durchgang: Themen an passende Stätten verschoben (Gans-Wegaufgaben zur Paketgans, Englisch zu „Runen entziffern“, historische Quelle zu „Genau lesen“); Folgenaufgaben nennen die Regel nicht mehr selbst; Telegrammstil und Bezugsfehler beseitigt („12 Muffins, 3 gleich volle Körbe“, „Beide Glocken“, „Wie schreibt man das“); Paketgans-Basisaufgabe als Programmfehlersuche; Monotonie abgebaut (viermal „Wasser“ in Stätte 9, dreimal „Osten“ in Stätte 24, Hund/Hunde dreifach, Rad/Räder doppelt, 63 − 27 und Haus/Maus doppelt an derselben Stätte); weitere Tipps, die die Lösung nannten („9 + 3“, „Bis 10 Uhr fehlen 45 Minuten“), ersetzt. `test_raetsel.py` prüft zusätzlich: höchstens zwei gleiche Lösungen je Stätte.
- Ausbau: 35 neue Antwortwahlaufgaben: je zwei für die 15 Stätten, die nur drei hatten (3, 11, 12, 14–19, 21, 22, 26–29), je eine für 10, 13 und 30, zwei für 20. Jede Nicht-Burg-Stätte hat jetzt mindestens fünf Aufgaben (Stätte 20: drei Antwortwahl plus zwei Logicals → fünf Antwortwahl plus zwei Logicals); Themen passen zum Stättenbrief, keine Lösung kommt je Stätte mehr als zweimal vor, Tipps nennen die Lösung nicht (maschinell geprüft). Fachlich bewusst gewählt: Zifferntor mit führender Null als Falle, Fläche statt Umfang, Ausdehnung von Eis, negative Temperaturen, Pilzsicherheit („unbekannte Pilze stehen lassen“), Dehnungs- und Ableitungsschreibung (Vogel, Kälte).
- Antibalds Antwortkandidaten stehen jetzt in einer nativen Liste `GegnerKandidaten` (ein Eintrag je Aufgabe) statt in über 240 gleichartigen Vergleichsblöcken. Verhalten unverändert (Szenario `opponent`); 484 Blöcke weniger als vor dem Ausbau (21.908 statt 22.392), obwohl 35 Aufgaben hinzukamen; `project.json` bleibt dadurch trotz der neuen Aufgaben unter 5 MiB (4,97 MiB).
- Der Honig-Tipp ist bei einer Aufgabe, an der die Person schon gescheitert ist, kostenlos (wie bei Reparaturen): Das Fehlerbild hat diesen Tipp bereits gezeigt; ihn erneut gegen Honig zu verkaufen wäre unfair. Native Prüfung im Szenario `humor`.
- Bekannte Grenze: Wird die Stätte zwischenzeitlich entgeistert, kommt beim nächsten Besuch die Reparaturaufgabe; die fehlgeschlagene Aufgabe folgt erst danach wieder. Das Fehlerbild verspricht deshalb nur „Du kannst es hier noch einmal versuchen.“
- Alle 22 Humorvarianten haben eigene Tipps statt „Überlege, welche Antwort zur Frage passt.“
- Themendoppelungen innerhalb einer Stätte ersetzt (Tag/Nacht → Sterne, Pflanzenbedarf → Keimen, Verdunstung → Niederschlag, Klingel → offener Stromkreis, Hund → ie-Schreibung).
- Tipps, die die Lösung nannten, umformuliert (u. a. Wasser, Katze, Blume, Brücke, 24 : 4, Erdrotation, Verbformen in der Mehrzahl, 12 : 3); Rechtschreibfragen nennen das gesuchte Wort nicht mehr in richtiger Schreibweise.
- Mehrdeutige Fragen präzisiert (Gänse mit Kronen und Hüten, „à“, Wachwechsel mit erstem und letztem Zeitpunkt, „schlafende“ als Adjektiv, „Liebe Gans“ am Satzanfang, Erdumlauf, Krümels Schatzkasten, Großschreibung ohne Hinweis auf den Satzanfang, Logical-Label „Halt“ → „Transport“).
- Stättenbriefe an die tatsächlichen Aufgaben angepasst (u. a. Stätten 4, 5, 6, 10, 12, 17, 19, 21, 23, 25).
- `test_raetsel.py` prüft alle Kataloge: drei verschiedene Optionen, konkrete Tipps, kein Tipp mit der richtigen Option (sofern die Frage sie nicht ohnehin nennt), keine doppelten Fragen, Fehlerbild ohne Lösung. Die Basisaufgaben direkt in `build.py` deckt der Test nicht ab; sie wurden einmalig über die gebauten Pools geprüft.
- Nicht erbracht: Kindererprobung und Lesbarkeitsabnahme der geänderten Texte auf Tablet.

## Rätselabenteuer – 9. Dezember 2026

- Kuratierte reguläre Besuchsfolge für alle 30 Orte und 167 Aufgabenplätze: einladender ortsbezogener Einstieg, dann unterschiedliche Denkhandlungen und anspruchsvollere Knobelei. Keine empirisch kalibrierte Schwierigkeit und kein neuer adaptiver Zustand. Die bisherige Rotation mit Fehlerwiederholung und Reparatur bleibt maßgeblich; nach einem Durchlauf beginnt die Folge wieder.
- Native Mengen- und Gansenaufgaben bleiben am Anfang ihrer Stätten. Einfache Zuordnungsrätsel werden an passenden Orten früh angeboten (z. B. Kartenwald und Märcheneck); mehrschrittige Logik folgt später. Fragen mit echter Entscheidung, Fehlerdiagnose, Schluss oder Handlung statt bloßem Fantasy-Aufkleber bevorzugen; geeignete bestehende Rätsel erhalten.
- Die Kuratierung ist keine Behauptung, alle 248 Aufgaben neu geschrieben oder mit Kindern erprobt zu haben. Reparaturpfade und Schutzgeister bleiben funktionsgleich; die mehrdeutige Schlüsselaufgabe ist präzisiert.

## Denkspiele statt Quizpflicht

- 28 bisherige Quizplätze werden zu Kartenaufträgen (Rechenwege, Zuordnungen, Reihenfolgen, Ausschluss), ohne neue IDs, Pflichtaufgaben oder zweiten Prüfer. Die Aufgabe bleibt auch für Antibald dieselbe öffentliche Regelprüfung. Der native Prüfer verarbeitet die sichtbaren Regeln, nicht eine gespeicherte Lösungsreihenfolge. Ein Fehlversuch nennt den ersten verletzten Hinweis; Karten bleiben korrigierbar.
- 10 Muffins gleichmäßig auf drei Körbe verteilen und den Rest prüfen; die zweite Gansenroute nutzt denselben echten Bewegungsprüfer mit dem sichtbaren zusätzlichen Felsen. Beide neuen Spielhandlungen ersetzen je einen Auswahlplatz; der Bot behält für Mengen und Wege den thematisch entsprechenden Quiz-Ersatz.
- Interaktive Aufgaben stehen an 23 der 30 Stätten direkt auf dem ersten Besuchsplatz, an den anderen Orten folgt die erste interaktive Aufgabe nach einer kurzen Einstiegsfrage. Die vier Runden der Schulmission nutzen dieselben Aufgaben. Die Lernziele, bestehenden 167 Rotationsplätze und 84 Reparaturplätze bleiben erhalten. Nicht jeder Sachkundebegriff muss als Sortierspiel getarnt werden; fachlich sinnvolle kurze Auswahlfragen bleiben.
- Gemeinsame Kartenkostüme und eine native Regelprüfung halten die Editor-Lade- und Größenbudgets ein; Auswahl ist an Größe/Farbe erkennbar. Aussagen über Spielspaß bleiben bis zur Kindererprobung vorläufig.

## Vollständiger Hinweis-Durchgang – 10. Dezember 2026

- Alle 180 Auswahlaufgaben (einschließlich der Quiz-Ersatzansichten interaktiver Aufgaben) und alle 68 Kartenrätsel wurden mit aufgabenspezifischen Hilfen geprüft. Hilfen sollen eine handhabbare Operation vorschlagen: Gruppen bilden, Größen vergleichen, einen Zwischenschritt ausrechnen, eine Regel auf die Figuren anwenden oder ein Modell zeichnen. Fachwissen darf durch ein verständliches Beispiel aktiviert werden; eine bloße Wiederholung der Frage reicht nicht. Wörterbuch- und Merkwortaufgaben erfordern eine andere Hilfestellung als Rechenaufgaben.
- Logicals markieren die verletzte Regel getrennt oben rechts. Die Denkhilfe nutzt die volle Breite unter den Karten und bleibt beim Tauschen sichtbar. Muffin-Hilfe unterscheidet restlose Verteilung, größtmögliche gleichmäßige Verteilung und genau drei Muffins pro Korb; Gansenhilfe bleibt eine Planungshilfe, keine fertige Route.
- `node tools/hint_preview.cjs` lädt die echte SB3 im offiziellen Scratch-Editor und prüft nach nativem `render` jede Aufgabenhilfe, jede Fehlersprechblase und die Karten-, Muffin-, Gansen- und Werkstatthilfen auf sichtbaren korrekten Text, Bühnenbegrenzung und Überdeckung. 467 Szenenfälle bestanden (180 Quiz, 180 Fehlerrückmeldungen, 68 Logicals, 9 Muffins, 2 Gansen, 28 Werkstatt). Hinweisflächen mindestens 13 Bühnenpixel; exemplarische Desktop-/Tablet-Bilder werden gespeichert. Die visuelle Zustandsinjektion ist getrennt von den nativen Klickpfad-Tests. Kein Ersatz für eine Erprobung durch Kinder.
