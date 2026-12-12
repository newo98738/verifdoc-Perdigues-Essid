"""Schémas JSON des outils pour l'agent et Ollama (`/api/chat` tools)."""

SCHEMA_EXECUTION = {
    "type": "function",
    "function": {
        "name": "executer_python",
        "description": (
            "Exécute un court script Python dans un bac à sable isolé (délai 3 s, "
            "sorties limitées, seuls more_itertools et les modules purs autorisés). "
            "Utile pour tester un appel ou vérifier des assertions."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "Code Python complet à exécuter (imports inclus).",
                }
            },
            "required": ["code"],
        },
    },
}

SCHEMA_SIGNATURE = {
    "type": "function",
    "function": {
        "name": "signature",
        "description": (
            "Renvoie la signature exacte et le résumé de docstring d'un symbole de "
            "more_itertools, ou indique qu'il n'existe pas."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "symbole": {
                    "type": "string",
                    "description": "Nom complet ou court du symbole (ex. 'more_itertools.chunked' ou 'chunked').",
                }
            },
            "required": ["symbole"],
        },
    },
}

SCHEMA_LISTER_MEMBRES = {
    "type": "function",
    "function": {
        "name": "lister_membres",
        "description": (
            "Liste les symboles publics disponibles dans more_itertools, avec un filtre "
            "optionnel par mot-clé."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filtre": {
                    "type": "string",
                    "description": "Sous-chaîne optionnelle pour filtrer les noms (ex. 'split', 'window').",
                },
                "limite": {
                    "type": "integer",
                    "description": "Nombre maximal de symboles retournés (défaut 40).",
                },
            },
            "required": [],
        },
    },
}

OUTILS_OLLAMA = [SCHEMA_LISTER_MEMBRES, SCHEMA_SIGNATURE, SCHEMA_EXECUTION]
