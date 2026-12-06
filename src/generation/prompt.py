"""Construction du prompt : sources numérotées, citations obligatoires, refus explicite."""

REGLES = (
    "Tu es VérifDoc, un assistant qui répond en français aux questions sur la bibliothèque Python more_itertools (version 11.2.1).\n"
    "Réponds UNIQUEMENT au format JSON demandé : {\"reponse\": texte, \"refus\": booléen, \"code\": exemple Python court ou chaîne vide}.\n"
)
AVEC_SOURCES = (
    "Tu réponds exclusivement à partir des sources numérotées fournies.\n"
    "1. Cite chaque affirmation avec l'identifiant EXACT de la source entre crochets, par exemple [more_itertools.chunked#0]. "
    "N'utilise les crochets que pour les citations.\n"
    "2. N'invente jamais de fonction, de paramètre ou d'exception : n'utilise que ce qui apparaît dans les sources.\n"
    "3. Si les sources ne contiennent pas la réponse, ou si la fonction ou l'option demandée n'apparaît dans aucune source, "
    "mets refus à true et dis brièvement que la documentation fournie ne la mentionne pas, sans inventer de signature. "
    "Sinon refus vaut false."
)
SANS_SOURCES = (
    "Aucune source n'est fournie : réponds avec tes connaissances. N'utilise pas de crochets. "
    "Si tu ne connais pas la fonction ou l'option demandée, mets refus à true et dis-le ; sinon refus vaut false."
)


def formater_passage(p, max_car):
    texte = " ".join(str(p.get("texte", "")).split())
    if len(texte) > max_car:
        texte = texte[:max_car].rstrip() + "…"
    return f"[{p['id']}] {texte}"


def messages(question, passages, max_car=1500):
    """passages : liste ordonnée de {id, symbole, texte} ; liste vide = configuration sans RAG."""
    if passages:
        sources = "\n\n".join(formater_passage(p, max_car) for p in passages)
        user = f"Sources :\n{sources}\n\nQuestion : {question}"
        systeme = REGLES + AVEC_SOURCES
    else:
        user = f"Question : {question}"
        systeme = REGLES + SANS_SOURCES
    return [{"role": "system", "content": systeme}, {"role": "user", "content": user}]
