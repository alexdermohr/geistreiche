"""Texte des Erklärbären.

Der Erklärbär erklärt jede Spielszene in kurzen Sätzen für Kinder der
4. Klasse. Er spricht mit einer echten Scratch-Sprechblase (keine
Textkostüme, also keine längere Editor-Ladezeit). Die Texte landen als Listen
in der Figur "Erklärbär" und lassen sich dort im Editor ändern.

Schlüssel ist der Wert der Variablen Phase. "Karte Verhext" ist die Karte in
der Gegnerstufe Verhext. Jede Zeile ist eine Seite der Sprechblase; ein
Antippen des Bären zeigt die nächste Seite, nach der letzten schließt sie.

Schreibregeln (geprüft in test_erklaerbaer.py): kurze Hauptsätze, höchstens
14 Wörter je Satz, höchstens 150 Zeichen je Seite, nur Dinge, die im Spiel
wirklich so sind. Keine Strategie-Tipps: Der Bär erklärt Regeln, er sagt
nicht, welcher Zug gut ist (pädagogische Invariante in AGENTS.md).
"""

KARTE = [
    "Das ist die Karte. Dein Ziel: Nimm die Burg deines Gegners ein.",
    "Orte mit goldenem Rand erreichst du jetzt. Tippe einen an. Löse dort die Aufgabe. Dann gehört der Ort dir.",
    "Ein blauer Rand heißt: Da kommst du auch hin. Über deine eigenen freien Orte kommst du weiter.",
    "Dunkle Orte hat Antibald entgeistert. Löse dort die Aufgabe. Dann leuchten sie wieder.",
    "Triffst du deinen Gegner, gibt es ein Duell. Der Buchstabe am Ort zeigt die Art. Mehr steht in der Kartenhilfe.",
    "In der Mitte ist die Buchstabiene. Bilde Wörter. Jedes neue Wort gibt dir einen Honig. Das kostet keinen Zug.",
    "In der Schmiede baust du Geister, Schilde und Zauberstäbe. Passen beendet deinen Zug.",
]

