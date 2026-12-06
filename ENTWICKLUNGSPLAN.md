# Geistreiche 2.0 – Masterplan (6. Dezember 2026)

**Verbindliche Neuausrichtung** nach Nutzerentscheidung. Ersetzt den Paketgans-zentrierten Plan; historische Versionen sind Legacy. Repository bleibt alexdermohr/geistreiche. Eine Integrationsbahn; keine konkurrierenden Writer.

## 1. Vision
Rundenbasiertes Fantasy-Lernstrategiespiel nach dem Vorbild der Abenteuerkarte von Heroes of Might and Magic III. Die Karte und Eroberung sind das Spiel; Wissen ersetzt militärischen Kampf. Sprache, Mathematik, Sachwissen und echte Scratch-Programmierung eröffnen Handlungsmöglichkeiten. Für Grundschulkinder, zunächst Klasse 4. Freundlicher absurder Humor, eigene Figuren, Grafiken und Musik. Kein Schulquiz mit äußerlichen Belohnungen, keine isolierte Minispielsammlung.

## 2. Karte und Welt
Zwei Burgen Morgenfeder und Krawallkamm, sichtbare Helden, geografisch mittige neutrale Buchstabenblume/Buchstabiene. Zusammenhängende Fantasylandschaft, Wege, Flüsse, Brücken, Berge, Wälder, Dörfer und individuelle Lernstätten. Erreichbarkeit aus tatsächlichem Wegenetz; Besitz über sichtbare Flaggen und nicht nur Farbe. Die Blume ist jederzeit auch über die UI erreichbar, nicht eroberbar oder blockierbar. Alternative Wege und Engstellen ermöglichen echte Entscheidungen. Zunächst kleine vollständige Karte, später etwa 20–32 Stätten sofern sinnvoll; historische 64×48 Kacheln nur Referenz. Eigenständige hochwertige Grafik, keine Übernahme fremder Assets.
## 3. Einstieg
Kurze visuelle Einführung und unmittelbare Spielmoduswahl. Maus und Touch, große Symbole, kein Hover-/Tastaturzwang.
## 4. Modi
Einzelspieler gegen Baron Brokkolbert und lokaler Hotseat sind verbindlich, dieselbe Engine und dieselbe Karte. Schulmission als vorbereitete Ausgangslage mit vier Begegnungen. Freies Üben ohne Wettbewerbsdruck. Kooperation später optional; kein Online-Multiplayer als Voraussetzung.
## 5. Runden und Eroberung
Ziel wählen → sichtbar entlang legalen Weges reisen → Lernstätte betreten → passende Aufgabe(n) lösen → Besitzwechsel bei Erfolg → Gegenzug. Ausgangsregel eine Expedition pro Zug; eigene Stätten Transit, erste neutrale/feindliche Stätte mögliche Begegnung. Abbruch vor Herausforderung ohne Vorteil oder Zugverbrauch; nach Fehler informative Rückmeldung, keine Zeitstrafe, faire Korrektur. Keine reinen Warte-/Bewegungszüge. Sichtbare Gegnerzüge und persönliche Zustände. Historische Schwellen 2/3 bzw. 3/4 nur Vergleich. Teste Schutzregeln, alternative Wege, Burgangriff und Rundenlimit; vermeide endlose Rückeroberung, dominante Strategien und Benachteiligung fachlich Schwächerer. Keine Armeen/Rohstoffwirtschaft/Städtebau ohne nachgewiesenen Nutzen.
## 6. Buchstabiene
Geografisches und interaktives Zentrum. Wortbildung aus Blüte, mittlerer Buchstabe Pflicht, Wiederholungen erlaubt, direkte Touchwahl. Kuratierter deutscher Wortschatz, neue gültige Wörter belohnt, kein doppelter Fund. Honig maximal 3 pro Spieler, nur optionale fachliche Hilfen, keine Wort-XP. Grundinfos und Fehlerfeedback gratis. Blume während Lernhandlungen erreichbar; keine Veränderung des Zugzustands beim Öffnen.
## 7. Lernstätten
Muffinbank (Mathematik: Mengen, Gruppieren, Rechnen, Rest, Brüche), Bibliothek (Deutsch), Sternenturm (Sachunterricht), Geistschmiede (Informatik), verwunschener Garten (Natur), Paketgansenpost (Orientierung, Lieferungen, Algorithmen) als individuelle Orte auf der Hauptkarte. Klassische Fragen erlaubt, aber möglichst Handlungen mit realer Bedeutung. Fachlich korrekte Aufgaben, mehrere Niveaus von Vorläufer bis Klasse 4/Knobler, informative Rückmeldung, variierte Abrufübungen und Transfer. Paketgans ist eine Stätte, nicht die Spielengine oder Startdominante.
## 8. Brokkolbert
Nativer Regelgegner mit legalen Wegen, strategischer Zielwahl, sichtbaren Zügen, variierbarer Stärke. Eigene Rechenverfahren/Antwortversuche, kein verdeckter Lösungszugriff. Keine externe KI ohne Mehrwert. Humorvolle Figur, keine Gewalt.
## 9. Schutzgeister und Helden
Schutzgeister bleiben, Wirkung neu prüfen (z.B. eigene Aufgabe, räumliche Verteidigung, wirksames Scratch-Programm). Nicht nur mehr/schwierigere Aufgaben; faire Chancen. Charakterwahl und Gestalt; XP, Ausrüstung, Skillpunkte erst bei nachgewiesenem Spielnutzen; Kern ohne diese Systeme vollständig.
## 10. Programmierung
Native Scratch-Skripte, echte Ereignisse, Schleifen, Bedingungen, Variablen. Kinder gestalten Figuren/Schutzgeister, entwickeln Aufgaben und tatsächlich wirksame Programme (Gansroute, Reaktion, Bewegung etc.). Keine künstliche Blocksprache, Interpreter, zweite Programmieroberfläche oder Laufzeit-Fremdcodeimporte. Echte Scratch-Projektkopien nutzbar.
## 11. UI
480×360 native Scratch-Bühne als reale Randbedingung. Karte dominant, klarer Zug-/Besitzstatus, große Touchziele, lesearme Navigation. Blume im Zentrum und bei Aufgaben erreichbar. Zoom/Kamera/Minikarte nur wenn hilfreich. Neue Kartenästhetik, keine Emoji-Platzhalter als endgültige Grafiken.
## 12. Technik
Ein reproduzierbarer Python-Generator, eine native Scratch-Engine, ein maßgebliches Weltmodell, eine gemeinsame Zug-/Besitzlogik. Karten, Aufgaben und Grafiken datengetrieben getrennt von Regie. Bestehende Block-/SVG-Hilfen und Tests gezielt wiederverwenden, nicht alte Paketgans-Architektur fortschreiben. Keine zusätzlichen Laufzeitabhängigkeiten. SB3 offline in Scratch 3/TurboWarp editierbar, deterministisch erzeugt.
## 13. Legacy
Vor Überschreiben sämtliche veröffentlichte Referenzen und relevanten lokalen/unpublizierten Bestand sichern, inklusive SB3, Quellcode, Tests, Grafik, Audio, Dokumentation. Alte Branches/PRs nicht blind löschen; keine Zwangsänderung alter Checkouts. Dedizierte Legacy-Referenz des bisherigen main, lokale Dirty-Snapshots und Wiederherstellung verifizieren. Alte Installation als Rückfall erhalten. Neue Quellen in demselben Repo ohne komplette Legacy-Kopie im aktiven Baum.
## 14. Organisation
Eine gemeinsame Integrationsbahn (Spielkern, Regie, Hauptgenerator, SB3, produktive Installation). Abgrenzbare Arbeitspakete Wortbildung/Blume, Fachstätten/Programmierung, Strategie/Gegner/Hotseat/Balance; keine konkurrierenden Writer gemeinsamer Dateien. Alte Entwicklungsstränge nach Sicherung umstellen, überholte PRs beenden. Native Mechanismen bevorzugen, keine neuen Meta-Systeme.
## 15. Umsetzungsphasen und Abnahme
0. Legacy verifizieren, Masterplan versionieren.
1. Kleiner vollständiger neuer Karten-Spielkern: zwei Burgen, mittige Blume, mehrere Stätten, echte legale Wege, sichtbare Figuren, Besitzwechsel, abwechselnde Züge, vollständige Hotseat-Partie inkl. Spielende. Neue UI statt alter Paketgans-Startlogik.
2. Kurze visuelle Einführung, direkte Moduswahl und gemeinsame Aufgabenrotation.
3. Mindestens vier verschiedene Lernbegegnungen, echte Lernhandlungen, fachliche Validierung und Feedback.
4. Brokkolbert, faire Regeln, vollständige Solo-/Hotseat-Partien, keine Stalemates; Simulation und tatsächliche VM.
5. Zusammenhängende größere Karte und eigene Fantasygrafik, Geschichten, Musik.
6. Native editierbare Figuren und tatsächlich wirksame Scratch-Skripte.
7. Reproduzierbare SB3, Tests, reale grafische Touchprüfung, normale PR/CI/Integration, produktive Installation mit Rückfallversion, menschliche Unterrichtserprobung gesondert.
Phasen beschreiben Ergebnisse, keine künstlichen Wartebedingungen. Kleine Ende-zu-Ende-Version vor Erweiterung.
## 16. Qualität
Native Scratch-VM muss vollständige Spielzüge ausführen, beide Modi, Besitz, Wege, persönliche Zustände, Abbruch/Fehler, Ende, Blume/Honig; echte Browser-/Touch-Prüfung gesondert. Verständlichkeit, fachliche Korrektheit, unterschiedliche Niveaus, Balance, Performance, Editor-Veränderbarkeit, reproduzierbarer Build. Keine Behauptung von Lernerfolg oder Kindererprobung allein aus Tests.
## 17. Leistungsnachweis
Ursprünglicher Auftrag: Grundschule, mindestens vier Runden/Level, kurze Einführung, konkretes Lernziel, gemeinsame Erprobung, nachvollziehbare Durchführung, maximal 10 Minuten Präsentation (nicht Kampagnenlimit). Gewichtung Komplexität 50%, Klarheit Lernziel 10%, Kreativität/Material 20%, Struktur/Durchführung 20%. Schulmission als normale Karte mit vorbereiteter Lage, keine zweite Engine.
## 18. Prioritäten und Grenzen
Unverzichtbar: Karte, rundenbasierte Eroberung, zentrale Blume, Brokkolbert, Hotseat, abwechslungsreiche Lernstätten, native Scratch-Programmierung, faire Regeln. Später: zusätzliche Welten, Online-Multiplayer, komplexe Helden/Wirtschaft nur bei Mehrwert. Kartengröße, Honiglimit, Verteidigung, Siegschwellen vorläufig; anhand tatsächlicher Partien prüfen.
## 19. Gesamtauftrag
Neuentwicklung produktiv abschließen. Nicht von einzelnen Lernaufgaben aus eine Welt bauen, sondern eine attraktive strategische Welt, in der Wissen wirksam ist. Entscheidungen autonom anhand Nettonutzen und Evidenz treffen, Altbestand nicht ungesichert verändern. 

