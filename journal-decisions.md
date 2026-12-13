# Journal de décisions

## 2026-12-13 — Entraînement et évaluation LoRA sur le CPU local

Le pilote utilise SmolLM2-360M-Instruct, trois époques, un rang de 8 et une graine de 42. Il a été exécuté sous Windows sur CPU avec six threads PyTorch. La longueur maximale est de 768 tokens et le taux d’apprentissage vaut 0,0002.

Les jeux fournis par Hiba proviennent du commit `54c1b78` de la branche `Essid`. Sur les 150 exemples du fichier d’entraînement, 15 sont réservés à la validation. Le pilote utilise donc 135 exemples pour l’optimisation et conserve les 30 exemples du fichier de test pour la comparaison avant/après. Le fichier `resultats/lora.json` fournit les empreintes des données, la révision du modèle et les pertes. Un jeu de validation indépendant permet de conserver les 150 exemples pour l’optimisation dans une prochaine mesure.

Pour rejouer l’entraînement, fournir les fichiers `train.jsonl` et `test.jsonl` de cette révision à `scripts/lora.py` via `--train` et `--test`. L’adaptateur est produit dans `artifacts/lora_adapter/`. `python evaluer.py format resultats/format.jsonl --bib more_itertools` régénère le tableau des 60 sorties enregistrées.

Le calcul et le comptage PyTorch donnent 819 200 paramètres entraînables. Le correcteur retrouve 0 sortie JSON valide sur 30 avant adaptation et 30 sur 30 après. Il reconnaît 24 des 30 symboles comptés dans les sorties après LoRA.

## 2026-12-13 — Ordre d’intégration de la recherche et de la tokenisation

Le moteur et le pilote de recherche du lot 4 ont été intégrés avant la tokenisation du lot 2. `scripts/tokenisation.py` utilise le moteur pour sélectionner les cinq passages du prompt RAG mesuré. Les résultats de recherche et de tokenisation utilisent le même jeu de questions pilote A.
