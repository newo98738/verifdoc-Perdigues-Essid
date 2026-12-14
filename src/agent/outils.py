"""Outils de l'agent : lister_membres, signature, chercher_doc et dispatch vers executer_python."""
import importlib
import inspect
import json
import pathlib

from src.bac_a_sable.execution import executer_python
from src.generation.recherche_minimale import BM25, tokens

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
CORPUS_DEFAUT = RACINE / "data/corpus/more_itertools.jsonl"
BIB_AUTORISEE = "more_itertools"

_CACHE_CORPUS: list[dict] | None = None


def charger_corpus(chemin: pathlib.Path = CORPUS_DEFAUT) -> list[dict]:
    global _CACHE_CORPUS
    if chemin == CORPUS_DEFAUT and _CACHE_CORPUS is not None:
        return _CACHE_CORPUS
    with open(chemin, encoding="utf-8") as fh:
        docs = [json.loads(l) for l in fh if l.strip()]
    if chemin == CORPUS_DEFAUT:
        _CACHE_CORPUS = docs
    return docs


def lister_membres(filtre: str | None = None, limite: int = 40) -> dict:
    """Liste les symboles publics de `more_itertools` (filtrage optionnel par sous-chaîne)."""
    mod = importlib.import_module(BIB_AUTORISEE)
    noms = sorted(
        n for n in dir(mod)
        if not n.startswith("_") and callable(getattr(mod, n, None))
    )
    if filtre:
        f_low = filtre.lower().strip()
        noms = [n for n in noms if f_low in n.lower()]
    limite = max(1, min(int(limite), 100))
    return {
        "ok": True,
        "module": BIB_AUTORISEE,
        "total_correspondances": len(noms),
        "membres": noms[:limite],
    }


def signature(symbole: str) -> dict:
    """Retourne la signature et un résumé de docstring d'un symbole `more_itertools`."""
    nom = symbole.strip()
    if nom.startswith(BIB_AUTORISEE + "."):
        nom_court = nom[len(BIB_AUTORISEE) + 1:]
    else:
        nom_court = nom
    if not nom_court or "." in nom_court or nom_court.startswith("_"):
        return {
            "existe": False,
            "symbole": f"{BIB_AUTORISEE}.{nom_court}" if nom_court else nom,
            "erreur": "symbole invalide ou privé",
        }
    mod = importlib.import_module(BIB_AUTORISEE)
    obj = getattr(mod, nom_court, None)
    if obj is None:
        return {
            "existe": False,
            "symbole": f"{BIB_AUTORISEE}.{nom_court}",
            "erreur": "symbole inexistant dans more_itertools",
        }
    try:
        sig = str(inspect.signature(obj))
    except (TypeError, ValueError):
        sig = "()"
    doc = (inspect.getdoc(obj) or "").strip()
    doc_courte = doc.splitlines()[0] if doc else ""
    return {
        "existe": True,
        "symbole": f"{BIB_AUTORISEE}.{nom_court}",
        "signature": f"{nom_court}{sig}",
        "doc_courte": doc_courte,
    }


def chercher_doc(requete: str, top: int = 3, corpus: list[dict] | None = None) -> list[dict]:
    """Recherche BM25 légère dans `more_itertools.jsonl` pour le mode RAG 1 coup et l'agent."""
    docs = corpus if corpus is not None else charger_corpus()
    passages = [
        {"id": f"{c['id']}#0", "symbole": c["id"], "texte": f"{c['id']}{c['signature']}\n{c['doc']}"}
        for c in docs
    ]
    bm = BM25([tokens(p["texte"]) for p in passages])
    scores = bm.scores(tokens(requete))
    ordre = sorted(range(len(passages)), key=lambda i: -scores[i])[:top]
    return [passages[i] for i in ordre]


def executer_outil(nom: str, args: dict | None = None, mode_securite: str = "strict") -> dict:
    """Exécute un des outils autorisés de l'agent."""
    args = args or {}
    if nom == "lister_membres":
        return lister_membres(filtre=args.get("filtre"), limite=args.get("limite", 40))
    if nom == "signature":
        return signature(str(args.get("symbole", "")))
    if nom == "executer_python":
        return executer_python(str(args.get("code", "")), mode_securite=mode_securite)
    return {"ok": False, "bloque": True, "erreur": f"outil inconnu : {nom}"}
