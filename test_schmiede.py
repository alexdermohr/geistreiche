"""Structural checks of the genuine empty authoring frames."""
import json
from pathlib import Path
import unittest
import zipfile


class SchmiedeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zip = zipfile.ZipFile(Path(__file__).with_name("Geistreiche.sb3"))
        cls.project = json.loads(cls.zip.read("project.json"))

    def test_leere_native_werke(self):
        names = [f"{n} {c}" for c in ("Blau", "Rot") for n in ("Mein Geist", "Mein Schild", "Mein Stab", "Mein Werk")]
        self.assertEqual([t["name"] for t in self.project["targets"][3:11]], names)
        for t in self.project["targets"][3:11]:
            definitions = [n for n in t["blocks"].values() if n["opcode"] == "procedures_definition"]
            first = next(n for n in definitions if (n["x"], n["y"]) == (24, 132))
            self.assertIsNone(first["next"], t["name"])
            self.assertEqual(len(t["costumes"]), 1)
            c = t["costumes"][0]
            self.assertTrue(c["name"].startswith("Leer"))
            svg = self.zip.read(c["md5ext"])
            self.assertNotIn(b"<path", svg)
            self.assertNotIn(b"<text", svg)
            self.assertNotIn(b"<circle", svg)
            self.assertNotIn(b"<rect", svg)

    def test_anschluss_und_groessenbudget(self):
        self.assertEqual([t["name"] for t in self.project["targets"][1:3]], ["08 Held Blau", "08 Held Rot"])
        self.assertNotIn("Ausrüstung zurück", [t["name"] for t in self.project["targets"]])
        stage = self.project["targets"][0]
        self.assertIn("werk_test", stage["broadcasts"].values())
        self.assertIn("werk_stationieren", stage["broadcasts"].values())
        self.assertLess(self.zip.getinfo("project.json").file_size, 5_000_000)


if __name__ == "__main__":
    unittest.main()
