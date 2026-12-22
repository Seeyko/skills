# Le son

Le son fait la moitié de la vidéo. Il se construit **avant** les images. [`sound.py`](sound.py) contient toutes les recettes d'ici ; le nom en `code` est sa fonction.

## Le vocabulaire

| Mot | Ce que c'est | Où le mettre |
|---|---|---|
| **Impact, hit, boom** | Un choc : attaque sèche, corps grave, queue | Le drop, un carton, le logo |
| **Sub drop** | Une basse qui tombe de 75 à 30 Hz | Sous le plus grand choc |
| **Braam** | Un cuivre grave et saturé de bande-annonce | Une fois au plus, sur l'image la plus lourde |
| **Riser, uplifter** | Une montée en hauteur, en brillance et en volume | 1,5 à 4 s avant un choc |
| **Downlifter** | L'inverse : tout redescend | Après un choc, pour ouvrir une respiration |
| **Reverse, suck** | Un choc à l'envers qui aspire vers la coupe | 0,3 à 0,6 s, juste avant un silence |
| **Whoosh, swish** | Un passage d'air | Un vrai déplacement à l'image |
| **Foley** | Les sons des gestes : clic, papier, tissu, pas | Un geste vu de près |
| **Stutter, glitch** | Un son haché et répété | Rafale, image cassée |
| **Tape stop** | La musique ralentit et tombe comme une bande arrêtée | Une rupture drôle ou brutale |
| **Drone, bed** | Une nappe tenue | Sous le début calme |
| **Room tone, ambience** | Le fond d'un lieu | Sous une archive, une scène filmée |
| **Drop** | Le moment où basse et batterie arrivent ensemble | 25 à 40 % de la durée |
| **Drop-out** | La batterie s'en va quelques temps | Une phrase à lire, une respiration |
| **Sidechain, ducking** | Un son en baisse un autre à chaque fois qu'il joue | Grosse caisse sur la basse, voix sur la musique |
| **Sweetener** | Une couche discrète ajoutée à un son pour l'enrichir | Sous un clic, un coup |
| **Pre-lap** | Le son du plan suivant qui arrive avant lui | Annoncer un lieu ou un choc |

## Anatomie d'un son propre

Un son qui sonne juste a **trois étages**, chacun dans sa zone, sans se marcher dessus :
1. **L'attaque** (transient), 0 à 20 ms, entre 1 et 5 kHz : elle dit *quand*. Un clic, une caisse claire mate.
2. **Le corps**, 20 à 300 ms, entre 60 et 500 Hz : il dit *combien ça pèse*. Une grosse caisse, une porte, une peau.
3. **La queue**, 0,3 à 3 s, filtrée sous 1,5 kHz : elle dit *dans quel espace*.

Pour chaque couche : coupe ce qui ne sert pas (passe-haut à 60 Hz sur tout sauf les graves, passe-bas entre 3 et 5 kHz sur les bruitages), aligne les attaques à la milliseconde, puis varie de 1 à 3 demi-tons et de 10 à 20 % de volume à chaque répétition. Deux fois le même son à la suite s'entend comme une machine.

Pars de **sons enregistrés**. Une onde pure avec une enveloppe sonne comme un ordinateur de démonstration.

## Les recettes

| Son | Couches | Réglages | Fonction |
|---|---|---|---|
| Grand choc | grosse caisse lourde + boom transposé de -3 + queue de cinéma + impact métallique mat | 2,4 s, coupé à 2,6 kHz, un peu de grande salle | `boom()`, avec `subdrop()` |
| Coup de rafale | un échantillon court différent par plan | 80 à 120 ms, coupé net, de plus en plus fort, un à gauche, un à droite | `hit()` |
| Souffle | bruit brun filtré, le filtre s'ouvre puis se ferme + un vrai souffle grave | 0,5 à 1,2 s ; **le sommet tombe sur la coupe**, à 58 % de la durée ; panoramique dans le sens du mouvement | `whoosh()` |
| Montée | souffle qui s'ouvre de 140 Hz à 4,5 kHz + cymbale à l'envers + grave qui monte d'une octave | finit **pile** sur la coupe ou sur le silence | `riser()` |
| Clic de bouton | enfoncement + claquement court + ressort 85 ms plus tard, plus bas | sec, presque sans salle | `click()` |
| Frappe | touches transposées au hasard entre -9 et -4, écarts de ± 6 ms | la barre d'espace plus forte | `typing()` |
| Compteur | crans serrés qui s'espacent quand le nombre freine | 20 à 30 crans, jamais un par unité | `ticks()` |
| Papier | bruit haché irrégulier de 500 à 5 000 Hz + souffle mat | 0,15 à 0,35 s, une position différente par feuille | `paper()` |
| Stylo, surligneur | frottement qui suit les traits | la durée du trait | `pen()` |
| Objet qui se pose | peau grave étouffée + petit claquement | 0,2 s, coupé à 1,2 kHz | `drop_in()` |
| Archive | souffle de bande, coupé net aux deux bouts | sous le plan, très bas | `hiss()` |

**Un geste sur trois garde un son.** Quand quatre choses bougent, sonorise celle qu'on regarde. Un texte qui apparaît est muet, ou tombe sur un coup de la musique.

