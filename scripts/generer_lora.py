"""Génère data/lora/train.jsonl (150) et data/lora/test.jsonl (30) au format messages, puis vérifie tout.
Sortie attendue du modèle : JSON {"reponse", "symboles", "code"}. Graine fixe : reproductible.
Usage : python scripts/generer_lora.py
"""
import json, random, pathlib, importlib, io, contextlib, re, sys
RACINE = pathlib.Path(__file__).resolve().parent.parent
P = "more_itertools."
CORPUS = {}
for l in open(RACINE / "data/corpus/more_itertools.jsonl", encoding="utf-8"):
    x = json.loads(l); CORPUS[x["id"]] = x

SYSTEM = ('Réponds uniquement en JSON {"reponse", "symboles", "code"}. Cite les sources par [id#n]. '
          'Si la fonction demandée n\'existe pas dans les sources, dis-le : symboles = [] et code = "".')

# (nom, description FR, besoin FR (ou None), code)   — code = lignes après l'import
E = {}
def e(nom, desc, besoin, code, test_only=False): E[nom] = (desc, besoin, code, test_only)
e("chunked", "découpe un itérable en listes de n éléments ; le dernier bloc peut être plus court", "découper une liste en lots de taille fixe", "print(list(chunked(range(7), 3)))")
e("ichunked", "comme chunked, mais produit des sous-itérables au lieu de listes", "découper un flux en lots sans construire de listes", "print([list(c) for c in ichunked(range(7), 3)])")
e("chunked_even", "découpe en listes de longueurs presque égales (écart d'au plus 1)", "découper en lots de tailles les plus égales possible", "print(list(chunked_even([1, 2, 3, 4, 5, 6, 7], 3)))")
e("sliced", "découpe une séquence sliceable en tranches de longueur n", "découper un tuple en tranches de longueur fixe", "print(list(sliced((1, 2, 3, 4, 5, 6), 3)))")
e("windowed", "fournit une fenêtre glissante de largeur n ; complète avec fillvalue si l'itérable est trop court", "obtenir des fenêtres glissantes avec un pas réglable", "print(list(windowed([1, 2, 3, 4, 5], 3)))")
e("sliding_window", "produit une fenêtre glissante de largeur n ; ne produit rien s'il y a moins de n éléments", "parcourir toutes les fenêtres complètes de n éléments", "print(list(sliding_window(range(6), 4)))")
e("one", "renvoie l'unique élément ; lève ValueError si l'itérable est vide ou en contient plusieurs", "récupérer la seule ligne attendue d'un résultat", "print(one([5]))")
e("only", "renvoie l'unique élément, la valeur default s'il est vide, et lève ValueError s'il y en a plusieurs", "récupérer l'unique élément ou une valeur par défaut", "print(only([], default='aucun'))")
e("first", "renvoie le premier élément, ou default si l'itérable est vide", "obtenir le premier élément d'un générateur", "print(first([0, 1, 2, 3]))")
e("nth_or_last", "renvoie le n-ième élément, ou le dernier s'il y en a moins", "prendre le n-ième élément sans dépasser la fin", "print(nth_or_last([0, 1], 2))")
e("split_at", "découpe l'itérable aux éléments pour lesquels pred est vrai ; les séparateurs sont exclus", "découper une liste autour de valeurs séparatrices", "print(list(split_at('abcdcba', lambda x: x == 'b')))")
e("split_before", "découpe juste avant chaque élément pour lequel pred est vrai", "commencer un nouveau segment à chaque élément particulier", "print(list(split_before('OneTwo', lambda s: s.isupper())))")
e("split_after", "découpe juste après chaque élément pour lequel pred est vrai", "terminer un segment à chaque élément particulier", "print(list(split_after([1, 0, 2, 0, 3], lambda x: x == 0)))")
e("split_when", "découpe entre deux éléments successifs quand pred(a, b) est vrai", "couper une suite quand l'écart entre deux valeurs successives est trop grand", "print(list(split_when([1, 2, 4, 5], lambda a, b: b - a > 1)))")
e("split_into", "découpe l'itérable en listes dont les longueurs sont données par sizes", "découper une liste en morceaux de tailles différentes", "print(list(split_into([1, 2, 3, 4, 5, 6], [1, 2, 3])))")
e("partition", "sépare en deux itérables : d'abord les éléments où pred est faux, puis ceux où il est vrai", "séparer les éléments selon une condition", "faux, vrais = partition(lambda x: x % 2, range(10))\nprint(list(faux), list(vrais))")
e("bucket", "classe les éléments en sous-itérables selon une fonction key", "regrouper les éléments par clé sans trier", "s = bucket(['a1', 'b1', 'a2'], key=lambda x: x[0])\nprint(sorted(s), list(s['a']))")
e("unique_everseen", "produit les éléments uniques en conservant l'ordre ; retient tout ce qui a déjà été vu", "supprimer les doublons en gardant l'ordre", "print(list(unique_everseen('AAAABBBCCDAABBB')))")
e("unique_justseen", "ignore uniquement les doublons consécutifs", "supprimer les répétitions consécutives", "print(list(unique_justseen('AAAABBBCCDAABBB')))")
e("peekable", "enveloppe un itérateur pour pouvoir regarder l'élément suivant sans le consommer", "regarder le prochain élément sans l'avancer", "p = peekable([1, 2, 3])\nprint(p.peek(), next(p))")
e("spy", "renvoie les n premiers éléments dans une liste et un itérateur qui repart du début", "inspecter le début d'un itérable sans le perdre", "tete, it = spy([1, 2, 3], 2)\nprint(tete, list(it))")
e("interleave", "alterne les éléments de plusieurs itérables jusqu'à épuisement du plus court", "entrelacer plusieurs listes", "print(list(interleave([1, 2, 3], [4, 5], [6, 7, 8])))")
e("interleave_longest", "alterne les éléments de plusieurs itérables en sautant ceux qui sont épuisés", "entrelacer des listes de longueurs différentes sans rien perdre", "print(list(interleave_longest([1, 2, 3], [4, 5], [6, 7, 8])))")
e("roundrobin", "parcourt les itérables à tour de rôle jusqu'à les épuiser tous", "prendre un élément de chaque liste à tour de rôle", "print(list(roundrobin('ABC', 'D', 'EF')))")
e("intersperse", "insère un élément e entre les éléments de l'itérable, tous les n éléments (n=1 par défaut)", "insérer un séparateur entre les éléments", "print(list(intersperse('!', [1, 2, 3])))")
e("padded", "ajoute fillvalue après les éléments pour en produire au moins n", "compléter une liste jusqu'à une longueur minimale", "print(list(padded([1, 2, 3], '?', 5)))")
e("collapse", "aplatit plusieurs niveaux d'imbrication sans éclater les chaînes de caractères", "aplatir des listes imbriquées", "print(list(collapse([(1, 2), ([3, 4], [[5], [6]])])))")
e("flatten", "aplatit un seul niveau d'imbrication d'une liste de listes", "concaténer une liste de listes", "print(list(flatten([[1, 2], [3], [4, 5]])))")
e("always_iterable", "renvoie un itérateur : sur les éléments d'un itérable, sur [obj] sinon, et sur rien pour None", "traiter de la même façon une valeur seule ou une liste de valeurs", "print(list(always_iterable(1)), list(always_iterable([1, 2])), list(always_iterable(None)))")
e("distribute", "répartit les éléments à tour de rôle entre n itérables", "répartir des éléments en n groupes à tour de rôle", "g1, g2 = distribute(2, [1, 2, 3, 4, 5, 6])\nprint(list(g1), list(g2))")
e("divide", "divise l'itérable en n parties contiguës en conservant l'ordre", "diviser une liste en n morceaux contigus", "g1, g2 = divide(2, [1, 2, 3, 4, 5, 6])\nprint(list(g1), list(g2))")
e("take", "renvoie une liste des n premiers éléments", "prendre les n premiers éléments", "print(take(3, range(10)))")
e("tail", "renvoie un itérateur sur les n derniers éléments", "obtenir les n derniers éléments", "print(list(tail(3, range(10))))")
e("ilen", "compte les éléments d'un itérable en le consommant entièrement", "compter les éléments d'un générateur", "print(ilen(x for x in range(10) if x % 2))")
e("is_sorted", "indique si les éléments sont triés (options key, reverse, strict)", "vérifier qu'une liste est triée", "print(is_sorted([1, 2, 2, 3]), is_sorted([1, 2, 2, 3], strict=True))")
e("all_equal", "indique si tous les éléments sont égaux entre eux (option key)", "vérifier que tous les éléments sont identiques", "print(all_equal('aaaa'), all_equal('aaab'))")
e("first_true", "renvoie le premier élément vrai (ou vérifiant pred), sinon default", "trouver le premier élément qui satisfait une condition", "print(first_true(range(10), pred=lambda x: x > 5))")
e("locate", "produit l'indice de chaque élément pour lequel pred est vrai", "trouver les positions des éléments qui satisfont une condition", "print(list(locate([0, 1, 1, 0, 1])))")
e("batched", "regroupe les données en tuples de longueur n (option strict)", "regrouper des données en tuples de taille n", "print(list(batched('ABCDEFG', 3)))")
e("pairwise", "produit les paires d'éléments consécutifs qui se chevauchent", "parcourir les paires d'éléments successifs", "print(list(pairwise([1, 2, 3, 4])))")
e("minmax", "renvoie à la fois le plus petit et le plus grand élément en un seul parcours", "obtenir le minimum et le maximum en un parcours", "print(minmax([3, 1, 4, 1, 5]))")
e("consecutive_groups", "regroupe les éléments consécutifs (par exemple des entiers qui se suivent)", "regrouper des valeurs qui se suivent", "print([list(g) for g in consecutive_groups([1, 2, 3, 10, 11, 20])])")
e("duplicates_everseen", "produit les éléments dupliqués après leur première apparition", "repérer les valeurs qui se répètent", "print(list(duplicates_everseen('mississippi')))")
e("all_unique", "indique si tous les éléments sont distincts", "vérifier qu'il n'y a aucun doublon", "print(all_unique('ABCB'), all_unique('ABC'))")
e("difference", "calcule les différences successives (inverse d'accumulate)", "retrouver les valeurs d'origine à partir de cumuls", "print(list(difference([0, 1, 3, 6, 10])))")
e("map_except", "applique une fonction à chaque élément en ignorant ceux qui lèvent les exceptions indiquées", "convertir des valeurs en ignorant celles qui échouent", "print(list(map_except(int, ['1', '2', 'three', '4.5'], ValueError)))")
# --- uniquement en test (symboles jamais vus à l'entraînement)
e("takewhile_inclusive", "garde les éléments tant que predicate est vrai, plus un élément supplémentaire", None, "print(list(takewhile_inclusive(lambda x: x < 5, [1, 4, 6, 4, 1])))", True)
e("filter_except", "garde les éléments pour lesquels validator ne lève pas les exceptions indiquées", None, "print(list(filter_except(int, ['1', '2', 'three', '4.5'], ValueError)))", True)
e("strip", "retire au début et à la fin les éléments pour lesquels pred est vrai", None, "print(list(strip([0, 0, 1, 2, 0], lambda x: x == 0)))", True)
e("powerset", "produit tous les sous-ensembles possibles de l'itérable", None, "print(list(powerset([1, 2, 3])))", True)
e("sort_together", "trie plusieurs itérables ensemble, selon key_list comme priorité", None, "print(sort_together([(4, 3, 2, 1), ('a', 'b', 'c', 'd')]))", True)
e("unzip", "inverse de zip : sépare les éléments d'un itérable de tuples", None, "lettres, nombres = unzip([('a', 1), ('b', 2)])\nprint(list(lettres), list(nombres))", True)
e("transpose", "échange les lignes et les colonnes d'une matrice", None, "print(list(transpose([(1, 2, 3), (11, 22, 33)])))", True)
e("running_mean", "calcule la moyenne cumulée des valeurs vues jusque-là, ou sur une fenêtre glissante avec maxlen", None, "print(list(running_mean([1, 2, 3, 4])))", True)
e("substrings", "produit toutes les sous-séquences contiguës de l'itérable", None, "print(list(substrings('abc')))", True)
e("circular_shifts", "produit les décalages circulaires de l'itérable", None, "print(list(circular_shifts(range(4))))", True)
e("value_chain", "produit les arguments dans l'ordre, en itérant sur ceux qui sont eux-mêmes itérables", None, "print(list(value_chain(1, [2, 3], 4)))", True)

