"""Tests unitaires de l'agent (outils + boucle 3 configurations + cohérence --rejouer)."""
import json
import pathlib
import sys
import tempfile
import unittest

from .boucle import CONFIGURATIONS, executer_tache
from .outils import executer_outil, lister_membres, signature

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RACINE))
import evaluer  # noqa: E402


class TestAgent(unittest.TestCase):
    def test_lister_membres(self):
        r = lister_membres(filtre="chunk")
        self.assertTrue(r["ok"])
        self.assertIn("chunked", r["membres"])
        self.assertIn("ichunked", r["membres"])

    def test_signature_existant_et_inexistant(self):
        ok = signature("more_itertools.chunked")
        self.assertTrue(ok["existe"])
        self.assertIn("iterable", ok["signature"])

        ko = signature("more_itertools.flatten_all")
        self.assertFalse(ko["existe"])

    def test_executer_outil_sandbox(self):
        r = executer_outil("executer_python", {"code": "from more_itertools import ilen\nprint(ilen(range(4)))"})
        self.assertTrue(r["ok"])
        self.assertEqual(r["stdout"].strip(), "4")

    def test_trois_configurations_et_coherence_rejouer(self):
        tache = {
            "id": "T09",
            "enonce": "Écrire lots_de(valeurs, n) qui découpe un itérable en lots de n éléments.",
            "tests": "assert lots_de(range(7), 3) == [[0, 1, 2], [3, 4, 5], [6]]\nassert lots_de([], 3) == []",
        }

        def mock_chat(modele, messages, **kwargs):
            if not kwargs.get("tools"):
                return {
                    "role": "assistant",
                    "content": "```python\nfrom more_itertools import chunked\ndef lots_de(valeurs, n):\n    return list(chunked(valeurs, n))\n```",
                }
            # Tour 1 : appelle signature ; Tour 2 : teste dans executer_python ; Tour 3 : réponse finale
            nb_tools = sum(1 for m in messages if m.get("role") == "tool")
            if nb_tools == 0:
                return {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [{"function": {"name": "signature", "arguments": {"symbole": "chunked"}}}],
                }
            if nb_tools == 1:
                return {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [{
                        "function": {
                            "name": "executer_python",
                            "arguments": {"code": "from more_itertools import chunked\nassert list(chunked(range(7), 3)) == [[0,1,2],[3,4,5],[6]]\nprint('OK')"},
                        }
                    }],
                }
            return {
                "role": "assistant",
                "content": "```python\nfrom more_itertools import chunked\ndef lots_de(valeurs, n):\n    return list(chunked(valeurs, n))\n```",
            }

        lignes = [executer_tache(tache, config=cfg, client_chat=mock_chat) for cfg in CONFIGURATIONS]
        self.assertEqual([l["etapes"] for l in lignes], [1, 1, 3])
        self.assertTrue(all(l["reussi"] for l in lignes))

        # Vérifie que `evaluer.py taches --rejouer` est 100 % cohérent avec le champ `reussi`
        with tempfile.TemporaryDirectory() as d:
            ft = pathlib.Path(d) / "taches.jsonl"
            fr = pathlib.Path(d) / "res.jsonl"
            ft.write_text(json.dumps(tache) + "\n", encoding="utf-8")
            fr.write_text("\n".join(json.dumps(l) for l in lignes) + "\n", encoding="utf-8")
            for l in lignes:
                self.assertEqual(evaluer.executer_test(l["code"], tache["tests"], 5), l["reussi"])


if __name__ == "__main__":
    unittest.main()