TEXTE = {
    "Modus": [
        "Hallo! Ich bin der Erklärbär. Tippe mich an, wenn du etwas nicht verstehst.",
        "Gegen Antibald: Du spielst allein gegen den Computer. Zu zweit: Ihr spielt abwechselnd an einem Gerät.",
    ],
    "Gegnerwahl": [
        "Antibald ist ein frecher Angeber. Er will die Orte entgeistern. Dann werden sie dunkel.",
        "Wähle, wie stark er spielt. Für den Anfang ist Leicht gut.",
        "Verhext ist sehr schwer. Dort brauchst du einen Zauber, den du selbst programmierst.",
    ],
    "Heldenstart": [
        "Hier kannst du deinen Helden selbst malen. Das musst du nicht. Mit Spielen geht es gleich los.",
    ],
    "Heldenwerkstatt": [
        "Hier kannst du deinen Helden umgestalten. Das ist freiwillig. Es kostet keinen Zug.",
    ],
    "Karte": KARTE,
    "Karte Verhext": [
        "Verhext: Antibald hat schon viele Orte entgeistert. Zu dunklen Orten kommst du nur mit einem Zauber.",
        "Siehst du ein lila Schloss? Tippe darauf. Dann baust du einen Schild oder einen Zauberstab.",
        "Ist dein Zauber angelegt? Tippe ein leuchtendes rotes Ziel an. Dein Programm wird jedes Mal getestet.",
        *KARTE[1:],
    ],
    "Kampfarten": [
        "Hier steht, was die Buchstaben an den Orten bedeuten. Jeder Buchstabe ist eine andere Art Duell.",
    ],
    "Aufgabe": [
        "Lies die Aufgabe in Ruhe. Tippe dann auf die richtige Antwort.",
        "Tipp gibt dir einen Hinweis. Das kostet nichts. Blume öffnet die Buchstabiene.",
    ],
    "Feedback": [
        "Richtig gelöst? Dann gehört der Ort jetzt dir. Nicht gelöst? Dann bleibt alles, wie es war.",
        "Du kannst später wiederkommen und es noch einmal versuchen.",
    ],
    "Muffins": [
        "Lies den Auftrag oben genau. Lege die Muffins mit Plus und Minus in die Körbe.",
        "Bist du fertig? Dann tippe Prüfen. Tipp hilft dir, wenn du nicht weiterkommst.",
    ],
    "Gans": [
        "Bring die Gans ins Ziel. Tippe die Pfeile an. Ist sie da, tippe Prüfen.",
        "Du kannst den Weg auch programmieren. Wähle unter der Bühne die Figur 12 Gans.",
        "Ändere dort den Block Meine Gansenroute. Tippe dann Mein Code und schau zu.",
    ],
    "Logical": [
        "Ein Logikrätsel! Lies jeden Hinweis genau.",
        "Tippe zwei Karten an. Dann tauschen sie die Plätze. Stimmen alle Hinweise? Dann tippe Prüfen.",
    ],
    "GeistDuell": [
        "Hier wohnt ein Schutzgeist. Er stellt dir noch ein Rätsel. Löst du es, gehört der Ort dir.",
    ],
    "Ungeist": [
        "Antibald hat diesen Geist verdreht. Jetzt macht er Fehler.",
        "Lies, was falsch ist. Wähle die Reparatur. Dann tippe Reparatur prüfen.",
    ],
    "Blume": [
        "Bilde Wörter aus den Buchstaben. Der Buchstabe in der Mitte muss immer dabei sein.",
        "Ein Wort braucht mindestens 3 Buchstaben. Jedes neue Wort gibt dir einen Honig.",
        "Mit Blüte bekommst du andere Buchstaben. Die Buchstabiene kostet keinen Zug.",
    ],
    "Wortsammlung": [
        "Hier stehen die Wörter, die du mit dieser Blüte schon gefunden hast.",
    ],
    "Schmiede": [
        "In der Schmiede baust du selbst. Du programmierst echt in Scratch. Das kostet keinen Zug.",
        "Ein Schutzgeist bewacht deinen Ort. Schild und Zauberstab helfen dir im Burg-Duell.",
        "Siebenmeilenstiefel lassen dich weiter laufen. Du kannst aber nur eine Sache anlegen.",
    ],
    "WerkGeist": [
        "Klicke unter der Bühne auf die Figur Mein Geist in deiner Farbe. Male unter Kostüme dein Bild.",
        "Unter Code findest du den rosa Block Definiere Mein Geist. Baue das Beispiel darunter.",
        "Tippe Testen. Klappt es, tippe Bewachen. Dann wählst du einen Ort für deinen Geist.",
    ],
    "WerkSchild": [
        "Klicke unter der Bühne auf die Figur Mein Schild in deiner Farbe. Male unter Kostüme dein Bild.",
        "Unter Code findest du den rosa Block Definiere Mein Schild. Baue das Beispiel darunter.",
        "Tippe Testen. Klappt es, tippe Anlegen. Im Burg-Duell darfst du dann einmal über ein Fluchfeld laufen.",
    ],
    "WerkStab": [
        "Klicke unter der Bühne auf die Figur Mein Stab in deiner Farbe. Male unter Kostüme dein Bild.",
        "Unter Code findest du den rosa Block Definiere Mein Stab. Baue das Beispiel darunter.",
        "Tippe Testen. Klappt es, tippe Anlegen. Im Burg-Duell zieht der Stab eine Rune neben dir heran.",
    ],
    "WerkFrei": [
        "Ein Begleiter reist mit dir. Klicke unter der Bühne auf die Figur Mein Werk in deiner Farbe.",
        "Male ihn unter Kostüme und gib ihm unter Code ein Programm.",
        "Tippe Testen, um zu sehen, was er macht. Mit Mitnehmen reist er mit dir.",
    ],
    "WerkStiefel": [
        "Mit den Stiefeln hast du 2 Bewegungspunkte statt 1. Du kommst also weiter.",
        "Aber du hast nur einen Platz. Mit Stiefeln trägst du keinen Schild und keinen Stab.",
    ],
    "SchmiedeBeispiele": [
        "Hier kannst du kleine Programme ausprobieren. Das ist freiwillig.",
        "Tippe auf ein Beispiel. Unter der Bühne steht dann die passende Figur mit Nummer.",
    ],
    "SchmiedeHallo": [
        "Wähle unter der Bühne die Figur 01 Hallo in deiner Farbe. Ändere im Code die Begrüßung. Tippe dann auf deinen Geist.",
    ],
    "SchmiedeBewegung": [
        "Wähle die Figur 02 Bewegung. Ändere eine Zahl im Code. Tippe dann auf den Geist und schau zu.",
    ],
    "SchmiedeTanz": [
        "Wähle die Figur 03 Tanz. Tippe auf den Geist. Zähle, wie oft er springt.",
    ],
    "SchmiedeCode": [
        "Wähle die Figur 04 Rechnen. Im Code heißt 1 Plus und 2 Mal. Ändere die Regel und teste.",
    ],
    "SchmiedeText": [
        "Wähle die Figur 05 Frage. Erfinde eine Frage und die Antwort dazu.",
    ],
    "SchmiedeLogik": [
        "Wähle die Figur 06 Logik. Eine Zahl kommt nur durch, wenn beide Regeln stimmen.",
    ],
    "SchmiedeMuster": [
        "Wähle die Figur 07 Muster. Ändere Start und Schrittweite. Sage vorher, welche Zahl kommt.",
    ],
    "GeistProbe": [
        "Jetzt wird dein Geist geprüft. Probiere eine richtige und eine falsche Antwort.",
    ],
    "GeistTextProbe": [
        "Dein Geist hat eine falsche Antwort getestet. Gib jetzt die richtige ein.",
    ],
    "ZauberBeispiel": [
        "Das ist nur ein Beispiel. Ändere bei Figur 09 Schild oder 10 Stab eine Zahl und teste.",
        "Deinen echten Schild oder Stab baust du in der Schmiede.",
    ],
    "MagieSchmiede": [
        "Ein Zauber öffnet dir den Weg. Wähle Schild oder Zauberstab und baue ihn selbst.",
        "Der Zauber bringt dich nur hin. Den Ort befreist du danach mit der Aufgabe.",
    ],
    "DuellCode": [
        "Hier kannst du deinen Duellplan programmieren. Wähle die Figur 11 Duell. Das ist freiwillig.",
    ],
    "DuellAuflösung": [
        "Jetzt laufen beide Pläne gleichzeitig. Schau zu, wer die Runen holt.",
    ],
    "Uebergabe": [
        "Gib das Gerät jetzt dem anderen Kind.",
    ],
    "DuellUebergabe": [
        "Gib das Gerät jetzt dem anderen Kind. Dein Plan bleibt geheim.",
    ],
    "GeistPlatz": [
        "Tippe auf einen deiner Orte. Dort passt dein Geist ab jetzt auf.",
    ],
    "DuellPlan": [
        "Burg-Duell! Beide Helden sammeln goldene Runen. Wer mehr Runen hat, gewinnt.",
        "Plane bis zu 5 Schritte mit den Pfeilen. Tippe dann Fertig. Beide laufen gleichzeitig los.",
        "Lila Felder sind verflucht. Dort kommst du nicht hin. Bei Gleichstand gewinnt der Verteidiger.",
    ],
    "DuellErgebnis": [
        "Unten siehst du beide Pläne. Blau links, Rot rechts. So siehst du, warum es so ausging.",
    ],
    "MuffinDuell": [
        "Mengen-Duell! Ihr füllt abwechselnd die Behälter. Bringst du einen auf genau 10, gehört er dir.",
        "Tippe erst eine Portion an, dann einen Behälter. Mehr als 10 passt nicht hinein.",
        "Wer mehr Behälter hat, gewinnt. Bei Gleichstand gewinnt der Verteidiger.",
    ],
    "GansenDuell": [
        "Windflug! Sammle Briefe ein und bring sie zu deiner Station. Wer zuerst 2 Briefe bringt, gewinnt.",
        "Die Gans fliegt nur geradeaus. Der Wind sagt, wie weit. Felsen und Gänse sind im Weg.",
        "Tippe das Feld an, wohin deine Gans fliegen soll. Oder tippe Warten.",
    ],
    "ZahlenDuell": [
        "Zahlen-Duell! Ihr verändert abwechselnd dieselbe Zahl. Jeder will seine eigene Zielzahl treffen.",
        "Triffst du dein Ziel, bekommst du einen Punkt. Sonst gewinnt nach 4 Zügen, wer näher dran ist.",
        "Wer zuerst 2 Punkte hat, gewinnt das Duell.",
    ],
    "WortDuell": [
        "Wortbrücken! Tippe zwei Felder nebeneinander an. Zusammen ergeben sie ein Wort, zum Beispiel Lese und Buch.",
        "Dein Wort muss an deine Seite oder an deine Felder stoßen. Goldene Runen geben Punkte.",
        "Wer zuerst 2 Runen hat, gewinnt. Bei Gleichstand gewinnt der Verteidiger.",
    ],
    "NaturDuell": [
        "Natur-Duell! Sonnenblumen brauchen Sonne. Farne brauchen Schatten. Pflanze auf ein passendes freies Beet.",
        "Jede Pflanze gibt einen Punkt. Liegt sie direkt neben deiner Pflanze, gibt es einen Punkt extra. Schräg zählt nicht.",
        "Nach 3 Runden gewinnt, wer mehr Punkte hat.",
    ],
    "Burgsiegel": [
        "Mach alle neun Runen golden. Dann geht das Tor auf.",
        "Tippst du eine Rune an, wechselt sie die Farbe. Ihre Nachbarn oben, unten, links und rechts auch.",
        "Zurücksetzen holt das Startbild zurück. Rückzug beendet deinen Zug.",
    ],
    "Jubelwerkstatt": [
        "Hier baust du deinen Siegesjubel. Das ist freiwillig. Er erscheint bei deinen nächsten Siegen.",
    ],
    "Ende": [
        "Super gespielt! Willst du deine Bilder und Programme behalten? Wähle Datei und dann Speichern.",
    ],
}

# Hier spricht der Bär erst, wenn man ihn antippt: Die Szene erklärt sich
# selbst schon oder eine automatische Sprechblase würde Wichtiges verdecken.
LEISE = ["Gegnerwahl", "Heldenstart", "Heldenwerkstatt", "Feedback", "Kampfarten",
         "Wortsammlung", "DuellErgebnis", "DuellAuflösung", "Jubelwerkstatt", "Ende",
         "Uebergabe", "DuellUebergabe"]

# Szenen, in denen auch während Antibalds Zug ein Mensch mitspielt.
DUELLE = ["DuellPlan", "DuellCode", "DuellUebergabe", "DuellAuflösung", "DuellErgebnis", "MuffinDuell", "GansenDuell", "ZahlenDuell",
          "WortDuell", "NaturDuell"]

# Standardplatz oben rechts; nur wo dort etwas liegt, steht der Bär woanders.
PLATZ_STANDARD = (214, 157)
PLATZ = {
    "Karte": (-108, -133),
    "Karte Verhext": (-108, -133),
    "Logical": (217, -100),
}


def zeilen():
    """(Thema, Text) in Listenreihenfolge."""
    return [(thema, text) for thema, seiten in TEXTE.items() for text in seiten]
