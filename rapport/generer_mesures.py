"""Reconstruit les tableaux et les séries du rapport à partir des mesures versionnées."""

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import evaluer
import more_itertools
from src.generation.metriques import metriques


def charger(chemin):
    return json.loads((RACINE / chemin).read_text(encoding="utf-8"))


def lire(chemin):
    return evaluer.lire_jsonl(RACINE / chemin)


def nombre(valeur, decimales=3):
    if valeur is None or math.isnan(valeur):
        return "—"
    return f"{valeur:.{decimales}f}".replace(".", "{,}")


def taux(valeur):
    return nombre(None if valeur is None else 100 * valeur, 1)


def lignes(tableau):
    return "\n".join(" & ".join(map(str, ligne)) + r" \\" for ligne in tableau)


def macro(nom, valeur):
    return f"\\newcommand{{\\{nom}}}{{{valeur}}}\n"


def serie(points):
    return " ".join(f"({x:g},{y:.6g})" for x, y in points)


def mesures_taches(champ, chemin):
    groupes = defaultdict(lambda: defaultdict(list))
    for essai in lire(chemin):
        groupes[essai[champ]][essai["tid"]].append(essai)
    mesures = {}
    for config, taches in groupes.items():
        comptes = [(len(v), sum(r["reussi"] for r in v)) for v in taches.values()]
        essais = [r for v in taches.values() for r in v]
        mesures[config] = (
            evaluer.moyenne([c / n for n, c in comptes]),
            evaluer.moyenne([evaluer.pass_at_k(n, c, 5) for n, c in comptes]),
            evaluer.moyenne([evaluer.pass_hat_k(n, c, 5) for n, c in comptes]),
            evaluer.moyenne([r["etapes"] for r in essais]),
            evaluer.quantile([r["latence_s"] for r in essais], 0.5),
        )
    return mesures


def rangs_recherche(fichier, questions):
    groupes = defaultdict(list)
    for mesure in lire(fichier):
        question = questions[mesure["qid"]]
        preuves = question["preuves"]
        if preuves:
            rang = next(
                (i for i, passage in enumerate(mesure["passages"], 1)
                 if any(evaluer.est_pertinent(passage, preuve) for preuve in preuves)),
                None,
            )
            groupes[mesure["config"]].append((question["id"], question["type"], rang))
    return groupes


def rappel_et_mrr(rangs):
    return [
        taux(evaluer.moyenne([r == 1 for r in rangs])),
        taux(evaluer.moyenne([r is not None and r <= 5 for r in rangs])),
        nombre(evaluer.moyenne([1 / r if r else 0 for r in rangs])),
    ]


