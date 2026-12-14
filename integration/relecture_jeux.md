# Relecture croisée des jeux VérifDoc

Owen a confirmé la relecture croisée des jeux utilisés pour cette fusion. Le champ `verifie_par` indique le membre qui a relu chaque ligne.

| Contribution | Questions | Tâches | Relecture |
|---|---:|---:|---|
| A | 20 | 8 | Hiba |
| B | 20 | 7 | Owen |

Le jeu A reprend les 18 questions personnelles et les deux propositions IA sélectionnées pour la relecture. `Q19` provient de la proposition `QA03` et `Q20` de `QA20`. Les tests A proviennent du jeu de propositions déclaré dans le dépôt. [Questions personnelles A](../data/questions_A_a_relire.jsonl) · [Propositions IA](../data/propositions_A/questions_A.jsonl) · [Tâches A](../data/propositions_A/taches_A.jsonl) · [Déclaration d’usage de l’IA](../declaration-ia.md)

Les données B ont été lues à la révision `f38e96f` de la branche `Essid`. Leurs annotations correspondent à celles de `54c1b78` après lecture du JSON. Pour A, la fusion renseigne la relecture par B et marque les deux propositions IA comme relues. Le relevé de fusion ne comporte aucune correction de fond communiquée sur les énoncés, réponses, preuves ou tests.

Le contrôle de fusion retrouve **40 questions**, dont **5 d’origine IA relue** (12,5 %), et **15 tâches**, dont **6 difficiles**. Les minima par catégorie sont atteints. [Questions fusionnées](../data/questions.jsonl) · [Tâches fusionnées](../data/taches.jsonl)
