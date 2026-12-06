"""Courbes pass@1 et pass@5 en fonction de la température, depuis resultats/decodage.jsonl.

    pip install matplotlib
    python scripts/courbes_decodage.py [--rejouer]      # -> figures/pass_temperature.png + tableau Markdown
--rejouer : ré-exécute le code de chaque essai avec les tests (comme le correcteur) au lieu de croire le champ `reussi`.
"""
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import llm_commun as L
from collections import defaultdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entree", default=str(L.RACINE / "resultats/decodage.jsonl"))
    ap.add_argument("--taches", default=str(L.RACINE / "data/taches.jsonl"))
    ap.add_argument("--rejouer", action="store_true")
    ap.add_argument("--k", type=int, default=5)
    a = ap.parse_args()
    taches = {t["id"]: t for t in L.charger_taches(a.taches, 1)}
    par = defaultdict(lambda: defaultdict(list))               # température -> tid -> [réussi]
    for l in open(a.entree, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        ok = bool(r["reussi"])
        if a.rejouer:
            ok = L.evaluer.executer_test(r["code"], taches[r["tid"]]["tests"], 10)
        par[r["temperature"]][r["tid"]].append(ok)
    temps = sorted(par)
    p1 = [sum(sum(v) / len(v) for v in par[t].values()) / len(par[t]) for t in temps]
    pk = [sum(L.evaluer.pass_at_k(len(v), sum(v), a.k) for v in par[t].values()) / len(par[t]) for t in temps]
    print(f"| température | pass@1 | pass@{a.k} | tâches |\n|---|---|---|---|")
    for t, x, y in zip(temps, p1, pk):
        print(f"| {t} | {x:.3f} | {y:.3f} | {len(par[t])} |")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        sys.exit("pip install matplotlib pour tracer la figure (le tableau ci-dessus suffit sinon).")
    plt.figure(figsize=(5.5, 3.6))
    plt.plot(temps, p1, "o-", label="pass@1")
    plt.plot(temps, pk, "s--", label=f"pass@{a.k}")
    plt.xlabel("température"); plt.ylabel("taux de réussite"); plt.ylim(0, 1.02); plt.grid(alpha=.3); plt.legend()
    plt.title("LLM seul, tâches more_itertools")
    out = L.RACINE / "figures/pass_temperature.png"
    out.parent.mkdir(exist_ok=True)
    plt.tight_layout(); plt.savefig(out, dpi=160)
    print("figure :", out)


if __name__ == "__main__":
    main()
