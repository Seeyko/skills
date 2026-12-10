---
name: app-paywall
description: Concevoir le paywall d'une app payante et ses abonnements (offres, essai, prix, demande d'avis). À utiliser quand on crée une app payante, qu'on touche à son paywall, à ses prix ou à ses abonnements, ou qu'on demande « dur ou freemium ? ».
---

# Le paywall

Le texte suit [`write-copy`](../write-copy/SKILL.md), l'interface suit [`design-interface`](../design-interface/SKILL.md).

## Le but
Le paywall demande de l'argent au moment où la personne sait pourquoi elle paierait, et sans rien lui cacher. Le reste (dur ou freemium, essai, prix) est une décision par produit : on la prend, puis on la mesure.

## Les principes
1. **La valeur d'abord, le prix ensuite.** Le paywall vient après le moment où elle a senti ce que le produit lui apporte ([`app-onboarding`](../app-onboarding/SKILL.md)). Celle qui arrive au paywall après un bon parcours veut déjà continuer : le paywall n'a plus à convaincre, seulement à ne pas faire peur.
2. **Honnête.** Le montant vraiment débité est le prix le plus visible, la date du premier paiement est écrite, et annuler est simple et dit. La peur du piège à abonnement est la première raison de partir : on y répond en montrant, pas en rassurant.
3. **Le bouton d'avant ne promet rien que le paywall ne donne.** Un bouton « Voir mon résultat » qui ouvre un prix, c'est une confiance perdue.
4. **Après l'achat, l'usage.** L'écran suivant ouvre le premier vrai usage, pas un tour.
5. **On juge sur ce que les gens paient vraiment**, après l'essai et au renouvellement, jamais sur les débuts d'essai.
6. **Un paywall se teste.** L'offre, le prix, l'essai et l'endroit où il s'ouvre sont des paris. Pose de quoi les comparer dès le premier jour ([`product-analytics`](../product-analytics/SKILL.md)).

## Les questions à te poser
- **Qu'a-t-elle déjà reçu quand le prix arrive ?** Si la réponse est « rien encore », le paywall est trop tôt, ou le aha manque.
- **Dur ou freemium ?** Un paywall dur convertit mieux quand la valeur se sent dès l'onboarding et que le produit coûte à faire tourner. Une part gratuite se défend quand la valeur vient avec l'usage répété, le réseau ou ce que les gens créent. Écris ton choix et sa raison.
- **Qu'est-ce qui te coûte à chaque usage ?** Faire payer ce qui coûte (un appel à un modèle, par exemple) se comprend tout seul, et laisse le reste ouvert pour faire connaître le produit.
- **Quel engagement demande le produit ?** Un résultat qui prend des semaines pousse vers l'annuel ; un besoin ponctuel vers une offre courte ou un achat unique.
- **De quoi a-t-elle peur ?** D'oublier d'annuler, de payer pour rien, de ne pas y arriver. Chaque peur a sa réponse visible sur l'écran.
- **Qui sont tes premiers utilisateurs ?** Un accès offert aux tout premiers donne les premiers avis et les premiers retours.

## Des exemples pour voir l'idée
Inventés, pour montrer le raisonnement.
- **Peur d'oublier d'annuler** → une frise « aujourd'hui · rappel la veille · premier débit », et le rappel envoyé pour de vrai.
- **Un outil qui appelle un modèle à chaque usage** → l'usage de base reste gratuit, ce qui coûte est payant, et c'est dit simplement.
- **Une app de notes de lecture** → la valeur vient avec le temps : une part gratuite généreuse, le paywall sur ce qui sert aux habitués (recherche dans toutes les notes, export).

## À éviter
- Optimiser les débuts d'essai : beaucoup démarrent et annulent le premier jour.
- Recopier le paywall d'une autre app sans s'être posé ses questions.
- Un prix ou un paywall sur une capture de la fiche du store.

## Avant de livrer
- [ ] Le choix (dur ou freemium, offres, essai) est écrit avec sa raison.
- [ ] Le prix débité, la date du premier paiement et la façon d'annuler se lisent sans chercher.
- [ ] Restaurer les achats, les conditions et la confidentialité sont là.
- [ ] Les événements sont posés, avec une date de relecture des chiffres.
