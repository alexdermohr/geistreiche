# Hirnreiche — Die Krone der Klugschnäbel

**Konzeptstand 0.1 · 5. Dezember 2026 · Noch keine Spielimplementierung**

Ein deutschsprachiges, rundenbasiertes Fantasy-Lernstrategiespiel für Klasse 4, inspiriert von der Abenteuerkarten-Mechanik klassischer Strategiespiele. Kein Nachbau fremder Grafiken, Figuren, Musik oder Spielwelten. Native Scratch-3-Blöcke; eine editierbare SB3 ist das Ziel. Der bestehende Quatschakademie-Prototyp bleibt getrennt.

## 1. Vision und Grenzen

Nicht Quiz mit Landkarte, sondern ein Strategiespiel, in dem Wissen Eroberung, Verteidigung, Erkundung und Produktion ermöglicht. Zwei konkurrierende Reiche, zwei Helden, eine große begehbare Karte; eine Stätte pro Zug, sichtbare Fahnen und ein zurückgelassener Wächter je besetzter Stätte. Der Gegner spielt nach jedem abgeschlossenen Zug. Im Mittelpunkt stehen mathematisches, sprachliches, naturwissenschaftliches und gesellschaftliches Denken, Wissenserwerb und begründete Entscheidungen. Keine Lesegeschwindigkeitswertung, keine Gewalt, kein Glücksspiel, keine personenbezogenen Daten, keine KI-API im Spiel.

**Erste Karte:** Das Tal der verdrehten Gesetze. Burg Morgenfeder gegen Burg Krawallkamm. Baron Brokkolbert will per Krone der Klugschnäbel den Mittwoch streichen und alle Pferde durch motorisierte Brokkolis ersetzen. Jede Landschaft und jede Figur ist eigenständig, kindgerecht und absurd. Der Humor erwächst aus Situationen und Reaktionen, nicht aus Alkohol, Bloßstellung oder dem Auslachen falscher Antworten.

**Spielumfang:** 64 × 48 logische Kacheln, 32 neutrale Stätten (16 fachliche Familien, je zwei unterschiedlich gestaltete Varianten), zwei Burgen, eine zusammenhängende Kampagne. Langmodus zunächst 24 Runden als abstimmbarer Richtwert. Kurze Schulmission auf derselben Karte: fünf Runden, mindestens vier Lernbegegnungen, Abschluss und Auswertung; Ziel 8–10 Minuten nach Einführung, erst im Klassentest zu bestätigen. Weitere Karten ausdrücklich nicht implementieren, aber dieselbe Zustandsstruktur verwenden.

## 2. Vorbilder und Bildungsgrundlage