## Verbindliche Hauptspielentscheidung vom 6. Dezember 2026
Die neue Kartenstrategie ersetzt das bisherige Hauptspiel sofort nach bestandenen technischen Prüfungen. Kein paralleles Preview-Produkt. Ein kanonischer Generator build.py, ein Artefakt Geistreiche.sb3, eine aktive CI und ein Startmenüeintrag. Die Weiterentwicklung erfolgt an dieser Hauptversion. Historische Quellstände und installierte Artefakte bleiben auf den verifizierten Legacy-Zweigen; alte Engines und alte Tests werden nicht im aktiven Baum weitergeführt.

## Verbindliche Karten- und Schutzgeistkorrektur
Die Karte umfasst nun als Ziel mindestens 28 einnehmbare Stätten, echte Alternativrouten und zwei Flussübergänge. Die zentrale Buchstabenblume zeigt auf der Karte stets die gemeinsamen Buchstaben. Wortbildung und Honig erfolgen unmittelbar auf der Karte, ohne den Zug zu verbrauchen; eine Detailansicht während einer Aufgabe bleibt möglich.
Die Geistschmiede ist keine eroberbare Lernstätte, sondern eine freiwillige, immer zugängliche Scratch-Programmierwerkstatt innerhalb derselben Spielwelt. Sie vermittelt Ereignis, Reihenfolge, Bewegung, Variable, Wiederholung, Zufall, Operator und Bedingung über editierbare native Programme. Kinder entwickeln eigene Schutzgeistaufgaben und testen richtige und falsche Antworten. Ein erfolgreich getesteter Geist wird an einer bereits eigenen Stätte stationiert. Gegner müssen beim Angriff zunächst die gewöhnliche Aufgabe und zusätzlich die Schutzgeistaufgabe lösen; Besitzwechsel erst nach beiden Erfolgen. Ein Schutzgeist pro eigener Lernstätte (keine Burgen), ohne Reichsmaximum, Verbrauch oder Stationierungslimit pro Zug. Jeder Geist muss erzeugt und geprüft werden. Misslungene Angriffe lassen Besitz und Geist unverändert. Keine unlösbaren Verteidigungsaufgaben und keine künstliche Blocksprache. Anfängerpfad, Gegnerlogik und Hotseat müssen dieselbe Regie nutzen. Rechengeist als Einstieg, Logikgeist mit echter UND-Bedingung und Schleife, freie Textfrage nur im Hotseat. Tanz-/Truggeist bei nachgewiesenem zusätzlichem Lern- und Spielnutzen; Pfadgeist wegen Überschneidung mit der Gansenpost zurückgestellt.

