# Corpus more-itertools 11.2.1

Le corpus provient du fichier `donnees/corpus/more_itertools.jsonl` du kit pédagogique VérifDoc, extrait par `outils/extraire_doc.py` de more-itertools 11.2.1. La version installée fournit le texte de la licence MIT et l'avis de copyright d'Erik Rose dans [LICENSE-more-itertools](LICENSE-more-itertools).

- Documentation du projet : https://more-itertools.readthedocs.io/
- Distribution : https://pypi.org/project/more-itertools/11.2.1/
- Dépôt : https://github.com/more-itertools/more-itertools

Le corpus original est conservé dans `data/propositions_A/corpus_source.jsonl`. `scripts/preparer_donnees_A.py` normalise les retours à la ligne, retire les adresses mémoire des signatures et déduplique par identifiant. Les 183 entrées incluent fonctions, classes, modules et méthodes. Le fichier `resultats/corpus.json` donne les comptages sur les signatures et les docstrings. `scripts/tokenisation.py` compte les tokens par entrée, sans tokens spéciaux.

Pour reproduire le nettoyage et les comptages du corpus depuis la racine du dépôt :

```powershell
python scripts/preparer_donnees_A.py --corpus-seul
```

Le corpus actuel couvre les signatures et docstrings du kit. Le complément du guide utilisateur reste à intégrer avec sa version et sa source.
