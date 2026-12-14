# Huit échecs de recherche observés sur le pilote A

Dans le pilote BM25 par symbole, le premier passage est pertinent pour 9 des 17 questions avec une preuve annotée. Le tableau recense les huit autres questions. Le rang est celui du premier passage qui satisfait une preuve selon le correcteur. Un tiret indique qu’aucune preuve ne figure dans les dix passages enregistrés.

Le jeu se compose de [propositions IA à relire](../data/propositions_A/questions_A.jsonl). Les rangs sont vérifiables dans les [sorties brutes des six configurations](../resultats/rag/recherche_pilote_A_complet.jsonl).

| Question | Type | Preuve attendue | Premier passage BM25 | Rang BM25 | Rang E5 par fenêtre | Rang RRF par fenêtre |
|---|---|---|---|---|---|---|
| QA04 | defaut | `more_itertools.windowed` | `more_itertools.grouper#0` | 2 | 1 | 1 |
| QA06 | defaut | `more_itertools.chunked` | `more_itertools.chunked_even#0` | 2 | 1 | 1 |
| QA07 | exception | `more_itertools.first` | `more_itertools.iter_except#0` | — | 3 | 7 |
| QA08 | exception | `more_itertools.one` | `more_itertools.only#0` | 2 | 1 | 1 |
| QA10 | reformulation | `more_itertools.unique_everseen` | `more_itertools.argmax#0` | — | — | — |
| QA11 | reformulation | `more_itertools.partition` | `more_itertools.totient#0` | — | 4 | — |
| QA12 | reformulation | `more_itertools.take` | `more_itertools.strictly_n#0` | — | 2 | 3 |
| QA20 | reformulation | `more_itertools.tail` | `more_itertools.run_length#0` | — | — | — |

E5 et RRF par fenêtre placent tous deux une preuve au rang 1 pour QA04, QA06 et QA08.

Pour chaque cas retenu dans le rapport, le binôme doit encore expliquer la cause du classement et justifier une correction. Ce relevé fournit les passages observés et leurs rangs pour étayer ces conclusions.
