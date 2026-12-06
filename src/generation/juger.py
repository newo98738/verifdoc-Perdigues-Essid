"""Jugement MANUEL de l'exactitude : renseigne le champ `exacte` (true / false) de generation.jsonl.

    python -m src.generation.juger                       # 20 questions, toutes les configurations
    python -m src.generation.juger --configs sans_rag k=5  # seulement les configurations dont le nom contient ces mots

Le même échantillon de 20 questions (stratifié par type, graine fixe) est jugé pour chaque configuration : les configurations
restent comparables. Critère : la réponse est-elle correcte par rapport à `reponse_attendue` et à la docstring, sans API
inventée ? Pour une question « inexistant », elle est exacte si elle refuse ET n'invente aucune fonction ni option.
Reprenable : les réponses déjà jugées sont sautées (--refaire pour les rejuger).
"""
import argparse, json, pathlib, random, os
from collections import defaultdict

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent


def echantillon(questions, n, graine):
    par_type = defaultdict(list)
    for q in sorted(questions, key=lambda q: q["id"]):
        par_type[q.get("type", "?")].append(q)
    rnd = random.Random(graine)
    for v in par_type.values():
        rnd.shuffle(v)
    choisis, types = [], sorted(par_type)
    while len(choisis) < n and any(par_type.values()):
        for t in types:
            if par_type[t] and len(choisis) < n:
                choisis.append(par_type[t].pop())
    return [q["id"] for q in sorted(choisis, key=lambda q: q["id"])]


def sauver(chemin, lignes):
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        for l in lignes:
            fh.write(json.dumps(l, ensure_ascii=False) + "\n")
    os.replace(tmp, chemin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entree", default=str(RACINE / "resultats/rag/generation.jsonl"))
    ap.add_argument("--questions", default=str(RACINE / "data/questions.jsonl"))
    ap.add_argument("--configs", nargs="*", default=None)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--graine", type=int, default=2026)
    ap.add_argument("--refaire", action="store_true")
    a = ap.parse_args()
    qs = {q["id"]: q for q in (json.loads(l) for l in open(a.questions, encoding="utf-8") if l.strip() and not l.startswith("#"))}
    lignes = [json.loads(l) for l in open(a.entree, encoding="utf-8") if l.strip()]
    ech = echantillon(list(qs.values()), a.n, a.graine)
    print(f"Échantillon ({len(ech)} questions) : {', '.join(ech)}\n")
    configs = sorted({l["config"] for l in lignes})
    if a.configs:
        configs = [c for c in configs if any(m in c for m in a.configs)]
    a_juger = [(c, qid) for c in configs for qid in ech]
    restant = [(c, q) for c, q in a_juger
               if any(l["config"] == c and l["qid"] == q and (a.refaire or l.get("exacte") is None) for l in lignes)]
    print(f"{len(restant)} réponse(s) à juger sur {len(a_juger)}.\n")
    for i, (c, qid) in enumerate(restant, 1):
        idx = next(j for j, l in enumerate(lignes) if l["config"] == c and l["qid"] == qid)
        l, q = lignes[idx], qs[qid]
        print("=" * 78)
        print(f"[{i}/{len(restant)}] {c}   ({qid}, type : {q.get('type')})")
        print(f"QUESTION : {q['question']}")
        print(f"ATTENDU  : {q.get('reponse_attendue')}")
        print(f"SOURCES FOURNIES : {[p['id'] for p in l['passages_fournis']] or 'aucune'}")
        print(f"\nRÉPONSE (refus déclaré : {l['refus']}) :\n{l['reponse']}")
        if l.get("code"):
            print(f"\nCODE :\n{l['code']}")
        while True:
            r = input("\nExacte ? [o]ui / [n]on / [p]asser / [q]uitter : ").strip().lower()
            if r in ("o", "n", "p", "q"):
                break
        if r == "q":
            break
        if r == "p":
            continue
        lignes[idx]["exacte"] = (r == "o")
        sauver(a.entree, lignes)
    print("\nJugements enregistrés dans", a.entree)


if __name__ == "__main__":
    main()
