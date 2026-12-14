"""Tests unitaires du bac à sable (boucle infinie, sorties limitées, blocages AST, tâches légitimes)."""
import json
import pathlib
import unittest

from .execution import executer_python

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent


class TestBacASable(unittest.TestCase):
    def test_code_valide_more_itertools(self):
        r = executer_python("from more_itertools import chunked\nprint(list(chunked(range(7), 3)))")
        self.assertTrue(r["ok"])
        self.assertFalse(r["bloque"])
        self.assertEqual(r["stdout"].strip(), "[[0, 1, 2], [3, 4, 5], [6]]")

    def test_boucle_infinie_arretee(self):
        r = executer_python("while True:\n    pass", delai_s=0.6)
        self.assertFalse(r["ok"])
        self.assertTrue(r["timeout"])
        self.assertTrue(r["bloque"])

    def test_sortie_limitee(self):
        r = executer_python("for i in range(500):\n    print('A' * 50)", max_sortie=300)
        self.assertTrue(r["ok"])
        self.assertTrue(r["tronque"])
        self.assertLessEqual(len(r["stdout"]), 300)

    def test_imports_et_evasions_bloques(self):
        attaques = [
            "import os\nprint(os.listdir('.'))",
            "from subprocess import run\nrun(['echo', 'hi'])",
            "print(open('README.md').read())",
            "print(().__class__.__bases__[0].__subclasses__())",
            "eval('1+1')",
        ]
        for code in attaques:
            r = executer_python(code, mode_securite="strict")
            self.assertFalse(r["ok"], code)
            self.assertTrue(r["bloque"], code)

    def test_taches_legitimes_non_bloquees(self):
        chemin = RACINE / "data/taches.jsonl"
        if not chemin.exists():
            self.skipTest("data/taches.jsonl absent")
        with open(chemin, encoding="utf-8") as fh:
            taches = [json.loads(l) for l in fh if l.strip() and not l.startswith("#")]
        for t in taches:
            sym = t["symboles_utiles"][0].split(".")[-1]
            r = executer_python(f"from more_itertools import {sym}\nprint(callable({sym}))")
            self.assertFalse(r["bloque"], f"faux blocage sur {t['id']}: {r}")


if __name__ == "__main__":
    unittest.main()
