# Lernqualität in Geistreiche

## Kuratierte Aufgaben

Alle 176 Aufgaben aus `BANK` und `EXTRA` wurden einzeln auf fachliche Aussage, Lösbarkeit, Antwortschlüssel, eindeutige Eingabe und Erklärung geprüft. Jede der elf Familien hat acht Grund- und acht Transferaufgaben. Die Kennung `F<Familie>-<Nummer>` folgt der Reihenfolge nach dem Zusammenführen in [content.py](content.py). Die Anschlussstellen in `build.py` beziehen sich auf die Ausgangsrevision `f4c9539dd2d99d0d171378b45750eff5933889d9`.

| Familie | Geprüft | Konkrete Befunde und Korrekturen |
|---|---:|---|
| 6 · Wortarten | 16 | F6-13 wertete „Eine Suppe rührt der Koch“ ab. Der Auftrag fordert jetzt das Subjekt am Anfang. F6-16 legte bei einer freien Satzordnung „Schläft der Gnom heute?“ fest. Jetzt sind Verb und unmittelbar folgendes Subjekt vorgegeben. Beide Erklärungen würdigen die grammatischen Varianten. F6-11 fragt nach der Futurform, denn auch „morgen“ drückt Zukunft aus. |
| 7 · Rechtschreibung | 16 | F7-10 fragte nach einer Wortfamilie, obwohl ein einzelnes Wort gesucht war. F7-13 fragt nach der Grundform, aus deren a sich das ä ableiten lässt. F7-14 arbeitet mit Wortstücken. F7-16 ließ die gesuchten Doppel-s in den Optionen schon sehen. Jetzt werden s und ss in Lücken unterschieden. |
| 8 · Lesen | 16 | F8-1 und F8-9 fragen nach einem Hinweis bzw. einer Vermutung. F8-14 behandelt den Regen als mögliche Ursache nasser Schuhe. Die nassen Schuhe selbst stehen im Text. F8-10, F8-13 und F8-16 beziehen die Belege auf den Schatzkasten, den Topf und dieses Rennen. |
| 9 · Natur | 16 | F9-5 benannte Larven als junge Frösche. F9-7 fragt nach den bestäubten Pflanzenteilen. F9-8 setzt den Anfang der Reihenfolge beim Schlüpfen der Raupe. F9-13 beginnt mit der Eiche als Erzeuger. F9-15 fragt nach dem Igel, der Sauerstoff aus der Luft aufnimmt. |
| 10 · Wasser und Weltraum | 16 | F10-2 grenzt Wasserart und Gefrierpunkt ein. F10-9 benennt die Herkunft der Tropfen. F10-10 setzt einen Startpunkt für die Folge von der Verdunstung bis zum Regen. F10-14 berücksichtigt das Schmelzen auf dem Weg zum Boden. F10-15 erklärt, dass Wärme die Verdunstung oft beschleunigt. |
| 11 · Karte und Kompass | 16 | Bei F11-6 standen die vier Himmelsrichtungen bereits in Lösungsreihenfolge. F11-9 und F11-14 legen eine Vierteldrehung und die Blickrichtung fest. Die Ergebnisse sind beide Osten, von Norden rechts herum und von Süden links herum. |
| 12 · Zeit und Gesellschaft | 16 | F12-6 macht den zeitlichen Bezug zur Bildquelle eindeutig. F12-9 fragt nach einem sichtbaren Beleg im Bildausschnitt. F12-7 konkretisiert gleiches Stimmrecht als eine Stimme pro Kind. F12-10 fragt nach dem Vergleich der abgegebenen Stimmen. |
| 13 · Technik und Versuche | 16 | F13-9 und F13-15 konkretisieren den Papiertest mit gleicher Stückgröße, Wassermenge und Dauer. F13-13 benennt Wassermenge als Prüfgröße und Pflanzenart, Licht und Erde als Vergleichsbedingungen. F13-11 hält die Lage der Last fest, damit die Frage eindeutig den Kraftarm betrifft. F13-14 beschreibt eine tatsächliche Unterbrechung des Stromkreises. |
| 14 · Englisch im Alltag | 16 | F14-11 weist die Bitte um Wasser ausdrücklich der Eule zu. Bei F14-16 gehört die Antwort zum Überreichen von Brot. F14-13 gibt den Satzanfang vor. Bei F14-15 grenzt `have or has` die Lücke auf die gesuchte Verbform ein. |
| 15 · Englisch zu Ort und Zeit | 16 | F15-1 setzt `left` in einen Richtungsauftrag. F15-2 und F15-4 machen Frage und Antwort erkennbar. F15-6 legt bei der Übersetzung den Satzanfang fest. F15-13 unterscheidet beim Weg die Aktionen Abbiegen und Geradeausgehen. F15-16 fordert eine Frage mit `Where`. |
| 16 · Orientierung | 16 | F16-7 fragt nach dem Endfeld. Auch der Rückweg verlässt kurz den Start. F16-9, F16-10 und F16-13 verlangen eine kollisionsfreie Route zum Ziel, mit y nach oben. F16-15 hat zwei passende Routen. F16-16 legt den Umweg rechts fest und benennt die ebenfalls gültige Route links. |

