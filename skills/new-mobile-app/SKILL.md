---
name: new-mobile-app
description: Démarrer une nouvelle app iOS, de l'idée à la première version sur l'App Store, avec un onboarding et une fiche soignés. À utiliser pour « crée une app », « fais une app avec un onboarding », « nouvelle app mobile », ou quand on ajoute un client iOS à un projet.
---

# Une nouvelle app mobile

Ce skill donne l'ordre des étapes et renvoie au skill de chacune. Lis aussi [`work-with-agents`](../work-with-agents/SKILL.md) pour la façon de travailler et [`pick-stack`](../pick-stack/SKILL.md) pour la stack. Si une mémoire MCP est branchée, lis d'abord ses leçons du sujet ([`memory-first`](../memory-first/SKILL.md)).

## 1. Décider vite
- **Une phrase fixe tout** : l'app, pour qui, ce qu'elle change. Pose seulement les questions dont tu ne peux pas trouver la réponse, toutes ensemble, au début.
- **Pour qui ?** L'étude d'audience d'abord ([`audience-study`](../audience-study/SKILL.md)) : elle nourrit l'onboarding, la fiche et le site.
- **Une maquette jouable**, essayée sur un téléphone, avant le code ([`design-interface`](../design-interface/SKILL.md)). Changer une maquette coûte une minute ; changer une app, une journée.
- **Une conception courte, puis un go** ([`design-backend`](../design-backend/SKILL.md)) : le modèle de données, les écrans, les gestes, les budgets de performance, les questions ouvertes.

## 2. Le dépôt
Pars de [`../../templates/mobile-app/`](../../templates/mobile-app/) : `CLAUDE.md`, `DESIGN.md`, `.claude/rules/front.md`, `SECRETS.md`.
- **Le natif de la plateforme**, dans sa version récente (sur iOS : SwiftUI). Le projet se génère depuis un fichier texte relu en PR plutôt que de vivre dans un fichier binaire que personne ne relit.
- **Une API minimale seulement si l'app en a besoin.** Les clés d'IA et de services restent sur le serveur, jamais dans l'app : une clé embarquée se lit.
- **Aucun secret dans le dépôt** : `SECRETS.md` nomme chaque variable et dit où elle vit.
- **Des budgets de performance dès le départ** (l'ouverture, un geste), mesurés, pas supposés.
- **La confidentialité se décide au début** : ce qui part dans l'analytique, ce qui n'y part jamais (santé, données personnelles).

## 3. Construire
- Une PR par chantier, fusionnée quand la CI est verte, sauf une surface sensible ([`work-with-agents`](../work-with-agents/SKILL.md)).
- **Installe l'app sur un vrai téléphone dès le premier build.** Une app se juge à l'usage réel, pas au simulateur.
- **La suppression du compte et la déconnexion** sont prévues dès la conception : le store les exige, et les ajouter tard touche tout le modèle de données.
- **L'onboarding** : [`app-onboarding`](../app-onboarding/SKILL.md), en entier, avant la première review.
- **Le paywall**, si l'app est payante : [`app-paywall`](../app-paywall/SKILL.md).

## 4. Sortir
- **Relis les raisons de refus déjà vues** avant chaque envoi. Garde-les dans le projet (un skill ou un fichier), et ajoutes-y chaque nouveau refus : le même refus ne doit pas tomber deux fois.
- **Un audit de conformité avant chaque soumission**, contre une checklist publique à jour ([`CREDITS.md`](../../CREDITS.md)) et les règles d'Apple lues le jour même. Il couvre notamment : le prix réellement facturé bien visible, la confidentialité déclarée qui suit le code réel, une IA tierce nommée et acceptée avant le premier envoi de données, l'abonnement décrit dans la fiche.
- **Un audit de qualité avant une version importante** (accessibilité, mode sombre, widgets, données exportables) : on applique ce qui sert la personne, pas une case cochée.
- **La fiche** : [`app-store-optimization`](../app-store-optimization/SKILL.md). Captures et visuels sont prêts avant la review.
- **Tout passe par le CLI ou l'API** du store, le navigateur en dernier recours. Jamais un copier-coller pour l'humain.
- **Des testeurs pendant la review** (un groupe interne, un groupe de proches). On ne casse pas une review en cours pour un petit correctif.
- **Les correctifs se regroupent** dans une version qui en porte plusieurs, pas une par correctif : les testeurs mettent à jour une fois, la review passe une fois. Elle part en test pour tous, et la version de prod attend, prête à publier, le geste du propriétaire.
- **Un refus se répond point par point**, avec une vidéo de l'app en usage ou les captures demandées, et la liste des appareils testés.
- Le code d'un build envoyé au store est sur `main`. Préviens l'humain à chaque sortie.

## 5. Après la sortie
- Les retours des testeurs se discutent, ils ne s'appliquent pas tels quels.
- L'analytique décide de la suite de l'onboarding et du paywall ([`product-analytics`](../product-analytics/SKILL.md)).
- Ce que l'app t'a appris, s'il vaut pour d'autres projets, va dans le skill du sujet ([`distill-practice`](../distill-practice/SKILL.md)). Le reste va dans la mémoire du projet.
