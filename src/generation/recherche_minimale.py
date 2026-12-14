"""BM25 de dépannage : produit resultats/rag/recherche.jsonl (un passage = un symbole) pour pouvoir tester la génération
avant que la recherche « officielle » (BM25 / dense / hybride) du binôme soit prête. À remplacer par elle ensuite :
generer.py lit n'importe quel recherche.jsonl au format du kit.

    python -m src.generation.recherche_minimale
"""
import json, math, pathlib, re
from collections import Counter

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
CONFIG = "bm25_minimal"


def tokens(texte):
    mots = re.findall(r"[A-Za-zÀ-ÿ0-9_]+", texte.lower())
    sortie = []
    for m in mots:
        sortie.append(m)
        if "_" in m:
            sortie += [p for p in m.split("_") if p]      # snake_case : on garde aussi les morceaux
    return sortie


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.lon = [len(d) for d in docs]
        self.moy = sum(self.lon) / len(docs)
        n = len(docs)
        df = Counter(t for d in self.tf for t in d)
        self.idf = {t: math.log(1 + (n - c + .5) / (c + .5)) for t, c in df.items()}

    def scores(self, requete):
        res = []
        for tf, lon in zip(self.tf, self.lon):
            s = 0.0
            for t in set(requete):
                if t in tf:
                    s += self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * lon / self.moy))
            res.append(s)
        return res


def main(top=10):
    corpus = [json.loads(l) for l in open(RACINE / "data/corpus/more_itertools.jsonl", encoding="utf-8")]
    passages = [{"id": f"{c['id']}#0", "symbole": c["id"], "texte": f"{c['id']}{c['signature']}\n{c['doc']}"} for c in corpus]
    bm = BM25([tokens(p["texte"]) for p in passages])
    sortie = RACINE / "resultats/rag/recherche.jsonl"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    qs = [json.loads(l) for l in open(RACINE / "data/questions.jsonl", encoding="utf-8") if l.strip() and not l.startswith("#")]
    with open(sortie, "w", encoding="utf-8") as fh:
        for q in qs:
            sc = bm.scores(tokens(q["question"]))
            ordre = sorted(range(len(passages)), key=lambda i: -sc[i])[:top]
            fh.write(json.dumps({"qid": q["id"], "config": CONFIG, "passages": [passages[i] for i in ordre]}, ensure_ascii=False) + "\n")
    print(f"{len(qs)} questions -> {sortie}")


if __name__ == "__main__":
    main()
