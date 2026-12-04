# Étude de cas : une CI divisée par quatre en une journée

Une plateforme web et mobile (API Go, web React, Postgres), toute sa CI sur un seul vieux Mac de bureau, sans budget machine. Les réponses ci-dessous sont celles de ce projet : un autre projet arrivera à d'autres, en se posant les mêmes questions ([`../SKILL.md`](../SKILL.md)).

## Mesurer d'abord
Un agent a lu les 600 derniers runs. Deux goulots : les tests de bout en bout, et l'attente d'un CPU libre. Les tests eux-mêmes n'étaient presque jamais le problème.

## Ce qui a été retiré

| Étape | Avant | Après | Comment |
|---|---|---|---|
| Vérification des types | 9 min (médiane) | 6 s | le vérificateur natif de Bun au lieu du compilateur JavaScript |
| Lint | 47 s, 9 min sans cache | 1 s à chaud | la clé du cache ne hache plus tout le lockfile, seulement ce que le lint lit |
| Tests rapides | 116 s | 36 s | plus d'isolation d'un fichier à l'autre, puis tout sous `bun test` |
| Les cinq vérifications du web | la somme | la plus longue | lancées en parallèle, un verdict et une durée par vérification dans le résumé du job |
| Remise à zéro entre deux tests de bout en bout | 467 ms | 50 ms | on ne vide que les tables qui ont des lignes |
| Tests d'intégration base de données | 13,5 min | 5,5 min | les migrations dans une seule session, des bases modèles gardées entre les runs |
| Installation des dépendances | 1 à 2 min par job | moins d'une seconde | le cache placé là où Bun peut faire des liens au lieu de copier |

## Ce qui a été réorganisé
- Chaque PR jouait le même cœur de ~470 tests de bout en bout, quel que soit le diff. Elle joue maintenant les tests touchés par son diff ; `main` et la nuit jouent tout.
- Un seul runner servait `main` et les PR : une PR pouvait retarder un déploiement de 70 à 96 minutes. `main` a maintenant sa voie.
- Un état du code déjà prouvé vert ne se rejoue pas : il sort vert en ~20 s.
- La suite de bout en bout est découpée en deux par durée, sur deux runners de plus.

## Ce qui a été refusé
- Alléger la barrière pour gagner du temps.
- Faire tourner la CI sur le serveur de prod.
- Supprimer des tests : un agent a relu des milliers de cas et n'a presque rien trouvé à couper. Le temps n'était pas là.

## Le résultat
Une PR passe du push au vert en ~10 min au lieu de 45, et un merge part en prod en 27 min au lieu de 70 à 96, barrière complète comprise. Une tâche planifiée relit chaque semaine les runs et les nouveautés du marché pour chercher la suite.

## Les sources
Les articles d'Owen Gretzinger et de Linear (voir [`CREDITS.md`](../../../CREDITS.md)).
