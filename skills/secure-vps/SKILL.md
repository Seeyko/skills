---
name: secure-vps
description: Sécuriser un serveur (VPS) de bout en bout - accès par réseau privé, SSH, pare-feu, Docker, cloisonnement des services et des agents, mises à jour, sauvegardes, traces - puis prouver le résultat depuis l'extérieur. À utiliser dès qu'on commande un serveur, avant d'y mettre une prod ou un agent, pour auditer un serveur existant, ou quand on entend « sécurise le VPS », « cloisonne », « on est exposés ? ».
---

# Sécuriser un serveur

**Aucun serveur n'est impénétrable.** Ce skill vise trois choses : presque rien à attaquer depuis Internet, une intrusion qui reste enfermée là où elle entre, et une machine qu'on sait reconstruire. Ne promets jamais « 100 % » : dis ce qui est fermé, ce que tu as vérifié, et ce qui reste (« Ce qui reste comme risque »).

Les commandes sont dans [`references/setup.md`](references/setup.md), dans l'ordre. Le contrôle en lecture seule est dans [`references/audit.sh`](references/audit.sh). Elles visent Debian et Ubuntu : relis la doc officielle de ta version avant de les lancer.

## Avant de toucher à quoi que ce soit
1. **Fais l'état des lieux** avec le script d'audit. Il ne change rien. Une machine déjà en service a des accès dont quelqu'un dépend : liste-les avant de fermer.
2. **Garde une porte de secours**, et essaie-la : la console de l'hébergeur, protégée par une double authentification.
3. **Prends un instantané** si la machine porte déjà quelque chose.
4. **Demande l'accord** pour une machine en service. Un audit est libre, un pare-feu ou un redémarrage ne l'est pas.

## Ne pas s'enfermer dehors
C'est l'accident le plus fréquent, bien avant l'attaque.
- La session ouverte reste ouverte. On teste chaque changement d'accès dans une **deuxième** connexion.
- On valide une configuration avant de la charger (`sshd -t`).
- Avant d'activer un pare-feu, on programme son **retour arrière automatique** dans dix minutes, et on l'annule une fois la deuxième connexion réussie.
- On ferme SSH sur Internet seulement après s'être connecté par le réseau privé.

## Les couches, et pourquoi
1. **L'administration passe par un réseau privé** (Tailscale, WireGuard). SSH, panneaux, bases et tableaux de bord n'ont pas d'adresse publique. *Pourquoi* : un port que personne ne voit ne se force pas, même le jour où une faille sort.
2. **SSH par clé seulement, jamais en root.** Un compte par personne et par machine, une clé par appareil, pour en retirer une sans couper les autres.
3. **Le pare-feu refuse tout par défaut**, en IPv4 et en IPv6. On ouvre ce que la machine sert au public, rien d'autre : souvent 80 et 443, parfois rien.
4. **Docker contourne le pare-feu de l'hôte.** Un port publié (`-p 5432:5432`) est ouvert sur Internet même si `ufw` dit le contraire. On ne publie que le proxy web, et on ferme le reste dans la chaîne `DOCKER-USER`.
5. **Chaque service est enfermé** : pas root dans le conteneur, aucun privilège en trop, une limite de mémoire et de processus, un réseau par projet, et la base sur un réseau sans sortie. *Pourquoi* : le jour où un site tombe, le voisin tient.
6. **Le groupe `docker` et le socket Docker valent root.** On les donne comme on donne root : à presque personne, et jamais à un conteneur exposé sans intermédiaire filtrant.
7. **Un agent est un utilisateur à risque.** Il lit des contenus qu'il n'a pas écrits et peut être manipulé. Il a son propre compte, sans `sudo` libre ni groupe `docker`, avec des jetons limités à sa tâche. Au mieux, il a sa propre machine, d'où il ne peut pas atteindre la prod.
8. **Le réseau privé se cloisonne aussi.** Par défaut, toutes ses machines se parlent souvent librement : un poste volé ouvre tout. On écrit qui parle à qui, et sur quel port.
9. **Les correctifs de sécurité s'installent seuls, et la machine redémarre.** Un noyau corrigé mais pas démarré ne protège de rien : choisis un créneau de redémarrage, ou une alerte que quelqu'un traite.
10. **Les secrets vivent sur la machine qui s'en sert**, lisibles par un seul compte, jamais dans une image, un dépôt ou un journal.
11. **Les sauvegardes sortent de la machine, chiffrées, et se restaurent.** Le serveur ne doit pas pouvoir effacer ses anciennes sauvegardes : un rançongiciel commence par là. Une sauvegarde jamais restaurée n'en est pas une.
12. **On garde des traces, et quelqu'un est prévenu** : une connexion, un changement de compte, de clé ou de pare-feu, un service tombé. Une trace qui compte part hors de la machine, sinon l'intrus l'efface.

