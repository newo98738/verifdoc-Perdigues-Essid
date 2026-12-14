"""Génération avec citations et refus.

    python -m src.generation.generer --k 5              # avec RAG, top-5 de la recherche
    python -m src.generation.generer --sans-rag         # LLM seul (comparaison sans / avec RAG)
    python -m src.generation.generer --k 1 3 5 8        # expérience de paramètre : une configuration par valeur de k
    python evaluer.py generation data/questions.jsonl resultats/rag/generation.jsonl --bib more_itertools

Une ligne de generation.jsonl = une réponse (format du kit). `config` = « modèle/recherche/k=… » ou « modèle/sans_rag » (pas de barre verticale : elle casse les tableaux Markdown d'evaluer.py).
`refus` est la valeur déclarée par le modèle (sortie JSON contrainte par un schéma). `exacte` reste à null : elle est
renseignée À LA MAIN par juger.py. Reprenable : les couples (question, configuration) déjà écrits sont sautés.
"""
import argparse, json, pathlib, sys, time
from . import llm, prompt

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent


def lire(chemin):
    return [json.loads(l) for l in open(chemin, encoding="utf-8") if l.strip() and not l.startswith("#")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="qwen3:1.7b")
    ap.add_argument("--questions", default=str(RACINE / "data/questions.jsonl"))
    ap.add_argument("--recherche", default=str(RACINE / "resultats/rag/recherche.jsonl"))
    ap.add_argument("--config-recherche", default=None, help="nom de la configuration de recherche à utiliser")
    ap.add_argument("--k", nargs="+", type=int, default=[5])
    ap.add_argument("--sans-rag", action="store_true")
    ap.add_argument("--sortie", default=str(RACINE / "resultats/rag/generation.jsonl"))
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--max-car", type=int, default=1500, help="longueur maximale d'un passage inséré dans le prompt")
    a = ap.parse_args()

    questions = lire(a.questions)
    plan = []                                              # (config, k, dict qid -> passages)
    if a.sans_rag:
        plan.append((f"{a.modele}/sans_rag", 0, {}))
    else:
        rech = {}
        for r in lire(a.recherche):
            rech.setdefault(r["config"], {})[r["qid"]] = r["passages"]
        cfg = a.config_recherche or (next(iter(rech)) if len(rech) == 1 else None)
        if cfg is None or cfg not in rech:
            sys.exit(f"Précisez --config-recherche parmi : {sorted(rech)}")
        for k in a.k:
            plan.append((f"{a.modele}/{cfg}/k={k}", k, rech[cfg]))

    sortie = pathlib.Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    faits = set()
    if sortie.exists():
        faits = {(r["qid"], r["config"]) for r in lire(sortie)}
    total, n = len(plan) * len(questions), 0
    with open(sortie, "a", encoding="utf-8") as fh:
        for config, k, par_q in plan:
            for q in questions:
                n += 1
                if (q["id"], config) in faits:
                    continue
                passages = par_q.get(q["id"], [])[:k] if k else []
                if k and not passages:
                    print(f"[attention] pas de passages pour {q['id']} ({config})")
                debut = time.time()
                g = llm.chat_json(a.modele, prompt.messages(q["question"], passages, a.max_car), num_ctx=a.num_ctx)
                fh.write(json.dumps({"qid": q["id"], "config": config, "reponse": g["reponse"], "code": g["code"],
                                     "passages_fournis": [{"id": p["id"], "symbole": p.get("symbole")} for p in passages],
                                     "refus": g["refus"], "exacte": None, "latence_s": round(time.time() - debut, 3),
                                     "json_valide": g["json_valide"], "tokens_prompt": g["tokens_prompt"],
                                     "tokens_generes": g["tokens"], "k": k}, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"[{n}/{total}] {config} {q['id']} -> {'REFUS' if g['refus'] else 'réponse'} "
                      f"({time.time() - debut:.1f} s, {g['tokens_prompt']} tokens de prompt)", flush=True)
    print("terminé :", sortie)


if __name__ == "__main__":
    main()