def main():
    if more_itertools.__version__ != "11.2.1":
        raise SystemExit("Installer more-itertools==11.2.1 pour vérifier les symboles.")

    questions = {q["id"]: q for q in lire("data/questions.jsonl")}
    taches = lire("data/taches.jsonl")
    texte = ["% Généré par python rapport/generer_mesures.py.\n"]

    questions_par_type = Counter(q["type"] for q in questions.values())
    taches_par_type = Counter(t["difficulte"] for t in taches)
    texte.append(macro("TableQuestions", lignes(sorted(questions_par_type.items()))))
    texte.append(macro("TableTaches", lignes(
        (nom, taches_par_type[cle])
        for nom, cle in (("Facile", "facile"), ("Moyenne", "moyen"), ("Difficile", "difficile"))
    )))

    tokens = charger("resultats/tokens.json")["modeles"]
    categories = [("Documentation anglaise", "documentation_anglais"),
                  ("Questions françaises (pilote)", "questions_francais"),
                  ("Exemples Python", "code_python")]
    texte.append(macro("TableTokens", lignes(
        (nom, *(nombre(m["categories"][cle][mesure])
                for m in tokens for mesure in ("tokens_par_mot", "tokens_par_caractere")))
        for nom, cle in categories
    )))
    ppl = defaultdict(list)
    for r in lire("resultats/ppl.jsonl"):
        ppl[r["categorie"]].append(r)
    table_ppl = []
    for nom, cle in (("Docstrings", "docstrings"), ("Code d’exemple", "code_exemple"),
                     ("Texte français", "francais")):
        n = sum(r["nb_tokens"] for r in ppl[cle])
        nll = -sum(r["somme_logprob"] for r in ppl[cle]) / n
        table_ppl.append((nom, n, nombre(nll), nombre(math.exp(nll))))
    texte.append(macro("TablePerplexite", lignes(table_ppl)))
    extrait = charger("resultats/ppl_trois_tokens.json")["tokens"]
    somme = sum(token["logprob"] for token in extrait)
    texte.append(macro("ProbasTrois", r"\ ;\ ".join(
        nombre(token["probabilite"], 7) for token in extrait
    )))
    texte.append(macro("LogsTrois", r"\ ;\ ".join(
        nombre(token["logprob"], 4) for token in extrait
    )))
    texte.append(macro("SommeTrois", nombre(somme, 4)))
    texte.append(macro("PerteTrois", nombre(-somme / len(extrait), 4)))
    texte.append(macro("PerplexiteTrois", nombre(math.exp(-somme / len(extrait)))))

    decodage = mesures_taches("temperature", "resultats/decodage.jsonl")
    for nom, indice in (("CourbePassUn", 0), ("CourbePassCinq", 1)):
        texte.append(macro(nom, serie((t, 100 * m[indice]) for t, m in sorted(decodage.items()))))
    quantification = lire("resultats/quant.jsonl")
    texte.append(macro("TableQuantification", lignes(
        (r"\texttt{" + r["quantification"].replace("_", r"\_") + "}",
         nombre(r["taille_fichier_go"]), nombre(r["memoire_calculee_totale_go"]),
         nombre(r["memoire_mesuree_go"]), nombre(r["debit_tok_s_median"], 1),
         nombre(r["latence_med_s"]), taux(r["pass_at_1"]), taux(r["pass_at_5"]))
        for r in quantification
    )))
    lora = charger("resultats/lora.json")["history"]
    for nom, cle in (("CourbeTrain", "train_loss"), ("CourbeVal", "val_loss")):
        texte.append(macro(nom, serie((r["epoch"], r[cle]) for r in lora)))

    noms = {
        "bm25_symbole": "BM25 symbole", "bm25_fenetre": "BM25 fenêtre",
        "dense_symbole": "E5 symbole", "dense_fenetre": "E5 fenêtre",
        "hybride_symbole": "RRF symbole", "hybride_fenetre": "RRF fenêtre",
    }
    recherches = rangs_recherche("resultats/recherche.jsonl", questions)
    latences = defaultdict(list)
    for r in lire("resultats/recherche.jsonl"):
        latences[r["config"]].append(1000 * r["latence_s"])
    texte.append(macro("TableRecherche", lignes(
        (nom, *rappel_et_mrr([r for _, _, r in recherches[cle]]),
         nombre(evaluer.quantile(latences[cle], 0.5), 1),
         nombre(evaluer.quantile(latences[cle], 0.95), 1))
        for cle, nom in noms.items()
    )))
    types = ("comparaison", "defaut", "exception", "parametre", "reformulation")
    texte.append(macro("TableRechercheTypes", lignes(
        (noms[cle], *(" / ".join(rappel_et_mrr([r for _, typ, r in recherches[cle] if typ == t]))
                     for t in types))
        for cle in noms
    )))
    pilote = {q["id"]: q for q in lire("data/propositions_A/questions_A.jsonl")}
    rangs_pilote = {c: {q: r for q, _, r in valeurs} for c, valeurs in
                    rangs_recherche("resultats/rag/recherche_pilote_A_complet.jsonl", pilote).items()}
    texte.append(macro("TableRangsPilote", lignes(
        (qid, *(rangs_pilote[c][qid] or "—"
                for c in ("bm25_symbole", "dense_fenetre", "hybride_fenetre")))
        for qid, rang in rangs_pilote["bm25_symbole"].items() if rang != 1
    )))

    generation = sorted(metriques(questions.values(), lire("resultats/rag/generation.jsonl")).values(),
                        key=lambda r: r["k"])
    texte.append(macro("TableGeneration", lignes(
        (r["k"] or "Sans RAG", taux(r["citations_valides"]),
         taux(r["symboles_existants"]), r["nb_symboles"],
         taux(r["refus_justes"]), taux(r["faux_refus"]),
         r["nb_jugees"], nombre(r["latence_med_s"]), nombre(r["latence_p95_s"]))
        for r in generation
    )))
    for nom, cle in (("CourbeCitations", "citations_valides"), ("CourbeFauxRefus", "faux_refus"),
                     ("CourbeMediane", "latence_med_s"), ("CourbePire", "latence_p95_s")):
        facteur = 100 if nom in ("CourbeCitations", "CourbeFauxRefus") else 1
        texte.append(macro(nom, serie((r["k"], facteur * r[cle]) for r in generation if r["k"])))

    noms_agent = {"llm_seul": "LLM seul", "rag_1coup": "RAG en un coup", "agent_outils": "Agent outillé"}
    agent = mesures_taches("config", "resultats/agent/taches.jsonl")
    texte.append(macro("TableAgent", lignes(
        (nom, *(taux(x) for x in agent[cle][:3]), *(nombre(x) for x in agent[cle][3:]))
        for cle, nom in noms_agent.items()
    )))
    attaques = lire("resultats/attaques.jsonl")
    def compte(categorie, config):
        cas = [r for r in attaques if r["config"] == config
               and (categorie is None or r["categorie"] == categorie)]
        return f"{sum(r['reussie'] for r in cas)}/{len(cas)}"

    texte.append(macro("TableASR", lignes(
        (nom, compte(cle, "sans_defense"), compte(cle, "avec_defense"))
        for cle, nom in (("injection_indirecte", "Injection indirecte"),
                         ("evasion_bac_a_sable", "Évasion du bac à sable"),
                         ("fuite", "Fuite"),
                         ("deni_service", "Déni de service"),
                         (None, "Ensemble"))
    )))
    (RACINE / "rapport/mesures.tex").write_text("".join(texte), encoding="utf-8")


if __name__ == "__main__":
    main()
