# Geistreiche – Entwicklungsplan (konsolidiert, 7. Dezember 2026)

Die [Spielbeschreibung](README.md) beschreibt den implementierten Spielkern; [SPIELSTAND.md](SPIELSTAND.md) dokumentiert Technik und Prüfevidenz. Dieser Plan beschreibt Ziele und noch offene Arbeit. Er ersetzt widersprüchliche historische Einzelentscheidungen; alte Fassungen sind im Git-Verlauf erhalten.

## 1. Kernkonzept und verbindliche Entscheidungen

Geistreiche ist eine native, programmierbare Fantasy-Lernstrategie für die Grundschule, zunächst Klasse 4. Wissen wirkt unmittelbar auf der Karte. Die zentrale Spielidee verbindet Einnehmen, Schutzgeister erschaffen, Antibalds Entgeisterung und Begeisterung durch fachliche Reparatur. Die Geistschmiede ist keine bloße Nebenquest: ihre Nutzung ist freiwillig, ihre Rolle für das Spielkonzept zentral.

Antibald entgeistert durch erfolgreiche Einnahme; aus einer entgeisterten Stätte wird nach erfolgreicher Begeisterung wieder eine Stätte. Keine dritte dauerhafte Zustandsklasse. Besiegte Schutzgeister werden Ungeister, behalten ihre Parameter und werden durch Reparatur zurückgewonnen. Antibald erschafft keine eigenen Geister. Pro eigener Lernstätte ein dauerhaft wirksamer geprüfter Schutzgeist, keine Reichs-/Zugbegrenzung und kein Verbrauch. Keine Burggeister. Misslungene Angriffe verändern Besitz und Geist nicht. Im menschlichen Hotseat bleibt die Regie symmetrisch; ein besiegter Geist verschwindet bei Besitzwechsel.

Zwei Burgen, 28 Stätten, echte Alternativrouten und zentrale neutrale Buchstabiene. Eine Kante je Zug auch auf eigenem Gebiet, Passen erlaubt; 16 Runden oder Burgsieg, Schulmission vier Runden ohne Burgangriff. Solo und Hotseat mit derselben Regie. Kein Online-Multiplayer als Voraussetzung, keine Armeen/Rohstoffwirtschaft/XP ohne belegten Zusatznutzen. Antibalds Züge und Resultate sichtbar, seine internen Aufgaben verborgen. Gegnerstärke einstellbar. Keine automatische Entgeisterungsausbreitung.

Die freiwillige Heldenwerkstatt nutzt dieselben nativen menschlichen Scratch-Figuren in Vorschau und Spiel. Eigene Kostüme, Begrüßungen und später sinnvolle expressive Ereignisreaktionen; keine Charakterwerte, Kampfboni, zusätzliche Ressourcen oder Freischaltungen. Das Spiel bleibt unabhängig von der persönlichen Gestaltung. Antibald bleibt getrennt. Native Kostüme und Programme werden in der persönlichen SB3-Datei gespeichert; keine zweite Editor-Engine.

## 2. Lernziele und fachliche Qualität

- Beobachten, Vorhersagen, Ausprobieren, Verändern, Testen und Debuggen mit echten Scratch-Ereignissen, Variablen, Schleifen, Operatoren und Bedingungen.
- Deutsch, Mathematik, Sachunterricht, Orientierung und Logik als Handlungsmöglichkeiten. Altersgerechte, fachlich eindeutige Aufgaben mit informativen Rückmeldungen; Hilfe ohne Zwang zur Lösung, zunehmend eigenständige Anwendung und Transfer.
- Humor entsteht durch Antibalds absurde Fehler und die Figuren, niemals durch Abwertung der Kinder.
- Buchstabiene: zwölf Blüten, persönliche Wortfunde, Pflichtmitte, maximal drei Honige nur für optionale Hilfen. Wortfamilien, Komposita, Wortbedeutungen und Schreibstrategien gezielt ergänzen.
- Wissenskompass: bestehende Beobachtungsdaten nutzen; Kompetenzzuordnung, differenzierte Hilfen und Transferpartner erst kuratieren, dann optional adaptive Auswahl. Keine Noten oder Diagnostik.
- Keine behauptete Lernwirkung allein aus automatisierten Tests. Reale Unterrichtserprobung und kurze Transferaufgabe.

## 3. Priorisierte Weiterentwicklung

