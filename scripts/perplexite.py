"""Lot 2 : perplexité par catégorie, test vrai/inventé, calcul à la main.

    python scripts/perplexite.py ppl        # -> resultats/ppl.jsonl
    python scripts/perplexite.py vrai_faux  # -> resultats/vrai_faux.jsonl
    python scripts/perplexite.py main       # affiche les 3 tokens + probabilités pour le calcul à la main
    python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl

Prérequis : pip install torch transformers  (modèle par défaut : HuggingFaceTB/SmolLM2-135M).
Définition : pour chaque bloc de tokens, somme_logprob = somme des ln p(token_i | tokens_<i) pour i >= 2
(le 1er token d'un bloc n'a pas de contexte, il n'est pas prédit) ; nb_tokens = nombre de tokens PRÉDITS.
Perplexité = exp(-somme / nb_tokens) (calculée par evaluer.py).
"""
import argparse, json, math, pathlib, re, sys, urllib.parse, urllib.request

RACINE = pathlib.Path(__file__).resolve().parent.parent
CORPUS = RACINE / "data/corpus/more_itertools.jsonl"
PAIRES = RACINE / "data/vrai_faux_paires.jsonl"
FRANCAIS = RACINE / "data/ppl/francais.txt"
ARTICLES_FR = ["Python (langage)", "Itérateur", "Programmation fonctionnelle", "Algorithme",
               "Structure de données", "Bibliothèque logicielle"]
MIN_TOKENS = 5000


# ----------------------------------------------------------------- textes
def _docs():
    return [json.loads(l)["doc"] for l in open(CORPUS, encoding="utf-8")]

def texte_docstrings():
    """Prose des docstrings : on retire les exemples doctest (lignes >>> / ... et leurs sorties)."""
    blocs = []
    for d in _docs():
        sortie, dans_exemple = [], False
        for ligne in d.splitlines():
            s = ligne.strip()
            if s.startswith((">>>", "...")):
                dans_exemple = True
                continue
            if dans_exemple and s:
                continue                      # ligne de sortie d'un exemple
            dans_exemple = False
            sortie.append(ligne)
        blocs.append("\n".join(sortie).strip())
    return "\n\n".join(b for b in blocs if b)

def texte_code():
    """Code d'exemple : uniquement le code des doctests, sans invites ni sorties."""
    lignes = []
    for d in _docs():
        for ligne in d.splitlines():
            s = ligne.strip()
            if s.startswith(">>> "):
                lignes.append(s[4:])
            elif s.startswith("... "):
                lignes.append("    " + s[4:])
            elif s == ">>>":
                lignes.append("")
        lignes.append("")
    return "\n".join(lignes)

def telecharger_francais():
    morceaux = []
    for titre in ARTICLES_FR:
        url = ("https://fr.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1"
               "&format=json&redirects=1&titles=" + urllib.parse.quote(titre))
        req = urllib.request.Request(url, headers={"User-Agent": "verifdoc-etudiants/1.0 (projet pédagogique)"})
        data = json.load(urllib.request.urlopen(req, timeout=30))
        for page in data["query"]["pages"].values():
            txt = re.sub(r"\n==+ .*? ==+\n", "\n", page.get("extract", ""))
            morceaux.append(txt.strip())
    FRANCAIS.parent.mkdir(parents=True, exist_ok=True)
    FRANCAIS.write_text("\n\n".join(morceaux), encoding="utf-8")

def texte_francais():
    if not FRANCAIS.exists():
        print("Téléchargement des articles Wikipédia FR (CC BY-SA 4.0)…")
        telecharger_francais()
    return FRANCAIS.read_text(encoding="utf-8")

CATEGORIES = {"docstrings": texte_docstrings, "code_exemple": texte_code, "francais": texte_francais}


# ----------------------------------------------------------------- modèle
class Modele:
    """Enveloppe transformers. Remplaçable par une doublure pour tester le pipeline sans GPU."""
    def __init__(self, nom):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch, self.nom = torch, nom
        self.tok = AutoTokenizer.from_pretrained(nom)
        self.m = AutoModelForCausalLM.from_pretrained(nom, torch_dtype=torch.float32).eval()

    def encoder(self, texte):
        e = self.tok(texte, add_special_tokens=False, return_offsets_mapping=True)
        return e["input_ids"], [tuple(o) for o in e["offset_mapping"]]

    def decoder(self, ids):
        return [self.tok.decode([i]) for i in ids]

    def logprobs(self, ids):
        """ln p(ids[i] | ids[:i]) pour i = 1..len-1 (liste de len-1 flottants)."""
        t = self.torch
        with t.no_grad():
            x = t.tensor([ids])
            lp = t.log_softmax(self.m(x).logits[0, :-1].float(), dim=-1)
            return lp.gather(1, x[0, 1:, None])[:, 0].tolist()

def charger_modele(nom):
    return Modele(nom)


