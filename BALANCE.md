# Strategie- und Balanceuntersuchung (6. Dezember 2026)

Basis: f4c9539dd2d99d0d171378b45750eff5933889d9, native Scratch-Spielregie 0.8.
Keine zweite Spielengine; die Untersuchung ergänzt die bestehenden Funktionsregressionen.

## Reproduktion

```sh
npm install --ignore-scripts --no-package-lock --no-audit --no-fund
node test_balance.cjs conqueror allrounder 23 1 short 0.8 0.8
node test_balance.cjs allrounder conqueror 23 2 short 0.8 0.8
node test_balance.cjs letters scholar 51 2 short 0.8 0.8
node test_balance.cjs conqueror fortress 23 2 short 0.8 0.8
node test_balance.cjs letters scholar 51 2 long 0.8 0.8
node test_balance.cjs allrounder allrounder 52 2 long 0.6 0.9
```

Der Treiber lädt die produktive SB3-Datei in scratch-vm, benutzt ihre Menüs, Antworten und Spielzüge. Seine Strategien sind Testpolitiken, keine Charakterklassen. Die vorgegebene Antwortwahrscheinlichkeit ist ein synthetischer Parameter; der Lösungsschlüssel dient ausschließlich als Orakel für simulierte menschliche Spieler, nicht für den Regelgegner. Die Wortliste dient ebenfalls als Orakel. Wege werden automatisiert gefunden, die menschliche Lese- und Denkzeit wird nicht modelliert. Skillpunkte werden nicht aktiv verteilt. Der Geistschmied ist bewusst noch kein eigenständiges Simulationsprofil; die vorhandenen Werkstatttests sind kein Ersatz für diesen Vergleich.

## Beobachtungen

| Blau / Rot | Seed; Start | Modus; p | Gebiete B:R | Ergebnis | Besitzwechsel fremder Orte / echte Rückeroberungen |
|---|---|---|---|---|---|
| Eroberer / Allrounder | 23; B | kurz; .8/.8 | 2:2 | Remis | 8 / 7 |
| Allrounder / Eroberer | 23; R | kurz; .8/.8 | 2:2 | Remis | 8 / 7 |
| Festungsbauer / Eroberer | 23; B | kurz; .8/.8 | 2:2 | Remis | 8 / 7 |
| Buchstabenmagier / Gelehrter | 51; R | kurz; .8/.8 | 6:6 | Remis | 0 / 0 |
| Allrounder / Allrounder | 51; B | kurz; .6/.9 | 2:2 | Remis | 8 / 7 |
| Eroberer / Festungsbauer | 23; R | kurz; .8/.8 | 2:2 | Remis | 8 / 7 |
| Buchstabenmagier / Gelehrter | 51; R | lang; .8/.8 | 10:16 | Blau, Burg Runde 16 | 6 / 0 |
| Allrounder / Allrounder | 52; R | lang; .6/.9 | 6:13 | Rot, Rundenlimit 24 | 25 / 20 |

Die dritte Zeile ist nur als Zugverlauf verwendbar: der erste Festungsbauer-Treiber prüfte die Sichtbarkeit zu früh und befestigte nichts. Das wurde korrigiert; im gespiegelten Lauf befestigte Rot einmal einen Ort, der anschließend nicht angegriffen wurde. Keine Aussage zur Wirksamkeit der Verteidigung aus diesem Vergleich. Beim ersten Lauf wurden fremde Eroberungen zunächst als Rückeroberungen gezählt; die Tabelle korrigiert dies anhand des Zugprotokolls. Alle acht Partien endeten regulär; es handelt sich um explorative Fälle, keine belastbare Gewinnverteilung.

Aufgaben-/Ressourcenbeispiele: im langen Buchstabenmagier-Lauf 48 Wörter, 32 Honig ausgegeben, 16 übrig; XP 468:460, je 60 Antworten. Im langen Lauf mit unterschiedlichen Antwortwahrscheinlichkeiten jeweils 48 Wörter und 48 Honig ausgegeben; XP 328:468, Antworten 118:96. Letzterer ist ein Warnsignal, keine isolierte Messung von Lernstärkeeffekten. Die Burg kann einen Gebietsdefizit-Sieg ermöglichen (10:16); ob dieser zu leicht ist, muss gezielt geprüft werden.

Ausgewählte Job-IDs: d98d112950b5447ebb50cb40, 71a3148374294c0db99e4d9d, 5f4459f2b25a43b1b3d0246b, 0967d3b0c01a42629ab30479, 7e34445ece304cd8a202024e, 51ae2d63f970411a80c21187, 2ca9d4a8b672495e865a9808, 643dac84eca24abc891e8971.

