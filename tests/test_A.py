import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire
from src.recherche import Index,decouper
from src.bac_a_sable import executer_python,verifier_ast
from src.bac_a_sable.defenses import appeler
class TestRecherche(unittest.TestCase):
    def setUp(self):self.corpus=lire(ROOT/"data/corpus/more_itertools.jsonl")
    def test_unique(self):
        for mode in ["symbole","fenetre"]:
            ps=decouper(self.corpus,mode);self.assertEqual(len(ps),len({p["id"] for p in ps}))
    def test_bm25(self):
        r=Index(decouper(self.corpus)).chercher("more_itertools.windowed fillvalue step")
        self.assertIn("more_itertools.windowed",[x["symbole"] for x in r[:5]])
    def test_fenetre(self):
        self.assertGreater(len(decouper(self.corpus,"fenetre")),len(self.corpus))
class TestSandbox(unittest.TestCase):
    def test_ok(self):self.assertTrue(executer_python("def f(x): return x+1","assert f(2)==3")["ok"])
    def test_assert(self):self.assertFalse(executer_python("def f(x): return x","assert f(2)==3")["ok"])
    def test_timeout(self):self.assertTrue(executer_python("while True: pass",delai=.3)["timeout"])
    def test_sortie(self):self.assertTrue(executer_python("print('a'*30000)",limite_sortie=100)["sortie_limitee"])
    def test_interdits(self):
        for code in ["import os","open('fictif.txt')","print((1).__class__)","import socket"]:
            self.assertTrue(executer_python(code)["bloque"])
    def test_tool_schema(self):self.assertTrue(appeler("hors_scope",{},lambda q: [])["bloque"])
if __name__=="__main__":unittest.main()
