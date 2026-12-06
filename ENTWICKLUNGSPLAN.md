# Geistreiche – konsolidierter Entwicklungsplan, 6. Dezember 2026

## Ziel und Architektur

Geistreiche ist eine programmierbare Fantasy-Lernspielwelt für die vierte Klasse. Wissen eröffnet Möglichkeiten, Strategie nutzt sie, Programmierung erschafft sie. Fachliches Denken soll in verständlichen Spielhandlungen liegen, nicht bloß in Quizschleifen. Der schulische Leistungsnachweis verlangt mindestens vier Fragerunden bzw. Levels; eine kurze Einführung und gemeinsame Erprobung gehören dazu.

Eine native Scratch-Laufzeit, ein gemeinsamer reproduzierbarer Python-Generator, eine reguläre GitHub-CI und eine zentrale Spielregie. Keine zweite Programmieroberfläche, kein allgemeiner Interpreter, keine Laufzeit-Skriptimporte, keine neue Speicherarchitektur ohne belegten Bedarf. Scratch-Projektkopien und klar definierte Bearbeitungsphasen bevorzugen. Bestehende nützliche Komponenten erhalten, überholte Mechanismen abschaffen.

## 0.9 – kleiner vollständiger Spielkern

- Erste Region: Die verlorene Paketgans. Sofortstart oder optional selbst gestalteter Held im echten Scratch-Editor.
- Zentrale, große Buchstabenblume auf 480 × 360 Pixeln, dauerhaft auch in Lernhandlungen bedienbar. Wortfunde persönlich, vorhandene Buchstabensätze und Prüfungen nutzen, separate Hain-Oberfläche ablösen. Kleine Regionen, erkennbare Wege und Besitz-/Geistdarstellung; keine Hover-Abhängigkeit, Überlagerungen oder unnötigen Menüs.
- Honig nur für fachliche Hilfen: neues gültiges Wort +1, keine Doppelvergütung und keine Wort-XP. Maximal drei Honige als reversible Hypothese. Bis zu drei gestufte Hilfen je Aufgabe, initial je ein Honig; erneuter Abruf derselben Hilfe kostenlos. Aufgabeninstanz, Besitz, Zug, Lernversuche und Zufall unverändert. Basisinformationen und informative Fehlerrückmeldungen kostenlos. Farmen und sprachbezogene Benachteiligung prüfen.
- Native Muffinbank, mindestens vier zusammenhängende Lernrunden; Verteilung, Gruppierung, Rest und Packungsgröße als echte Handlungen. Native Wegplanung und editierbare Paketgans-Skripte, nachvollziehbare Fehler und Korrekturen. Mindestens eine strategische Entscheidung mit materiell unterschiedlichen Folgen, sichtbar wiederbelebte Lernstätten, Rückkehr zum Spiel.
- Entgeisterung, Brokkolbert, Professorin Summse, Buchstabiene, Paketgänse, Muffinbanken und Schutzgeister als verständliche, humorvolle Welt; kurze Einführung.
- Künstliche Blockmagie einschließlich Interpreter, Freischaltungen, Duellen und Boni entfernen. Sinnvolle native Figuren, Wegfinder und Tests erhalten. Native Heldengestaltung und Programme unmittelbar wirksam machen.

## 1.0 – Unterrichtsreife

