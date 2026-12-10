---
name: ci-cd
description: Monter, accélérer ou réparer une CI et un déploiement continu (workflows, runners, cache, tests lents, déploiement depuis main). À lire au démarrage d'un projet, avant de toucher un workflow, quand une PR attend trop, quand un rouge revient, ou avant d'acheter des machines de CI.
---

# La CI et le déploiement

La CI est la barrière qui permet à des agents de fusionner seuls. Elle doit être stricte et rapide à la fois. Quand les deux tirent en sens contraire, on garde la rigueur et on cherche la vitesse ailleurs.

Si une mémoire MCP est branchée, lis d'abord ses leçons sur la CI ([`memory-first`](../memory-first/SKILL.md)). La stack et Bun sont dans [`pick-stack`](../pick-stack/SKILL.md).

## Les principes
1. **Une fusion sur `main` déploie, et « main vert » veut dire « déployé ».** Il n'y a qu'un chemin vers la prod : la CI de `main`. Une version (un paquet, un CLI) sort aussi par là, jamais à la main. Pour dire que `main` est vert, regarde le dernier commit et son déploiement, pas le dernier run terminé. *Pourquoi* : un vieux run vert peut cacher une prod qui n'avance plus.
2. **On n'affaiblit jamais la barrière pour aller plus vite.** Pas de test retiré, de seuil baissé ni de check rendu facultatif : on réorganise le travail autour. *Pourquoi* : une barrière molle, et chaque fusion redevient une décision humaine.
3. **Zéro test instable.** Un test qui passe une fois sur deux a une cause : on la corrige. Pas de relance automatique, pas de délai rallongé, pas de test sauté. Un rouge se comprend en lisant le résumé du job.
4. **Un même état du code se prouve une fois.** Si la PR a déjà tout prouvé pour exactement ce code, `main` ne rejoue pas tout. Une PR de doc ne lance pas les tests de bout en bout. *Pourquoi* : le travail en double est le premier gisement de vitesse, et il ne coûte rien en sûreté.
5. **Finir avant de commencer, et `main` passe devant.** Les jobs d'une PR presque verte passent avant ceux d'une PR qui commence, et une PR ne retarde jamais un déploiement.
6. **La CI ne tourne pas sur la machine de prod.** Seul le déploiement y passe : des tests qui saturent le processeur ralentissent les vrais utilisateurs.
7. **La CI se traite comme un produit.** Mesure sur beaucoup de runs avant de choisir : où part le temps (attente d'une machine, installation, une suite précise). Retire du travail avant d'ajouter des machines. *Pourquoi* : l'intuition se trompe presque toujours de goulot.
8. **Chaque étape a une limite de temps courte**, pour qu'une installation bloquée échoue vite au lieu d'attendre une heure.
9. **Chaque service a un contrôle de santé**, même un site statique : sinon c'est un utilisateur qui découvre la panne.
10. **Chaque test prouve une chose, une fois, sans temps mort.** Un test qui refait ce qu'un autre prouve part. Un test attend l'état qu'il vérifie, jamais une durée fixe, et prépare ses données directement plutôt que de rejouer un parcours lent. Une PR ne lance que les tests de ce qu'elle touche.
11. **Un audit régulier cherche les gains** : relire les derniers runs et les nouveaux outils, et proposer des améliorations mesurées.

## Les questions à te poser
- Quel est le chemin unique vers la prod, et qui peut le court-circuiter ?
- Que doit prouver la barrière pour qu'un agent fusionne seul ? Quelles surfaces (paiement, sécurité, migration, la CI elle-même) gardent un humain ?
- Ce job prouve-t-il quelque chose qui n'a pas déjà été prouvé pour ce même code ?
- Où part vraiment le temps, mesuré ? Attente, installation ou tests ?
- Ce gain retire-t-il du travail, ou desserre-t-il un contrôle ?
- Combien coûte cette machine ou ce service sur plusieurs années, face au temps gagné ?
- Si ce test rougit, saura-t-on pourquoi en lisant le résumé du job ?

## Rendre un chantier de CI
Un compte rendu avant et après, avec les durées mesurées (médiane et pire cas) et la raison de chaque changement ([`present-work`](../present-work/SKILL.md)).
