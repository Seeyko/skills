# Fabriquer la vidéo

Tout peut se faire par le code, sans logiciel de montage. Chaque image est calculée à partir de son instant : on refait un plan sans toucher aux autres, et un texte se corrige en une ligne.

## Le kit

| Fichier | Rôle |
|---|---|
| [`engine.js`](engine.js) | Temps, courbes, texte, caméra, rafales, masques, effets, flou de bougé |
| [`render.cjs`](render.cjs) | Demande les images à la page et encode |
| [`sound.py`](sound.py) | Musique, bruitages, silences, mixage |
| [`analyze.py`](analyze.py) | Planches, mesures, défauts |
| [`studio3d.py`](studio3d.py) | Un objet 3D bien éclairé, avec Blender : formes, matières, lumières, caméra |
| [`example.html`](example.html), [`example_sound.py`](example_sound.py), [`times.js`](times.js) | Un film de 16 s qui utilise le tout |

**Les instants vivent à un seul endroit.** `times.js` contient `const T = { "drop": 8, … };` : la page le charge par une balise, `son.py` le lit avec `times()`. Un plan déplacé emmène son bruitage.

Il faut Node avec Playwright et son Chromium, Python avec `numpy scipy pillow`, `ffmpeg`, et un paquet d'échantillons (voir l'en-tête de `sound.py`). Copie le kit dans le dossier du film et change-le librement.

```
node render.cjs film.html stills 0.5,2.1,7.4 planche.jpg     # regarder des instants
python son.py                                                # la bande son
node render.cjs film.html film brouillon.mp4 son.wav --fps 10  # juger le rythme
node render.cjs film.html film final.mp4 son.wav
node render.cjs film.html again 7.5-9 final.mp4 son.wav      # refaire un passage
python analyze.py check final.mp4 && python analyze.py sheet final.mp4
```

Une page de film :

```html
<!doctype html><meta charset="utf-8"><body style="margin:0"><script src="times.js"></script><script src="engine.js"></script><script>
film({ fps: 30, duration: 20, font: 'Inter', images: { sol: 'img/sol.jpg' }, clips: { rue: { dir: 'clips/rue', n: 90, fps: 30 } },
  blur: [[3.8, 4.1, 16]],                              // début, fin, nombre d'instants par image
  shots: [
    { at: 0, draw(t, p) { cover(image('sol'), 0, 0, W, H, { zoom: 1.2 - .05 * p }); words('Une phrase *qui étonne.*', t, W / 2, H / 2, 64, { t0: .3 }); } },
    { at: 2, draw(t, p) { cover(clip('rue', t)); fx.grain(.08, t * 30 | 0); } },
  ],
  over(T) { } });                                       // dessiné par-dessus tous les plans
</script>
```

**L'ordre des calques compte.** Les effets `fx` s'appliquent à tout ce qui est déjà dessiné : le fond, puis l'effet, puis le texte. Un texte dessiné avant un flou est flou.

`draw(t, p)` reçoit le temps depuis le début du plan et l'avancée de 0 à 1. Pas de `Date`, de `Math.random` ni d'animation CSS : une image demandée deux fois doit être identique (`rnd()` et `noise()` remplacent le hasard).

## Les images

Dessiner au code des formes, du texte et des écrans marche bien. **Dessiner au code un visage, un paysage ou un objet réaliste ne marche pas** : prends une photo, un film ou de la 3D. Les références tirent leur force de matières vraies.

### Photos et vidéos de stock
**Teste ce que tu peux télécharger avant de choisir l'idée.** Beaucoup de sites refusent les scripts. Dans l'ordre : ce que la personne te fournit ; ce que tu arrives à télécharger ; la 3D ; le dessin, avec un monde visuel qui se dessine bien (papier, typographie, signalétique, objets simples). Une idée qui a besoin de photos introuvables n'est pas la bonne cette fois.

Extrais les vidéos en images, à la cadence et à la taille du film :

```
mkdir -p clips/rue && ffmpeg -ss 4 -t 3 -i rue.mp4 -vf "fps=30,scale=1920:-2" -q:v 2 clips/rue/%04d.jpg
```

| Source | Usage commercial | À savoir |
|---|---|---|
| Pexels, Pixabay | Oui, sans mention | Ne pas laisser croire que les personnes ou les marques visibles soutiennent le produit ; se méfier des logos dans l'image |
| Mixkit | Selon chaque plan | La page du plan dit « Free License » ou « Restricted License » : seule la première convient |
| Archives Prelinger, Internet Archive | Souvent domaine public | Vérifier la fiche de chaque film |
| Wikimedia Commons | Selon chaque fichier | Domaine public ou CC0 sans condition ; CC BY demande une mention |
| NASA, bibliothèques nationales | Souvent libre | Pas de logo, pas de soutien suggéré |
| Unsplash | Oui, sans mention | Photos seulement |