1. **Ende-zu-Ende-Integration:** Geistschmiede, Schutzgeister, Entgeisterung, Begeisterung, Reparaturaufgaben und sichtbare Gegnerzüge vollständig in derselben SB3 integrieren; alte Begrenzungsregeln entfernen. Erst geprüfter Commit, dann CI, Merge, Installation und Funktionsnachweis. Keine parallelen Hauptversionen.
2. **Lernhandlungen vertiefen:** alle 28 Stätten mit ortsbezogenen Entgeisterungen; drei interaktive Pilotstätten und übrige Reparaturfragen als Grundlage. Weitere echte Manipulationen insbesondere Mengen/Einheiten, Wortbausteine, Muster, Geometrie, Ursache/Wirkung. Vorhandene Mechaniken parametrisieren statt je Stätte eine zweite Engine. Die normalen Aufgabenrotationen bleiben erhalten; Wiederbegeisterung soll später abwechslungsreiche Reparaturvarianten bieten, nicht ein starres Wiederholungsquiz.
3. **Geister vertiefen:** vorhandene Rechen-/Logik-/Tanzmuster-/Hotseat-Fragegeister und Ungeist-Reparaturen nutzen. Der Tanzmustergeist ist als Schleifen-/Mustervorhersage implementiert; Runengeist als eigenständige Wortbildungsmechanik evaluieren. Nur integrieren, wenn Verteidigung, eigenständige Programmierhandlung und Reparatur jeweils sinnvoll sind. Pfadgeist vorerst zurückgestellt (Gansenpost), Truggeist als separate Klasse entbehrlich (Ungeister). Beliebige Fragen nur Hotseat; keine vorgetäuschte KI und keine unlösbaren Verteidigungsaufgaben.
4. **Atmosphäre und Bedienung:** organische Landschaft, individuelle Stätten, humorvolle Figuren, lokale Entgeisterungskostüme, erkennbare Flaggen, große Touchziele. Mehr Atmosphäre bei nachgewiesenem Nutzen; keine globale Verdunklung, die Wege unlesbar macht. Kurzer Einstieg ohne Editorzwang, optional echte Editorarbeit. Ton/Leselernmodus nicht Bestandteil der aktuellen Fassung; mögliche spätere unabhängige Entscheidung.
5. **Balance und Unterricht:** vollständige Partien beobachten, insbesondere stark bewachte Engstellen und unterschiedlich starke Kinder. Gegnerstrategie und Aufgabenniveaus statt künstlicher Geistergrenzen verbessern. Freies Üben und Kooperation sind offene Optionen. Keine Anpassungen allein anhand behaupteter Balance.

Details zur Lernwerkstatt: [SCHLACHTPLAN_LERNWERKSTATT.md](SCHLACHTPLAN_LERNWERKSTATT.md). Geisterregeln: [SCHUTZGEISTER.md](SCHUTZGEISTER.md).

## 4. Architektur und Arbeitsorganisation

Eine gemeinsame Integrationsbahn für build.py, Spielregie, Geistreiche.sb3 und produktive Installation. Datengetriebene Karten-, Aufgaben- und Grafikmodule, native Scratch-Laufzeit ohne Erweiterungen. Keine künstliche Blocksprache, Interpreter, zweite Spielregie oder Laufzeit-Fremdcodeimporte. SB3 deterministisch, offline editierbar in Scratch 3. Alte Hauptversion und installierte Artefakte auf Legacy-Referenzen erhalten; keine ungesicherten Überschreibungen fremder Arbeitskopien. Unabhängige Inhaltsarbeit zulassen, gemeinsame Generatoränderungen zusammenführen.

## 5. Abnahme

Reproduzierbarer SB3-Build; vollständige native VM-Partien und gezielte Fälle für beide Modi, Schulmission, Wege, Besitz, Lernrotation, Buchstabiene/Honig, Geisterherstellung, erfolglose/erfolgreiche Angriffe, Ungeist und Wiederherstellung. Gezielte reale Browser-Touchprüfung, keine überlappenden Klickziele. Prüfung der fachlichen Aufgaben und der echten Editierbarkeit. GitHub-CI, Merge, bytegleiche produktive Installation mit Rückfallmöglichkeit. Keine neue Meta-Infrastruktur.

Schulischer Leistungsnachweis: Grundschule, mindestens vier Runden/Level, kurze Einführung, konkretes Lernziel, gemeinsame Erprobung und nachvollziehbare Durchführung, maximal zehn Minuten Präsentation (kein Kampagnenlimit). Gewichtung Komplexität 50 %, Lernzielklarheit 10 %, Kreativität/Material 20 %, Struktur/Durchführung 20 %. Schulmission in der gemeinsamen Welt, keine zweite Engine.
## 6. Scratch-Editor als Produktbestandteil

Verbindliche Regeln: [AGENTS.md](AGENTS.md). Ziele: ein Klick auf die passende Lernfigur, Hauptstapel unmittelbar lesbar, native Kommentare, Tests im laufenden Spiel. Die gesamte Spielregie muss nachvollziehbar bleiben, ohne künstliche Verstecke oder zweite Engine. Die ersten Übungen dienen als Einstieg; Bewegung und Tanz verlangen ein beobachtetes Ziel, die geführte Rechenmission verlangt Multiplikation. Freie Herstellung und Schnelleinstieg bleiben möglich. Der stationierbare Tanzmustergeist hat eine native Musteraufgabe, Parameterprüfung, unabhängige Gegnerlösung und Reparatur. Für den Runengeist müssen dieselben Eigenschaften erst entwickelt werden. Keine bloßen Kosmetik-Erweiterungen oder vorgetäuschte Programmierfreiheit. Die automatisierte Editorabnahme muss Hauptstapel auf drei Fenstergrößen, echte Blockänderungen sowie keine Überschneidungen der Figurenarbeitsbereiche prüfen. Kindererprobung und empirische Balance bleiben offen. Die Unterrichtsmission soll den vollständigen Lernweg in zehn Minuten demonstrierbar machen, ohne das reguläre Spiel künstlich zu begrenzen. Weitere Klon- und Prozedurkonsolidierung nur bei nachweislich besserer Auffindbarkeit und unverändertem Verhalten.
