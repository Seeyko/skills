---
name: app-store-optimization
description: Écrire et optimiser la fiche App Store d'une app (nom, sous-titre, mots-clés, captures, description, pages produit personnalisées, événements), trouver les premiers utilisateurs sans pub, puis suivre la fiche après la sortie. À utiliser pour « ASO », « fiche App Store », « captures », « mots-clés », « conversion de la fiche », ou avant la première soumission d'une app.
---

# La fiche App Store (ASO)

Le texte suit [`write-copy`](../write-copy/SKILL.md), les visuels suivent [`design-interface`](../design-interface/SKILL.md). Pour la méthode générale, ajoute le skill `aso` des marketingskills ([`CREDITS.md`](../../CREDITS.md)).

## Avant de commencer
- Lis l'étude d'audience de l'app ([`audience-study`](../audience-study/SKILL.md)) : la fiche parle avec les mots des gens, pas ceux de l'équipe.
- Les règles d'Apple bougent (champs, formats, nouveautés). Lis la doc à jour d'App Store Connect avant d'écrire, ne te fie pas à ta mémoire ni à ce skill pour un chiffre.

## Les principes
1. **La fiche fait vivre le aha avant le téléchargement.** La personne doit s'y voir en train de réussir. Elle vend la personne d'après ([`write-copy`](../write-copy/SKILL.md)), pas l'interface.
2. **Quatre leviers ensemble** : une fiche où l'on se voit réussir, une direction artistique qui se démarque, des mots-clés qui font remonter dans la recherche, et un onboarding réussi derrière. Un seul levier ne suffit pas.
3. **Une promesse vraie.** Les captures et la description ne promettent que ce que l'app fait aujourd'hui. Apple refuse le reste, et la personne déçue part.
4. **Tout par l'API ou le CLI**, depuis la machine qui a la clé. Jamais de « colle ça dans App Store Connect » pour l'humain.
5. **Utilise ce qu'Apple vient de sortir.** Chaque année apporte de nouveaux formats (en-tête vidéo, pages par mot-clé, événements…). Va voir ce qui est sorti depuis la dernière fois et sers-t'en : peu d'apps le font.
6. **Chaque valeur envoyée vit aussi dans le dépôt** (un fichier par version de la fiche), pour savoir ce qui est en ligne et pouvoir comparer.
7. **Préviens à chaque sortie**, et dis clairement à l'humain s'il a quelque chose à faire, ou rien.

## Les mots
- **Le nom** porte le mot que les gens cherchent, puis la marque.
- **Le sous-titre** dit à qui et quand, pas un slogan. Il ne répète aucun mot du nom : un mot ne compte qu'une fois.
- **Les mots-clés** n'ont aucun mot déjà dans le nom ou le sous-titre, aucun nom de concurrent, et le singulier ou le pluriel, pas les deux.
- **Un pays lit souvent plusieurs langues** (une langue principale et une langue de repli). Remplis les deux : c'est deux fois plus de mots-clés indexés pour le même pays.
- **La description** dit dans sa première phrase quoi, pour qui et comment. La recherche ne la lit pas : elle est pour la personne qui hésite.
- La popularité d'un mot se lit dans les outils publicitaires d'Apple, même sans lancer de campagne.

## Les captures
- **Générées par un script, jamais à la main** : des données de démonstration, un gabarit, un titre par capture. Refaire les captures après un changement ne coûte alors rien.
- **Un seul titre par capture**, avec un mot mis en valeur. L'univers de l'app prend la place ; le téléphone reste petit.
- **Les trois premières portent les mots qu'on veut indexer** : la plupart des gens ne vont pas plus loin.
- **Jamais de paywall ni de prix**, jamais de promesse de résultat (une courbe qui baisse, un avant-après chiffré).
- Les données de démo sont crédibles et licites : de vraies photos utilisables commercialement, jamais le contenu d'un compte réel.

Un exemple inventé, pour une app de jardinage : 1 « Ton potager, *sans te tromper* » · 2 « Chaque semaine, *quoi planter* » · 3 « Une photo, et tu sais *ce qu'a ta plante* ».

## Les pages produit personnalisées et la suite
- **Une page par intention ou par canal** : sa première capture, son texte et ses mots-clés. Le lien d'un réseau, d'un partenaire ou d'une campagne ouvre la page qui lui parle.
- **Un lien de campagne par canal** pour savoir d'où viennent les téléchargements, et la question « Comment nous as-tu connus ? » dans l'onboarding ([`product-analytics`](../product-analytics/SKILL.md)).
- **Un test à la fois.** Avec peu de visites, un test met des semaines : au début, les pages par canal apprennent plus vite.
- **Une vraie nouveauté dans l'app** donne un événement in-app, et une demande de mise en avant. Une simple promo n'en est pas une.
- **Des codes d'offre** pour les partenaires, le parrainage ou une personne qui veut annuler.

## Trouver les premiers utilisateurs sans pub
Liste les canaux qui touchent ton audience (premiers testeurs, professionnels du domaine, communautés, réseaux, recherche Google ou IA, presse, parrainage). Pour chacun : la première action et la façon de mesurer. Rien n'est publié ni envoyé sans accord.

## Suivre la fiche
Une page tenue à jour : une colonne par version et par langue, les captures, les chiffres (impressions, conversion), et un journal des changements. Un relevé automatique régulier la remplit, pour qu'un agent puisse comparer avant et après chaque changement.

## Avant de soumettre
- [ ] Les langues utiles sont toutes créées, mots-clés sans doublon et dans la limite.
- [ ] Captures sans paywall ni prix, les trois premières avec les mots-clés, aucune promesse rouge.
- [ ] Les prix des captures et du fichier StoreKit sont dans la bonne devise.
- [ ] Chaque valeur envoyée est écrite dans le dépôt.
- [ ] La page de suivi est à jour, et l'humain sait ce qu'il doit faire (ou qu'il n'a rien à faire).
