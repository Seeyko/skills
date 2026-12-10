---
name: memory-first
description: Lire ce qu'une mémoire MCP a déjà appris sur un sujet avant de commencer une tâche, et y noter ce qu'on apprend en route. À utiliser au début d'une tâche quand une mémoire est branchée, et chaque fois que l'humain corrige un agent.
---

# La mémoire d'abord

Une mémoire MCP garde des leçons courtes, rangées par sujet (des outils du type `lessons_read`, `lesson_add`, `lesson_revise`, `lesson_retire`). Elle évite de refaire l'erreur qu'un autre agent a déjà payée. Sans mémoire branchée, ce skill ne sert pas : lis directement le skill de la tâche.

## Au début d'une tâche
1. Choisis l'espace de la mémoire : celui du projet, sinon celui de la personne.
2. Lis les leçons des sujets que la tâche touche. Les noms de sujets sont ceux que la mémoire contient déjà : liste-les plutôt que de les deviner.
3. Quand une leçon renvoie à une page (un skill, un fichier du projet), ouvre-la : la leçon est le rappel, la page est le détail.
4. Quand une leçon change ce que tu fais, dis-le en une ligne.

## Pendant et à la fin
- L'humain te corrige ou te dit une préférence sur sa façon de travailler : ajoute la leçon tout de suite, pas à la fin.
- Si la leçon vaut pour d'autres projets, propose aussi de l'écrire dans le skill du sujet de ce dépôt ([`distill-practice`](../distill-practice/SKILL.md)).
- Un fait de la vie de la personne (un projet, un budget, une machine) va dans une note de la mémoire, jamais dans ce dépôt.

## Une bonne leçon
- **La règle**, en une ou deux phrases à l'impératif, applicable sans connaître l'histoire.
- **Quand** elle s'applique, dit comme un agent le reconnaîtra.
- **Pourquoi**, et **comment vérifier** qu'elle est suivie.
- Pas de leçon pour un fait d'un jour (un id, l'état d'une PR) : il sera faux demain.
- Une leçon fausse se révise ou se retire. On ne la laisse pas à côté de sa correction.