## Les questions à te poser
- Que sert cette machine au public ? Si la réponse est « rien », aucun port ne reste ouvert.
- Si ce service est pris, qu'est-ce que l'attaquant atteint ensuite ? Les autres projets, la base, les autres serveurs ?
- Qui peut devenir root, par quel chemin ? Compte `sudo`, `docker`, l'agent, le runner de CI, le panneau de déploiement, l'hébergeur.
- Si cette machine disparaît ce soir, combien de temps pour la refaire, et avec quelles données perdues ?
- Le site est derrière un CDN ? Alors le serveur n'accepte le web que de lui, sinon on contourne ses protections en visant l'adresse directe.
- Cette règle gêne-t-elle quelqu'un au point qu'il la contournera ?

*Exemple inventé* : un serveur porte la boutique d'un fleuriste, son blog et un agent qui rédige les articles. Le blog est piraté par une extension. Sans cloisonnement, l'intrus lit la base des commandes. Avec un réseau par projet et un compte limité pour l'agent, il n'a que le blog, qu'on refait depuis la sauvegarde.

## Prouver
« C'est configuré » ne prouve rien. On vérifie l'effet, et on garde la sortie.
- [ ] **Depuis une machine hors du réseau privé**, un scan de tous les ports ne montre que ceux qu'on a voulus, en IPv4 et en IPv6.
- [ ] Un conteneur d'essai publié sur un port au hasard ne répond pas depuis Internet.
- [ ] SSH refuse root et refuse un mot de passe.
- [ ] La porte de secours fonctionne.
- [ ] Après un redémarrage, tout est encore fermé et tous les services sont revenus.
- [ ] Une restauration a réussi sur une machine ou une base jetable.
- [ ] Une alerte d'essai est arrivée à quelqu'un.
- [ ] L'audit ne montre plus de point à voir, ou chaque point qui reste est accepté et écrit.

Un point que tu n'as pas pu vérifier se dit « non vérifié », pas « bon ». Rejoue l'audit chaque mois et après chaque nouveau service : une configuration dérive.

## Ce qui reste comme risque
À dire à la personne, avec ses mots, à chaque fois :
- **L'application elle-même.** Le port 443 est ouvert : une faille du site passe à travers tout le reste. C'est la porte la plus probable.
- **L'hébergeur.** Qui tient son compte tient la machine : console, disque, réinstallation. Double authentification obligatoire.
- **Le compte du réseau privé et les postes de travail.** Un ordinateur volé et déverrouillé a tes accès.
- **Les failles pas encore connues**, du noyau, de SSH ou de Docker. Un conteneur n'est pas une machine virtuelle : pour deux projets qui ne doivent jamais se toucher, prends deux serveurs.
- **Ce qu'on installe** : une image, un paquet ou une extension piégés entrent par la grande porte.
- **La saturation** (déni de service) : elle se traite chez l'hébergeur ou le CDN, pas sur la machine.

## Si la machine est déjà compromise
On ne nettoie pas : on ne sait jamais si on a tout retiré.
1. Isole-la du réseau, sans l'éteindre si tu veux comprendre, et prends un instantané.
2. Depuis une autre machine, change **tous** les secrets qu'elle a vus : clés, jetons, mots de passe, accès aux sauvegardes.
3. Reconstruis à neuf, avec des données d'avant l'intrusion.
4. Cherche la porte d'entrée avant de rouvrir, sinon elle resservira.

## Rendre le travail
Un tableau avant et après, couche par couche, avec la preuve de chaque ligne, puis les risques acceptés ([`present-work`](../present-work/SKILL.md)). Ce compte rendu décrit une vraie machine : il reste privé, jamais dans un dépôt public.