- Lernhandlungen und Hilfen mit fachlichem Entwicklungsstrang abstimmen; Einsteiger, Klasse 4 und Knobler von strategischer Schwierigkeit und Gegnerstärke trennen.
- Bewegungswege, Engstellen, Burgen, Rückeroberung, Schutzgeister, XP, Ausrüstung, Siegbedingungen und Wartezeiten auf tatsächlichen Spielnutzen prüfen. Wenige interagierende Regeln statt Verwaltungsaufwand; fachliche Schwäche nicht systematisch bestrafen.
- Hotseat erhalten; Kooperation zunächst durch wechselnde Rollen erproben.
- Schulmission mit verständlichem Lernziel: gleich große Mengen aufteilen, Route planen, native Scratch-Befehlsfolge verändern, ausführen, prüfen und korrigieren. Präsentationsdauer kurz halten; tatsächliche Kindererprobung und Lernbeobachtung gesondert dokumentieren.
- Reale Playwright-/Chromium-/TurboWarp-Prüfung in vorhandener Infrastruktur: Einstieg, Held, Blume, Honig, Hilfen, Korrekturen, Editoränderungen, Kartenbedienung, Strategie, Hotseat, Spielende, Fenstergrößen und Touch. Native VM, grafische Interaktion, Audio und menschliche Beobachtung nicht gleichsetzen.

## 1.1 – Gegner und Balance

Brokkolberts native Zielwahl, Wegsuche und Antwortverfahren verbessern; keine Lösungsschlüssel oder Bewertungsvariablen lesen. Deterministisch ausnutzbare Fehler entfernen. Simulationsdriver und Tests übernehmen, Ergebnisse nach Regeländerungen neu prüfen. Lokale KI nur bei belegtem Zusatznutzen. Eigene Programme sollen funktional helfen, nicht bloß Boni freischalten.

## 1.2 – Welterweiterung

Weitere Lernstätten erst nach überzeugender grafischer, funktionaler und pädagogischer Erprobung der kleinen Region. Die 32 Lernstätten der alten Welt sind keine Sollvorgabe.

## Integration und Abnahme

Thread 1 verantwortet gemeinsamen Generator, Regie, Hauptartefakt und Installation; Thread 2 fachliche Module und Tests in disjunkten Bereichen. Keine konkurrierenden Writer gemeinsamer Dateien. Quellen konsolidieren und SB3 neu erzeugen, niemals konkurrierende Binärdateien willkürlich auswählen.
PR #3 CI, #4 Simulation, #5 native Programme und #6 Fachverbesserungen sinnvoll integrieren; #7 Honigökonomie ablösen und verwertbare Tests erhalten. Unpublizierte GUI- und Lernarbeiten sichern. Ursachen unnötiger CI-/Review-Sperren regulär beheben, vorhandene Ursachenbearbeitung nutzen.
Reproduzierbare konsistente SB3 aus gemeinsamem Stand, vollständige Tests, grafische Abnahme, regulärer Merge, lokale Installation mit Verifikation und Rückfallversion. Überholte Branches erst nach Sicherung und Einordnung aufräumen.

## Integrationsstand

Paketgans-Prototyp: native Heldengestaltung, vier Muffinrunden, zentrale Buchstabenblume, drei fachliche Honighilfen, zwei Lieferwege mit tatsächlichem begrenztem Boxenvorrat, sichtbare Weltveränderungen und frei editierbare native Routenblöcke. Der lokale End-to-End-Test bestätigt auch Fehlerkorrektur, erneute Lieferungen nur aus frischem Vorrat und Rückkehr. Thread 2s fachliche Hilfen und Kreativmodule sind übernommen; der alte Parcours nutzt jetzt ebenfalls ein echtes Scratch-Programm. Erste reale Touch-Prüfungen im TurboWarp-Browser waren erfolgreich. Letzte Layoutkorrekturen werden auf dem gemeinsamen Stand erneut geprüft.

Die frühere große Karte und ihr Hain bleiben vorläufig als Vergleichsbestand, die frühere Installation als gesonderter Rückfallstand gesichert. Die neue Mission ist noch nicht mit Hotseat/Gegnermechanik vereinheitlicht. Die Lieferentscheidung verändert echte Bestände, ist jedoch noch keine abgenommene Mehrspielerbalance. Kleine Fenster, echte Editor-Bedienung, Audio und Kindererprobung werden von den nativen VM-Nachweisen getrennt. Keine weitere Welterweiterung vor dem überzeugenden kleinen Abschnitt.
