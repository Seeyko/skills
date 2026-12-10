# Orchestrer les agents

Le but : des agents autonomes. Tu lances la tâche depuis ton téléphone ou ton ordinateur, les agents font tout le reste et ne te demandent que ce qu'ils ne peuvent pas trouver ou créer eux-mêmes.

## Quel modèle pour quoi
Les noms ci-dessous sont ceux d'aujourd'hui. Quand une nouvelle famille sort, garde les rôles et change les noms.
- **Le modèle le plus fort (Fable)** analyse, cherche, relit, conçoit et **tranche** les questions ouvertes. Un premier agent écrit le besoin en termes purement fonctionnels, puis un agent Fable conçoit la solution.
- **Le plus fort décide comment, les autres appliquent.** Un agent fort écrit la façon de faire une fois, des agents moins chers l'appliquent partout de la même manière : c'est ce qui garde un grand chantier cohérent.
- **Une consigne de délégation est légère** : quoi faire et pourquoi. Pas d'avis technique préformé, l'agent explore et propose. Trop de contraintes et de contexte rendent un agent créatif conforme et sans surprise : donne-lui la marque, pas tes règles de code.
- **L'avis d'un autre modèle est une entrée, pas un ordre.**
- **Le coordinateur d'un domaine propose son travail.** Il n'attend pas qu'on lui dise quoi faire : il cherche les idées de son domaine (articles, corrections, gains), les classe par potentiel et les met devant le propriétaire. Proposer fait partie du rôle.
- **Un skill garde le chemin qui marche**, pas le récit des erreurs, et des façons de ne pas se tromper plutôt que des faits écrits en dur. Il reste assez simple pour être rejoué seul.
- **La veille fait partie du travail.** Des outils sortent chaque semaine : avant un gros chantier, cherche ce qui existe depuis le mois dernier.
- **Opus** code, et fait les audits en parallèle (effort élevé).
- **Un modèle plus petit et moins cher** (Sonnet, Haiku) sert pour les sous-agents nombreux et répétitifs (essayer de casser une app, trier une longue liste).

## Par type de tâche