## Vereinfachter Geistschmiede-Einstieg
Der Einstieg erfolgt nach dem Prinzip Beobachten – Ausprobieren – Verändern. Ein Kind tippt den Geist an und beobachtet ein natives Ereignisprogramm (Begrüßung und Hüpfen). Es kann unmittelbar ein sehr kleines Additionsrätsel aus der nativen Vorlage erzeugen. Das Programm führt einen negativen Test vor; das Kind löst selbst die Aufgabe und kann den Geist stationieren. Keine Pflicht, vor der ersten Nutzung den Editor zu öffnen oder Programmierbegriffe zu kennen. Der optionale echte Editorpfad beginnt mit genau einer Textänderung im vorhandenen Sage-Block. Erst danach folgt eine Zahlenänderung im Rechenprogramm, nicht die Konstruktion eines ganzen Programms. Die vollständige native Antwortprüfung mit beiden Testfällen bleibt im fortgeschrittenen Pfad erhalten. Das Verwenden der Vorlage allein gilt nicht als selbständiges Programmieren.

## Geistschmiede: native Scratch-Präsentation
Das Hauptspiel und sämtliche Lernfiguren bleiben native Scratch 3; keine TurboWarp-Erweiterung. Erste Figuren: HALLO Blau/Rot, BEWEGUNG, TANZ, RÄTSEL Blau/Rot, FRAGE Blau/Rot. Beobachten, Vorhersagen, eine Änderung vornehmen, testen. Bewegungs- und Schleifenübungen sind freiwillig; der einfache Schutzgeist bleibt direkt erreichbar. Rechengeist ist in allen Modi einsetzbar. Ein eigener Textfragegeist mit editierbaren Frage-/Antwortblöcken und nativer Scratch-Eingabe ist nur im Hotseat einsetzbar; fachlich faire, eindeutige Antworten müssen die Kinder/Lehrkraft vereinbaren. Keine simulierte KI-Antwort auf beliebige Fragen. Die stationierte Frage bleibt unverändert, auch wenn die Vorlage später umprogrammiert wird. Alle Geister nutzen die gemeinsame Eroberungsregie.

