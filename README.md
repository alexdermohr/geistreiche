# Geistreiche – wider die Entgeisterung

**Eine programmierbare Fantasy-Lernspielwelt für die Grundschule (zunächst Klasse 4). Wissen macht die Welt lebendig.**

Antibald der Drölfte (den Titel hat er sich selbst verliehen: Drölf ist eine unbestimmt hohe Zahl, ganz nach seinem Ego) will das Tal der Wissenskrone entgeistern. Er verdreht Regeln, bringt die Stätten durcheinander und verwandelt ihre Schutzgeister in Ungeister. Die Kinder erkunden die Welt, lösen Herausforderungen, erschaffen und programmieren eigene Schutzgeister und begeistern entgeisterte Stätten wieder. Die Karte ist das Spiel; Lernen, Programmieren, logisches Denken und Reparieren sind die Handlungsmöglichkeiten, keine Belohnungsquizze neben dem Spiel.

[Spiel öffnen (SB3)](Geistreiche.sb3) · [Spielstand und Prüfnachweise](SPIELSTAND.md) · [Entwicklungsplan](ENTWICKLUNGSPLAN.md) · [Geistermechanik](SCHUTZGEISTER.md)

## 1. Die Welt und ihr Ziel

Zwei Burgen (Morgenfeder und Krawallkamm), 28 einnehmbare Lernstätten, 38 Wege und die neutrale Buchstabiene bilden eine gemeinsame Fantasykarte. Einnehmen, beschützen und begeistern sind die drei miteinander verbundenen strategischen Handlungen. Die Wissenskrone erhält, wer die gegnerische Burg einnimmt oder nach 16 Runden mehr Stätten besitzt. Die Schulmission endet nach vier Runden mit einem Gebietsvergleich; Burgangriffe sind dort gesperrt.

Solo gegen Antibald (drei Gegnerstärken), lokaler Hotseat für zwei Menschen oder Schulmission. Alle Modi verwenden dieselbe Karte und dieselbe native Regie. Im Hotseat spielen beide Seiten symmetrisch; die Entgeisterung gehört ausdrücklich zu Antibalds Rolle, nicht automatisch zur roten Spielerfarbe.

## 2. Die Geister sind der Spielkern

Die Geistschmiede ist eine jederzeit auf der Karte erreichbare, neutrale Programmierwerkstatt, keine eroberbare Stätte. Kinder erschaffen eigene Geister, prüfen ihre Programme und stellen sie als zusätzliche Hürde an einer bereits eigenen Lernstätte auf. Der Einstieg ist ohne Editorwechsel möglich; die echte Programmierung erfolgt im normalen Scratch-Editor.

- **Rechengeist:** Addition oder Multiplikation mit veränderbaren Parametern.
- **Logikgeist (Professor Wennundsonst):** Zahlen müssen zwei Bedingungen zugleich erfüllen. Eine native Schleife sucht passende Zahlen; die Kinder können die Zufallsgrenzen und Parameter bearbeiten.
- **Tanzmustergeist:** eine native Schleife erzeugt Zahlenfolgen aus Startwert und Schrittweite. Der Gegner sagt den nächsten Wert voraus; Antibalds umgekehrte Schritt-Richtung wird beim Wiederbegeistern repariert.
- **Eigener Fragegeist:** eine selbst formulierte Frage mit eindeutiger Antwort; ausschließlich im menschlichen Hotseat.

Je eigener Lernstätte kann ein dauerhafter Schutzgeist stehen (keine Burgen). Es gibt kein Reichsmaximum, kein Zuglimit für die Stationierung, keine Lebensdauer und keinen Verbrauch bei Abwehr. Jeder Geist muss erzeugt und geprüft werden; seine stationierten Parameter bleiben erhalten, auch wenn die Vorlage später verändert wird.

