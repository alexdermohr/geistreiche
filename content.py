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
("Der Gnom hüpft auf dem Thron. Welches Wort ist ein Verb?",["Gnom","hüpft","der"],2,"„Hüpft“ ist eine Verbform von „hüpfen“. Sie sagt hier, was der Gnom tut."),
("Die freche Gans schnarcht im Rat. Welches Wort ist ein Adjektiv?",["freche","Gans","schnarcht"],1,"Adjektive beschreiben, wie etwas ist."),
("Was ist ein Nomen?",["schnell","laufen","Burg"],3,"Burg benennt etwas und wird großgeschrieben."),
("Was ist die Mehrzahl von Maus?",["Mäuse","Mausen","Mause"],1,"Eine Maus, viele Mäuse."),
("Gestern ... die Ente nach Hause. Ergänze im Präteritum.",["fliegt","flog","fliegen"],2,"„Flog“ ist die Form von „fliegen“ im Präteritum."),
("Der Igel trägt einen Helm. Wer oder was trägt ihn?",["einen Helm","trägt","der Igel"],3,"Auf „Wer trägt den Helm?“ antwortest du „der Igel“. Das ist das Subjekt."),
("Morgen wird der Gnom tanzen. Welche Wörter bilden das Futur?",["wird tanzen","der Gnom","tanzt"],1,"„Wird“ und die Grundform „tanzen“ bilden hier das Futur I."),
("Welche Form passt? Die zwei Gänse ... im Teich.",["schwimmt","schwimmen","schwimme"],2,"Mehrzahl: Die Gänse schwimmen."),
],
7:[
("Der Gnom sucht seinen Wauwau. Welches Wort gehört richtig aufs Schild?",["Hunt","Hund","Hond"],2,"Hund: Verlängere zu Hunde, dann hörst du d."),
("Welches verwandte Wort erklärt das äu in Häuser?",["Haus","Hais","Häus"],1,"Aus dem au in Haus wird in der Mehrzahl äu."),
("Welche Schreibweise stimmt?",["Wasser","Waserr","Waser"],1,"Nach dem kurzen a stehen hier zwei s."),
("Der Frosch ... laut ins Mikrofon. Wähle die richtige Form.",["kwakt","quakt","quackt"],2,"Quakt gehört zu quaken."),
("Welches Wort hilft bei der Schreibung von Hand?",["Hände","Hund","Hahn"],1,"Beim Verlängern hörst du das d."),
("Welches Wort aus derselben Wortfamilie erklärt die Schreibung von Bäume?",["Bein","Baum","Bahn"],2,"Aus dem au in Baum wird in der Mehrzahl äu."),
("Welche Probe hilft bei der Frage, ob man Berg mit g schreibt?",["Berge","Bär","Beere"],1,"Verlängere Berg zu Berge. Vor dem e hörst du das g."),
("Welcher Satz ist richtig geschrieben?",["Der Hase frisst Gras.","der Hase frisst gras.","Der hase frist Gras."],1,"Satzanfang und Nomen groß, frisst mit ss."),
],
8:[
("Die Eule liefert Pizza bei Mondschein. Welche Tageszeit liegt nahe?",["mittags","nachts","morgens"],2,"Mondschein ist hier ein Hinweis auf die Nacht."),
("Mia legt drei Äpfel in den Korb, Ben einen. Wer legt mehr hinein?",["Ben","beide gleich","Mia"],3,"Mia legt drei hinein, Ben nur einen."),
("Die Post liefert den Brief an die Gans. Wer bekommt ihn?",["Gans","Fuchs","beide"],1,"Der Text nennt die Gans als Empfängerin."),
("Der Gnom öffnet sein Fenster, weil es warm ist. Warum?",["Es regnet.","Es ist warm.","Es ist dunkel."],2,"Der Grund steht nach weil."),
("Lina nimmt einen Schirm. Dunkle Wolken ziehen auf. Womit rechnet sie vermutlich?",["Schnee im Zimmer","Regen","Sonnenschein"],2,"Schirm und dunkle Wolken sind Hinweise darauf, dass Lina mit Regen rechnet."),
("König Krümel brüllt: 'Ich bin reich!' Sein Schatzkasten ist leer. Was ist belegt?",["Er besitzt Gold.","Er ist arm.","Der Schatzkasten ist leer."],3,"Der leere Schatzkasten steht im Text. Für eine Aussage über den ganzen Besitz fehlen weitere Belege."),
("Tom liest: 'Der Weg ist gesperrt.' Trotzdem steht das Tor offen. Was gilt?",["Die Sperre beachten.","Das Schild ignorieren.","Jeder Weg ist frei."],1,"Ein offenes Tor hebt die ausgeschilderte Sperre nicht auf."),
("Die Eule sieht ohne Brille schlecht. Ihre Brille ist weg. Warum liest sie das Schild wohl nicht?",["Sie kann es schlecht erkennen.","Sie hat das Schild gelesen.","Sie trägt ihre Brille."],1,"Ohne ihre Brille kann die Eule das Schild vermutlich schlecht erkennen."),
],
9:[
("Brokkolbert will Pflanzen züchten. Was brauchen grüne Pflanzen zum Wachsen?",["Licht und Wasser","nur Sand","nur Zucker"],1,"Licht und Wasser sind wichtige Voraussetzungen."),
("Drei Tiere wollen in den Säugetierclub. Wer darf hinein?",["Frosch","Igel","Amsel"],2,"Igel säugen ihre Jungen."),
("Wo lebt ein Regenwurm häufig?",["in der Luft","im Meer","im feuchten Boden"],3,"Regenwürmer leben im Boden."),
("Was kann aus einer Kaulquappe werden?",["ein Frosch","eine Biene","eine Schnecke"],1,"Bei Fröschen entwickelt sich die Kaulquappe zu einem jungen Frosch."),
("Welche Nahrungskette beginnt mit der Pflanze und zeigt, wer wovon frisst?",["Frosch → Gras → Fliege","Pflanze → Raupe → Vogel","Vogel → Pflanze → Raupe"],2,"Die Raupe frisst Pflanzenteile. Der Vogel frisst die Raupe."),
("Warum haben Enten Schwimmhäute?",["zum Klettern","zum Graben","zum Paddeln"],3,"Die Häute vergrößern die Fläche beim Paddeln."),
("Eine Pflanze steht lange dunkel. Was fehlt ihr zur Fotosynthese?",["Licht","Luftdruck","Bodenfarbe"],1,"Fotosynthese benötigt Lichtenergie."),
("Warum brauchen Bienen Blüten?",["zum Verstecken vor der Sonne","für Nektar und Pollen","für kleine Steine"],2,"Nektar und Pollen dienen ihnen als Nahrung."),
],
10:[
("Der Gnom bewacht eine Pfütze. Das Wasser verdunstet. Was entsteht?",["Wasserdampf","Eis","Sand"],1,"Flüssiges Wasser wird gasförmig."),
("Was kann mit reinem, flüssigem Wasser bei 0 °C passieren?",["es kocht","es kann gefrieren","es wird Salz"],2,"Bei normalem Luftdruck liegt der Gefrierpunkt von reinem Wasser bei 0 °C."),
("Brokkolbert behauptet, er schalte die Nacht an. Was verursacht Tag und Nacht wirklich?",["Wolken","der Mond","die Drehung der Erde"],3,"Die Erde dreht sich um ihre Achse."),
("Woraus bestehen sichtbare Wolken hauptsächlich?",["Wassertröpfchen oder Eiskristallen","Rauch","reinem Wasserdampf"],1,"Winzige Tröpfchen oder Eiskristalle machen Wolken sichtbar."),
("Warum beschlägt ein kaltes Glas außen?",["Wasser läuft aus.","Wasserdampf kondensiert.","Das Glas schmilzt."],2,"Wasserdampf aus der Luft kühlt am Glas ab und bildet Tröpfchen."),
("Welche Folge führt vom Wasser am Boden bis zum nächsten Regen?",["Verdunstung → Wolkenbildung → Regen","Wolkenbildung → Regen → Verdunstung","Regen → Wolkenbildung → Verdunstung"],1,"Wasser verdunstet. Aus Wasserdampf können sich Wolken bilden, aus denen es regnet."),
("Wo ist gerade Tag?",["auf der sonnenabgewandten Seite","überall zugleich","auf der sonnenzugewandten Seite"],3,"Die Sonne beleuchtet eine Seite der Erde."),
("Warum trocknet eine Pfütze meist schneller in warmer Sonne?",["Wasser wird schwerer.","Wasser verdunstet schneller.","Es entsteht Gestein."],2,"Je schneller Wasser verdunstet, desto mehr gelangt in derselben Zeit als Wasserdampf in die Luft."),
],
11:[
("Die Gans schaut nach Norden. Wo liegt die entgegengesetzte Himmelsrichtung?",["Westen","Süden","Osten"],2,"Nord und Süd liegen gegenüber."),
("Wozu dient eine Kartenlegende?",["Sie erklärt Kartenzeichen.","Sie misst Temperatur.","Sie ersetzt den Maßstab."],1,"Eine Legende erklärt die verwendeten Symbole."),
("In welchem Land liegt Hamburg?",["Dänemark","Österreich","Deutschland"],3,"Hamburg ist ein deutsches Bundesland."),
("Welcher Fluss fließt durch Hamburg?",["Elbe","Donau","Rhein"],1,"Die Elbe fließt durch Hamburg."),
("Du schaust nach Norden. Eine Vierteldrehung nach rechts zur Gans. Wohin schaust du?",["Westen","Osten","Süden"],2,"Eine Vierteldrehung im Uhrzeigersinn führt von Norden nach Osten."),
("1 cm auf der Karte entspricht 100 m. Was sind 3 cm?",["30 m","3000 m","300 m"],3,"3 × 100 m = 300 m."),
("Du gehst 2 Felder nach Osten, dann 2 nach Westen. Wo bist du?",["am Start","2 Felder nördlich","4 Felder östlich"],1,"Die beiden Wege heben sich auf."),
("Welche Aussage stimmt?",["Europa ist eine Stadt.","Deutschland liegt in Europa.","Hamburg ist ein Kontinent."],2,"Deutschland ist ein Staat in Europa."),
],
12:[
("Was kommt zeitlich zuerst?",["gestern","morgen","übermorgen"],1,"Gestern liegt vor heute."),
("Eine Zeitmaschine ist kaputt. Was kann als historische Quelle helfen?",["eine erfundene Zukunft","ein alter Brief","eine Fantasiefigur"],2,"Ein alter Brief kann über vergangene Zeiten berichten."),
("Wozu sind gemeinsam vereinbarte Klassenregeln gut?",["um andere zu ärgern","um alle auszuschließen","für ein faires Zusammenleben"],3,"Regeln sollen faires Zusammenleben ermöglichen."),
("Wer soll bei einer fairen Klassenwahl mitentscheiden dürfen?",["alle Kinder der Klasse","nur die Lautesten","nur der Gewinner"],1,"Bei dieser Klassenwahl soll jedes Kind eine Stimme haben."),
("Was kann ein nachweislich echtes Foto von 1900 direkt belegen?",["Details im Bildausschnitt","Gedanken der Menschen im Bild","alle Ereignisse des Jahres"],1,"Ein Foto zeigt einen Ausschnitt. Die sichtbaren Details können Hinweise auf das Leben damals geben."),
("Im Gänserat: 12 Kinder sind für ein Spiel, 8 dagegen. Welche Seite hat mehr Stimmen?",["dagegen","dafür","Gleichstand"],2,"12 ist größer als 8. Mehr Kinder sind dafür."),
("Warum vergleichen wir zwei Berichte über dasselbe Ereignis?",["damit beide gleich werden","weil nur einer lesen darf","um Unterschiede und Blickwinkel zu erkennen"],3,"Berichte können unterschiedliche Perspektiven zeigen."),
("Ein Kind möchte nicht bei einer Aktivität mitmachen. Was ist fair?",["zuhören und eine Lösung suchen","das Kind auslachen","es heimlich bestrafen"],1,"Faire Entscheidungen berücksichtigen Bedürfnisse."),
],
13:[
("Ein Zwerg baut eine Klingel. Welches Material leitet Strom gut?",["trockenes Holz","Kupfer","Kunststoff"],2,"Kupfer ist ein guter elektrischer Leiter."),
("Lampe und Batterie sind in Ordnung. Wann leuchtet die Lampe im einfachen Stromkreis?",["bei geschlossenem Stromkreis","ohne Energiequelle","bei offenem Schalter"],1,"Bei geschlossenem Stromkreis kann Strom von der Batterie durch die Lampe fließen."),
("Wozu dient ein Hebel?",["Wasser färben","Licht speichern","Kraft übertragen"],3,"Ein Hebel kann die nötige Kraft verändern."),
("Der Magnetgnom will seinen Magneten füttern. Welches Material zieht der Magnet an?",["Eisen","Papier","Glas"],1,"Eisen wird von einem Magneten angezogen."),
("Du prüfst, welches Papier mehr Wasser aufnimmt. Was hältst du beim Vergleich gleich?",["die Papiersorte","Papiergröße und Wassermenge","das Messergebnis"],2,"Gleich große Stücke bekommen gleich viel Wasser und gleich viel Zeit. Du änderst die Papiersorte."),
("Eine Lampe leuchtet nicht. Die Batterie ist voll. Was prüfst du zuerst?",["ob der Stromkreis geschlossen ist","ob die Lampe blau ist","ob der Tisch rund ist"],1,"Ein unterbrochener Stromkreis verhindert Stromfluss."),
("Die Last bleibt am selben Ort auf dem Hebel. Wo brauchst du beim Drücken weniger Kraft?",["näher am Drehpunkt","weiter vom Drehpunkt weg","genau am Drehpunkt"],2,"Weiter vom Drehpunkt weg ist der Kraftarm länger. So brauchst du weniger Kraft."),
("Welcher Versuch prüft, ob ein Gegenstand magnetisch angezogen wird?",["ihn wiegen","ihn anmalen","einen Magneten heranhalten"],3,"So lässt sich die Anziehung direkt beobachten."),
],
14:[
("A bird says: 'I am an owl!' Was ist das für ein Tier?",["eine Eule","ein Hund","eine Ente"],1,"Owl bedeutet Eule."),
("How do you say 'Guten Morgen'?",["Good night","Good morning","Goodbye"],2,"Good morning heißt Guten Morgen."),
("What colour is grass usually?",["blue","red","green"],3,"Grass ist Gras, meistens green."),
("Which word means 'Apfel'?",["apple","bread","milk"],1,"Apple bedeutet Apfel."),
("The fox sighs: 'I am hungry.' What does he need?",["a pencil","food","a coat"],2,"„Hungry“ bedeutet „hungrig“. Der Fuchs braucht etwas zu essen (food)."),
("Choose the correct sentence.",["She has a cat.","She have a cat.","She is a cat has."],1,"Bei she heißt es has."),
("The owl asks, 'Can I have some water, please?' What does the owl want?",["a book","a cake","water"],3,"Die Eule bittet um Wasser. „Can I have ...?“ ist eine Bitte."),
("'Two red apples and one green apple, please.' How many apples does the customer want?",["two","three","four"],2,"Two plus one equals three. Bestellt sind drei Äpfel."),
],
15:[
("The goose shouts: 'Turn left!' Was bedeutet hier 'left'?",["links","rechts","geradeaus"],1,"Bei „Turn left“ biegst du links ab."),
("'Where is the book?' 'On the table.' Wo ist das Buch?",["unter dem Tisch","auf dem Tisch","im Schrank"],2,"On the table bedeutet auf dem Tisch."),
("Which day is 'Monday' in German?",["Freitag","Sonntag","Montag"],3,"Monday heißt Montag."),
("'What time is it?' 'It's seven o'clock.' Wie spät ist es?",["7 Uhr","6 Uhr","8 Uhr"],1,"„It's seven o'clock“ bedeutet „Es ist sieben Uhr“."),
("Go straight, then turn right. What is the last action?",["links abbiegen","rechts abbiegen","stehen bleiben"],2,"Turn right bedeutet rechts abbiegen."),
("The school is next to the park. Where is the school?",["neben dem Park","hinter der Burg","unter dem Park"],1,"Next to bedeutet neben."),
("We meet at four on Tuesday. When?",["Montag um vier","Dienstag um zwei","Dienstag um vier"],3,"Tuesday ist Dienstag, four ist vier."),
("The duck has a party under the bridge. The fox is on it. Where is the duck?",["auf der Brücke","unter der Brücke","neben der Brücke"],2,"Under bedeutet unter. Die Ente ist unter der Brücke."),
],
16:[
("Start (2,2). x wächst nach rechts. Ein Feld nach rechts. Wo landest du?",["(3,2)","(2,3)","(1,2)"],1,"Rechts steigt x von 2 auf 3. y bleibt 2."),
("Start (3,3). Ein Feld nach oben (y wird größer). Ziel?",["(4,3)","(3,4)","(3,2)"],2,"Nach oben steigt y um eins."),
("Die Tanzgans geht ein Feld rechts, dann eins links. Wo endet ihr Tanz?",["rechts vom Start","links vom Start","am Start"],3,"Die Schritte heben sich auf."),
("x wächst nach rechts. Welcher Weg führt von (1,1) nach (3,1)?",["rechts, rechts","oben, oben","links, links"],1,"Zwei Schritte nach rechts erhöhen x um 2. y bleibt gleich."),
("Gans: Start (1,1), Ziel (3,2). y wächst nach oben. Käsewand (2,1). Welche Route ist frei?",["rechts, rechts, oben","oben, rechts, rechts","rechts, oben, rechts"],2,"Über (1,2) und (2,2) erreichst du das Ziel, ohne (2,1) zu betreten."),
("Start (2,1), Ziel (2,3). y wächst nach oben. Wand bei (2,2). Welche Route ist der kürzeste freie Umweg?",["rechts, oben, oben, links","oben, oben","rechts, oben, links"],1,"Vier Schritte führen rechts um die Wand. Ein genauso kurzer Umweg führt links herum."),
("Du gehst je ein Feld nach rechts, oben, links, oben. Wie weit liegt das Ziel über dem Start?",["1 Feld","3 Felder","2 Felder"],3,"Die zwei Schritte nach oben bleiben. Rechts und links gleichen sich aus."),
("Start (1,1). x wächst nach rechts. Rechts, oben, rechts, unten. Wo landest du?",["(2,2)","(3,1)","(1,3)"],2,"x steigt zweimal. Ein Schritt nach oben und einer nach unten gleichen sich aus."),
]}

