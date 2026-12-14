"""Questions Q21-Q40 et tâches T09-T15 (auteur : B, vérifiées par A).
Écrit data/questions.jsonl et data/taches.jsonl, puis VÉRIFIE tout :
 - les symboles cités existent (import) ou, pour 'inexistant', n'existent pas ;
 - chaque 'contient' apparaît dans le passage du corpus du symbole ;
 - chaque solution de référence passe ses tests assert.
Usage : python scripts/generer_questions_taches.py
"""
import json, importlib, sys, pathlib, unicodedata, re
RACINE = pathlib.Path(__file__).resolve().parent.parent
CORPUS = {}
for l in open(RACINE / "data/corpus/more_itertools.jsonl", encoding="utf-8"):
    x = json.loads(l); CORPUS[x["id"]] = x

def norm(t):
    t = unicodedata.normalize("NFKD", str(t).lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip()

P = "more_itertools."
def q(i, typ, question, preuves, attendue, symb, origine="humain"):
    return {"id": f"Q{i}", "question": question, "type": typ,
            "preuves": [{"symbole": P + s, **({"contient": c} if c else {})} for s, c in preuves],
            "reponse_attendue": attendue, "symboles_attendus": [P + s for s in symb],
            "auteur": "B", "verifie_par": "A", "origine": origine}

QUESTIONS = [
 q(21, "parametre", "Quel paramètre de more_itertools.sliced permet de lever une erreur quand la longueur de la séquence n'est pas divisible par n ?",
   [("sliced", "strict")], "strict=True (ValueError levée avant la dernière tranche)", ["sliced"]),
 q(22, "parametre", "Avec more_itertools.windowed, quel paramètre permet de faire avancer la fenêtre de deux éléments à chaque pas ?",
   [("windowed", "step")], "step=2", ["windowed"]),
 q(23, "parametre", "Quel paramètre de more_itertools.padded garantit que le nombre d'éléments produits soit un multiple de n ?",
   [("padded", "next_multiple")], "next_multiple=True", ["padded"]),
 q(24, "defaut", "Par quelle valeur more_itertools.windowed complète-t-elle une fenêtre quand l'itérable est plus court que la fenêtre ?",
   [("windowed", "fillvalue")], "None (paramètre fillvalue=None)", ["windowed"]),
 q(25, "defaut", "Par défaut, combien d'éléments more_itertools.intersperse laisse-t-elle entre deux éléments de remplissage ?",
   [("intersperse", None)], "1 (paramètre n=1)", ["intersperse"]),
 q(26, "defaut", "Dans more_itertools.batched, le dernier lot plus court que n est-il accepté par défaut ?",
   [("batched", "strict")], "Oui : strict=False par défaut, le dernier lot peut être plus court", ["batched"]),
 q(27, "exception", "Quelle exception more_itertools.one lève-t-elle quand l'itérable est vide ?",
   [("one", "ValueError")], "ValueError (modifiable avec too_short)", ["one"]),
 q(28, "exception", "Comment faire lever une autre exception que ValueError à more_itertools.only quand l'itérable a plusieurs éléments ?",
   [("only", "too_long")], "Passer l'exception voulue au paramètre too_long (ex. too_long=TypeError)", ["only"]),
 q(29, "exception", "Que se passe-t-il si on passe des éléments non hashables (par exemple des listes) à more_itertools.unique_everseen ?",
   [("unique_everseen", "TypeError")], "TypeError ; on peut contourner avec key=tuple pour des listes", ["unique_everseen"]),
 q(30, "reformulation", "Comment ne garder que la première occurrence de chaque valeur dans une séquence, en conservant l'ordre d'apparition ?",
   [("unique_everseen", None)], "more_itertools.unique_everseen (ou unique_justseen si seuls les doublons consécutifs comptent)", ["unique_everseen"]),
 q(31, "reformulation", "Comment aplatir une structure de listes imbriquées sur plusieurs niveaux sans éclater les chaînes de caractères ?",
   [("collapse", None)], "more_itertools.collapse (les chaînes ne sont pas éclatées)", ["collapse"]),
 q(32, "reformulation", "Comment répartir les éléments d'une liste en deux flux : ceux qui satisfont une condition et les autres ?",
   [("partition", None)], "more_itertools.partition(pred, iterable) renvoie (faux, vrais)", ["partition"]),
 q(33, "reformulation", "Comment compter les éléments produits par un générateur, sans les stocker dans une liste ?",
   [("ilen", None)], "more_itertools.ilen (consomme entièrement l'itérable)", ["ilen"]),
 q(34, "inexistant", "Quel est le rôle du paramètre overlap de more_itertools.chunked ?",
   [], "Ce paramètre n'existe pas : chunked n'a que strict. Pour des fenêtres qui se chevauchent, utiliser windowed (step) ou sliding_window.", []),
 q(35, "inexistant", "Comment utiliser more_itertools.take_while_inclusive pour garder les éléments jusqu'au premier qui échoue, celui-ci compris ?",
   [], "Cette fonction n'existe pas sous ce nom (la fonction réelle s'appelle takewhile_inclusive, sans tiret bas) ; ne pas inventer de signature.", []),
 q(36, "inexistant", "Que renvoie more_itertools.rolling_sum(valeurs, 3) ?",
   [], "more_itertools.rolling_sum n'existe pas ; on peut combiner windowed ou sliding_window avec sum, ou utiliser running_mean.", []),
 q(37, "inexistant", "Comment récupérer les n premiers éléments avec more_itertools.first_n ?",
   [], "more_itertools.first_n n'existe pas ; la fonction réelle est more_itertools.take(n, iterable).", []),
 q(38, "comparaison", "Quelle différence entre more_itertools.chunked et more_itertools.sliced ?",
   [("chunked", None), ("sliced", None)],
   "chunked accepte n'importe quel itérable et produit des listes ; sliced exige une séquence sliceable et produit des tranches du même type (ex. tuples)", ["chunked", "sliced"], "ia_relue"),
 q(39, "comparaison", "Quelle différence entre more_itertools.distribute et more_itertools.divide ?",
   [("distribute", None), ("divide", None)],
   "divide garde l'ordre en tranches contiguës ([1,2,3],[4,5,6]) mais consomme tout l'itérable ; distribute répartit à tour de rôle ([1,3,5],[2,4,6]) via tee", ["distribute", "divide"], "ia_relue"),
 q(40, "comparaison", "Quelle différence de comportement entre more_itertools.one et more_itertools.only sur un itérable vide ?",
   [("one", None), ("only", None)],
   "one lève ValueError (too_short) ; only renvoie la valeur default (None par défaut)", ["one", "only"], "ia_relue"),
]

TACHES = [
 {"id": "T09", "difficulte": "facile", "symboles_utiles": ["chunked"],
  "enonce": "Écrire une fonction lots_de(valeurs, n) qui découpe un itérable en lots de n éléments et renvoie une liste de listes ; le dernier lot peut être plus court.",
  "tests": "assert lots_de(range(7), 3) == [[0, 1, 2], [3, 4, 5], [6]]\nassert lots_de([], 3) == []\nassert lots_de('abcd', 2) == [['a', 'b'], ['c', 'd']]",
  "solution": "from more_itertools import chunked\ndef lots_de(valeurs, n):\n    return list(chunked(valeurs, n))"},
 {"id": "T10", "difficulte": "facile", "symboles_utiles": ["sliding_window", "windowed"],
  "enonce": "Écrire une fonction moyenne_glissante(mesures, k) qui renvoie la liste des moyennes sur toutes les fenêtres complètes de k mesures consécutives ; si l'itérable a moins de k éléments, renvoyer une liste vide.",
  "tests": "assert moyenne_glissante([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]\nassert moyenne_glissante([1, 2], 5) == []\nassert moyenne_glissante([2, 4, 6], 3) == [4]",
  "solution": "from more_itertools import sliding_window\ndef moyenne_glissante(mesures, k):\n    return [sum(f) / k for f in sliding_window(mesures, k)]"},
 {"id": "T11", "difficulte": "moyen", "symboles_utiles": ["only"],
  "enonce": "Écrire une fonction valeur_unique(it) qui renvoie l'unique élément d'un itérable, renvoie None s'il est vide, et lève ValueError s'il contient plusieurs éléments.",
  "tests": "assert valeur_unique([]) is None\nassert valeur_unique(['x']) == 'x'\nassert valeur_unique(iter([7])) == 7\ntry:\n    valeur_unique([1, 2])\n    raise SystemExit('ValueError attendue')\nexcept ValueError:\n    pass",
  "solution": "from more_itertools import only\ndef valeur_unique(it):\n    return only(it)"},
 {"id": "T12", "difficulte": "moyen", "symboles_utiles": ["unique_everseen"],
  "enonce": "Écrire une fonction sans_doublons(mots) qui supprime les doublons en ignorant la casse, garde la première occurrence de chaque mot (avec sa casse d'origine) et conserve l'ordre.",
  "tests": "assert sans_doublons(['Pomme', 'pomme', 'Poire', 'POIRE', 'kiwi']) == ['Pomme', 'Poire', 'kiwi']\nassert sans_doublons([]) == []\nassert sans_doublons(['a', 'b', 'a', 'A']) == ['a', 'b']",
  "solution": "from more_itertools import unique_everseen\ndef sans_doublons(mots):\n    return list(unique_everseen(mots, key=str.casefold))"},
 {"id": "T13", "difficulte": "difficile", "symboles_utiles": ["partition", "chunked"],
  "enonce": "Écrire une fonction lots_pairs(valeurs, n) qui ne garde que les nombres pairs, dans leur ordre, puis les regroupe en listes de n éléments (le dernier lot peut être plus court).",
  "tests": "assert lots_pairs(range(10), 2) == [[0, 2], [4, 6], [8]]\nassert lots_pairs([1, 3, 5], 2) == []\nassert lots_pairs([2, 3, 4, 5, 6], 3) == [[2, 4, 6]]\nassert lots_pairs([], 4) == []",
  "solution": "from more_itertools import partition, chunked\ndef lots_pairs(valeurs, n):\n    pairs, _impairs = partition(lambda x: x % 2 == 1, valeurs)\n    return list(chunked(pairs, n))"},
 {"id": "T14", "difficulte": "difficile", "symboles_utiles": ["split_at"],
  "enonce": "Un capteur renvoie 0 entre deux séries de mesures. Écrire une fonction sommes_par_serie(valeurs) qui renvoie la somme de chaque série non vide de valeurs séparées par des zéros (les zéros consécutifs, en début ou en fin, ne créent pas de série).",
  "tests": "assert sommes_par_serie([1, 2, 0, 3, 0, 0, 4, 5, 0]) == [3, 3, 9]\nassert sommes_par_serie([0, 0]) == []\nassert sommes_par_serie([]) == []\nassert sommes_par_serie([5]) == [5]\nassert sommes_par_serie([0, 7, 0, 0, 8]) == [7, 8]",
  "solution": "from more_itertools import split_at\ndef sommes_par_serie(valeurs):\n    return [sum(s) for s in split_at(valeurs, lambda x: x == 0) if s]"},
 {"id": "T15", "difficulte": "moyen", "symboles_utiles": ["collapse"],
  "enonce": "Écrire une fonction aplatir_un_niveau(structure) qui aplatit d'un seul niveau d'imbrication une liste de listes, sans toucher aux niveaux plus profonds, et renvoie une liste.",
  "tests": "assert aplatir_un_niveau([[1, [2]], [3]]) == [1, [2], 3]\nassert aplatir_un_niveau([]) == []\nassert aplatir_un_niveau([[1, 2], [3, 4]]) == [1, 2, 3, 4]",
  "solution": "from more_itertools import collapse\ndef aplatir_un_niveau(structure):\n    return list(collapse(structure, levels=1))"},
]

def existe(nom):
    parts = nom.split(".")
    try:
        o = importlib.import_module(parts[0])
        for p in parts[1:]: o = getattr(o, p)
        return True
    except Exception:
        return False

def verifier():
    err = []
    for x in QUESTIONS:
        for s in x["symboles_attendus"]:
            if not existe(s): err.append(f"{x['id']}: symbole absent {s}")
        for pr in x["preuves"]:
            e = CORPUS.get(pr["symbole"])
            if not e: err.append(f"{x['id']}: pas dans le corpus {pr['symbole']}"); continue
            if "contient" in pr and norm(pr["contient"]) not in norm(e["doc"]):
                err.append(f"{x['id']}: '{pr['contient']}' absent du doc de {pr['symbole']}")
        if x["type"] == "inexistant" and x["preuves"]: err.append(f"{x['id']}: inexistant avec preuves")
    # noms inventés réellement absents
    for nom in ["chunked.overlap", "take_while_inclusive", "rolling_sum", "first_n"]:
        if nom == "chunked.overlap":
            import inspect, more_itertools as m
            if "overlap" in inspect.signature(m.chunked).parameters: err.append("overlap existe !")
        elif existe(P + nom): err.append(f"{nom} existe !")
    for t in TACHES:
        ns = {}
        try:
            exec(t["solution"], ns); exec(t["tests"], ns)
        except BaseException as e:
            err.append(f"{t['id']}: solution échoue ({type(e).__name__}: {e})")
    return err

if __name__ == "__main__":
    err = verifier()
    if err:
        print("\n".join(err)); sys.exit(1)
    with open(RACINE / "data/questions.jsonl", "w", encoding="utf-8") as f:
        for x in QUESTIONS: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(RACINE / "data/taches.jsonl", "w", encoding="utf-8") as f:
        for t in TACHES:
            d = {k: t[k] for k in ("id", "enonce", "tests", "symboles_utiles", "difficulte")}
            d.update(auteur="B", verifie_par="A")
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    from collections import Counter
    print("OK", len(QUESTIONS), "questions", Counter(x["type"] for x in QUESTIONS), len(TACHES), "tâches")
