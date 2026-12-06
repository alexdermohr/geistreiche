# Geistreiche spielen – Version 0.8

## Start

[Geistreiche.sb3](Geistreiche.sb3) im [Scratch-Editor](https://scratch.mit.edu/projects/editor/) oder TurboWarp Desktop laden (Datei → Von deinem Computer laden), dann die grüne Flagge anklicken.

| Schaltfläche | Modus |
|---|---|
| Schulmission · sofort | Vier Runden, Morgenfeder (Eule, Zahlenritter) |
| Kampagne | Einzelspieler, bis zu 24 Runden |
| Profil laden | HR1/HR2-Profil in neue Einzelspieler-Kampagne übernehmen |
| Schulmission / eigener Held | Vier Runden, eigene Figur |
| Zu zweit · kurz | Hotseat, je vier Züge |
| Zu zweit · Kampagne | Hotseat, je bis zu 24 Züge |

Im Hotseat wählt jeder Name, Gestalt und Klasse, anschließend die Startpartei. Bei Wiederholungspartien die Startseite wechseln. XP, Fertigkeiten, Ausrüstung, Honig, Wortfunde, Lern- und Programmierfortschritt sowie XP-/Beutegrenzen gehören jeweils einem Spieler. Karte, Besitz, Schutzgeister und beide Figurenpositionen sind gemeinsam. Beim Wechsel die nächste Person bestätigen lassen. Der offene Scratch-Editor ist kein manipulationssicherer Wettbewerbsmodus.

## Erobern, reisen, gewinnen

Die Welt mit 64 × 48 Feldern umfasst 32 Lernstätten, zwei Burgen und zwei Flussübergänge. In der Grenzmission besitzt jedes Reich zwei Stätten, in der Kampagne startet es in seiner Burg. Helle Stätten sind erreichbar. Die Figur reist automatisch. Eigene Stätten sind Durchgangsorte ohne Gegenzug, sofern dort nicht eine Schutzgeistverstärkung angeboten wird. Nach einem gescheiterten Angriff kehrt die Figur zum vorherigen Ort zurück. Bei Verlust des eigenen Standorts weicht sie auf einen eigenen Nachbarort oder die eigene Burg aus.

Eine erreichbare fremde oder neutrale Stätte anklicken, Anforderungen lesen und Prüfung beginnen. Zurück bricht ohne Zug ab. Nicht verfügbare Menüoptionen werden ausgegraut oder nicht angeboten.

| Herausforderung | Kampagne | Grenzmission |
|---|---:|---:|
| Neutral | 2 von 3 | 1 von 2 |
| Standardschutzgeist | 3 von 4 | 2 von 3 |
| Verstärkter Schutzgeist | 4 von 5 | 3 von 4 |

Auswahlantworten anklicken, freie Antworten eintippen. Tipp bzw. H (bei Texteingabe h) zeigt die Hilfe. Die fachliche Rückmeldung erscheint direkt auf der Bühne; Weiter oder Leertaste setzt fort. Die erste falsche Antwort darf durch eine neue Reparaturaufgabe korrigiert werden. Honig, Fertigkeiten und Ausrüstung ermöglichen bis zu zwei zusätzliche Reparaturen. Kein Zeitlimit. In den Orientierungsaufgaben zählen Schritte statt Zeit; Wände sind nicht passierbar.

KARTE wechselt Übersicht und Ausschnitt. Die sichtbaren Richtungspfeile oder Pfeiltasten verschieben den Ausschnitt. TON AN/AUS oder M schaltet Kartenmusik. BEUTE öffnet das Inventar, CODE die Blockmagie, GEIST die Geistschmiede für persönliche Schutzgeister, HAIN die Buchstabiene. PASS beendet nach Bestätigung einen Hotseat-Zug. Üben und der Besuch von Menüs kosten keinen Zug.

Nach einem verbrauchten Zug folgt im Einzelspieler Brokkolbert, im Hotseat die andere Partei. Nach je einem Zug beider Parteien steigt die Runde. Auch der Offline-Regelgegner muss neutrale Stätten durch richtige Antworten erobern. Seine Zielwahl berücksichtigt Weglänge, Brücken, fehlende Fachgebiete und Annäherung an die Spielerburg.

## Blockmagie
CODE öffnet die Blockwerkbank von jedem Ort aus, ohne den strategischen Standort zu verändern. Fünf aufeinander aufbauende Lektionen mit Einführungsbeispiel, Vorhersage und je zwei praktisch ausgeführten Aufgaben: Ereignis/Reihenfolge, Bewegung, Wiederholung, Falls/sonst, Variablen. Die kombinierte Schutzgeistprüfung (6) setzt alle fünf voraus. Die Blockwerkbank zeigt eine Programmliste und anklickbare, farbige Befehle; bis zu zwölf Zeilen, keine frei verschachtelbaren Programme. Testlauf und Einzelschritt, Rückmeldung und Korrektur ohne Zeitlimit. Üben gibt keine XP und keinen Gegenzug. Nach Nachweis der jeweiligen Stufe kann bei acht Lernstätten im Briefing das Blockduell gewählt werden. Sie ersetzt die erste Teilaufgabe durch eine neue Transferaufgabe; übrige Aufgaben, Schwellen, Reparaturen, XP und Gegenzug bleiben erhalten. Die Schutzgeistprüfung ermöglicht einmal je Karte eine kostenlose normale Schutzgeistverstärkung, unter demselben Einmal-pro-Runde-Limit wie Honig.

## Eigene Schutzgeister
Nach den fünf Grundlektionen GEIST öffnen. Die Schaltflächen erlauben Rechengeistbau, Import eines WG1- oder WQ1-Codes aus der [echten Scratch-Geistschmiede](Geistreiche_Geistschmiede.sb3), Stationieren, Entfernen und im Hotseat den Quizgeistbau. Name und Gestalt auswählen. Beim Stationieren eine eigene fachlich passende Stätte anklicken: WG1 an Konfettiwerk oder Muffinbank, WQ1 an einer Stätte der gewählten Fachfamilie 6–15. Der Stern markiert den persönlichen Schutzgeist, beim Angriff erscheint die gewählte Figur mit Namen. Die erste Teilaufgabe (und ggf. ihre Reparatur) stammt aus dem eigenen Bauplan, alle weiteren Aufgaben bleiben regulär. Ein eigener Schutzgeist hat in der ersten Teilaufgabe Vorrang vor einem optionalen Blockduell. Die reguläre Schwelle, XP und Schutzgeiststärke ändern sich nicht. Wenn die Stätte verloren geht, wird der stationierte Schutzgeist entfernt; der persönliche Entwurf bleibt in der Werkstatt erhalten.

WG1-Format: Präfix WG1 + sechs Ziffern für Rechenregel, A-Minimum, A-Maximum, B-Minimum, B-Maximum, Zusatz. Regel 1 Addition, 2 Multiplikation, 3 Multiplikation plus Zusatz. Zahlen 1–9, Minimum kleiner Maximum; Zusatz 0 für Regeln 1/2, 1–9 für Regel 3. Beispiel WG1337292 (3–7 mal 2–9, dann +2). Die zentrale Spielregie prüft die Regel und berechnet die Lösung selbst. Falsche oder ungültige Codes verändern den bisherigen Entwurf nicht. Ein Korrekturversuch verwendet andere Zahlen. Die native Werkstatt besitzt ein B-Tasten-Skript, das einen Code und eine Probeaufgabe erzeugt; Kinder verändern echte Setze-, Zufalls- und Rechenblöcke. Details: [WERKSTATT.md](WERKSTATT.md).

Brokkolbert bearbeitet auch neutrale Stätten mit den regulären Standardaufgaben und derselben Antwortprüfung und Eroberungsschwelle wie die menschlichen Spieler. Er berechnet Antworten aus Zahlen und Aufgabenparametern, übersieht bei schwierigen mehrschrittigen Aufgaben manchmal einen Schritt, nutzt ein begrenztes Stichwortwissen und rät bei unbekannten Auswahlfragen. Bei unbekannten offenen Fragen antwortet er mit „weiß ich nicht“. Eigene WG1-Schutzgeister werden weiterhin über ihre tatsächlichen Rechenaufgaben geprüft. Gegnerantwort und Rückmeldung erscheinen automatisch; Gegneraufgaben zählen nicht zur menschlichen Lernstatistik. Eine Fehlantwort kann durch eine andere Aufgabe repariert werden. Scheitert er, bleibt der Besitz unverändert. Kein automatischer Besitzwechsel oder kostenloser Verstärkungsbonus mehr. Bei Orientierungsstätten bearbeitet der Offline-Gegner vorerst Textaufgaben statt eines Parcours. WQ1 bleibt Hotseat vorbehalten. Kein Sprachmodell angeschlossen.

**WQ1 (freie Quizgeister, nur Hotseat):** Vier verschiedene Fragen mit eindeutigen Kurzantworten. Im echten Scratch-Projekt Taste Q drücken, die Setze-Blöcke für Quizfach, Fragen und Lösungen ändern. Der Code hat die Form WQ1|Fachfamilie|Frage 1|Lösung 1|...|Frage 4|Lösung 4. Frage maximal 120, Antwort maximal 32 Zeichen, kein Trennzeichen | im Text; keine leeren Antworten oder Tippkommando h. Fachfamilien 6 Wortarten, 7 Rechtschreibung, 8 Lesen, 9 Natur, 10 Wasser, 11 Karte, 12 Gesellschaft, 13 Technik, 14 Englisch, 15 Richtungen. Eine Lehrkraft oder dritte Person bestätigt im Importdialog alle vier Fragen fachlich; Formatprüfung beweist keine sachliche Richtigkeit. Bei Ablehnung bleibt der alte Entwurf unverändert. Ohne dritte Person können sich beide Kinder gemeinsam vorab über die fachliche Richtigkeit einigen (dann kennen sie allerdings die Lösungen). Alternativ im Hauptspiel GEIST → Quizgeist bauen die vier Fragen und Lösungen eingeben. Ein Angriff erhält eine zufällige Startfrage, Reparaturen verwenden andere Varianten. Kurzantworten werden mit der Scratch-Gleichheitsprüfung verglichen; vermeide mehrdeutige Fragen und akzeptiere keine als korrekt behaupteten unlösbaren Fragen. Das native Programm darf verändert werden, transferiert aber nur Aufgaben und Daten, keinen ausführbaren Fremdcode.

## Buchstabiene

**Während der eigenen Kartenphase jederzeit ohne Zugverlust erreichbar.** Die Buchstaben stehen auch im regionalen Kartenausschnitt links auf der Karte. Antippen öffnet die Blüte; nach dem Besuch bleibt der Kartenausschnitt erhalten.

Die erste Blüte enthält E in der Mitte und K, A, R, T, N, S außen. Insgesamt gibt es zwölf Blüten und 434 unterschiedliche, handverlesene Wörter. Pro Runde wird eine weitere Blüte freigeschaltet (maximal zwölf). Nächste Blüte wechselt zwischen den freigeschalteten Blüten; die Kartenvorschau zeigt stets die ausgewählte Blüte. Der jeweilige mittlere Buchstabe muss vorkommen. Mindestens drei Buchstaben; Wiederholungen erlaubt. Ein Pangramm mit allen sieben Buchstaben erhält eine besondere Rückmeldung, aber keinen zusätzlichen Bonus. Buchstaben antippen oder per Tastatur eingeben. Prüfen (Leertaste), letzten Buchstaben entfernen, leeren und zurück zur Karte sind eigene Schaltflächen. Gefundene Wörter bleiben sichtbar. Ein neues akzeptiertes Wort gibt 1 Honig und 1 XP, solange dein Honigvorrat weniger als 3 beträgt. Bei vollem Vorrat zählen weitere Wörter weiterhin als persönliche Funde; sie geben keine zusätzlichen XP. Du kannst freiwillig weiterüben oder zur Karte zurückkehren. Groß- und Kleinschreibung zählt nicht doppelt. Nicht gelistete Wörter können trotzdem korrekt sein. Wörter werden auch über mehrere Blüten hinweg nur einmal als Fund gewertet. Im Hotseat hat jeder eigene Wortfunde und eine eigene Blütenauswahl bei gleicher Freischaltung.

Einmal je eigener Runde: 1 Honig = fachliches Beispiel, 2 = zusätzliche Reparaturaufgabe, 3 = eigenen Standardschutzgeist verstärken.

## Held, Ausrüstung und Profil

100 XP ergeben eine Stufe und einen freien Skillpunkt. BEUTE zeigt verfügbare Artefakte, Fertigkeiten, Rechenwerkstatt und Lernbuch. Je ein Gegenstand für Kopf, Hand und Füße; erste passende Beute wird automatisch ausgerüstet. Brille: Sprachhinweis; Zählstab: Mathekorrektur; Kompass: drei Parcoursschritte; Stiefel: schneller reisen und zwei Schritte; Hut: Lesekorrektur; Laterne: Sachkorrektur. Fertigkeiten Mathe/Sprache verbessern Hilfen und ab Stufe 2 Reparaturmöglichkeiten; Route gibt Orientierungshilfe und zwei zusätzliche Parcoursschritte je Stufe.

Das Ergebnis bleibt ohne Pflichtbestätigung sichtbar. Profilcode (Solo) bzw. Profil Blau / Profil Rot (Hotseat) blendet den gewünschten Code ein oder aus. HR1/HR2 übertragen XP, Klasse, Gestalt, Fertigkeiten, freie Punkte, Beute und Ausrüstung; HR2 zusätzlich Blockstufe. Karte, Honig, Fragen und Schutzgeistprüfung beginnen neu. WG1-/WQ1-Entwurf getrennt notieren. Hotseat beginnt frisch. Der Profilcode ist ein lokaler Transfercode, kein manipulationssicherer Spielstand.

## Entwicklung und Prüfnachweis

`python3 build.py` baut beide nativen, vollständig editierbaren Scratch-Dateien. Python-Standardbibliothek genügt. Die zentrale Spielregie enthält 24 eigene Blöcke; UI-Menüs, Spielregeln und Wortprüfung haben jeweils eine gemeinsame Zustandsquelle. `hotseat.py` verwaltet den Parteiwechsel, `guardians.py` eigene Schutzgeister, `blockmagic.py` die Blockmagie, `content.py` die Fachaufgaben, `flowers.py` die Blüten und `opponent.py` die Offline-Antwortstrategien.

Version 0.8: 17.819 native Blöcke, 1.077 Grafik-/Tonassets, 434 Wörter in zwölf Blüten. Separate Geistschmiede: sechs Figuren, 238 Blöcke.

- Statische Prüfung und zwölf reguläre Scratch-VM-Testprogramme bestanden (`test_content.py`, `test_vm.cjs`, `test_guardian.cjs`, `test_course.cjs`, `test_campaign.cjs`, `test_profile.cjs`, `test_blockmagic.cjs`, `test_workshop.cjs`, `test_hotseat.cjs`, `test_custom_guardian.cjs`, `test_quiz_guardian.cjs`, `test_flowers.cjs`, `test_opponent.cjs`).
- Zusätzlich zwei vollständige Hotseat-Kampagnen, beide Startseiten bis zum Burgsieg in Runde 9; insgesamt 15 erfolgreiche Prüfläufe.
- Echte Scratch-Ereignisse für Auswahl, Wortblüte, Kartenpfeile, Hinweise, Menüs, Zugwechsel und optionalen Profilcode. Eigene Schutzgeister: gültiger/ungültiger Import, fachliches Veto, Stationierung, Fehler, neue Reparatur, Hinweis ohne zusätzlichen Versuch, Besitzverlust und Offline-Gegnerantwort. Alle zwölf Blüten und Pangramme, rundenabhängige Freischaltung und unabhängige Spielerzustände.
- Statischer Nachweis, dass Brokkolberts Standard-Antwortroutine nicht auf Lösungsschlüssel oder Antworturteile zugreift; tatsächliche Antworten, richtige und falsche Eroberungsprüfungen und unabhängige menschliche Lernstatistik geprüft.
- Spiel SHA256 `6981902353ceac45d602205f353c614ae927f3dcf09e9cba5753304d15de7837`; Werkstatt SHA256 `33c437842f176f7be57f36fbbf13684f6700f7e0f90cbc1d5381560fb2c1ebc5`.

Für die VM-Tests Node.js und `npm install`, dann `npm test` sowie `npm run test:campaign:hotseat`. Die Tests automatisieren Eingaben und verkürzen Wartezeiten; einzelne Fixtures setzen definierte Spielzustände. Keine belastbare Aussage über reale Gewinnraten oder menschliche Spielzeit. Historische Nachweise stehen in der Git-Historie.

## Offene Grenzen

Grafische Abnahme der tatsächlichen Scratch-Darstellung, Touch-Hitboxes, Ton und Schulpraxis (insbesondere Präsentationszeit) bleiben offen. Lokale Sprachmodell-KI und weitere Karten sind nicht Bestandteil dieser integrierten Fassung. Keine Scratch-Erweiterungen oder externen APIs.

Benennungsrevision „Bekämpft die Entgeisterung“: statische Prüfung und fünf gezielte Scratch-VM-Regressionen (Geistschmiede, eigener Rechengeist, Quizgeist, Blockmagie und Gegner) bestanden. Die Profil- und Bauplanformate bleiben unverändert. Keine erneute grafische oder akustische Abnahme.