## Mechanismen

- Karte: 34 Knoten einschließlich Burgen, 44 Kanten, exakt spiegelsymmetrischer Verbindungsgraph; Burgdistanz 7. Zwei Brücken, erreichbare eigene Gebiete eröffnen weitere Wege. Topologische Symmetrie ist keine vollständige Fairness.
- Angriff: Kampagne 3/4/5 Aufgaben für neutral/geschützt/verstärkt, jeweils höchstens eine falsche Antwort nach Reparatur; Kurzspiel 2/3/4. Eine reguläre Reparatur, Boni können zusätzliche erlauben. Bei unabhängigen Antworten mit p=.8 beträgt die theoretische Erfolgswahrscheinlichkeit 97,28/94,208/90,112 Prozent, mit zwei Reparaturen 99,328/98,304/96,6656 Prozent. Bei p=.6 und einer Reparatur 82,08/68,256/54,432 Prozent. Bei p=1 scheitert keine dieser Prüfungen. Mehr Aufgaben als Verteidigung trifft schwächere Angreifer besonders. Das Modell ist keine Messung von Kindern.
- Wiederholte Eroberung eines Brückenknotens ist bei offensiven Testpolitiken dominant; andere Zielprioritäten können den Kreislauf verlassen. Daher nicht vorschnell eine starre Sperre einführen.
- Honig: Wörter werden einmalig über Blüten hinweg belohnt, aber ohne Zugkosten und ohne Mengengrenze. Ein Einsatz pro eigener Runde, Kosten 1/2/3 für Beispiel/Reparatur/Verstärkung. Bis zu 434 einzigartige Wörter können theoretisch 434 XP liefern. Der Ressourcenüberhang im Langlauf zeigt, dass kostenloses Sammeln über den tatsächlichen Bedarf hinaus möglich ist; reale Wartezeit unbekannt.
- XP/Beute: XP verbleiben auch bei fehlgeschlagener Eroberung; ortsbezogene XP- und Beutegrenzen hemmen Wiederholungsfarm. Reparatur- und Ausrüstungsboni können dennoch fachliche Vorteile kumulieren. Keine pauschale Abwertung des Lernfortschritts.
- Schutzgeister: eigene Aufgabe ersetzt eine Aufgabe statt zusätzliche Verteidigungswirkung zu liefern. Die Verstärkung erhöht bisher nur die Prüfmenge und verliert bei gescheitertem Angriff eine Stufe. Die Geistschmied-Strategie muss noch in realen Zügen untersucht werden.
- Brokkolbert: legale Wege und nachvollziehbare Zielgewichte vorhanden; tatsächliche Antwortversuche statt gewürfelter Gesamterfolge. Sein Rechenverfahren bei eigenen Aufgaben lässt bei einer Regel den zusätzlichen Summanden stets aus: potenziell systematisch ausnutzbar. Strategie- und Antwortstärke sind noch nicht frei kombinierbar; kein Ausgleich durch Zugriff auf Lösungsschlüssel. Eigene Programme, Aufgabenfamilien und Antwortfehler getrennt testen.
- Burg: ab Runde 9, mindestens sechs Stätten und drei Kernfächer. Der gezielte Burgsieg kann als Rückkehrmöglichkeit dienen, muss aber durch sichtbare Bedrohung und sinnvolle Verteidigung beantwortbar sein.

## Kleine, gegeneinander prüfbare Änderungen (noch nicht implementiert)

1. Wortübung unbegrenzt lassen, aber strategischen Nutzen begrenzen: Variante A nur Honig bis zu einem kleinen Vorratslimit, keine Wort-XP; Variante B nur die ersten drei neuen Wörter je Zug belohnen. Keine Zeitstrafe für langsame Leser. Mit Nullvariante vergleichen; prüfen, ob Üben außerhalb des Zugs gemeinsam möglich ist.
2. Schutzgeistwirkung von Fachschwierigkeit entkoppeln: eine Verstärkung könnte einen erfolgreichen Angriff einmal abfangen und dabei verbraucht werden. Keine kostenlose sofortige Wiederherstellung; sonst unauflösbare Engstelle. Gegenentwurf: Schutz ausschließlich durch Wege/Positionierung, weniger Sonderregeln. Vor Einführung auf Burgzugänge, Stalemate und schwächere Angreifer prüfen.
3. Zielpriorität des Regelgegners um erreichbare Burggefahr, Brückenverlust und alternative Fronten verbessern; Zielabsicht vorab sichtbar machen. Fachliche Fehlerprofile separat verändern, insbesondere feste systematische Fehlantworten. Keine verdeckten Vorteile.
4. Unterschiedliche Lernniveaus an gleichwertiger Erfolgsaussicht und angemessener Lernherausforderung ausrichten, nicht an bloßen XP. Gegenprobe: dieselbe strategische Politik bei getauschten Niveaus/Startseiten; Ausrüstung und Fertigkeitsverteilung explizit variieren.
5. Kooperation zunächst durch wechselnde Rollen (Planen, Programmieren, Lösen) innerhalb einer Partie, ohne weitere Engine. Eine gemeinsame Kampagne erst nach menschlicher Erprobung.

