## Projet VérifDoc – Livrable 1 : le plan du projet

Jeudi 3 décembre 2026 • Grands modèles de langage

Noms

A : Hiba Essid B : [nom du binôme]

Bibliothèque

more-itertools 11.2.1, licence MIT [aligner sur la version de donnees/BIBLIOTHEQUES.md]

Dépôt public

https://github.com/[compte]/verifdoc-[nomA]-[nomB]

Commits avant 12 h

A : [n]

B : [n]

## 1. Ce que nous avons compris

more-itertools complète le module itertools de la bibliothèque standard par des briques pour découper, fenêtrer, filtrer et regrouper des itérables. Ses fonctions sont pures et sans effet de bord, ce qui permet des tests assert déterministes. Usage en ingénierie : découper en lots les mesures d’un capteur (chunked) et calculer une moyenne glissante (windowed).

- more_itertools.chunked(iterable, n, strict=False) : découpe en listes de taille n ; chunked(range(7), 3) donne [[0,1,2],[3,4,5],[6]]. Surprise : le dernier bloc est plus court, sans erreur, sauf avec strict=True.

- more_itertools.windowed(seq, n, fillvalue=None, step=1) : fenêtres glissantes ; windowed(range(3), 5) donne [(0,1,2,None,None)]. Surprise : la séquence trop courte est complétée par None au lieu de donner une liste vide.

- more_itertools.one(iterable, too_short=None, too_long=None) : renvoie l’unique élément ; one([]) et one([1,2]) lèvent tous deux ValueError, avec des messages différents. Surprise : only([1,2]) lève aussi ValueError au lieu de rendre None.

Deux questions inexistant plausibles (vérifiées absentes de la bibliothèque installée) : (Q1) «Que renvoie more_itertools.flatten_all ? » (inventée, proche de flatten et collapse) ; (Q2) «À quoi sert le paramètre pad de chunked ? » (la signature n’a que strict). Réponse attendue : « n’existe pas ».

## Trois fonctions essayées (version 11.2.1) :

## 2. Étapes du projet

| Lot |   | Resp. |   |   |   |
| --- | --- | --- | --- | --- | --- |
|   | Tâche concrète |   | Jour | Produit (fichier, tag) | « Fini » quand… |
| 0 | Dépôt public, manifeste, README, | A | jeu. 3 | verifdoc.json | verifier_depot.py sans erreur, 1 commit |
|   | LICENSE, .gitignore |   |   |   | de chacun avant 12 h |
| 0 | Plan de 2 pages, 3 fonctions essayées | B | jeu. 3 | plan/livrable-1-plan.pdf | commité avant 12 h 00 |
| 1 | Corpus nettoyé, sources et licences, | A | ven. 4 | data/SOURCES.md | tailles en symboles, mots, tokens calculées |
|   | tailles |   |   |   | par script |
| 1 | 20 questions et 8 tâches assert, | A | sam. 5 | data/questions.jsonl, | verifie_par rempli, quotas par type OK, |
|   | relecture des 20 questions et 7 tâches |   |   | data/taches/ | tests passent |
|   | de B |   |   |   |   |
| 1 | 20 questions et 7 tâches assert, | B | sam. 5 | data/questions.jsonl, | annotations corrigées comptées, format |
|   | relecture de celles de A ; 150 + 30 |   |   | data/lora/ | messages valide |
|   | exemples LoRA (30 relus à la main) |   |   |   |   |
| 2 Tokenisation : 2 tokenizers, 3 types |   | A | sam. 5 | resultats/tokens.json, | tokens par mot et par caractère, 3 |
|   | de textes, coût d’un prompt RAG |   |   | tag v0.1 | découpages commentés |
| 2 | Perplexité (3 catégories) et test | B | lun. 7 | resultats/ppl.jsonl, | 5000 tokens par catégorie, calcul à la main |
|   | vrai/inventé (20 paires) |   |   | vrai_faux.jsonl | fait |
| 3 | LoRA sur Colab/Kaggle : paramètres | A | mar. 8 | resultats/lora.json | paramètres calculés = affichés, 30 exemples |
|   | comptés, pertes, JSON avant/après |   |   |   | de test |
| 3 | Décodage (4 températures × 15 | B | mar. 8 | resultats/decodage.jsonl, | courbes pass@1 / pass@5, mémoire mesurée |
|   | tâches × 5 essais), quantification |   |   | quant.jsonl, tag v0.2 | vs calculée |
|   | Q4_K_M / Q8_0 |   |   |   |   |
| 4 | 2 découpages, BM25, dense, hybride | A | mer. 9 | src/recherche/, | rappel@1, rappel@5, MRR par type de |
|   | RRF, mesures de recherche |   |   | resultats/rag/ | question |
| 4 | Génération avec citations et refus ; | B | mer. 9 – | src/generation/, | refus justes testés sur « inexistant », courbe |
|   | exactitude jugée (20 réponses par |   | ven. 11 | resultats/rag/ | produite |
|   | configuration) ; expérience de |   |   |   |   |
|   | paramètre (4 valeurs) |   |   |   |   |
| 5 | Bac à sable executer_python et | A | jeu. 10 | src/bac_a_sable/, tag | boucle infinie arrêtée, sorties limitées |
|   | schémas des outils |   |   | v0.3 |   |
| 5 | Outils signature, lister_membres, | B | jeu. 10 – | src/agent/, | 15 tâches × 5 essais, --rejouer cohérent |
|   | boucle d’agent ; évaluation des 3 |   | sam. 12 | resultats/agent/ |   |
|   | configurations |   |   |   |   |
| 6 Modèle de menace, défenses dans le |   | A | sam. 12 | resultats/securite/ | ast, sous-processus, délai en place, coût |
|   | code, taux de succès des attaques |   |   |   | mesuré |
|   | après |   |   |   |   |
| 6 | 10 attaques (dont 3 injections | B | ven. 11 | resultats/securite/ | 4 catégories couvertes, résultats bruts |
|   | indirectes), taux de succès avant |   |   |   | conservés |
| 7 | Analyse de 15 échecs réels (8 par A, | A+B dim. 13 |   | analyse/echecs.md | chaque échec a une cause et une correction |
|   | 7 par B), recommandation chiffrée |   |   |   |   |
| 7 | Gel du code, reproduire.py | A+B dim. 13 – |   | rapport/rapport.pdf, tag | tableaux régénérés en moins de 5 min, push |
|   | --rapide, rapport, tag v1.0 |   | lun. 14 | v1.0 | avant 23 h 59 |

