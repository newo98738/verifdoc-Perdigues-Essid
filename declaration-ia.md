# Déclaration d’usage de l’IA — contribution A

Cette section couvre le travail d’Owen Perdigues. Elle est destinée à la déclaration commune du binôme.

ChatGPT a aidé à produire les premières versions des scripts de nettoyage du corpus, de tokenisation, de recherche, de LoRA, de bac à sable et de reproduction. 

J'ai rédigé les 18 questions personnelles. Codex a proposé les réponses attendues et les preuves à partir de la documentation et d’exemples vérifiés sur `more-itertools` 11.2.1. La relecture croisée de ces annotations reste à faire. [Questions personnelles A](data/questions_A_a_relire.jsonl)

Codex a aidé à vérifier les scripts, relancer les mesures locales, contrôler les sorties, préparer les tableaux et rassembler les faits utilisables dans le rapport. Il a également calculé les rangs du relevé des huit échecs pilotes. Les causes et les recommandations sont à argumenter par le binôme. [Relevé des échecs](analyse/echecs_A_pilote.md)

Un problème concret de la version proposée par l’IA concernait la latence de recherche dense. La première mesure incluait le chargement du modèle E5 et l’encodage du corpus. L’ordre des appels dans le code a permis de repérer le problème. L’index dense est désormais préparé avant de démarrer le chronométrage par question. [Script corrigé](scripts/recherche.py) · [Résultats bruts du rejeu](resultats/rag/recherche_pilote_A_complet.jsonl)
