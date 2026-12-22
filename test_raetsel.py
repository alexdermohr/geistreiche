"""Inhaltliche Regression für die Rätseldaten (ohne SB3-Neubau).

Geprüft wird, was beim Lektorat wiederholt auffiel: Tipps, die die Lösung
verraten oder nichts sagen, doppelte Fragen und Rückmeldungen, die nach
einem Fehler die richtige Antwort zeigen.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path

import entgeisterung
import korrumpierung
import raetselvielfalt
import raetselwerkstatt

GENERIC_HINTS = ("Überlege, welche Antwort", "Suche das Wort nur", "Lies die Wörter.")


def items():
    """(Herkunft, Stätte oder Name, Frage, Optionen, richtig, Rückmeldung, Tipp)."""
    w = raetselwerkstatt
    for name, rows in (("BASE", w.BASE), ("ALT", w.ALT), ("EXTRA", w.EXTRA),
                       ("RIDDLES", raetselvielfalt.RIDDLES), ("REPAIR", korrumpierung.REPAIR_QUIZZES)):
        for row in rows:
            yield (name, *row[:6])
    for row in w.HUMOR_VARIANTS:
        yield ("HUMOR", *row)
    for place, (_damage, task) in entgeisterung.REPAIR_ENCOUNTERS.items():
        yield ("ENTGEISTERUNG", place, *task)


def words(text):
    return set(re.findall(r"\w+", str(text).lower()))


class RaetselInhaltTest(unittest.TestCase):
    def test_kuratierte_reihenfolge(self):
        from raetselwerkstatt import POOL_ORDER, order_pools
        self.assertEqual(len(POOL_ORDER), 30)
        self.assertEqual(sum(map(len, POOL_ORDER)), 167)
        self.assertEqual(POOL_ORDER[2][0], 3)
        self.assertEqual(POOL_ORDER[7][0], 8)
        self.assertEqual(POOL_ORDER[23][0], 217)
        self.assertEqual(POOL_ORDER[24][0], 219)
        from logicals import REPLACEMENTS
        interactive = set(REPLACEMENTS) | {3, 8, 60, 65, 213, 217, 219}
        self.assertEqual(sum(p[0] in interactive for p in POOL_ORDER), 23)
        self.assertTrue(all(any(t in interactive for t in p) for p in POOL_ORDER))
        pool = [list(reversed(p)) for p in POOL_ORDER]
        order_pools(pool)
        self.assertEqual(pool, POOL_ORDER)

    def test_form(self):
        for origin, site, prompt, options, correct, feedback, hint in items():
            with self.subTest(origin=origin, prompt=prompt[:50]):
                self.assertEqual(len(options), 3)
                self.assertEqual(len(set(map(str, options))), 3, "Optionen doppelt")
                self.assertIn(correct, (1, 2, 3))
                self.assertTrue(feedback.strip())
                self.assertTrue(hint.strip())

    def test_tipps_sind_konkret(self):
        for origin, site, prompt, *_rest, hint in items():
            with self.subTest(origin=origin, prompt=prompt[:50]):
                self.assertFalse(any(g in hint for g in GENERIC_HINTS), hint)

    def test_tipp_verraet_keine_loesung(self):
        # Ein Tipp öffnet einen Lösungsweg; er nennt die richtige Option nicht,
        # es sei denn, die Frage selbst nennt sie schon (z. B. Wortartfragen).
        for origin, site, prompt, options, correct, _feedback, hint in items():
            answer = words(options[correct - 1])
            with self.subTest(origin=origin, prompt=prompt[:50]):
                if answer and answer <= words(hint):
                    self.assertTrue(answer <= words(prompt), f"Tipp verrät {options[correct-1]!r}: {hint}")

    def test_keine_doppelten_fragen(self):
        seen = {}
        for origin, site, prompt, *_ in items():
            key = re.sub(r"\W+", " ", prompt.lower()).strip()
            with self.subTest(prompt=prompt[:50]):
                self.assertNotIn(key, seen, f"auch in {seen.get(key)}")
            seen[key] = (origin, site)

    def test_keine_monotonen_loesungen_je_staette(self):
        # Höchstens zwei Aufgaben einer Stätte mit derselben richtigen Antwort
        # (früher viermal „Wasser“ in Stätte 9, dreimal „Osten“ in Stätte 24).
        from collections import Counter
        answers = {}
        for origin, site, _prompt, options, correct, *_ in items():
            if origin != "ENTGEISTERUNG":
                answers.setdefault(site, Counter())[str(options[correct - 1]).lower()] += 1
        for site, counter in answers.items():
            with self.subTest(site=site):
                self.assertLessEqual(counter.most_common(1)[0][1], 2, counter.most_common(3))

    def test_humor_varianten_ohne_doppeltes_thema(self):
        # Diese Paare standen früher doppelt in derselben Stätte.
        prompts = " ".join(p for _s, p, *_ in raetselwerkstatt.HUMOR_VARIANTS)
        for old in ("Tag und Nacht", "Pfütze", "Wauwau", "Klingel"):
            self.assertNotIn(old, prompts)

    def test_fehlerbild_zeigt_tipp_statt_loesung(self):
        source = Path(__file__).with_name("build.py").read_text(encoding="utf-8")
        # Die Rückmeldung spricht der Text der Sprechblase (Figur „Rückmeldung“):
        # beim ersten Fehler der Tipp, erst danach die ausdrückliche Auflösung.
        self.assertIn('"Falsch":"Tipp"', source)
        self.assertIn('return bubble_text("Richtig ist: „"+answer', source)
        self.assertNotIn('"Falsch":"Erklaerung"', source)


    def test_logicals_haben_individuelle_denkhilfen(self):
        from logicals import PUZZLES, REPLACEMENTS, LOGICAL_HELP, help_for
        puzzles = PUZZLES + list(REPLACEMENTS.values()) + korrumpierung.REPAIR_LOGICALS
        self.assertEqual(len(puzzles), 68)
        self.assertEqual(set(LOGICAL_HELP), {p["title"] for p in puzzles})
        for puzzle in puzzles:
            with self.subTest(title=puzzle["title"]):
                hint = help_for(puzzle)
                self.assertGreater(len(hint.split()), 3)
                self.assertNotEqual(hint, "Schau dir den Hinweis noch einmal an.")
        self.assertEqual(len(set(LOGICAL_HELP.values())), len(LOGICAL_HELP))

class AntwortlagenTest(unittest.TestCase):
    """Kinder merken schnell, wenn ein Antwortplatz fast nie stimmt."""

    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(Path(__file__).with_name("Geistreiche.sb3")) as z:
            stage = json.loads(z.read("project.json"))["targets"][0]
        cls.lists = {name: values for name, values in stage["lists"].values()}

    def quizze(self):
        """Tatsächlich gestellte Auswahlfragen (ohne Logicals und Handlungsaufgaben)."""
        handlung = {3, 8, 60, 65}
        return [int(k) for k in self.lists["Aufgabenpool"]
                if int(k) not in handlung and not self.lists["LogikHilfe"][int(k) - 1]]

    def test_loesungen_gleichmaessig_verteilt(self):
        plaetze = [int(self.lists["Loesung"][k - 1]) for k in self.quizze()]
        anteile = [plaetze.count(i) / len(plaetze) for i in (1, 2, 3)]
        self.assertGreater(len(plaetze), 100)
        for anteil in anteile:
            self.assertAlmostEqual(anteil, 1 / 3, delta=0.08, msg=str(anteile))


if __name__ == "__main__":
    unittest.main()