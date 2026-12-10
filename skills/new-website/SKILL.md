---
name: new-website
description: Démarrer un nouveau site (site d'app, landing page, page statique, outil web) jusqu'à sa mise en ligne sur un sous-domaine. À utiliser pour un site, une landing, une page de confidentialité ou de support d'app, ou pour migrer un site depuis une plateforme hébergée.
---

# Un nouveau site

Si une mémoire MCP est branchée, lis d'abord ses leçons du sujet ([`memory-first`](../memory-first/SKILL.md)). La stack et l'hébergement sont dans [`pick-stack`](../pick-stack/SKILL.md).

## 1. Choisir le plus simple
- **Un site statique reste statique** : des fichiers HTML et CSS servis tels quels. Pas de framework, pas de build, pas de dépendance à installer ; une bibliothèque d'animation vient par un `<script>`. *Pourquoi* : rien à mettre à jour, rien qui casse, un déploiement qui copie des fichiers, et n'importe qui le comprend en une lecture.
- **Avant d'ajouter un outil, demande-toi : le visiteur verra-t-il la différence ?** Si non, il n'entre pas.
- **Une vraie app web** (des comptes, des données) prend la stack de [`pick-stack`](../pick-stack/SKILL.md).
- Une phrase fixe souvent tout (où héberger, quoi reprendre, quel domaine). Si une pièce manque, demande tout en une fois.

## 2. Le dépôt
Pars de [`../../templates/website/`](../../templates/website/) : un `Dockerfile` nginx avec son contrôle de santé, une conf nginx, un `CLAUDE.md`.
- Une branche, une PR ; une fusion sur `main` déploie ([`ci-cd`](../ci-cd/SKILL.md)).
- Le design suit [`design-interface`](../design-interface/SKILL.md) et l'univers du produit ; le texte suit [`write-copy`](../write-copy/SKILL.md), dans chaque langue du produit.
- Chaque changement se vérifie dans un vrai navigateur, sur téléphone et sur ordinateur, avec des captures avant et après et un œil sur la console.

## 3. Mettre en ligne
- Une application par site sur la plateforme de déploiement, le domaine branché et le HTTPS automatique.
- Le DNS se change par l'API du registrar, après un instantané de la zone, jamais à la main.
- Les médias lourds sur un stockage objet, un anti-robot sur chaque formulaire.
- L'analytique sans donnée personnelle dans les URL ([`product-analytics`](../product-analytics/SKILL.md)).
- Une page de confidentialité qui dit exactement ce que fait le site ou l'app, mise à jour à chaque changement ; une page de support pour une app (le store la demande).
- Une session qui n'a pas les accès de prod n'y écrit pas : le déploiement passe par la machine qui les a, ou par un runbook écrit dans la PR.

## 4. Après
- Le référencement : un audit SEO (skills de [`CREDITS.md`](../../CREDITS.md)), un `sitemap.xml`, des balises Open Graph avec une image de la marque ([`seo-content`](../seo-content/SKILL.md)).
- Un site qui en remplace un autre : les anciennes adresses redirigent, et rien de ce qui était trouvé par la recherche ne se perd.
