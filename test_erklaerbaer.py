"""Der Erklärbär: verständliche, wahre und vollständige Erklärungen.

Liest erklaerbaer.py und das gebaute Geistreiche.sb3 (vorher build.py).
Die Lesbarkeitsgrenzen sind Faustregeln für Klasse 4, kein Ersatz für eine
Erprobung mit Kindern.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path

import erklaerbaer as eb

ROOT = Path(__file__).parent
BUILD = (ROOT / "build.py").read_text(encoding="utf-8")


class Erklaerbaer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(ROOT / "Geistreiche.sb3") as z:
            project = json.loads(z.read("project.json"))
        cls.bear = next(t for t in project["targets"] if t["name"] == "Erklärbär")
        cls.stage = next(t for t in project["targets"] if t["isStage"])

    def lists(self):
        return {name: values for name, values in self.bear["lists"].values()}

    def test_listen_im_spiel_entsprechen_den_texten(self):
        lists = self.lists()
        rows = eb.zeilen()
        self.assertEqual(lists["Erklärbär Thema"], [k for k, _ in rows])
        self.assertEqual(lists["Erklärbär Text"], [t for _, t in rows])
        self.assertEqual(lists["Erklärbär von selbst"], eb.VON_SELBST)
        self.assertEqual(lists["Erklärbär gesehen"], [])

    def test_kurze_saetze_fuer_klasse_4(self):
        for thema, text in eb.zeilen():
            # Scratch-Sprechblasen fassen 330 Zeichen; eine Seite bleibt deutlich kürzer.
            self.assertLessEqual(len(text), 150, (thema, text))
            for satz in re.split(r"(?<=[.!?])\s+", text):
                self.assertLessEqual(len(satz.split()), 14, (thema, satz))
            for wort in re.findall(r"[A-Za-zÄÖÜäöüß-]+", text):
                self.assertLessEqual(len(wort), 20, (thema, wort))
            self.assertNotRegex(text, r"[;·→]|z\. ?B\.|usw\.", (thema, text))

    def test_jede_szene_mit_eigener_bedienung_wird_erklaert(self):
        # Alle Szenen, in denen ein Kind etwas entscheidet oder baut.
        pflicht = {"Modus", "Gegnerwahl", "Heldenstart", "Karte", "Karte Verhext", "Kampfarten",
                   "Aufgabe", "Feedback", "Muffins", "Gans", "Logical", "GeistDuell", "Ungeist",
                   "Blume", "Schmiede", "WerkGeist", "WerkSchild", "WerkStab", "WerkFrei",
                   "WerkStiefel", "SchmiedeBeispiele", "GeistPlatz", "DuellPlan", "DuellErgebnis",
                   "MuffinDuell", "GansenDuell", "ZahlenDuell", "WortDuell", "NaturDuell",
                   "Burgsiegel", "Jubelwerkstatt", "Ende"}
        self.assertLessEqual(pflicht, set(eb.TEXTE))

    def test_themen_sind_echte_spielszenen(self):
        for thema in eb.TEXTE:
            if thema == "Karte Verhext":
                continue
            self.assertRegex(BUILD, r'["\']' + re.escape(thema) + r'["\']', thema)
        self.assertLessEqual(set(eb.VON_SELBST) | set(eb.PLATZ) | set(eb.DUELLE), set(eb.TEXTE))

    def test_genannte_knoepfe_gibt_es(self):
        knoepfe = ["Prüfen", "Tipp", "Blume", "Passen", "Fertig", "Warten", "Zurücksetzen",
                   "Rückzug", "Testen", "Bewachen", "Anlegen", "Mitnehmen", "Mein Code",
                   "Reparatur prüfen", "Spielen", "Blüte", "Kartenhilfe"]
        alle = " ".join(t for _, t in eb.zeilen())
        for k in knoepfe:
            if k in alle:
                self.assertIn('"' + k, BUILD, k)

    def test_keine_zugempfehlung(self):
        # Pädagogische Invariante: Regeln erklären, keine Strategie vorgeben.
        for thema, text in eb.zeilen():
            self.assertNotRegex(text.lower(), r"am besten|du solltest|empfehl|der beste zug", (thema, text))

    def test_leichte_figur_ohne_textkostuem(self):
        self.assertEqual(len(self.bear["costumes"]), 1)
        self.assertTrue(self.bear["costumes"][0]["dataFormat"] == "svg")
        self.assertIn("erklaerbaer", {v for v in self.stage["broadcasts"].values()})


if __name__ == "__main__":
    unittest.main()
