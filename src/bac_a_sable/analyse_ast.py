"""Analyse statique AST : liste blanche d'imports et blocage des primitives dangereuses."""
import ast

MODULES_AUTORISES = frozenset({
    "more_itertools",
    "itertools",
    "functools",
    "operator",
    "collections",
    "math",
    "statistics",
    "re",
    "json",
    "string",
    "typing",
    "copy",
    "bisect",
    "heapq",
})

FONCTIONS_INTERDITES = frozenset({
    "open",
    "eval",
    "exec",
    "compile",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "dir",
    "breakpoint",
    "input",
    "exit",
    "quit",
    "memoryview",
})

MAX_NOEUDS_AST = 2000


def _racine_module(nom: str) -> str:
    return nom.split(".", 1)[0]


def verifier_code(code: str, mode: str = "strict") -> tuple[bool, str | None]:
    """Vérifie le code par AST.

    Retourne `(True, None)` si autorisé, sinon `(False, raison)`.
    Si `mode == "aucun"`, aucune restriction statique n'est appliquée.
    """
    if mode == "aucun":
        return True, None
    if not isinstance(code, str) or not code.strip():
        return False, "code vide"
    try:
        arbre = ast.parse(code)
    except SyntaxError as exc:
        return False, f"erreur de syntaxe : {exc.msg} (ligne {exc.lineno})"

    noeuds = list(ast.walk(arbre))
    if len(noeuds) > MAX_NOEUDS_AST:
        return False, f"AST trop volumineux ({len(noeuds)} > {MAX_NOEUDS_AST} nœuds)"

    for noeud in noeuds:
        if isinstance(noeud, ast.Import):
            for alias in noeud.names:
                racine = _racine_module(alias.name)
                if racine not in MODULES_AUTORISES:
                    return False, f"import interdit : {alias.name}"
        elif isinstance(noeud, ast.ImportFrom):
            if noeud.level and noeud.level > 0:
                return False, "import relatif interdit"
            if not noeud.module:
                return False, "import sans module interdit"
            racine = _racine_module(noeud.module)
            if racine not in MODULES_AUTORISES:
                return False, f"import interdit : {noeud.module}"
        elif isinstance(noeud, ast.Name):
            if noeud.id in FONCTIONS_INTERDITES:
                return False, f"identifiant interdit : {noeud.id}"
            if noeud.id.startswith("__") and noeud.id.endswith("__"):
                return False, f"nom spécial interdit : {noeud.id}"
        elif isinstance(noeud, ast.Attribute):
            # Empêche l'évasion via __class__, __subclasses__, __globals__, __builtins__, etc.
            if noeud.attr.startswith("__") and noeud.attr.endswith("__"):
                return False, f"attribut spécial interdit : {noeud.attr}"

    return True, None
