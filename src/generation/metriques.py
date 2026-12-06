"""Métriques de génération par configuration (mêmes définitions que `evaluer.py generation`), sous forme de dictionnaires,
pour tracer les courbes. Réutilise les fonctions d'evaluer.py : symboles vérifiés par import, citations, refus."""
import json, pathlib, re, sys
from collections import defaultdict

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RACINE))
import evaluer  # noqa: E402


def lire(chemin):
    return [json.loads(l) for l in open(chemin, encoding="utf-8") if l.strip() and not l.startswith("#")]


def metriques(questions, lignes, bib="more_itertools"):
    qs = {q["id"]: q for q in questions}
    par = defaultdict(list)
    for r in lignes:
        par[r["config"]].append(r)
    sortie = {}
    for conf, v in par.items():
        cit_ok = cit_tot = sym_ok = sym_tot = rj = ra = fr = rep = 0
        exact = []
        for r in v:
            q = qs.get(r["qid"], {})
            fournis = {p["id"] for p in r.get("passages_fournis", [])}
            for c in re.findall(r"\[([^\[\]]+)\]", r.get("reponse", "")):
                for cc in c.split(","):
                    cit_tot += 1
                    cit_ok += cc.strip() in fournis
            texte = r.get("reponse", "") + "\n" + (r.get("code") or "")
            dans_q = set(evaluer.symboles_cites(q.get("question", ""), bib))
            for s in evaluer.symboles_cites(texte, bib):
                if s in dans_q:
                    continue
                sym_tot += 1
                sym_ok += evaluer.symbole_existe(s)
            if not q.get("preuves"):
                ra += 1
                rj += bool(r.get("refus"))
            else:
                rep += 1
                fr += bool(r.get("refus"))
            if r.get("exacte") is not None:
                exact.append(1.0 if r["exacte"] else 0.0)
        lat = [r.get("latence_s") for r in v]
        nan = float("nan")
        sortie[conf] = {"n": len(v), "citations_valides": cit_ok / cit_tot if cit_tot else nan,
                        "symboles_existants": sym_ok / sym_tot if sym_tot else nan, "nb_symboles": sym_tot,
                        "refus_justes": rj / ra if ra else nan, "faux_refus": fr / rep if rep else nan,
                        "exactitude": evaluer.moyenne(exact) if exact else nan, "nb_jugees": len(exact),
                        "latence_med_s": evaluer.quantile(lat, .5), "latence_p95_s": evaluer.quantile(lat, .95),
                        "k": v[0].get("k")}
    return sortie