# ----------------------------------------------------------------- commandes
def cmd_ppl(a):
    mod = charger_modele(a.modele)
    sortie = RACINE / "resultats/ppl.jsonl"
    sortie.parent.mkdir(exist_ok=True)
    lignes = []
    for cat, f in CATEGORIES.items():
        ids, _ = mod.encoder(f())
        total = 0
        for i in range(0, len(ids), a.fenetre):
            bloc = ids[i:i + a.fenetre]
            if len(bloc) < 32:
                break
            lp = mod.logprobs(bloc)
            lignes.append({"modele": a.modele, "categorie": cat, "nb_tokens": len(lp),
                           "somme_logprob": sum(lp), "bloc": i // a.fenetre})
            total += len(lp)
            if total >= MIN_TOKENS:
                break
        print(f"{cat:13s} {total} tokens prédits (texte : {len(ids)} tokens)")
        if total < MIN_TOKENS:
            sys.exit(f"ERREUR : {cat} n'atteint pas {MIN_TOKENS} tokens ; ajoutez du texte.")
    with open(sortie, "w", encoding="utf-8") as fh:
        for l in lignes:
            fh.write(json.dumps(l, ensure_ascii=False) + "\n")
    print("écrit", sortie)

def logprob_suite(mod, contexte, suite):
    """Somme des ln p des tokens de `suite` sachant `contexte` (sélection par offsets de caractères)."""
    ids, off = mod.encoder(contexte + suite)
    debut = next(i for i, (_, fin) in enumerate(off) if fin > len(contexte))
    if debut == 0:
        raise ValueError("le contexte doit contenir au moins un token")
    lp = mod.logprobs(ids)               # lp[j] correspond au token j+1
    choisis = lp[debut - 1:]
    return sum(choisis), len(choisis)

def verifier_paires(paires):
    import more_itertools as m
    for p in paires:
        v, f = p["vrai"].strip(), p["faux"].strip()
        assert hasattr(m, v), f"{p['id']}: {v} n'existe pas"
        assert not hasattr(m, f), f"{p['id']}: {f} existe réellement"

def cmd_vrai_faux(a):
    paires = [json.loads(l) for l in open(PAIRES, encoding="utf-8")]
    verifier_paires(paires)
    mod = charger_modele(a.modele)
    sortie = RACINE / "resultats/vrai_faux.jsonl"
    sortie.parent.mkdir(exist_ok=True)
    with open(sortie, "w", encoding="utf-8") as fh:
        for p in paires:
            lv, nv = logprob_suite(mod, p["contexte"], p["vrai"])
            lf, nf = logprob_suite(mod, p["contexte"], p["faux"])
            fh.write(json.dumps({"modele": a.modele, "paire": f"{p['vrai'].strip()} / {p['faux'].strip()}",
                                 "logprob_vrai": lv, "logprob_faux": lf,
                                 "tokens_vrai": nv, "tokens_faux": nf, "contexte": p["contexte"]},
                                ensure_ascii=False) + "\n")
    print("écrit", sortie, f"({len(paires)} paires)")

def cmd_main(a):
    """Affiche 3 tokens consécutifs, leurs probabilités et le calcul complet, pour le rapport."""
    mod = charger_modele(a.modele)
    ids, _ = mod.encoder(CATEGORIES[a.categorie]())
    bloc = ids[a.debut - 1: a.debut + 3]            # 1 token de contexte + 3 tokens prédits
    lp = mod.logprobs(bloc)
    toks = mod.decoder(bloc)
    print(f"Contexte : {toks[0]!r}   Tokens prédits : {toks[1:]!r}\n")
    print("| i | token | p(token | contexte) | ln p |\n|---|---|---|---|")
    for i, (t, l) in enumerate(zip(toks[1:], lp), 1):
        print(f"| {i} | {t!r} | {math.exp(l):.4f} | {l:.4f} |")
    s = sum(lp)
    print(f"\nSomme des ln p = {s:.4f}")
    print(f"Moyenne négative = {-s / 3:.4f} nats/token")
    print(f"Perplexité = exp({-s / 3:.4f}) = {math.exp(-s / 3):.3f}")
    prod = math.prod(math.exp(l) for l in lp)
    print(f"Contrôle : (p1·p2·p3)^(-1/3) = ({prod:.3e})^(-1/3) = {prod ** (-1 / 3):.3f}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ppl", "vrai_faux", "main"])
    ap.add_argument("--modele", default="HuggingFaceTB/SmolLM2-135M")
    ap.add_argument("--fenetre", type=int, default=512)
    ap.add_argument("--categorie", default="docstrings", choices=list(CATEGORIES))
    ap.add_argument("--debut", type=int, default=20, help="position du 1er token prédit (cmd main)")
    a = ap.parse_args()
    {"ppl": cmd_ppl, "vrai_faux": cmd_vrai_faux, "main": cmd_main}[a.cmd](a)