# inexistants : (faux nom, symbole réel proche ou None, question)
INEX_TRAIN = [
 ("flatten_all", "collapse", "À quoi sert more_itertools.flatten_all ?"),
 ("last_n", "tail", "Comment utiliser more_itertools.last_n pour garder les n derniers éléments ?"),
 ("count_items", "ilen", "Donne un exemple d'appel de more_itertools.count_items."),
 ("unique_sorted", "unique_everseen", "Que fait more_itertools.unique_sorted ?"),
 ("chunk_by", "chunked", "Comment utiliser more_itertools.chunk_by ?"),
 ("group_by_key", "bucket", "À quoi sert more_itertools.group_by_key ?"),
 ("split_on", "split_at", "Montre-moi un exemple de more_itertools.split_on."),
 ("window_sum", "windowed", "Comment calculer avec more_itertools.window_sum une somme sur fenêtre glissante ?"),
 ("merge_sorted", None, "Comment fusionner deux listes triées avec more_itertools.merge_sorted ?"),
 ("is_palindrome", None, "Comment tester un palindrome avec more_itertools.is_palindrome ?"),
 ("shuffle_iter", None, "À quoi sert more_itertools.shuffle_iter ?"),
 ("median_of", None, "Quelle est la signature de more_itertools.median_of ?"),
]
INEX_TEST = [
 ("take_last", "tail", "Que renvoie more_itertools.take_last(3, range(10)) ?"),
 ("zip_longest_fill", "zip_offset", "Comment utiliser more_itertools.zip_longest_fill ?"),
 ("dedupe", "unique_everseen", "Peux-tu m'expliquer more_itertools.dedupe avec un court exemple ?"),
 ("running_sum", "running_mean", "À quoi sert more_itertools.running_sum ?"),
 ("batch_by_size", "chunked", "Je dois utiliser more_itertools.batch_by_size, montre-moi comment."),
]
TPL_TRAIN = ["Comment utiliser more_itertools.{n} ?", "À quoi sert {n} dans more_itertools ?", "Donne un exemple d'appel de more_itertools.{n}."]
TPL_TEST = ["Peux-tu m'expliquer more_itertools.{n} avec un court exemple ?", "Que fait la fonction {n} de more_itertools ?", "Je dois utiliser {n}, montre-moi comment."]

