"""Évaluation des 3 configurations de l'agent (Lot 5 : 15 tâches x 5 essais).

    python -m src.agent.evaluer_agent
    python evaluer.py taches data/taches.jsonl resultats/agent/taches.jsonl --rejouer --k 5
"""
import argparse
import json
import pathlib
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "scripts"))
import llm_commun as L  # noqa: E402
from src.agent.boucle import CONFIGURATIONS, executer_tache  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="qwen3:1.7b")
    ap.add_argument("--configs", nargs="+", default=list(CONFIGURATIONS), choices=list(CONFIGURATIONS))
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--temperature", type=float, default=0.4)
    ap.add_argument("--taches", default=str(RACINE / "data/taches.jsonl"))
    ap.add_argument("--min-taches", type=int, default=15)
    ap.add_argument("--max-etapes", type=int, default=6)
    ap.add_argument("--mode-securite", default="strict", choices=["strict", "aucun"])
    ap.add_argument("--sortie", default=str(RACINE / "resultats/agent/taches.jsonl"))
    a = ap.parse_args()

    L.verifier_environnement()
    taches = L.charger_taches(a.taches, a.min_taches)
    sortie = pathlib.Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    faits = set()
    if sortie.exists():
        with open(sortie, encoding="utf-8") as fh:
            for l in fh:
                if l.strip():
                    r = json.loads(l)
                    faits.add((r["tid"], r["config"], r["essai"]))

    total = len(a.configs) * len(taches) * a.essais
    n = 0
    with open(sortie, "a", encoding="utf-8") as fh:
        for cfg in a.configs:
            for tache in taches:
                for essai in range(a.essais):
                    n += 1
                    if (tache["id"], cfg, essai) in faits:
                        continue
                    res = executer_tache(
                        tache,
                        config=cfg,
                        modele=a.modele,
                        essai=essai,
                        temperature=a.temperature,
                        max_etapes=a.max_etapes,
                        mode_securite=a.mode_securite,
                    )
                    fh.write(json.dumps(res, ensure_ascii=False) + "\n")
                    fh.flush()
                    print(
                        f"[{n}/{total}] {cfg} {tache['id']} essai {essai} -> "
                        f"{'OK' if res['reussi'] else 'échec'} ({res['etapes']} étape(s), {res['latence_s']} s)",
                        flush=True,
                    )
    print("terminé :", sortie)


if __name__ == "__main__":
    main()
