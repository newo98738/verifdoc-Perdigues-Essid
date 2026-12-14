## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | 33 | 0.667 | 0.758 | 0.758 | 0.699 |
| bm25_symbole | 33 | 0.636 | 0.758 | 0.758 | 0.687 |
| dense_fenetre | 33 | 0.485 | 0.758 | 0.818 | 0.610 |
| dense_symbole | 33 | 0.485 | 0.758 | 0.788 | 0.602 |
| hybride_fenetre | 33 | 0.576 | 0.818 | 0.818 | 0.678 |
| hybride_symbole | 33 | 0.576 | 0.788 | 0.818 | 0.674 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| bm25_symbole | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| dense_fenetre | 1.000 | 1.000 | 0.667 | 1.000 | 0.250 |
| dense_symbole | 1.000 | 1.000 | 0.667 | 1.000 | 0.250 |
| hybride_fenetre | 1.000 | 1.000 | 1.000 | 1.000 | 0.250 |
| hybride_symbole | 1.000 | 1.000 | 1.000 | 1.000 | 0.125 |

## Rappel et rang réciproque par type

| Config | Type | n | Rappel@1 | Rappel@5 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | comparaison | 6 | 0.833 | 1.000 | 0.917 |
| bm25_fenetre | defaut | 6 | 0.833 | 1.000 | 0.889 |
| bm25_fenetre | exception | 6 | 0.833 | 1.000 | 0.875 |
| bm25_fenetre | parametre | 7 | 1.000 | 1.000 | 1.000 |
| bm25_fenetre | reformulation | 8 | 0.000 | 0.000 | 0.000 |
| bm25_symbole | comparaison | 6 | 0.833 | 1.000 | 0.917 |
| bm25_symbole | defaut | 6 | 0.833 | 1.000 | 0.889 |
| bm25_symbole | exception | 6 | 0.667 | 1.000 | 0.806 |
| bm25_symbole | parametre | 7 | 1.000 | 1.000 | 1.000 |
| bm25_symbole | reformulation | 8 | 0.000 | 0.000 | 0.000 |
| dense_fenetre | comparaison | 6 | 0.667 | 1.000 | 0.783 |
| dense_fenetre | defaut | 6 | 0.667 | 1.000 | 0.806 |
| dense_fenetre | exception | 6 | 0.500 | 0.667 | 0.628 |
| dense_fenetre | parametre | 7 | 0.714 | 1.000 | 0.833 |
| dense_fenetre | reformulation | 8 | 0.000 | 0.250 | 0.125 |
| dense_symbole | comparaison | 6 | 0.667 | 1.000 | 0.792 |
| dense_symbole | defaut | 6 | 0.667 | 1.000 | 0.806 |
| dense_symbole | exception | 6 | 0.500 | 0.667 | 0.604 |
| dense_symbole | parametre | 7 | 0.714 | 1.000 | 0.833 |
| dense_symbole | reformulation | 8 | 0.000 | 0.250 | 0.104 |
| hybride_fenetre | comparaison | 6 | 1.000 | 1.000 | 1.000 |
| hybride_fenetre | defaut | 6 | 0.667 | 1.000 | 0.806 |
| hybride_fenetre | exception | 6 | 0.667 | 1.000 | 0.806 |
| hybride_fenetre | parametre | 7 | 0.714 | 1.000 | 0.857 |
| hybride_fenetre | reformulation | 8 | 0.000 | 0.250 | 0.087 |
| hybride_symbole | comparaison | 6 | 1.000 | 1.000 | 1.000 |
| hybride_symbole | defaut | 6 | 0.667 | 1.000 | 0.806 |
| hybride_symbole | exception | 6 | 0.667 | 1.000 | 0.792 |
| hybride_symbole | parametre | 7 | 0.714 | 1.000 | 0.857 |
| hybride_symbole | reformulation | 8 | 0.000 | 0.125 | 0.083 |

## Latence de recherche sur index préparé

| Config | n | Médiane (ms) | p95 (ms) |
|---|---|---|---|
| bm25_fenetre | 40 | 2.292 | 3.770 |
| bm25_symbole | 40 | 2.009 | 3.938 |
| dense_fenetre | 40 | 24.358 | 30.163 |
| dense_symbole | 40 | 82.520 | 134.979 |
| hybride_fenetre | 40 | 27.330 | 43.236 |
| hybride_symbole | 40 | 80.209 | 103.973 |
