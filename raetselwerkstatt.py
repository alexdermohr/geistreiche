"""Toms Rätselwerkstatt 0.1: zusätzliche, vor Ort rotierende Leserfragen.

Orts-ID, Originalfrage, Optionen, Lösung (1-basiert), Erklärung.
Die Anfänger- und Handlungsaufgaben bleiben eigenständig.
"""
HUMOR_VARIANTS = [
    (6, 'Der Gnom hüpft auf dem Thron. Welches Wort ist ein Verb?', ['Gnom', 'hüpft', 'der'], 2, '„Hüpft“ ist eine Verbform von „hüpfen“. Sie sagt hier, was der Gnom tut.'),
    (6, 'Die freche Gans schnarcht im Rat. Welches Wort ist ein Adjektiv?', ['freche', 'Gans', 'schnarcht'], 1, 'Adjektive beschreiben, wie etwas ist.'),
    (4, 'Der Gnom sucht seinen Wauwau. Welches Wort gehört richtig aufs Schild?', ['Hunt', 'Hund', 'Hond'], 2, 'Hund: Verlängere zu Hunde, dann hörst du d.'),
    (4, 'Der Frosch ... laut ins Mikrofon. Wähle die richtige Form.', ['kwakt', 'quakt', 'quackt'], 2, 'Quakt gehört zu quaken.'),
    (25, 'Die Eule liefert Pizza bei Mondschein. Welche Tageszeit liegt nahe?', ['mittags', 'nachts', 'morgens'], 2, 'Mondschein ist hier ein Hinweis auf die Nacht.'),
    (25, "König Krümel brüllt: 'Ich bin reich!' Sein Schatzkasten ist leer. Was ist belegt?", ['Er besitzt Gold.', 'Er ist arm.', 'Der Schatzkasten ist leer.'], 3, 'Der leere Schatzkasten steht im Text. Für eine Aussage über den ganzen Besitz fehlen weitere Belege.'),
    (9, 'Brokkolbert will Pflanzen züchten. Was brauchen grüne Pflanzen zum Wachsen?', ['Licht und Wasser', 'nur Sand', 'nur Zucker'], 1, 'Licht und Wasser sind wichtige Voraussetzungen.'),
    (9, 'Drei Tiere wollen in den Säugetierclub. Wer darf hinein?', ['Frosch', 'Igel', 'Amsel'], 2, 'Igel säugen ihre Jungen.'),
    (30, 'Der Gnom bewacht eine Pfütze. Das Wasser verdunstet. Was entsteht?', ['Wasserdampf', 'Eis', 'Sand'], 1, 'Flüssiges Wasser wird gasförmig.'),
    (7, 'Brokkolbert behauptet, er schalte die Nacht an. Was verursacht Tag und Nacht wirklich?', ['Wolken', 'der Mond', 'die Drehung der Erde'], 3, 'Die Erde dreht sich um ihre Achse.'),
    (24, 'Die Gans schaut nach Norden. Wo liegt die entgegengesetzte Himmelsrichtung?', ['Westen', 'Süden', 'Osten'], 2, 'Nord und Süd liegen gegenüber.'),
    (24, 'Du schaust nach Norden. Eine Vierteldrehung nach rechts zur Gans. Wohin schaust du?', ['Westen', 'Osten', 'Süden'], 2, 'Eine Vierteldrehung im Uhrzeigersinn führt von Norden nach Osten.'),
    (13, 'Eine Zeitmaschine ist kaputt. Was kann als historische Quelle helfen?', ['eine erfundene Zukunft', 'ein alter Brief', 'eine Fantasiefigur'], 2, 'Ein alter Brief kann über vergangene Zeiten berichten.'),
    (13, 'Im Gänserat: 12 Kinder sind für ein Spiel, 8 dagegen. Welche Seite hat mehr Stimmen?', ['dagegen', 'dafür', 'Gleichstand'], 2, '12 ist größer als 8. Mehr Kinder sind dafür.'),
    (5, 'Ein Zwerg baut eine Klingel. Welches Material leitet Strom gut?', ['trockenes Holz', 'Kupfer', 'Kunststoff'], 2, 'Kupfer ist ein guter elektrischer Leiter.'),
    (5, 'Der Magnetgnom will seinen Magneten füttern. Welches Material zieht der Magnet an?', ['Eisen', 'Papier', 'Glas'], 1, 'Eisen wird von einem Magneten angezogen.'),
    (20, "A bird says: 'I am an owl!' Was ist das für ein Tier?", ['eine Eule', 'ein Hund', 'eine Ente'], 1, 'Owl bedeutet Eule.'),
    (20, "The fox sighs: 'I am hungry.' What does he need?", ['a pencil', 'food', 'a coat'], 2, '„Hungry“ bedeutet „hungrig“. Der Fuchs braucht etwas zu essen (food).'),
    (23, "The goose shouts: 'Turn left!' Was bedeutet hier 'left'?", ['links', 'rechts', 'geradeaus'], 1, 'Bei „Turn left“ biegst du links ab.'),
    (23, 'The duck has a party under the bridge. The fox is on it. Where is the duck?', ['auf der Brücke', 'unter der Brücke', 'neben der Brücke'], 2, 'Under bedeutet unter. Die Ente ist unter der Brücke.'),
    (18, 'Die Tanzgans geht ein Feld rechts, dann eins links. Wo endet ihr Tanz?', ['rechts vom Start', 'links vom Start', 'am Start'], 3, 'Die Schritte heben sich auf.'),
    (18, 'Gans: Start (1,1), Ziel (3,2). y wächst nach oben. Käsewand (2,1). Welche Route ist frei?', ['rechts, rechts, oben', 'oben, rechts, rechts', 'rechts, oben, rechts'], 2, 'Über (1,2) und (2,2) erreichst du das Ziel, ohne (2,1) zu betreten.'),
]
