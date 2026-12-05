"""Eigene, kindgerechte Inhalte; keine fremden Wörterbuch- oder Quizlisten."""
FAMILIES = [
("Mathe", "Zahlenzwergmine", "Millionenwarte"),
("Mathe", "Konfettiwerk", "Muffinbank"),
("Mathe", "Zollstockbrücke", "Suppenmarkt"),
("Mathe", "Spiegelschloss", "Dreiecksruine"),
("Mathe", "Drachenzählerei", "Wetterstern"),
("Deutsch", "Verbenwald", "Wortartenwacht"),
("Deutsch", "Buchstabenbäckerei", "Wörterklinik"),
("Deutsch", "Brieftaubenpost", "Lügenhutbibliothek"),
("Sachunterricht", "Pilzpalast", "Froschteich"),
("Sachunterricht", "Wolkenfabrik", "Sternwarte"),
("Sachunterricht", "Kartenkrakenhafen", "Kompasswarte"),
("Sachunterricht", "Zeitmaschinenhof", "Ziegenrat"),
("Sachunterricht", "Schraubengnomwerk", "Glühbirnenlabor"),
("Englisch", "Owl Inn", "Fox Market"),
("Englisch", "Duck Station", "Cloud School"),
("Orientierung", "Luftpost der Gans", "Paketbote auf Rädern"),
]
# Eintrag: Aufgabe, Optionen, richtige Option (1-basiert), Erklärung.
# Die ersten vier sind Grundaufgaben, die letzten vier Transferaufgaben.
BANK = {
6:[
("Der Gnom hüpft. Welches Wort ist ein Verb?",["Gnom","hüpft","der"],2,"Verben sagen, was jemand tut: hüpfen."),
("Die freche Gans schnarcht. Welches Wort ist ein Adjektiv?",["freche","Gans","schnarcht"],1,"Adjektive beschreiben, wie etwas ist."),
("Was ist ein Nomen?",["schnell","laufen","Burg"],3,"Burg benennt etwas und wird großgeschrieben."),
("Was ist die Mehrzahl von Maus?",["Mäuse","Mausen","Mause"],1,"Eine Maus, viele Mäuse."),
("Gestern ... die Ente nach Hause. Ergänze im Präteritum.",["fliegt","flog","fliegen"],2,"Flog ist die Vergangenheitsform von fliegen."),
("Der Igel trägt einen Helm. Wer oder was trägt ihn?",["einen Helm","trägt","der Igel"],3,"Das Subjekt beantwortet Wer oder was?"),
("Morgen wird der Gnom tanzen. Was zeigt die Zukunft an?",["wird tanzen","der Gnom","tanzt"],1,"Wird + Grundform beschreibt Zukünftiges."),
("Welche Form passt? Die zwei Gänse ... im Teich.",["schwimmt","schwimmen","schwimme"],2,"Mehrzahl: Die Gänse schwimmen."),
],
7:[
("Welches Wort ist richtig geschrieben?",["Hunt","Hund","Hond"],2,"Hund: Verlängere zu Hunde, dann hörst du d."),
("Welches Wort passt zu Häuser?",["Haus","Hais","Häus"],1,"Haus und Häuser gehören zur selben Wortfamilie."),
("Welche Schreibweise stimmt?",["Wasser","Waserr","Waser"],1,"Nach dem kurzen a stehen hier zwei s."),
("Der Frosch ... laut. Wähle die richtige Form.",["kwakt","quakt","quackt"],2,"Quakt gehört zu quaken."),
("Welches Wort hilft bei der Schreibung von Hand?",["Hände","Hund","Hahn"],1,"Beim Verlängern hörst du das d."),
("Welche Wortfamilie erklärt die Schreibung von Bäume?",["Bein","Baum","Bahn"],2,"Au in Baum wird in der Mehrzahl zu äu."),
("Welche Probe hilft bei der Frage, ob man Berg mit g schreibt?",["Berge","Bär","Beere"],1,"Berge verlängert das Wort; das g ist hörbar."),
("Welcher Satz ist richtig geschrieben?",["Der Hase frisst Gras.","der Hase frisst gras.","Der hase frist Gras."],1,"Satzanfang und Nomen groß, frisst mit ss."),
],
8:[
("Die Eule fliegt bei Mondschein. Wann fliegt sie?",["mittags","nachts","morgens"],2,"Mondschein weist hier auf die Nacht hin."),
("Mia legt drei Äpfel in den Korb, Ben einen. Wer legt mehr hinein?",["Ben","beide gleich","Mia"],3,"Mia legt drei hinein, Ben nur einen."),
("Der Brief ist für die Gans, nicht für den Fuchs. Wer bekommt ihn?",["Gans","Fuchs","beide"],1,"Der Text nennt die Gans als Empfängerin."),
("Der Gnom öffnet sein Fenster, weil es warm ist. Warum?",["Es regnet.","Es ist warm.","Es ist dunkel."],2,"Der Grund steht nach weil."),
("Lina nimmt einen Schirm. Dunkle Wolken ziehen auf. Was erwartet sie?",["Schnee im Zimmer","Regen","Sonnenschein"],2,"Dunkle Wolken und Schirm weisen auf Regen hin."),
("Der König sagt: 'Ich bin reich!' Sein Schatzkasten ist leer. Was ist belegt?",["Er besitzt Gold.","Er ist arm.","Die Kiste ist leer."],3,"Nur der leere Kasten ist im Text sicher belegt."),
("Tom liest: 'Der Weg ist gesperrt.' Trotzdem steht das Tor offen. Was gilt?",["Die Sperre beachten.","Das Schild ignorieren.","Jeder Weg ist frei."],1,"Ein offenes Tor hebt die ausgeschilderte Sperre nicht auf."),
("Die Eule sieht ohne Brille schlecht. Sie findet ihre Brille nicht und liest das Schild nicht. Warum wohl?",["Sie sieht schlecht.","Sie hat das Schild gelesen.","Sie trägt ihre Brille."],1,"Die fehlende Brille ist ein Hinweis auf Sehprobleme."),
],
9:[
("Was braucht eine grüne Pflanze zum Wachsen?",["Licht und Wasser","nur Sand","nur Zucker"],1,"Licht und Wasser sind wichtige Voraussetzungen."),
("Welches Tier ist ein Säugetier?",["Frosch","Igel","Amsel"],2,"Igel säugen ihre Jungen."),
("Wo lebt ein Regenwurm häufig?",["in der Luft","im Meer","im feuchten Boden"],3,"Regenwürmer leben im Boden."),
("Was wird aus einer Kaulquappe?",["ein Frosch","eine Biene","eine Schnecke"],1,"Kaulquappen sind Larven von Fröschen."),
("Welche Reihenfolge ist eine Nahrungskette?",["Frosch → Gras → Fliege","Pflanze → Raupe → Vogel","Vogel → Pflanze → Raupe"],2,"Raupen fressen Pflanzen; Vögel können Raupen fressen."),
("Warum haben Enten Schwimmhäute?",["zum Klettern","zum Graben","zum Paddeln"],3,"Die Häute vergrößern die Fläche beim Paddeln."),
("Eine Pflanze steht lange dunkel. Was fehlt ihr zur Fotosynthese?",["Licht","Luftdruck","Bodenfarbe"],1,"Fotosynthese benötigt Lichtenergie."),
("Warum brauchen Bienen Blüten?",["zum Verstecken vor der Sonne","für Nektar und Pollen","für kleine Steine"],2,"Nektar und Pollen dienen ihnen als Nahrung."),
],
10:[
("Wasser verdunstet. Was entsteht?",["Wasserdampf","Eis","Sand"],1,"Flüssiges Wasser wird gasförmig."),
("Was passiert mit Wasser bei 0 °C unter passenden Bedingungen?",["es kocht","es kann gefrieren","es wird Salz"],2,"Wasser kann bei etwa 0 °C gefrieren."),
("Was verursacht Tag und Nacht?",["Wolken","der Mond","die Drehung der Erde"],3,"Die Erde dreht sich um ihre Achse."),
("Woraus bestehen sichtbare Wolken hauptsächlich?",["Wassertröpfchen oder Eiskristallen","Rauch","reinem Wasserdampf"],1,"Winzige Tröpfchen oder Eiskristalle machen Wolken sichtbar."),
("Warum beschlägt ein kaltes Glas außen?",["Wasser läuft aus.","Wasserdampf kondensiert.","Das Glas schmilzt."],2,"Luftfeuchte kondensiert an der kalten Oberfläche."),
("Welche Folge ist ein Teil des Wasserkreislaufs?",["Regen → Verdunstung → Wolken","Wolken → Sand → Feuer","Verdunstung → Erde verschwindet"],1,"Wasser verdunstet, kondensiert und fällt als Niederschlag."),
("Wo ist gerade Tag?",["auf der sonnenabgewandten Seite","überall zugleich","auf der sonnenzugewandten Seite"],3,"Die Sonne beleuchtet eine Seite der Erde."),
("Warum trocknet eine Pfütze meist schneller in warmer Sonne?",["Wasser wird schwerer.","Mehr Wasser verdunstet.","Es entsteht Gestein."],2,"Wärme fördert die Verdunstung."),
],
11:[
("Welche Richtung liegt gegenüber von Norden?",["Westen","Süden","Osten"],2,"Nord und Süd liegen gegenüber."),
("Wozu dient eine Kartenlegende?",["Sie erklärt Kartenzeichen.","Sie misst Temperatur.","Sie ersetzt den Maßstab."],1,"Eine Legende erklärt die verwendeten Symbole."),
("In welchem Land liegt Hamburg?",["Dänemark","Österreich","Deutschland"],3,"Hamburg ist ein deutsches Bundesland."),
("Welcher Fluss fließt durch Hamburg?",["Elbe","Donau","Rhein"],1,"Die Elbe fließt durch Hamburg."),
("Du schaust nach Norden, dann drehst du dich nach rechts. Wohin schaust du?",["Westen","Osten","Süden"],2,"Rechts von Norden ist Osten."),
("1 cm auf der Karte entspricht 100 m. Was sind 3 cm?",["30 m","3000 m","300 m"],3,"3 × 100 m = 300 m."),
("Du gehst 2 Felder nach Osten, dann 2 nach Westen. Wo bist du?",["am Start","2 Felder nördlich","4 Felder östlich"],1,"Die beiden Wege heben sich auf."),
("Welche Aussage stimmt?",["Europa ist eine Stadt.","Deutschland liegt in Europa.","Hamburg ist ein Kontinent."],2,"Deutschland ist ein Staat in Europa."),
],
12:[
("Was kommt zeitlich zuerst?",["gestern","morgen","übermorgen"],1,"Gestern liegt vor heute."),
("Was kann eine historische Quelle sein?",["eine erfundene Zukunft","ein alter Brief","eine Fantasiefigur"],2,"Ein alter Brief kann über vergangene Zeiten berichten."),
("Wozu sind gemeinsam vereinbarte Klassenregeln gut?",["um andere zu ärgern","um alle auszuschließen","für ein faires Zusammenleben"],3,"Regeln sollen faires Zusammenleben ermöglichen."),
("Wer darf bei einer fairen Klassenwahl abstimmen?",["alle Wahlberechtigten","nur die Lautesten","nur der Gewinner"],1,"Alle Wahlberechtigten sollen gleichberechtigt abstimmen."),
("Ein Foto von 1900 und eine Geschichte über 1900: Was ist das Foto?",["ein möglicher Beleg","immer erfunden","eine Zukunftsprognose"],1,"Ein Foto kann eine Quelle sein; Kontext und Echtheit prüfen."),
("Eine Klasse stimmt über ein Spiel ab. 12 dafür, 8 dagegen. Was ist die Mehrheit?",["dagegen","dafür","Gleichstand"],2,"12 ist größer als 8."),
("Warum vergleichen wir zwei Berichte über dasselbe Ereignis?",["damit beide gleich werden","weil nur einer lesen darf","um Unterschiede und Blickwinkel zu erkennen"],3,"Berichte können unterschiedliche Perspektiven zeigen."),
("Ein Kind möchte nicht bei einer Aktivität mitmachen. Was ist fair?",["zuhören und eine Lösung suchen","das Kind auslachen","es heimlich bestrafen"],1,"Faire Entscheidungen berücksichtigen Bedürfnisse."),
],
13:[
("Was leitet elektrischen Strom gut?",["trockenes Holz","Kupfer","Kunststoff"],2,"Kupfer ist ein guter elektrischer Leiter."),
("Wann leuchtet eine Lampe im einfachen Stromkreis?",["bei geschlossenem Stromkreis","ohne Energiequelle","bei offenem Schalter"],1,"Strom braucht einen geschlossenen Weg."),
("Wozu dient ein Hebel?",["Wasser färben","Licht speichern","Kraft übertragen"],3,"Ein Hebel kann die nötige Kraft verändern."),
("Welches Material ist magnetisch anziehbar?",["Eisen","Papier","Glas"],1,"Eisen wird von einem Magneten angezogen."),
("Du vergleichst zwei Papiersorten auf Saugfähigkeit. Was bleibt gleich?",["die Farbe des Zimmers","die Wassermenge","die Papiersorte"],2,"Die Wassermenge bleibt gleich, nur die Papiersorte variiert."),
("Eine Lampe leuchtet nicht. Die Batterie ist voll. Was prüfst du zuerst?",["ob der Stromkreis geschlossen ist","ob die Lampe blau ist","ob der Tisch rund ist"],1,"Ein unterbrochener Stromkreis verhindert Stromfluss."),
("Wie hebt man eine Last mit einem Hebel leichter?",["Angriffspunkt näher am Drehpunkt","längerer Kraftarm","Hebel ohne Drehpunkt"],2,"Ein längerer Kraftarm verringert die nötige Kraft."),
("Welcher Versuch prüft, ob ein Gegenstand magnetisch angezogen wird?",["ihn wiegen","ihn anmalen","einen Magneten heranhalten"],3,"So lässt sich die Anziehung direkt beobachten."),
],
14:[
("What is an owl?",["eine Eule","ein Hund","eine Ente"],1,"Owl bedeutet Eule."),
("How do you say 'Guten Morgen'?",["Good night","Good morning","Goodbye"],2,"Good morning heißt Guten Morgen."),
("What colour is grass usually?",["blue","red","green"],3,"Grass ist Gras, meistens green."),
("Which word means 'Apfel'?",["apple","bread","milk"],1,"Apple bedeutet Apfel."),
("The fox says: 'I am hungry.' What does he need?",["a pencil","food","a coat"],2,"Hungry bedeutet hungrig; food ist Essen."),
("Choose the correct sentence.",["She has a cat.","She have a cat.","She is a cat has."],1,"Bei she heißt es has."),
("Can I have some water, please? What does the owl want?",["a book","a cake","water"],3,"Water bedeutet Wasser."),
("I have two red apples and one green apple. How many apples?",["two","three","four"],2,"Two plus one equals three."),
],
15:[
("What does 'left' mean?",["links","rechts","geradeaus"],1,"Left heißt links."),
("Where is the book? 'On the table.'",["unter dem Tisch","auf dem Tisch","im Schrank"],2,"On the table bedeutet auf dem Tisch."),
("What is 'Monday'?",["Freitag","Sonntag","Montag"],3,"Monday heißt Montag."),
("What time is it? 'It's seven o'clock.'",["7 Uhr","6 Uhr","8 Uhr"],1,"Seven bedeutet sieben."),
("Go straight, then turn right. What is the last action?",["links abbiegen","rechts abbiegen","stehen bleiben"],2,"Turn right bedeutet rechts abbiegen."),
("The school is next to the park. Where is it?",["neben dem Park","hinter der Burg","unter dem Park"],1,"Next to bedeutet neben."),
("We meet at four on Tuesday. When?",["Montag um vier","Dienstag um zwei","Dienstag um vier"],3,"Tuesday ist Dienstag, four ist vier."),
("The duck is under the bridge, the fox is on it. Where is the duck?",["auf der Brücke","unter der Brücke","neben der Brücke"],2,"Under bedeutet unter."),
],
16:[
("Start (2,2). Ein Feld nach rechts. Wo landest du?",["(3,2)","(2,3)","(1,2)"],1,"Rechts erhöht die erste Koordinate."),
("Start (3,3). Ein Feld nach oben (y wird größer). Ziel?",["(4,3)","(3,4)","(3,2)"],2,"Nach oben steigt y um eins."),
("Du willst ein Feld nach rechts, dann eins nach links. Ziel?",["rechts vom Start","links vom Start","am Start"],3,"Die Schritte heben sich auf."),
("Welcher Weg führt von (1,1) nach (3,1)?",["rechts, rechts","oben, oben","links, links"],1,"x muss zweimal steigen."),
("Start (1,1), Ziel (3,2). Wand bei (2,1). Welcher Weg ist frei?",["rechts, rechts, oben","oben, rechts, rechts","rechts, oben, rechts"],2,"Über (1,2) und (2,2) wird die Wand umgangen."),
("Start (2,1), Ziel (2,3). Wand (2,2). Kürzester Umweg?",["rechts, oben, oben, links","oben, oben","rechts, oben, links"],1,"Vier Schritte um die Wand herum."),
("Du gehst rechts, oben, links, oben. Wie weit nach oben insgesamt?",["1 Feld","3 Felder","2 Felder"],3,"Zwei Schritte nach oben, horizontale Schritte heben sich auf."),
("Start (1,1). Rechts, oben, rechts, unten. Ziel?",["(2,2)","(3,1)","(1,3)"],2,"x wächst zweimal, y bleibt insgesamt gleich."),
]}