Designtransfer: Into the Breach (sichtbare Gegnerabsichten, räumliche Entscheidungen), Battle for Wesnoth (Position und Bewegungsrestriktionen), Heroes of Might and Magic (Bedeutung von Orten und Wegen). Keine Übernahme von Armee-, Ressourcen- oder komplizierten Verwaltungsmechaniken.

## Abnahmegrenzen

Noch keine robuste Balance, keine Aussage über reale Kinderwartezeit, kein vollständiger Geistschmied- oder Solo-Simulationsvergleich, keine unabhängigen neuen Lernstufen, keine aktive Fertigkeitsverteilung, keine KI-Anbindung oder Modellinstallation. Die Ergebnisse begründen gezielte Regelversuche, aber keinen Nachweis einer verbesserten produktiven Spielversion.

## Experiment: kleiner Honigvorrat

Umgesetzt: maximal drei Honige als persönlicher Vorrat, ohne neue Zustandsvariable. Neue akzeptierte Wörter bleiben unabhängig vom Vorrat einmalige Funde; Honig und XP werden gemeinsam nur unterhalb der Vorratsgrenze vergeben. Nach einem Verbrauch können ausschließlich neue Funde den Vorrat wieder füllen. Keine Zeitgrenze, kein zusätzlicher Gegenzug, Kosten und Einmal-pro-Runde-Limit unverändert. Drei ist die größte vorhandene Einzelzahlung. Die Begrenzung ist eine bewusste Abweichung von der früheren Konzeptentscheidung gegen Kontolimits. Ein reines XP-Verbot wäre einfacher zu erklären, würde aber sämtliche Wort-XP auch bei strategisch sinnvollem Sammeln abschaffen; eine separate Belohnungsgrenze je Runde erfordert zusätzlichen Zustand.

Vier identisch parametrierte native Vergleichsläufe (Seed, Startseite, Antwortwahrscheinlichkeit, Strategie):

| Blau / Rot | Ergebnis alt / neu | Honig ausgegeben alt / neu | Befund |
|---|---|---|---|
| Eroberer / Allrounder, kurz | 2:2 / 2:2 | 0:8 / 0:8 | Gleiches Brückenpatt |
| Eroberer / Festungsbauer, kurz | 2:2 / 2:2 | 0:3 / 0:3 | Gleiche einmalige Befestigung |
| Buchstabenmagier / Gelehrter, lang | Burgsieg Blau Runde 16 / gleich | 32:0 / 32:0 | 48 Funde, XP Blau 468 → 453, Resthonig 16 → 1 |
| Allrounder / Allrounder, lang, .6/.9 | 6:13 / 6:13 | 48:48 / 48:48 | Gleicher Spielverlauf, XP 328:468 |

Job-IDs: d96e8a238b9d47deae1a8b69, eb7c3fa5f1c04913a53e202e, 622058f502bf489baaeb1b6e, d4a4648d6a6f41ada17d9c82. Vollständiges npm test: 2be1d14e172d400bb21403f7; zusätzlich erweiterte Refill-Regression einschließlich tatsächlicher defensiver Ausgabe: 41a4ad0d4e574683b9328d80. Alle abgeschlossen. Hauptspiel-SHA256 b358e4a2df7781c6715272e1ad980f01900731c099bffcecadd21bec3457a3a0.

Die Testpolitiken sammeln weiterhin vorgegebene Wortzahlen; sie messen keine realen Wartezeitreduktionen. Die Variante reduziert den Anreiz zum übermäßigen Sammeln und erhält in diesen Läufen sämtliche tatsächlich getätigten Käufe. Der Effekt auf menschliche Motivation, Lernverhalten, Patt und fachliche Fairness ist nicht nachgewiesen. Die Änderung ist bewusst eng begrenzt; weitere Regelversuche getrennt prüfen.
