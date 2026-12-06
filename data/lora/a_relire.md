# Relecture manuelle des exemples LoRA (30 au moins, exigence du lot 1)

> À remplir PAR HIBA après relecture réelle. Ne rien cocher sans avoir lu l'exemple.

Pour chaque ligne : (1) la réponse dit-elle vrai par rapport à la docstring ? (2) le code s'exécute-t-il et fait-il ce qui est annoncé ? (3) la citation `[id#n]` désigne-t-elle le bon passage ? (4) le français est-il correct ?

Si tu corriges un exemple, change-le dans `scripts/generer_lora.py` (ou dans le .jsonl), mets `oui` et la raison : ce compte alimente « annotations corrigées comptées ».

| # | Fichier:ligne | Question | Sortie du code (calculée) | Corrigé ? | Raison |
|---|---|---|---|---|---|
| 1 | train.jsonl:83 | Comment utiliser more_itertools.first_true ? | `6` |  |  |
| 2 | train.jsonl:39 | Comment utiliser more_itertools.ilen ? | `5` |  |  |
| 3 | train.jsonl:102 | Comment trouver le premier élément qui satisfait une condition avec more_itertools ? | `6` |  |  |
| 4 | train.jsonl:13 | Donne un exemple d'appel de more_itertools.sliced. | `[(1, 2, 3), (4, 5, 6)]` |  |  |
| 5 | train.jsonl:19 | Comment calculer avec more_itertools.window_sum une somme sur fenêtre glissante ? | `(pas de code : fonction inexistante)` |  |  |
| 6 | train.jsonl:138 | Comment commencer un nouveau segment à chaque élément particulier avec more_itertools ? | `[['O', 'n', 'e'], ['T', 'w', 'o']]` |  |  |
| 7 | train.jsonl:25 | Comment utiliser more_itertools.chunk_by ? | `(pas de code : fonction inexistante)` |  |  |
| 8 | train.jsonl:94 | Comment utiliser more_itertools.first ? | `0` |  |  |
| 9 | train.jsonl:150 | Comment repérer les valeurs qui se répètent avec more_itertools ? | `['s', 'i', 's', 's', 'i', 'p', 'i']` |  |  |
| 10 | train.jsonl:15 | Comment utiliser more_itertools.roundrobin ? | `['A', 'D', 'E', 'B', 'F', 'C']` |  |  |
| 11 | train.jsonl:130 | Donne un exemple d'appel de more_itertools.padded. | `[1, 2, 3, '?', '?']` |  |  |
| 12 | train.jsonl:55 | Comment utiliser more_itertools.all_equal ? | `True False` |  |  |
| 13 | train.jsonl:10 | Comment utiliser more_itertools.consecutive_groups ? | `[[1, 2, 3], [10, 11], [20]]` |  |  |
| 14 | train.jsonl:23 | Comment parcourir toutes les fenêtres complètes de n éléments avec more_itertools ? | `[(0, 1, 2, 3), (1, 2, 3, 4), (2, 3, 4, 5)]` |  |  |
| 15 | train.jsonl:112 | Donne un exemple d'appel de more_itertools.interleave_longest. | `[1, 4, 6, 2, 5, 7, 3, 8]` |  |  |
| 16 | train.jsonl:108 | Donne un exemple d'appel de more_itertools.batched. | `[('A', 'B', 'C'), ('D', 'E', 'F'), ('G',)]` |  |  |
| 17 | train.jsonl:18 | Donne un exemple d'appel de more_itertools.unique_justseen. | `['A', 'B', 'C', 'D', 'A', 'B']` |  |  |
| 18 | train.jsonl:62 | Comment vérifier que tous les éléments sont identiques avec more_itertools ? | `True False` |  |  |
| 19 | train.jsonl:24 | Comment utiliser more_itertools.ichunked ? | `[[0, 1, 2], [3, 4, 5], [6]]` |  |  |
| 20 | train.jsonl:142 | Donne un exemple d'appel de more_itertools.all_unique. | `False True` |  |  |
| 21 | test.jsonl:14 | Je dois utiliser interleave_longest, montre-moi comment. | `[1, 4, 6, 2, 5, 7, 3, 8]` |  |  |
| 22 | test.jsonl:2 | Peux-tu m'expliquer more_itertools.interleave avec un court exemple ? | `[1, 4, 6, 2, 5, 7]` |  |  |
| 23 | test.jsonl:27 | Peux-tu m'expliquer more_itertools.dedupe avec un court exemple ? | `(pas de code : fonction inexistante)` |  |  |
| 24 | test.jsonl:19 | Je dois utiliser more_itertools.batch_by_size, montre-moi comment. | `(pas de code : fonction inexistante)` |  |  |
| 25 | test.jsonl:4 | Que fait la fonction strip de more_itertools ? | `[1, 2]` |  |  |
| 26 | test.jsonl:8 | Que fait la fonction chunked de more_itertools ? | `[[0, 1, 2], [3, 4, 5], [6]]` |  |  |
| 27 | test.jsonl:21 | Je dois utiliser transpose, montre-moi comment. | `[(1, 11), (2, 22), (3, 33)]` |  |  |
| 28 | test.jsonl:24 | Comment utiliser more_itertools.zip_longest_fill ? | `(pas de code : fonction inexistante)` |  |  |
| 29 | test.jsonl:28 | Peux-tu m'expliquer more_itertools.consecutive_groups avec un court exemple ? | `[[1, 2, 3], [10, 11], [20]]` |  |  |
| 30 | test.jsonl:29 | Peux-tu m'expliquer more_itertools.running_mean avec un court exemple ? | `[1.0, 1.5, 2.0, 2.5]` |  |  |