# Je vier zusätzliche Grund- und Transferaufgaben. Zeichenfolgen mit Optionen
# sind explizite Reihenfolge-/Mehrfachaufgaben; ohne Optionen freie Eingaben.
EXTRA = {
6:[
("Ergänze das Verb: Ich ... (laufen).",[],"laufe","Ich laufe, du läufst, er läuft."),
("Tippe die Mehrzahl: ein Kind, viele ...",[],"Kinder","Die Mehrzahl von Kind ist Kinder."),
("Ordne zu: Nomen, Verb, Adjektiv. Tippe die Reihenfolge der Ziffern.",["singen","lustig","Gans"],"312","Gans ist ein Nomen, singen ein Verb, lustig ein Adjektiv."),
("Welche zwei Wörter sind Nomen? Tippe die Ziffern aufsteigend.",["Brot","schnell","Gnom"],"13","Brot und Gnom benennen Dinge oder Lebewesen."),
("Ordne zum Aussagesatz. Tippe die Reihenfolge der Ziffern.",["eine Suppe","Der Koch","rührt"],"231","Der Koch rührt eine Suppe."),
("Bilde das Präteritum von sein: Gestern ... ich müde.",[],"war","Die Vergangenheitsform heißt ich war."),
("Setze in die Mehrzahl: Der Vogel singt. Die Vögel ...",[],"singen","Das Verb stimmt mit dem Subjekt in der Mehrzahl überein."),
("Ordne zum Fragesatz: Welche Reihenfolge stimmt?",["der Gnom","schläft","heute"],"213","Schläft der Gnom heute? Das Verb steht in dieser Frage zuerst."),
],
7:[
("Verlängere: Berg, viele ...",[],"Berge","Berge lässt das g deutlich hören."),
("Ergänze den Satz: Der Fuchs hat einen buschigen ...",["Schwanz","Schwantz","Schwans"],1,"Schwanz wird mit z geschrieben."),
("Tippe das fehlende Wort: ein Haus, zwei ...",[],"Häuser","Au wird zu äu."),
("Welche zwei Wörter sind richtig geschrieben? Ziffern aufsteigend.",["Fahrrad","Schue","Schule"],"13","Fahrrad und Schule stimmen; Schuhe braucht h."),
("Welches verwandte Wort erklärt das ä in kälter?",[],"kalt","Kalt und kälter gehören zur Wortfamilie."),
("Ordne die Buchstaben zu einem Wort. Tippe die Ziffern.",["aus","H","tür"],"213","Haustür ist aus Haus und Tür zusammengesetzt."),
("Welches Wort hilft beim Unterscheiden von Rad und Rat? Rad → viele ...",[],"Räder","Räder macht das d hörbar."),
("Welche zwei Wörter brauchen ss? Ziffern aufsteigend.",["Wasser","Hase","Messer"],"13","Wasser und Messer haben einen kurzen Vokal vor ss."),
],
8:[
("Im Korb liegt eine Birne. Die Gans isst sie. Was isst sie?",[],"Birne","Im Text steht, dass die Gans die Birne isst."),
("Ordne die Handlung: Erst wäscht Mia den Apfel, dann schneidet sie ihn, dann isst sie ihn.",["essen","waschen","schneiden"],"231","Erst waschen, dann schneiden, danach essen."),
("Der Zug kommt um acht. Die Eule kommt um neun. Wer ist später?",[],"Eule","Neun Uhr ist später als acht Uhr."),
("Im Text steht: Der Drache trägt rote Stiefel. Welche Farbe?",[],"rot","Die Farbe wird ausdrücklich genannt."),
("Der Topf ist leer, obwohl der Koch Suppe verspricht. Was wissen wir sicher?",["Der Topf ist leer.","Der Koch lügt immer.","Die Suppe ist schlecht."],1,"Der Text belegt nur, dass der Topf leer ist."),
("Mara kommt gerade vom Schulweg. Es regnet, ihre Schuhe sind nass. Was ist am besten belegt?",["Sie war im Regen.","Sie hat sicher gebadet.","Sie hat ihre Schuhe gewaschen."],1,"Nasse Schuhe und Regen passen zusammen; es bleibt eine Vermutung."),
("Ordne: Der Gnom entdeckt eine Karte, folgt ihr und findet einen Schatz.",["Schatz finden","Karte entdecken","Karte folgen"],"231","Die Karte ist Voraussetzung für den Weg."),
("Die Ente sagt: 'Ich bin die schnellste!' Die Gans gewinnt das Rennen. Was ist belegt?",["Die Gans gewinnt.","Die Ente gewinnt.","Die Ente läuft nie."],1,"Ein Sieg ist belegt; allgemeine Behauptungen nicht."),
],
9:[
("Wie nennt man junge Frösche im Wasser? Tippe das Wort in der Mehrzahl.",[],"Kaulquappen","Kaulquappen entwickeln sich zu Fröschen."),
("Welche zwei sind Pflanzen? Ziffern aufsteigend.",["Eiche","Schnecke","Rose"],"13","Eiche und Rose sind Pflanzen."),
("Was bestäuben viele Bienen beim Sammeln von Nektar?",[],"Blüten","Pollen wird zwischen Blüten übertragen."),
("Ordne die Entwicklung eines Schmetterlings.",["Schmetterling","Raupe","Puppe"],"231","Raupe, Puppe, Schmetterling."),
("Ordne eine Nahrungskette vom Erzeuger zum Räuber.",["Amsel","Blatt","Raupe"],"231","Blatt → Raupe → Amsel."),
("Ein Igel findet im Winter wenig Nahrung. Welche Anpassung hilft?",["Winterschlaf","ständiges Fliegen","mehr Wasser trinken"],1,"Winterschlaf spart Energie."),
("Welche zwei brauchen Tiere zum Leben? Ziffern aufsteigend.",["Wasser","Luft","Plastik"],"12","Wasser und Sauerstoff gehören zu wichtigen Lebensbedingungen."),
("Warum sind viele Blumen bunt?",["Sie sollen nur Menschen gefallen.","Sie können Bestäuber anlocken.","Sie bestehen aus Farbe."],2,"Farbe kann Bestäuber anlocken."),
],
10:[
("Wie heißt festes Wasser?",[],"Eis","Eis ist der feste Aggregatzustand."),
("Ordne: Wasser wird Dampf, Dampf bildet Tröpfchen, Wasser fällt als Regen.",["Regen","Verdunstung","Kondensation"],"231","Verdunstung, Kondensation, Niederschlag."),
("Was erwärmt die Erde hauptsächlich?",[],"Sonne","Die Erde erhält Energie von der Sonne."),
("Welche zwei bestehen aus Wasser? Ziffern aufsteigend.",["Schnee","Sand","Regen"],"13","Schnee und Regen sind Formen von Niederschlag."),
("Wasser verdunstet aus einer Pfütze. Wo bleibt es?",["Es wird zu Luftfeuchte.","Es wird zu Stein.","Es verschwindet aus der Natur."],1,"Wasserdampf gelangt in die Luft."),
("Warum fällt im Winter manchmal Schnee statt Regen?",["Wasser ist kälter und bildet Eiskristalle.","Der Mond zieht Schnee an.","Wolken enthalten dann Salz."],1,"Bei geeigneten kalten Bedingungen entstehen Eiskristalle."),
("Ordne: Wasser wird erwärmt, verdunstet, kondensiert.",["Kondensation","Erwärmung","Verdunstung"],"231","Erwärmung ermöglicht Verdunstung; anschließend kann Wasser kondensieren."),
("Welche Bewegung dauert ungefähr einen Tag?",["Erde um die Sonne","Mond um die Erde","Erde um ihre Achse"],3,"Eine Erdumdrehung dauert ungefähr 24 Stunden."),
],
11:[
("Welche Richtung liegt gegenüber von Osten?",[],"Westen","Ost und West liegen gegenüber."),
("Ordne die vier Himmelsrichtungen im Uhrzeigersinn ab Norden. Tippe die Ziffern.",["Norden","Osten","Süden","Westen"],"1234","Norden, Osten, Süden, Westen."),
("Wie heißt die deutsche Hauptstadt?",[],"Berlin","Berlin ist die Hauptstadt Deutschlands."),
("Welche zwei sind deutsche Bundesländer? Ziffern aufsteigend.",["Hamburg","Paris","Bayern"],"13","Hamburg und Bayern sind Bundesländer."),
("Auf einer Karte: 1 cm = 200 m. Wie viele Meter sind 4 cm? Nur Zahl.",[],"800","4 × 200 = 800 Meter."),
("Du gehst nach Süden und drehst dich nach links. Wohin blickst du?",[],"Osten","Links von Süden liegt Osten."),
("Ordne vom kleineren zum größeren Gebiet.",["Deutschland","Hamburg","Europa"],"213","Hamburg liegt in Deutschland, Deutschland in Europa."),
("Von Norden nach Osten, dann nach Süden: Wie viele Vierteldrehungen im Uhrzeigersinn? Zahl.",[],"2","Nord → Ost → Süd sind zwei Vierteldrehungen."),
],
12:[
("Ordne vom ältesten zum jüngsten Zeitpunkt.",["heute","vor 100 Jahren","vor 10 Jahren"],"231","Vor 100 Jahren, vor 10 Jahren, heute."),
("Welcher Gegenstand kann aus der Vergangenheit stammen?",["ein altes Foto","ein Plan für morgen","ein Zukunftstraum"],1,"Ein Foto kann eine historische Quelle sein."),
("Welche zwei helfen einer fairen Abstimmung? Ziffern aufsteigend.",["gleiche Stimmen","Drohungen","geheime Stimmabgabe"],"13","Gleiche Stimmen und eine geheime Wahl können Fairness fördern."),
("Wie nennt man die geordnete Darstellung von Zeitpunkten?",["Zeitleiste","Landkarte","Rechenbaum"],1,"Eine Zeitleiste ordnet Ereignisse nach Zeit."),
("Ein altes Tagebuch erzählt von einer Reise. Was kann es belegen?",["die Perspektive der schreibenden Person","alles, was damals geschah","die Meinung aller Menschen"],1,"Ein Tagebuch zeigt eine bestimmte Perspektive."),
("Zwei Gruppen berichten unterschiedlich. Was hilft?",["eine Gruppe verbieten","Quellen und Gründe vergleichen","alles für falsch erklären"],2,"Vergleichen hilft, Unterschiede zu verstehen."),
("Ordne die Schritte einer fairen Wahl.",["Stimmen zählen","Vorschläge sammeln","abstimmen"],"231","Erst Vorschläge, dann Abstimmung, zuletzt Auszählung."),
("Welche Aussage ist eine Meinung?",["Hamburg liegt in Deutschland.","Ich finde Hamburg wunderschön.","Hamburg ist ein Bundesland."],2,"Wunderschön ist eine persönliche Bewertung."),
],
13:[
("Welches Bauteil liefert Energie im einfachen virtuellen Stromkreis?",[],"Batterie","Die Batterie stellt elektrische Energie bereit."),
("Welche zwei leiten Strom normalerweise schlecht? Ziffern aufsteigend.",["Kunststoff","Kupfer","trockenes Holz"],"13","Kunststoff und trockenes Holz leiten schlecht."),
("Ordne die Schritte eines Versuchs.",["Ergebnis beobachten","Frage stellen","Versuch durchführen"],"231","Erst Frage, dann Versuch, zuletzt Beobachtung."),
("Womit ziehst du einen Eisennagel an?",[],"Magnet","Eisen kann magnetisch angezogen werden."),
("Eine Versuchspflanze bekommt mehr Wasser. Was muss gleich bleiben?",["Licht und Pflanzenart","die Wassermenge","das Ergebnis"],1,"Damit der Einfluss der Wassermenge vergleichbar bleibt."),
("In einem einfachen Stromkreis fehlt ein geschlossenes Verbindungsstück. Was passiert?",["Lampe leuchtet stärker.","Lampe leuchtet nicht.","Batterie wird zum Magneten."],2,"Der Stromkreis ist unterbrochen."),
("Du prüfst, welches Papier mehr Wasser aufnimmt. Ordne die Schritte.",["Ergebnisse vergleichen","gleich viel Wasser bereitstellen","Papiere testen"],"231","Gleiche Bedingungen, Durchführung, Vergleich."),
("Welche zwei Aussagen über Magnete stimmen? Ziffern aufsteigend.",["Sie können Eisen anziehen.","Sie ziehen jedes Metall an.","Sie können sich abstoßen."],"13","Magnete ziehen manche Metalle an; gleichnamige Pole stoßen sich ab."),
],
14:[
("Write the English word for 'Hund'.",[],"dog","Dog bedeutet Hund."),
("Which two are animals? Ziffern aufsteigend.",["cat","table","duck"],"13","Cat und duck sind Tiere."),
("Bilde einen englischen Satz: Ich habe einen Hund. Tippe die Ziffern.",["a dog","I","have"],"231","I have a dog."),
("Write the English word for 'Milch'.",[],"milk","Milk bedeutet Milch."),
("Put the words in order to form a sentence.",["green","The frog","is"],"231","The frog is green."),
("The owl has a book and a pencil. Which two things? Ziffern aufsteigend.",["book","pencil","apple"],"12","Book und pencil stehen im Satz."),
("Complete: I ... two cats.",[],"have","I have two cats."),
("The fox asks 'Can I have some bread?' Which answer is friendly and fits?",["Yes, here you are.","It is Monday.","I am ten."],1,"Here you are passt, wenn man etwas überreicht."),
],
15:[
("Write the English word for 'rechts'.",[],"right","Right bedeutet rechts."),
("Which two are days of the week? Ziffern aufsteigend.",["Monday","blue","Friday"],"13","Monday und Friday sind Wochentage."),
("Write the English word for 'Schule'.",[],"school","School bedeutet Schule."),
("Bilde einen englischen Satz: Die Ente ist hier.",["here","The duck","is"],"231","The duck is here."),
("Follow: Turn left, go straight, turn right. Tippe die Reihenfolge.",["rechts","links","geradeaus"],"231","Links, geradeaus, rechts."),
("The ball is behind the box. Write the German word for behind.",[],"hinter","Behind heißt hinter."),
("Meet me at six on Friday. Welche zwei Angaben? Ziffern aufsteigend.",["6 Uhr","Freitag","Dienstag"],"12","Six ist sechs, Friday Freitag."),
("Put the words in order.",["the park","Where","is"],"231","Where is the park?"),
],
16:[
("Start (1,1). Zwei Felder nach rechts. Ziel? Schreibe x,y ohne Klammern.",[],"3,1","x steigt zweimal, y bleibt gleich."),
("Ordne die Route: rechts, oben, links. Tippe die Ziffern.",["oben","links","rechts"],"312","Rechts, oben, links."),
("Welche zwei Wege führen vom Start weg? Ziffern aufsteigend.",["rechts","rechts dann links","oben"],"13","Rechts oder oben ändern die Position."),
("Start (2,2). Ein Feld nach unten (y sinkt). Ziel? x,y.",[],"2,1","y sinkt um eins."),
("Start (1,1), Ziel (3,3). Wand (2,1). Welche Route ist möglich?",["rechts, rechts, oben, oben","oben, oben, rechts, rechts","rechts, oben, rechts, oben"],2,"Der Weg über die obere Zeile meidet die Wand."),
("Start (2,2). Rechts, oben, rechts, unten. Ziel? x,y.",[],"4,2","Zweimal rechts und netto kein vertikaler Schritt."),
("Start (1,1), Ziel (2,3). Welche zwei Routen enden dort? Ziffern aufsteigend.",["oben, oben, rechts","rechts, oben, oben","links, oben, oben"],"12","Beide richtigen Wege erhöhen x um 1 und y um 2."),
("Start (3,3). Wand (3,4), Ziel (3,5). Ordne den Umweg.",["links","oben, oben","rechts"],"321","Rechts, zweimal oben, links umgeht die Wand."),
]}
BANK = {f: rows[:4] + EXTRA[f][:4] + rows[4:] + EXTRA[f][4:] for f, rows in BANK.items()}

