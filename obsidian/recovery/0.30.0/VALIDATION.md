# JW Study Desk 0.30 — Validation avant RC1

## Base de distribution
Le paquet est reconstruit à partir du ZIP 0.22.9 vérifié par SHA-256, corrigé en 0.22.10 puis modifié par des remplacements à ancre unique et une couche d’ergonomie ciblée. Les sources TypeScript récentes ne sont pas complètes. Ne pas reconstruire cette version à partir de l'ancien arbre TypeScript. Le plugin conserve son identifiant `atlas-biblique` et le moteur stable de recherche WOL ; la bêta Explorer n'est pas chargée. Les données utilisateur ne sont pas migrées ni supprimées.

## Contrôles automatisés
- Syntaxe du bundle complet, intégrité ZIP, inventaire et sommes des fichiers.
- Tests des raccourcis, état actif, mode concentration, isolement des panneaux, repli sur les commandes natives, fermeture des fenêtres et nettoyage.
- Tests de conversion de l'année historique et conservation du contexte documentaire.
- Test Chromium de la couche de navigation avec un panneau représentatif, shadow DOM, redimensionnement et événements DOM réels. Ce n'est pas un test complet d'Obsidian.

## Essais manuels indispensables
Utiliser un coffre de test ou une copie de sauvegarde. Fermer Obsidian, conserver le dossier d'origine du plugin et son data.json, remplacer les fichiers distribués sans supprimer les fichiers personnels. Réouvrir et vérifier :
- Recherche WOL simple et référence de publication complexe ; ouverture des résultats, citation, collecte et reprise de lecture.
- Accueil, Bible, bibliothèque, Atlas, Atelier discours ; lecture, création et reprise d'un plan existant.
- Atlas : frise, carte, changement de largeur du panneau, zoom, année avant notre ère et de notre ère, refus de zéro, filtres, couches, mode concentration.
- Fiche d'événement : ouverture de la carte, contexte historique de l'événement, période visible et année centrale, retour vers la fiche, Escape et navigation clavier.
- Thèmes clair et sombre, petite fenêtre et grand écran, deux panneaux, fermeture/réouverture et redémarrage.
- Vérification des notes, plans, préférences et personnalisations géographiques existantes.
- Console Obsidian : absence d'erreur liée au plugin durant les scénarios ci-dessus.

Ne pas publier comme RC stable tant que les essais dans Obsidian n'ont pas été effectués. En cas de problème, désactiver le plugin puis remettre la copie du paquet précédent sans écraser les données du coffre.
