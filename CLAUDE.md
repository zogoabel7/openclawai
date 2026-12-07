# Atelier visuels : instructions pour Claude

Ce dépôt est l'atelier de création de visuels marketing de l'utilisateur, un francophone basé au Cameroun.
**Avant toute chose, lis `MEMOIRE.md`** : historique complet, méthode, marque NEUF, offres et tâches en cours.
**Mets `MEMOIRE.md` à jour à chaque étape importante** (décision, livrable, retour de l'utilisateur, leçon apprise), puis commit et push.

## Règles non négociables
1. **Réponds en français.** Tutoiement dans les accroches et les appels à l'action des visuels (jamais « vous » dans un appel à l'action).
2. **Pose des questions plutôt que d'inventer** des infos : prix, dates, adresses, numéros, délais.
3. **Crédits ElevenLabs** : ne lance JAMAIS une génération sans avoir donné le coût estimé (`estimate_only` d'abord) ET reçu l'accord explicite de l'utilisateur. Toujours `generations_count: 1`.
4. **Règle 60/30/10** des couleurs, toujours.
5. **Pas de rendu générique, « IA » ou template web.** Le style attendu est celui de ses références : vraie photo ou matière, visage humain, compositions en couches qui se superposent (texte derrière un sujet, déchirures, collage), grain, couleur comme environnement, polices de caractère, infos en fragments (micro-textes de magazine) plutôt qu'en paragraphes.
6. Avant de refaire un visuel : un **roast** honnête (note sur 10, points forts, points faibles), puis la direction pour un 9/10.

## Méthode qui marche
Photo ou scène générée par l'IA **sans aucun texte**, puis toute la typographie, le logo, les prix et les numéros posés **en code** (HTML + Playwright).
Voir `MEMOIRE.md` › Méthode technique, `atelier/` (gabarits et rendu) et `atelier/prompts.md` (prompts qui ont fonctionné).