Ein Gegner muss erst die Stättenaufgabe und danach die zusätzliche Schutzgeistaufgabe lösen. Erst beide Erfolge führen zum Besitzwechsel. Bei einem Fehler bleiben Stätte und Geist unverändert. Im symmetrischen Hotseat verschwindet ein besiegter Geist beim Besitzwechsel; die besondere Rückverwandlung gehört zum Kampf gegen Antibald.

### Heldenwerkstatt: deinen eigenen Helden gestalten

Tippe auf deinen Helden auf der Karte oder öffne **Schmiede → Held gestalten**. Die große Vorschau ist dieselbe Figur, mit der du durch die Welt reist. Der Besuch kostet keinen Zug, und du musst keinen Schutzgeist freischalten.

1. Wähle im normalen Scratch-Editor die Figur **08 Held Blau** bzw. **08 Held Rot** aus.
2. Zeichne oder dupliziere unter **Kostüme** eigene Kleidung, Gesichter, Wesen oder Bewegungsbilder. Die beiden Startkostüme Reise und Jubel sind nur Vorlagen; eigene Namen und weitere Kostüme funktionieren. Zeichne möglichst in der Größe der Vorlage, damit du auf der Karte erkennbar bleibst.
3. Unter **Code** steht oben links der native eigene Block **Mein Held**. Ändere den Spruch, sage das Ergebnis voraus, füge Aussehen- oder Bewegungsblöcke hinzu und tippe auf **Testen** oder auf deinen Helden. Der anfängliche Code sagt einen Spruch und wechselt zum nächsten Kostüm; du kannst ihn frei verändern.
4. **Zur Karte** übernimmt das aktuelle Kostüm. Mit dem normalen Scratch-Menü (Datei → Auf deinem Computer speichern) behältst du deine Kostüme und Programme in deiner SB3-Datei. Ein Flaggen-Neustart startet die Partie neu, löscht aber keine selbst erstellten Kostüme oder Blöcke.

Blau und Rot gestalten unabhängig; Antibald besitzt eine eigene Figur. Die Farbzeichen der Reiche bleiben auch bei selbst gemalten Kostümen sichtbar. Kosmetische Gestaltung verändert keine Spielregeln oder Eroberungschancen. Im Hauptspiel öffnet der Held zusätzlich **Ausrüstung**: Geistesfunken, Gansenstiefel und Wegekunde. Kostüme bleiben ohne Freischaltung.

## 3. Entgeisterung und Begeisterung

**Stätte → entgeisterte Stätte → Stätte.** Begeisterung ist der Vorgang, nicht eine dritte dauerhafte Zustandsklasse.

Antibald erschafft keine eigenen Geister. Er entgeistert eine Stätte durch ihre erfolgreiche Einnahme. Ihr Kartenbild verdunkelt sich, ihr fachliches Eigenleben gerät aus den Fugen. Hat sie einen Schutzgeist, verwandelt er ihn in einen Ungeist. Der ursprüngliche Geist bleibt mit seinen Parametern am Ort. Antibalds Bewegung, Angriff und Ergebnis sind auf der Karte sichtbar; seine interne Rätselbearbeitung bleibt verborgen.

Bei der Rückeroberung behebt das Kind Antibalds Unsinn. Muffinbank, Gansenpost und Runenwerk besitzen dafür konkrete interaktive Aufgaben: ungerechte Muffinverteilung korrigieren, eine fehlerhafte native Gansenroute korrigieren oder den Weg selbst steuern, logische Zuordnungen wiederherstellen. An den anderen 25 Lernstätten gibt es eine erste fachliche Korrekturfrage. Jede der 28 Stätten besitzt zusätzlich eine native Karten-Zuordnungs-/Reihenfolgereparatur und eine weitere Korrekturaufgabe (84 Varianten insgesamt; in der Muffinbank ein interaktiver Packauftrag mit Rest). Bei erfolgreicher Einnahme durch Antibald wird die nächste Variante festgelegt; dieselbe Reparatur bleibt bis zur Befreiung bestehen. Reparaturtipps sind kostenlos. Die normale Aufgabenrotation bleibt unabhängig. Ist ein Ungeist vorhanden, kommt seine Reparatur hinzu: falsche Rechenoperatoren, eine verdrehte logische Verknüpfung oder eine umgekehrte Tanzmuster-Schrittweite anhand tatsächlich ausgeführter Tests berichtigen. Erst die erfolgreiche Wiederherstellung begeistert die Stätte und gibt dem Kind den ursprünglichen Schutzgeist zurück.

