# <Nom du site>

<Une phrase : ce que fait le site.> En ligne sur `https://<sous-domaine>.<ton-domaine>`, servi par nginx sur Dokploy.

## Avant toute tâche
- Si une mémoire MCP est branchée, lis ses leçons sur la façon de travailler, le texte, le design et le site.

## Les règles
- **Ultra simple** : des fichiers HTML et CSS servis tels quels par nginx. Pas de framework, pas de build, pas de `package.json`. Une bibliothèque vient par un `<script>`. Si un outil devient indispensable, c'est Bun, jamais npm.
- `main` est la prod : une branche, une PR, jamais de push sur `main`.
- **Présente chaque travail fini** pour un non-technique : un titre humain, une description courte, des captures ou un diagramme, puis le lien vers le détail (skill `present-work`).
- Vérifie chaque changement dans un vrai navigateur, sur téléphone et sur ordinateur, et regarde la console.
- Le texte suit le skill `write-copy`, l'interface suit `design-interface`. Pas d'eyebrow, pas de phrases d'aide, un seul CTA par écran.
- Pas de documentation à côté du harnais : ce que les agents doivent savoir va dans ce fichier ou un skill.
- Aucun secret dans le dépôt. Les variables vivent dans l'environnement du service Dokploy.
- DNS : le CLI ou l'API du registrar, après un instantané de la zone. Jamais à la main.

## Lancer en local
```bash
python3 -m http.server 8000 --directory www
```
