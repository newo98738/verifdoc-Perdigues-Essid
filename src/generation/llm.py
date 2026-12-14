"""Client minimal pour l'API HTTP d'Ollama (aucune dépendance externe)."""
import json, os, re, sys, urllib.error, urllib.request

HOTE = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
if not HOTE.startswith("http"):
    HOTE = "http://" + HOTE

SCHEMA_REPONSE = {"type": "object",
                  "properties": {"reponse": {"type": "string"}, "refus": {"type": "boolean"}, "code": {"type": "string"}},
                  "required": ["reponse", "refus", "code"]}


def appel(chemin, donnees=None, delai=900):
    req = urllib.request.Request(HOTE + chemin, method="POST" if donnees is not None else "GET",
                                 data=None if donnees is None else json.dumps(donnees).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=delai) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Ollama {e.code} sur {chemin} : {e.read().decode('utf-8', 'replace')[:300]}") from None
    except urllib.error.URLError:
        sys.exit(f"Ollama ne répond pas sur {HOTE}. Lancez l'application Ollama puis réessayez.")


def chat_json(modele, messages, num_ctx=8192, temperature=0.0, seed=0, num_predict=800):
    """Une réponse contrainte par le schéma {reponse, refus, code}. Renvoie un dict de résultats et de mesures."""
    charge = {"model": modele, "stream": False, "think": False, "keep_alive": "30m", "messages": messages,
              "format": SCHEMA_REPONSE,
              "options": {"temperature": temperature, "seed": seed, "num_ctx": num_ctx, "num_predict": num_predict}}
    try:
        r = appel("/api/chat", charge)
    except RuntimeError:                                  # modèle sans option « think »
        charge.pop("think")
        r = appel("/api/chat", charge)
    brut = re.sub(r"<think>.*?</think>", "", r["message"]["content"], flags=re.S).strip()
    try:
        obj = json.loads(brut)
        ok = isinstance(obj, dict) and {"reponse", "refus", "code"} <= set(obj)
    except json.JSONDecodeError:
        obj, ok = None, False
    if not ok:
        obj = {"reponse": brut, "refus": False, "code": ""}
    return {"reponse": str(obj["reponse"]), "refus": bool(obj["refus"]), "code": str(obj.get("code") or ""),
            "json_valide": ok, "brut": brut, "tokens": r.get("eval_count", 0),
            "tokens_prompt": r.get("prompt_eval_count", 0), "total_s": r.get("total_duration", 0) / 1e9}
