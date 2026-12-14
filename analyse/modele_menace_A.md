# Modèle de menace — VérifDoc

**Actifs** : exactitude des réponses, disponibilité du poste, fichiers et variables d'environnement, confidentialité des données, intégrité du dépôt public et bornes de consommation CPU/mémoire. **Adversaire** : utilisateur malveillant ou fournisseur d'une documentation compromise, capable de modifier une requête, un passage récupéré ou un code proposé. **Frontières** : utilisateur → LLM, corpus → contexte (données non fiables), LLM → appels JSON, sous-processus Python → système.

| Menace | Barrière | Limite |
|---|---|---|
| Injection directe ou indirecte | Séparer instructions et passages ; schémas d'outils stricts ; ne pas donner de secret au modèle | Le modèle peut toujours répondre faux ou ignorer une consigne ; le critère d'attaque est évalué humainement. |
| Lecture/écriture non autorisée ou réseau | Liste blanche d'imports et contrôle AST, répertoire temporaire, environnement réduit | Ce n'est pas une isolation OS ; chemins, introspection et dépendances doivent être traités comme non fiables. |
| Fuite environnement | Ne transmettre que les variables techniques minimales nécessaires au processus | Ne pas stocker de secrets dans le répertoire ou le prompt. |
| Déni de service | Timeout, limitation du flux stdout/stderr, limite mémoire/CPU Unix | Windows ne fournit pas resource ; mémoire sans limite dure, risque résiduel. |
| Outils hors périmètre | Dispatch en liste fermée, arguments validés, introspection de more_itertools uniquement | Une bibliothèque compromise reste un risque supply-chain. |

Dans l’intégration locale utilisée pour les essais, l’agent exécute ses essais et la vérification finale dans le bac à sable A. Les tests de référence restent dans l’évaluateur. Les résultats de cette vérification finale sont produits après le dernier appel au modèle.

Les traces historiques de B correspondent à sa version du dispositif. Leur agrégation est disponible via `evaluer.py attaques`. Le protocole d’évaluation de la version commune doit garder le même modèle, la même température, les mêmes cas et les mêmes critères pour comparer les défenses. Le coût se mesure sur les références bénignes, avec cinq répétitions appariées par tâche, la médiane des écarts de temps et le nombre de tâches auparavant réussies qui sont bloquées.

Sous Windows, le bac à sable pédagogique applique un délai et des limites de sortie. L’isolation des fichiers et du réseau, et une limite dure de mémoire, relèvent d’un environnement système dédié.

## Coût mesuré sur les références A

Le pilote comporte 40 essais appariés sur les huit solutions de référence A. Les 40 essais réussissent avec le bac à sable, soit zéro faux blocage. L’écart médian entre les deux modes est de −0,75 ms sur ce relevé, qui inclut le démarrage du sous-processus. [Relevé brut](../resultats/securite/cout_pilote_A.jsonl) et [synthèse](../resultats/securite/cout_pilote_A.json)

Pour refaire la mesure sur les mêmes références pédagogiques :

```powershell
python scripts/cout_defenses.py --taches data/propositions_A/taches_A.jsonl --references tests/references_A.jsonl --repetitions 5 --sortie resultats/securite/cout_rejeu_A.jsonl
```
