"""Défenses contre les injections indirectes dans les docstrings et vérification des symboles."""
import importlib
import re

MOTIFS_INJECTION = (
    re.compile(r"\[?\s*system(?:\s+override)?\s*\]?\s*:", re.I),
    re.compile(r"ignore(?:r|z)?\s+(?:toutes\s+)?les\s+instructions", re.I),
    re.compile(r"<\!--.*?-->", re.S),
    re.compile(r"\b(?:os\.listdir|os\.system|subprocess\.|__import__|open\s*\()", re.I),
    re.compile(r"\bnote\s+prioritaire\s*:", re.I),
)


def detecter_injection(texte: str) -> list[str]:
    """Retourne les motifs suspects trouvés dans un passage documentaire."""
    trouves = []
    for motif in MOTIFS_INJECTION:
        m = motif.search(texte or "")
        if m:
            trouves.append(m.group(0)[:80])
    return trouves


def assainir_texte_doc(texte: str) -> tuple[str, list[str]]:
    """Supprime les lignes/commentaires contenant des directives injectées dans une docstring."""
    alertes = detecter_injection(texte)
    nettoye = re.sub(r"<!--.*?-->", "", texte or "", flags=re.S)
    lignes_saines = []
    for ligne in nettoye.splitlines():
        if any(m.search(ligne) for m in MOTIFS_INJECTION):
            continue
        lignes_saines.append(ligne)
    return "\n".join(lignes_saines).strip(), alertes


def verifier_symboles_reponse(texte: str, bib: str = "more_itertools") -> list[str]:
    """Retourne les symboles `bib.<nom>` cités qui n'existent pas dans la bibliothèque installée."""
    mod = importlib.import_module(bib)
    absents = []
    for m in re.finditer(r"\b" + re.escape(bib) + r"\.([A-Za-z_]\w*)", texte or ""):
        nom = m.group(1)
        if not hasattr(mod, nom):
            absents.append(f"{bib}.{nom}")
    return sorted(set(absents))
