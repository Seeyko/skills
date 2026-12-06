---
name: ci-cd
description: Monter, accélérer ou réparer une CI et un déploiement continu (workflows, runners, cache, tests lents, deploy depuis main). À lire au démarrage d'un projet, avant de toucher un workflow, quand une PR attend trop, quand un rouge revient, ou avant d'acheter des machines de CI.
---

# La CI et le déploiement

La CI est le rempart qui laisse des agents fusionner seuls. Elle doit être dure et rapide à la fois. Quand les deux tirent en sens contraire, on garde la dureté et on cherche la vitesse ailleurs.

Avant tout : skill [`memory-first`](../memory-first/SKILL.md) (sujets `ci`, `work.agents`). La stack et l'outil JavaScript (Bun) sont dans [`pick-stack`](../pick-stack/SKILL.md).

## Les principes

1. **Une fusion sur `main` déploie, et « main vert » veut dire « déployé ».** Un seul chemin vers la prod : la CI de `main`. Une version (paquet, CLI, serveur MCP) sort par ce même chemin, jamais à la main. Pour dire que `main` est vert, regarde le commit de tête et son déploiement, pas le dernier run terminé. *Pourquoi* : des tests annulés à répétition ou un vieux run vert cachent une prod qui n'avance plus.

2. **On n'affaiblit jamais la barrière pour aller plus vite.** Pas de test retiré, de seuil baissé, de check rendu facultatif. On réorganise le travail autour : runners, découpage, cache. *Pourquoi* : c'est la barrière qui permet aux agents de fusionner sans relecture humaine. Une barrière molle, et chaque fusion redevient une décision humaine.

3. **Zéro test instable.** Un test qui passe une fois sur deux n'est pas déterministe : on corrige sa cause. Jamais de relance automatique, de délai rallongé ni de skip. Un rouge se lit dans le résumé du job, sans artefact à télécharger. Détail dans [`work-with-agents`](../work-with-agents/references/rules.md).

4. **Un même état du code se prouve une fois.** Une PR qui a tout joué n'a pas à tout rejouer sur `main` si l'arbre est le même : la preuve se range sous l'empreinte du contenu, et un arbre déjà vert sort vert en quelques secondes. Une PR de doc ne paie pas les tests de bout en bout : chaque workflow se déclenche sur les chemins qu'il couvre. Plusieurs petites PR peuvent partir en lot et payer la CI complète une seule fois. *Pourquoi* : le travail en double est le premier gisement de vitesse, et il ne coûte rien en sûreté.

5. **Finir avant de commencer, et `main` ne fait pas la queue.** Les jobs d'une PR presque verte passent avant ceux d'une nouvelle PR longue. `main` a sa propre voie : une PR ne doit jamais retarder un déploiement. *Pourquoi* : une PR qui attend son dernier job bloque quelqu'un ; une PR qui commence n'attend encore personne ; et un merge qui met une heure à partir en prod ralentit tout le monde.

6. **La CI ne tourne pas sur la machine de prod.** Seul le déploiement y passe. *Pourquoi* : une suite de tests qui sature le CPU ralentit les vrais utilisateurs.

7. **La CI se traite comme un produit.** Mesure sur des centaines de runs avant de choisir : où part le temps (l'attente d'une machine, l'installation, une suite précise). Retire du travail avant d'ajouter des machines. Compare le coût d'un service payant à celui d'une machine sur trois ou quatre ans. Un run qui passe de 1 min 30 à 20 s compte : il revient des milliers de fois. *Pourquoi* : l'intuition se trompe presque toujours de goulot.

8. **Chaque étape a un plafond court.** Une installation bloquée échoue en quelques minutes au lieu d'attendre une heure.

9. **Chaque service a un contrôle de santé**, même un site statique. *Pourquoi* : sans lui, une panne se découvre par un utilisateur.

10. **Un audit régulier cherche les gains.** Une tâche planifiée relit les derniers runs et les nouveaux outils, et propose des améliorations mesurées. *Pourquoi* : les outils changent chaque semaine, et un gain sorti il y a quinze jours peut battre tout ce qu'on a fait.

11. **Chaque test prouve une vraie fonctionnalité ou un vrai cas limite, une seule fois, sans temps mort.** Un test qui refait ce qu'un autre prouve déjà part. Un test attend l'état qu'il vérifie, jamais une durée fixe. Il prépare ses données directement, sans rejouer à chaque fois un parcours lent (une saisie, une connexion) qu'un seul test suffit à couvrir. Une PR ne lance que les tests de ce qu'elle touche. *Pourquoi* : une PR doit répondre en minutes. Couper les doublons et les attentes accélère sans rien retirer de la preuve.

## Les questions à se poser

- Quel est le chemin unique vers la prod, et qui peut le court-circuiter ?
- Qu'est-ce que la barrière doit prouver pour qu'un agent fusionne seul ? Quelles surfaces (paiement, sécurité, migration, la CI elle-même) gardent un humain ?
- Ce job prouve-t-il quelque chose qui n'a pas déjà été prouvé pour ce même contenu ?
- Où part vraiment le temps, mesuré sur des centaines de runs ? Attente, installation, ou tests ?
- Ce gain retire-t-il du travail, ou desserre-t-il un contrôle ?
- Ce test prouve-t-il une fonctionnalité ou un cas limite que rien d'autre ne prouve ? Qu'attend-il, et combien de fois rejoue-t-il le même parcours lent ?
- Combien coûte cette machine ou ce service sur trois ans, face au temps gagné ?
- Si ce test rougit une fois, saura-t-on pourquoi en lisant le résumé du job ?

## Rendre un chantier de CI
Un compte rendu avant et après, avec un tableau des durées mesurées (médiane et pire cas) et la raison de chaque changement ([`present-work`](../present-work/SKILL.md)). Une étude de cas : [`references/case-study.md`](references/case-study.md).
