# Skills

Des skills pour construire des apps mobiles et des sites avec des agents Claude. Le dépôt est rangé comme un plugin : des **skills** (une tâche chacun), des **agents** prêts à lancer et des **modèles** de départ. Il se suffit à lui-même : clone-le et utilise-le tel quel.

Chaque skill donne un principe, sa raison et les questions à se poser. Les exemples sont inventés : ils montrent l'idée, pas la réponse d'un produit à recopier.

## Pour démarrer
1. Copie les skills et les agents qui te servent dans le `.claude/` de ton projet, ou ajoute ce dépôt comme source de skills.
2. Pour une nouvelle app, lance [`new-mobile-app`](skills/new-mobile-app/SKILL.md). Pour un site, [`new-website`](skills/new-website/SKILL.md).

## Les skills

**Pour tout projet**

| Skill | Quand |
|---|---|
| [`work-with-agents`](skills/work-with-agents/SKILL.md) | Au début de chaque tâche : quel agent pour quoi, l'accord, les PR, la preuve |
| [`present-work`](skills/present-work/SKILL.md) | Chaque fois qu'un travail est fini |
| [`write-copy`](skills/write-copy/SKILL.md) | Tout texte qu'une personne lira |
| [`design-interface`](skills/design-interface/SKILL.md) | Tout écran, toute animation, tout visuel |
| [`audience-study`](skills/audience-study/SKILL.md) | Avant d'écrire pour quelqu'un : un produit, un onboarding, une fiche, un site |
| [`design-backend`](skills/design-backend/SKILL.md) | Avant d'écrire un back-end ou une nouvelle brique |
| [`pick-stack`](skills/pick-stack/SKILL.md) | Au démarrage d'un projet, ou avant d'ajouter un service |
| [`ci-cd`](skills/ci-cd/SKILL.md) | Monter, accélérer ou réparer une CI et le déploiement depuis `main` |
| [`social-content`](skills/social-content/SKILL.md) | Les posts réseaux |
| [`launch-video`](skills/launch-video/SKILL.md) | Une vidéo de lancement ou de présentation : exemples décortiqués, timelines types, effets, son, moteur de rendu |
| [`seo-content`](skills/seo-content/SKILL.md) | Un article, un comparatif, le référencement, les citations par les IA |
| [`product-analytics`](skills/product-analytics/SKILL.md) | Ce qu'on mesure, et comment on décide avec |
| [`beta-by-sharing`](skills/beta-by-sharing/SKILL.md) | Une fonction nouvelle sort en bêta et se diffuse par le partage |
| [`memory-first`](skills/memory-first/SKILL.md) | Lire ce qu'une mémoire MCP a déjà appris avant de commencer |
| [`distill-practice`](skills/distill-practice/SKILL.md) | Extraire des fils ce qui a été demandé ou validé, et le ranger ici |

**Pour chaque étape d'une app**

| Étape | Skill |
|---|---|
| 1. Démarrer l'app | [`new-mobile-app`](skills/new-mobile-app/SKILL.md) |
| 2. L'onboarding | [`app-onboarding`](skills/app-onboarding/SKILL.md) |
| 3. Le paywall | [`app-paywall`](skills/app-paywall/SKILL.md) |
| 4. La fiche App Store | [`app-store-optimization`](skills/app-store-optimization/SKILL.md) |
| Le site de l'app | [`new-website`](skills/new-website/SKILL.md) |

## Les agents
- [`audience-researcher`](agents/audience-researcher.md) mène l'étude d'audience.
- [`copy-cutter`](agents/copy-cutter.md) et [`story-reviewer`](agents/story-reviewer.md) relisent un texte en parallèle, l'un pour couper, l'autre pour le récit.

## Le reste
- [`templates/`](templates/README.md) : le `CLAUDE.md`, le `DESIGN.md` et les fichiers de départ d'une app et d'un site.
- [`CREDITS.md`](CREDITS.md) : les skills tiers et les créateurs.

## Améliorer ces skills
1. Vérifie que la règle a sa place ici : un savoir de métier qui dure, pas un contournement d'aujourd'hui ni la suite d'un incident ([`distill-practice`](skills/distill-practice/SKILL.md), « Ce qui mérite d'entrer »).
2. Écris-la dans le skill du sujet, avec sa raison et un exemple inventé. Une règle qui vaut partout va dans un skill général, pas dans celui d'une étape.
3. Ouvre une PR.