Les conditions changent : relis la page de licence le jour où tu télécharges. Tiens un fichier `sources.md` : plan, lien, auteur, licence, date.

Choisir un plan de stock :
- pour **l'idée et la forme** du plan, en pensant au raccord (un rond, une ligne d'horizon, un regard) ;
- l'inattendu avant l'évident : pas de poignée de main, pas d'équipe souriante autour d'un écran ;
- la partie la plus intense de la source, souvent moins d'une seconde ;
- regarde chaque plan pour y trouver **les marques des autres** (écran, vêtement, voiture) et recadre ;
- puis **le même traitement pour tous** : teinte, grain, trame ou cadrage. Sans lui, on voit une banque d'images.

**Du texte sur une image filmée** : lis-le sur la planche, en petit. Un mot en couleur disparaît sur une image de la même teinte, un texte clair sur un ciel ou un écran, et une phrase centrée cache le visage. Déplace-la, assombris derrière ou change de plan.

### 3D
Un objet simple, bien éclairé, suffit : bouton, touche, pièce, carte, carton.
- **three.js** dans la même page Chromium : même principe, une image par instant, sauvée en PNG transparents puis posée avec `clip()`. Matière `MeshPhysicalMaterial`, un environnement de studio (`RoomEnvironment` ou une image HDR libre), ombres douces. Sans carte graphique : 0,3 s par image pour un objet simple, plusieurs secondes avec des ombres et des reflets.
- **Blender** pour le métal, le verre, la laque et la lumière rasante. [`studio3d.py`](studio3d.py) contient les formes, les matières et trois éclairages (`rig('rim')`, `'studio'`, `'day'`). `python studio3d.py demo.jpg` montre le résultat attendu.
- **Compte avant de lancer** : temps d'une image × nombre d'images. Sur quatre cœurs sans carte graphique, un objet simple prend environ 7 s en 960 × 540 à 16 échantillons, une scène chargée 20 s et plus en 1440 × 810. Un plan de 1,5 s fait 45 images.
- **Pour tenir le budget** : 8 à 16 échantillons ; ne rends que l'objet, sur fond transparent (`alpha=True`, puis `ext: 'png'` dans `clips`), et anime le reste dans la page ; une image fixe suffit à un plan de moins de 10 images ; deux rendus fixes d'une même scène, éteinte et allumée, se mélangent zone par zone dans la page. Un plan tenu mérite sa pleine définition : un rendu agrandi se voit.
- La lumière fait tout : fond presque noir, une grande source douce sur le côté, une source fine derrière pour le contour. Une lumière de face aplatit.

### Images et vidéos générées
Utiles pour un objet ou un décor impossible à trouver. Refuse tout ce qui se remarque : mains, texte déformé, matières cireuses, mouvement mou. Coupe court, sous une seconde. Jamais une personne réelle.

### Polices
Une police dont la licence permet la vidéo, chargée par `@font-face` et citée dans `fonts: ['600 40px "Ma Police"']`. Une grotesque très grasse pour les mots géants, une police à empattements en italique pour une phrase intime. Les paquets npm `@fontsource/…` donnent les fichiers de beaucoup de polices libres. L'une ou l'autre mène ; la seconde ne sert que de contraste.

## Aller vite sans se tromper

1. Prépare d'abord les images et les sons, puis la feuille de temps, puis les plans fixes.
2. Regarde une planche après chaque plan écrit, pas à la fin.
3. Pour un raccord, demande dix images consécutives autour de la coupe : 7.8, 7.8333, 7.8667…
4. Rends la version pleine quand le brouillon est bon. Un plan corrigé se refait avec `again`.

## L'export

- MP4, H.264 High, `yuv420p`, 30 images par seconde, `+faststart`, AAC 256 kb/s en stéréo (fait par `render.cjs`, 20 Mb/s au plus).
- X recompresse tout. Sa documentation recommande 1280 × 720, 30 ou 60 images par seconde et au moins 5 000 kb/s ; un fichier en 1920 × 1080 garde de la marge. Les comptes sans abonnement ont jusqu'à 20 minutes. Vérifie sa page à jour avant d'envoyer.
- La recompression mange le grain fin, les dégradés sombres et les petits textes de couleur. Ajoute un peu de grain dans les dégradés pour éviter les bandes, et regarde le résultat une fois en ligne.
- La vignette est la première image : vérifie-la à part.