**À proscrire** : cloches, clochettes, carillons, notes pincées, arpèges, bips et petites mélodies aiguës sur les gestes d'interface ; souffles aigus et sifflants ; un son d'apparition sur chaque élément. C'est la signature des vidéos générées.

## La musique

### La forme
| Moment | Batterie | Basse | Reste | Filtre |
|---|---|---|---|---|
| Accroche | rien, ou un battement étouffé | rien | nappe grave, matière du plan | fermé, 300 à 600 Hz |
| Tension | percussions sèches et rares | notes longues | un accord grave | s'ouvre |
| Rafale | aucune : les coups de coupe font le rythme | s'arrête | montée | |
| Vide | **rien** | **rien** | **rien** | |
| Drop | entière | entière, avec des trous | sobre | grand ouvert |
| Preuves | se retire pendant l'une d'elles | continue | | |
| Respiration | absente deux mesures | une note tenue | accords graves | se referme |
| Bouquet | entière + une couche nouvelle | plus de mouvement | | grand ouvert |
| Fin | s'arrête d'un coup | une dernière note | queue du choc | |

### Ce qui la fait sonner juste
- **Lourd et vide** plutôt que rapide et plein. À 120, une caisse claire au troisième temps (`groove(style='half')`) donne plus de poids que quatre grosses caisses.
- **La basse respire** : des trous entre les notes, une fondamentale par mesure, trois ou quatre notes dans toute la vidéo (`bassline()`).
- **Tout reste grave** : pas de mélodie au-dessus du la du diapason. L'oreille attend la voix, le texte et les gestes à cet endroit.
- **Le pompage** : la basse et les nappes baissent de 6 à 10 dB à chaque grosse caisse et remontent en un quart de seconde (fait par `render()`).
- **Un genre qui va avec l'idée** : percussions de bois pour un artisan, bande usée pour une archive, techno sourde pour une machine. Le rythme peut naître d'un son de l'histoire : un tampon, un train, un clavier.

### D'où elle vient
1. **Un morceau sous licence** choisi pour sa forme : intro calme, drop net, passages sans batterie. Cherche « hybrid trap », « minimal bass », « dark tech house », « phonk », « breakbeat », « trailer percussion » avec le tempo voulu. Recoupe-le : ses sections se déplacent mesure par mesure.
2. **Un générateur de musique**, avec une demande précise : genre, tempo, tonalité mineure, instruments, *ce qui se passe et à quelle seconde*, et ce qu'on refuse (« no melody, no bells, no plucks, no arpeggio, no vocals »). Génère trois versions, mesure-les avec `analyze.py report`, garde celle dont les temps tombent juste.
3. **`sound.py`** quand rien d'autre n'est possible. Le résultat est sobre et exact, moins riche qu'un vrai morceau.

Dans les trois cas, ajoute les silences et les chocs par-dessus : un morceau tout fait ne connaît pas tes coupes.

## Le silence

Le choc ne vient pas de sa force, il vient de ce qui précède.
- **0,3 à 0,9 s de silence complet** avant le plus grand : musique, queues, réverbération, souffle, tout (`silence(début, fin)`).
- L'image continue de bouger pendant ce temps, ou montre le geste qui déclenche.
- Un seul petit son peut l'habiter : une aiguille, un interrupteur, une respiration.
- Un grand, deux petits (0,15 à 0,3 s) par minute. Au-delà, il ne surprend plus.
- Le début reste 10 à 20 dB sous le drop. Si le drop ne frappe pas, **baisse ce qui est avant** au lieu de le monter.

## Poser le son sur l'image

- Attaque et image tombent ensemble **à une image près**. En cas de doute, le son une image après, jamais avant.
- Un souffle commence avant la coupe et culmine dessus. Une montée finit dessus. Un choc commence dessus.
- Les coupes tombent sur les temps ou les demi-temps ; les gestes peuvent tomber entre les deux.
- La position du son suit l'objet à l'écran. Les graves restent au centre.
- Avec une voix : elle passe devant tout, la musique perd 6 à 9 dB dessous, et les grands chocs tombent entre ses phrases.

## Le mixage

| | Viser |
|---|---|
| Niveau d'ensemble | -14 LUFS (de -11,4 à -16,6 dans les références) |
| Écart de niveau (LRA) | 6 à 12 LU : en dessous, c'est plat |
| Crête | sous -1 dBTP après encodage |
| Énergie | l'essentiel entre 40 et 500 Hz ; au-dessus de 5 kHz, 10 à 15 dB de moins |
| Repères | choc 0 dB, batterie -4, basse -5, gestes -10 à -14, nappes -18, souffles -8 au sommet |

- **Gain fixe puis limiteur.** Pas de normalisation automatique (`loudnorm` en un passage) ni de compresseur sur l'ensemble : ils remontent les silences et effacent le contraste.
- Vérifie sur un haut-parleur de téléphone : il ne joue rien sous 200 Hz. Un choc doit garder une attaque et un peu de corps entre 200 et 800 Hz pour y exister.
- Un agent qui ne peut pas écouter compare des mesures : la planche de `analyze.py` à côté de celle d'une référence, le niveau 0,3 s avant et après chaque choc, l'enveloppe de chaque échantillon (certains « impacts » sont des montées dont le sommet arrive après 1 s). Et il dit que personne n'a écouté.