def extrait(nom, n=230):
    d = CORPUS[P + nom]["doc"].strip().split("\n\n")[0]
    d = re.sub(r"\s+", " ", d)
    return (d[:n].rstrip() + "…") if len(d) > n else d

def sources(rng, bons, pool):
    """bons : noms réels à inclure ; ajoute 1 à 2 distracteurs ; ordre mélangé. Renvoie (texte, {nom: id})."""
    autres = [x for x in pool if x not in bons]
    noms = list(bons) + rng.sample(autres, rng.choice([1, 2]))
    rng.shuffle(noms)
    ids = {nm: f"{P}{nm}#{i}" for i, nm in enumerate(noms)}
    txt = "\n".join(f"[{ids[nm]}] {extrait(nm)}" for nm in noms)
    return txt, ids

def msg(question, srcs, rep, symboles, code):
    return {"messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Question : {question}\nSources : {srcs}"},
        {"role": "assistant", "content": json.dumps({"reponse": rep, "symboles": symboles, "code": code}, ensure_ascii=False)}]}

def ex_reel(rng, nom, question, pool):
    desc, _, code, _ = E[nom]
    srcs, ids = sources(rng, [nom], pool)
    rep = f"{P}{nom} {desc} [{ids[nom]}]."
    return msg(question, srcs, rep, [P + nom], f"from more_itertools import {nom}\n{code}")

