# VérifDoc

VérifDoc est un projet de LLM du groupe 6 de l’ENSTA. Owen Perdigues (A) et Hiba Essid (B) développent un assistant local qui répond à des questions sur `more-itertools` 11.2.1, cite la documentation et propose du code Python vérifiable.

Le corpus, ses sources et sa licence sont dans [data/](data/). Le [plan du binôme](modeles/livrable-1-plan.docx) décrit la répartition des lots. Le [manifeste](verifdoc.json) indique les modèles et le matériel utilisé.

## Installation sous Windows

Utiliser Python 3.12 depuis un terminal PowerShell ouvert à la racine du dépôt.

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m pip check
```

Le poste de référence pour les essais A utilise un Intel Core Ultra 7 155H, 31,5 Gio de RAM et une inférence sur CPU. Les scripts de génération et d’agent utiliseront Ollama en local. Les modèles prévus pour ces essais sont `qwen3:1.7b` et, pour les essais légers, `qwen3:0.6b`.

## Validation et reproductibilité

Les scripts enseignants permettent de consulter les commandes d’évaluation et de vérifier la structure du dépôt.

```powershell
& .\.venv\Scripts\python.exe evaluer.py --help
& .\.venv\Scripts\python.exe verifier_depot.py .
```

### Reproduire les résultats du pilote A

Depuis la racine du dépôt, après l’installation :

```powershell
& .\.venv\Scripts\python.exe scripts/reproduire.py --rapide
```

La commande lit les sorties sauvegardées dans `resultats/`. Elle régénère le [tableau de tokenisation](resultats/tableaux/tokenisation.md), le [tableau de recherche pilote](resultats/tableaux/recherche_pilote_A_complet.md), la [comparaison LoRA avant/après](resultats/tableaux/format.md) et les [courbes de pertes](resultats/figures/lora_pertes.svg). Le relevé du coût des défenses est recopié depuis [la mesure enregistrée](resultats/securite/cout_pilote_A.json).

L’[état de reproduction](resultats/tableaux/etat.md) indique les résultats disponibles et les fichiers attendus pour les expériences communes. Les 20 questions utilisées dans les pilotes de recherche et de tokenisation sont des propositions IA à relire.

## Licence

La licence du projet figure dans [LICENSE](LICENSE). La documentation de `more-itertools` conserve sa propre [notice de licence](data/LICENSE-more-itertools). Les modèles conservent leurs licences respectives.