Die normale Aufgabenrotation bleibt von den Reparaturaufgaben getrennt. Es gibt keine automatische Ausbreitung der Entgeisterung, keine Mehrrohstoffwirtschaft und keinen Sonderangriff, der Schutzgeister umgeht.

## 4. Ein Zug und die Buchstabiene

Normalerweise pro Zug einen direkt benachbarten Ort wählen; goldene Markierungen zeigen erreichbare Nachbarn. Ein eigener Ort wird ohne Aufgabe betreten und verbraucht den Zug. Mit Gansenstiefeln und Wegekunde sind blaue Ziele über zwei eigene Kanten für einen Funken erreichbar. Auf einem eigenen Runenwerk oder einer eigenen Gansenpost (⇄) genügt die gelernte Wegekunde auch ohne angelegte Stiefel; dieselbe Zwei-Kanten-Regel gilt, solange beide Wege über eigene, gegnerfreie Orte führen. Neutrale oder fremde Stätten werden nach erfolgreicher Lernhandlung eingenommen. Vor Beginn lässt sich ein Angriff abbrechen; nach erfolglosem Angriff bleibt die Figur am Ausgangsort. Im Hauptspiel löst der Aufenthaltsort des anderen Helden ein Begegnungsduell aus; in der vereinfachten Schulmission gilt weiterhin die normale Stättenaufgabe. Passen ist erlaubt.

Die Buchstabiene besitzt zwölf persönlich wechselbare Buchstabenblüten. Auf der Karte oder in der Blütenansicht Wörter aus sieben Buchstaben bilden; der mittlere Buchstabe muss vorkommen, mindestens drei Buchstaben, Wiederholungen erlaubt. Die kuratierte Bank umfasst 631 Wortformen (707 Blütenzuordnungen). Ein Wort gibt pro Spieler und Partie nur einmal Honig. Höchstens drei Honige gleichzeitig, ausschließlich für optionale Aufgabentipps. Das Öffnen der Blume verbraucht keinen Zug und erhält die laufende Lernhandlung. Nicht enthaltene Wörter sind nicht automatisch falsch.

### Geistesfunken und Bann-Duelle

Zu Beginn jedes eigenen Hauptspielzuges erhält man zwei Geistesfunken plus einen weiteren je angefangenem Paar eigener Lernstätten. Die Funkenanzeige oben zeigt das aktuelle Konto. Antibald hat ein eigenes Konto; seine entgeisterten Stätten liefern dieselbe Ressource als Schattenfunken. Honig bleibt unabhängig.

In der Heldenwerkstatt unter **Ausrüstung**: Gansenstiefel kosten vier Funken und werden automatisch angelegt; An-/Ablegen ist auf eigenen Orten möglich. Wegekunde lernt man kostenlos, indem man die Paketgans tatsächlich um den Felsen zum Ziel führt (manuell oder durch Änderung der nativen Gansenroute). Der Wegtest verändert weder Besitz noch Zug. Mit beiden Voraussetzungen und einem Funken kann man zwei Kanten über eigene, nicht vom Gegner belegte Orte zurücklegen. Die direkte Nachbarbewegung bleibt kostenlos. Die beiden Reisestationen erlauben dieselbe bezahlte Bewegung mit anderer Ausrüstung; Stiefel bleiben außerhalb dieser Orte nötig. Antibald kann die Stiefel und die Fertigkeit ebenfalls erwerben und nutzt dieselbe Stationsregel. Preise und Einkommen sind erste Balancewerte. Unter **Runenausrüstung** gibt es für je fünf Funken Schild und Stab; immer nur ein Gegenstand ist angelegt. In 09 Schild lernst du Schutzmagie, indem deine Bedingung Gefahr 2 und 3 richtig erkennt und 0 und 1 nicht. In 10 Stab lernst du Runenmagie, indem deine Schleife drei nächste Zahlen im Abstand 2 für zwei Startwerte erzeugt. Teste das bearbeitete Programm auf der Bühne. Im Duell kann das passende gelernte und angelegte Werkzeug einmal für einen Funken eingesetzt werden: Schild oder Stab wählen, dann eine Richtung. Schild geht durch ein Fluchfeld; Kollisionen bleiben. Stab zieht die benachbarte Rune heran, ohne dich zu bewegen. Wenn beide dieselbe Rune heranziehen, bekommt sie niemand; wer tatsächlich auf ihr steht, hat Vorrang. Der Funke wird erst bei Ausführung verbraucht.

