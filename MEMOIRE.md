# MÉMOIRE DU PROJET : atelier de visuels + marque NEUF

> Mémoire vivante. À relire en début de session, à mettre à jour à chaque étape (décision, livrable, retour, leçon).
> Dernière mise à jour : 2026-12-07

---

## 1. L'utilisateur et sa façon de travailler

- Francophone, au Cameroun (Yaoundé et Douala). Il veut que je travaille comme **une équipe de designers, graphistes, motion designers et community managers**.
- Son activité : il récupère des visuels faibles vus en statut ou sur Facebook, les **refait en mieux** et les propose aux propriétaires (démarchage). Il lance sa propre marque de service : **NEUF** (voir §5).
- **Ses règles et préférences (à appliquer sans qu'il les répète)**
  - « S'il y a des questions, pose-les plutôt que d'inventer des informations. »
  - Règle **60/30/10** des couleurs.
  - **Jamais de crédits ElevenLabs dépensés sans estimation ET accord explicite.** Il a été très fâché par une génération de 2 080 crédits lancée sans prévenir.
  - Il déteste le **générique, le « typiquement IA », le template, le look interface web**. Il veut du « soft et professionnel », dans l'esprit de ses références.
  - Il n'aime pas le **vouvoiement** dans les accroches et les appels à l'action, ni l'écriture inclusive avec points médians.
  - Il veut des **formulations courtes qui disent tout**.
  - Il apprécie le **roast** (critique notée sur 10) avant chaque refonte.
  - Pour les commentaires de prospection : il aime les phrases **qui piquent**.
  - Lisibilité **sur téléphone** avant tout. Exemple : des avant/après en paysage ont été jugés illisibles, il a fallu les refaire en vertical.

## 2. Ce qui fait un 9/10 (leçons apprises de ses références et de ses retours)

**Ce que ses références ont en commun :**
- Une **vraie photo, de la matière** (papier, déchirure, journal, post-it, scotch), un **visage humain avec de l'attitude**.
- Une **composition en couches** : le titre passe DERRIÈRE le sujet (une tête, une assiette, de la vapeur), des éléments se chevauchent.
- La **couleur utilisée comme environnement**, pas comme des aplats d'interface. Une seule couleur d'accent, mais osée.
- Des **polices de caractère** : condensées géantes, serif italique, script. La typo se mêle à l'image (coupée, découpée en tranches, glitch).
- Les **infos en fragments** : micro-textes de 2 ou 3 mots dans les coins, façon magazine. Jamais de paragraphes.
- Du **grain et de la texture**.

**Ce qu'il a rejeté :**
- Des cartes et pastilles d'interface, des dégradés dorés sur le texte, des rangées d'icônes, du « glow ».
- Les concepts « objet mis en scène » trop sages : cadeau, musée, menu de restaurant.
- Les affiches qui **crient** : prix barré, urgence, appel à l'action en plusieurs étapes.

**Pour les commerces locaux :**
- Les défauts typiques : trop de texte (contrat de travail), 4 slogans, mélange tu/vous, pack « coups de pinceau », clip-art, 40 % de la couleur d'accent, contact caché en bas.
- Le détail (tâches, menu complet) va dans la **légende du post**, pas dans l'image.

## 3. Méthode technique (ce qui marche)

### 3.1 Le pipeline gagnant
1. **Roast** du visuel d'origine, puis direction artistique et questions à l'utilisateur.
2. **L'IA génère la scène SANS AUCUN TEXTE**, ni lettre, ni logo. Le prompt précise :
   - le style photo réel (« 50mm, f/2, shallow depth of field, subtle film grain, not CGI ») ;
   - la lumière (clair-obscur, une source chaude) ;
   - un héros clair ;
   - la palette 60/30/10 avec codes hex ;
   - **les zones vides réservées au texte** (« keep the left 50% dark and calm », « top 40% calm », etc.).
3. **Toute la typo, le logo, les prix et les numéros sont posés en HTML/CSS**, rendus en PNG avec Playwright via `atelier/render.js`. L'orthographe et les infos sont ainsi garanties.
4. Les effets de profondeur se font en code. Exemple : la vapeur extraite de la photo et repassée devant le titre, avec `atelier/outils/vapeur_carelle.py`.
5. **Vérification visuelle** du rendu (lecture du PNG), corrections, puis livraison et commit.

**Les fichiers de l'atelier :**
- Rendu : `node atelier/render.js page.html sortie.png LARGEUR HAUTEUR ECHELLE`
- Polices : `atelier/setup.sh`, qui installe les paquets @fontsource avec npm `--ignore-scripts`.
- Les gabarits HTML de chaque projet sont dans `atelier/projets/<projet>/`. Les polices sont référencées en `../../tools/node_modules/@fontsource/...`.
- Polices utiles :
  - Fraunces : serif chaleureuse, italique superbe ;
  - Unbounded : titres larges et modernes ;
  - Jost : texte courant ;
  - Barlow Condensed : condensée ;
  - Anton, Bagel Fat One, Righteous, MS Madi (script) ;
  - Archivo Black, Oswald, Great Vibes, DM Serif Display, Syne, etc.

### 3.2 ElevenLabs (génération d'images)
- **Modèle : `gpt-image-2`.** Les paramètres `aspect_ratio` (9:16, 4:5…), `resolution` (1K/2K) et `quality` (medium) se règlent par `creative_add_flow_node` ou `creative_update_node`. Sans ça, l'image sort en 16:9 par défaut.
- Flow utilisé : `UPAxz2yNM2urQUCbpMi2`. Toujours faire **`estimate_only` d'abord**, puis `generations_count: 1`.
- **Coûts observés :**

| Format | Coût |
|---|---|
| 9:16, 2K, medium | ≈ 267 crédits |
| 4:5, 1K, medium | ≈ 248 crédits (image de 832×1040) |
| 4:5, 2K, medium | ≈ 457 crédits |
| 4:5, 2K, high | ≈ 2 079 crédits (à éviter) |

- **Limites :**
  - Forfait gratuit à 10 000 crédits par mois, avec une **limite quotidienne d'images** (erreur 429 `free_tier_image_limit_reached`). Une génération refusée n'est pas facturée.
  - **Filtre de conditions d'utilisation** : les marques déposées (logos Netflix, Prime Video…) dans le prompt font bloquer la génération. Il faut générer sans marque, puis ajouter les logos en code.
- **Solde au 2026-12-07 : environ 4 640 crédits.**
- Le téléchargement des images passe par `elevenlabsusercontent.com`, autorisé dans l'environnement cloud « openclawai ».
- **Alternative gratuite** : l'utilisateur peut générer lui-même dans ChatGPT avec mes prompts (`atelier/prompts.md`), quand ChatGPT n'est pas limité.

### 3.3 Retouches d'image IA (projet ZERO2APP)
- Remplacer un texte sur une image IA : synthétiser un grain identique au reste de l'image (base médiane, plus des points prélevés sur la vraie texture, bords adoucis), puis superposer le texte en HTML.
- Détourage : modèle ISNet (onnx) avec onnxruntime en Python. Entrée en carré complété de blanc, valeurs divisées par 255, seuil clip((m−0,08)/0,45).
- Vérifier un QR code avec zxing-cpp (OpenCV ne le décodait pas).

## 4. Historique des projets et état

| Projet | Statut | Fichiers |
|---|---|---|
| **CFP NO LIMIT** « Cours du soir » | Livré : v1 et version Noël (bonnet corrigé) | `livrables/CFP_*`, `atelier/projets/cfp/` |
| **ZERO2APP** (formation IA → apps, lancement sans date, 3 **VOLUMES**) | Livré : affiche v4 4:5, QR vérifié, appel à l'action « COMMENTE « APP » » | `livrables/Zero2App_affiche_v4_4x5.png`, `atelier/projets/zero2app/` |
| **Arrdee Streaming** (story de Noël) | Livré : v2 | `livrables/Arrdee_Streaming_Noel_story_v2.png`, `atelier/projets/arrdee/` |
| **Carelle Restaurant** (story) | Livré | `livrables/Carelle_Restaurant_story.png`, `atelier/projets/carelle/` |
| **Bidi-Bidi** (recrutement, 4:5) | Livré, avec légende Facebook rédigée | `livrables/Bidi-Bidi_recrutement_4x5.png`, `atelier/projets/bidi/` |
| **Avant/après** de démarchage (×3) + Gabby Jersey (12/12) | Livré en paysage et en version téléphone | `avant-apres/`, `atelier/projets/avant-apres/` |

**Détails par projet :**

- **ZERO2APP**
  - **Question restée ouverte** : passer « Créez vos apps avec l'IA » et « Scannez pour rejoindre » au tutoiement. Ne rien faire sans sa réponse.
- **Arrdee Streaming**
  - Les infos : 1 mois = 1 000 F par plateforme, 3 mois = 2 500 F pour UNE plateforme, WhatsApp 691 825 047, « Accès rapide · Sans engagement ».
  - Le visuel : salon de Noël, une femme dans un plaid, une télé avec les logos ajoutés en code.
  - **Reste à faire si le client accepte** : remonter la ligne WhatsApp, trop basse (zone de la barre « Répondre »).
- **Carelle Restaurant**
  - Les infos : Logbessou, derrière le campus D, 693 71 80 52, casier de bières à 10 000 F, 6 plats.
  - Le visuel : une photo générée par l'utilisateur dans ChatGPT (taro sauce jaune en héros, une main en manche moutarde, pagne wax). Le titre « Carelle » est en Fraunces, avec la vapeur repassée devant.
- **Bidi-Bidi**
  - Les infos : Aide-restauration, Yaoundé Nyom (dispensaire Messassi, deux boutiques derrière l'université IUSTY), 680 84 29 16 et 691 64 51 17, @bidi-bidi.restaurant.
  - Le visuel : une photo ElevenLabs (serveuse souriante, plateau, fond sombre). Le logo cloche est redessiné en SVG (`atelier/projets/bidi/logo.html`). Titre « Rejoins l'équipe. ».
- **Commentaire de prospection retenu** pour Bidi-Bidi : *« Le ventre d'abord, d'accord ! Mais l'œil mange en premier… et là, il est resté sur sa faim 😉 »*. Suite possible : *« Petite proposition de refonte 👇 Le chef, c'est vous. L'assiette, je m'en occupe 📩 »*.
- **Conseils de démarchage** : n'envoyer que l'avant/après, jamais la HD avant accord. Flouter les numéros ou demander l'accord avant de publier en public.

## 5. La marque NEUF (son service)

- **Nom : NEUF.** Double sens : 9/10, la note visée, et le neuf.
- ⚠️ **POSITIONNEMENT (corrigé par l'utilisateur le 07/12) : NEUF rend PROFESSIONNELLES les affiches GÉNÉRIQUES (faites sur un modèle tout prêt), OU en CRÉE de nouvelles.** On ne parle pas de « vieilles » affiches à « remettre à neuf ». L'« avant » est une affiche générique et criarde, pas une affiche ancienne. Promesse validée sur l'affiche : « Ton affiche fait générique ? Je la rends pro. Ou je t'en crée une. »
- **Slogan** : *« Ta marque, version 9/10. »* Variante : *« On remet ta marque à neuf. »*
- **Logo retenu : piste 01 « La coupe »**
  - « NEUF » en Unbounded 800. Une barre **bleu Klein** coupe le mot en diagonale entre E et U : « NE » pâle comme un avant (#cfc6b6 sur fond crème, #4a4540 sur fond noir), « UF » net comme un après.
  - Avatar : le « N » coupé de la même façon.
  - Fichiers : `NEUF/` (fond crème, fond noir, transparent, avatar WhatsApp 2048). Sources : `atelier/projets/neuf/`.
  - Les pistes 02 (sceau « 9/10 ») et 03 (« neuf/ » éditorial) n'ont pas été retenues. Le sceau 9/10 reste possible comme élément secondaire.
- **Couleurs (60/30/10)** : crème papier **#F3EDE2** à 60 %, encre noire **#141210** à 30 %, bleu Klein **#2B3BFF** à 10 %.
- **Polices** : Unbounded (titres, chiffres), Fraunces italique (mots qui touchent), Jost (texte).
- **Ton** : tutoiement, phrases courtes, un peu piquant.
- **Contact : WhatsApp +237 682 61 12 16** (toujours AVEC l’indicatif +237 désormais, demande de l’utilisateur le 10/12). Pas encore d’Instagram, Facebook ou TikTok.
  - Conseils donnés : passer sur WhatsApp Business (catalogue, message d'accueil, réponses rapides, étiquettes), envisager une deuxième puce, créer plus tard un Instagram « vitrine ».
  - Le vrai moteur, c'est la prospection directe (refonte, avant/après, commentaire, DM).

### 5.1 Les offres (validées implicitement, à reconfirmer si doute)

| Offre | Contenu | Prix par mois |
|---|---|---|
| **Rafraîchi** (leurre) | 3 visuels, 72 h | **9 900 F** |
| ⭐ **Neuf** (l'offre généreuse) | 6 visuels + 4 stories, logo redessiné offert, 48 h, sans engagement (⚠️ « textes des posts rédigés » RETIRÉ le 10/12 : l'utilisateur ne rédige PAS les légendes, ce n'était pas dans son offre) | **14 900 F** |
| **Flambant neuf** (ancre) | 12 visuels + 8 stories, 24 h, publication et réponses aux commentaires | **39 900 F** |

- **Repère à l'unité : 6 900 F le visuel.**
- Prix non arrondis, en « 900 », pour donner l'impression d'une remise.
- Mécanismes de conversion : 1er mois sans engagement, satisfait ou refait, places limitées, visuel à l'unité déduit si le client passe à « Neuf » sous 7 jours. Ces deux derniers points se disent à l'oral, pas sur l'affiche.
- **Offre de Noël et fin d'année** (proposée : « Neuf » à 11 900 F le premier mois, avec un visuel de Noël offert) : **REPORTÉE**, ce sera pour plus tard.

**Repères de prix du marché (recherche du 2026-12-07) :**
- affiche à 3 500–5 500 F dans les groupes Facebook ;
- « flyers illimités pendant 1 mois » à 25 000 F ;
- community manager freelance à 50 000–120 000 F par mois ;
- agences à 250 000–700 000 F par mois, avec 12 mois d'engagement.

### 5.2 La série d'affiches de l'offre NEUF (EN COURS)

- Format **4:5** (1080×1350), qui sert aussi pour WhatsApp. Budget : **2 000 crédits maximum** par affiche.
- **Contenu à placer en fragments, sans remplir et sans démarche à faire :**
  - le titre *« Ta marque, version 9/10. »* ;
  - les fragments : `6 VISUELS + 4 STORIES / MOIS` · `LOGO REDESSINÉ OFFERT` · `TEXTES INCLUS` · `LIVRÉ EN 48 H` · `SANS ENGAGEMENT` ;
  - le prix en un seul élément fort : **14 900 F / mois** ;
  - en micro-texte : `Aussi : Rafraîchi 9 900 F · Flambant neuf 39 900 F` ;
  - le contact : logo WhatsApp + **682 61 12 16**, sans « écris NEUF » ni étapes.
- **Les trois concepts, à faire tous, un par jour, chacun portant de nouvelles infos :**
  1. **« La déchirure »** (ref : poster jaune « DIFFERENTENT by design », avec papier déchiré et journal). Un portrait de mode d'une personne camerounaise qui regarde l'objectif, déchiré en diagonale comme la barre du logo : d'un côté un vieux flyer criard qui recouvre le visage (l'avant), de l'autre la vraie photo éditoriale (l'après). Bords de déchirure bleu Klein, « NEUF » géant. **À faire aujourd'hui (2026-12-07).**
  2. **« La coupe »** (ref : poster « фотовыставка » avec lettres découpées en tranches). Un panneau crème avec texte vertical et colonne de micro-infos. Les lettres N-E-U-F découpées en tranches passent par-dessus le visage. La moitié du visage en noir et blanc terne (avant), l'autre en couleur (après). Le prix en étiquette avec code-barres.
  3. **« Le collage »** (ref : « SMOB »). Un portrait reconstitué en tirages découpés et scotchés, des post-it bleu Klein écrits à la main pour les infos, le prix sur une étiquette.
- Il reste à **demander le genre du personnage** (homme ou femme) s'il ne l'a pas précisé.
- **Essai 1 du concept 1 (2026-12-07, 248 crédits) : REJETÉ.** Photo : `atelier/projets/neuf-affiche1/essai1_photo.png`. Ce que l'utilisateur voulait vraiment :
  1. D'un côté de la déchirure, **une affiche faible et froissée** ; de l'autre, **LA MÊME affiche retravaillée** (pro). C'est une affiche contre une affiche, pas un visage couvert de formes abstraites.
  2. **De vrais effets de profondeur** : couches de papier, rabat déchiré qui se soulève avec une ombre portée, sujet qui déborde du cadre et passe devant le titre, titre derrière la tête.
  3. **Un mannequin qui exprime quelque chose**, comme la ref 1 : pose dynamique, mains en action (lunettes baissées), stylisme fort (accessoires, tenue en papier ou journal), attitude, expression. Mon essai était un portrait figé, façon photo d'identité, épaules nues : rien à voir.
  - Ce qui a marché techniquement : « NEUF » en Unbounded 800 de 318 px derrière l'afro, avec un masque par distance à la couleur du fond crème (l'outil de détourage ISNet ratait l'afro), plus la déchirure bleue ajoutée au masque.

- **Essai 2 (248 crédits) : retenu pour une v1** → `livrables/NEUF_affiche1_dechirure_v1.png`, sources dans `atelier/projets/neuf-affiche1/` (`affiche.html`, `bg2.png`, `fg2.png`).
  - Le côté cheap est réussi (PROMO, -50 %, Nouvelle Collection) ; le mannequin a de l'attitude (lunettes crème baissées, chignon de tresses, haut en papier).
  - Défauts de l'IA : la déchirure ne traverse pas le mannequin (la version cheap ne la montre pas), elle penche en « \ » au lieu de « / », la main ne sort pas de l'affiche, le rabat est discret.
  - Règle de l'utilisateur : **aucune lettre de NEUF recouverte à plus de 30 %**. Mesuré au pixel avec `cov.js` (rendu lettre par lettre) : E 18 %, U 17,5 %. Réglage : Unbounded 800 à 262 px, left 100, top 14.
  - **Attention** : une génération en 2K produit une NOUVELLE image, ce n'est pas un agrandissement.

### 5.3 Motion design : recherche de marché (08/12) et offres PROPOSÉES (à valider)

**Repères du marché (1 € = 655,957 F) :**
- **Cameroun / Afrique**
  - ESADISS (Garoua) : short/reel monté 15 000 F livré en 2 à 4 jours, avec titres animés légers ; short en plus à 10 000 F ; sous-titres dès 8 000 F ; logo animé (intro) dès 40 000 F.
  - NUMERIX (Douala) : motion « tarifs accessibles », sans prix affiché.
  - Abidjan : studios vidéo dès 500 000 F.
  - Design de flyer statique à Abidjan : 10 000 à 15 000 F.
  - Paynelia (France) : flyer animé de 8 s auto-généré à 2,99 € (≈ 2 000 F). C'est le plancher « template » contre lequel on se bat.
- **Freelances internationaux**
  - Fiverr :
    - 5 à 10 s : 25 à 75 $ (≈ 15 000 à 45 000 F), livré en 2 à 3 jours ;
    - 15 à 30 s : 80 à 200 $, livré en 4 à 5 jours ;
    - 30 à 60 s : 250 à 650 $, livré en 7 à 10 jours ;
    - express 24 h : +30 à 50 $.
  - ComeUp :
    - 15 s : 60 € (≈ 39 000 F), livré en 2 jours ;
    - 30 s avec musique : 150 € (≈ 98 000 F), livré en 4 jours ;
    - 60 s avec voix off : 300 €, livré en 5 jours.
- **Agences (France)**
  - Nutz :
    - 15 s : 495 € (≈ 325 000 F), livré en 48 h ;
    - 30 s : 980 €, livré en 5 jours ;
    - 60 s : 1 880 €, livré en 15 jours.
  - Lafabrica : affiche d'événement animée 500 € (1 semaine), logo animé 200 à 300 €.
  - MotionLab : 15 à 30 s dès 1 500 €.
- **Règles du marché**
  - Le prix suit la durée : 60 s coûte environ 1,5 à 1,8 fois le prix de 30 s.
  - L'express (24 h) coûte +20 à 50 %.
  - Formats supplémentaires (story, carré, 16:9) : +10 à 30 %.
  - Voix off et droits musicaux : c'est le poste le plus cher.
  - En organique, la durée idéale est de 6 à 15 s.

**Correction de l'utilisateur (08/12) :** « j'ai dit motion design, pas animation de flyers ».
- Le motion design, c'est une **vidéo animée créée de zéro** : storyboard, scènes, typographie cinétique, formes, icônes, produit, logo animé, sound design.
- **L'animation de flyer est réservée à l'offre leurre**, la plus bas de gamme.

**Offres v3 (08/12) :**
- **Validé par l'utilisateur** : la vedette à 19 900 F avec 1 jour de livraison en plus (6 jours), le leurre à 14 900 F, l'express à +30 %.
- **Proposé par moi** : les noms, l'ancre, et les durées adaptées.

| Offre | Contenu | Livraison | Prix | Prix par seconde |
|---|---|---|---|---|
| **Frisson** (leurre) | ton flyer animé de 10 s, 1 format, 1 retouche | 72 h | 14 900 F | 1 490 F |
| ⭐ **Séquence** (vedette) | motion design de 20 s créé de zéro : storyboard, scènes sur mesure, texte animé, musique et bruitages, logo animé, 2 formats, 2 retouches | 6 jours | 19 900 F | 995 F |
| **Grand écran** (ancre) | 45 s : script écrit, voix off, sous-titres, 3 formats, 3 retouches | 8 jours | 49 900 F | 1 109 F |

- Express : délai divisé par deux, +30 %. Validé.
- Noms de rechange : Étincelle / Déclic / Plein cadre.
- Ensuite viendront l'affiche marketing motion (SANS prix), puis l'affiche de présentation des offres motion.

### 5.4 Affiche marketing visuels + motion (EN COURS, 08/12)

- **Concept « Arrêt sur image »** (validé).
  - La photo : une mannequin qui tourne sur elle-même, flash plus pose lente. Le visage est net, le reste laisse des traînées. Fond bleu Klein, mannequin à droite.
  - Le typologo : NE fixe, UF avec 3 échos fantômes.
- **Retour de l'utilisateur** : « c'est une affiche marketing, pas une liste de services ». Un seul message fort.
- **Contenu retenu** :
  - accroche *« Ils font défiler. / Toi, tu les arrêtes. »* ;
  - signature *« Un visuel qui arrête le regard. Un motion qui le retient. »* ;
  - barre de lecture en pause ‖ avec `00:00:03`, **sans phrase d'explication** (refusée comme cliché : le prospect comprend tout seul) ;
  - micro-fragments : `Arrêt sur image — 1/25 s`, `Tu as 3 secondes.`, `Visuels & motion design` ;
  - CTA : **« Écris au 682 61 12 16 »**, son choix pour cette affiche ;
  - aucun prix.
- **Photo essai 1** (`atelier/projets/neuf-marketing/essai1_chatgpt.png`, générée par l'utilisateur) : « pas trop convaincu ». Mon roast : 6/10.
  - Points forts : le visage est net, les tresses font un bel arc.
  - Points faibles :
    - ça fait pub de shampoing ou d'école de danse, avec un sourire sage et sans attitude ;
    - le flou ne dit pas « arrêt sur image » ;
    - le sujet remplit tout le cadre, il n'y a pas de place pour l'accroche ;
    - la tenue crème se confond avec le texte crème.
- **Photo essai 2 (ElevenLabs, 248 crédits)** : `strobo_1k.png`, stroboscopique en 4 expositions, réussie.
- **v1 →** `livrables/NEUF_marketing_motion_v1.png` (source `atelier/projets/neuf-marketing/affiche_m1.html`) : typologo avec échos UF, accroche à gauche, signature, CTA « Écris au », barre de lecture avec images clés ◆ sous les têtes fantômes.
- **Roast indépendant de la v1 : 7,5/10.** Corrections appliquées en v2 (`livrables/NEUF_marketing_motion_v2.png`, source `affiche_m2.html`) :
  - curseur à 15 % (3 s sur 20), avec les images clés ◆ avant lui et « Tu as 3 secondes. » collé dessus ;
  - signature supprimée (elle répétait « arrête ») ;
  - micro-texte vertical « 1/25 s » supprimé (du jargon) ;
  - échos du logo en contour APRÈS le F, plus de bouillie sur E et U ;
  - icône WhatsApp ajoutée.
  - Non appliqué : le CTA « Envoie MOTION », car l'utilisateur avait choisi « Écris au ». Les prix non plus, car c'est une affiche marketing.
  - Leçon : **pour vendre du motion, la timeline doit être juste** (temps affiché = position du curseur).
  - v3 (`livrables/NEUF_marketing_motion_v3.png`, source `affiche_m3.html`) :
    - logo revenu à la géométrie validée de v18 (290 px) : la barre et le U sont corrigés ;
    - échos du F limités à la zone après le F ;
    - « Tu as 3 secondes. » retiré (l'utilisateur ne l'aime pas) ; le minutage repasse à gauche.
  - v4 (`livrables/NEUF_marketing_motion_v4.png`) : barre du logo refaite **fidèle au logo officiel** (l'utilisateur a renvoyé `NEUF_logo_fond_creme`). Elle dépasse au-dessus des lettres (jusqu'au bord) et descend loin sous la ligne de base, avec un **bout arrondi en bas** et un bout droit en haut. Elle suit exactement la ligne de coupe NE/UF (pente 0,307). Épaisseur d'environ 11 % de la hauteur des capitales.
  - **Correction de l'utilisateur (« garde la cohérence du logo »)** : en v4, le U couvrait la barre et la barre n'était pas à l'échelle. **Règle : le typologo sur affiche = la géométrie EXACTE du logo officiel**, mise à l'échelle avec `atelier/outils/typologo_neuf.py` :
    - SVG officiel : Unbounded 800, 190, sans approche négative ;
    - coupe (478,0)→(412,300) ;
    - barre (490,−10)→(400,310), épaisseur 16, bouts ronds, **PAR-DESSUS les lettres** ;
    - sur fond bleu : NE #8f97f0, UF crème, barre encre.
  - Versions mises à jour : affiche marketing **v5** (`livrables/NEUF_marketing_motion_v5.png`) et affiche 1 **v19** (`livrables/NEUF_affiche1_v19.png`, = v18 validée + logo officiel ; la barre passe derrière le chignon).
  - v6 marketing / v20 affiche 1 :
    - **barre raccourcie** à vb y 40→262 (même droite), demandé par l'utilisateur, appliqué aux deux ;
    - échos du F **pleins** (2 copies, décalages 75 et 150 vb, opacités 0,5 et 0,25), avec 44 px de marge à droite ; le logo est réduit pour tenir. L'écho en contour coupé au bord faisait « bug d'affichage » ;
    - **bleu ravivé** (`photo_vif.png` : sur le fond bleu, R ×0,75, G ×0,62, B ×1,27). « Le bleu de l'affiche 1 avait plus de vie, celui-ci est mou. » Viser un fond d'environ (10,40,240).
  - L'utilisateur : « avec cet écho le F n'est plus lisible ». Écho séparé testé : ça se lit « NEUFF ».
    - **v7** (`livrables/NEUF_marketing_motion_v7.png`) : **plus d'écho dans le logo**. Le typologo officiel est propre, avec la barre courte. Le mouvement est porté par les fantômes de la photo et par la barre de lecture.
    - ❌ L'utilisateur : « je t'ai pas dit de retirer l'écho, il fallait le corriger ». **Leçon : quand il dit qu'un élément ne marche pas, on le CORRIGE, on ne le supprime pas sans demander.**
    - **v8** (`livrables/NEUF_marketing_motion_v8.png`) : écho = traînée de vitesse du F en **lavande #8f97f0**, en 3 copies pleines derrière le F (décalages 28, 56 et 84 vb, opacités 0,6, 0,35 et 0,18). Le F crème reste net devant, et il y a 44 px de marge à droite.
    - Rejetés :
      - écho crème à gros décalages (le F devient illisible) ;
      - écho séparé (se lit « NEUFF ») ;
      - écho en contour (on voit les contours internes de la police).
  - Leçon : **ne jamais redimensionner le typologo sans recalculer la barre et les clip-path** (ils sont en px absolus).
  - Piste suivante : une **vraie version vidéo** animée en code (HTML + Playwright + ffmpeg, 0 crédit).
- **Direction pour un 9/10** : une pose stroboscopique, avec plusieurs expositions nettes et translucides du même mouvement (comme les images clés d'une animation, en écho au UF du logo), un flash dur, de l'attitude, une tenue noire et un sujet plus petit, placé à droite.

### 5.5 Affiche des offres motion (EN COURS, 08/12)
- **Affiche marketing v8 notée 9/10 par l'utilisateur** (= validée).
- **Offres motion v1** → `livrables/NEUF_offres_motion_v1.png` (source `atelier/projets/neuf-marketing/offres_motion_v1.html`). Même structure que l'affiche 1 v18 : promesse, grille, carte papier `card6` et bande WhatsApp.
  - Photo : strobo au bleu ravivé, logo v8 avec l'écho.
  - Promesse : « Ton affiche reste figée ? / **Je la fais bouger.** / Ou je crée ta vidéo de zéro. »
  - Grille « L'OFFRE SÉQUENCE » : 20 s créées de zéro | 2 formats story + post | 6 j livraison | Logo animé.
  - Étiquette crème « EXPRESS / délai ÷ 2 · +30 % » posée sur le haut de la tête.
  - Carte :
    - Frisson 14 900 F/vidéo (ton flyer animé, 10 s, livré en 72 h) ;
    - **Séquence 19 900 F/vidéo** dans le bandeau bleu (20 s créées de zéro, livré en 6 j, soit 995 F la seconde, + logo animé) ;
    - Grand écran 49 900 F/vidéo (45 s, script + voix off, livré en 8 j, sous-titres, 3 formats).
  - CTA : « ENVOIE TON IDÉE » + 682 61 12 16.
- L'utilisateur a refusé la v1 (« Non, une nouvelle affiche ») : il voulait **une affiche entièrement nouvelle**, pas une déclinaison de l'affiche 1.
- **Concept « Le banc de montage »**, validé (« Azy »).
  - **Photo** `saut_1k.png` (ElevenLabs, 248 crédits) : un homme en plein saut, tout en noir, fond crème, flash et traînée de mouvement.
  - **Affiche v1** → `livrables/NEUF_offres_motion_timeline_v1.png` (source `offres_motion_timeline_v1.html`).
    - Fond crème, typologo officiel en version crème (NE #c4b9a6 un peu plus foncé pour le fond beige, UF encre, barre Klein courte à vb 40→236). La barre passe derrière le bras, et le poing passe devant le logo (E couvert à 20 %).
    - Promesse : « Ton idée, / **en mouvement.** / 10, 20 ou 45 secondes. Prix par vidéo. »
    - **Les offres sont des clips sur une timeline** (règle 0–45 s, 22 px par seconde) :
      - Frisson : clip hachuré de 10 s ;
      - **Séquence** : clip bleu Klein de 20 s, avec « soit 995 F la seconde » + logo animé ;
      - Grand écran : clip noir sur toute la largeur.
    - Curseur de lecture Klein à 8 s. Pied d'affiche : WhatsApp « ENVOIE TON IDÉE » à gauche, EXPRESS « délai ÷ 2 · +30 % » à droite.
    - Retiré : « ★ LE + CHOISI », une info inventée.
  - **Roast indépendant : 8/10.** v2 → `livrables/NEUF_offres_motion_timeline_v2.png`.
    - NE foncé en #978a76 (« NEUF devenait UF »).
    - Sauteur réduit à 94 % et descendu (`saut2.png`, bords complétés par flou). Le détourage du poing est refait avec fill_holes (la barre transparaissait dans la paume), et la barre est raccourcie à vb 212 pour finir derrière le poignet.
    - Tête de lecture à 20 s, à la fin du clip Séquence, sans rayer le texte.
    - Séquence : « créé de zéro · logo animé · livré en 6 j » puis « soit 995 F la seconde » seul.
    - Promesse réduite à « Ton idée, / en mouvement. » (62 px).
    - EXPRESS : « livré 2× plus vite / +30 % sur le prix » (« on n'est pas en maths »).
  - v3 → `livrables/NEUF_offres_motion_timeline_v3.png`, après les retours de l'utilisateur :
    - **« le E est rongé en bas »** : le poing devant le logo cachait le morceau noir du E (la partie après la coupe). Le poing passe maintenant DERRIÈRE le logo, qui est complet, avec la barre officielle courte (40→262) par-dessus. On dirait qu'il attrape la barre.
      - Règle : **aucun sujet devant le typologo s'il cache la coupe NE/UF ou un morceau de lettre.**
    - Chaque offre affiche sa **durée en premier** :
      - Frisson : « 10 s · ton flyer animé / livré en 72 h » ;
      - Séquence : « 20 s créées de zéro · logo animé / livré en 6 j · soit 995 F la seconde » ;
      - Grand écran : « 45 s · script + voix off · sous-titres · 3 formats · livré en 8 j ».
    - **Grand écran** : les détails sont DANS le clip noir, agrandi sur 2 lignes. En dessous, on ne voyait pas ce qu'il incluait.
    - Les prix de Frisson et de Séquence sont alignés dans une même colonne, à droite de la tête de lecture.
  - ❌ v3 jugée « désordonnée, confusion totale » : la timeline éclatée (clips, infos décalées, tête de lecture) mélangeait les offres.
  - **v4** → `livrables/NEUF_offres_motion_timeline_v4.png` : un **tableau propre, une ligne par offre, la même structure partout**.
    - Ligne 1 : nom (colonne de 230 px) | barre de durée à l'échelle (400 px = 45 s) avec « 10 s / 20 s / 45 s » | prix aligné à droite.
    - Ligne 2 : ce qui est inclus (Jost 27), et pour Séquence seulement, « soit 995 F la seconde » à droite.
    - Séquence dans un bandeau Klein. Filets fins entre les lignes. Plus de règle graduée ni de tête de lecture.
  - Retour sur la v4 : « le côté magique a disparu ». **v5** → `livrables/NEUF_offres_motion_timeline_v5.png`. Le tableau reste ordonné, mais on lui rend l'interface de montage :
    - règle graduée 0–45 s **au-dessus de la seule colonne des barres**, avec un marqueur de lecture Klein ▼ à 20 s (sans ligne qui traverse le texte) ;
    - les barres deviennent des **clips** de 26 px : Frisson hachuré, Séquence crème sur le bleu, Grand écran noir ;
    - des **losanges d'images clés** ◆ au début et à la fin de chaque clip, et des durées en **timecode** (00:10, 00:20, 00:45).
  - **v6** → `livrables/NEUF_offres_motion_timeline_v6.png`, après les derniers retours :
    - le **poing repasse DEVANT** (`saut4_bras.png`) : sauteur réduit à 89 %, ce qui place le poing juste sous la jonction E/U sans cacher la forme du E (son morceau noir reste visible). La barre passe derrière le poing ;
    - les chiffres de la règle passent à 28 px (contre 20) et sont remontés à y 866 : le triangle ne s'assoit plus sur le « 20 ».
  - v7 : « EXPRESS » centré verticalement face à ses deux lignes, qui sont alignées à gauche.
  - Leçon : **ordre et magie ne s'opposent pas.** Garder la structure en tableau et ajouter le vocabulaire du métier (règle, clips, images clés, timecode) sans rien croiser.
  - Règle : **un tableau de prix = une ligne par offre, la même structure partout, lecture de gauche à droite, aucun élément qui en traverse un autre.**

### 5.6 Motion marketing de 15 s (EN PRÉPARATION, 08/12)
- Demande : un motion design marketing de **15 s maximum** qui parle de **tous les services**, sans prix.
- Storyboard v1 : `atelier/projets/neuf-motion/storyboard.md`. Fabrication en code (Playwright image par image + ffmpeg, 0 crédit), en 9:16.
- Roast indépendant du storyboard : 7,5/10 (« veut tout dire en 15 s »). Montage resserré appliqué.
- **Vidéo v1** → `livrables/NEUF_motion_15s_v1.mp4` (9:16, 15 s, sans son, 0 crédit). Source : `atelier/projets/neuf-motion/motion_15s_v1.html`.
- Le son reste à choisir : musique ElevenLabs (estimer d'abord) ou son tendance ajouté dans CapCut.

## 6. Tâches ouvertes (à jour)
- [x] Affiche NEUF concept 1 : **v18 VALIDÉE par l'utilisateur (08/12)** → `livrables/NEUF_affiche1_v18.png`, source `atelier/projets/neuf-affiche1/essai3/affiche_v18.html`.
- [ ] Motion design : valider les offres (5.3), puis faire l'affiche marketing motion (sans prix), puis l'affiche des offres motion.
- [ ] Affiches NEUF concepts 2 et 3 (les jours suivants).
- [ ] Offre de Noël NEUF (plus tard).
- [ ] ZERO2APP : tutoiement de 2 lignes (attend sa réponse).
- [ ] Arrdee : remonter la ligne WhatsApp si le client accepte.
- [ ] Proposé, pas encore demandé : un kit de test (avant/après publics avec sceau et numéros floutés, messages types, tableau de suivi des prospects).

### NEUF affiche 1 : essai 3 (photo ChatGPT, 07/12)
- L'utilisateur a généré la photo dans ChatGPT avec le prompt « blazer crème + bustier satin » (fichier `atelier/projets/neuf-affiche1/essai3_photo_chatgpt.png`). Il reste « sur sa faim » face à la réf 1.
- Mon roast : 6,5/10. Photo propre et détourable, mais c'est un portrait catalogue : vue de face, de trop loin, lumière douce et lisse « IA », une seule main, une tenue d'influenceuse sans lien avec le concept, et un décolleté qui attire l'œil avant le regard.
- Leçon : l'énergie de la réf vient de la **plongée** (appareil au-dessus, menton baissé, regard levé), du **flash direct et dur**, du **cadrage serré**, des **deux mains** qui encadrent le visage, d'une **matière liée au concept** (le bustier en papier journal) et d'une peau brillante très contrastée. La robe en papier venait de la réf : je l'avais mal formulée (papier crème uni au lieu de papier journal imprimé).

### NEUF affiche 1 : v2 livrée (07/12) → `livrables/NEUF_affiche1_dechirure_v2.png`
- Photo retenue : la 2e de ChatGPT, prompt v2 (vue de dessus, flash dur, deux mains, bustier en papier journal). La 1re était refusée : chignon collé en haut, décolleté trop présent, rendu lisse.
- Tout est monté en code (`atelier/projets/neuf-affiche1/essai3/`) :
  - `cheap.html` : la même photo en version « affiche faible » (fond dégradé jaune-rouge à rayons, halo blanc, sursaturation, PROMO 3D, badge -50 %, ruban « Nouvelle Collection » en script doré, étoiles). Rendue, puis réduite de moitié, recompressée en JPEG qualité 22 (effet « flyer transféré sur WhatsApp »), puis froissée avec `crease.png`.
  - `affiche.html` : déchirure le long de y = 1380 − x, qui traverse le visage entre les yeux. Bord en marche aléatoire (basse et haute fréquence) avec une fibre blanche d'épaisseur variable et une ombre portée sur la version pro. Deux rabats courbés (dégradé calculé en px le long de la normale), des lambeaux de vieille affiche restés collés, un tampon AVANT et une étiquette APRÈS.
  - NEUF en Unbounded 800, 290 px, left 6 et top 60, derrière le chignon : E recouvert à 23 %, U à 21 %, N et F à 0 %.
  - Offres en colonne à gauche (14 900 F/mois et 4 puces). WhatsApp et « Aussi » sur une bande de papier crème déchirée en bas à gauche, avec un morceau de scotch.
- Leçons :
  - Un dégradé CSS sur un calque plein écran découpé paraît uni : il faut placer les arrêts en px sur la zone du rabat.
  - `transform: scaleX(-1)` sur un calque découpé fait apparaître la forme en miroir de l'autre côté de l'image.
  - Une main « pro » posée sur le côté faible crée une couture visible au poignet : abandonné.

### NEUF affiche 1 : v3 après auto-roast (07/12) → `livrables/NEUF_affiche1_dechirure_v3.png`
- L'utilisateur m'a demandé de me roaster moi-même (« je veux pas trop parler ») : il attend de l'autonomie, roast + correction directe.
- Roast v2 : 7/10. Le message pouvait se lire comme une promo de boutique (PROMO -50 % trop dominant), le service n'était pas dit clairement, l'appel à l'action était mou et « /mois » chevauchait les tresses.
- Corrections :
  - version faible délavée (saturation 0,82 et voile papier à 16 %) et PROMO réduit de 132 à 112 px ;
  - tampon AVANT agrandi à 46 px ;
  - sous le prix : « par mois · je refais tes visuels » ;
  - appel à l'action : « ENVOIE-MOI TON AFFICHE ACTUELLE ».
- Note estimée : 8,5/10. Limite connue : le côté faible occupe environ 37 % de l'image (toute ligne qui traverse le visage coupe l'image à peu près en deux).

### NEUF affiche 1 : « Lambeaux » v4 (07/12) → `livrables/NEUF_affiche1_lambeaux_v4.png`
- L'utilisateur a noté la v3 « Déchirure » **5/10** et j'étais d'accord après coup :
  - 40 % de l'affiche était laide, la coupe en deux triangles était statique, le papier fait en code sonnait faux, et le bloc d'offres faisait liste de site web ;
  - **je me surnotais** : il faut roaster comme un client qui scrolle, pas comme le fabricant.
- Direction choisie : **la belle affiche fait environ 80 % de l'image**. L'ancienne affiche criarde ne reste qu'en **lambeaux de vrai papier** : une bande à droite, un triangle sur l'œil droit, un coin qui se décolle, un morceau froissé en bas et des petits bouts.
- **Méthode « planche de papiers »** (`planche_papiers.png`, générée par l'utilisateur dans ChatGPT avec le prompt de `prompts.md`) :
  - morceaux déchirés en **magenta uni sur fond vert chroma** ;
  - `pieces.py` découpe chaque morceau (scipy label), le met à l'échelle, le tourne et le place ;
  - le magenta est remplacé par l'ancienne affiche **alignée sur la même position**, donc le lambeau sur l'œil montre le même œil en version criarde ;
  - les plis viennent de la luminance du magenta, les fibres blanches sont désaturées (sinon il reste un liseré rose), et l'ombre portée est floutée et décalée ;
  - une bande du même papier, remplie en crème, porte le numéro WhatsApp.
- Liste d'offres numérotée 01 à 04 (style magazine) au lieu de tirets. Tampon AVANT vertical sur la bande de droite.
- L'utilisateur a épuisé son quota ChatGPT du jour.

### NEUF affiche 1 : v5 (07/12) → `livrables/NEUF_affiche1_v5.png`
- Retour de l'utilisateur sur la v4 :
  - les micro-textes du haut (« APRÈS », « Affiche N°01 », « Design de marque… ») sont inutiles : **pas de décoration textuelle sans fonction** ;
  - le côté NEUF est générique, on ne comprend pas ce qui est vendu, il n'y a pas de direction artistique ;
  - les offres sont illisibles.
- Leçons :
  - **Lisibilité mobile : l'affiche est vue à environ 1/3 de sa taille. Minimum 27 à 30 px pour le texte secondaire, 50 px et plus pour les infos clés.** 21 px, c'est illisible.
  - **Le titre doit dire le service.** « Tes visuels ratés, / REMIS À NEUF » : le nom de la marque devient la fin de la phrase.
  - La direction artistique vient d'objets physiques : l'offre sur une carte de papier crème déchirée (morceau de la planche) et le contact sur une bande noire déchirée, comme les bandes noires de la référence DIFFERENTENT.
- Mise en page :
  - accroche en Fraunces italique 48 px, puis « REMIS À NEUF » en Anton 185 px (left 60, top 95) derrière le chignon : S à 23 %, À à 24 % ;
  - à gauche, la pile « CHAQUE MOIS / 6 VISUELS / + 4 STORIES / LOGO REDESSINÉ / LIVRÉ EN 48 H » en Anton 50 px ;
  - sur la carte : 14 900 F en Anton 108 px, puis l'échelle des prix (Rafraîchi 9 900 F, Flambant neuf 39 900 F) ;
  - sur la bande noire : « ENVOIE-MOI TON AFFICHE » et 682 61 12 16 en Anton 56 px ;
  - lambeaux de l'ancienne affiche à droite et sur l'œil.
- `pieces.py` prend maintenant une config JSON `[id_morceau, échelle, angle, cx, cy, "cheap"|"cream"|"black"]` et un nom de sortie. Un même morceau de la planche peut servir plusieurs fois.
- `atelier/outils/couverture_lettres.js` mesure le recouvrement par lettre : mettre une classe `.cov` sur le titre et `.c` sur chaque lettre.

### NEUF affiche 1 : v6 (07/12) → `livrables/NEUF_affiche1_v6.png`
- L'utilisateur a noté la v5 **6,5/10** :
  - la pile d'infos n'est ni ordonnée ni attirante ;
  - **on voit plus le prix que ce qu'on gagne**, alors que la valeur est énorme (je refais OU je crée des visuels) ;
  - **le typologo est absent** ;
  - il manque de la profondeur et l'effet wouah ;
  - l'espace est mal utilisé.
- Réponses dans la v6 :
  - **le typologo NEUF devient le titre géant** derrière le chignon : NE en bleu pâle #8f97f0 comme un avant, UF en crème. La barre « / » noire de 26 px passe **devant** le chignon pendant que les lettres passent derrière : profondeur et logo d'un coup ;
  - accroche en haut : « Je refais tes visuels ratés. Ou je t'en crée. » ;
  - **grille de valeur 2×2 avec filets** (« CHAQUE MOIS, TU REÇOIS » : 6 visuels, 4 stories, 1 logo redessiné, 48 h livré), chiffres en Anton 112 px, donc plus gros que le prix ;
  - carte : « TOUT ÇA, SANS ENGAGEMENT » / « 6 visuels à l'unité : ~~41 400 F~~ » (6 × 6 900 F, le repère à l'unité) / 14 900 F/mois en 94 px / l'échelle des prix.
- Règle : **la valeur doit être visuellement plus grosse que le prix.**
- À faire confirmer : que le prix à l'unité de 6 900 F est bien réel, sinon retirer le prix barré.

### NEUF affiche 1 : v7 (07/12) → `livrables/NEUF_affiche1_v7.png`
- Retour de l'utilisateur sur la v6 :
  - « **Ça crie, ça fait pas marque haut de gamme** » ;
  - il n'aime pas l'accroche du haut (« Je refais tes visuels ratés… ») ;
  - la barre du typologo traversait les cheveux au lieu de passer **derrière**.
- Leçons haut de gamme :
  - **pas d'Anton ni de condensé ultra-gras**, rester sur les polices de la marque en graisses mesurées : Unbounded 500/700, Fraunces italique 400, Jost 400/500 ;
  - pas de rouge vif ni de prix barré rouge ;
  - des filets de 1 px, du vide, et des éléments « avant » délavés (FADE 0.3, SAT 0.6 dans `pieces.py`).
- Changements :
  - accroche supprimée ;
  - barre noire placée sous `model.png` ;
  - grille en Unbounded 500, 68 px ;
  - carte : « L'OFFRE NEUF · SANS ENGAGEMENT » / 14 900 F en Unbounded 700, 72 px / « soit 1 490 F la création. » (14 900 F ÷ 10 créations, un calcul vrai qui remplace le prix barré) / l'échelle des prix sur deux lignes ;
  - un lambeau retiré et tampon AVANT discret.

### NEUF affiche 1 : v8 (07/12) → `livrables/NEUF_affiche1_v8.png`
- L'utilisateur m'a transmis un roast indépendant (6/10). Ce qu'il fallait corriger :
  - le métier n'était pas dit ;
  - l'avant/après ressemblait à un bug d'impression ;
  - le lambeau déchirait le regard ;
  - « 1 logo par mois » et « 48 h par mois » n'avaient pas de sens ;
  - deux textes débordaient ;
  - les deux offres secondaires n'étaient pas expliquées.
- L'utilisateur garde le typologo : le relecteur ne connaissait pas la marque.
- **Correction de positionnement de l'utilisateur, voir la section 5.**
- Changements :
  - NEUF remonté (top 10) : E à 13 %, U à 4 % ;
  - NE en bleu très pâle #c9cdf6 pour qu'on lise un seul mot ;
  - barre courte, qui s'arrête au chignon et passe derrière ;
  - promesse : « Ton affiche fait générique ? / **Je la rends pro.** / Ou je t'en crée une. » ;
  - grille : 6 visuels par mois, 4 stories par mois, 48h pour livrer, 0 engagement ;
  - **avant/après clair** : l'affiche générique entière en petit flyer froissé et scotché, étiquette AVANT noire. L'affiche principale porte l'étiquette APRÈS. Plus aucun lambeau sur le visage ;
  - une seule offre : 14 900 F/mois, soit 1 490 F la création, + logo redessiné offert. Rafraîchi et Flambant neuf retirés de cette affiche ;
  - bande WhatsApp : « TON AFFICHE OU TON IDÉE » 682 61 12 16.

### NEUF affiche 1 : v9 (07/12) → `livrables/NEUF_affiche1_v9.png`
- Retours de l'utilisateur sur la v8 :
  - « 0 engagement » se lit « zéro likes » : écrire « Sans » en gros et « engagement » dessous ;
  - l'appel à l'action doit garder son verbe : « ENVOIE TON AFFICHE OU TON IDÉE » ;
  - « générique » ne colle pas à l'avant criard : **« Ton affiche fait amateur ? »** ;
  - l'étiquette APRÈS flottait seule : elle est maintenant près du visage ;
  - les italiques de la grille étaient trop petites pour un statut WhatsApp : passées à 32 px ;
  - **les autres offres doivent rester pour la comparaison (stratégie leurre et ancre).**
- **Comparaison avec une unité commune, la « création »** : Rafraîchi 3 créations à 9 900 F, NEUF 10 créations (6 visuels + 4 stories) à 14 900 F, Flambant neuf 20 créations (12 visuels + 8 stories) à 39 900 F. NEUF ressort tout seul comme la meilleure affaire (1 490 F la création, contre 3 300 F et 1 995 F).
- Carte : L'OFFRE NEUF / 14 900 F/mois / « 10 créations + ton logo offert. » / petit tableau des deux autres offres. Bande WhatsApp agrandie (morceau 2 à l'échelle 0,9), flyer AVANT placé au-dessus.

### NEUF affiche 1 : v10 (07/12) → `livrables/NEUF_affiche1_v10.png`
- Demande de l'utilisateur :
  - réduire le prix NEUF ;
  - **mettre toutes les offres à la même taille, avec leurs avantages, de la moins chère à la plus chère** ;
  - **mettre NEUF en avant en indiquant son prix à l'unité.**
- Carte : trois lignes identiques (nom et prix en Unbounded 600 28 px, avantages en Jost 27 px) :
  - Rafraîchi 9 900 F : « 3 créations · livré en 72 h » ;
  - **NEUF 14 900 F, sur un bandeau bleu Klein** : « 10 créations · logo offert · 48 h » et « soit 1 490 F la création » ;
  - Flambant neuf 39 900 F : « 20 créations · 24 h · publication ».
- Règle retenue pour les tableaux de prix : même taille pour toutes les offres, ordre croissant, l'offre phare mise en avant par la couleur et le prix à l'unité, pas par la taille.

### NEUF affiche 1 : v11 (07/12) → `livrables/NEUF_affiche1_v11.png`
- Demande de l'utilisateur : le flyer AVANT ne faisait pas assez amateur. Je l'ai poussé à fond (`essai3/amateur.html`, rendu `amateur_full.png`, puis `flyer.png`) avec les marqueurs typiques d'un flyer amateur :
  - **mannequin étiré à 122 % en largeur**, détouré à la va-vite avec un halo blanc épais, sursaturé et trop net ;
  - titre « GRANDE PROMO » en dégradé arc-en-ciel (Chango) avec contour blanc et ombre noire, qui passe à la ligne et chevauche le sous-titre ;
  - script fluo « Chic & Glamour Boutique », badge -50 % à bord pointillé, étoile « PRIX CHOC !!! », émojis 🔥😍👗💯 ;
  - « PROMO !!! » sur le visage ;
  - bande bleue « Livraison dispo 🚚 Venez nombreux !!! Prix imbattable ⭐⭐⭐ » ;
  - fond dégradé avec rayons et paillettes ;
  - **image pixelisée (réduite puis agrandie sans lissage), JPEG qualité 18, papier froissé.**
- Polices disponibles pour de l'« amateur » : Chango, Luckiest Guy, Bungee, Fredoka, Righteous, Great Vibes, plus Noto Color Emoji (police système).

### NEUF affiche 1 : v12 (07/12) → `livrables/NEUF_affiche1_v12.png`
- Retours de l'utilisateur :
  - **le typologo perd son caractère si « NE » est trop visible** : on revient à « NE » en #8f97f0 sur le bleu, avec un vrai contraste avant/après. L'utilisateur préfère le caractère du logo à la lisibilité parfaite demandée par le relecteur ;
  - ajouter le titre « L'OFFRE NEUF » au-dessus de la grille ;
  - remettre « /mois » sur chaque prix du tableau. Lignes en `nowrap`, Unbounded 600 26 px, « /mois » en Fraunces italique 25 px.

### NEUF affiche 1 : v13 (07/12) → `livrables/NEUF_affiche1_v13.png`
- Retours de l'utilisateur :
  - Rafraîchi et 9 900 F touchaient le bord du papier ;
  - retirer « logo offert » de la ligne NEUF et corriger l'alignement ;
  - **« livré en … » partout** ;
  - « publication incluse » au lieu de « publication ». **Il m'a reproché de ne pas avoir expliqué ce que ça implique** : il faut toujours expliquer ce qu'une offre engage concrètement.
- **Bug corrigé : `Image.rotate(angle)` de PIL tourne dans le sens inverse des aiguilles d'une montre, `rotate()` de CSS dans le sens des aiguilles.** Le texte posé sur un papier tourné de −3° dans `pieces.py` doit avoir `rotate(3deg)` en CSS, sinon il « glisse » sur le papier.
- Lignes du tableau :
  - Rafraîchi : « 3 créations · livré en 72 h » ;
  - NEUF : « 10 créations · livré en 48 h » / « soit 1 490 F la création » ;
  - Flambant neuf : « 20 créations · livré en 24 h » / « publication incluse ».

### NEUF affiche 1 : v14 (08/12) → `livrables/NEUF_affiche1_v14.png`
- Retours de l'utilisateur : l'œil doit circuler naturellement, et des éléments sortaient du cadre du papier.
- Corrections :
  - papier de la carte **droit** (angle 0, échelle 1,08) et texte droit ;
  - noms alignés à gauche, prix alignés à droite sur une même colonne ;
  - filets fins entre les offres ;
  - bandeau NEUF qui déborde de 14 px des deux côtés mais reste dans le papier ;
  - tout le texte se trouve dans la zone sûre du papier.
- Règle : **un tableau de prix sur papier déchiré doit rester droit et aligné.** L'inclinaison casse la lecture, et le texte ne doit jamais toucher les bords déchirés (prévoir 20 px de marge).

### NEUF affiche 1 : v15 (08/12) → `livrables/NEUF_affiche1_v15.png`
- Retour de l'utilisateur : « le visage respire plus ». La carte agrandie touchait le menton. Je l'ai compris comme « ne respire plus » : **à confirmer si l'utilisateur voulait au contraire faire un compliment.**
- Correction : carte descendue (papier centré en y = 1158, texte à partir de y = 990), bande WhatsApp descendue (centre en y = 1338), espacements resserrés. Le menton et le collier sont dégagés.
- Règle : **garder une marge d'air autour du visage. Aucun bloc d'infos ne s'approche à moins de 30 px du menton ou de la bouche.**
- v16 (08/12) → `livrables/NEUF_affiche1_v16.png` : la v15 était bonne (« le visage respire plus » était un compliment, ou une validation). Ajout de « + logo offert », aligné à droite dans le bandeau NEUF, sur la ligne « soit 1 490 F la création ».
- v17 (08/12) → `livrables/NEUF_affiche1_v17.png` : offres plus espacées (padding de 9/10 px par ligne), interlignes resserrés à 1,02–1,05 pour compenser, texte de la carte à partir de y = 978. Tout reste dans le papier.
- v18 (08/12) → `livrables/NEUF_affiche1_v18.png` :
  - offres encore plus espacées (padding de 12/13 px) ;
  - papier décalé vers la gauche (centre x 262, y 1142), qui peut remonter sans toucher le menton : Rafraîchi est bien dans le papier ;
  - bande WhatsApp descendue (centre y 1344, texte à y 1294, interligne 1).

### 5.6 bis — Vidéo motion 15 s v2 « La barre » (2026-12-08)
- v1 rejetée (« recyclage », « série de photos »). v2 refaite de zéro en code, un seul geste : la barre Klein du logo.
- 0–1,5 s affiche amateur criarde (PROMO !!!, soleil arc-en-ciel), « Ton affiche fait amateur ? » entière dès l'image 0 → la barre la tranche, les moitiés tombent.
- 2–4 s la barre devient la règle d'une affiche pro « Chic & Glamour » (boutique fictive de démo), construite en 1 s, tenue 1 s immobile + « Je la rends PRO. ».
- 4–6,5 s « Ou je t'en crée une. » : 3 coups de barre révèlent POST / STORY / LOGO.
- 6,5–9 s la barre devient une timeline (playhead, keyframes, timecode) : « Et maintenant, ça bouge. » lettres qui rebondissent.
- 9–11 s fil social qui défile, la barre frappe : « Toi, tu les arrêtes. »
- 11–13 s la barre rejoint sa place dans le logo NEUF, lettres qui tombent, CTA WhatsApp 682 61 12 16 ; tout posé à 13 s, 2 s immobiles.
- Technique : `render(t)` + frames.js à 120 i/s, flou de mouvement = moyenne de 2 sous-images (obturateur 180°), 30 i/s, ffmpeg. Source : `atelier/projets/neuf-motion/motion_15s_v2_build.py`. Livrable : `livrables/NEUF_motion_15s_v2.mp4` (sans son).
- En attente : retour utilisateur ; son (ElevenLabs avec devis d'abord, ou CapCut).
- **Retour v2 (2026-12-08) : rejetée.** « Encore trop simple » et « il faut regarder plusieurs fois pour comprendre ». Rappel : on vend la vidéo à plus de 900 F la seconde, donc la pub doit avoir ce niveau. Leçons :
  - pas de typo plate façon HTML ;
  - 6 scènes et 6 messages en 15 s, c'est trop ;
  - les maquettes grises font wireframe ;
  - il faut de la vraie matière et de la profondeur, un plan continu, et le montage calé sur le son.

### 5.5 ter — Affiche offres v8 (2026-12-08)
- Retour : personne ne comprend du premier coup, certains ne comprennent pas du tout. Causes : « en mouvement » est trop vague, la règle et les timecodes « 00:20 » sont du jargon de monteur, et « flyer animé » / « créé de zéro » n'ont pas de sujet.
- Corrections v8 :
  - « Ton idée, en vidéo animée. » + « Pour ton statut WhatsApp, TikTok, Facebook, Insta. »
  - libellé « DURÉE DE LA VIDÉO » devant la règle, « 10 secondes » / « 20 secondes » / « 45 s » à la place des timecodes ;
  - lignes d'inclusions explicites : « ton affiche actuelle animée », « vidéo créée de zéro », « vidéo pub avec voix off et sous-titres ».
- Leçon : tester la compréhension en 3 secondes chez un non-graphiste. Dire le produit en mots simples AVANT de faire du style.
- Rendu : les polices sont en chemin relatif `../../../tools`, donc remplacer par un chemin absolu vers le scratchpad pour rendre depuis le dépôt.
- **v9 (2026-12-08), après le roast indépendant de la v8 :**
  - règle graduée et triangle retirés ;
  - formats explicites : Frisson vertical, Séquence vertical + carré, Grand écran vertical + carré + paysage (confirmé par l'utilisateur) ;
  - « 995 F la seconde » retiré, sans badge à la place (« Le plus choisi » n'est pas vrai) ;
  - « secondes », « heures » et « jours » écrits en toutes lettres ;
  - descriptions passées à 29px ;
  - CTA « ENVOIE TON AFFICHE OU TON IDÉE » ;
  - barres de durée proportionnelles, avec 45 s = 300 px.
- **v10 (2026-12-08) :**
  - tableau remonté de 40 px et lignes aérées (padding 17/18) ;
  - sauteur réduit à 0,94 autour du poing (505,240) pour libérer les baskets : `saut5.png` et `saut5_bras.png`, fond comblé avec un flou ;
  - formats dits en usage et non en jargon : « pour ton statut », « pour statut + post », « pour statut, post et YouTube » (vertical, carré et paysage, ce n'est pas compris) ;
  - descriptions sur une seule ligne, numéro plus loin du bord bas.

## 6. Partenaire KC-STORE (2026-12-08)
- Vendeur de maillots de foot, partenaire de com : il publie et mentionne que l'affiche est réalisée par NEUF.
- Infos (données par lui) :
  - pas de logo ;
  - couleurs sobres, noir et blanc ;
  - 10 000 F le maillot, livraison offerte ; 12 000 F avec flocage, livraison offerte ;
  - 3 maillots achetés, le 4e offert au choix du client ;
  - contact 698184086 (vu sur son ancienne affiche, à confirmer comme WhatsApp).
- Ses photos : des captures d'écran de mauvaise qualité, et il n'en a pas d'autres, donc on génère.
- La Coupe du monde 2026 est passée : il ne faut plus vendre « maillots Coupe du monde ».
- Mes propositions rejetées : « banal, cliché et abstrait ».
  - Noël + photo d'Isabelle ;
  - « le numéro c'est le prix », le vestiaire, avant/après ;
  - le maillot mode dans une rue de Douala.
- Ce qui doit faire acheter : la qualité, le style, puis l'offre.
- Direction retenue : **copier la référence de l'utilisateur**. Studio gris minimal, portant chromé, 4 maillots de dos qui flottent, ombre floue, micro-textes aux 4 coins et titre au centre. Le node ElevenLabs `iT9WOkzBCkcJK3rWyKdy` est prêt (248 crédits) mais PAS lancé : l'utilisateur veut d'abord un logo.
- Logos v1 → `atelier/projets/kc-store/logos_v1.png` : 01 Le numéro (Graduate, typo varsity), 02 L'étiquette (étiquette de col tissée), 03 La griffe (Big Shoulders 900 + STORE vertical). En attente de la validation du partenaire.
- **Logo validé par le partenaire : 03 La griffe** (KC en Big Shoulders 900 + STORE vertical, avec un filet).
- **Numéro à mettre : 688 33 80 79** (remplace le 698184086).
- Déclinaisons du logo → `livrables/kc-store/` : photo de profil 1080×1080 (noir et blanc, logo à environ 55 % de la largeur, qui tient dans le cercle) et fond d'écran 1080×2340 (noir et blanc).
- **Affiche v1** → `livrables/kc-store/KC-STORE_affiche_v1.png` (source `atelier/projets/kc-store/affiche_v1.html`). Mise en page de la référence :
  - image `portant_1k.png` (gpt-image-2, 248 crédits) : 4 maillots de dos, RORO 9, TONIO 17, ISABELLE 20, CHRIS 1 ;
  - coins : MAILLOTS FLOQUÉS / LIVRAISON OFFERTE ;
  - logo griffe petit, puis « TON NOM. TON NUMÉRO. » (Archivo Black 66) et la ligne qualité ;
  - étiquette « 4e OFFERT » sur le 4e maillot ;
  - bas : 12 000 F floqué à ton nom | 688 33 80 79, la ligne 10 000 F sans flocage et 3 achetés = 4e offert, signature « VISUEL : NEUF ».
- Roast indépendant de la v1 : 8,5/10. Infos confirmées par l'utilisateur : le 4e est offert **sans flocage**, la livraison est offerte **à Douala**, les 4 maillots de l'image **sont en stock**.
- **v2** → `livrables/kc-store/KC-STORE_affiche_v2.png` :
  - image `portant_v2.png` : descendue de 60 px, sol nettoyé, ombre douce qui fait flotter les maillots (silhouette écrasée et floutée) ;
  - sous-titre « Respirants, légers, ils évacuent la sueur. » ;
  - coin « LIVRAISON OFFERTE À DOUALA » ;
  - étiquette agrandie, posée sur le bas du 4e maillot : « 4e OFFERT pour 3 achetés (sans flocage) » ;
  - ligne centrale du bas supprimée, « 10 000 F sans flocage » passé sous le prix ;
  - icône WhatsApp devant le numéro.
- Retour v2 : « les maillots manquent de réalisme, ils ne sont pas comme la référence » (plats, symétriques, rendu 3D, flocage collé).
- Nouveau prompt réaliste dans le node `ZRw7a24auyR7VXdn34E5` (248 crédits, validé par l'utilisateur). **Bloqué : limite quotidienne de génération d'images du plan gratuit ElevenLabs atteinte** (erreur 429, rien n'a été facturé). Il faut réessayer demain, ou générer sur ChatGPT.
- Leçon : le plan gratuit ElevenLabs a une limite d'images PAR JOUR, en plus des crédits.
- **v3** → `livrables/kc-store/KC-STORE_affiche_v3.png` : image réaliste générée par l'utilisateur sur ChatGPT avec mon prompt (`portant_chatgpt.png`, 1122×1402 → `portant_v3.png`). Tombé, plis et vraie ombre flottante. Mise en page de la v2 conservée, étiquette « 4e OFFERT » posée sur le bas du maillot CHRIS (left 888, top 790). Aucun crédit ElevenLabs dépensé.
- **v4** → `livrables/kc-store/KC-STORE_affiche_v4.png` :
  - étiquette « 4e OFFERT / non floqué / dès 3 achetés » ;
  - maillots agrandis de 10 % (autour de (540,594), tringle à environ 385) ;
  - ombre déplacée juste sous les maillots (y environ 1012–1098), sol nettoyé ;
  - image `portant_v4.png`.
- **v5** → `livrables/kc-store/KC-STORE_affiche_v5.png` :
  - logo KC plus visible à la demande du partenaire (Big Shoulders 150px au lieu de 88) ;
  - signature façon référence « Dnlc Production » de l'utilisateur : mini typologo NEUF centré en bas, puis la ligne « VISUEL & COLLABORATION : +237 682 61 12 16 ».
  - **Règle de signature NEUF sur les affiches partenaires : logo NEUF centré + ligne infoline en bas.**
- Retour v5 : « on ne voit pas le lien entre le logo et le numéro » (la signature NEUF était trop loin de sa ligne infoline). **v6** → `livrables/kc-store/KC-STORE_affiche_v6.png` :
  - logo NEUF collé juste au-dessus de la ligne et agrandi (110) ;
  - ligne « VISUEL & COLLABORATION NEUF : +237 682 61 12 16 ».
- Règle : la signature logo + numéro forme UN bloc serré.
- **Nouvelle demande KC-STORE (2026-12-08) :** une affiche « pour tous tes besoins » qui mélange électronique, équipements sportifs et bijoux. L'utilisateur cherche d'abord des références sur Pinterest (je lui ai donné les mots-clés). À l'affiche, ce sera « tous TES besoins », au tutoiement.
- **Affiche KC « Tout ce qu'il te faut, chez KC-STORE » :**
  - produits et prix donnés par le partenaire : lunettes (monture noire à ornements dorés, ou transparente) 7 500 F, 3 lunettes à 20 000 F ; sac de sport (tonneau à 3 bandes) 8 500 F ; Crocs (plusieurs choix) 10 000 F ; livraison offerte. L'utilisateur ajoute un iPhone 16 rose officiel et une bague simple (prix non fournis).
  - Direction validée : la fille porte tous les articles, qui sont **en couleur**, tout le reste en noir et blanc (réf. Coca-Cola citron + All White).
  - Accroche validée : « TOUT CE QU'IL TE FAUT, CHEZ KC-STORE. » + icônes ÉLECTRONIQUE · SPORT · BIJOUX.
  - Prompt ChatGPT exigeant → `atelier/projets/kc-store/prompt_tout.md`.
- Confirmé : pas de prix pour l'iPhone ; livraison offerte à Douala. Le prompt est adapté pour 4 pièces jointes : 1 Coca-Cola, 2 All White, 3 photo des lunettes, 4 photo des sacs (le rouge).
- Le partenaire a 2 modèles de Crocs : noires camouflage à badges, et rouges classiques. L'image ChatGPT `tout_chatgpt.png` a les Crocs rouges, iPhone 16 rose, bague or, lunettes noires et transparentes, sac rouge.
- **Affiche « Tout ce qu'il te faut » v1** → `livrables/kc-store/KC-STORE_tout_v1.png` (source `tout_v1.html`, fond `tout_fond.png` : photo réduite à 0,76 et calée à droite, fond prolongé en dégradé pris sur le bord de la photo) :
  - en haut : « TOUT CE QU'IL TE FAUT, / CHEZ [griffe KC STORE] » ;
  - colonne gauche, micro-textes : ÉLECTRONIQUE (téléphones) · SPORT (sacs, Crocs) · BIJOUX (bagues) ;
  - étiquettes papier blanches à point rouge près de chaque produit : lunettes 7 500 F (3 pour 20 000 F), sac 8 500 F, Crocs 10 000 F (plusieurs modèles) ; pas de prix pour l'iPhone ;
  - bas : WhatsApp 688 33 80 79 | livraison offerte à Douala, et la signature NEUF en bloc.
- Retours v1 : « étiquettes trop simples, déjà vues dans la précédente affiche » ; la liste des catégories avec des exemples **limitait le catalogue**, alors que le message est « quoi que tu cherches, tu le trouves chez KC ».
- **v2** → `livrables/kc-store/KC-STORE_tout_v2.png` :
  - prix en **annotations de magazine** : point rouge cerclé sur le produit, filet fin, libellé en capitales espacées et prix en Archivo 44, en blanc sur le pantalon noir ;
  - catégories sans exemples, ÉLECTRONIQUE / SPORT / BIJOUX, puis en rouge « ET TOUT LE RESTE. ».
- Règle : ne jamais réutiliser d'une affiche à l'autre un même procédé (étiquettes) pour un même client ; ne jamais restreindre un catalogue par des exemples.
- **v3** → `livrables/kc-store/KC-STORE_tout_v3.png` :
  - « LUNETTES CHROME HEARTZ » (nom donné par le partenaire) sur deux lignes, aligné à droite ;
  - cheveux du haut de la tête plus effacés : le fondu du bord de la photo épargne les pixels sombres du haut (fond `tout_fond2.png`) ;
  - MODE remis dans la liste, à la demande de l'utilisateur.
- **v4** → `livrables/kc-store/KC-STORE_tout_v4.png` : logo KC agrandi (170px au lieu de 118, STORE à 23px), « CHEZ » aligné sur sa base.
- **v5** → `livrables/kc-store/KC-STORE_tout_v5.png` : le point de l'annotation Crocs est posé SUR la chaussure (il tombait sur le sol) ; « multiples choix » (les mots du partenaire). Règle : le point d'une annotation doit toujours toucher le produit.

## 7. Textes de publication (légendes) validés
- **Affiche marketing (visuels + motion), validée par l'utilisateur le 2026-12-09 :**
  « Sur le fil d'actualité, ton client a le pouce rapide. Ton affiche doit capter son attention sinon il passe simplement à la suivante. ⏱️ / Une affiche amateur, un visuel IA sans direction artistique : il passe sans même lire. / Chez NEUF, chaque affiche et chaque visuel naît d'une vraie idée, portée par une direction artistique précise. Et pour aller plus loin, nous réalisons aussi des animations et des motion designs qui donnent vie à vos visuels. 🎬 / Ils font défiler. Toi, tu les arrêtes. 😉 / 📲 Envoie ton affiche ou ton idée au 682 61 12 16 »
- Retours de l'utilisateur sur les légendes : pas trop de répétitions ; être concret et nommer clairement le motion design, sans abstraction.
- Une phrase de légende demandée pour chaque affiche d'offres (proposée le 2026-12-09, en attente).

## 8. Visuel « Ta tête quand tu as pris NEUF au bon moment » (2026-12-09, EN COURS)
- Idée de l'utilisateur : un visuel chill, sans prise de tête, qui laisse comprendre que ceux qui profitent de NEUF au bon moment, quand les prix sont encore bas, seront tranquilles. **Les prix ne sont pas encore montés** : on annonce seulement que ça risque d'arriver, donc c'est un bluff et on n'affirme aucun fait.
- Ton : subtil mais compréhensible, façon légende de mème, sans bavardage. **C'est « nous » qui parlons (tutoiement) ; le personnage ne parle pas.** Phrase validée : « Ta tête quand tu as pris NEUF au bon moment. »
- Image générée (ElevenLabs, 248 crédits, `atelier/projets/neuf-bonmoment/moto_1k.png`) : passager en costume sur une moto-taxi dans les embouteillages de Douala. **Rejetée : « ça fait IA, alors que nous on lutte contre ça ».**
- Rejetés avant : la chaise dans la rue (cliché), la scène de pluie (trop de sens caché), le personnage qui parle.
- **Leçon : NEUF se vend contre le visuel IA, donc une photo 100 % générée en scène complexe dessert la marque.** Privilégier une vraie photo, ou de la typographie et du graphisme construits en code.
- **Concept retenu :** photo au flash de téléphone, une personne allongée en étoile sur l'herbe, de nuit (référence de l'utilisateur), haut de l'image noir à 60 % pour la phrase. L'utilisateur la génère sur ChatGPT, prompt dans `atelier/projets/neuf-bonmoment/prompt_nuit.md`.
- **v1** → `livrables/NEUF_bonmoment_v1.png` (source `atelier/projets/neuf-bonmoment/affiche_v1.html`, photo ChatGPT `nuit_chatgpt.png`) : photo au flash d'un homme allongé en étoile sur l'herbe, noir à 45 % en haut. Phrase « Ta tête quand tu as pris / NEUF au bon moment. » (Fraunces italique 74 crème, puis Unbounded 800 74 avec NEUF en lavande #8f97f0), typologo NEUF en haut à gauche. Aucun prix, aucune promesse.
- **v2** → `livrables/NEUF_bonmoment_v2.png` : « Ton mood quand tu as pris NEUF au bon moment. » (à la place de « Ta tête »).
- **v3** → `livrables/NEUF_bonmoment_v3.png` : bande basse discrète (dégradé noir 230px) avec « VISUELS & MOTION DESIGN » (Jost 28, espacé) à gauche et l'icône WhatsApp + 682 61 12 16 (Unbounded 800, 36px) à droite, lisibles sur un écran de téléphone.

## 9. Nouveau motion : écran de logiciel de montage (déc. 2026)
- Direction : vidéo d'un écran de logiciel de montage où les scènes se construisent une à une jusqu'au motion design final de 10 s (affiche Coca-Cola de référence). Musique qui monte (violons), sans coupe ni effet. Son plus tard, après validation de l'image.
- Recherches faites (2 sous-agents) : interface type After Effects en 9:16, calques de l'affiche, séquence 10 s, rendu code image par image avec flou de mouvement.
- Risques : marque Coca-Cola (usage tiers), source plate 736×981 à découper en calques, éviter le rendu « IA ».
- Statut : plan présenté, en attente de validation. Storyboard visuel d'abord, rien d'autre avant. Aucun crédit ElevenLabs utilisé.
- Décisions (déc. 2026) : vidéo de 24 s max = montage en direct (~11 s) + pub Coca-Cola de 10 s pleines + signature NEUF (3 s, message : « Ce que tu viens de voir, on le fait pour toi. » à valider). Marque Coca-Cola réelle. Pas de budget pour une IA vidéo payante (ElevenLabs vidéo = plan payant) et l'utilisateur refuse les IA gratuites capricieuses : l'animation est faite en code par moi.
- Réalisé : `atelier/projets/neuf-motion-logiciel/` : `ui_build.py` (maquette d'écran type After Effects 1080×1920, storyboard 8 planches dans `livrables/`), `calques/build_layers.py` (rembg isnet-general-use téléchargé depuis GitHub ; plate nettoyée par remplissage harmonique, canette+main, citron), `anim_test.py` (rendu 3 s : respiration par déformation, ressort amorti, gouttes en sprites, flou de mouvement 5 sous-images, grain). Test 3 s livré, en attente du retour de l'utilisateur.
- Limites connues : zone floue derrière la canette un peu « aérographiée » ; pas de vrai 3D ; mouvement par déformation, donc sobre.
- Leçon (déc. 2026) : j'ai généré 2 images ElevenLabs (A plate propre, B pose 2, gpt-image-2.5-sunburst, 433 crédits chacune, ~866 au total) SANS fixer le format : sortie 16:9 (1280×720), qualité « high ». Cadrage différent de l'affiche, inutilisable en l'état. TOUJOURS fixer aspect_ratio/quality via creative_update_node (gpt-image-2 : 4:5, 1K, medium = 248 crédits) AVANT de lancer, et vérifier le cadrage de l'estimation. Les images sont dans `cles/`. Message de fin choisi par l'utilisateur : « Ton affiche peut prendre vie. »
- Images ChatGPT reçues (3:4, 1086×1448, fidèles : visage, grain, blazer) : plate propre + 3 positions de canette (`cles/chatgpt_*.png`). Le plate remplace la zone reconstruite floue : test 3 s v2 (`livrables/NEUF_test_animation_3s_v2.mp4`). Canette, main et citron restent ceux de l'affiche d'origine (logo exact). Les 3 positions servent de guide de trajectoire. Les images ElevenLabs 16:9 (A, B) ne servent plus.
- Nouvelle direction (déc. 2026) : toutes les images de la pub seront générées avec Gemini (l'utilisateur), je prépare les prompts (`pub_coca_gemini_prompts.md`) : étape 0 = corriger les flous (femme nette, M1/M2), puis 13 images clés K02-K14, femme qui sourit (échelle 0-100 %), tous les 0,5-1 s, interpolées par moi en 30 i/s. Faux logiciel v2 : icône Ae, barre de titre, onglets d'espace de travail, panneaux Projet et Propriétés (`ui2.py`, `livrables/NEUF_logiciel_realiste_v2.png`). Message de fin : « Ton affiche peut prendre vie. »
- Scénario v2 de la pub (déc. 2026, validé : caméra continue, une seule canette) : 0-2,4 s canette qui tourne seule en gros plan (code, depuis M3), le citron verse le jus sur la canette (éclaboussure ~3,5 s), la main saisit la canette, la caméra recule sur la femme qui sourit, approche des gouttes en macro, pose finale. Prompts : `pub_coca_gemini_prompts.md` (v1 archivée). Distance caméra codée par la hauteur de la canette (C0 macro, C1 80 %, C2 66 %, C3 58 %, C4 48 % = plan large).

## Vidéo immersive 24 s + animation du logo (déc. 2026)
- Structure demandée : texte-question d'accroche → logo NEUF qui se fend sur la barre → logiciel qui se dessine → montage rapide (−1,5 s max) → rendu final (−2 s max) → texte « toute la vidéo est une animation » + transition 16:9 (Adobe complet) → animation du logo → message « Ton affiche peut prendre vie. » + numéro. Tout en 24 s (très serré : l'animation du logo fait ~4,1 s, à raccourcir ou chevaucher).
- Animation du logo (`logo_anim.html`, `livrables/NEUF_logo_animation_v1.mp4`) : arrive de la gauche avec traînées, arrêt net, le F chancelle et se couche sur ses 2 barres, N et E doutent, le U est égocentrique, N/E aident à le relever. **Retour utilisateur : PAS de visage sur les lettres** → jeu d'acteur uniquement par la posture (visages désactivés).
- À corriger : N/E se chevauchent par moments avec U/F pendant la course.
- Logo animation v2 (réécriture, sans visages) : plus de théâtre corporel : arrêt net avec écrasement + secousse caméra, F qui glisse par inertie puis wobble croissant et chute avec poussière/secousse, N/E sursautent, penchent la tête en alternance avec « ? » et goutte de sueur, haussent les épaules, bondissent en arc par-dessus le U, poussent par à-coups synchronisés avec les 3 efforts du F ; U se détourne, bombe le torse, reflet qui balaie + étincelles, se met en avant quand F est debout ; caméra qui suit à droite puis revient. Fichier : livrables/NEUF_logo_animation_v2.mp4.
- Logo animation v3 : F couché en OBLIQUE (≈58°, pas à plat) ; avant la chute seul le F bouge (N, E, U immobiles) ; N/E ne réagissent qu'après l'atterrissage. Fichier : livrables/NEUF_logo_animation_v3.mp4.
- Logo animation v4 : N et E gardent EXACTEMENT leur taille (plus de réduction, scène à échelle 1.0, caméra qui suit davantage à droite) ; spacing N/E corrigé. Fichier : livrables/NEUF_logo_animation_v4.mp4.
- Logo animation v5 : U beaucoup moins incliné (≈2° max au lieu de 6–7°). Fichier : livrables/NEUF_logo_animation_v5.mp4.
- Étape 0 Gemini : M1 reçu (femme nette sans canette, 864×1152, 3:4, visage/yeux fermés/boucles OK) → `cles/m1.png`. Prochaine étape : M2 (REF + m1).
- Étape 0 Gemini : M2 reçu (scène complète nette, 864×1152) → `cles/m2.png`. Prochaine étape : M3 (REF + m2).
- Étape 0 Gemini terminée : M3 reçu → `cles/m3.png` (canette droite, étiquette de face OK, mais 66 % de hauteur, bord haut y≈25 %, bas y≈91 %, centrée x≈34 % : pas les 80 % demandés). Décision : C1 = cadrage réel de M3 ; K02 recalé ; K03–K05 à recaler (canette 63→60 %) au fur et à mesure. Prochaine étape : K02.
- K02 reçu et validé → cles/k02.png. K03 recalé (canette 63 %).
- K03 reçu et validé → cles/k03.png (Gemini ne recule pas : canette reste à 66 %, le zoom arrière sera fait en code). K04 recalé même cadrage.
- K04 reçu et validé (éclaboussure OK, ~20 gouttes, citron peu monté) → cles/k04.png. K05 recalé.
- K05 v1 REFUSÉ par l'utilisateur : main flottante entrant par le bord droit, manche du blazer immobile (incohérence anatomique). K05 v2 : bras relié, épaule qui monte, manche qui se plisse, avant-bras venant du bas. Même logique à appliquer à K06 et suivantes. (cles/k05_refuse_main_flottante.png)
- K05 v2 reçu et validé (bras continu, manchette avec bouton, couronne d'éclaboussure) → cles/k05.png. K06 recalé : insister sur un vrai recul de caméra (canette 58 %) car Gemini a ignoré le zoom en K03/K04.
- K06 reçu et validé : Gemini a sauté directement au cadrage large de M2 (canette ≈47 %, x17-43 %, rim y38 %) au lieu de 58 % ; visage fermé, main enroulée, bras continu OK → cles/k06.png. Ce cadrage devient la base de K08–K15 ; zoom K05→K06 géré en code. K07 sautée. Pas de citron à partir de K06 (il a quitté le cadre).
- K08 reçu et validé (sourire 35 %, yeux en fente) → cles/k08.png. K09 recalé sans citron.
- K09 reçu et validé (sourire 55 %, regard vers la canette ; moins de gouttes que demandé) → cles/k09.png. K10 recalé (sans citron).
- K10 reçu et validé (grand sourire ~85-90 %, dents visibles, regard objectif ; ~8 gouttes) → cles/k10.png. K11 sautée. K12 recalé (zoom sur canette 62 %, bouche en haut du cadre). K15 sans citron.
- K12 reçu et validé (zoom canette ≈62 %, sourire large cadré en haut ; gouttes qui glissent peu visibles, K13 macro les apportera) → cles/k12.png. K13 recalé.
- K13 macro reçu et validé (superbe, 3 gouttes qui glissent, lettrage fidèle) → cles/k13.png. Retour utilisateur : fluidifier le mouvement de la FEMME (jusqu'ici surtout la canette bouge). Décision : K14 non optionnelle, la femme y est en mouvement (canette levée vers le visage, tête 6°, épaule levée) ; K15 pose finale inclinée de l'autre côté ; en code : respiration, balancement de tête et d'épaule entre toutes les clés (remap de déformation).
- K14 reçu (cles/k14.png) : très belle image (rire, corps tourné vers la caméra, tête entière visible) MAIS cadrage/pose très différents de K10 (tête x 33→44 %, épaules tournées, canette basse et inclinée au lieu de levée). Risque de saut visible : l'utilisateur répète qu'il faut fluidifier le mouvement de la femme. Décision : nouvel ordre K10 → K11 (pose intermédiaire) → K14 → zoom code vers macro K13 → K15 ; K12 abandonnée.
- K11 v1 : Gemini a recopié une pose existante (K10/K14 jointes ensemble). K11 v2 : à partir de K10 seule, avec deltas chiffrés (tête +5 % x, +6 % y, épaule, canette).
- K11 v2 : Gemini a recopié K14 (présente dans le même chat) : cause probable = contexte du chat. Solution : NOUVELLE conversation Gemini avec seulement REF, M1, M2, K10 ; sinon repli : pose intermédiaire fabriquée en code (déformation K10→K14).
- K11 v2 reçu (cles/k11.png) : OK, tête x≈43 % (déjà proche de K14), buste tourné, canette/main comme K10, visage fidèle. Pas exactement à mi-chemin : j'ajuste les temps (K10 7,0 / K11 7,7 / K14 8,1) et j'ajoute des intermédiaires par déformation en code. K15 v2 : à partir de K11 avec deltas ; la séquence finit : K14 → zoom canette → macro K13 → recul vers K15.
- K15 reçu (cles/k15.png) : OK comme image de pose finale (sourire calme, regard objectif, zone droite propre) mais quasi identique à K11 (tête non inclinée, canette non relevée). Bilan fluidité : 1 image obligatoire K05b (4,25 s, entre K05 et K06), 1 optionnelle K10b ; K12 réutilisée comme étape entre macro et K15. Tests d'interpolation en code avant d'en demander plus.
- K05b v1 REFUSÉ : seul le point 4 (gouttes) appliqué ; pas de recul (canette toujours 66 %), pas de lèvres visibles, main ne touche pas la canette (cles/k05b_v1_refuse.png). K05b v2 plus simple (3 changements A/B/C). Plan fluidité en code : couches tête+cou / buste+épaules / bras+main / canette, courbes d'animation décalées (tête d'abord, épaule +3 images, main en retard = follow-through) + flux optique entre clés.
- K05b v2 reçu (cles/k05b.png) : recul OK (canette ≈50 %), lèvres visibles, main contre la canette, ~30 gouttes ; effet de bord : tête tournée vers la droite (x+15 %), à corriger en code. Test d'interpolation v1 (flux optique DIS bidirectionnel simple, interp_test.py, clés K03→K14, 3,5–8,1 s) → livrables/NEUF_test_interpolation_v1.mp4 : OK sur les clés, mais dédoublements (visage/main vers 4,4 s, canette/tête vers 7,35 s) → il faut le montage par couches (tête, buste, bras+main, canette) avec courbes décalées.
- Décision utilisateur : faire des images intermédiaires (K05c, K05d entre K05b et K06 ; K10b, K10c entre K10 et K11). K05c prompt donné ; chaque image part de la précédente.
- K05c v1 : Gemini a renvoyé K05b IDENTIQUE (il ignore les petits deltas). Nouvelle méthode : je génère des images fantômes (make_blends.py → cles/blend_k05c/k05d/k10b/k10c.png) et Gemini les redessine en une photo nette ; géométrie intermédiaire garantie.
- Blend K05c + REF/M1/M2 : Gemini a redessiné M2 sans citron (il prend M2 comme base). Correction : joindre UNIQUEMENT le blend, identité portée par le blend lui-même.
- K05c reçu et validé (cles/k05c.png) : méthode du blend OK ; une seule canette/main/visage, géométrie respectée ; bagues un peu déformées (à surveiller). blend_k05d recalculé à partir de K05c→K06 (u=0,5).
- K05d v1 de Gemini : tête fausse (yeux ouverts, coiffure différente, bagues fines). Correction faite en code : tête de K06 recalée (+38 px x, −48 px y) et fondue sur K05d → cles/k05d.png (v1 gardée : cles/k05d_v1_tete_a_corriger.png). Reste : bagues de la main plus fines que sur K05/K06 (à surveiller).
- K10b reçu et validé (cles/k10b.png) : tête x≈37 %, bouche y≈19 % (bien au tiers), visage fidèle, bagues épaisses, une canette. blend_k10c recalculé à partir de K10b→K11 (u=0,5).
- K10c reçu et validé (cles/k10c.png). Toutes les clés prêtes. Test d'interpolation v2 avec les 4 intermédiaires → livrables/NEUF_test_interpolation_v2.mp4 : visages uniques, plus de dédoublement de tête ; restes : main légèrement fantôme vers 4,45 s (bagues fines de K05d vs épaisses de K06) et bord de canette léger vers 7,35 s. Prochaine étape : assemblage complet (rotation canette M3, K02→K14, zoom macro K13, recul K15, couches, grain).
- Pub Coca 10 s v1 assemblée (build_pub.py → livrables/NEUF_pub_coca_10s_v1.mp4, 1080×1440, 30 i/s) : rotation canette M3 en code (cylindre, bords en miroir), citron qui entre en sprite, interpolation K02→K14, plongée alignée (template matching) vers macro K13, recul vers K15, caméra flottante, netteté, vignette, grain. Défauts connus : citron fantôme vers 2,6 s (K02→K03, gros déplacement), libellé un peu doublé pendant le fondu vers le macro (~8,5 s), bagues.
- Retour utilisateur sur la pub v1 : « C'est moche », note 1,5/10 (objectif marque : 9/10), « diaporama, pas une vraie vidéo ». Demande : 2-3 agents qui analysent image par image, extraient les images fantômes, disent quelles images manquent ; propose de relier Blender si besoin. 3 agents lancés (0-3,5 s / 3,5-7 s / 7-10 s) → rapports dans atelier/projets/neuf-motion-logiciel/analyse/.
- Blender sur Colab : l'utilisateur fournit blender_colab.ipynb (serveur Blender GPU T4 + tunnel trycloudflare, jeton) et le client colab3d.py → copiés dans atelier/outils/. Le réseau de cette session bloque *.trycloudflare.com (403) : à chaque session Colab, ajouter l'hôte EXACT de la ligne COLAB3D aux hôtes autorisés de l'environnement (pas de joker possible). Usage : python3 atelier/outils/colab3d.py set 'COLAB3D=…' puis run scene.py --out dossier.
- Bilan des 3 agents (analyse/bilan.md) : notes 2 / 2 / 2,5 ; ≈38 clés manquantes + 5 à refaire ; causes : clés trop espacées, DIS+fondu, vitesse en dents de scie, rien ne vit entre clés, dérive Gemini. Pistes : Blender (canette 3D, macro, jus), RIFE/FILM sur Colab, caméra 2,5D + respiration, ou modèle vidéo libre sur Colab à tester.
- Colab connecté (Blender 5.2.5, Tesla T4 15 Go), hôte wheel-inserted-speeches-reservation.trycloudflare.com autorisé. L'utilisateur NE PEUT PAS générer ~38 images → voie B : modèle vidéo libre sur Colab (test LTX-Video 0.9.5, image de début K08 → image de fin K10, 480×640, 41 images) via un job Blender qui lance le Python système (video_ia/ltx_test.py) + Blender pour canette/macro/jus.
- Test LTX n°1 : tué (RAM Colab ~12 Go saturée au chargement de l'encodeur T5). Correctif : encodeur de texte chargé seul sur le GPU, prompt encodé, libéré, puis transformer + VAE sur le GPU (ltx_test.py). Relancé.
- Nettoyage demandé (« supprimer tout ce qui concerne openclaw ») : vérifié, AUCUN fichier openclaw dans le dépôt (134 commits, le 1er = story Arrdee ; une seule branche). Seules traces : le nom du dépôt GitHub « openclawai », des chemins de polices temporaires dans kc-store/*.html, le nom de l'environnement cloud. Renommer le dépôt = à faire par l'utilisateur sur GitHub (proposé, pas fait).
- ✅ Test LTX-Video 0.9.5 RÉUSSI (K08→K10, 480×640, 41 images à 24 i/s, 30 étapes en 39 s sur T4, job total ~190 s). Vrai mouvement continu (tête qui se relève, yeux qui s'ouvrent, sourire, main stable, aucune fonte, aucun fantôme). Défauts : basse définition, lettrage canette brouillé (ZERO AZÚCAR illisible) → à corriger en code ou via Blender. Leçon : vérifier tout script Colab hors-ligne (syntaxe + signatures diffusers) AVANT l'envoi, la dispo Colab est instable (l'utilisateur l'a reproché après 3 essais perdus).

### Pub Coca : voie modèle vidéo (LTX) — en cours
- Demande utilisateur : lancer tous les segments, n'envoyer QUE la vidéo finale ; mouvements naturels (pas seulement un sourire : respiration, épaules, tête, regard, veste), lettrage canette net et lisible, zéro saccade, jeu d'actrice irréprochable ; agents pour aller plus vite + agent de contrôle qualité strict (cahier des charges complet), boucle test/correction.
- Cahier des charges écrit : atelier/projets/neuf-motion-logiciel/cahier_des_charges.md (validé seulement si tous critères ≥ 9).
- Générateur : video_ia/ltx_gen.py (lit WORK/spec.json, modèle chargé une fois, plusieurs plans/graines, sortie crf 10 yuv444p). Plans longs multi-clés pour éviter les coupures : acte 1 = m3(0) → k02(58) → k03(72) → k04(84) → k05(96), 97 images 672×896 à 24 i/s ; acte 2 = suite conditionnée par les 17 dernières images de l'acte 1 puis k05b → k06 → k08 → k09 → k10 → k11 → k14 ; puis macro k13 et fin k15 animés.
- Agent « lettrage » : outil canette_label.py (suivi de la canette + recollage du lettrage propre des clés, sans recouvrir les doigts).
- Nouvelle session Colab = nouvel hôte trycloudflare à autoriser + réenvoyer cles/ (le jeton reste hors du dépôt).
- QC acte 1 et acte 2 (v1) : REFUSÉS (corps figé quand les clés se ressemblent, main qui surgit/fond, fondus et coupes quand deux clés différentes sont trop proches). Règles LTX retenues : clés sur multiples de 8, ≥ 16 images entre deux clés différentes, forces 0,55-0,75 au milieu (1,0 aux bouts), guidance 3,5, prompt chronologique, gouttes/éclaboussures en code, jamais lisser une coupe par interpolation.
- File d'attente Colab : UN seul job à la fois sur le T4. Leçon : `pgrep -f` ne voit pas les commandes des shells d'arrière-plan → acte 3 lancé en double, tué à distance (script tuer_acte3 via /proc/*/environ COLAB3D_OUT). Enchaîner sur la ligne « code= » du fichier de sortie de la tâche précédente.
- Macro 3b fait EN CODE (macro_3b.py, depuis k13 : poussée 100→106 %, reflet, 4 vraies gouttes qui glissent, mise au point qui respire, étalonné) → video_ia/rendus/acte3b_code.mp4 ; lettrage exact. Encodage commun retenu : libx264 crf 12 yuv444p -bf 0 -tune grain.
- État QC : acte 1 v2 + vie (vie_acte1.py) refusé 6/10 naturel → corrections en cours ; acte 2 v2 refusé (s7 meilleure, plus aucune coupe) → acte 2 v3 généré sur Colab (k04, k05@24, k05b@40, k05d@56, k06@72, k09@88, k10b@104, k11@120) ; acte 3 v1 refusé → acte 3 v2 (3a rire doux k11/k14/k15, 3c final caméra fixe k15→k15) en file.
- L'utilisateur s'inquiète d'une boucle infinie : engagement pris = UNE dernière correction par plan, puis montage complet + QC final de la vidéo entière, envoi avec note honnête.
- Limite d'utilisation atteinte 2 fois par les agents en parallèle (l'utilisateur : « 2 sessions brûlées pour cette vidéo »). Décision : plus de nouveaux agents, finir seul et sobrement. Toutes les générations Colab sont finies. Choix : acte 1 = acte1v2_s23_vie ; acte 2 = acte2v3_s7 (réparations en code repare_acte2.py inachevées) ; 3a = acte3av2_s23 ; macro = acte3b_code ; 3c = acte3cv2_s23. Montage : montage_pub.py → livrables/NEUF_pub_coca_10s_v2.mp4.
- ✅ LIVRÉ : livrables/NEUF_pub_coca_v2.mp4 (14,8 s, 1080×1440, 24 i/s, crf 21, 21 Mo ; master crf 16 69 Mo non suivi par git). Contrôle auto : aucun passage figé, 1 seul pic = coupe voulue vers le plan final (12,75 s). Note honnête donnée : ≈ 7/10. Restes : lettrage encore imparfait par endroits dans l'acte 2, réparations acte 2 (citron qui se dissout, entrée de main floue, éclaboussure, image 56) non faites, pas de clignement.
- Retour utilisateur sur la v2 : 😾😾😾 (rejet). Nouvelle direction de l'utilisateur : générer la vidéo avec GEMINI (Veo), vraie pub en 3 temps : 1) canette qui tourne seule, 2) citron qui apparaît, se presse → explosion d'eau, 3) la femme entre, prend la canette en souriant et la présente ; texte ajouté en code. Prompts : gemini_video/prompts_gemini_video.md (2 générations de 8 s, image de départ du plan 1 = gemini_video/image_depart_canette_seule.png, canette de M3 détourée sur fond jaune 9:16 ; plan 2 part de la dernière image du plan 1, à extraire en code).

### ⚠️ Leçons de l'échec pub Coca (voie LTX) — l'utilisateur est très déçu
- Il m'avait connecté à BLENDER (Colab) pour la 3D ; je l'ai détourné vers un modèle vidéo IA expérimental (LTX) sans lui demander : 2 sessions entières brûlées, résultat jeté.
- Les agents lancés en parallèle ont épuisé la limite d'utilisation 2 fois. Règle désormais : PAS d'agents sans accord explicite, étapes courtes montrées à l'utilisateur.
- Ne pas utiliser le Colab sans accord explicite ; un seul job à la fois.
- S'arrêter tôt et le dire quand une méthode plafonne, au lieu de boucler les corrections.
- Ne pas se surnoter (v2 notée 7/10 par moi, rejetée par l'utilisateur).
- Récupérable pour la suite : gemini_video/image_depart_canette_seule.png, canette_label.py (recollage du lettrage), montage_pub.py (raccords, étalonnage, grain), texte en code.

## Client : Albert Mben — couverture/affiche « Formation au trading » (10/12)
- Original : atelier/projets/albert-trading/couverture_originale.webp (roast 5/10 : template fintech, photo en badge d'identité, bougies décoratives, vide au milieu). Photo : albert_portrait.jpg (portrait studio N&B, costume gris, cravate noire, fond blanc).
- Infos : grand public ; prix 25 $ ; 15 décembre ; WhatsApp d'Albert +237 6 86 99 79 20. Couleurs de sa marque (bleu nuit, blanc, bleu électrique) en 60/30/10.
- ⚠️ NEUF : le numéro s'écrit désormais +237 682 61 12 16 partout.
- 1re direction (mise en page magazine, TRADING derrière lui, bandeau d'infos) refusée : « ça mérite pas encore 9 ».
- Concept retenu : **« Albert EST le graphique »**. Portrait détouré (rembg, fond blanc OK), découpé en 9 bandes verticales décalées vers le haut comme des bougies haussières (avec deux replis), mèches fines, dernière bougie teintée bleu électrique ; TRADING géant en blanc derrière ; « Formation au » en DM Serif italique ; niveaux de prix en pointillés qui renvoient aux 3 modules (01 Lire un graphique / 02 Gérer son risque / 03 Comprendre les marchés) ; étiquette « 25 $ » sur la dernière bougie ; axe du temps + « DÉBUT 15 DÉC. » ; bouton « ACHÈTE TA PLACE » + WhatsApp d'Albert.
- Fichiers : bougies_albert.py (découpe en bougies, canevas ×2), affiche_45.html (mise en page), logo_albert.png (logo extrait de la couverture originale). Livrable : livrables/ALBERT_formation_trading_4x5_v1.png (envoyé le 10/12, en attente de retour).
- Leçon : après un cv2.resize LANCZOS, **toujours np.clip(0,1)** avant la conversion en uint8, sinon le canal bleu déborde à 0 et laisse des pixels jaunes sur les bords blancs.
- À suivre après validation : couverture ebook 3:4, puis story 9:16.
- Roast indépendant de la v1 (transmis par l'utilisateur) : 7/10. Défauts : « TRADING » mangé par la tête (on lit TRA ING), tranches du visage = effet barreaux de prison, prix trop petit et sans contexte, étapes illisibles, « Grand public » inutile, format absent, WhatsApp minuscule sans icône, nom d'Albert trop petit, éviter toute promesse de gains.
- v2 (affiche_45_v2.html + bougies_albert_v2.py) : TRADING passe DEVANT la tête ; visage entier, seules les épaules et le costume deviennent des bougies ; « avec Albert Mben » en grand ; 3 étapes lisibles ; DÉBUT 15 DÉC. et PRIX 25 $ en très grand ; icône WhatsApp et numéro grossi ; « Grand public » retiré. Livrable : livrables/ALBERT_formation_trading_4x5_v2.png.
- Infos encore demandées à Albert : ce que couvrent les 25 $ (paiement unique ?) et leur équivalent exact en FCFA, le format (en ligne, Zoom, nombre de séances), et ses vrais titres de modules.
- v3 (retours de l'utilisateur sur la v2) : étapes grossies d'un cran (39 px), « Guide complet » retiré et « DÉBUTANTS » en gros à côté du logo, numéro WhatsApp grossi (44 px, plus large que le bouton). Livrable : livrables/ALBERT_formation_trading_4x5_v3.png.
- v4 : logo centré en haut, « GUIDE COMPLET POUR DÉBUTANTS » en haut à gauche sur 2 lignes (demande de l'utilisateur). Livrable : livrables/ALBERT_formation_trading_4x5_v4.png.
- v5 : signature NEUF dans le coin haut droit, en un bloc serré aligné à droite : typologo NEUF (NE lavande, UF blanc, barre Klein), « VISUELS & MOTION DESIGN », +237 682 61 12 16. Règle de l'utilisateur : sur les affiches clients, NEUF signe bien visible avec la phrase et le contact. Livrable : livrables/ALBERT_formation_trading_4x5_v5.png.
- Déclinaisons (déclinaisons.py, qui génère les deux formats à partir de affiche_45_v2.html découpée en 3 blocs : haut, photo, bas) :
  - couverture ebook 3:4 1080×1440 → livrables/ALBERT_formation_trading_couverture_3x4_v1.png. Sans bouton, sans prix, sans date, sans WhatsApp (c'est la couverture du produit) ; « Albert Mben » plus grand ; les 3 modules en 3 colonnes sous l'axe du temps ; signature NEUF conservée.
  - story 9:16 1080×1920 → livrables/ALBERT_formation_trading_story_9x16_v1.png. Tout le contenu de l'affiche ; marges de sécurité d'environ 200 px en haut et en bas.
- Pub Coca via Gemini, plan 1 reçu le 10/12 (gemini_video/plan1_gemini.mp4) : 10 s, **1280×720 en paysage 16:9** alors que le prompt demandait du 9:16 portrait (Gemini l'a ignoré). Lettrage Coca-Cola net et stable (Limón, ZERO AZÚCAR, SABORES), belle lumière, éclaboussure crédible. Défauts : le demi-citron apparaît puis s'envole SANS être pressé (l'eau jaillit de nulle part autour de la canette) ; tache sombre floue à gauche dans les 2 premières secondes. Note : 7/10. Dernière image extraite : gemini_video/plan1_derniere_image.png. En attente de la décision de l'utilisateur sur le format (16:9 ou on refait en 9:16).
- ⚠️ Leçon (10/12, l'utilisateur a atteint sa limite Gemini sur ce plan) : mon prompt du plan 1 n'était pas assez précis. (1) « pressé par une force invisible » est trop abstrait : Veo l'a ignoré, il faut décrire une action physique concrète et visible (une main qui presse, le jus qui coule du citron). (2) Je n'avais pas vérifié que Gemini sort du 9:16 : écrire « 9:16 » dans le prompt et joindre une image en portrait n'a pas suffi. Une génération Gemini est rare : chaque prompt doit être vérifié ligne par ligne contre ce que l'outil sait vraiment faire.

## NEUF « Le collage » : avantages et prix face à la concurrence (10/12)
- Demande de l'utilisateur : image dans le style de sa référence SMOB (portrait découpé et recollé, post-it) générée avec ElevenLabs, puis un visuel qui énumère les avantages de NEUF et ses prix très bas face à la concurrence, logo NEUF au-dessus. Un homme.
- Image : gpt-image-2, 4:5, 1K, qualité moyenne, **248 crédits** (accord donné). Résultat → atelier/projets/neuf-collage/collage_1k.png : collage réussi du premier coup, visage lisible, 5 post-it bleu Klein VIERGES, haut et bas vides. Flow ElevenLabs XF9dUIaw7kfQpSHqq0GW. Solde après : environ 2 040 crédits.
- Affiche v1 → livrables/NEUF_collage_prix_v1.png (source affiche_v1.html) :
  - typologo NEUF officiel en haut, avec « Le même travail. Pas le même prix. » en Fraunces italique ;
  - écriture au feutre (Permanent Marker, installée avec npm dans atelier/tools, sans --save) en crème sur les post-it : 6 visuels + 4 stories par mois / Logo redessiné offert / Textes des posts inclus / Livré en 48 h / Sans engagement ;
  - en bas, la comparaison : Une agence 250 000 – 700 000 F/mois et Un freelance 50 000 – 120 000 F/mois (barrés), puis Chez NEUF **14 900 F / mois** entouré au feutre bleu ; WhatsApp +237 682 61 12 16.
- Position des post-it mesurée sur l'image (masque HSV du bleu + minAreaRect), puis le texte est tourné à la main pour suivre chaque post-it.
- Image v1 d'ElevenLabs refusée (« il n'est pas aussi cool que celui de la référence ») : modèle façon banque d'images, collage trop régulier, lumière plate. L'utilisateur veut **exactement les cheveux de la référence (gros afro rond) + une posture confiante + un SOURIRE** (le plaisir de travailler avec NEUF).
- Depuis cette session, je ne peux pas envoyer de fichier de référence à ElevenLabs (ni l'outil d'upload, ni le fichier joint ne sont accessibles) → pour copier une référence, ChatGPT avec l'image jointe est plus fiable. Prompt : neuf-collage/prompt_chatgpt.md.
- Image ChatGPT retenue → neuf-collage/collage_chatgpt.png (1024×1536, 2:3, fond uni #F8F3EC, **4 post-it** seulement). Mise en 4:5 en prolongeant le fond (couleur unie + grain, bords fondus sur 50 px, échelle 0,785) → fond_45.png.
- Affiche v2 → livrables/NEUF_collage_prix_v2.png (affiche_v2.html) : post-it = 6 visuels + 4 stories par mois / Logo redessiné offert / Textes des posts inclus / Livré en 48 h ; « SANS ENGAGEMENT » en bas à droite ; comparaison agence / freelance barrée, puis 14 900 F / mois entouré.
- Roast indépendant de la v2 : 8/10 (concept le plus clair de la série). Corrections v3 → livrables/NEUF_collage_prix_v3.png (affiche_v3.html) :
  - prix barrés en gros (Unbounded 40, gris barré noir) et **comparaison plus honnête et plus serrée : « dès 250 000 F » pour une agence (+ engagement 12 mois), « dès 50 000 F » pour un freelance** (planchers de la recherche du 07/12) au lieu des fourchettes ;
  - « Textes des posts inclus » passe sur le premier post-it ;
  - cercle bleu resserré sur « 14 900 F », avec « par mois · SANS ENGAGEMENT » juste dessous ; WhatsApp à droite ;
  - le roast disait le sourire découpé : c'est faux, il est entier sur un seul morceau (vérifié au zoom) ;
  - la barre du logo reste celle du logo officiel (règle de cohérence).
  - Encore à faire : une PREUVE de qualité pour « Le même travail. Pas le même prix. » (mini avant/après ou exemple réel) → demander à l'utilisateur quel travail montrer et si le client est d'accord.
- v4 : accroche changée par l'utilisateur en « Le même soin du détail… Mais pas le même prix. » (plus besoin de preuve avant/après). Livrable : livrables/NEUF_collage_prix_v4.png (source affiche_v3.html).
- ⚠️ 10/12 : « Textes des posts inclus » était FAUX. NEUF ne rédige pas les légendes. L'info venait du tableau des offres « validées implicitement » de MEMOIRE, jamais confirmé ligne par ligne. Règle : avant de mettre une promesse d'offre sur un visuel, la faire confirmer par l'utilisateur.
- ✅ 10/12 : l'utilisateur CONFIRME le contenu de l'offre « Neuf » à 14 900 F/mois : 6 visuels + 4 stories par mois, logo redessiné offert, livré en 48 h, sans engagement. Rien d'autre (pas de rédaction des légendes).
- v5 → livrables/NEUF_collage_prix_v5.png (source affiche_v3.html) : « Sans engagement » sur le premier post-it (à la place de « Textes des posts inclus », qui était faux) et retiré sous le prix (il reste « par mois »). Les v3 et v4 contiennent l'info fausse : ne pas les diffuser.
- v6 (« travaille la hiérarchie ») → livrables/NEUF_collage_prix_v6.png (affiche_v6.html). Ordre de lecture visé : visage → accroche-titre → 14 900 F → post-it → prix concurrents → logo → WhatsApp.
  - logo réduit en signature (250 px de lettres, en haut au centre) ;
  - l'accroche devient le titre : « Le même soin du détail… » en Fraunces italique 44 + « Mais pas le même prix. » en Unbounded 800 44 ;
  - prix concurrents sur une seule ligne discrète (« AILLEURS une agence dès 250 000 F · un freelance dès 50 000 F », barrés en 28 px gris) ;
  - 14 900 F en Unbounded 92 px, entouré de bleu, « par mois » dessous ; à droite « ÉCRIS-NOUS » + WhatsApp.
- Retours sur la v6 : les petits textes du bas sont illisibles sur téléphone, le 14 900 F déborde du cercle, et **la hiérarchie demandée concernait surtout les POST-IT** (je ne l'avais pas compris).
- v7 → livrables/NEUF_collage_prix_v7.png (affiche_v7.html) :
  - post-it hiérarchisés, chacun avec UN mot-clé en gros au feutre et le contexte en petit, du plus important au moins important dans l'ordre de lecture : 1 « chaque mois 6+4 visuels + stories » (58 px) → 2 « 0 engagement » → 3 « logo redessiné OFFERT » → 4 « livré en 48 H » ; soulignés supprimés ;
  - bas : libellés en 23 px, prix concurrents barrés en 38 px, 14 900 F en 76 px dans un cercle tracé à la main qui l'entoure ENTIÈREMENT, « par mois » en gras, ÉCRIS-NOUS + WhatsApp en 32 px.
- Leçon : sur téléphone, aucun texte informatif sous 22 px environ (sur 1080 de large).
- v8 → livrables/NEUF_collage_prix_v8.png (affiche_v8.html, fond fond_45_pi.png) : pour rendre les petits mots lisibles sur téléphone, les 4 post-it de l'image sont **agrandis de 30 % en place** (pixels réels découpés avec le masque du bleu, agrandis autour de leur centre, plus une ombre douce), soit 172 px de côté. Petits mots en 24 px, mots-clés de 37 à 76 px. « engagement » coupé en « engage- / ment ».
- Technique réutilisable : agrandir un élément d'une image IA en place (masque HSV, warpAffine à l'échelle 1,3 autour du centre, fondu de 0,8 px, ombre décalée floutée) plutôt que de redemander une génération.
- v9 → livrables/NEUF_collage_prix_v9.png (affiche_v9.html) : « par mois » en Unbounded 800 36 px sur 2 lignes, collé à droite du cercle du prix (c'est ce qui rend le 14 900 F honnête) ; prix barrés en gris moyen #77726a lisible, avec un trait FIN de 2 px en gris clair #a9a39a (on lit « dès 250 000 F » avant de voir le trait) ; « ÉCRIS-NOUS » + WhatsApp sur une ligne à part, en bas à droite.
- v10 → livrables/NEUF_collage_prix_v10.png (affiche_v10.html) : traits des prix barrés remis en NOIR mais fins (2 px) ; « par mois » réduit à 29 px, à droite du cercle ; WhatsApp remis à droite de la ligne du prix avec le libellé **« ÉCRIS AU »** (choix de l'utilisateur, à la place de « Écris-nous ») ; prix 70 px ; bloc du bas un peu descendu pour équilibrer.

## Client : Gabby Jersey — maillots de foot (11/12)
- Affiche originale : atelier/projets/gabby-jersey/affiche_originale.jpg (« Promotion de fin d'année des maillots », template criard surchargé : 10 maillots de vrais clubs et sélections, rubans, bonnet de Noël, ballon, 4 coches, 3 slogans).
- Infos données par l'utilisateur : maillots à **4 000 F** l'article ; livraison **à partir de 1 000 F**. Sur l'affiche : contact 657 32 07 23 (indicatif +237 à confirmer), livraison possible partout à Douala.
- Étape 1 : créer son LOGO (nom : « Gabby Jersey »). Ensuite, refaire l'affiche.
- Prudence : ne pas reproduire d'écussons ni de logos de clubs ou de sponsors dans son logo.
- Logos v1 : 3 pistes sur une planche → livrables/GABBY_logos_pistes_v1.png (source gabby-jersey/logos_v1.html). Palette proposée (couleurs NON données par le client) : vert foncé #0B3D2C, crème #F4F1E8, jaune #F6C700.
  - A « Le dos de maillot » : GABBY en arc comme un nom floqué, monogramme GJ en lettres universitaires (Graduate) avec double contour jaune, JERSEY espacé.
  - B « L'écusson » : écusson original (pas un club réel), étoile, GJ, DOUALA, bandeau GABBY JERSEY.
  - C « Le maillot-icône » : silhouette de maillot avec un G, plus le mot-symbole GABBY / JERSEY en Teko.
  - Polices installées sans --save : @fontsource/graduate, teko, saira-stencil-one. En attente du choix de l'utilisateur.
- Le client choisit la **piste A** (dos de maillot) et veut du **bleu et du rose** ; à NEUF de trouver la 3e couleur qui UNIT les deux et CASSE les codes, en 60/30/10. Numéro confirmé : **+237 657 32 07 23**.
- Palette proposée → livrables/GABBY_logo_A_couleurs_v1.png (source logo_A_couleurs.html) : **60 % bleu outremer #2433B5** (un bleu qui tire vers le violet, c'est le lien avec le rose), **30 % rose #FF7AC1**, **10 % citron acide #CBFF33** (la rupture). Logo : GABBY en blanc, GJ rose avec double contour citron, JERSEY en citron ; version sur fond rose (tout en bleu) ; avatar WhatsApp rond.
- Affiche Gabby, concept retenu après plusieurs refus (« générique », « piège du rendu IA », « pas de rue ») : **« Tu attends quoi ? »**. Vraie photo au flash direct, prise d'en haut à environ 45°, d'un jeune qui lève les yeux en riant, bras ouverts, paumes vers le ciel, sur un sol en béton peint bleu outremer usé ; TU ATTENDS QUOI ? derrière lui (détourage), étiquette citron 4 000 F, logo GJ, livraison et WhatsApp en code. Gabby est fan du PSG : le mannequin porte un vrai maillot PSG de la saison, qui doit **se marier à la palette** (le domicile classique est refusé).
- Maillots PSG 2026-27 (vérifiés sur le web le 11/12) : domicile bleu avec une large bande Hechter rouge façon vintage ; extérieur blanc avec une bande dégradée rouge → marine à fines rayures (sorti le 27/06/2026) ; **Third Jordan noir, reflets vert sapin, fine bande de rayures vertes, rouges et violettes, logos rouges, flocage jaune (sorti le 23/11/2026)**. Je recommande le Third (le violet relie le bleu et le rose, le jaune et le vert répondent au citron). Node ElevenLabs prêt (flow rlcRdfenawiRpovZzVkj, node aekfPSt8H1aOVtRP6kTL, 248 crédits), PAS lancé : j'attends l'accord.

### Gabby Jersey : affiche v1 (11/12)
- Photo ChatGPT (`atelier/projets/gabby-jersey/photo_chatgpt.png`), PSG Third 2026-27, vue de dessus, sol outremer. Détourage rembg → `sujet.png`.
- `affiche_v1.html` → `livrables/GABBY_affiche_v1.png` : « TU ATTENDS / QUOI ? » rose Teko derrière le sujet, étiquette citron « LE MAILLOT 4 000 F », logo A en bas à gauche, « Livraison dès 1 000 F partout à Douala », « ÉCRIS AU +237 657 32 07 23 ».
- À confirmer : 4 000 F pour tous les maillots ? Livraison seulement à Douala ?
- **v2** (`affiche_v2.html` → `livrables/GABBY_affiche_v2.png`) : titre plus gros (215/236 px) et plus bas, les cheveux mordent « ATTENDS », l'épaule mord « QUOI » ; scotch translucide à bords déchirés ; grain (feTurbulence en overlay) ; micro-mention « PSG · THIRD 26/27 » + filet citron. Leçon : vérifier que la tête ne mange pas une lettre clé (1er essai : « QUO »).
- Gabby confirme : **toutes les tailles** disponibles. **v3** (`affiche_v3.html` → `livrables/GABBY_affiche_v3.png`) : « TOUTES LES TAILLES » ajouté sur l'étiquette prix, sous un filet bleu. Toujours à confirmer : 4 000 F pour tous les maillots ? livraison seulement à Douala ?
- **v4** (`affiche_v4.html` → `livrables/GABBY_affiche_v4.png`) : « PSG · THIRD 26/27 » retiré à la demande de l'utilisateur, remplacé par la phrase « Ton club. / Ta taille. / Ton prix. » (Teko 40 px blanc, « Ton prix » en citron, filet citron).
- **v5** (`affiche_v5.html` → `livrables/GABBY_affiche_v5.png`), après un roast indépendant (8,5/10) : « QUOI » remonté et réduit (222 px), le I est entier ; phrase « Ton maillot. / Ta taille. / Ton style. » (« ton prix » laissait croire à un prix négociable) ; scotch opaque, penché −11°, au-dessus du texte ; « Livraison à Douala dès 1 000 F » ; ombre bleu nuit sous le logo GJ.
- Points du roast NON appliqués : la mention « PSG Third » (l'utilisateur l'a retirée) et « qualité supérieure / version fan » (promesse à confirmer par Gabby).
- **v6 signée** (`affiche_v6.html` → `livrables/GABBY_affiche_v6_signee.png`) : validée par l'utilisateur (« c'est bon »), puis signature NEUF déplacée EN BAS à gauche à la demande de l'utilisateur, en ligne sous la livraison (typologo 160 px | filet + « VISUELS & MOTION DESIGN » + +237 682 61 12 16, bloc identique à celui d'Albert). C'est la version finale.

### Pub Coca : nouvelle scène « citron » (11/12)
- Décision de l'utilisateur : on n'anime pas toute l'affiche (trop lourd). Une seule scène, extrêmement soignée : le citron tourne sur fond jaune, tombe sur la canette, manque de la renverser, rebondit en l'air (trajectoire physique), se presse tout seul en l'air, puis l'eau apparaît.
- Image de départ : `gemini_video/image_depart_citron.png` (9:16, canette seule basse dans le cadre, air au-dessus ; script `image_depart_citron.py`, détourage `can_cut.png`). Le citron n'est PAS dans l'image : Veo dessine bien les citrons mais doit recopier le lettrage. Le citron du plan 1 était coupé en haut sur toutes les images, et la reconstruction par symétrie a échoué (abandonnée).
- Prompt : `gemini_video/prompt_scene_citron.md` (8 s, Phantom 100 mm, ralenti ×4, chute en tournant, choc sur le bord droit du couvercle, canette qui bascule de 10° et oscille 2 fois, rebond parabolique, pressage en l'air décrit physiquement (peau qui se plie, jus qui sort de la chair), eau qui sort du citron seulement, caméra fixe). Rappel à l'utilisateur : choisir Portrait 9:16 dans les réglages de Gemini. Plan B : 2 générations (A chute et rebond, B pressage).
- Scène citron v1 reçue de Gemini (`gemini_video/scene_citron_v1.mp4`, **720×1280 portrait** ✓, 10 s, 24 i/s, avec son). Très bonne : lettrage net et stable même pendant la bascule et l'éclaboussure, chute en tournant avec ombre, canette qui bascule vers la droite et oscille, rebond en arc, citron VRAIMENT pressé en l'air (jets qui sortent de la chair), grande explosion d'eau. Défauts : le demi-citron se change en rondelles pendant l'explosion (~5,2-6,6 s), il sort à moitié du cadre à droite au moment du pressage, petite giclée dès le premier choc (2,3 s), filets d'eau qui tombent du haut du cadre de 6,2 à 10 s (fin longue). Note : 8/10. Proposition : couper vers 7,5 s, passer en 1080×1920, garder le son.
- Leçon : choisir Portrait dans les réglages de Gemini a marché ; décrire l'action physique concrète (peau qui se plie, jus qui sort de la chair) a marché.
- Retour utilisateur sur la v1 : j'avais oublié 2 défauts. (1) Le citron s'inverse brusquement vers 3,9-4,3 s (la peau se met face à nous juste avant le pressage). (2) **La canette devait tourner au début** (comme au plan 1) : erreur de lecture de ma part, mon prompt ne le demandait pas. Leçon : relire la demande mot à mot, et dans le roast d'une vidéo, vérifier la cohérence de rotation image par image.
- Prompt v2 (`prompt_scene_citron.md`) : 0-2,5 s la canette fait un tour complet ; chute à 2,5 s ; choc côté peau, sans jus ; rotation dans un seul sens et qui ne s'inverse jamais ; sommet à 65 % de la largeur, face coupée vers la canette ; un seul demi-citron (pas de rondelles) ; pas de pluie venant du haut.
- Scène citron v2 reçue (`gemini_video/scene_citron_v2.mp4`, 720×1280, 10 s). ✓ La canette fait un tour complet, régulier, le lettrage reste juste (dos avec un 2e logo et le tableau nutritionnel, plausible) ; chute, choc, oscillation et rebond bons ; rotation du citron dans un seul sens. ✗ Une colonne d'eau tombe du haut du cadre de 6,4 à 10 s (gros défaut) ; le citron flotte immobile ~0,8 s au sommet (5,0-5,8 s) ; petite giclée au premier choc ; pressage moins spectaculaire que la v1. Note 7/10.
- Raccord v2 (rotation) + v1 testé : impossible, la v2 a une longue ombre portée à gauche, la v1 non (saut d'ombre).
- Proposition : plan B. Garder la v2 de 0 à 5,375 s (image 129, canette droite, citron au sommet) ; génération B à partir de cette image (`image_depart_B_pressage.png`, prompt `prompt_scene_citron_B.md`) pour le pressage et l'eau seulement, avec interdiction de l'eau venant du haut.
- Génération B reçue (`gemini_video/scene_citron_B.mp4`, 720×1280, 10 s) : raccord parfait avec l'image 129 de la v2 (écart moyen 3/255, aucun décalage). Jets de jus depuis la face coupée, grande couronne d'eau, un seul demi-citron qui retombe au sol, plus d'eau venant du haut, fin calme. Défaut : la peau ne se plie pas (le citron reste rond pendant le pressage).
- Montage (`montage_scene_citron.py`) : v2 images 0-117, puis 118-128 une sur deux, puis B images 0-11 une sur deux (pause au sommet accélérée ×2), puis B 12-191 → 1080×1920, 24 i/s, 12,9 s, son des deux plans → `livrables/NEUF_coca_scene_citron_v1.mp4`. Ne pas utiliser setpts + fps dans ffmpeg pour accélérer : ça crée des images en double. Sélectionner les images en Python.
- **Scène citron v2** (demande : corriger, fluidifier, accélérer les bonnes parties, meilleur rendu) → `livrables/NEUF_coca_scene_citron_v2.mp4` (1080×1920, 24 i/s, 11,2 s). Scripts dans `gemini_video/` :
  - `nettoie_giclee.py` : retire la giclée du premier choc (pixels pâles à gauche et au-dessus de la canette, inpaint Telea) ;
  - `rendu_scene_citron.py` : saute les 2 premières images de la v2 (l'ombre y apparaît d'un coup) ; vitesses par zone avec rampes douces de 6 images (rotation ×1,6, chute ×1,7, choc ×1, sommet ×3, pressage et explosion ×1, retombée ×1,5, fin calme ×1) ; images nettes les plus proches ; étalonnage (netteté, courbe en S, saturation +6 %, plus chaud, vignette, grain fin) ;
  - `son_scene_citron.py` : son recalé par zone avec atempo, fondu de sortie.
- ⚠️ Leçon : ne JAMAIS fondre deux images (flou de mouvement par moyenne) sur une canette qui tourne, sinon le lettrage se dédouble (« ZERO AZÚCAR » en double). Prendre l'image nette la plus proche.
- Non corrigé : la peau du citron ne se plie pas pendant le pressage (il faudrait une nouvelle génération).
- **Version française 8 s** (demande : texte de l'affiche traduit dans le même style + étiquette de la canette traduite, tout en 8 s max) → `livrables/NEUF_coca_citron_FR_8s_v1.mp4` (1080×1920, 24 i/s, 8,0 s, son). Scripts dans `gemini_video/` :
  - `traduit_etiquette.py` + `etiquette_video.py` : Limón → Citron, ZERO AZÚCAR → ZÉRO SUCRE, SABORES → SAVEURS (Montserrat, hauteur de capitale, largeur et encre mesurées, mots espagnols effacés par inpaint, reflets des gouttes remis par-dessus). Rotation : décalage mesuré par corrélation de phase sur l'étiquette déroulée (Gemini ne fait pas un vrai tour : période ≈ 402 px d'arc, recalée) ; bascule : ECC image par image (`suivi_bascule.json`) ; B : canette fixe, l'eau masque les mots (occlusion par différence avec l'image 205).
  - `texte/texte_fr.html` + `texte/calques.js` (NODE_PATH=/opt/node-tools/node_modules) : calques transparents. Texte : VRAI (blanc) / GOÛT. / ZÉRO (noir) / COMPROMIS. (blanc) ; — FRAÎCHEUR CITRON. / 100 % TOI. ; logo Coca-Cola extrait de l'affiche (`logo_coca_alpha.png`) + ZÉRO SUCRE ; icônes FRAÎCHEUR CITRON | ZÉRO SUCRE | VRAI GOÛT ; SAVOURE L'INSTANT (traduction de « Taste the Feeling », à valider).
  - `rendu_final_fr.py` : vitesses rotation ×1,9, chute ×2,3, choc ×1,15, sommet ×4, pressage et explosion ×1,45, retombée ×2,4, fin ×1,6 ; texte qui monte ligne à ligne depuis 5,2 s (masque, 9 images par ligne, décalage 3 images) ; étalonnage puis texte puis vignette et grain.
- Restes connus : fragments minuscules des mots espagnols au bord gauche sur 2-3 images de la rotation ; la peau du citron ne se plie pas.

## Vidéo motion complète (déc. 2026) : outils
- Skills installés dans le dépôt (`.claude/skills/`, 38) : find-skills, les 14 skills Remotion officiels, iart-ai (motion-design-skills : after-effects, animation-principles, beat-sync-editing, logo-animation, motion-art-direction, shot-composition, color-motion, motion-background, remotion-video ; kinetic-typography ; tiktok-video-skills : short-form-video… ; ad-video-skills), LottieFiles motion-design, mattypark motion-video-director, VisualxIntelligence (claude-motion-motion-design, -review-loop, -sound-design, motionmaxxing).
- `npx skills find` ne marche pas ici (skills.sh bloqué par le proxy) : chercher sur le web (Exa/Tavily), puis `npx --yes skills add <owner/repo> -a claude-code -y`.
- Licence Remotion : gratuite jusqu'à 3 personnes.
- Projet Remotion : `atelier/projets/neuf-motion-logiciel/remotion/`. Images de la scène citron exportées par `gemini_video/export_remotion.py` dans `public/coca/{brut,etal,final}` (non versionnées).
- **Vidéo complète v1 livrée** : `livrables/NEUF_motion_complet_24s_v1.mp4` (1080×1920, 24 i/s, 24 s, son −14 LUFS).
  - Composition Remotion `Film` dans `atelier/projets/neuf-motion-logiciel/remotion/src/`.
    - `Film.tsx` : scènes et caméra ; `ae/AEScreen.tsx` : écran After Effects 1920×1080 ; `ae/etat.ts` : gestes du montage, image par image ; `LogoAnim.tsx` : logo refait.
  - Rendu : `npx remotion render Film out/image.mp4` (Chromium local configuré dans `remotion.config.ts`). Son : `python3 audio/son.py out/son.wav`, entièrement synthétisé, aucun crédit.
  - Structure :
    - 0–1 s : accroche « Comment on fait une animation ? » ;
    - le logo s'écrase et souffle les mots, la barre tranche, le logo se fend ;
    - le logiciel se dessine dans la fente ;
    - montage AE : import, éditeur de graphiques (vitesse), balayage avec cache vert, calque d'effets + Lumetri, texte tapé, images clés + F9 (sablier), file de rendu ;
    - plongée dans le viewer → pub citron plein écran (6,8 s) ;
    - recul sur l'écran AE complet en 16:9 (« Tout ça ? / Une animation. »), le logiciel se défait ;
    - logo animé ;
    - « Ton affiche peut prendre vie. » + ÉCRIS AU +237 682 61 12 16, tenu 2 s.
  - Logo refait à la demande de l'utilisateur (« améliorer l'animation du logo ») :
    - arrivée en accordéon avec écrasements ;
    - le F percuté vacille et tombe à 58°, avec contact au sol calculé sur la forme réelle du glyphe, plus de la poussière ;
    - N et E sautent par-dessus U pour le relever ; U se détourne.
- **Retour utilisateur sur la v1** : on ne comprend pas que toute la vidéo est une animation ; les bruitages font trop générique, il faut une vraie musique ; accroche notée 5/10 ; montage rapide trop léger, on ne comprend pas ce qui se passe. Il a validé la direction v2 et la génération ElevenLabs (« Oui lance tout, musique et bruitages »).
- **Vidéo complète v2 livrée** : `livrables/NEUF_motion_complet_24s_v2.mp4` (24 s, son −14,4 LUFS, pic −1,1 dBFS).
  - Accroche : l'image la plus forte de la pub et « Personne n'a filmé ça. ». Une bande de timeline AE attrape l'image et la rembobine, avec le vrai son de la pub joué à l'envers. L'image se replie, puis le logo s'écrase.
  - Montage : 6 étapes légendées en haut (« On importe les plans. », « On règle la vitesse. », « On anime le citron. » avec la trajectoire du citron, « On étalonne. » avec le plan brut affiché en look log, « On pose le texte. », « On lance le rendu. »).
  - Révélation : recul jusqu'à la vraie composition `NEUF_VIDEO_24s`, dont la timeline liste les calques de cette vidéo. La tête de lecture rembobine toute la vidéo dans le viewer, qui contient la scène elle-même. Textes : « Tout ce que tu viens de voir… / …même le logiciel, c'est une animation. »
  - Son : `audio/son_v2.py`, avec musique Afro-house et 10 bruitages ElevenLabs (`audio/el/`, 1 400 crédits). La musique entre sur l'impact du logo, baisse sous la pub et se coupe pendant la révélation. Le rembobinage fait entendre la vraie bande-son jouée à l'envers en accéléré. Compression + loudnorm + limiteur.
  - Limites connues : l'écran AE de la révélation est petit en 9:16 (calques peu lisibles sur téléphone). La musique est une boucle régulière, sans vraie cassure : la dynamique vient du mixage.
  - Rendu : lancer les `remotion still` en parallèle fait planter le cache Rspack. Faire `npx remotion bundle --out-dir=…` une fois, puis rendre les images depuis ce dossier.
- **v3** (`livrables/NEUF_motion_complet_25s_v3.mp4`, 25,5 s, 612 images) : à la demande de l'utilisateur, la révélation « …même le logiciel, c'est une animation. » est allongée de 1,5 s pour laisser le temps de lire (TL : metaZoom 486, logoAnim 502, fin 564). Il aime bien la vidéo, mais **la musique n'est pas ce qu'il imaginait** : demander le style voulu avant toute nouvelle génération. Il reste environ 640 crédits ElevenLabs et la musique v2 en a coûté 900.
- **Correction de l'étiquette dans le plan B** (retour de l'utilisateur : « quand le jus de citron fait vaciller la canette, les mots traduits ne bougent pas avec elle »). Le code supposait la canette immobile dans B, mais elle oscille de ±0,4° autour de sa base entre les images 96 et 170 (environ 4 px en haut dans la vidéo finale). Suivi par points (goodFeatures + LK aller-retour + RANSAC affine partielle, référence image 205 → `gemini_video/suivi_B.json`, lissé en 1-2-1), appliqué aux mots français, au masque d'effacement et au masque d'eau (référence recalée avant la différence). Livrables : `livrables/NEUF_coca_citron_FR_8s_v2.mp4` et `livrables/NEUF_motion_complet_25s_v4.mp4`. `export_remotion.py` et `son_v2.py` pointent désormais sur la pub v2.
- ⚠️ Leçon : ne jamais supposer qu'un objet généré par l'IA reste immobile. Mesurer son mouvement (suivi par points) avant d'y coller un texte.

## Stack vidéo NEUF 2.1 (11/12/2026)
- L'utilisateur a fourni le prompt « NEUF VIDEO STUDIO 2.0 » (FFmpeg, MLT/Kdenlive, Remotion, Blender, Python, Colab). Demande : l'améliorer pour couvrir tous les problèmes de la pub Coca, installer ce qui tourne ici, mettre à jour le script Colab pour le GPU et envoyer le notebook.
- Livrables :
  - `atelier/stack/AUDIT.md` (phase 1) ;
  - `atelier/stack/PROMPT_STACK_v2.md` (prompt amélioré avec un catalogue F1-F12 : problème Coca → outil → contrôle automatique) ;
  - `atelier/stack/INSTALL.md` + `install.sh` ;
  - `atelier/outils/NEUF_GPU.ipynb`.
- **Blender est sur Colab, pas sur la machine** (correction de l'utilisateur).
- Demande de l'utilisateur : « la seule chose que j'ai à faire c'est de démarrer la session Colab, plus à fournir de ligne ». D'où la boîte aux lettres GitHub, sur la branche `neuf-gpu` (dépôt public : lecture sans jeton ; renvoi avec le secret Colab GITHUB_TOKEN, créé une seule fois). L'ancien notebook à tunnel (`blender_colab.ipynb` + `colab3d.py`) est conservé mais remplacé.
- Usage côté Claude :
  - `python3 atelier/outils/neuf_gpu.py pack TYPE -i cle=fichier -p '{…}'` ;
  - `… envoie job.zip` ;
  - (l'utilisateur lance Colab) ;
  - `… recupere`.
- Réseau : huggingface.co et download.blender.org bloqués ici → poids des modèles uniquement sur Colab.
- Pas encore fait : phase 5 (projet test de 15 s).
- Branche `neuf-gpu` créée avec l'accord de l'utilisateur (boîte aux lettres Colab, clone local `~/neuf-boite`). Premiers travaux déposés pour valider la chaîne : `test` (aller-retour sans GPU) et `rife` ×2 sur 1 s de la canette qui tourne (vérifie que Vulkan voit le T4). Après le lancement Colab : `python3 atelier/outils/neuf_gpu.py recupere`.
- 12/12 : 1er lancement Colab réel par l'utilisateur. La boîte aux lettres marche. Vulkan est absent sur Colab, donc RIFE ncnn est passé sur le processeur et a produit des images cassées pourtant marquées OK. Correctifs : rife et esrgan en PyTorch (ccvfi, ccrestoration), plus un contrôle automatique de cohérence qui refuse le résultat. Notebook = lanceur qui télécharge `moteur/neuf_gpu_colab.py` depuis la branche `neuf-gpu` (plus besoin de le renvoyer). Re-test déposé : rife + esrgan sur 1 s de canette.
- ⚠️ Leçon : un travail « réussi » ne veut rien dire sans contrôle automatique du contenu. Toujours vérifier les images produites.
- 12/12, 2e lancement Colab : l'utilisateur a lancé un notebook modifié hors de mes fichiers (ancien moteur ncnn + `apt install libnvidia-gl-525`), pas le lanceur. Vulkan voit alors le T4 : RIFE ncnn est propre (0 image suspecte sur 46). Mais Real-ESRGAN ncnn a sorti 24 images NOIRES marquées OK. On garde le moteur PyTorch avec contrôles. Re-test du vrai moteur déposé (rife + esrgan).
- ✅ 12/12, 3e lancement avec le vrai lanceur : RIFE 4.26 (cuda) et Real-ESRGAN x2plus (cuda) validés sur le T4, contrôles automatiques passés et images vérifiées à l'œil. Encore à valider : blender, propainter, lama, sam2, cotracker, whisper. Prochaine étape prévue : phase 5 (projet test de 15 s avec un élément Blender).
- 12/12 : **avant/après Gabby Jersey** (affiche originale → v6 signée), même gabarit que Carelle, Bidi et Arrdee → `avant-apres/gabby_avant_apres.png` (1920×1200) et `avant-apres/gabby_avant_apres_mobile.png` (1080×1920). Sources : `atelier/projets/avant-apres/gabby.html` et `gabby_v.html`. Le numéro de Gabby est visible des deux côtés : demander son accord avant toute publication.

## Client : RED-MAKE — refonte du logo (12/12/2026)
- Cabinet de management/RH. Cliente très exigeante qui « ne croit pas en nous » : on sort le grand jeu. Consigne : **garder l'arbre** (arbre dont la couronne forme un profil humain).
- Logo d'origine (`atelier/projets/red-make/logo_original.jpg`) : cercle brun-rouge, arbre brun, « RED-MAKE » vert souligné, signature or italique « Pour un management humain épanouissant et efficace ». 4 couleurs sans hiérarchie, texte posé sur la couronne.
- Arbre vectorisé depuis l'original : `extraction_arbre.py` (masque couleur, lettres retirées, x4, potrace) → `arbre.svg` (fill currentColor). Limite : l'original fait 940 px, une partie des rameaux sous l'ancien mot est coupée ; pour du grand format, redessin manuel à prévoir.
- `gen.py` génère 3 planches téléphone 1080×1920 + une comparaison (`rendus/`) : A Héritage (crème/Sienne #7A2612/or #A9823A, Cormorant Garamond), B Sceau (vert forêt #1F3B30/écorce #F2ECE0/cuivre #C9824F, Jost, signature en couronne), C Contemporain (papier/encre/rouge #C8361B, Manrope 800). Chaque planche : version principale, inversée, monochrome, avatars 180/96/48, palette 60/30/10.
- En attente : choix de la cliente, puis livraison (SVG, PNG transparents, déclinaisons).
- 12/12 retour cliente : **variante A retenue**. Signature en #7A2612 comme l'arbre et le nom (fond crème gardé) ; version inversée sur fond #7A2612 (la couleur des avatars) au lieu du brun très foncé. Le filet doré reste le seul accent or. Rendus : `rendus/planche_A_v2.png`, `A_lock.png`, `A_inv.png`.
- 12/12 : ensemble agrandi ×1,55 sur les versions seules 1400×1400 et signature passée de 25 à 30 px (base) pour la lisibilité.

## Cadeau : couverture magazine « SOLAIRE » pour Safoura (12/12/2026)
- Amie de l'utilisateur (sœur de Gabby Jersey ; c'est Gabby qui a posté la photo en story). Ne vend rien : visuel cadeau. Ne PAS reprendre la phrase du frère (« fatigué d'elle »), décision de l'utilisateur.
- Source : capture de story 720 px (`atelier/projets/safoura/safoura_crop.png`), détourée avec rembg isnet-general-use, agrandie x2 Lanczos. Photo d'origine demandée si possible (plus net).
- `couverture.py` → `couverture_story.png` (1080×1920) et `couverture_post.png` (1080×1350). Fond vert du mur, titre SOLAIRE (DM Serif Display) derrière sa tête, nom en Cormorant italique, 3 petits titres, code-barres « Prix : inestimable ».
- Accord de Safoura avant toute publication par NEUF.
- 12/12 : couverture validée par l'utilisateur (« On signe »).
- Version signée NEUF (`couverture_neuf.py` → `couverture_story_neuf.png`, `couverture_post_neuf.png`) : typologo officiel (NE lavande, UF crème, barre Klein raccourcie) + « Visuels & motion design » + numéro. Story : en haut à droite au-dessus de la date ; post : colonne droite au-dessus du code-barres.
