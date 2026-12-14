# VérifDoc — contribution A au rapport

Sections de travail d’Owen Perdigues pour le rapport du binôme. Les mesures ci-dessous portent sur les résultats disponibles sur la branche A.

## Données et jeux d’évaluation

Le corpus de `more-itertools` 11.2.1 compte **183 entrées**, **16 627 mots** et **113 563 caractères** après nettoyage des signatures et des docstrings. Il représente 37 915 tokens pour SmolLM2-135M et 34 794 pour Qwen3-0.6B quand chaque entrée est comptée sans tokens spéciaux. [Sources et licence](../data/SOURCES.md) · [Comptages](../resultats/corpus.json)

La tokenisation et les premières mesures de recherche utilisent un jeu pilote de 20 propositions IA. Après relecture croisée, le jeu commun compte **40 questions** et **15 tâches**, dont six difficiles. Les 18 questions rédigées par Owen figurent dans ce jeu, qui compte cinq questions issues de l’IA et relues. Parmi les 40 questions, 33 ont une preuve documentaire attendue. [Questions pilotes](../data/propositions_A/questions_A.jsonl) · [Questions communes](../data/questions.jsonl) · [Bilan de la relecture](../integration/relecture_jeux.md)

## Tokenisation

Les mesures portent sur trois catégories de textes. Les ratios sont pondérés par le nombre total de mots ou de caractères de la catégorie.

| Catégorie | SmolLM2-135M, tokens par mot | Qwen3-0.6B, tokens par mot |
|---|---:|---:|
| Documentation en anglais | 2,246 | 2,075 |
| Questions françaises du pilote | 2,043 | 1,519 |
| Exemples de code Python | 3,358 | 2,892 |

Pour QA01, les cinq premiers passages BM25 donnent un prompt de **1 026 tokens dans le gabarit Qwen3**, soit **2,505 %** de sa fenêtre configurée. Le prompt brut contient 1 013 tokens avec Qwen3 et 1 093 avec SmolLM2. [Tableau complet et ratios par caractère](../resultats/tableaux/tokenisation.md)

- `more_itertools.unique_everseen(iterable, key=None)` donne 13 tokens avec Qwen3 et 17 avec SmolLM2. Les deux segmentent `everseen` en `ever` et `seen`.
- « Éléments répétés : quelle fenêtre glissante ? » donne 15 tokens avec Qwen3 et 18 avec SmolLM2. Qwen3 encode « quelle » et son espace initial en un token.
- `list(windowed(range(7), 3, step=2))` donne 14 tokens avec Qwen3 et 16 avec SmolLM2. Les deux découpent `windowed` avec des frontières différentes. [Découpages bruts](../resultats/tokens.json)

## Adaptation LoRA

Le réglage de rang 8 adapte deux projections dans chacun des 32 blocs de SmolLM2-360M-Instruct. Pour `q_proj`, les dimensions sont 960 en entrée et en sortie. Pour `v_proj`, elles sont de 960 en entrée et de 320 en sortie. Le calcul `32 × [8(960 + 960) + 8(960 + 320)]` donne **819 200 paramètres**, le même total que le comptage PyTorch. [Dimensions et configuration](../resultats/lora.json)

Le pilote CPU utilise 135 exemples pour l’optimisation et 15 pour la validation sur les 150 lignes fournies, avec 30 exemples réservés au test. Après trois époques, les sorties au format JSON attendu passent de **0/30 à 30/30**. Parmi les 30 symboles comptés après adaptation, **24 existent** dans la bibliothèque. Les pertes de validation sont de 0,639, 0,525 et 0,438. [Tableau avant/après](../resultats/tableaux/format.md) · [Courbes des pertes](../resultats/figures/lora_pertes.svg)

## Recherche RAG

BM25 classe les passages par fréquence et rareté des termes. E5 utilise des vecteurs normalisés et la similarité cosinus. RRF combine les rangs des deux recherches par la somme de 1/(60 + rang). Le premier découpage suit les symboles. Le second utilise des fenêtres de 150 mots et un chevauchement de 30 mots. Les deux conservent le nom et la signature dans chaque passage.

Sur les 17 questions pilotes avec preuve, le rappel@5 atteint **12/17 pour BM25** et **15/17 pour E5** avec chacun des découpages. L’hybride par fenêtre obtient le meilleur rappel@1, à **12/17**. Sur les quatre reformulations, le rappel@5 est de **0/4 pour BM25 et 2/4 pour E5**. [Comparaison des six configurations](../resultats/tableaux/recherche_pilote_A_complet.md)

Sur le jeu commun relu, chacune des six configurations classe dix passages pour chacune des 40 questions. Les rappels et le MRR sont calculés sur les 33 questions avec preuve attendue. La mesure a tourné sur CPU avec `intfloat/multilingual-e5-small` à la révision `614241f622f53c4eeff9890bdc4f31cfecc418b3`. Les latences par question sont mesurées après la construction de l’index. [Classements bruts](../resultats/recherche.jsonl)

BM25 par fenêtre obtient le meilleur rappel@1 avec **22/33 (66,7 %)** et le meilleur MRR avec **0,699**. RRF par fenêtre atteint le meilleur rappel@5 avec **27/33 (81,8 %)**. Au rang 5, les six configurations retrouvent une preuve pour les sept questions sur les paramètres. Sur les huit reformulations, BM25 retrouve une preuve dans les cinq premiers passages pour **0/8**, E5 pour **2/8** avec chaque découpage et RRF par fenêtre pour **2/8**. [Résultats détaillés](../resultats/tableaux/recherche.md)

## Bac à sable et coût des défenses

Le bac à sable A associe validation des arguments, contrôle AST, sous-processus, délai et limite de sortie. Les neuf tests techniques du paquet A et les huit solutions de référence ont réussi. Sur 40 essais appariés avec ces références, aucun faux blocage n’a été observé. La médiane de l’écart de latence est de −0,75 ms sur ce relevé. [Tests](../resultats/tests_A.txt) · [Références](../tests/references_A.jsonl) · [Modèle de menace](../analyse/modele_menace_A.md) · [Mesures](../resultats/securite/cout_pilote_A.json)

## Analyse des échecs et mesure finale

Le relevé des huit échecs BM25 au rang 1 est disponible, avec les passages renvoyés et les rangs correspondants avec E5 et RRF. Les causes, les corrections proposées et la recommandation finale seront formulées par le binôme à partir de ces observations et de l’évaluation sur le jeu relu. [Relevé des huit cas](../analyse/echecs_A_pilote.md)

La reproduction rapide des mesures disponibles est documentée dans le [README](../README.md). L’[état des résultats](../resultats/tableaux/etat.md) identifie les expériences communes qui restent à intégrer.
