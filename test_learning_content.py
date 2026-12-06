"""Fachliche Regressionen für die kuratierte Bank und optional ihren SB3-Build."""

import itertools
import json
import os
import unittest
import xml.etree.ElementTree as ET
import zipfile

from content import BANK


def question(family, number):
    return BANK[family][number - 1]


def selected_options(family, number):
    _, options, key, _ = question(family, number)
    return [options[int(digit) - 1] for digit in str(key)]


def follow(start, route, wall=None):
    moves = {"rechts": (1, 0), "oben": (0, 1), "links": (-1, 0), "unten": (0, -1)}
    x, y = start
    for step in route.split(", "):
        dx, dy = moves[step]
        x += dx
        y += dy
        if (x, y) == wall:
            return None
    return x, y


class LearningContentTest(unittest.TestCase):
    def test_catalog_keeps_eight_items_per_tier(self):
        self.assertEqual(list(BANK), list(range(6, 17)))
        self.assertEqual([len(rows) for rows in BANK.values()], [16] * 11)

    def test_sentence_order_requests_one_of_the_grammatical_variants(self):
        prompt, _, _, explanation = question(6, 13)
        self.assertIn("Subjekt zuerst", prompt)
        self.assertEqual(selected_options(6, 13), ["Der Koch", "rührt", "eine Suppe"])
        self.assertIn("Eine Suppe rührt der Koch", explanation)

        prompt, _, _, explanation = question(6, 16)
        self.assertIn("Ja-Nein-Frage", prompt)
        self.assertIn("zuerst das Verb, direkt danach das Subjekt", prompt)
        self.assertEqual(selected_options(6, 16), ["schläft", "der Gnom", "heute"])
        self.assertIn("Schläft heute der Gnom?", explanation)

    def test_text_evidence_and_inference_are_different_tasks(self):
        self.assertEqual(selected_options(8, 10), ["Der Schatzkasten ist leer."])
        prompt, options, _, explanation = question(8, 14)
        self.assertIn("Vermutung", prompt)
        self.assertIn("Die Schuhe sind nass.", options)
        self.assertEqual(selected_options(8, 14), ["Der Regen machte die Schuhe nass."])
        self.assertIn("Sicher ist, dass die Schuhe nass sind", explanation)
        self.assertIn("naheliegende Erklärung", explanation)

    def test_science_distinguishes_material_control_and_result(self):
        self.assertEqual(selected_options(9, 13), ["Eiche", "Raupe", "Meise"])
        self.assertEqual(selected_options(10, 10), ["Verdunstung → Wolkenbildung → Regen"])
        self.assertEqual(selected_options(13, 9), ["Papiergröße und Wassermenge"])
        self.assertEqual(selected_options(13, 13), ["Licht und Pflanzenart"])
        self.assertEqual(selected_options(13, 15), [
            "gleich große Stücke vorbereiten",
            "mit gleich viel Wasser gleich lange testen",
            "aufgenommene Wassermenge vergleichen",
        ])

    def test_english_dialogues_have_a_clear_person_and_purpose(self):
        self.assertIn("The owl asks", question(14, 11)[0])
        self.assertEqual(selected_options(14, 11), ["water"])
        self.assertIn("have or has", question(14, 15)[0])
        self.assertEqual(question(14, 15)[2], "have")
        self.assertIn("You give him some", question(14, 16)[0])
        self.assertEqual(selected_options(14, 16), ["Yes, here you are."])
        self.assertEqual(selected_options(15, 13), [
            "links abbiegen", "geradeaus gehen", "rechts abbiegen",
        ])

    def test_compass_uses_clockwise_order_and_quarter_turns(self):
        compass = ["Norden", "Osten", "Süden", "Westen"]
        self.assertEqual(selected_options(11, 6), compass)
        self.assertIn("Vierteldrehung nach rechts", question(11, 9)[0])
        self.assertEqual(selected_options(11, 9), [compass[compass.index("Norden") + 1]])
        self.assertIn("Vierteldrehung nach links", question(11, 14)[0])
        self.assertEqual(question(11, 14)[2], compass[compass.index("Süden") - 1])

    def test_coordinate_keys_and_wall_collisions(self):
        cases = [
            (9, (1, 1), (2, 1), (3, 2), [2]),
            (10, (2, 1), (2, 2), (2, 3), [1]),
            (13, (1, 1), (2, 1), (3, 3), [2]),
            (15, (1, 1), None, (2, 3), [1, 2]),
        ]
        for number, start, wall, goal, expected in cases:
            with self.subTest(number=number):
                _, routes, key, _ = question(16, number)
                valid = [i for i, route in enumerate(routes, 1) if follow(start, route, wall) == goal]
                self.assertEqual(valid, expected)
                self.assertEqual([int(digit) for digit in str(key)], valid)

        for number, start, route in [
            (5, (1, 1), "rechts, rechts"),
            (8, (2, 2), "unten"),
            (14, (2, 2), "rechts, oben, rechts, unten"),
        ]:
            with self.subTest(number=number):
                self.assertEqual(tuple(map(int, question(16, number)[2].split(","))), follow(start, route))

    def test_detour_specifies_a_side_when_both_routes_work(self):
        prompt, pieces, key, explanation = question(16, 16)
        valid = []
        for order in itertools.permutations(range(1, len(pieces) + 1)):
            route = ", ".join(pieces[i - 1] for i in order)
            if follow((3, 3), route, (3, 4)) == (3, 5):
                valid.append("".join(map(str, order)))
        self.assertEqual(valid, ["123", "321"])
        self.assertIn("Weg rechts um die Wand", prompt)
        self.assertIn("links herum wäre der Weg frei", explanation)
        self.assertEqual(key, "321")


class BuiltLearningContentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ.get("GEISTREICHE_LEARNING_SB3")
        if not path:
            raise unittest.SkipTest("Für den Artefakttest GEISTREICHE_LEARNING_SB3 setzen")
        cls.path = path
        with zipfile.ZipFile(path) as archive:
            cls.stage = json.loads(archive.read("project.json"))["targets"][0]
        cls.data = {name: values for name, values in cls.stage["lists"].values()}

    def test_shuffled_choice_keys_still_point_at_the_same_answers(self):
        for family, rows in BANK.items():
            for number, (_, options, key, _) in enumerate(rows, 1):
                if isinstance(key, int):
                    with self.subTest(family=family, number=number):
                        index = (family - 6) * 16 + number - 1
                        actual_key = self.data["FrageLösung"][index]
                        self.assertEqual(self.data[f"Option {actual_key}"][index], options[key - 1])

    def test_existing_answer_variants_and_order_constraints(self):
        examples = {
            (6, 13): ["231"],
            (6, 16): ["213"],
            (7, 7): ["Häuser"],
            (8, 5): ["Birne", "eine Birne", "die Birne"],
            (11, 14): ["Osten", "Ost"],
            (13, 8): ["Magnet", "ein Magnet", "einen Magneten", "der Magnet"],
            (16, 5): ["3,1", "3, 1", "(3,1)", "(3, 1)"],
            (16, 15): ["12", "21"],
            (16, 16): ["321"],
        }
        for (family, number), expected in examples.items():
            with self.subTest(family=family, number=number):
                index = (family - 6) * 16 + number - 1
                self.assertEqual(self.data["FrageAlternativen"][index].split("|"), expected)

    def test_compass_task_renders_its_fourth_option(self):
        costume = next(c for c in self.stage["costumes"] if c["name"] == "F11-6")
        with zipfile.ZipFile(self.path) as archive:
            svg = ET.fromstring(archive.read(costume["md5ext"]))
        labels = [element.text for element in svg.iter("{http://www.w3.org/2000/svg}text")]
        self.assertIn("4", labels)
        self.assertEqual(labels[labels.index("4") + 1], "Osten")
        self.assertEqual(self.data["FrageLösung"][(11 - 6) * 16 + 5], "3421")


if __name__ == "__main__":
    unittest.main()