- [Heroes III, Originalhandbuch (Adventure Map, S. 13–17)](https://steamcdn-a.akamaihd.net/steam/apps/297000/manuals/BONUS_Heroes_of_Might_and_Magic_III_HDEdition_OldManual1999_EN.pdf): erkundbare Welt, Zugwechsel, Helden, Minen, Fahnen, Burgen, Ressourcen und Übersichtskarte. Eigene Übersetzung des Prinzips in Lernkämpfe statt Armeen.
- [DragonBox Big Numbers](https://www.dragonbox.com/products/big-numbers): Rechenhandlungen im Spielkontext.
- [Wordwall](https://wordwall.net/): unterschiedliche Aufgabentypen einschließlich Sortieren, Zuordnen und Satzreihenfolge.
- [ThinkFun Rush Hour](https://www.ravensburger.us/en-US/products/games/thinkfun/rush-hour-76582): planbare räumliche Logik statt Reflexdruck.
- [Hamburger Bildungsplan Grundschule](https://www.hamburg.de/politik-und-verwaltung/behoerden/bsfb/veroeffentlichungen/bildungsplaene/start-grundschule-122924), Rahmenpläne [Mathematik](https://dokumente.hamburg.de/resource/blob/122898/35b9d1599f2fa43cc76f979697addfe3/mathematik-gs-2022-data.pdf), [Deutsch](https://dokumente.hamburg.de/resource/blob/122874/aacaaaccee5fe7b6d13400ccc89589ee/deutsch-gs-2022-data.pdf), [Englisch](https://dokumente.hamburg.de/resource/blob/122890/4b72869d52ce04307b957f15e256795a/englisch-gs-2022-data.pdf), [Sachunterricht](https://dokumente.hamburg.de/resource/blob/122914/bea7592db01da8657f1c412bfbb0eb08/sachunterricht-gs-2022-data.pdf). Die vier Kernfächer bilden das Gerüst. Die Aufgaben werden an den individuellen Unterrichtsstand angepasst; keine Behauptung, alle Regelanforderungen der Grundschule abzudecken.
- [Forschung zu Abrufübung und verschränktem Lernen](https://pubmed.ncbi.nlm.nih.gov/35436145/): Begründung für wiederkehrende, variierte Abrufaufgaben mit Feedback; diese Einzelstudie untersuchte ältere Lernende und beweist keine Wirksamkeit unseres Spiels für Viertklässler. Praxistest erforderlich.

## 3. Spielrunde (normativ für V1)

1. Spielerphase: Karte ansehen, Route planen, Inventar öffnen, optional einen Wächter verbessern. Weltzeit steht still. Pfeiltasten auf Wegen oder Klick auf Ziel mit berechneter Route; Abbruch vor verbindlicher Begegnung kostenlos. Die Figur läuft sichtbar, kein Teleport.
2. Stätte betreten: Name, Besitzer, Fachgebiet, Schwierigkeitsstufe und Bedienung anzeigen. Herausforderung erst mit **Bereit/Start** aktivieren. Vorbereitungsseite beliebig lange lesbar. Keine Zeit für fachliche Antworten messen oder auswerten. Auch zwischen Aufgaben auf Weiter warten. Bei zeitgebundener Bewegung erst nach separatem Start mit kurzer sichtbarer Anlaufzeit zählen.
3. Neutrale Stätte: drei gleichwertige Aufgaben, zwei korrekte Antworten für die Fahne. Besetzte Stätte: vier neue, schwerere Aufgaben derselben fachlichen Familie, drei richtige Antworten für Eroberung; aufgewerteter Wächter verlangt zusätzlich eine Transferaufgabe (vier von fünf). Geschicklichkeitsstätten nutzen vergleichbare, etwas schwierigere Varianten, nicht schnellere Lesetimer. Schwierigkeitsniveau bleibt im gewählten Lernprofil.
4. Fehler: konkrete Erklärung, danach eine frische vergleichbare Reparaturaufgabe für die erste falsche Antwort (je Begegnung höchstens eine). Sie kann den Fehler korrigieren, aber keine zusätzlichen Punkte erzeugen. Hinweise kostenlos, keine XP-Strafe. Freiwilliges Aufgeben nach Start kostet den Zug; vor Start darf man zurück.
5. Abschluss: bei Erfolg atomar Eigentümer und Flagge ändern, neuer Wächter des Stättentyps erscheint. Voriger Wächter entfällt. Beute beim ersten eigenen Gewinn der Stätte; kein Farming durch Wiedereroberungen. Misserfolg belässt Eigentümer und Wächter unverändert. Lernfeedback auch dann, wenn Eroberung misslingt.
6. Gegenzug: exakt ein gegnerischer Besuch nach jedem verbrauchten Spielerzug, auch Misserfolg. Antiheld läuft sichtbar zu seinem gewählten Ziel; bei neutraler Stätte setzt er sicher seine Flagge. Bei besetzter Stätte wird die Verteidigung rechnerisch auf Basis desselben Fach-/Wächtertyps und des Gegnerprofils aufgelöst. Die KI kann scheitern, Fahne bleibt dann unverändert. Keine zusätzlichen Züge und keine Aktionen während Lesen oder Menüs. Kampfabschluss ist eine einmalige Transaktion; Eingaben bis zu deren Ende ignorieren. 
7. Rundenende: Einnahmen beider Seiten, Rang und Karte aktualisieren, Lernfortschritt anzeigen. Siegprüfung nach beiden Aktionen; bei endgültiger Burg-Eroberung endet die Partie unmittelbar (einziger Ausnahmefall für entfallenden Gegenzug).

**Erreichbarkeit:** Eine einzige symmetrische Wegnetzkarte; von aktueller Position aus durch eigene Stätten und freie Straßenkreuzungen bis zur nächsten fremden/neutralen Stätte. Kein Durchmarsch durch fremde Stätten ohne Herausforderung. Eigene Knoten können für Transit durchlaufen werden; ein eigener Besuch ohne Herausforderung zählt nicht als neuer Zug. Spieler und Antiheld haben dieselben zulässigen Zielmengen. Startknoten bleibt für Abreise gültig, auch wenn Gegner ihn inzwischen eingenommen hat. Wenn keine fremde Stätte erreichbar ist, gilt die Burg als mögliches Ziel, sofern Siegel erfüllt sind; sonst legaler Ersatzzug zur eigenen Burg ohne Einkommenstrick. Kartenvalidator prüft, dass bis zu einer Terminalbedingung in erreichbaren Zuständen ein sinnvoller Zug möglich ist. Kein Zug für bloßes Schauen und kein Warten als Ressourcenfarm.

## 4. Karte und Präsentation

64 × 48 Kacheln = 3072 logische Felder. Kamera zeigt ca. 16 × 12 Kacheln bei 24 Pixeln: 384 × 288 Pixel, dazu HUD, Minikarte und Bedienung. 16 Bildschirmflächen im Grundmaß. Kleine Helden (12–18 Bühnenpixel) mit gut sichtbarem Auswahlring. Stätten sind größer und per Klick identifizierbar. Übersichtskarte zeigt beide Burgen, Flaggen und Helden. Vier Regionen mit je acht Lernstätten: Wald der Wörter, Rechengebirge, Tal der Erfindungen, Nebelmoor der Natur und Sprachen. Wege, Gebirge, Wasser, Brücken und Engstellen sind funktional. Spiegelähnliche Zugänge zu den Fachtypen, nicht langweilig identische Grafik. Karte und Wegnetz aus einer einzigen Datenquelle. Kein Rendern tausender Klone; vorbereitete Kachelabschnitte, sichtbare Objekte plus HUD, Kameraoffset und Culling. Ziel < 150 gleichzeitig sichtbare Klone; reale Performance im regulären Scratch prüfen. Entfernungen und Passierbarkeit bestimmen die Route; die Bewegungsanimation verbraucht keine weitere Runde. Feindzug kann nach Anzeige des Ergebnisses visuell übersprungen werden, niemals zweimal auslösen.

Burgmenü: Karte, Held, Rucksack, Wächterübersicht, Lernbuch, Wissenswerkstatt. Kein aufwendiger zweiter Städtebau- oder Armeesimulator in V1.

## 5. Stätten (32 Orte, 16 Familien)

Je Zeile zwei unterschiedliche Stätten mit demselben Aufgabentyp. Mindestens 30 von 32 Orten sind Wissens-/Denkaufgaben; nur zwei sind Geschicklichkeit (6,25 %). V1-Soll, nicht bereits implementierte Inhalte.

| Nr. | Fach | Stätten A / B | Neutral / schwerer Wächter |
|---|---|---|---|
| 1 | Mathe: Zahlverständnis | Zahlenzwergmine / Millionenwarte | Stellenwert, Nachbarzahl, runden / Zahlen aus Bedingungen rekonstruieren |
| 2 | Mathe: Operationen | Konfettiwerk / Muffinbank | vier Grundrechenarten / mehrschrittige Sachaufgabe und Umkehraufgabe |
| 3 | Mathe: Größen | Zollstockbrücke / Suppenmarkt | Geld, Zeit, Längen, Masse / Einheiten umrechnen und passend rechnen |
| 4 | Mathe: Raum/Form | Schloss der schiefen Spiegel / Dreiecksruine | Symmetrie, Umfang, Körper / Netze, kombinierte Flächen mit Kästchen |
| 5 | Mathe: Daten | Drachenzählerei / Wetterstern | Tabellen lesen, Balken / Aussagen prüfen, Daten vergleichen |
| 6 | Deutsch: Grammatik | Verbenwald / Wortartenwacht | Nomen, Verb, Adjektiv, Zeitform / Satzglieder und grammatische Transformation |
| 7 | Deutsch: Rechtschreibung | Buchstabenbäckerei / Wörterklinik | Rechtschreibstrategie, passende Form / Ableiten, Verlängern und Strategie begründen |
| 8 | Deutsch: Lesen | Brieftaubenpost / Bibliothek der Lügenhüte | kurzer Text, Einzelinformation / Schlussfolgerung mit Textbeleg |
| 9 | Sach: Natur | Pilzpalast / Teich des beleidigten Froschs | Tiere, Pflanzen, Lebensräume / Nahrungsketten, Anpassung, Zusammenhänge |
| 10 | Sach: Wasser/Erde | Wolkenfabrik / Sternwarte | Wasserkreislauf, Tag/Nacht / Ursache-Wirkungs-Folge und Modell interpretieren |
| 11 | Sach: Raum | Kartenkrakenhafen / Kompasswarte | Himmelsrichtungen, Kartenlegende / Route, Maßstab in einfacher Form, Hamburg/Deutschland/Europa |
| 12 | Sach: Geschichte/Gesellschaft | Zeitmaschinenhof / Rat der Ziegen | Zeitleiste, Regeln, Quellen / Quelle von Fiktion unterscheiden, Entscheidungen begründen |
| 13 | Sach: Technik | Schraubengnomwerk / Glühbirnenlabor | einfache Stromkreise (virtuell), Hebel, Material / Experimentvariablen und technische Zusammenhänge |
| 14 | Englisch | Owl Inn / Fox Market | kurze Alltagssprache, Bilder, Wortschatz / kurze Nachricht verstehen und passenden Satz zusammensetzen |
| 15 | Englisch | Duck Station / Cloud School | Zeit, Ort, Richtungen in einfachen Wendungen / mehrteilige kurze Weganweisung, Leseverstehen |
| 16 | Geschick/Orientierung | Luftpost der Gans / Paketbote auf Rädern | ruhiger Parcours, richtige Koordinaten und Ziele / neue Route, wenige Hindernisse; großzügige Zeit, alternativ gleichwertige Routenplanung ohne Zeitdruck |

Lernprofile: Einstieg (bekannte Klasse-3/4-Inhalte), Klasse 4 regulär, Knobelstufe (mehr Schritte, nicht automatisch höherer Schulstoff). Weitere Fächer wie Musik/Kunst als spätere Karteninhalte; Mathematik, Deutsch, Sachunterricht und Englisch sind V1-Kern. Karten- und Parcoursaufgaben verwenden Richtungspfeile und Symbole, nicht nur Farbe.

## 6. Aufgabenengine und Wissenswerkstatt

Ein Enginepfad mit wiederverwendbaren Interaktionen: Zahl/Freitext mit eng definierter Antwortmenge; Single-/Multiple-Select; Zuordnen; Sortieren; Lückentext/Satzbau; Bild-/Diagrammaufgabe; Schrittfolge und räumliches Rätsel. Aufgabenform, Schwierigkeit und Fach sind getrennte Datenfelder.

**Generierung A — mathematisch und strukturell:** validierte parametrische Familien für Rechnen, Stellenwerte, Teilbarkeit, Größen, Geometrie, Tabellen, Wegnetze und Sequenzen. Wähle Parameter im Lernprofil, berechne eindeutige Lösung und Erklärung, dann erst plausible eindeutige Ablenker. Division in der Standardvariante ganzzahlig; bei Rest ausdrücklich kennzeichnen. Keine Bruchrechenpflicht außerhalb Lehrplan-/Unterrichtsbezug. Beispiel: 6 Gnome brauchen je 7 Schrauben, 8 liegen bereit. Gesucht 34 weitere Schrauben. Wächtervariante: andere Zahlen, zwei Schritte und Auswahl des richtigen Rechenwegs. Seed und Aufgaben-ID verhindern Wiederholung derselben Instanz im laufenden Spiel. Validierung: Wertebereiche, ganzzahlige Lösungen, keine doppelten Auswahloptionen, keine widersprüchlichen Texte, alle angebotenen Aufgaben lösbar.
**Generierung B — fachlich kuratiert:** Sachtexte, Fakten, Wortlisten, Formen, Quellen, Bilddaten und englische Mini-Dialoge werden mit korrekten Lösungen, akzeptierten Varianten, Erklärungen und Quellen erfasst. Variationen nur innerhalb geprüfter Zuordnungen. Keine zufälligen naturwissenschaftlichen oder historischen Behauptungen. Mindestens 12 geprüfte Aufgaben je nicht-prozeduraler Familie (Ziel 120+ kuratierte Einträge, je nach Familienanteil). Mindestens 20 prozedurale Vorlagen als Ziel. Vor Veröffentlichung fachliche Stichprobe und automatisierte Strukturprüfung; Inhalte für Schule mit Lehrkraft abstimmen.
**Generierung C — Lernen durch Erstellen:** In der Burg kann ein Kind eine eigene Rechenaufgabe mit Parametern bauen, eine Behauptung aus einem Sachtext auswählen und die Belegstelle zuordnen oder eine passende Wortkarte erstellen. Rechnerische bzw. strukturierte Ergebnisse lassen sich automatisch prüfen. Freie Erklärungen und neu behauptete Fakten erhalten keine automatische Wahrheitsbewertung; sie bleiben lokal in einer ausdrücklich ungeprüften Lernnotiz, die gemeinsam besprochen werden kann. Keine Übertragung an öffentliche Dienste, keine Nutzernamen im Repo. Keine Pflicht für Fortschritt. Nicht als generative KI verkaufen.

Jede Aufgabe liefert kurze Erklärung: warum korrekt, warum naheliegender Fehler falsch. Falsche Konzepte werden später mit neuen Beispielen wieder aufgegriffen. Ein Lernbuch zeigt je Kompetenz bearbeitete Aufgaben, richtige Lösungen, erneut üben und freiwillige Notizen; Besitz und Lernerfolg sind getrennte Größen.

## 7. Wächter, KI und Wirtschaft

Wächter sind keine Armeen, sondern skurrile Fachspezialisten: Doppeldackel, Grammatik-Gnom, Professorin Schaumkrone, Vermessungs-Eule. Jede eroberte Stätte erhält ohne weitere Kosten genau einen Wächter. Ein Wechsel des Besitzers ersetzt ihn. Standardrang 1 = schwerere Aufgabe; Rang 2 = eine zusätzliche Transferaufgabe. In Spielerphase vor dem nächsten Besuch höchstens ein Upgrade gegen 2 Tintenmünzen, auch KI nach denselben Kosten. Keine zusätzliche Spielrunde oder Pflicht zum täglichen Management. Einnahmen nach Runde: 1 Münze pro kontrollierter Stätte, gedeckelt auf 4 pro Seite; Startguthaben 2, Vorrat maximal 8. Begrenzung verhindert exponentielle Verstärkung. Nicht für echte Hilfe bezahlen: Standardhinweise bleiben kostenlos.

KI wählt aus tatsächlich erreichbaren Zielen anhand von neutraler Eroberungschance, Fachvielfalt/Siegel, strategischem Zugang zur Burg, Gegnernähe, Wächter und Distanz. Auswahl in stabiler Reihenfolge, Zufall nur bei vergleichbaren Alternativen (Seed). Neutrale Einnahme sicher. Gegen einen Standardwächter initiale Erfolgswahrscheinlichkeit 0,65 (leicht 0,45, anspruchsvoll 0,75), gegen aufgewerteten Wächter jeweils minus 0,20; Begrenzung 0,20–0,85. Das sind Testwerte, keine behauptete echte Schülerleistung. Gegnerbefähigung je Fach ist ein expliziter Parameter. Optional Anzeige „Brokkolbert versucht das Brückenrätsel; der Wächter hat ihn aufgehalten“. Keine simulierte KI-Antwort als wahre fachliche Aussage ausgeben. Keine nachträgliche Anpassung des Wurfs an Spielerausgang, kein Zugriff auf private Antworten, keine heimliche Vergabe weiterer Stätten. Gegner kann eigene Fachwerte und Artefakte sichtbar entwickeln, dieselben Maximalboni und Kosten. Schwierigkeit beeinflusst nur offen dokumentierte KI-Regeln, nicht die Lernanforderungen heimlich.

## 8. Held, Belohnungen, Kampagne

Held erstellen: frei gewählter lokaler Fantasyname, Gestalt (Eule, Waschbär, Gans), Farbe, eine von drei Klassen (Zahlenritter, Wortmagierin, Entdecker). Klasse gibt eine zusätzliche fachlich passende Hilfsoption, niemals automatisch richtige Antwort. Beide Helden haben denselben Ausrüstungstyp und dieselben Slots: Kopf, Hand, Füße. Beispiele: Kompass der verirrten Eule (markiert Weg), Brille der Großbuchstaben (hilft Wortarten erkennen), Zählstab der Zahldrachen (stellt Rechenweg dar), Stiefel der kichernden Gans (kürzere Animation/mehr Zeit im Parcours), Mantel der Merkzettel (zusätzlicher Hinweis), Laterne der Wissensspuren (zeigt passende Lernbuchstelle). Keine automatische Lösung. Artefakt bei erster persönlicher Eroberung definierter Stätte; beim erneuten Gewinn kein Duplikat. XP für erstmals pro Stätte/Fach gezeigtes Können, auch Teilerfolg, begrenzter Betrag pro Stätte; in V1 maximal 30 XP pro Stätte, 100 XP je Stufe, jede Stufe ein Skillpunkt. Hilfe senkt XP nicht. Praktische Skills: zusätzliche Visualisierung, Wegvorschau, Parcours-Unterstützung; keine Lesegeschwindigkeit. Wiederholungen im Lernbuch ohne strategischen Vorteil und ohne Farming.

Sieg: Gegnerburg als erreichbare Stätte angreifen ab Runde 9, mindestens sechs kontrollierte Stätten, darunter mindestens eine aus drei der vier Kernfächer. Belagerung = fünf Wissensaufgaben aus mehreren Fächern, vier richtig (gleiche Reparaturregel). KI erfüllt dieselben Zugangskriterien und hat eine dokumentierte Belagerungschance; bei Misserfolg bleiben beide Burgen erhalten. Kein Gewaltbild; Sieger darf Krone tragen, Verlierer erhält freundliche Wiederholungsmöglichkeit. Nach 24 Runden, falls keine Burg erobert: mehr kontrollierte neutrale Stätten gewinnt; Gleichstand ist ein Unentschieden. Die kurze Schulmission endet nach fünf vollständig abgewickelten Runden mit demselben Besitzvergleich, ohne Belagerungspflicht. Kein Strafverlust von verdientem Lernfortschritt.

Karte 2+ zunächst nur Schnittstelle: Versionsfeld, XP, Klasse, Skillpunkte, Inventar, ausgerüstete Slots und ggf. Lernbuchzusammenfassung. Stättenbesitz, Tagesstand und lokale Münzen beginnen auf neuer Karte neu. Zwischen Sitzungen: lokal erzeugter kurzer, versionierter Profilcode für Klassen-/XP-/Skill-/Inventarwerte, mit Bereichsprüfung, keine Netzverbindung. V1 muss ihn testbar exportieren und importieren; kein Anspruch auf manipulationssichere Speicherung, keine automatische Übertragung privater Notizen. Kartenbesitz-Code für unterbrochene Partie optional später. Keine zweite Karte bauen.

## 9. Native Scratch-Architektur

Ein Datenmodell für Karte und Orte: IDs, Koordinaten, Wegkanten, Fach/Familie, Stättentyp, Besitzer (neutral/blau/rot), Wächterrang, bisherige Belohnung je Seite. Eine zentrale Rundensteuerung mit Phasen PLAYER_MAP -> BRIEFING -> CHALLENGE -> FEEDBACK -> RESOLVE -> ENEMY_ROUTE -> ENEMY_RESOLVE -> ROUND_END. Weitere modale Menüs ohne Veränderung des Rundenstands. Eine Eigentümerliste als Autorität; Fahnen und Wächter sind abgeleitete Darstellung. Ereignisse nur als Benachrichtigung, kein konkurrierender Writer. Herausforderungsengine liefert Resultat an Rundensteuerung; Eingabesperre während Animation und Auflösung, einmalige Runden-ID gegen Doppelabschluss. Kamera und Figuren erhalten Weltkoordinaten, rechnen in Bildschirmkoordinaten um. Kein Webservice, keine TurboWarp-Erweiterung, keine Cloud-Variablen, kein allgemeines Plugin-System.

Repository-Vorschlag nach Konzeptabnahme: README (Design), data/map01.json, data/questions/*.json, src/build_sb3.py, src/ (kleine fachliche Module nur bei Bedarf), tests/ (Generator-, Karten-, VM- und Browser-/GUI-Tests), dist/hirnreiche.sb3 als Release-Artefakt, assets/ (eigene Grafiken/Töne). Native Scratch-Blöcke mit benannten eigenen Blöcken und Kommentaren, kein unlesbarer Einzelblockbaum. Build reproduzierbar aus genau einer Quelldatenbasis; Standardbibliothek zuerst, Scratch-VM nur als Testabhängigkeit. Native Editor bleibt für Tom und andere Kinder bearbeitbar; Anleitung erklärt, welche Blockgruppen und Listen sich ändern lassen. Änderungen im Editor nicht automatisch in Generator zurückversprechen; exportierte Schulvariante gesondert erhalten.

## 10. Umsetzung und Abnahme

**M0 (dieser Stand):** Spielregeln, Karte als Spezifikation, Fachmatrix, Forschungsbezug, Repository. Noch kein spielbares SB3.
**M1: Kernmechanik** — zwei Burgen, repräsentativer Ausschnitt der Karte, Wegfindung, sichtbarer Antiheld, 4–6 Stätten, Fahnen/Guardian, Runde, ein Quiz und ein schwerer Variantenpfad. Sofort in offiziellem Scratch testen. Kein weiterer Ausbau, solange Zug-/Eigentümerlogik nicht stimmt.
**M2: Lernengine** — alle Aufgabentypen, Quellenfelder, Generatoren, Erklärungen, Lernbuch und Wissenswerkstatt, Start-/Weiter-Gates.
**M3: Gesamte erste Karte** — 32 Stätten, Grafik, kleine Figuren, Minikarte, funktionale Hindernisse, Inventar, Heldenentwicklung, Belagerung, Profilcode.
**M4: Balancing und Schule** — seeded Simulationsläufe, menschlicher Probespieltest, finale offizielle Scratch-Importprüfung, kurze Schulmission und Präsentationsanleitung. Leistungskriterien aus dem ursprünglichen Schulauftrag berücksichtigen: Programmkomplexität, Lernziel, Kreativität und nachvollziehbare Durchführung; tatsächliche Schulpraxis bleibt abzunehmen.

Abnahmekriterien:
- Beliebig lange Briefing offen: kein Timer, kein Gegnerzug, kein Besitzwechsel.
- Erster und wiederholter Erfolg, Misserfolg, Abbruch, Doppelklick, Gegnerangriff auf Spielerwächter und umgekehrt: exakt erwartete Transaktion und genau ein Gegenzug (außer terminalem Sieg).
- Gegner nutzt legalen Weg; Stätte verändert erst nach Ankunft/Ergebnis ihre Fahne. Fremder Wächter verwendet fachlich denselben Typ mit nachweisbar erhöhten Anforderungen.
- Spiegelähnlicher Kartenstart; beide Burgen und alle Stätten erreichbar; kein Durchlaufen von Wasser/Gebirge; kein Deadlock durch blockierten Grenzknoten.
- Generierte Aufgaben durch mindestens 1000 Seeds je prozeduraler Familie prüfen. Richtige Antwort eindeutig, Erklärung stimmt, Distraktoren unterschiedlich, Fehlerpfad vollständig.
- Bestehende Beute bleibt nach Verlust einer Stätte; Wiedereroberung gibt keine doppelten Artefakte/XP. Profil-Roundtrip und ungültige Codes testen.
- 1000+ Strategieläufe mit festen Seeds, z.B. zufälliges, fachorientiertes und defensives Spiel; Gewinnraten, unauflösbare Zustände, durchschnittliche Dauer, KI-Verhalten und Besitzverteilung messen. Keine Zielgewinnrate als bereits erwiesen darstellen; Einstiegsprofil so justieren, dass Lernen möglich bleibt und KI nicht trivial ist.
- Native Scratch-VM-Import, vollständige sichtbare Bedienung im offiziellen Scratch-Editor, 4. Klasse Praxistest: Text lesbar, keine Überforderung durch Tempo, Schüler verstehen Regeln und können erklären, was sie gelernt haben.
- Keine erweiterungsabhängigen Blöcke; keine externen Accounts; keine persönlichen Daten in öffentlichen Dateien.
- Umfangsgate: eine vollständig spielbare Karte statt mehrere halbfertige Systeme. Kein Mehrspieler, Online-Dienst, umfangreicher Städtebau oder KI-API in V1.

## Status und Entscheidungen

Arbeitstitel, Kartengröße, Rundenzahl, Stätten und Balancewerte sind Designvorschläge, keine Messwerte. Die Planung ist veröffentlicht, Programm und Assets noch nicht implementiert. Keine Lizenz für spätere Code-/Grafikweitergabe festgelegt; Öffentlichkeit des Repositories bedeutet nicht automatisch Open-Source-Lizenz. Vor Release eine ausdrückliche Lizenzentscheidung treffen.
