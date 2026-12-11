"""Ladeumfang des gebauten Projekts im offiziellen Scratch-Editor.

Messung Dezember 2026 (offizieller Webeditor, Headless-Chromium mit
Software-WebGL): Die Ladezeit hängt fast vollständig an Kostümen mit Text.
Dieselben Blöcke mit nur einem Kostüm je Figur laden in etwa 5 s, mit allen
Textkostümen in rund drei Minuten; Text als Pfade war doppelt so langsam.
Deshalb werden nur erreichbare Textkostüme erzeugt und gleichartige Anzeigen
als native Klone geführt, die sich ihre Kostüme teilen.

Liest das kanonische Build-Artefakt; vorher `python3 build.py` ausführen.
"""
import json
import unittest
import zipfile
from pathlib import Path

SB3 = Path(__file__).with_name("Geistreiche.sb3")
# Stand Dezember 2026: 3110 Textbilder, 3366 Kostüme (vorher 4416: gleiche
# Kostümsätze in Geist Antwort 1–3, Ungeist Testzahl 1–3 und Blütenblatt 1–6
# wurden je Figur erneut geladen; Rückmeldetexte sind Sprechblasen statt 624
# Bühnenbilder). Neue Inhalte dürfen wachsen, aber nicht unbemerkt wieder um
# Hunderte Bilder.
TEXT_ASSET_BUDGET = 3450
COSTUME_BUDGET = 3750
# Der Editor lädt jedes Kostüm einzeln, auch wenn dasselbe Bild schon in einer
# anderen Figur steckt. Gleichartige Anzeigen deshalb als Klone führen.
DUPLICATE_COSTUME_BUDGET = 260


