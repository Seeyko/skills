# Les effets visuels

Le nom de métier, en anglais, sert à chercher des exemples et à se comprendre. Les durées sont en images à 30 par seconde. Le nom en `code` est la fonction de [`engine.js`](engine.js).

**Avant de choisir un effet, réponds à une question : qu'est-ce qu'il montre ?** Une encre qui se répand montre un doute qui gagne. Un mur de photos montre une quantité. Si la réponse est « il fait dynamique », prends une coupe franche : c'est la transition de la plupart des plans des références.

Une vidéo tient sur **un ou deux effets signature**, répétés et déclinés, plus des coupes franches. Dix effets différents font une démo de logiciel.

## Raccorder deux plans

| Effet | Ce que c'est | Quand | Durée | Comment | Le piège |
|---|---|---|---|---|---|
| **Match cut** | Deux plans partagent une forme, un geste ou un point au même endroit | Relier deux mondes, tenir une rafale | 0 : une coupe | `pin()` cale le repère de chaque image (yeux, centre d'un rond) à la même place et à la même taille | Un repère décalé de 1 % se voit : contrôle les images superposées |
| **Whip pan** (fouetté) | La caméra balaie si vite que l'image devient une bavure ; la coupe est cachée dedans | Changer de lieu avec énergie | 4 à 6 pour partir, 4 à 6 pour arriver | `fx.whip()` qui monte en `ease.in`, coupe, puis redescend en `ease.out`, **dans le même sens** | Changer de sens entre les deux plans |
| **Zoom through** (plongée) | On entre dans un détail, qui devient le plan suivant | Changer d'échelle : touche → ville | 10 à 20 | `camera()` vers le détail en `ease.in`, `fx.zoomBlur()` au moment de la coupe, l'arrivée part d'un zoom de 1,3 et se pose | Un détail pixellisé : prépare une image assez grande |
| **Pull back** (recul) | On part de très près, on découvre où l'on est | Révéler, surprendre | 10 à 25 | zoom de 4 à 1 en `ease.out` | Trop lent : le recul est un coup, pas une visite |
| **Morph** | Une forme devient l'autre | Une idée qui se transforme en produit | 8 à 15 | Les deux formes réduites à la même primitive (disque, rectangle arrondi), rayon et taille interpolés, contenus fondus pendant le mouvement | Morpher des contours compliqués |
| **Inline image** | Une image rétrécit et prend la place d'un mot dans la phrase | Passer du spectacle au propos | 10 à 14 | `width()` donne la place laissée vide ; l'image y descend en `ease.inOut` | La phrase qui se décale quand l'image arrive |
| **Wipe par un objet** | Quelque chose traverse le cadre et découvre le plan suivant | Papier, porte, personne qui passe | 6 à 12 | `mask()` avec la forme de l'objet | Un bord droit et net sans objet : effet de diaporama |
| **Ink bleed** (encre) | Le plan suivant se répand comme une tache | Un doute, une propagation | 15 à 30 | `mask(() => inkShape(p), plan)` | L'utiliser plus d'une fois |
| **Smash cut** | Coupe brutale entre deux énergies contraires | Fort → muet, sombre → clair | 0 | Aucun effet, le son coupe avec l'image | L'adoucir |
| **Cut to black** | Noir sur un mot, l'image forte sur le suivant | Faire attendre un mot | 6 à 15 de noir | Un plan vide, le son étouffé | Plus de deux par vidéo |
| **J-cut, L-cut** | Le son du plan suivant arrive avant l'image (J), ou celui du précédent déborde (L) | Avec une voix ou des sons de lieux | 4 à 12 d'avance | Se règle au son | |

Le fondu enchaîné est réservé au temps qui passe, ou à deux couches d'un même plan.

## Le rythme

| Effet | Ce que c'est | Durée | Comment | Le piège |
|---|---|---|---|---|
| **Accelerating montage** | Une rafale dont chaque plan est plus court que le précédent | 15 à 22 plans, de 13 images à 2 | `accel()` + `burst()` | Une cadence constante, qui endort |
| **Locked element** | Un mot, un nombre ou un objet fixe pendant que le fond change | fonds de 1 à 7 | Dessine l'élément après le fond, sans caméra | Le contraste : il doit se lire sur tous les fonds |
| **Flash cut** | Un plan du futur aperçu avant l'heure | 1 à 3 | Mets-le en gris (`fx.gray`) ou inversé, pour qu'il se lise comme un éclair | Alterner clair et sombre : danger d'épilepsie |
| **Speed ramp** | Un plan filmé accélère puis ralentit d'un coup | 20 à 40 | `clip(nom, temps)` avec un temps passé dans une courbe | Une source à 30 images ralentie sous 60 % saccade |
| **Freeze frame** | L'image s'arrête, le texte ou le trait vit dessus | 10 à 25 | Un temps bloqué | Un arrêt sans rien dessus ressemble à un bug |
| **Hold** (plan tenu) | Presque rien, longtemps | 45 à 90 | Dérive de caméra de 1 à 3 % | Le remplir par peur du vide |
| **Split grid** | L'écran en quatre cases qui changent chacune à leur rythme | cases de 2 à 17 | Un `burst()` par case, décalés | Toutes les cases qui changent ensemble |

## Le texte (kinetic typography)

| Effet | Ce que c'est | Durée | Comment | Le piège |
|---|---|---|---|---|
| **Word by word** | La phrase se construit mot par mot | 3 à 5 par mot, ou sur la voix | `words()` ; l'accent entre étoiles `*ainsi*` | Lettre par lettre partout : c'est lent et daté |
| **Swap** | Un seul mot change dans une phrase fixe | 2 à 15 par mot | Phrase dessinée fixe, mot tiré de `burst()` | La phrase qui se recentre à chaque mot |
| **Type mask** | Des images à l'intérieur des lettres | 30 à 60 | `mask(() => text(…), fond)`, police très grasse, corps de 400 px et plus | Une police fine : on ne voit pas l'image |
| **Macro type** | Un mot plus grand que le cadre, on voyage dedans | 10 à 20 | `camera()` sur un texte de 1 000 px | |
| **Tiny type** | Une phrase minuscule dans un grand vide | 40 à 80 | 40 à 64 px, rien d'autre | Un fond chargé |
| **Typing** | Le texte se tape | 1,5 image par lettre | `typed()` + curseur, `typing()` au son | Un rythme de métronome |
| **Counter** | Un nombre file et freine | 20 à 40 | `count()`, `log = true` si l'ordre de grandeur change | Des chiffres de largeur variable : fixe l'espacement ou centre sur la valeur finale |
| **Text highlight** | Un trait de surligneur derrière les mots | 6 à 10 | `marker()`, puis le texte par-dessus | Surligner toute la ligne |
| **Tracking** (interlettrage) | Les lettres s'écartent très lentement | tout le plan | `track` de .1 à .18 | Trop vite, on ne voit que ça. À l'inverse, sur une police très grasse, `track` sous -.04 colle les lettres |

## La matière

| Effet | Ce que c'est | Quand | Comment | Le piège |
|---|---|---|---|---|
| **Halftone** (trame) | L'image en points d'imprimerie | Archives, presse, passé | `fx.halftone(8 à 14)` | Des points qui changent de taille d'image en image : fixe la grille |
| **Gradient map** | Les gris remplacés par un dégradé de couleurs vives, qui redevient réel | Faire apparaître une interface | `fx.gradientMap(couleurs, a)`, `a` de 1 à 0 en 8 à 14 images | Le laisser plus d'une demi-seconde |
| **CRT, filmed screen** | Un écran filmé : lignes, grille, coins sombres, légère inclinaison | Rendre une capture d'écran vivante | `fx.screenLook()` + `camera()` tournée de 1 à 3° et très près | Le mettre sur un texte à lire |
| **Datamosh, glitch** | Des blocs d'image se décalent comme une vidéo cassée | Une rupture, la fin d'une rafale | `fx.blocks(a, seed)` pendant 2 à 5 images, `fx.rgbSplit()` | Plus de 6 images de suite, ou comme décor |
| **Pixel stretch** | Une ligne de pixels étirée jusqu'au bord | Lancer un mouvement latéral | `fx.stretch(x)`, `x` qui traverse en 8 images | |
| **Negative** | Les couleurs inversées, un éclair | Ponctuer un coup | `fx.invert()` pendant 1 à 2 images | Le répéter (flashs) |
| **Paper** | Un vrai papier numérisé, une déchirure, un pli, une ombre portée | Tout ce qui est intime ou ancien | Photo de papier libre de droits en fond, `multiply`, ombre douce | Une texture de papier dessinée par le code |
| **Film grain** | Un grain commun à tous les plans | Unifier des sources différentes | `fx.grain(.06 à .12, numéro d'image)` | Un grain figé |
| **Color grade** | Une même teinte pour tous les plans | Toute la vidéo | `fx.gradientMap` à 15 à 30 %, du noir teinté au blanc teinté | Un réglage différent par plan |

## La lumière et l'espace

| Effet | Ce que c'est | Durée | Comment | Le piège |
|---|---|---|---|---|
| **Rim light** (contour lumineux) | Objet noir sur noir, seul son bord s'allume | 25 à 45 | 3D : une lumière très étroite placée derrière, qui tourne | Éclairer aussi la face |
| **Light sweep** (reflet) | Une bande de lumière passe sur une forme | 15 à 25 | `sweep()`, ou une lumière allongée qui se déplace en 3D | Le faire deux fois |
| **Low angle** (contre-plongée) | L'objet vu d'en bas, immense | 20 à 45 | Objectif large (20 à 28 mm), caméra au ras du sol | |
| **Macro** | De si près qu'on ne reconnaît pas | 10 à 30 | Photo haute définition ou 3D avec peu de profondeur de champ | |
| **Photo wall** | On vole entre des centaines d'images | 30 à 90 | 3D : des plans texturés sur un cylindre. En 2D : une grille sous `camera()` | Les mêmes dix images visibles côte à côte |
| **Parallax** | Les couches avancent à des vitesses différentes | tout le plan | Déplace chaque couche de 1/profondeur | Plus de quatre couches |
| **Unfold** | Un cube, une feuille ou une bande se déplie en un nouveau plan | 15 à 25 | 3D simple | |
| **Light wall** | Tout est éteint, puis tout s'allume d'un coup | 40 éteint, 2 à 4 pour allumer | Opacité à 0,2 puis 1, `fx.zoomBlur` sur l'allumage | L'allumer sans son |

## Montrer une interface

- **Jamais l'app entière.** Un bouton, une ligne, un résultat, cadrés à la largeur de l'écran. Redessine l'élément en grand plutôt que de zoomer dans une capture.
- **Une histoire avec un exemple unique** du début à la fin : le même client inventé, la même commande.
- **La main d'abord.** Le curseur arrive en courbe (`hand()`), ralentit, appuie, et l'interface répond dans les 3 images. Un geste, une réponse, un résultat : 1,5 à 3 s en tout.
- **L'interface se transforme** : la pastille devient une barre, la liste devient une carte, le bouton devient le plan suivant.
- **Retire tout ce qui ne sert pas** : menus, avatars, dates, compteurs. Dix mots lisibles au plus.

## Le mouvement propre

- **Courbes** : une apparition en `ease.out`, une caméra en `ease.inOut`, une sortie en `ease.in`. Jamais de vitesse constante, sauf une dérive ou un défilement.
- **Durées** : petit élément 6 à 10 images, grand élément 10 à 16, caméra 15 à 30. Une sortie dure les deux tiers d'une entrée.
- **Anticipation et dépassement** (overshoot) : un recul de 2 à 4 % avant de partir, 3 à 8 % de trop à l'arrivée, pour des objets. Pas pour du texte, pas pour une caméra.
- **Décalage** (stagger) : 2 à 3 images entre deux éléments d'une liste. Au-delà de huit, fais-les arriver par groupes.
- **Traîne** : ce qui est attaché suit avec 2 à 4 images de retard.
- **Flou de bougé** : dès qu'un bord franchit plus de 20 pixels par image. `blur: [[début, fin, instants]]`, avec 6 à 16 instants, 24 et plus sur un fouetté. `fx.whip` fait déjà une bavure : n'ajoute pas `blur` sur les mêmes images, les deux ensemble font des bandes.
- **Secousse d'impact** : `shake()`, 8 à 26 pixels, éteinte en 10 images. Seulement avec un grand choc au son.