Ein **Bann-Duell** beginnt vor der eigentlichen Kartenaktion, wenn das Ziel vom gegnerischen Helden belegt ist. Plane bis zu fünf Richtungsschritte oder Wartebefehle; nicht belegte Befehlsplätze bedeuten Warten. Im Hotseat plant zunächst der Angreifer, dann verdeckt der Verteidiger. Solo plant Antibald unabhängig aus öffentlichen Routenvarianten. Auf schwer spart er bei höchstens zwei Wegen Abstand zum anderen Helden für eigene Runenausrüstung (mit einem Funken Reserve), erlernt sie durch dieselben nativen Ergebnisprüfungen und kann eine zusätzliche Zauberroute wählen. In größerer Entfernung bevorzugt er Reisestiefel. Welche Zauberausrüstung er zuerst kauft, variiert. Beide Routen laufen anschließend gleichzeitig: Rand und lila Fluchfelder stoppen ungültige Schritte, Kollision oder Platztausch stoppen beide. Drei goldene Runen können jeweils nur einmal gesichert werden. Mehr Runen gewinnen, Gleichstand gewinnt der Verteidiger. Bei Niederlage bleibt der Angreifer am Ausgangsort und sein Zug endet. Gewinnt er, zieht der Verteidiger zur nächsten eigenen sicheren Stätte zurück (falls keine verfügbar, zu einem freien geeigneten Ort). Das Duell selbst ändert keinen Besitz; Stättenaufgabe und Schutzgeist müssen weiterhin bewältigt werden. Burgsieg bleibt unverändert. Die vier Runden der Schulmission verzichten vorerst auf Wirtschaft, Ausrüstung und Duelle.

## 5. Lernen und Programmieren

Mathematik, Deutsch, Sachunterricht, räumliche Orientierung und Informatik sind in den 28 Lernstätten verbunden. Die normale Aufgabenbank umfasst humorvolle Fragen, ortsbezogene Varianten und zwölf Logicals (eindeutig geprüfte Reihenfolge-/Zuordnungsrätsel). Die Muffinbank und Gansenpost verwenden direkt manipulierbare Gegenstände beziehungsweise native Befehlsfolgen. Weitere interaktive Aufgabenformate sind Entwicklungsziele, nicht bereits vorhandene Funktionen.

