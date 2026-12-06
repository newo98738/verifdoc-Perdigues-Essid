"""Lot 3 — Décodage : LLM seul (sans RAG) sur les tâches de code, plusieurs températures, plusieurs essais.

    python scripts/decodage.py                       # 4 températures x 15 tâches x 5 essais -> resultats/decodage.jsonl
    python scripts/decodage.py --essais 1 --temperatures 0 0.8     # essai rapide
    python evaluer.py taches data/taches.jsonl resultats/decodage.jsonl --rejouer --k 5
    python scripts/courbes_decodage.py                # courbes pass@1 / pass@5

Une ligne = un essai (format `taches.jsonl` du kit). `config` = « modèle T=température » : evaluer.py affiche
une ligne de pass@1 / pass@5 par température. Le programme est reprenable : relancé, il saute les essais déjà faits.
La graine vaut le numéro d'essai : à T=0 les 5 essais sont (presque) identiques, ce qui explique pass@5 = pass@1.
"""
import argparse, json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import llm_commun as L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="qwen3:1.7b")
    ap.add_argument("--temperatures", nargs="+", type=float, default=[0.0, 0.4, 0.8, 1.2])
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--taches", default=str(L.RACINE / "data/taches.jsonl"))
    ap.add_argument("--min-taches", type=int, default=15)
    ap.add_argument("--delai-test", type=int, default=10)
    ap.add_argument("--sortie", default=str(L.RACINE / "resultats/decodage.jsonl"))
    a = ap.parse_args()

    L.verifier_environnement()
    taches = L.charger_taches(a.taches, a.min_taches)
    sortie = pathlib.Path(a.sortie)
    sortie.parent.mkdir(exist_ok=True)
    faits = set()
    if sortie.exists():
        for l in open(sortie, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                faits.add((r["tid"], r["config"], r["essai"]))
    total = len(a.temperatures) * len(taches) * a.essais
    n = 0
    with open(sortie, "a", encoding="utf-8") as fh:
        for t in a.temperatures:
            config = f"{a.modele} T={t}"
            for tache in taches:
                for essai in range(a.essais):
                    n += 1
                    if (tache["id"], config, essai) in faits:
                        continue
                    debut = time.time()
                    g = L.generer(a.modele, tache["enonce"], t, seed=essai)
                    code = L.extraire_code(g["texte"])
                    ok = L.evaluer.executer_test(code, tache["tests"], a.delai_test)
                    fh.write(json.dumps({"tid": tache["id"], "config": config, "modele": a.modele, "temperature": t,
                                         "essai": essai, "code": code, "reussi": ok, "etapes": 1,
                                         "latence_s": round(time.time() - debut, 3), "bloque": False,
                                         "tokens_generes": g["tokens"], "debit_tok_s": g["debit"],
                                         "reponse": g["texte"]}, ensure_ascii=False) + "\n")
                    fh.flush()
                    print(f"[{n}/{total}] {config} {tache['id']} essai {essai} -> {'OK' if ok else 'échec'} "
                          f"({time.time() - debut:.1f} s)", flush=True)
    print("terminé :", sortie)


if __name__ == "__main__":
    main()