class Ladeumfang(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zip = zipfile.ZipFile(SB3)
        cls.project = json.loads(cls.zip.read("project.json"))
        cls.targets = {t["name"]: t for t in cls.project["targets"]}

    def costume_names(self, name):
        return [c["name"] for c in self.targets[name]["costumes"]]

    def test_geistreicher_einstieg_und_modusende(self):
        import xml.etree.ElementTree as ET
        def body(name):
            c = next(c for c in self.targets["Stage"]["costumes"] if c["name"] == name)
            return self.zip.read(c["md5ext"]).decode()
        mode, story = body("Modus"), body("Gegnerwahl")
        # User decision: preserve Antibald\x27s entire introduction, not only keywords.
        import hashlib
        self.assertEqual(hashlib.sha256(story.encode()).hexdigest(),
                         "fd60b61fcd96092905dfc474a4413a8950599ed681e01d9fa2981b502ba8761c")
        self.assertIn("Geistreiche", mode)
        self.assertIn("trotzt der Entgeisterung!", mode)
        self.assertNotIn("stinkwütend", mode)
        self.assertNotIn("drölfmal", mode)
        self.assertIn("Um die Wissenskrone", mode)
        self.assertNotIn("Wissenskrone", story)
        for word in ("stinkwütend", "drölfmal", "dass er nichts weiß", "Überzeugungskünste", "seine Wurzeln", "unsere Stadt einnimmt"):
            self.assertIn(word, story)
        self.assertIn("Erobere die gegnerische Burg", mode)
        self.assertNotIn("16 Runden", mode)
        self.assertNotIn("Burgen bleiben geschützt", mode)
        self.assertNotIn("Antibalds Geschichte", mode)
        self.assertNotIn("Schulmission", self.targets)
        self.assertNotIn("Schulmission", [v[0] for v in self.targets["Stage"]["variables"].values()])
        self.assertNotIn("Schmiede Schule", self.costume_names("Stage"))
        self.assertNotIn("Ende Antibald 3", self.costume_names("Stage"))
        self.assertNotIn("Schulstart", self.costume_names("Stage"))
        self.assertFalse(any(name == "Brief" or name.startswith("Brief ") for name in self.costume_names("Stage")))
        self.assertNotIn("Herausforderung beginnen", self.targets)
        self.assertNotIn("Abbrechen", self.targets)
        for name in ("Ende", *(f"Ende Antibald {i}" for i in (1, 2))):
            self.assertNotIn("Wissenskrone", body(name))
            self.assertNotIn("M210 206L206 172", body(name))
        for i in (1, 2):
            self.assertIn("Wissenskrone", body(f"Ende {i}"))
        self.assertNotIn("Ende 3", self.costume_names("Stage"))
        # No text baseline runs into the difficulty buttons or the card edge.
        rows = list(ET.fromstring(story).iter("{http://www.w3.org/2000/svg}text"))
        self.assertLessEqual(max(float(row.attrib["y"]) for row in rows), 295)
        for name in ("Gegner leicht", "Gegner normal", "Gegner schwer", "Gegner verhext"):
            self.assertEqual(self.targets[name]["y"], -140)
        self.assertIn("Heldenstart Verhext", self.costume_names("Stage"))
        for line in ("Du startest in Morgenfeder.", "0 eigene Lernstätten.", "13 Stätten sind neutral.", "Antibald hat 15 Stätten"):
            self.assertIn(line, body("Heldenstart Verhext"))
        self.assertNotIn("gebannt", body("Heldenstart Verhext"))
        for kind,name in (("WerkGeist","Mein Geist"),("WerkSchild","Mein Schild"),("WerkStab","Mein Stab"),("WerkFrei","Mein Werk")):
            self.assertIn(name+" Blau", body(kind))
            self.assertIn(name+" Rot", body(kind+" Rot"))
            self.assertIn("Kostüme: Pinsel.", body(kind))
            self.assertIn("Aussehen und Bewegung." if kind=="WerkFrei" else "rosa Meine Blöcke", body(kind))
        self.assertIn("Stab im Rätsel", self.targets)
        honey=next(c for c in self.targets["Wortsammlung"]["costumes"] if c["name"]=="F1")
        self.assertIn("1 Honig", self.zip.read(honey["md5ext"]).decode())
        self.assertIn("2_3E", self.costume_names(next(n for n in self.targets if n.startswith("Ort 4 "))))
        self.assertNotIn("Ausruestung", self.costume_names("Stage"))
        self.assertIn("Auf deinem Computer speichern", body("Ende Antibald 2"))

    def test_erklaerungen_haben_eigenen_platz(self):
        import xml.etree.ElementTree as ET
        hud = self.targets["Geist-Code-Rückmeldung"]
        # The opaque feedback strip must not cover the backdrop instructions.
        top = 180 - hud["y"] - 12
        for scene in ("SchmiedeCode", "SchmiedeCodeFrei", "SchmiedeLogik", "SchmiedeMuster"):
            c = next(c for c in self.targets["Stage"]["costumes"] if c["name"] == scene)
            rows = ET.fromstring(self.zip.read(c["md5ext"])).iter("{http://www.w3.org/2000/svg}text")
            for row in rows:
                bottom = float(row.attrib["y"]) + float(row.attrib["font-size"]) * .3
                self.assertLess(bottom, top, (scene, row.text))
        world = self.targets["Weltwandel"]
        # The world-change message and Weiter have separate painted rectangles.
        self.assertLess(180 - world["y"] + 12.5 - 1, 180 - self.targets["Nächster Zug"]["y"] - 20 + 1)

    def test_textbilder_im_budget(self):
        seen, text_assets = set(), 0
        for target in self.project["targets"]:
            for c in target["costumes"]:
                if c["md5ext"] in seen:
                    continue
                seen.add(c["md5ext"])
                if c["dataFormat"] == "svg" and b"<text" in self.zip.read(c["md5ext"]):
                    text_assets += 1
        self.assertLessEqual(text_assets, TEXT_ASSET_BUDGET)
        self.assertLessEqual(sum(len(t["costumes"]) for t in self.project["targets"]), COSTUME_BUDGET)

    def test_projektdatei_unter_scratch_online_grenze(self):
        # Scratch speichert online nur project.json bis 5 MB. Variablen-Reporter
        # stehen deshalb in der nativen Kurzform [12, Name, ID] in den Eingaben.
        # Reserve at least 100 kB for children to add their own native code.
        self.assertLess(self.zip.getinfo("project.json").file_size, 4_900_000)
        for target in self.project["targets"]:
            ops = {b["opcode"] for b in target["blocks"].values() if isinstance(b, dict)}
            self.assertNotIn("data_variable", ops, target["name"])

    def test_rueckmeldung_als_sprechblase(self):
        stage = self.costume_names("Stage")
        for kind in ("Richtig", "Falsch", "Aufloesung"):
            self.assertIn(kind, stage)
            self.assertFalse([n for n in stage if n.startswith(kind + " ")], kind)
        self.assertEqual(self.costume_names("Rückmeldung"), ["Richtig", "Falsch", "Aufloesung"])

    def test_kaum_doppelt_geladene_kostueme(self):
        seen, duplicates = set(), 0
        for target in self.project["targets"]:
            for c in target["costumes"]:
                duplicates += c["md5ext"] in seen
                seen.add(c["md5ext"])
        self.assertLessEqual(duplicates, DUPLICATE_COSTUME_BUDGET)

    def test_gleichartige_anzeigen_sind_klone(self):
        groups = {"Logik Karten": "Kartennr", "Duellbefehle": "Schritt",
                  "Duellrückblick": "Feld", "Wortzeichen": "Zeichen",
                  "Muffinportionen": "Portionsnr", "Muffinduell Korbbesitz": "Korbnr",
                  "Geist Antworten": "Antwortnr", "Ungeist Testzahlen": "Testzahlnr", "Blütenblätter": "Blattnr",
                  "Gansenduell Felder": "Feldnr", "Gansenduell Gänse": "Gansnr",
                  "Gansenduell Briefe": "Briefnr", "Mengen Behälter": "Behälternr",
                  "Zahlenduell Tafeln": "Tafelnr", "Wortduell Teile": "Teilnr", "Naturduell Felder": "Beetnr",
                  "Rundenziffern": "Zifferstelle"}
        for name, local in groups.items():
            target = self.targets[name]
            self.assertEqual([v[0] for v in target["variables"].values()], [local], name)
            ops = [b["opcode"] for b in target["blocks"].values() if isinstance(b, dict)]
            self.assertIn("control_create_clone_of", ops, name)
        for old in ("Logik Karte 1", "Duellbefehl 1", "Duellrückblick Blau 1", "Wortzeichen 1", "Muffinportion 1", "Muffinduell Korbbesitz 1", "Geist Antwort 1", "Ungeist Testzahl 1", "Blütenblatt 1"):
            self.assertNotIn(old, self.targets)

    def test_antwortkarten_nur_fuer_antwortaufgaben(self):
        quiz = {n.split(" ", 1)[1] for n in self.costume_names("Stage") if n.startswith("Aufgabe ")}
        for i in (1, 2, 3):
            cards = {n[1:] for n in self.costume_names("Antwort " + str(i))}
            self.assertEqual(cards, quiz)

    def test_nur_erreichbare_hinweise(self):
        # Die Gansenpost öffnet ausschließlich Aufgabe 8.
        self.assertLessEqual(len(self.costume_names("Gans-Hinweis")), 3)
        self.assertNotIn("Muffin-Hinweis", self.targets)
        self.assertLessEqual(len(self.costume_names("Wortsammlung")), 100)


if __name__ == "__main__":
    unittest.main()