Die Geistschmiede vermittelt Ereignisse, Bewegung, Schleifen, Variablen, Zufall, Operatoren, Bedingungen und Tests. Im Scratch-Editor die auf der Bühne genannte nummerierte Figur der eigenen Farbe wählen: 01 Hallo, 02 Bewegung, 03 Tanz, 04 Rechnen, 05 Frage, 06 Logik, 07 Muster. Der Lernstapel beginnt oben links; zu den vier Rätselgeistvorlagen gehört „Antwort prüfen“, bei Logik zusätzlich „Zahl finden“. Blau und Rot bearbeiten unabhängige Programme. Kommentare erläutern die echten Blöcke. Über **Üben** führt der geführte Weg von Begrüßung und Bewegung über fünf tatsächliche Sprünge zur Multiplikationsmission. Die nächste geführte Stufe erscheint erst, wenn das beobachtbare Ziel erreicht ist. Die Kinder können zur Werkstatt zurückkehren, frei schmieden oder den niedrigschwelligen Rechnen-schnell-Einstieg wählen. Alle im jeweiligen Spielmodus zulässigen Einstiege sind beim Öffnen sofort sichtbar; die Begrüßung durch Antippen ist freiwillig. Ein versehentlich nicht endendes Rätselgeist-Erstellungs- oder Prüfprogramm wird nach einer begrenzten Ausführung gestoppt. Korrigiere die Schleife im Editor und teste erneut; eine abgebrochene Prüfung zählt nicht als Erfolg. Der Einstieg folgt Beobachten – Vorhersagen – Ausprobieren – Verändern – Testen – Stationieren. Der Benutzung einer Vorlage wird keine eigene Programmierleistung zugeschrieben. Vor der Stationierung werden die konkreten Antworten nochmals getestet; bei Zahlengeistern sind beide falschen Optionen zu verwerfen.

Ungeister ergänzen diese Schaffensarbeit um Debugging. Die Operatorauswahl im Spiel prüft vorbereitete native Programmvarianten, nicht beliebigen zur Laufzeit umgeschriebenen Scratch-Code. Die Bühne nennt 12 Gans Blau/Rot und den relevanten Stapel Meine Gansenroute bzw. Antibalds Gansenroute. Ändere einen Textparameter des nativen Blocks Gehe (Norden/Osten/Süden/Westen), ordne Befehle um oder nutze eine Wiederholung. Tippe auf Programm und beobachte den tatsächlichen Weg. Beide Spieler haben eigene Programme. Bei der ersten Reparatur der Gansenpost versperrt ein zusätzlicher sichtbarer Felsen den früher möglichen Nordweg. Passe das Programm der Landschaft an. Pfeiltasten und native Programme verwenden dieselben Bewegungsregeln. Ein nicht endendes Programm wird gestoppt; auch das bereits erreichte Ziel gilt dann nicht als Erfolg. Korrigiere und teste ohne Spielneustart. Kein künstlicher Interpreter.

Der Wissenskompass erfasst innerhalb einer Partie je menschlichem Spieler und Aufgabe Prüfungen, Erfolge, selbstständige Erfolge und Hilfen. Keine Noten, Diagnostik oder dauerhafte Lernprofile; noch keine adaptive Aufgabenauswahl. Der schulische Leistungsnachweis verlangt mindestens vier Runden/Level, eine kurze Einführung, ein konkretes Lernziel und eine Erprobung. Die Schulmission ist auf diesen Rahmen ausgelegt. Echte Lernwirkung und strategische Balance müssen mit Kindern erprobt werden.

## 6. Start und Technik

Geistreiche.sb3 in Scratch 3 öffnen (Datei → Von deinem Computer laden), grüne Flagge anklicken. Maus und Touch; keine Erweiterungen oder Netzwerkabhängigkeit beim Spielen. Im normalen Scratch-Editor können die Programme bearbeitet werden. TurboWarp ist ein optionaler kompatibler Player. Keine Sprachausgabe und kein gesonderter Lesemodus in dieser Fassung.

```sh
python3 build.py
python3 -m unittest test_schutzgeister test_logicals test_flower_bank
npm ci --ignore-scripts --no-audit --no-fund
npm test
```

Der Python-Generator arbeitet ausschließlich zur Build-Zeit; alle Spielhandlungen laufen nativ in Scratch. Ein maßgebliches Weltmodell, eine gemeinsame Regie, ein reproduzierbares SB3. Linux: `python3 tools/install.py` (TurboWarp Desktop vorhanden), danach `~/.local/share/geistreiche/Geistreiche.sb3` und der Startmenüeintrag Geistreiche – wider die Entgeisterung.

## 7. Weiterentwicklung