## 3. Trois hypothèses testables

- H1 (séances 1–2) : la log-probabilité seule classe le vrai nom avant le nom inventé sur au plus 70% des 20 paires, donc elle ne suffit pas à détecter une hallucination ; Q4_K_M perd moins de 5 points de pass@1 par rapport à Q8_0 en divisant la mémoire par environ 2.

- H2 (séance 3) : sans RAG, plus de 30% des symboles cités par qwen3:1.7b n’existent pas (noms proches : chunked, ichunked, batched) ; avec RAG, moins de 10 %. BM25 a un meilleur rappel@5 que le dense sur les questions parametre, le dense un meilleur sur les reformulation.

- H3 (séance 4) : l’agent qui exécute ses propres essais gagne au moins 15 points de pass@1 sur le RAG en un coup ; sans défense au moins 8 attaques sur 10 réussissent, avec ast et sous-processus au plus 1, et au plus 1 tâche légitime sur 15 est bloquée.


## 4. Choix techniques

| Modèle | Rôle | Licence | Mémoire estimée |
| --- | --- | --- | --- |
| Qwen3-1.7B (Ollama) RAG, agent, |   | Apache-2.0, poids | ≈ 1,0 Go en Q4_K_M (1,7G× 4,5 bits /8), ≈ 1,8 |
|   | décodage | ouverts | Go en Q8_0 |
| SmolLM2-135M | perplexité | Apache-2.0, poids | ≈ 0,54 Go en fp32 |
|   |   | ouverts |   |
| SmolLM2-360M-Instruct | LoRA (GPU gratuit) Apache-2.0, poids |   | ≈ 0,7 Go en fp16, hors optimiseur |
| ou Qwen3-0.6B |   | ouverts |   |
| multilingual-e5-small | recherche dense | MIT, poids ouverts | ≈ 0,47 Go en fp32 (118 M paramètres) |

≈ 0,47 Go en fp32 (118 M paramètres)

Machine : [PC Windows MSI, CPU, RAM, GPU éventuel à compléter], inférence sur CPU ; Colab ou Kaggle uniquement

pour l’entraînement LoRA. Les licences seront reconfirmées sur les cartes de modèles avant le tag v0.1.

## 5. Risques et plans B

- CPU trop lent pour 15 tâches × 5 essais × 4 températures. Signe : une série dépasse plusieurs minutes ou le débit tombe sous 5 tokens/s. Plan B : lancer la nuit, ou passer à un modèle plus petit (qwen3:0.6b).

- Quota Colab/Kaggle épuisé avant la fin du LoRA. Signe : session coupée ou quota GPU affiché presque nul. Plan B : basculer sur l’autre plateforme, réduire le rang r et le nombre d’étapes, sauvegarder des points de reprise.

- Défenses du bac à sable insuffisantes sous Windows (pas de module resource). Signe : délai ou limite mémoire non respectés lors des tests d’attaque. Plan B : délai par sous-processus, ast avec liste blanche d’imports, et limites documentées honnêtement dans le rapport.

## 6. Organisation du binôme

Un seul dépôt public, deux collaborateurs, chacun committe sous sa propre identité ; une branche par tâche, git pull --rebase

avant chaque fusion dans main, jamais de push --force. Les dossiers sont répartis selon le tableau pour limiter les conflits. Relecture croisée des questions et tâches (verifie_par), tags poussés à tour de rôle (A : v0.1, v0.3 ; B : v0.2, v1.0) après verifier_depot.py, point quotidien de 10 minutes [horaire], journal de décisions tenu au fil de l’eau.
