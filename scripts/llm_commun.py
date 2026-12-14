"""Outils communs aux scripts qui interrogent un LLM local via Ollama (décodage, quantification)."""
import json, os, pathlib, re, sys, urllib.error, urllib.request

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))                      # pour importer evaluer.py (même exécution des tests que le correcteur)
import evaluer                                       # noqa: E402

HOTE = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
if not HOTE.startswith("http"):
    HOTE = "http://" + HOTE

SYSTEME = ("Tu es un assistant qui écrit du code Python. La bibliothèque more_itertools (version 11.2.1) est installée. "
           "Réponds uniquement par un bloc ```python contenant les imports nécessaires et la fonction demandée, "
           "sans tests ni exemple d'appel.")


def appel(chemin, donnees=None, delai=900):
    req = urllib.request.Request(HOTE + chemin, method="POST" if donnees is not None else "GET",
                                 data=None if donnees is None else json.dumps(donnees).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=delai) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corps = e.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"Ollama a répondu {e.code} sur {chemin} : {corps}") from None
    except urllib.error.URLError:
        sys.exit(f"Ollama ne répond pas sur {HOTE}. Lancez l'application Ollama (ou `ollama serve`) puis réessayez.")


def charger_taches(chemin, minimum):
    taches = []
    for l in open(chemin, encoding="utf-8"):
        l = l.strip()
        if l and not l.startswith("#"):
            taches.append(json.loads(l))
    if len(taches) < minimum:
        sys.exit(f"{len(taches)} tâche(s) dans {chemin} ; le sujet en demande {minimum}. "
                 f"Fusionnez d'abord les tâches des deux membres (ou utilisez --min-taches pour un essai partiel).")
    return taches


def verifier_environnement():
    """evaluer.executer_test lance python -I, qui IGNORE les paquets installés « pour l'utilisateur » :
    more_itertools doit être dans un environnement virtuel (ou installé pour tout le système)."""
    if not evaluer.executer_test("import more_itertools\n", "pass", 20):
        sys.exit("more_itertools est introuvable pour les tests (python -I ignore l'installation « utilisateur »).\n"
                 "Créez un environnement virtuel :\n"
                 "  python -m venv .venv\n  .venv\\Scripts\\activate\n  pip install more-itertools==11.2.1\n"
                 "puis relancez avec ce Python.")


def generer(modele, enonce, temperature, seed, num_ctx=4096, num_predict=1024):
    """Une génération Ollama sans RAG. Renvoie texte + mesures (durées en secondes)."""
    msg = enonce + (" /no_think" if "qwen3" in modele else "")
    charge = {"model": modele, "stream": False, "think": False, "keep_alive": "30m",
              "messages": [{"role": "system", "content": SYSTEME}, {"role": "user", "content": msg}],
              "options": {"temperature": temperature, "seed": seed, "num_ctx": num_ctx, "num_predict": num_predict}}
    try:
        r = appel("/api/chat", charge)
    except RuntimeError:                              # modèle sans option « think »
        charge.pop("think")
        r = appel("/api/chat", charge)
    texte = re.sub(r"<think>.*?</think>", "", r["message"]["content"], flags=re.S).strip()
    ev = r.get("eval_duration", 0) / 1e9
    return {"texte": texte, "tokens": r.get("eval_count", 0), "duree_gen_s": ev,
            "debit": (r.get("eval_count", 0) / ev) if ev else None,
            "total_s": r.get("total_duration", 0) / 1e9, "chargement_s": r.get("load_duration", 0) / 1e9}


def extraire_code(texte):
    blocs = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", texte, flags=re.S)
    if not blocs:
        return texte.strip()
    avec_def = [b for b in blocs if "def " in b]
    return (avec_def or blocs)[0].strip()


def decharger(modele):
    try:
        appel("/api/generate", {"model": modele, "keep_alive": 0}, delai=60)
    except RuntimeError:
        pass
