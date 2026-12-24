---
name: design-interface
description: Concevoir, animer ou relire une interface (écran d'app, parcours, site, composant, capture, vidéo de démo) pour qu'elle se comprenne seule, se sente au toucher et ne ressemble pas à une interface générée. À utiliser avant tout travail d'interface, dans une app comme sur un site, et pour relire un diff qui touche au visuel.
---

# Concevoir l'interface

Ce skill vaut pour tous les projets. Le `DESIGN.md` du projet donne le style (couleurs, polices, composants, durées) et gagne sur ce skill. Pour le texte, voir [`write-copy`](../write-copy/SKILL.md).

## Avant de commencer
1. Lis le `DESIGN.md` du projet en entier, même pour une petite tâche. S'il n'existe pas, écris-le d'abord (format `DESIGN.md` de Google Labs), avec une règle qui le charge pour chaque fichier front.
2. Charge les skills de finition listés dans [`CREDITS.md`](../../CREDITS.md) (animation, détails d'interaction, plateforme).
3. Fais concevoir les écrans et les dessins par le modèle le plus fort, avec la charte du projet dans le brief.

## Les principes
1. **L'écran se comprend seul.** S'il faut une phrase pour l'expliquer, on corrige le dessin, la couleur ou le geste, pas la phrase.
2. **Une seule chose mise en avant par écran, un seul bouton principal.** Le reste se fond dans le fond. Ce bouton se voit sans défiler, sur un petit téléphone comme sur un ordinateur ordinaire : un écran tient dans la fenêtre, ou défile proprement. Ce bouton fait avancer : « passer » ou « plus tard » existe, mais en retrait, jamais à la place la plus visible.
3. **Peu de cartes, pas de bordures.** Le texte se pose sur le fond. Une carte n'existe que si elle regroupe vraiment quelque chose.
4. **L'écran ne saute pas.** Dans un parcours, le bouton reste en place et seul le contenu change, sur place, par un fondu. Rien ne glisse sur le côté sans raison.
5. **Montre au lieu d'expliquer.** Une barre qui se remplit remplace « ton programme se prépare ». Une couleur distingue deux zones mieux qu'une étiquette.
6. **Pas de réglage là où la personne vit le produit.** Les réglages vivent ailleurs ; sur l'écran d'usage, un petit bouton suffit.
7. **Chaque geste se sent** : un retour haptique sur chaque bouton et chaque choix.
8. **Natif, mais à la marque.** Le composant de la plateforme passe avant un contrôle maison : la personne le connaît, il suit l'accessibilité et coûte moins à tenir. Il porte le style de l'app, jamais l'apparence par défaut.
9. **Un univers qu'on reconnaît d'un coup d'œil**, plutôt que le style par défaut d'une bibliothèque. Les icônes et mascottes de l'auteur ne se redessinent pas sans qu'il le demande. Le mode sombre se repense dans cet univers, ce n'est pas une inversion des couleurs.
10. **La même chose a le même visage partout**, à l'écran comme dans le code : un seul composant par type de contenu.
11. **Le contenu avant les contrôles.** Si les boutons cachent l'image, il y en a trop.
12. **Le texte se lit du premier coup.** Rien ne transparaît derrière lui. Une police décorative se garde pour peu d'endroits, et on vérifie qu'elle a toutes les lettres de la langue (les accents compris). Trop d'effets de titre font générique.
13. **Un contrôle a l'air de ce qu'il fait.** Un sélecteur ressemble à un menu (une icône, un chevron), pas à un champ où l'on tape. Si la personne se demande ce que c'est, le dessin a échoué.
14. **Ça se juge sur le vrai rendu.** L'agent regarde l'écran qui tourne et recommence jusqu'à ce que ce soit beau, pas jusqu'à ce que la liste soit cochée. Un rendu correct mais générique est refusé.
15. **Une refonte part de ce qui marche.** Avant de remplacer un écran, liste ce que l'ancien faisait bien (une animation, une recherche rapide, un formulaire rodé) et garde-le. On change ce qui gêne, on ne refait pas tout : ce que les gens aimaient sans le dire disparaît sinon en silence. Exemple inventé : une nouvelle carte qui perd l'ouverture fluide des fiches de l'ancienne semble moins bien, même plus belle.
16. **Le retour se voit dans l'écran, pas dans un message de plus.** Quand le changement se voit déjà (une photo qui change, une page qui s'ouvre), pas de message de succès. Une erreur s'affiche là où elle arrive, avec sa vraie cause et ce qu'on peut faire. Un vrai succès qui compte a son écran, avec la suite. Un message passager ne cache jamais la navigation. Exemple inventé : « connexion réussie » en bas de l'écran n'apprend rien à qui voit déjà son compte.

## Combien d'interface ? La friction se décide
Avant de dessiner, écris en une phrase à quoi sert l'interface de ce produit. Le nombre d'écrans, de champs et de boutons en découle.

- **Quand le produit est une porte vers un système qui comprend** (un assistant, des agents), le but est le moins de friction possible. La personne dit ce qu'elle veut comme à quelqu'un (voix, photo, une phrase), le système range, l'écran montre ce qui sert maintenant. On voit toujours ce que le système a fait, distinct de ce que la personne a fait elle-même.
- **Quand on parle à un assistant comme au téléphone**, il se tient comme une personne au bout du fil : il fait ce qu'il dit au moment où il le dit, ne dit jamais « c'est fait » avant que ce soit fait, et raccroche quand l'un des deux dit au revoir.
- **Quand la friction protège ou engage**, on la garde exprès : confirmer un geste qu'on ne peut pas défaire, un paiement, un choix médical ; un parcours plus long quand il construit la confiance ; un outil d'expert qui montre tout d'un coup.

Deux exemples inventés, pour voir l'écart. Un carnet de notes vocal relié à un assistant peut tenir en un seul écran et une seule entrée, parce que son but est d'être la porte la plus courte vers le système. Un outil de comptabilité pour un expert montre au contraire beaucoup d'informations d'un coup, parce que tout voir fait gagner du temps à celui qui sait lire.

Les questions à te poser :
- Que vient faire la personne, et combien de fois par jour ? Un geste fait dix fois par jour ne supporte aucune étape de trop.
- Qu'est-ce que le produit peut deviner seul ? Il ne le demande pas.
- Qu'est-ce qui ne sert qu'à la machine ? Ça ne s'affiche pas.
- Que se passe-t-il si elle se trompe ? Si l'erreur se défait d'un geste, on ne confirme pas : on laisse faire et on propose « Annuler ».

Dans tous les cas : chaque écran ou bouton en plus se justifie par une action réelle ; le produit répond tout de suite et montre ce qu'il a fait ; une erreur se rattrape ; une donnée qui peut être vieille montre son âge.

## Le mouvement
- **Rapide, on ne montre rien** : sous une demi-seconde, pas d'indicateur de chargement.
- **Jamais un faux écran pendant l'attente**, puis un seul écran qui dit clairement l'état.
- **On anime l'apparition, pas le repos** : rien ne bouge en boucle.
- **Ce qui suit le doigt ne rebondit pas**, pour qu'on puisse viser. Le ressort est pour ce qui arrive ou repart.
- **Un site sur téléphone se comporte comme une app** : pas de zoom au double toucher, les zones sûres respectées.

## Les moments de réussite
Une réussite (une série, une chose gagnée, la fin d'un effort) a le droit d'éclater, et elle seule. Une première version qui suit les règles calmes du reste de l'app est presque toujours trop molle.
- Beaucoup de temps courts, chacun avec son image et sa frappe haptique, calés ensemble.
- Anticiper, frapper, laisser retomber ; écraser et étirer.
- Rien à toucher pendant la fête, et pas de « Bravo » : un chiffre suffit.
- Jamais de jour manqué affiché : un compteur qui ne fait que monter.
- Ce qui est gagné se voit, avec les deux ou trois suivants en esquisse : ça donne envie sans décourager.
- L'animation est une fonction du temps, testée.

## Les visuels et les vidéos
- **La direction artistique part du message** : ce qu'on veut faire ressentir, et pourquoi. Chaque effet sert ce message ; un effet joli qui ne dit rien sort.
- Courts, fluides, sans intro ni texte qui décrit.
- À vitesse réelle, avec des données réalistes. Une vidéo qui saccade ne sort pas.
- Fidèles au réel : une image générée ne change pas la forme d'un objet réel et n'ajoute rien qui n'existe pas.
- Pour une génération payante, un seul essai d'abord. Tout ce qui est généré se garde sur un disque durable.

## La méthode
- **Une maquette jouable avant le code** : une page HTML avec les écrans au vrai format, côte à côte, avec sous chacun l'haptique, l'animation et la navigation prévues. On l'essaie sur un téléphone, on la valide, puis l'app la suit exactement.
- **Toujours un visuel avec une proposition** : une description seule ne se valide pas.
- **Une référence (une vidéo, une app) se découpe image par image** pour en reprendre le rythme, jamais le dessin. Fais-la analyser aussi par un agent qui n'a que la matière brute, et garde ce qui converge.
- **Chaque correction du propriétaire devient une règle du `DESIGN.md`**, avec sa raison, dans le même commit.

## Avant de livrer un écran
- [ ] Le test du doigt est passé ([`write-copy`](../write-copy/SKILL.md)).
- [ ] Regardé en vraie taille, dans chaque langue, sur téléphone (et sur ordinateur pour un site).
- [ ] Chaque contrôle a son haptique, une cible assez grande et un libellé pour le lecteur d'écran.
- [ ] Chaque mouvement a sa version « Réduire les animations ».
- [ ] Les animations restent fluides sur le plus vieil appareil supporté.
- [ ] Captures avant et après jointes à la PR (jamais commitées), et une vidéo à vitesse réelle pour un parcours.
