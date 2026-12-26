---
name: pick-stack
description: Choisir la stack, l'hébergement et les services d'un nouveau projet (app iOS, app iOS + web, plateforme, site), et répartir le travail entre les machines. À utiliser au démarrage d'un projet, avant d'ajouter un service, ou pour migrer depuis une plateforme hébergée (Vercel, Supabase).
---

# La stack

Une stack de développeur solo qui travaille avec des agents : peu chère, auto-hébergée quand c'est simple, et pilotable de bout en bout par API ou CLI. Un agent qui ne peut pas piloter un outil seul te le renvoie, et tu redeviens le goulot.

## Comment choisir
- **Le moins de fournisseurs possible.** Chaque service en plus est un compte, une facture, une panne et une doc de plus. Une base Postgres fait souvent ce qu'on allait demander à trois services.
- **Pilotable par un agent.** Un outil sans API ni CLI coûte un humain à chaque usage.
- **Remplaçable.** Le code ne connaît d'un fournisseur qu'une adresse et un contrat, pour pouvoir en changer.
- **La dernière version stable**, lue dans la doc officielle le jour du choix, pas dans ta mémoire ni dans ce skill.
- **Aucun secret dans le dépôt** : ils vivent sur la machine qui s'en sert (un fichier lisible par elle seule) ou dans l'environnement du service.

## Les machines, par rôle
- **Une machine toujours allumée pour ce qui exige du matériel** : les builds iOS demandent un Mac. Elle porte aussi les runners de CI auto-hébergés et une session à distance qu'on pilote depuis le téléphone. Un seul build lourd à la fois, sinon tout ralentit.
- **Un serveur pour les petits projets** (API, sites, outils auto-hébergés), avec une plateforme de déploiement qui fait le travail (Dokploy, par exemple). Lire y est libre ; écrire en prod demande l'accord écrit.
- **Un serveur à part pour la prod d'un projet qui compte**, avec ses sauvegardes hors de la machine.
- **Un réseau privé** (Tailscale ou équivalent) pour tous les accès d'administration. Chaque serveur se sécurise avant de porter quoi que ce soit ([`secure-vps`](../secure-vps/SKILL.md)).

## Les choix par défaut, et pourquoi
| Besoin | Choix | Pourquoi |
|---|---|---|
| Hébergement | Un VPS avec une plateforme de déploiement | Moins cher qu'une plateforme hébergée, tout au même endroit |
| DNS | Le registrar par son API, après un instantané de la zone | Un changement à la main ne se relit pas et ne se défait pas |
| Médias, CDN, anti-robot | Cloudflare (R2, Turnstile) | Bon marché, une seule console |
| IA | Claude, derrière une passerelle côté serveur | La clé ne quitte jamais le serveur, et on voit coûts et erreurs |
| Analytique, erreurs, drapeaux | Un seul outil (PostHog, région UE) | Un seul endroit où un agent lit tout ([`product-analytics`](../product-analytics/SKILL.md)) |
| Paiement | Stripe sur le web, les achats intégrés sur iOS | Ce que chaque plateforme exige ou fait le mieux |
| E-mails transactionnels | Un service dédié (Resend, par exemple) | La délivrabilité est un métier |
| Mémoire des agents | Un MCP de mémoire qui garde des leçons par sujet | Voir [`memory-first`](../memory-first/SKILL.md) |

## Les stacks par type de projet
| Projet | Stack |
|---|---|
| App iOS | Le natif (SwiftUI), le projet généré depuis un fichier texte. Une API minimale seulement si besoin. |
| App iOS + web | Un monorepo Bun : une API TypeScript (Hono, Drizzle, Postgres), un web React, le client iOS natif. La logique métier vit sur le serveur, ou dans un module partagé. |
| Plateforme web + mobile | Une API typée, un web React, un client mobile, Postgres, et des tests de bout en bout sur la vraie pile. |
| Site vitrine | Du HTML et du CSS statiques, sans build ([`new-website`](../new-website/SKILL.md)). |

## JavaScript et TypeScript : Bun, jamais npm
Bun fait tout : runtime, paquets, scripts, tests, vérification des types. On n'utilise ni npm, ni pnpm, ni yarn, nulle part (dépôt, CI, images, docs) ; `bunx` remplace `npx`.
- *Pourquoi* : un seul outil à installer et à comprendre, pour l'humain comme pour l'agent, et une installation bien plus rapide à chaque job de CI.
- La version de Bun s'écrit à un seul endroit (`packageManager` du `package.json`) et la CI comme les images la lisent.
- Le lockfile texte est commité, et la CI installe sans le changer (`bun install --frozen-lockfile`).
- Une doc tierce dit `npm install` ? Traduis en `bun add`. Seule exception : un registre qui n'accepte une publication que par son propre outil.

## Les conventions de déploiement
- Une fusion sur `main` déploie en prod ([`ci-cd`](../ci-cd/SKILL.md)).
- Une copie isolée et anonymisée de la prod pour tester en ligne, déployée depuis sa propre branche.
- Plusieurs comptes de développeur (perso, société) peuvent cohabiter sur la même machine de build, chacun avec ses certificats.