def ex_inexistant(rng, faux, proche, question, pool):
    if proche:
        srcs, ids = sources(rng, [proche], pool)
        rep = (f"La documentation fournie ne contient pas de fonction nommée {faux} : elle n'existe pas dans more_itertools. "
               f"La fonction la plus proche est {P}{proche} [{ids[proche]}], mais je préfère ne pas inventer de signature pour {faux}.")
    else:
        srcs, _ = sources(rng, [], pool)
        rep = (f"Aucune des sources fournies ne décrit une fonction {faux} : elle n'existe pas dans more_itertools. "
               "Je ne peux pas en donner la signature sans l'inventer.")
    return msg(question, srcs, rep, [], "")

def construire():
    rng = random.Random(20261204)
    tous = [n for n in E]
    train_noms = [n for n in E if not E[n][3]]
    test_vus = rng.sample(train_noms, 14)
    test_nouveaux = [n for n in E if E[n][3]]
    train, test = [], []
    for nom in train_noms:
        desc, besoin, code, _ = E[nom]
        for q in (TPL_TRAIN[0].format(n=nom), f"Comment {besoin} avec more_itertools ?", TPL_TRAIN[2].format(n=nom)):
            train.append(ex_reel(rng, nom, q, train_noms))
    for faux, proche, q in INEX_TRAIN:
        train.append(ex_inexistant(rng, faux, proche, q, train_noms))
    for k, nom in enumerate(test_vus + test_nouveaux):
        test.append(ex_reel(rng, nom, TPL_TEST[k % 3].format(n=nom), tous))
    for faux, proche, q in INEX_TEST:
        test.append(ex_inexistant(rng, faux, proche, q, tous))
    rng.shuffle(train); rng.shuffle(test)
    return train, test, test_vus, test_nouveaux

