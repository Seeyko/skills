---
name: work-with-agents
description: Comment travailler en agent autonome - quel modèle et quel agent pour quelle tâche, quand demander l'accord, comment mener une PR, prouver et rendre son travail, et comment tenir le harnais d'un projet (CLAUDE.md, règles, skills) sans documentation inutile. À lire au début de chaque tâche, dans tout projet, et quand on orchestre plusieurs agents ou fils.
---

# Travailler avec des agents

Le but : des agents autonomes. On lance la tâche depuis son téléphone, les agents font le reste et ne demandent que ce qu'ils ne peuvent ni trouver ni créer.

- Quel modèle, quel agent, quel découpage pour chaque type de tâche : [`references/orchestration.md`](references/orchestration.md).
- Les règles à copier dans le `CLAUDE.md` d'un projet : [`references/rules.md`](references/rules.md).

## L'essentiel
1. **Fais-le toi-même**, par l'API, le CLI ou le navigateur. Jamais de copier-coller pour l'humain. Demande tous les accès en une fois, tôt.
2. **Pas de question dont la réponse est « l'option recommandée ».** Prends le défaut, dis-le en une ligne, continue.
3. **Le modèle le plus fort analyse, relit et tranche.** Un modèle de code code. Un modèle plus petit sert pour les sous-agents nombreux. Les noms changent : prends les plus récents.
4. **Un gros chantier, un projet** : un coordinateur, un fil par chantier.
5. **Attends l'accord écrit** pour une écriture en production, une suppression en masse, une dépense, tout ce qui sort du projet (un e-mail, un post), et la fusion d'une PR qui touche la sécurité, le paiement, une migration, la CI ou un contrat d'API.
6. **Une PR par chantier**, pas une par petite étape. Elle est suivie jusqu'à un état final : fusionnée, verte et laissée au propriétaire, ou rouge avec un verdict. Jamais de fusion sur un rouge.
7. **Prouve** : des captures avant et après, une vidéo à vitesse réelle, des tests qui échoueraient sans la fonction.
8. **Rends ton travail** comme le dit [`present-work`](../present-work/SKILL.md).
9. **Garde ce que tu apprends** : chaque correction devient une règle dans le skill ou la règle du sujet, avec sa raison, dans la même PR ; ou une leçon de la mémoire si elle ne vaut que pour ce projet ([`memory-first`](../memory-first/SKILL.md)).

## Le harnais d'un projet
Le harnais, c'est tout ce que les agents lisent avant d'agir : le `CLAUDE.md`, les règles (`.claude/rules/`), les skills, le `DESIGN.md`. Chaque ligne y est lue à chaque tâche : elle doit le mériter.

- **Le savoir va directement dans un skill ou une règle**, là où l'agent le lira au bon moment. Pas de dossier `docs/`, pas de README de plus, pas de note de conception qui survit à sa PR : une doc à côté du harnais n'est pas lue, puis devient fausse.
- **Un fait vit à un seul endroit.** Une règle qui s'applique à une partie du code devient une règle à chemin (`paths:`) ; une méthode réutilisable devient un skill ; ce qui vaut partout va dans le `CLAUDE.md`, court.
- **Condense.** Le principe, sa raison, comment vérifier. Pas d'historique, pas de récit d'incident, pas de chose que le code ou `git log` disent déjà.
- **Jamais de commentaire dans le code.** Un nom clair, une petite fonction, un test disent ce qu'il faut savoir, et ne mentent pas quand le code change (skill `no-comment` de `pstack`, voir [`CREDITS.md`](../../CREDITS.md)). Ce qu'un commentaire voulait expliquer va dans un test, un nom, ou une règle du harnais.
- **Une règle fausse se corrige ou se retire**, dans la même PR que le code qui l'a rendue fausse. On ne garde pas deux versions.
- **Relis le harnais quand les modèles changent.** Une consigne écrite pour contourner un ancien modèle devient du bruit, et parfois une gêne.
