# Hirnreiche spielen – Version 0.8

## Start

[Hirnreiche.sb3](Hirnreiche.sb3) im [Scratch-Editor](https://scratch.mit.edu/projects/editor/) oder TurboWarp Desktop laden (Datei → Von deinem Computer laden), dann die grüne Flagge anklicken.

| Schaltfläche | Modus |
|---|---|
| Schulmission · sofort | Vier Runden, Morgenfeder (Eule, Zahlenritter) |
| Kampagne | Einzelspieler, bis zu 24 Runden |
| Profil laden | HR1/HR2-Profil in neue Einzelspieler-Kampagne übernehmen |
| Schulmission / eigener Held | Vier Runden, eigene Figur |
| Zu zweit · kurz | Hotseat, je vier Züge |
| Zu zweit · Kampagne | Hotseat, je bis zu 24 Züge |

Im Hotseat wählt jeder Name, Gestalt und Klasse, anschließend die Startpartei. Bei Wiederholungspartien die Startseite wechseln. XP, Fertigkeiten, Ausrüstung, Honig, Wortfunde, Lern- und Programmierfortschritt sowie XP-/Beutegrenzen gehören jeweils einem Spieler. Karte, Besitz, Wächter und beide Figurenpositionen sind gemeinsam. Beim Wechsel die nächste Person bestätigen lassen. Der offene Scratch-Editor ist kein manipulationssicherer Wettbewerbsmodus.

## Erobern, reisen, gewinnen

Die Welt mit 64 × 48 Feldern umfasst 32 Lernstätten, zwei Burgen und zwei Flussübergänge. In der Grenzmission besitzt jedes Reich zwei Stätten, in der Kampagne startet es in seiner Burg. Helle Stätten sind erreichbar. Die Figur reist automatisch. Eigene Stätten sind Durchgangsorte ohne Gegenzug, sofern dort nicht eine Wächterverstärkung angeboten wird. Nach einem gescheiterten Angriff kehrt die Figur zum vorherigen Ort zurück. Bei Verlust des eigenen Standorts weicht sie auf einen eigenen Nachbarort oder die eigene Burg aus.

Eine erreichbare fremde oder neutrale Stätte anklicken, Anforderungen lesen und Prüfung beginnen. Zurück bricht ohne Zug ab. Nicht verfügbare Menüoptionen werden ausgegraut oder nicht angeboten.

| Herausforderung | Kampagne | Grenzmission |
|---|---:|---:|
| Neutral | 2 von 3 | 1 von 2 |
| Standardwächter | 3 von 4 | 2 von 3 |
| Verstärkter Wächter | 4 von 5 | 3 von 4 |

Auswahlantworten anklicken, freie Antworten eintippen. Tipp bzw. H (bei Texteingabe h) zeigt die Hilfe. Die fachliche Rückmeldung erscheint direkt auf der Bühne; Weiter oder Leertaste setzt fort. Die erste falsche Antwort darf durch eine neue Reparaturaufgabe korrigiert werden. Honig, Fertigkeiten und Ausrüstung ermöglichen bis zu zwei zusätzliche Reparaturen. Kein Zeitlimit. In den Orientierungsaufgaben zählen Schritte statt Zeit; Wände sind nicht passierbar.

KARTE wechselt Übersicht und Ausschnitt. Die sichtbaren Richtungspfeile oder Pfeiltasten verschieben den Ausschnitt. TON AN/AUS oder M schaltet Kartenmusik. BEUTE öffnet das Inventar, CODE die Blockmagie, WACHE die persönlichen Wächter, HAIN die Buchstabiene. PASS beendet nach Bestätigung einen Hotseat-Zug. Üben und der Besuch von Menüs kosten keinen Zug.

Nach einem verbrauchten Zug folgt im Einzelspieler Brokkolbert, im Hotseat die andere Partei. Nach je einem Zug beider Parteien steigt die Runde. Der Offline-Regelgegner nimmt neutrale Orte sicher ein; seine Zielwahl berücksichtigt Weglänge, Brücken, fehlende Fachgebiete und Annäherung an die Spielerburg.

## Blockmagie
CODE öffnet die Burgwerkstatt von jedem Ort aus, ohne den strategischen Standort zu verändern. Fünf aufeinander aufbauende Lektionen mit Einführungsbeispiel, Vorhersage und je zwei praktisch ausgeführten Aufgaben: Ereignis/Reihenfolge, Bewegung, Wiederholung, Falls/sonst, Variablen. Die kombinierte Wächterprüfung (6) setzt alle fünf voraus. Die Blockwerkbank zeigt eine Programmliste und anklickbare, farbige Befehle; bis zu zwölf Zeilen, keine frei verschachtelbaren Programme. Testlauf und Einzelschritt, Rückmeldung und Korrektur ohne Zeitlimit. Üben gibt keine XP und keinen Gegenzug. Nach Nachweis der jeweiligen Stufe kann bei acht Lernstätten im Briefing Option 5 gewählt werden. Sie ersetzt die erste Teilaufgabe durch eine neue Transferaufgabe; übrige Aufgaben, Schwellen, Reparaturen, XP und Gegenzug bleiben erhalten. Die Wächterprüfung ermöglicht einmal je Karte eine kostenlose normale Wächterverstärkung, unter demselben Einmal-pro-Runde-Limit wie Honig.

## Eigene Wächter
Nach den fünf Grundlektionen WACHE öffnen. 1 baut eine eigene Rechenregel, 2 importiert einen WG1- oder WQ1-Code aus der [echten Scratch-Wächterwerkstatt](Hirnreiche_Waechterwerkstatt.sb3), 3 stationiert, 4 entfernt, 5 erstellt ein freies Quiz im Hotseat. Name und Gestalt auswählen. Beim Stationieren eine eigene fachlich passende Stätte anklicken: WG1 an Konfettiwerk oder Muffinbank, WQ1 an einer Stätte der gewählten Fachfamilie 6–15. Der Stern markiert den persönlichen Wächter, beim Angriff erscheint die gewählte Figur mit Namen. Die erste Teilaufgabe (und ggf. ihre Reparatur) stammt aus dem eigenen Bauplan, alle weiteren Aufgaben bleiben regulär. Ein eigener Wächter hat in der ersten Teilaufgabe Vorrang vor einem optionalen Blockduell. Die reguläre Schwelle, XP und Wächterstärke ändern sich nicht. Wenn die Stätte verloren geht, wird der stationierte Wächter entfernt; der persönliche Entwurf bleibt in der Werkstatt erhalten.

WG1-Format: Präfix WG1 + sechs Ziffern für Rechenregel, A-Minimum, A-Maximum, B-Minimum, B-Maximum, Zusatz. Regel 1 Addition, 2 Multiplikation, 3 Multiplikation plus Zusatz. Zahlen 1–9, Minimum kleiner Maximum; Zusatz 0 für Regeln 1/2, 1–9 für Regel 3. Beispiel WG1337292 (3–7 mal 2–9, dann +2). Die zentrale Spielregie prüft die Regel und berechnet die Lösung selbst. Falsche oder ungültige Codes verändern den bisherigen Entwurf nicht. Ein Korrekturversuch verwendet andere Zahlen. Die native Werkstatt besitzt ein B-Tasten-Skript, das einen Code und eine Probeaufgabe erzeugt; Kinder verändern echte Setze-, Zufalls- und Rechenblöcke. Details: [WERKSTATT.md](WERKSTATT.md).

Der bisherige Offline-Brokkolbert berechnet bei persönlichen Rechenwächtern eine echte Antwort aus den Operanden, nicht aus der Lösung. Er kann plus und mal, übersieht bei zweistufigen Regeln den Zusatz. Die übrigen Prüfungen sind weiterhin simuliert, neutrale Stätten nimmt er derzeit automatisch. Kein Sprachmodell angeschlossen.

**WQ1 (freie Quizwächter, nur Hotseat):** Vier verschiedene Fragen mit eindeutigen Kurzantworten. Im echten Scratch-Projekt Taste Q drücken, die Setze-Blöcke für Quizfach, Fragen und Lösungen ändern. Der Code hat die Form WQ1|Fachfamilie|Frage 1|Lösung 1|...|Frage 4|Lösung 4. Frage maximal 120, Antwort maximal 32 Zeichen, kein Trennzeichen | im Text; keine leeren Antworten oder Tippkommando h. Fachfamilien 6 Wortarten, 7 Rechtschreibung, 8 Lesen, 9 Natur, 10 Wasser, 11 Karte, 12 Gesellschaft, 13 Technik, 14 Englisch, 15 Richtungen. Eine Lehrkraft oder dritte Person bestätigt im Importdialog alle vier Fragen fachlich; Formatprüfung beweist keine sachliche Richtigkeit. Bei Ablehnung bleibt der alte Entwurf unverändert. Ohne dritte Person können sich beide Kinder gemeinsam vorab über die fachliche Richtigkeit einigen (dann kennen sie allerdings die Lösungen). Alternativ im Hauptspiel WACHE → 5 die vier Fragen und Lösungen eingeben. Ein Angriff erhält eine zufällige Startfrage, Reparaturen verwenden andere Varianten. Kurzantworten werden mit der Scratch-Gleichheitsprüfung verglichen; vermeide mehrdeutige Fragen und akzeptiere keine als korrekt behaupteten unlösbaren Fragen. Das native Programm darf verändert werden, transferiert aber nur Aufgaben und Daten, keinen ausführbaren Fremdcode.

## Buchstabiene

**Während der eigenen Kartenphase jederzeit ohne Zugverlust erreichbar.** Die Buchstaben stehen auch im regionalen Kartenausschnitt links auf der Karte. Antippen öffnet die Blüte; nach dem Besuch bleibt der Kartenausschnitt erhalten.

E muss vorkommen, außen K, A, R, T, N, S. Mindestens drei Buchstaben; Wiederholungen erlaubt. Die handverlesene Liste enthält 211 Wortformen. Buchstaben antippen oder per Tastatur eingeben. Prüfen (Leertaste), letzten Buchstaben entfernen, leeren und zurück zur Karte sind eigene Schaltflächen. Gefundene Wörter bleiben sichtbar. Ein neues akzeptiertes Wort gibt 1 Honig und 1 XP. Groß- und Kleinschreibung zählt nicht doppelt. Nicht gelistete Wörter können trotzdem korrekt sein. Im Hotseat hat jeder getrennte Funde derselben Blüte.

Einmal je eigener Runde: 1 Honig = fachliches Beispiel, 2 = zusätzliche Reparaturaufgabe, 3 = eigenen Standardwächter verstärken.

## Blockmagie

CODE ist von jeder Kartenposition aus zugänglich. Fünf aufeinander aufbauende Lektionen: Ereignis/Reihenfolge, Bewegung, Wiederholung, Falls/sonst, Variablen. Jede umfasst Vorhersage und zwei praktische Proben. Die kombinierte Wächterprüfung setzt alle fünf voraus. Die Lernwerkbank führt eine begrenzte Blocksprache mit bis zu zwölf Befehlszeilen aus; Testlauf und Einzelschritt, Löschen und Verschieben sind möglich. Üben gibt keine XP und keinen Gegenzug.

Nach Nachweis der Stufe sind an acht Lernstätten optionale Blockduelle verfügbar. Diese ersetzen die erste Teilaufgabe; die restlichen Regeln bleiben erhalten. Die Wächterprüfung ermöglicht einmal je Karte eine kostenlose normale Wächterverstärkung unter dem bestehenden Einmal-pro-Runde-Limit.

## Eigene Wächter

Nach den fünf Grundlektionen WACHE öffnen. Eigene Rechenregel bauen oder WG1-Code aus der [nativen Scratch-Wächterwerkstatt](Hirnreiche_Waechterwerkstatt.sb3) laden, Name und Gestalt auswählen. Stationieren oder entfernen erfolgt durch Auswahl einer eigenen Konfettiwerk-/Muffinbank-Stätte. Der Stern markiert den persönlichen Wächter. Beim Angriff stammt die erste Teilaufgabe einschließlich einer möglichen Reparatur aus seinem Bauplan. Ein eigener Wächter hat keine zusätzliche XP- oder Eroberungsschwelle. Bei Verlust der Stätte verschwindet er dort; der Entwurf bleibt erhalten.

WG1: Präfix und sechs Ziffern für Rechenregel, A-Minimum, A-Maximum, B-Minimum, B-Maximum, Zusatz. Regel 1 Addition, 2 Multiplikation, 3 Multiplikation plus Zusatz. Zahlen 1–9, Minimum kleiner Maximum, Zusatz 0 bei Regeln 1/2, 1–9 bei Regel 3. Beispiel WG1337292 (3–7 mal 2–9, danach +2). Die Spielregie prüft den Bauplan und berechnet die Lösung. Ungültige Codes verändern den bisherigen Entwurf nicht. Reparaturaufgaben verwenden andere Zahlen. Die native Werkstatt besitzt ein B-Tasten-Skript zur Code- und Probeaufgabenerzeugung. Details in [WERKSTATT.md](WERKSTATT.md).

Brokkolbert berechnet bei persönlichen Rechenwächtern Antworten aus den Operanden. Bei zweistufigen Regeln übersieht er den Zusatz. Die übrigen Prüfungen bleiben regelbasiert simuliert; kein Sprachmodell angeschlossen.

## Held, Ausrüstung und Profil

100 XP ergeben eine Stufe und einen freien Skillpunkt. BEUTE zeigt verfügbare Artefakte, Fertigkeiten, Rechenwerkstatt und Lernbuch. Je ein Gegenstand für Kopf, Hand und Füße; erste passende Beute wird automatisch ausgerüstet. Brille: Sprachhinweis; Zählstab: Mathekorrektur; Kompass: drei Parcoursschritte; Stiefel: schneller reisen und zwei Schritte; Hut: Lesekorrektur; Laterne: Sachkorrektur. Fertigkeiten Mathe/Sprache verbessern Hilfen und ab Stufe 2 Reparaturmöglichkeiten; Route gibt Orientierungshilfe und zwei zusätzliche Parcoursschritte je Stufe.

Das Ergebnis bleibt ohne Pflichtbestätigung sichtbar. Profilcode (Solo) bzw. Profil Blau / Profil Rot (Hotseat) blendet den gewünschten Code ein oder aus. HR1/HR2 übertragen XP, Klasse, Gestalt, Fertigkeiten, freie Punkte, Beute und Ausrüstung; HR2 zusätzlich Blockstufe. Karte, Honig, Fragen und Wächterprüfung beginnen neu. WG1-Entwurf getrennt notieren. Hotseat beginnt frisch. Der Profilcode ist ein lokaler Transfercode, kein manipulationssicherer Spielstand.

## Entwicklung und Prüfnachweis

`python3 build.py` baut beide nativen, vollständig editierbaren Scratch-Dateien. Python-Standardbibliothek genügt. Die zentrale Spielregie enthält 21 eigene Blöcke; UI-Menüs, Spielregeln und Wortprüfung haben jeweils eine gemeinsame Zustandsquelle. `hotseat.py` verwaltet den Parteiwechsel, `guardians.py` eigene Wächter, `blockmagic.py` die Blockmagie, `content.py` die Fachaufgaben und Wortliste.

Version 0.7: 14.884 native Blöcke, 952 Grafik-/Tonassets, 211 Wörter. Separate Wächterwerkstatt: sechs Figuren, 146 Blöcke.

- Statische Prüfung und neun reguläre Scratch-VM-Testprogramme bestanden (`test_content.py`, `test_vm.cjs`, `test_guardian.cjs`, `test_course.cjs`, `test_campaign.cjs`, `test_profile.cjs`, `test_blockmagic.cjs`, `test_workshop.cjs`, `test_hotseat.cjs`, `test_custom_guardian.cjs`).
- Zusätzlich zwei vollständige Hotseat-Kampagnen, beide Startseiten bis zum Burgsieg in Runde 9; insgesamt zwölf erfolgreiche Prüfläufe.
- Echte Scratch-Ereignisse für Auswahl, Wortblüte, Kartenpfeile, Hinweise, Menüs, Zugwechsel und optionalen Profilcode. Eigene Wächter: gültiger/ungültiger Import, Stationierung, Fehler, neuer Reparaturversuch, Hinweis ohne zusätzlichen Versuch, Besitzverlust und Offline-Gegnerantwort.
- Spiel SHA256 `8134f87b1c2c9d38d0f2cf127fd0afd678f5b1610697b0dd0c4f8443c4f6205d`; Werkstatt SHA256 `21e10e19dc5f250409e3b8f76dd40b4fb11c450ad1f09ba650b0e47a6fc93235`.

Für die VM-Tests Node.js und `npm install`, dann `npm test` sowie `npm run test:campaign:hotseat`. Die Tests automatisieren Eingaben und verkürzen Wartezeiten; einzelne Fixtures setzen definierte Spielzustände. Keine belastbare Aussage über reale Gewinnraten oder menschliche Spielzeit. Historische Nachweise stehen in der Git-Historie.

## Offene Grenzen

Grafische Abnahme der tatsächlichen Scratch-Darstellung, Touch-Hitboxes, Ton und Schulpraxis (insbesondere Präsentationszeit) bleiben offen. Quizwächter, lokale Sprachmodell-KI und weitere Karten sind nicht Bestandteil dieser integrierten Fassung. Keine Scratch-Erweiterungen oder externen APIs.