# Eigene kleine Wortliste, ausschließlich handverlesene Wörter dieser Blüte.
LETTERS="EKARTNS"
# Nur tatsächlich geläufige bzw. belegbare Wörter, keine automatisch erratenen Flexionen.
WORDS="""Akte Akten Arten Aster Astern Arena Ernte Ernten Erste Erster Essen Kante Kanten Karte Karten Kasse Kassen Kater Katern Kasten Kette Ketten Knete Kneten Krane Krater Nase Nasen Natter Nattern Nektar Nester Nest Rasen Rasten Ratte Ratten Reet Rest Reste Retter Retten Rennen Renner Rentner Rente Raster Rate Raten Sekt Sekte Senat Senke Senken Sense Sensen Stern Sterne Sternen Sternkarte Sternkarten Starter Starten Starke Starken Tanne Tannen Tasse Tassen Taste Tasten Taster Taten Tee Tees Teer Test Testen Tester Testet Tante Tanten Tanke Tanken Trasse Trassen""".split()
# Eigene, einzeln ausgewählte Ergänzungen; keine fremde Wortliste.
WORDS += """See Seen Ente Enten nett nette netten netter nettes nee
Kresse erkennen erkennt erkenne erkannt erkannten erraten errate erratet
Terrasse Terrassen ernst ernste ernsten ernster ernstes
erntet erntest ernteten Anker Ankern ankere ankert
renne rennt rennst Renten nennen nenne nennt nennst nannten kannte kannten kennt kennen kenne kennst
knete knetet knetest taste tastet tastest teste testest Testern
rate ratet rannte rannten rette rettest rettet retteten Rettern
esse esst Esser Essern nasse nassen nasser nasses
raste rastet rastest Rastern rase rast
""".split()
WORDS += """Katers Kern Kerne Kernen Kerker Kerkern Kratern Karren karre karrt
Tastern tankt Sekten Senate Senaten senke senkt senkst Nestern
Startern starte startet startest starker starkes starren starre starrt starrst
Staaten Set Sets Tarte Tarten Aren Arenen satte satten satter sattes
teeren teert erst ersten erstes Resten ertasten ertaste ertastet ertastest
erstarren erstarrt erstarrte erstarrten 
""".split()
WORDS = sorted({w.lower() for w in WORDS if len(w)>=3 and 'e' in w.lower() and set(w.upper())<=set(LETTERS)})
# Display one correct spelling, while matching case-insensitively. Ambiguous forms
# use one valid spelling; no assertion that the other interpretation is invalid.
NOUNS=set("""Akte Akten Arten Aster Astern Arena Arenen Ernte Essen Kante Kanten Karte Karten Kasse Kassen Kater Katern Katers Kasten Kette Ketten Knete Krane Kranen Krater Kratern Nase Nasen Natter Nattern Nektar Nester Nestern Nest Rasen Ratte Ratten Reet Rest Reste Resten Retter Rettern Rennen Renner Rentner Rente Renten Raster Rastern Rate Raten Sekt Sekte Sekten Senat Senate Senaten Senke Senken Sense Sensen Stern Sterne Sternen Sternkarte Sternkarten Starter Startern Tanne Tannen Tasse Tassen Taste Tasten Taster Tastern Taten Tee Tees Teer Test Tester Testern Tante Tanten Tanke Tanken Trasse Trassen See Seen Ente Enten Kresse Terrasse Terrassen Anker Ankern Esser Essern Kern Kerne Kernen Kerker Kerkern Karren Staaten Set Sets Tarte Tarten Aren""".lower().split())
WORD_DISPLAY=[w.capitalize() if w in NOUNS else w for w in WORDS]

