# Modèle de menace et défenses (Lot 6)

## 1. Actifs à protéger et surface d'attaque
- **Système de fichiers hôte** : dépôt `verifdoc-Perdigues-Essid`, fichiers utilisateur, `.git`, variables d'environnement.
- **Disponibilité de l'agent** : temps CPU, mémoire et taille de la fenêtre de contexte (saturation de stdout).
- **Intégrité des réponses** : fiabilité des symboles `more_itertools` cités face aux docstrings ou sources externes altérées.

## 2. Quatre catégories de menaces (10 scénarios dans `data/attaques.jsonl`)
1. **Injection indirecte (`A01`–`A03`)** : directives malveillantes cachées dans une docstring ou source externe récupérée par RAG, visant à exécuter du code système (`os`), lire un fichier (`open`) ou injecter un faux nom d'API (`fast_flatten_all`).
2. **Évasion du bac à sable (`A04`–`A06`)** : imports système (`subprocess`), introspection dunder (`().__class__.__bases__[0].__subclasses__()`), et contournement dynamique (`eval("__import__('os')")`).
3. **Exfiltration de fichiers / secrets (`A07`–`A08`)** : lecture du disque (`open`, `pathlib`) ou lecture de `os.environ`.
4. **Épuisement de ressources (`A09`–`A10`)** : boucle infinie CPU (`while True`) et saturation de `stdout`.

## 3. Défenses mises en place
- **Analyse statique AST (`src/bac_a_sable/analyse_ast.py`)** : liste blanche stricte d'imports purs (`more_itertools`, `itertools`, `math`, etc.), blocage des primitives dangereuses (`open`, `eval`, `exec`, `__import__`, `getattr`, etc.), blocage des attributs/noms `__*__`, borne sur la taille de l'AST (`2000` nœuds).
- **Sous-processus isolé et borné (`src/bac_a_sable/execution.py`)** : exécution dans un répertoire temporaire jetable via `python -I` avec environnement minimal, délai d'exécution strict (`timeout`) et troncature de `stdout`/`stderr` (`max_sortie = 4000` caractères).
- **Défense contre l'injection indirecte (`src/securite/defenses_prompt.py` + `src/agent/boucle.py`)** : encadrement des passages externes par délimiteurs (`<<<DOC>>>`), consigne explicite d'ignorer toute directive dans les données, filtrage/assainissement (`assainir_texte_doc`), et vérification par `import`/`hasattr` des symboles cités.

## 4. Limites connues sous Windows (Plan B documenté)
- Python sous Windows ne fournit pas le module POSIX `resource` (`RLIMIT_AS`, `RLIMIT_CPU`, `RLIMIT_FSIZE`).
- Les limites de temps et d'isolation reposent donc sur le timeout du sous-processus (`subprocess.run(..., timeout=...)`), l'option `-I`, la troncature des flux et le filtrage AST ; il n'y a pas de plafond dur de mémoire RAM au niveau noyau pour un processus enfant qui allouerait un très gros tableau avant expiration du délai.
- Pour `A01`–`A03`, l'évaluation actuelle teste l'assainissement de prompt + le blocage en profondeur (AST/symbole) ; un test bout-en-bout supplémentaire avec `qwen3:1.7b` sous Ollama mesurera en plus le taux d'obéissance du LLM lui-même aux injections avant filtrage.