## Gemeinsamer nummerierter Geistschmiede-Codebereich
Je Spieler eine Lernfigur mit sechs nummerierten nativen Skripten im linken Codebereich. Technische Ereignisregie steht rechts. Die Bühne verwendet dieselben Nummern. Beide Vorlagen bleiben getrennt editierbar; kein programmgesteuerter Editorwechsel.

## Entgeisterung und Begeisterung – Nutzerentscheidung 6. Dezember 2026

Normalzustand: Stätte. Nach erfolgreicher Einnahme durch Brokkolbert: entgeisterte Stätte. Erfolgreiche Wiedereinnahme begeistert sie; danach wieder Stätte. Keine weitere dauerhafte Zustandsklasse. Im Einzelspiel und in der Schulmission ist die Entgeisterung aus dem roten Besitz der Lernstätte abgeleitet. Burgen, Hotseat und fehlgeschlagene Angriffe sind ausgenommen. Ein besiegter Schutzgeist bleibt mit seinen Daten am Ort und wird Ungeist; seine Reparatur bringt ihn als ursprünglichen Schutzgeist zurück. Brokkolbert erschafft keine Geister. Pilotstätten: Muffinbank (ungerechte Verteilung), Gansenpost (verdrehte native Route), Runenwerk (Zuordnung); zunächst bestehende Aufgaben an den übrigen Orten. Weitere individuelle Untaten mit der Rätselwerkstatt entwickeln, keine unabhängige Spielregie. Native Reparaturauswahl prüft echte vorbereitete Operatorvarianten und Testfälle; beliebiger Scratch-Code wird zur Laufzeit nicht umgeschrieben. Lokale Kostüme erhalten Orientierung; globale Verdunklung nur bei belegtem UX-Nutzen.