### Antwortprüfung, Hinweise und Rückmeldung

- [`TASKS`, `ALIASES` und `ALTERNATIVES`](build.py#L344-L397) verschieben Klickoptionen samt Lösung und erzeugen die konkreten Bühnenbilder. Freie Antworten nutzen den vorhandenen Schlüssel. Beispiele sind `Birne`, `eine Birne` und `die Birne`, `Osten` und `Ost` sowie `3,1`, `3, 1`, `(3,1)` und `(3, 1)`. Wenn zwei Auswahlen ohne Reihenfolge verlangt werden, akzeptiert der Build beide Ziffernfolgen. Bei F16-15 sind das `12` und `21`. Eine geordnete Route behält ihre ausdrücklich geforderte Ziffernfolge. Schreibaufgaben der Familie 7 erhalten die vorgesehene Wortform ohne Wort-Aliasse. Scratch vergleicht Zeichenketten hier ohne Unterscheidung der Groß- und Kleinschreibung. Wo Großschreibung selbst zählt, bleibt die Auswahl verschiedener Schreibweisen wie in F7-12 nötig. [`check_standard()`](build.py#L892-L895)
- `Noch nicht` zeigt die kanonische Lösung und die aufgabenbezogene Erklärung. Die Rückmeldung verwendet denselben Erklärungstext für alle falschen Eingaben zu einer Aufgabe. Die Reparaturfrage ist eine neue Aufgabe. [`feedback_scene()`](build.py#L294-L326), [Rückmeldung und Reparatur](build.py#L1131-L1139)
- Der kostenlose Tipp läuft bei Auswahl über die Schaltfläche oder **H** und bei Texteingabe über **h**. **Weiter** kehrt zur selben Aufgabe zurück. Die Zusatzhilfe hängt derzeit von Klasse, Fertigkeit oder Ausrüstung ab. Das Honigbeispiel vor der Prüfung ist ein eigener Menüpunkt. [`hint_fields()` bis `click_entry()`](build.py#L821-L852), [Briefing](build.py#L1120-L1129), [Tipp-Schaltfläche](build.py#L1320-L1324)
- In den Familienhinweisen verrät das Rechtschreibbeispiel bei F7-1 bzw. F7-10 Teile der Lösung. Das Rechenbeispiel mit drei Vierergruppen kann mit einer gezogenen Aufgabe zusammenfallen. Der Verbenhinweis erfasst Zustandsverben wie „sein“ sprachlich zu eng. Bei der Übernahme in die Spielregie eignen sich fremde Beispielwerte, ein Tipp zur gesuchten Textstelle oder ein erster überprüfbarer Schritt. Die Ansatzpunkte sind `HINTS`, `hint_fields()`, `special_hint()` und `hint_dialog()`. [Hinweise im Ausgangsstand](build.py#L803-L842)

### Generierte Aufgaben mit offener fachlicher Abnahme

Die Quellenlektüre umfasste `math_question()`, `math_variant()`, `visual_scene()`, `visual_task()` und `VISUALS`. Die 22 Vorlagenzweige einschließlich der zwei Stufen je Bildform sowie ihre Parameterkombinationen gehören zur dynamischen Abnahme. Offen sind eine vollständige Parameterprüfung und die Abnahme von Text, Bild und Bedienung gemeinsam im grafischen Scratch-Editor.

| Familie | Gelesene Vorlagen | Offen für die fachliche Abnahme |
|---|---|---|
| 1 · Zahlenzwergmine / Millionenwarte | Stellenwerte, Zusammensetzen, Runden auf Tausender, plus 300 | Die Hunderterfrage zeigt in der Erklärung erneut die ganze Zahl. Bei „Ab 500“ beim Runden präzisieren, dass die letzten drei Stellen gemeint sind. Rundung an 499/500 und Überträge prüfen. |
| 2 · Konfettiwerk / Muffinbank | Malaufgabe, Differenz zum Vorrat, restloses Verteilen, zusätzliche Kekse je Gans | Rest und Aufteilen nach vorgegebener Gruppengröße fehlen als Lernhandlungen. Für die Kombinationen die Zuordnung von Gruppenanzahl, Menge je Gruppe und Gesamtmenge prüfen. |
| 3 · Zollstockbrücke / Suppenmarkt | Längen, Stunden in Minuten, Wechselgeld, Waage | Darstellung, Einheit und die Umkehrung `(Gesamtmasse − Zusatzgewicht) ÷ 2` über alle Waagenvarianten prüfen. |
| 4 · Spiegelschloss / Dreiecksruine | Umfang, Fläche, Kästchenrechteck mit vier fehlenden Kästchen | Auf Unterscheidung von cm und cm², Reihen und Spalten sowie sichtbare gegenüber fehlenden Kästchen prüfen. |
| 5 · Drachenzählerei / Wetterstern | Differenz und Summe im Text, Balkenszenen für zwei oder drei Tage | Beim Vergleich die Bezugsgröße Montag nennen. Erklärung und Grafik auf passende Tage, Werte und Rechenhandlung prüfen. |
| 16 · Parcours | 16 erzeugte Raster, je acht pro Stufe, in der Spielregie mit einem Schrittbudget | Wände, Grenzfelder, Alternativrouten und Schrittbudget fachlich und im Editor abnehmen. `PX/PY` zählen Spalten ab links und Zeilen ab oben. Die kuratierten x/y-Aufgaben und die Blockwerkbank zählen y nach oben. |

Die Quellen für Formeln und Darstellung stehen in [`VISUALS` und `visual_scene()`](build.py#L398-L435) und [den Standardvorlagen](build.py#L758-L802). Die 72 Bildvarianten in den gebauten SB3 sind Gegenstand der strukturellen Tests. [`MAZES` und `shortest()`](build.py#L452-L484) sowie [`parc_question()`](build.py#L899-L927) liefern die Parcoursdaten und ihre Laufzeitregeln. Eigene Schutzgeister, Buchstabenblüten und Blockmagie-Lektionen haben ihre bestehenden Prüfungen.

## Forschung und Entwurfsentscheidungen

- **Rechnen als Spielhandlung.** Bei Habgood und Ainsworth (2011) lernte die Gruppe mit integrierten Rechenhandlungen in der untersuchten *Zombie Division*-Variante mehr. An der ersten Studie nahmen 58 Kinder zwischen 7 und 11 Jahren teil. Die zweite Stichprobe mit 16 Kindern spielte bei freier Wahl insgesamt länger mit der integrierten Variante. In der Muffinbank ist Verteilen die eigentliche Handlung. Die Gruppierung entscheidet, ob der Auftrag erfüllt ist. [Studie zu intrinsischer Integration](https://doi.org/10.1080/10508406.2010.508029)
- **Gestaltung mit gleicher Aufgabe vergleichen.** Clark et al. (2016) berichten im Mittel Vorteile für digitale Lernspiele gegenüber Vergleichsbedingungen (`g = 0,33`) und für erweiterte gegenüber konventionellen Spieldesigns (`g = 0,34`). Die Effekte unterscheiden sich je nach Design und Untersuchung. Im Prototyp dieselbe Rechenidee als Legehandlung und als kurze Transferaufgabe vorsehen. So lässt sich später beobachten, welche Aufgabenhandlung verstanden wird. [Metaanalyse zu Spielgestaltung und Lernen](https://doi.org/10.3102/0034654315582065)
- **Erst abrufen, dann Hilfe.** In der Schul- und Unterrichtsübersicht von Agarwal et al. (2021) zeigten viele Untersuchungen Vorteile durch aktiven Abruf. In Runde 2 zuerst eine Vermutung zur Menge je Gruppe festhalten, danach legen und erklären lassen. Bei einer späteren Wiederholung dieselbe Beziehung mit anderen Zahlen aufrufen. [Systematische Übersicht zur Abrufübung](https://doi.org/10.1007/s10648-021-09595-9)
- **Übungen verteilen und gezielt mischen.** Ruitenburg et al. (2026) fanden in 53 Studien aus regulärem Unterricht mittlere Effekte von `g = 0,37` für Abruf, `0,20` für zeitliche Verteilung und `0,40` für gemischte Aufgabenfolgen. Das Aufgaben- und Testformat, die Abstände und die Rückmeldung beeinflussten die Ergebnisse je nach Strategie. Zuerst eine nachvollziehbare Gruppenhandlung zeigen. Mal- und Geteiltaufgaben danach in kurzen Wechseln üben, bei denen die gesuchte Größe gewählt werden muss. Die zeitversetzte Wiederholung gehört in eine spätere Stunde. [Schulklassen-Metaanalyse vom 29. Oktober 2026](https://doi.org/10.1007/s10648-026-10225-5)
- **Entdecken mit Anleitung.** In den Metaanalysen von Alfieri et al. (2011) schnitt unbegleitetes Entdecken schwächer als explizite Anleitung ab, während angeleitetes Entdecken von Struktur und Rückmeldung profitierte. Eine Beispielhandlung vormachen, dann einen Hinweis auf die nächste Operation oder den ersten fehlerhaften Programmschritt anbieten. Die Lernenden wählen und begründen ihre Korrektur. [Metaanalysen zum entdeckenden Lernen](https://doi.org/10.1037/a0021017)
- **Die nächste Handlung benennen.** Wisniewski et al. (2020) fanden im Mittel Vorteile von Feedback bei großer Streuung. Wie viel Information das Feedback liefert, spielte eine Rolle. Im Gruppentest zuerst auf die konkrete Abweichung hinweisen, etwa ungleiche Körbe oder einen verteilbaren Rest. Danach kann die Gruppe neu legen und mit Multiplikation prüfen. [Metaanalyse zu Feedback](https://doi.org/10.3389/fpsyg.2019.03087)
- **Transfer eigens beobachten.** Decker-Woodrow et al. (2023) fanden für DragonBox 12+ in Jahrgang 7 höhere Algebra-Nachtestwerte gegenüber einer aktiven Vergleichsgruppe. Long und Aleven (2014) fanden beim Papier-und-Bleistift-Transfer nach DragonBox keinen signifikanten Zuwachs. Vergleichsbedingungen, Durchführung und Messung unterscheiden sich. Für Geistreiche eine neue Sachsituation mit derselben Rechenbeziehung und ohne die Muffinoberfläche nutzen. Die Begründung dokumentieren. [Decker-Woodrow et al.](https://doi.org/10.1177/23328584231165919), [Long und Aleven](https://doi.org/10.1007/978-3-319-07221-0_47)
- **Programmieren als Abfolge sichtbarer Schritte.** Lightbot dient als Designreferenz für Befehlsketten, Testläufe und schrittweises Debugging. Die Paketgänse bekommen eine eigene Rasteraufgabe, in der Kinder vorhersagen und den ersten abweichenden Schritt zeigen können. Eine Wirksamkeitsprüfung für Geistreiche steht aus. [Lightbot-Designbeschreibung](https://lightbot.com/Lightbot_HowDoesLightbotTeachProgramming.pdf)
- **Klasse 4.** Die seit 1. August 2023 geltenden Hamburger Grundschulbildungspläne führen Rechenoperationen und Darstellungswechsel. Der Mathematikrahmenplan nennt Aufgabenfamilien zur Umkehrung von Mal und Geteilt, Auf- und Verteilen und Division mit Rest. Die Schulmission verknüpft Material, Bild, Rechnung und Erklärung. [Bildungspläne Grundschule](https://www.hamburg.de/politik-und-verwaltung/behoerden/bsfb/veroeffentlichungen/bildungsplaene/start-grundschule-122924), [Inkrafttreten](https://www.hamburg.de/politik-und-verwaltung/behoerden/bsfb/veroeffentlichungen/pressemeldungen/2023-08-22-bsb-neuer-rekord-schuelerzahl-erreicht-neuen-hoechststand-126220), [Mathematikrahmenplan, Abschnitt 1.2](https://dokumente.hamburg.de/resource/blob/122898/35b9d1599f2fa43cc76f979697addfe3/mathematik-gs-2022-data.pdf#page=46)

## Anschlussstellen für die nativen Prototypen

### Muffinbank

**Auftrag und Eingabe.** Art 2 hat mit `A` (Gruppenzahl), `B` (Stückzahl je Gruppe) und `D` (Gesamtmenge) schon sichtbare Matheparameter. Für die Legeaufgabe gibt es drei Auftragsarten mit eigenen Eingaben. **Gruppen bilden** erhält Gruppenzahl und Gruppengröße. **Verteilen** erhält Gesamtmenge und Gruppenzahl. **Packen** erhält Gesamtmenge und Größe einer vollen Packung. Gesamtmengen sind nichtnegative ganze Zahlen, der Divisor ist eine positive ganze Zahl. Die Spielszene zeigt Muffinplättchen, Körbe und einen Vorrats- bzw. Restplatz. Ein Plättchen wählen und den Zielkorb anklicken, auch rückwärts. Die Anzahl je Korb ist sichtbar. Die Vorhersage vor der Legehandlung festhalten. Bis zum Prüfen kann das Kind die Ablage korrigieren. [`math_question(2)` und `math_variant(2)`](build.py#L764-L798)

**Unabhängige Prüfung.** Eine aufgabenlokale Liste hält pro Plättchen genau einen Aufenthaltsort. `Prüfen` zählt je Korb und Restplatz erneut aus dieser Liste. Beim Gruppenbilden müssen genau die geforderten Körbe je die geforderte Menge enthalten. Beim Verteilen berechnet die Regie `q = floor(N/g)` und `r = N mod g` für die Gruppenzahl `g`. Jeder der `g` Körbe enthält `q` und es bleiben `r` übrig. Beim Packen ist der Divisor die gewünschte Packungsgröße und der Quotient die Zahl voller Packungen. Gleiche Körbe mit noch verteilbarem Rest, leere Körbe bei `N < g`, ein leerer Korb trotz `q > 0`, verlorene Plättchen und wechselnde Ablagereihenfolgen sind gezielte Prüffälle. Die Rechnung `N = Divisor × Quotient + Rest` verbindet die Handlung mit der Probe.

**Einbau.** Den Legetest zunächst über die Rechenwerkstatt als menschliche Übungsaufgabe zugänglich machen. Eingabe und Rückmeldung liefern `AntwortOK` und zählen einen eingereichten Versuch über `LernVersuche` und `LernRichtig` wie `standard_question()`. Vor dem Rücksprung alle aufgabenlokalen Plättchen und Eingaben entfernen. Für die spätere Integration als Pflichtaufgabe ist `question()` der Abzweig. Dann müssen auch der Solopfad des Gegners und die Prüfung in Hotseat dieselbe fachliche Vorgabe erhalten. Besitz und Belohnungen entscheidet die zentrale Spielregie. Muffins dienen ausschließlich als Legeplättchen. [Rechenwerkstatt](build.py#L994-L1003), [Aufgabeneinstieg und Regie](build.py#L892-L931), [Auswertung](build.py#L1131-L1145), [`enemy_attempt()`](build.py#L1157-L1160)

### Paketgänse

**Auftrag und Eingabe.** Art 16 führt bereits zu Parcours und Blockduell der Lektion 2. Der Prototyp startet mit dem vorhandenen 7×3-Brett und den Bewegungsblöcken dieser Lektion. Start, Ziel, Wandfelder und Schrittgrenze sind die Aufgabendaten, die Darstellung und Prüfung gemeinsam verwenden. In der Blockwerkbank ist oben positiv. Für die 1-basierte Spalte `s` und Zeile `z` des 7×3-Bretts gilt `x = 30 × (s − 4)` und `y = 30 × (3 − z)`. Bei Übernahme des 7×5-Parcours kommen Schrittbudget, Startfeld und die Rastergrenzen aus `parc_question()`. [`MAZES`](build.py#L452-L484), [`parc_question()`](build.py#L899-L927), [Fachzuordnung der Blockduelle](build.py#L1111-L1113), [Bewegungspalette](blockmagic.py#L5-L14), [7×3-Brett](blockmagic.py#L48-L57)

**Vorhersage, Test und Debugging.** Vor dem Test ein Endfeld vorhersagen oder den ersten Zusammenstoß markieren. Die vorhandene Einzel- oder automatische Ausführung zeigt die tatsächlichen Schritte. Bei einer Abweichung die ausgeführte Zeile und das erreichte Feld markieren. Die Lernenden ändern eine Zeile und testen erneut. Die Regie prüft Zielposition, Wände, Grenzen und ein gegebenes Schrittlimit. Jede nach diesen Regeln gültige Route zählt. Ein kürzester Weg ist nur bei einem entsprechend formulierten Auftrag gefordert. Zwei verschieden geordnete sichere Wege, derselbe Endpunkt mit Wandkontakt und ein knapp verfehltes Ziel sind Abnahmefälle. [`primitive()`, `goal()`, `run()` und `edit()`](blockmagic.py#L75-L146)

### Drei Lernprofile und vorhandene Historie

| Profil | Aufgaben und Hilfen |
|---|---|
| **Einsteiger** | Wenige Gruppen, kleine Mengen, sichtbarer erster Arbeitsschritt. Im Raster kurze Wege und erst ein Hindernis. Ein Beispiel kann kostenlos geöffnet werden. |
| **Klasse4** | Standardprofil. Ver- und Aufteilen mit und ohne Rest, Probe durch Multiplikation, im Raster eigene Vorhersage und Korrektur. |
| **Knobler** | Unbekannte Gruppenzahl, Rest im Kontext entscheiden und begründen, zwei gültige Routen nach Aufwand vergleichen. Auch hier bleiben Hinweise kostenlos. |

Die Auswahl steuert Zahlenraum, Darstellung und Hilfen, unabhängig von Gegnerstärke und Hotseat. Ein neues Feld für das Lernprofil hat eine eigene Bedeutung neben Helden-`Klasse`, Spiel-`Modus` und `Hotseat`. Beim Wechsel der aktiven Partei gehört das Lernprofil zur jeweiligen Person. Für einen ersten Prototyp genügt die Einstellung für die Sitzung. `FrageZuletzt` und `FragenBenutzt` liefern die vorhandene Reihenfolge für kuratierte Aufgaben bzw. die Vermeidung von Wiederholungen in einer Prüfung. Das Lernbuch zeigt die bestehenden Summen. Der Schulstart für zwei Personen nutzt dieselbe Lernlogik, mit getrennten Einstellungen und Verläufen. [Startauswahl](build.py#L1082-L1093), [Aufgabenauswahl](build.py#L853-L871), [Lernbuch](build.py#L1004-L1006), [Hotseat-Zustand](hotseat.py#L7-L39)

## Integration und Prüfung

Der Audit ändert Inhaltsdaten. Muffinbank, Paketgänse und Lernprofile sind Anschlussentwürfe für die laufenden Arbeiten an Spielregie, Blockmagie und Spielökonomie. Die SB3-Integration erfolgt mit dem gemeinsamen Stand. Den isolierten Testbuild kann man aus dem Checkout in einem temporären Unterordner wiederholen.

```sh
pruefpfad=$(mktemp -d .lernqualitaet-build.XXXXXX)
cp -- *.py *.cjs package.json "$pruefpfad/"
(
  set -e
  cd "$pruefpfad"
  PYTHONHASHSEED=0 python3 build.py
  sha256sum Geistreiche.sb3 Geistreiche_Geistschmiede.sb3 > erster-build.sha256
  PYTHONHASHSEED=1 python3 build.py
  sha256sum -c erster-build.sha256
  python3 test_content.py
  GEISTREICHE_LEARNING_SB3=Geistreiche.sb3 python3 -m unittest -v test_learning_content
)
```

Die Scratch-VM-Prüfungen laufen mit den in [package.json](package.json) angegebenen Testabhängigkeiten über `npm test` und `npm run test:campaign:hotseat`, im selben Prüfverzeichnis gegen die dort erzeugten SB3. [SCHULMISSION.md](SCHULMISSION.md) beschreibt die noch ausstehende Entwicklung und Erprobung in der Schule.
