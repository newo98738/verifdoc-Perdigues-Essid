## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | 17 | 0.529 | 0.706 | 0.706 | 0.618 |
| bm25_symbole | 17 | 0.529 | 0.706 | 0.706 | 0.618 |
| dense_fenetre | 17 | 0.647 | 0.882 | 0.882 | 0.740 |
| dense_symbole | 17 | 0.588 | 0.882 | 0.882 | 0.706 |
| hybride_fenetre | 17 | 0.706 | 0.765 | 0.824 | 0.734 |
| hybride_symbole | 17 | 0.647 | 0.765 | 0.824 | 0.716 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre | 1.000 | 1.000 | 0.667 | 1.000 | 0.000 |
| bm25_symbole | 1.000 | 1.000 | 0.667 | 1.000 | 0.000 |
| dense_fenetre | 1.000 | 1.000 | 1.000 | 1.000 | 0.500 |
| dense_symbole | 1.000 | 1.000 | 1.000 | 1.000 | 0.500 |
| hybride_fenetre | 1.000 | 1.000 | 0.667 | 1.000 | 0.250 |
| hybride_symbole | 1.000 | 1.000 | 0.667 | 1.000 | 0.250 |

## Rappel et rang réciproque par type

| Config | Type | n | Rappel@1 | Rappel@5 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | comparaison | 3 | 1.000 | 1.000 | 1.000 |
| bm25_fenetre | defaut | 3 | 0.333 | 1.000 | 0.667 |
| bm25_fenetre | exception | 3 | 0.333 | 0.667 | 0.500 |
| bm25_fenetre | parametre | 4 | 1.000 | 1.000 | 1.000 |
| bm25_fenetre | reformulation | 4 | 0.000 | 0.000 | 0.000 |
| bm25_symbole | comparaison | 3 | 1.000 | 1.000 | 1.000 |
| bm25_symbole | defaut | 3 | 0.333 | 1.000 | 0.667 |
| bm25_symbole | exception | 3 | 0.333 | 0.667 | 0.500 |
| bm25_symbole | parametre | 4 | 1.000 | 1.000 | 1.000 |
| bm25_symbole | reformulation | 4 | 0.000 | 0.000 | 0.000 |
| dense_fenetre | comparaison | 3 | 1.000 | 1.000 | 1.000 |
| dense_fenetre | defaut | 3 | 1.000 | 1.000 | 1.000 |
| dense_fenetre | exception | 3 | 0.667 | 1.000 | 0.778 |
| dense_fenetre | parametre | 4 | 0.750 | 1.000 | 0.875 |
| dense_fenetre | reformulation | 4 | 0.000 | 0.500 | 0.188 |
| dense_symbole | comparaison | 3 | 1.000 | 1.000 | 1.000 |
| dense_symbole | defaut | 3 | 1.000 | 1.000 | 1.000 |
| dense_symbole | exception | 3 | 0.000 | 1.000 | 0.389 |
| dense_symbole | parametre | 4 | 0.750 | 1.000 | 0.875 |
| dense_symbole | reformulation | 4 | 0.250 | 0.500 | 0.333 |
| hybride_fenetre | comparaison | 3 | 1.000 | 1.000 | 1.000 |
| hybride_fenetre | defaut | 3 | 1.000 | 1.000 | 1.000 |
| hybride_fenetre | exception | 3 | 0.667 | 0.667 | 0.714 |
| hybride_fenetre | parametre | 4 | 1.000 | 1.000 | 1.000 |
| hybride_fenetre | reformulation | 4 | 0.000 | 0.250 | 0.083 |
| hybride_symbole | comparaison | 3 | 1.000 | 1.000 | 1.000 |
| hybride_symbole | defaut | 3 | 1.000 | 1.000 | 1.000 |
| hybride_symbole | exception | 3 | 0.333 | 0.667 | 0.556 |
| hybride_symbole | parametre | 4 | 1.000 | 1.000 | 1.000 |
| hybride_symbole | reformulation | 4 | 0.000 | 0.250 | 0.125 |

## Latence de recherche sur index préparé

| Config | n | Médiane (ms) | p95 (ms) |
|---|---|---|---|
| bm25_fenetre | 20 | 0.735 | 1.155 |
| bm25_symbole | 20 | 0.410 | 0.660 |
| dense_fenetre | 20 | 19.355 | 24.143 |
| dense_symbole | 20 | 22.488 | 32.756 |
| hybride_fenetre | 20 | 34.038 | 53.626 |
| hybride_symbole | 20 | 30.766 | 53.875 |
