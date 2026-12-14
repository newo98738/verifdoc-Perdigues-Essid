"""Courbe de l'expérience de paramètre : qualité de la génération en fonction de k (nombre de passages fournis).

    python -m src.generation.courbe        # -> figures/rag_parametre_k.png et resultats/rag/parametre_k.md

Hypothèse à écrire AVANT de lancer (journal de décisions) : trop peu de passages -> le bon est absent (faux refus) ;
trop de passages -> bruit, contexte long, latence plus haute et un petit modèle se perd. Le meilleur k est un compromis.
"""
import argparse, math, pathlib, sys
from . import metriques as M

RACINE = M.RACINE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entree", default=str(RACINE / "resultats/rag/generation.jsonl"))
    ap.add_argument("--questions", default=str(RACINE / "data/questions.jsonl"))
    ap.add_argument("--bib", default="more_itertools")
    a = ap.parse_args()
    res = M.metriques(M.lire(a.questions), M.lire(a.entree), a.bib)
    pts = sorted((m["k"], c, m) for c, m in res.items() if m["k"])        # k > 0 : exclut sans_rag
    if len({k for k, _, _ in pts}) < 4:
        print(f"[attention] {len({k for k, _, _ in pts})} valeur(s) de k seulement ; le sujet en demande 4 au moins.")
    cols = [("citations_valides", "citations valides"), ("symboles_existants", "symboles existants"),
            ("refus_justes", "refus justes (inexistant)"), ("faux_refus", "faux refus"), ("exactitude", "exactitude (jugée)")]
    lignes = ["| k | n | " + " | ".join(t for _, t in cols) + " | latence méd. (s) | p95 (s) |",
              "|---|---|" + "---|" * (len(cols) + 2)]
    f = lambda x: "—" if (x is None or (isinstance(x, float) and math.isnan(x))) else f"{x:.3f}"
    for k, c, m in pts:
        lignes.append(f"| {k} | {m['n']} | " + " | ".join(f(m[key]) for key, _ in cols) +
                      f" | {f(m['latence_med_s'])} | {f(m['latence_p95_s'])} |")
    sans = [(c, m) for c, m in res.items() if not m["k"]]
    for c, m in sans:
        lignes.append(f"| sans RAG | {m['n']} | " + " | ".join(f(m[key]) for key, _ in cols) +
                      f" | {f(m['latence_med_s'])} | {f(m['latence_p95_s'])} |")
    texte = "\n".join(lignes)
    print(texte)
    out_md = RACINE / "resultats/rag/parametre_k.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(texte + "\n", encoding="utf-8")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        sys.exit("pip install matplotlib pour tracer la figure (le tableau est écrit dans " + str(out_md) + ").")
    ks = [k for k, _, _ in pts]
    fig, (g1, g2) = plt.subplots(1, 2, figsize=(10, 3.8))
    for key, titre in cols:
        ys = [m[key] for _, _, m in pts]
        if any(not math.isnan(y) for y in ys):
            g1.plot(ks, ys, "o-", label=titre)
    g1.set_xlabel("k (passages fournis)"); g1.set_ylabel("taux"); g1.set_ylim(0, 1.02); g1.set_xticks(ks)
    g1.grid(alpha=.3); g1.legend(fontsize=7)
    g2.plot(ks, [m["latence_med_s"] for _, _, m in pts], "s-", label="médiane")
    g2.plot(ks, [m["latence_p95_s"] for _, _, m in pts], "^--", label="p95")
    g2.set_xlabel("k (passages fournis)"); g2.set_ylabel("latence (s)"); g2.set_xticks(ks); g2.grid(alpha=.3); g2.legend()
    fig.suptitle("Effet de k sur la génération avec RAG")
    fig.tight_layout()
    out = RACINE / "figures/rag_parametre_k.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=160)
    print("figure :", out)


if __name__ == "__main__":
    main()
