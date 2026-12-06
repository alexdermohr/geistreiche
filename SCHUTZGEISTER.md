# Schutzgeister – kleine, wirksame Erweiterung

## Entscheidung

Der Rechengeist bleibt als einfacher Einstieg; freie Textfragen bleiben auf
Hotseat beschränkt. Der erste neue Geist ist der Logikgeist: Die beiden
Bedingungen müssen gleichzeitig erfüllt sein. Irrlicht/Pfadgeist entfällt
vorerst wegen Überschneidung mit der Gansenpost. Tanzgeist (Muster/Schleifen
vorhersagen) und Truggeist (Programmfehler beheben) erst nach einer
vollständigen, im Spiel getesteten Logikgeist-Integration.

## Logikgeist (Professor Wennundsonst)

Beispiel: „Größer als 8 UND gerade“. Antwortkarten 8, 9, 10. 8 erfüllt nur
die zweite Bedingung; 9 nur die erste; 10 beide. Die Antwortposition wechselt.
16 Parameterkombinationen, pro Kombination alle sechs Reihenfolgen möglich.
Die Beschränkung auf eine verständliche, prüfbare Familie ist beabsichtigt:
keine beliebigen unlösbaren Verteidigungsprogramme.

Das native Scratch-Programm erzeugt die Schwelle und gerade/ungerade,
durchläuft vier Zahlen und prüft beide Bedingungen. Die Stationierung
speichert Parameter, nicht eine veränderliche Referenz auf die Vorlage.
Der Spielkern prüft Parameter und richtige/falsche Testantworten. Beim
Angriff wird die Regel angezeigt; Brokkolbert berechnet unabhängig aus
den sichtbaren Parametern eine passende Antwort statt die Lösungsposition
zu lesen. Das Scratch-Projekt bleibt ohne Erweiterungen offline lauffähig.

## Balance

- Höchstens zwei aktive Geister pro Spieler, ein Geist pro eigener
  Lernstätte, keine Burgen; Stationierung einmal pro Zug ohne Expedition.
- Stationierung nur nach gültigem Test; keine Stapel, keine Ressourcen-
  oder Mana-Wirtschaft, keine Schwierigkeitsskalierung durch freie Texte.
- Wenn die erste Stättenaufgabe gelingt, aber der Geist den Angriff
  abwehrt, erlischt seine Schutzkraft. Der Besitz bleibt. Der Ort kann
  erst nach einem Besitzwechsel erneut bewacht werden. Die einmalige
  Verteidigung verhindert eine dauerhafte Blockade selbst bei einem
  absichtlich sehr schweren Rätsel. Normale Fehlversuche verbrauchen
  keine Schutzkraft.
- Brokkolbert verwendet dieselben Platzierungsgrenzen und bevorzugt den
  freien eigenen Ort mit geringster Graphdistanz zur blauen Burg.
  Leicht: Rechengeist; normal/knifflig: Logikgeist. Er löst gegnerische
  Geister über sichtbare Parameter und seine bestehende Antwortstrategie.

## Abnahme und Grenzen

Der Logikgeist ist in den kanonischen Generator, beide getrennt editierbaren
Werkstattfiguren, Kartenmarker, Stationierung, Angriff und Bot eingebunden.
Die Aufgaben-Emitter laufen ausschließlich zur Build-Zeit; die Scratch-VM
führt Schleife, Bedingungen und Berechnungen nativ aus. Die Vorlage kann
die dokumentierten Zahlen-/Paritätsparameter verändern; beliebige geänderte
Bedingungen werden nicht als neue Regelfamilie veröffentlicht. Der Spielkern
behält eine eindeutige Referenzprüfung. Die 16 Regelfälle und je sechs
Antwortreihenfolgen sind unit-getestet. Native VM-Tests verändern echte
Scratch-Blöcke und prüfen die komplette Eroberung, die Schutzgrenzen und
Brokkolberts Verwendung. Reale Kindererprobung und gemessene strategische
Balance sind noch offen. Weitere Geister erst nach dieser vertikalen
Integration und Rückmeldung aus Spielpartien.