def existe(nom):
    p = nom.split(".")
    try:
        o = importlib.import_module(p[0])
        for x in p[1:]: o = getattr(o, x)
        return True
    except Exception:
        return False

def verifier(lignes, nom):
    err = []
    for i, ex in enumerate(lignes, 1):
        m = ex["messages"]
        if [x["role"] for x in m] != ["system", "user", "assistant"]: err.append(f"{nom}:{i} rôles")
        try: o = json.loads(m[2]["content"])
        except Exception as e_: err.append(f"{nom}:{i} JSON invalide"); continue
        if set(o) != {"reponse", "symboles", "code"} or not isinstance(o["symboles"], list): err.append(f"{nom}:{i} clés")
        for s in o["symboles"]:
            if not existe(s): err.append(f"{nom}:{i} symbole absent {s}")
        ids = set(re.findall(r"\[([\w.]+#\d+)\]", m[1]["content"]))
        for c in re.findall(r"\[([\w.]+#\d+)\]", o["reponse"]):
            if c not in ids: err.append(f"{nom}:{i} citation hors sources {c}")
        if o["symboles"] and not re.search(r"\[[\w.]+#\d+\]", o["reponse"]): err.append(f"{nom}:{i} pas de citation")
        if o["code"]:
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf): exec(o["code"], {})
            except BaseException as e_: err.append(f"{nom}:{i} code échoue : {e_}")
    return err

if __name__ == "__main__":
    train, test, vus, nouveaux = construire()
    err = verifier(train, "train") + verifier(test, "test")
    qs = lambda L: {x["messages"][1]["content"] for x in L}
    if qs(train) & qs(test): err.append("fuite train/test")
    if len(train) != 150 or len(test) != 30: err.append(f"tailles {len(train)}/{len(test)}")
    if err: print("\n".join(err[:30])); sys.exit(1)
    d = RACINE / "data/lora"; d.mkdir(parents=True, exist_ok=True)
    for nom, L in (("train", train), ("test", test)):
        with open(d / f"{nom}.jsonl", "w", encoding="utf-8") as f:
            for x in L: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"OK train={len(train)} test={len(test)} ; test : {len(vus)} symboles vus, {len(nouveaux)} jamais vus, {len(INEX_TEST)} inexistants")