# Je vier zusätzliche Grund- und Transferaufgaben. Zeichenfolgen mit Optionen
# sind explizite Reihenfolge-/Mehrfachaufgaben; ohne Optionen freie Eingaben.
EXTRA = {
6:[
("Ergänze die Verbform im Präsens. Ich ... (laufen).",[],"laufe","Ich laufe, du läufst, er läuft."),
("Tippe die Mehrzahl: ein Kind, viele ...",[],"Kinder","Die Mehrzahl von Kind ist Kinder."),
("Ordne zu: Nomen, Verb, Adjektiv. Tippe die Reihenfolge der Ziffern.",["singen","lustig","Gans"],"312","Gans ist ein Nomen, singen ein Verb, lustig ein Adjektiv."),
("Welche zwei Wörter sind Nomen? Tippe die Ziffern aufsteigend.",["Brot","schnell","Gnom"],"13","Brot und Gnom benennen Dinge oder Lebewesen."),
("Bilde einen Aussagesatz mit dem Subjekt zuerst. Tippe die Ziffern in Satzreihenfolge.",["eine Suppe","Der Koch","rührt"],"231","Der Koch rührt eine Suppe. Auch „Eine Suppe rührt der Koch“ ist ein Aussagesatz. Hier sollte das Subjekt zuerst stehen."),
("Bilde das Präteritum von sein: Gestern ... ich müde.",[],"war","Die Vergangenheitsform heißt ich war."),
("Setze in die Mehrzahl: Der Vogel singt. Die Vögel ...",[],"singen","Das Verb stimmt mit dem Subjekt in der Mehrzahl überein."),
("Bilde eine Ja-Nein-Frage. Setze zuerst das Verb, direkt danach das Subjekt. Tippe die Ziffern.",["der Gnom","schläft","heute"],"213","Schläft der Gnom heute? Auch „Schläft heute der Gnom?“ ist möglich. Hier sollte das Subjekt direkt nach dem Verb stehen."),
],
7:[
("Verlängere: Berg, viele ...",[],"Berge","Berge lässt das g deutlich hören."),
("Ergänze den Satz: Der Fuchs hat einen buschigen ...",["Schwanz","Schwantz","Schwans"],1,"Schwanz wird mit z geschrieben."),
("Tippe das fehlende Wort: ein Haus, zwei ...",[],"Häuser","Au wird zu äu."),
("Welche zwei Wörter sind richtig geschrieben? Ziffern aufsteigend.",["Fahrrad","Schue","Schule"],"13","Fahrrad und Schule sind korrekt. Die Mehrzahl von Schuh schreibt man Schuhe."),
("Schreibe die Grundform von „kälter“.",[],"kalt","Die Grundform „kalt“ hat ein a. In „kälter“ wird es zu ä."),
("Lege das Wort für die Tür eines Hauses. Tippe die Ziffern in Wortreihenfolge.",["aus","H","tür"],"213","Haustür ist aus Haus und Tür zusammengesetzt."),
("Welches Wort hilft beim Unterscheiden von Rad und Rat? Rad → viele ...",[],"Räder","Räder macht das d hörbar."),
("Bei welchen zwei Wörtern fehlt ss? Ziffern aufsteigend.",["Wa_er","Ha_e","Me_er"],"13","In Wasser und Messer steht ss nach dem kurzen Vokal. Hase schreibt man mit einem s."),
],
8:[
("Im Korb liegt eine Birne. Die Gans isst sie. Nenne die Frucht.",[],"Birne","Das Wort „sie“ bezieht sich auf die Birne."),
("Mia wäscht den Apfel, schneidet ihn und isst ihn. Tippe die Ziffern in dieser Reihenfolge.",["essen","waschen","schneiden"],"231","Erst waschen, dann schneiden, danach essen."),
("Der Zug kommt um acht. Die Eule kommt um neun. Wer ist später?",[],"Eule","Neun Uhr ist später als acht Uhr."),
("Im Text steht: Der Drache trägt rote Stiefel. Welche Farbe?",[],"rot","Die Farbe wird ausdrücklich genannt."),
("Der Koch kündigt Suppe an. Der Topf ist leer. Was wissen wir sicher?",["Der Topf ist leer.","Der Koch lügt immer.","Die Suppe ist schlecht."],1,"Im Text steht, dass der Topf leer ist. Ob und wann es Suppe gibt, bleibt offen."),
("Mara kommt vom Schulweg. Es regnet und ihre Schuhe sind nass. Welche Vermutung passt zu diesen Hinweisen?",["Der Regen machte die Schuhe nass.","Die Schuhe sind nass.","Mara war im Schwimmbad."],1,"Sicher ist, dass die Schuhe nass sind. Der Regen ist eine naheliegende Erklärung."),
("Der Gnom entdeckt eine Karte, folgt ihr und findet einen Schatz. Tippe die Ziffern in dieser Reihenfolge.",["Schatz finden","Karte entdecken","Karte folgen"],"231","Erst entdeckt er die Karte, dann folgt er ihr. Schließlich findet er den Schatz."),
("Die Ente sagt: 'Ich bin die schnellste!' Die Gans gewinnt das Rennen. Was ist belegt?",["Die Gans gewinnt dieses Rennen.","Die Ente gewinnt.","Die Ente läuft nie."],1,"Der Text belegt den Sieg in diesem Rennen. Wer sonst schneller ist, bleibt offen."),
],
9:[
("Wie heißen die Larven von Fröschen? Tippe die Mehrzahl.",[],"Kaulquappen","Aus den Kaulquappen entwickeln sich junge Frösche."),
("Welche zwei sind Pflanzen? Ziffern aufsteigend.",["Eiche","Schnecke","Rose"],"13","Eiche und Rose sind Pflanzen."),
("Welche Pflanzenteile bestäuben viele Bienen beim Nektarsammeln? Tippe die Mehrzahl.",[],"Blüten","Bienen können Pollen von einer Blüte zur nächsten tragen."),
("Ordne die Entwicklung ab dem Schlüpfen der Raupe. Tippe die Ziffern.",["Schmetterling","Raupe","Puppe"],"231","Aus dem Ei schlüpft die Raupe. Sie verpuppt sich. Aus der Puppe kommt der erwachsene Schmetterling."),
("Ordne die Nahrungskette ab der Pflanze. Tippe die Ziffern.",["Meise","Eiche","Raupe"],"231","Die Eiche ist der Erzeuger. Die Raupe frisst Eichenblätter, die Meise frisst die Raupe."),
("Ein Igel findet im Winter wenig Nahrung. Welche Anpassung hilft?",["Winterschlaf","ständiges Fliegen","mehr Wasser trinken"],1,"Winterschlaf spart Energie."),
("Welche zwei Dinge braucht ein Igel zum Leben? Ziffern aufsteigend.",["Wasser","Luft","Plastik"],"12","Der Igel braucht Wasser und den Sauerstoff aus der Luft."),
("Warum sind viele Blumen bunt?",["Sie sollen nur Menschen gefallen.","Sie können Bestäuber anlocken.","Sie bestehen aus Farbe."],2,"Farbe kann Bestäuber anlocken."),
],
10:[
("Wie heißt festes Wasser?",[],"Eis","Eis ist der feste Aggregatzustand."),
("Wasser verdunstet, bildet Tröpfchen und fällt als Regen. Tippe die Ziffern in dieser Reihenfolge.",["Regen","Verdunstung","Kondensation"],"231","Bei der Kondensation bilden sich Tröpfchen. Regen ist eine Form von Niederschlag."),
("Was erwärmt die Erde hauptsächlich?",[],"Sonne","Die Erde erhält Energie von der Sonne."),
("Welche zwei bestehen aus Wasser? Ziffern aufsteigend.",["Schnee","Sand","Regen"],"13","Schnee besteht aus Eiskristallen, Regen aus flüssigen Tropfen."),
("Wasser verdunstet aus einer Pfütze. Wo bleibt es?",["Es wird zu Luftfeuchte.","Es wird zu Stein.","Es verschwindet aus der Natur."],1,"Wasserdampf gelangt in die Luft."),
("Warum kommt Niederschlag manchmal als Schnee am Boden an?",["Die Luft ist kalt genug für Schneeflocken.","Der Mond zieht Schnee an.","Wolken enthalten dann Salz."],1,"Schneeflocken entstehen aus Eiskristallen. Bei kalter Luft schmelzen sie auf dem Weg zum Boden kaum."),
("Warmes Wasser verdunstet. Am kalten Deckel bilden sich Tropfen. Tippe die Ziffern ab der Erwärmung.",["Kondensation","Erwärmung","Verdunstung"],"231","Wärme beschleunigt oft die Verdunstung. Beim Abkühlen kann Wasserdampf zu Tröpfchen werden."),
("Welche Bewegung dauert ungefähr einen Tag?",["Erde um die Sonne","Mond um die Erde","Erde um ihre Achse"],3,"Eine Erdumdrehung dauert ungefähr 24 Stunden."),
],
11:[
("Welche Richtung liegt gegenüber von Osten?",[],"Westen","Ost und West liegen gegenüber."),
("Ordne die vier Himmelsrichtungen im Uhrzeigersinn ab Norden. Tippe die Ziffern.",["Westen","Süden","Norden","Osten"],"3421","Norden, Osten, Süden, Westen."),
("Wie heißt die deutsche Hauptstadt?",[],"Berlin","Berlin ist die Hauptstadt Deutschlands."),
("Welche zwei sind deutsche Bundesländer? Ziffern aufsteigend.",["Hamburg","Paris","Bayern"],"13","Hamburg und Bayern sind Bundesländer."),
("Auf einer Karte: 1 cm = 200 m. Wie viele Meter sind 4 cm? Nur Zahl.",[],"800","4 × 200 = 800 Meter."),
("Du blickst nach Süden und machst eine Vierteldrehung nach links. Nenne die neue Himmelsrichtung.",[],"Osten","Eine Vierteldrehung nach links führt von Süden nach Osten."),
("Was liegt worin? Beginne mit dem kleinsten Gebiet. Tippe die Ziffern.",["Deutschland","Hamburg","Europa"],"213","Hamburg liegt in Deutschland, Deutschland in Europa."),
("Von Norden nach Osten, dann nach Süden: Wie viele Vierteldrehungen im Uhrzeigersinn? Zahl.",[],"2","Nord → Ost → Süd sind zwei Vierteldrehungen."),
],
12:[
("Ordne vom ältesten Zeitpunkt bis heute. Tippe die Ziffern.",["heute","vor 100 Jahren","vor 10 Jahren"],"231","Vor 100 Jahren, vor 10 Jahren, heute."),
("Was kann zeigen, wie ein Ort vor 100 Jahren aussah?",["ein Foto von damals","ein Plan für morgen","ein Zukunftstraum"],1,"Ein Foto von damals kann eine historische Quelle für das Aussehen dieses Ortes sein."),
("Welche zwei helfen bei einer fairen Abstimmung? Ziffern aufsteigend.",["eine Stimme pro Kind","Drohungen","geheime Stimmabgabe"],"13","Eine Stimme pro Kind gibt allen gleich viel Einfluss. Bei geheimer Stimmabgabe bleibt die Wahl privat."),
("Wie nennt man die geordnete Darstellung von Zeitpunkten?",["Zeitleiste","Landkarte","Rechenbaum"],1,"Eine Zeitleiste ordnet Ereignisse nach Zeit."),
("Ein altes Tagebuch erzählt von einer Reise. Was kann es belegen?",["die Perspektive der schreibenden Person","alles, was damals geschah","die Meinung aller Menschen"],1,"Ein Tagebuch zeigt eine bestimmte Perspektive."),
("Zwei Gruppen berichten unterschiedlich. Was hilft?",["eine Gruppe verbieten","Quellen und Gründe vergleichen","alles für falsch erklären"],2,"Vergleichen hilft, Unterschiede zu verstehen."),
("Ordne die Schritte der Wahl von den Vorschlägen bis zum Ergebnis. Tippe die Ziffern.",["Stimmen zählen","Vorschläge sammeln","abstimmen"],"231","Erst Vorschläge, dann Abstimmung, zuletzt Auszählung."),
("Welche Aussage ist eine Meinung?",["Hamburg liegt in Deutschland.","Ich finde Hamburg wunderschön.","Hamburg ist ein Bundesland."],2,"Wunderschön ist eine persönliche Bewertung."),
],
13:[
("Welches Bauteil liefert Energie im einfachen virtuellen Stromkreis?",[],"Batterie","Die Batterie stellt elektrische Energie bereit."),
("Welche zwei leiten Strom normalerweise schlecht? Ziffern aufsteigend.",["Kunststoff","Kupfer","trockenes Holz"],"13","Kunststoff und trockenes Holz leiten schlecht."),
("Ordne die Schritte eines Versuchs bis zur Auswertung. Tippe die Ziffern.",["Messwerte vergleichen","Frage stellen","Versuch durchführen"],"231","Erst kommt die Frage. Beim Versuch misst du. Danach wertest du die Messwerte aus."),
("Welches Hilfsmittel zieht einen Eisennagel an?",[],"Magnet","Eisen kann magnetisch angezogen werden."),
("Du prüfst, wie die Wassermenge das Pflanzenwachstum beeinflusst. Welche Bedingungen hältst du gleich?",["Licht und Pflanzenart","die Wassermenge","das Wachstum"],1,"Nimm Pflanzen derselben Art und halte Licht und Erde gleich. Variiere die Wassermenge."),
("Du ziehst ein Kabel im einfachen Stromkreis ab. Was passiert mit der Lampe?",["Lampe leuchtet stärker.","Lampe leuchtet nicht.","Batterie wird zum Magneten."],2,"Das abgezogene Kabel unterbricht den Stromkreis. Durch die Lampe fließt kein Strom."),
("Du prüfst, welches Papier mehr Wasser aufnimmt. Tippe die Ziffern in der Reihenfolge des Versuchs.",["aufgenommene Wassermenge vergleichen","gleich große Stücke vorbereiten","mit gleich viel Wasser gleich lange testen"],"231","Nimm gleich große Stücke, gleich viel Wasser und gleich viel Zeit. Vergleiche dann, wie viel jedes Stück aufgenommen hat."),
("Welche zwei Aussagen über Magnete stimmen? Ziffern aufsteigend.",["Sie können Eisen anziehen.","Sie ziehen jedes Metall an.","Sie können sich abstoßen."],"13","Magnete ziehen manche Metalle an; gleichnamige Pole stoßen sich ab."),
],
14:[
("Write the English word for 'Hund'.",[],"dog","Dog bedeutet Hund."),
("Which two are animals? Ziffern aufsteigend.",["cat","table","duck"],"13","Cat und duck sind Tiere."),
("Bilde einen englischen Satz: Ich habe einen Hund. Tippe die Ziffern.",["a dog","I","have"],"231","I have a dog."),
("Write the English word for 'Milch'.",[],"milk","Milk bedeutet Milch."),
("Begin with 'The frog'. Type the numbers in sentence order.",["green","The frog","is"],"231","The frog is green."),
("The owl has a book and a pencil. Which two things? Ziffern aufsteigend.",["book","pencil","apple"],"12","Book und pencil stehen im Satz."),
("Complete with have or has. I ... two cats.",[],"have","I have two cats. Zu „I“ gehört „have“."),
("The fox asks, 'Can I have some bread?' You give him some. What do you say?",["Yes, here you are.","It is Monday.","I am ten."],1,"„Here you are“ passt beim Überreichen. Es heißt hier „Bitte schön“."),
],
15:[
("Write the English word for 'rechts'.",[],"right","Right bedeutet rechts."),
("Which two are days of the week? Ziffern aufsteigend.",["Monday","blue","Friday"],"13","Monday und Friday sind Wochentage."),
("Write the English word for 'Schule'.",[],"school","School bedeutet Schule."),
("Übersetze „Die Ente ist hier“. Beginne mit „The duck“. Tippe die Ziffern in Satzreihenfolge.",["here","The duck","is"],"231","The duck is here."),
("Turn left, go straight, turn right. Tippe die Ziffern in der Reihenfolge der Anweisungen.",["rechts abbiegen","links abbiegen","geradeaus gehen"],"231","Erst links abbiegen, dann geradeaus gehen, zuletzt rechts abbiegen."),
("The ball is behind the box. Write the German word for behind.",[],"hinter","Behind heißt hinter."),
("Meet me at six on Friday. Welche zwei Angaben? Ziffern aufsteigend.",["6 Uhr","Freitag","Dienstag"],"12","Six ist sechs, Friday Freitag."),
("Make a question starting with 'Where'. Type the numbers in order.",["the park","Where","is"],"231","Where is the park? Auf „Where“ folgt hier „is“."),
],
16:[
("Start (1,1). Zwei Felder nach rechts. Gib das Ziel als x,y ein.",[],"3,1","x steigt von 1 auf 3. y bleibt 1."),
("Ordne die Route: rechts, oben, links. Tippe die Ziffern.",["oben","links","rechts"],"312","Rechts, oben, links."),
("Welche zwei Wege enden auf einem anderen Feld als dem Start? Ziffern aufsteigend.",["rechts","rechts, dann links","oben"],"13","Rechts und oben führen jeweils zu einem Nachbarfeld. Auf rechts und links folgt die Rückkehr zum Start."),
("Start (2,2). Ein Feld nach unten, dabei sinkt y. Gib das Ziel als x,y ein.",[],"2,1","y sinkt von 2 auf 1. x bleibt 2."),
("Start (1,1), Ziel (3,3). y wächst nach oben. Wand bei (2,1). Welche Route erreicht das Ziel?",["rechts, rechts, oben, oben","oben, oben, rechts, rechts","rechts, oben, rechts, oben"],2,"Geh zuerst nach oben. So vermeidest du die Wand direkt rechts vom Start."),
("Start (2,2). Rechts, oben, rechts, unten. Gib das Ziel als x,y ein.",[],"4,2","Zweimal rechts erhöht x um 2. Oben und unten gleichen sich aus."),
("Start (1,1), Ziel (2,3). y wächst nach oben. Welche zwei Wege enden dort? Ziffern aufsteigend.",["oben, oben, rechts","rechts, oben, oben","links, oben, oben"],"12","Beide richtigen Wege erhöhen x um 1 und y um 2. Die Reihenfolge darf hier verschieden sein."),
("Start (3,3), Wand darüber bei (3,4), Ziel (3,5). Ordne den Weg rechts um die Wand. Tippe die Ziffern.",["links","oben, oben","rechts"],"321","Rechts, zweimal oben, links. Auch links herum wäre der Weg frei. Gefragt war der Umweg rechts."),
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

