# Skills

Ce dépôt garde une façon de construire des produits avec des agents. Il est en français. Les noms de fichiers et de skills sont en anglais.

## Avant toute tâche
- Si une mémoire MCP est branchée, lis ses leçons du sujet (skill `skills/memory-first`). Puis lis le skill qui couvre la tâche (voir `README.md`).

## Ce qui a sa place ici
- Un savoir de métier qui dure : produit, marketing, texte, design, code, architecture, façon de mener un travail.
- Pas un contournement des limites d'un modèle ou d'un outil d'aujourd'hui, pas la tuyauterie d'un produit, pas la suite d'un seul incident, pas une règle d'un seul projet. Les quatre questions sont dans `skills/distill-practice` (« Ce qui mérite d'entrer »).
- Dans le doute, n'ajoute pas.

## Comment s'écrit un skill
- **Le principe, sa raison, les questions à se poser.** Un agent qui le lit doit pouvoir arriver à une autre réponse pour un autre produit.
- **Des exemples inventés, courts et variés**, dits comme des illustrations. Jamais les vrais textes, écrans, prix ou chiffres d'une app : elle change, le skill ne suit pas, et l'agent suivant recopie une chose fausse.
- **Un humain le comprend en une lecture.** Des phrases complètes, pas de jargon interne, pas de liste de mots-clés.
- Une règle qui vaut pour tous les projets va dans un skill général (`write-copy`, `design-interface`, `work-with-agents`…), pas dans le skill d'une étape. Le skill d'une étape renvoie au skill général au lieu de le recopier.
- Une règle fausse est changée ou retirée, jamais gardée à côté de sa correction.

## La forme
- Rangé comme un plugin : `skills/<nom>/SKILL.md` (et `references/` quand un détail générique est trop long pour le skill), `agents/<nom>.md`, `templates/` et `.github/` (la CI vérifie que chaque lien pointe vers un fichier qui existe). Pas d'autre dossier.
- Minimal : un sujet vit à un seul endroit. Pas de doublon, pas de page d'index en plus du `README.md`.

## Ce dépôt reste partageable
- Aucune donnée personnelle : pas de nom de personne, de compte, d'adresse, de domaine privé, de machine, de testeur, de date de vie privée.
- Aucun secret, aucune IP, aucun e-mail.
- Aucun lien vers un contenu privé (artefact, document, conversation).

## Le texte
- Court, direct, tutoiement. Pas d'eyebrow, pas de phrases d'aide. Suis `skills/write-copy`.