| Tâche | Comment l'orchestrer |
|---|---|
| Un gros chantier produit (une app, un onboarding, l'ASO) | Un **projet Claude** : un coordinateur dans le chat, **un fil par chantier** (étude d'audience, onboarding, ASO, vidéo, TestFlight). Les fils se passent leurs résultats. Le fil qui code renvoie une étude au coordinateur, qui ouvre un fil dédié. |
| Une étude (audience, études de cas, concurrents) | Un agent Fable dédié ([`audience-researcher`](../../../agents/audience-researcher.md) pour l'audience), qui revient avec « ce qu'on garde, ce qu'on retire, ce qu'on améliore ». |
| Un regard neuf sur une référence (une vidéo, une app) | Deux analyses : la tienne, et un Fable qui n'a **que la matière brute**. Garde ce qui converge. |
| Relire un texte | Deux relecteurs Fable en parallèle, un par angle : [`copy-cutter`](../../../agents/copy-cutter.md) (la grille de suppression) et [`story-reviewer`](../../../agents/story-reviewer.md) (le récit et le ressenti). L'agent principal arbitre. |
| Une liste d'erreurs ou de bugs (analytique, issues) | Trie la liste toi-même, en un passage (vraie ou non, fermée avec un commentaire). Un sous-agent seulement pour une erreur qui demande une vraie enquête, ou pour un correctif indépendant des autres : chaque sous-agent relit son contexte, et coûte du temps et des jetons. |
| Plusieurs PR rouges | Un sous-agent Opus par PR pour la rendre verte. |
| Accélérer une CI, une migration technique | Un agent par techno, puis un autre agent relit chaque branche en cherchant ce qui casse. Petites PR, chiffres avant et après. |
| Un audit de design | Le skill `impeccable`, un agent Opus en lecture seule par écran, puis une PR présentée sans fusion. |
| Les annonces d'un fournisseur | Une session lit tout, puis lance une session et une PR par sujet utile. |
| Chercher les bugs chaque jour | Une routine quotidienne : des Sonnet tentent de casser l'app sur une pile complète (build de prod, API, vraie base), des Opus écrivent le correctif et le test, une PR par bug, lisible en une minute (titre qui dit le bug, captures, preuve). |
| Une infra qu'une session ne peut pas atteindre | Écrire un **runbook** dans la PR, puis le passer à un agent qui a les accès. |
| Un refus d'App Review | Une réponse point par point, par le CLI ou le navigateur, avec une vidéo de l'app en usage, ou des captures de l'appareil demandé et la liste des appareils testés. |
| Une tâche récurrente | Un projet Claude avec un déclencheur planifié (chaque semaine, chaque jour), ou une routine. Une veille tourne au plus toutes les 3 h : plus souvent, elle dérange. Elle ne parle que s'il y a du nouveau. |
| Veiller sur la branche principale | « Vert » veut dire **déployé** : la routine juge le run du commit de tête **et** le deploy. Un e2e annulé ou un vieux run vert ne compte pas. |
| Un nouveau format vu ailleurs (un post, une pub) | Un fil d'exploration autonome qui cherche, prototype seul et montre tout avant de publier ([`social-content`](../../social-content/SKILL.md)). |
| Garder la méthode à jour | Une routine quotidienne [`distill-practice`](../../distill-practice/SKILL.md) relit les fils et range ce qui a été demandé ou validé. |
| Une analyse sans action | Seulement un document d'analyse. Pas de PR. Un plan ou une analyse ne se fusionne jamais tout seul. |

## Le suivi d'une PR
- Le titre et la description suivent [`present-work`](../../present-work/SKILL.md) : lisibles par un chef de produit, captures d'abord.
- L'agent qui ouvre une PR la suit jusqu'à un état final : **fusionnée**, **verte et laissée au propriétaire**, ou **rouge avec un verdict**. Puis il se désabonne et s'arrête.
- Petite PR verte : l'agent la fusionne (squash). Une surface sensible (paiement, sécurité, migration, CI, contrat d'API mobile) ou un plan : « prête pour relecture ».
- Une relance par panne d'infra. Deuxième panne : un verdict, pas de boucle.

## Les machines
- Une machine toujours allumée (un Mac pour iOS) fait les builds, le simulateur, App Store Connect et les runners de CI. Une session à distance y tourne en permanence, pour lui parler depuis le téléphone.
- Les sessions cloud codent. Elles n'écrivent jamais en production : une écriture en prod passe par la machine qui a les accès, avec l'accord écrit du propriétaire.
- La CI et le déploiement suivent le skill [`ci-cd`](../../ci-cd/SKILL.md).
- Une consigne nouvelle part à tous les agents qu'elle touche, tâches planifiées comprises : une routine qui garde l'ancien texte refait l'ancienne erreur chaque jour.
- Une routine ne demande l'attention que pour du neuf. Si elle n'a rien à faire, ou si elle a tout réparé seule, elle ferme son fil. Un blocage déjà signalé ne se redit pas à chaque passage.
- Tous les accès d'administration passent par un réseau privé (Tailscale ou équivalent).

## La preuve
Des captures avant et après, une vidéo à vitesse réelle, un seul essai d'abord pour un travail payant : voir [`design-interface`](../../design-interface/SKILL.md) et [`present-work`](../../present-work/SKILL.md).

## Garder ce qu'on apprend
- Chaque correction devient une règle dans le skill, la règle ou le `DESIGN.md` du sujet, avec sa raison, dans la même PR.
- Les fils d'un projet déposent leurs leçons en cours dans un fichier partagé par sujet, puis les rangent dans le skill à la fin de la PR.
- Une mémoire MCP garde les leçons courtes (voir [`memory-first`](../../memory-first/SKILL.md)).