Der Tanzmustergeist ist stationierbar. Der Runengeist (Wortbildung) bleibt ein Entwicklungsziel; er benötigt ein eigenständiges, spielwirksames Verhalten und darf die Buchstabiene nicht bloß duplizieren. Ein Pfadgeist ist wegen Überschneidung mit der Gansenpost zurückgestellt; Ungeister übernehmen bereits die Rolle des Debuggings. Mehr interaktive Reparaturen und Aufgabenvarianten haben Vorrang vor bloßen zusätzlichen Quizfragen. Details und Abgrenzung zum Ist-Stand stehen im [Entwicklungsplan](ENTWICKLUNGSPLAN.md).

Historische Quellen: [legacy/geistreiche-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/geistreiche-20261206), frühere Installationsartefakte: [legacy/installed-20261206](https://github.com/alexdermohr/geistreiche/tree/legacy/installed-20261206). Keine zweite aktive Spielengine.
## Scratch-Codeorganisation

Die Lernfiguren stehen im Figurenverzeichnis zuerst, einschließlich 12 Gans Blau und 12 Gans Rot. 28 Wachen entstehen aus einer einzigen nativen, anklickbaren Klonfigur mit lokalem Ortsindex. Auf der Bühne ist die zentrale Regie in benannte native eigene Blöcke gegliedert. Alle Programme sind im offiziellen Editor einsehbar. Scratch kann die aktuell ausgewählte Editorfigur nicht selbst wechseln: Die Aufgaben nennen deshalb die genaue Figur. [Verbindliche Entwicklerregeln](AGENTS.md).

**Strategisch selbst denken:** Die Kartenleiste zeigt die angelegte gegnerische Ausrüstung; ein Häkchen kennzeichnet Einsatzbereitschaft. Im Duell ist gegnerische Magie als bereit oder inaktiv sichtbar. Das Spiel berechnet für Kinder keine Gefahrenstufe, Wegprognose oder Handlungsempfehlung. Strategische Einschätzung bleibt ihre Aufgabe. Die Schulmission bleibt von der Ausrüstungsanzeige unberührt.

**Eigene Duellprogramme:** Im Bann-Duell ist Code freiwillig. Wähle 11 Duell deiner Farbe im Scratch-Editor und ändere den Hauptstapel Mein Duellprogramm. Schritt verwendet 1–4 für ↑ → ↓ ←, 5 für Warten; Schild und Stab verwenden 1–4. Schreibe bis zu fünf Befehle, auch mit Schleifen. Plan ersetzen führt dein natives Programm aus und übernimmt nur einen gültigen Entwurf in deinen eigenen Plan. Danach kannst du ihn normal ansehen, ändern oder festlegen. Höchstens ein verfügbarer Zauber; Kosten erst bei Ausführung. Bei Fehler, zu vielen Befehlen oder nicht beendetem Programm bleibt der alte Plan. Die gewöhnlichen Pfeiltasten bleiben vollständig nutzbar.

**Eigener Runenbogen:** In derselben Figur 11 Duell Blau/Rot findest du direkt unter Mein Duellprogramm den bearbeitbaren Block Mein Runenbogen. Ändere dort die zwei Richtungen (1 hoch, 2 rechts, 3 runter, 4 links) und ziehe Mein Runenbogen aus Meine Blöcke in dein Duellprogramm. Du kannst gerade oder um eine Ecke zaubern, aber nicht zurück. Der Bogen belegt zwei der fünf Befehlsplätze: erst Warten/Laden, dann der Zauber mit zwei Pfeilen. Du bleibst stehen; die beiden Felder müssen in der Arena und ohne Fluch sein. Nur am Endfeld kannst du eine Rune heranziehen. Bei einem Hindernis scheitert der Bogen. Der gelernte angelegte Stab und ein Funke sind nötig; der Funke wird erst beim Zauber verbraucht, auch wenn dieser scheitert. Ein Bogen zählt als der eine erlaubte Zauber. Die gewöhnlichen Planpfeile und der benachbarte Stabzauber bleiben unverändert. Kein fertiger Gewinnplan in der Vorlage.
