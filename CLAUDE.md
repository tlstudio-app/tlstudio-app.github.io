# Site de Loup Garou : Night Claw (tlstudio.app)

Site public de l'app, fait avec Lolly (Aurélie, product designer et illustratrice) et Tito (Anthony, développeur). Lolly ne code pas et ne touche pas à git : lui parler en français, simplement, et montrer plutôt qu'expliquer. Lui poser une question seulement si elle seule peut trancher.

## Règle absolue : rien en ligne sans accord

- `main` = le site en ligne. Travailler seulement sur la branche de la session.
- Aucune fusion ni push dans `main`, aucune pull request, sans l'accord explicite de Lolly **et** de Tito. (La règle « fusion dans main dès validation » du dépôt marketing concerne les vidéos, pas ce site.)
- Dépôt public : une branche poussée est lisible par tous. Rien de confidentiel ici (stats, chiffres, stratégie, recherches visées). Le plan des pages et la stratégie vivent dans le dépôt privé `night-claw-marketing`, dossier `strategie/`.

## Ne jamais modifier

`/nightclaw/index.html` (redirection vers les stores, utilisée par l'app), `/nightclaw/halloween-2026/`, `/nightclaw/privacy/`, `/nightclaw/terms/`, `.well-known/`, `CNAME`, et les images dont ces pages se servent dans `assets/`.

## Adresses et langues

- Le site de l'app est à la racine. T&L Studio et l'histoire de Lolly et Tito sont en bas de page.
- Français à la racine, sans `/fr/` : `/`, `/regles/`, `/roles/` + une page par rôle, `/blog/`. Anglais sous `/en/`, espagnol sous `/es/`, adresses traduites (`/en/rules/`, `/es/reglas/`).
- Sélecteur FR / EN / ES en haut de toutes les pages, qui garde le visiteur sur la même page. Article absent dans une langue : le sélecteur mène au blog de cette langue.
- Langue choisie = retenue (`localStorage.lang`, la clé de l'ancien accueil) : à la visite suivante sur la racine, le visiteur va sur cette version. Première visite : jamais de redirection selon le navigateur, seulement un bandeau « View in English » / « Ver en español ».
- EN et ES sont adaptés, pas traduits mot à mot. En anglais, parler aussi de « Mafia ».

## Textes

- Règles du jeu et noms de rôles : `night-claw-app/src/locales/{fr,en,es}.json` et le code font foi, puis les fiches stores. Une doc plus ancienne ne prime jamais.
- On dit **« narrateur audio »**, pas « maître du jeu » (Lolly, 29 déc. 2026 ; EN « audio narrator », ES « narrador de voz »), et le nom complet de l'app : **Loup Garou : Night Claw** (EN Werewolf Game: Night Claw, ES Hombre Lobo: Night Claw).
- « Gratuit » est autorisé ici (interdit dans les vidéos). « Gratuit » doit être exact : des parties sont offertes au début, l'app entière n'est pas gratuite. Nombre de parties : `free-game-limit` dans l'app (`appConfig.ts`) **et** dans PostHog, à revérifier avant chaque publication (2 au 29 déc. 2026).
- Aucun avis, chiffre ou témoignage inventé. Ne jamais promettre une position sur Google.
- Ne pas laisser croire à un lien avec Les Loups-Garous de Thiercelieux. Aucune mention de ce jeu sur le site, ni question ni ligne en bas de page (Lolly, 30 déc. 2026) ; à confirmer avec Tito avant la mise en ligne.
- Slogan, à ne jamais modifier : « Pose ton téléphone. La soirée commence. »
- Articles utiles, nourris de nos rôles et de vraies parties, pas de remplissage.

## Bases Google (chaque page)

Contenu dans le HTML (pas ajouté par JavaScript), un titre et une description uniques, canonical, hreflang fr / en / es + x-default, sitemap, données structurées adaptées, images légères avec dimensions, liens entre rôles, règles et articles.

## Comment c'est fait

- `_site/` = la source. `python3 _site/construire.py` écrit les pages HTML ; ne pas modifier une page construite à la main.
  - `_site/textes.py` : les textes des 3 langues. `_site/roles.json` : noms et descriptions, tirés de l'app (`python3 _site/importer_app.py`).
  - `_site/images.py` : images, polices et voix allégées dans `assets/site/`, depuis l'app et le Drive. Couleurs jamais retouchées (Display P3 converti en sRGB par le profil).
- `python3 _site/apercu.py <dossier> [plan.html]` (barre : `_site/apercu.html`) fabrique l'aperçu navigable de Lolly **à partir des pages construites**. Un seul artefact privé, toujours le même lien, mis à jour à chaque retour (son lien est noté dans le plan des pages, dépôt privé).
- Avant de donner l'aperçu : `node _site/tester.js <dossier>` (navigation, langues, mobile, ordinateur), puis regarder les images.
- « Vos potes deviennent des suspects » (demande de Lolly, 29 déc. 2026) : partie à part entière entre l'entête et le narrateur, la table vue du dessus (`autour`) : téléphone au centre, huit selfies de l'app autour, le cadre rose passe de l'un à l'autre. L'entête garde seulement le slogan, la phrase « L'app qui gère toute ta partie… » et les boutons des stores.
- Faire le narrateur soi-même : une question de « Avant de jouer », pas une partie de la page (Lolly, 29 déc. 2026). Ne pas promettre qu'on mène à son rythme : l'app passe seule à la suite (souvent après 5 secondes).
- Accueil (choisi par Lolly, 29 déc. 2026) : « Une nuit au village ». Entête avec son image des deux loups (`_site/sources/entete-deux-loups.webp`) : titre **superposé à gauche**, pas trop gros (réduit d'un quart, Lolly, 30 déc. 2026), loups à droite (demande de Lolly ; dès 600 px de large, donc aussi dans une fenêtre étroite ; sur téléphone seulement, le texte passe sous l'image), et le chemin au pied du village toujours visible sans descendre ; « Comment se passe une partie ? » (titre choisi par Lolly, 30 déc. 2026) en étapes (cinq la nuit, dont l'action des loups puis celle de la Sorcière, qui peut sauver leur victime ; écran des loups = les captures données par Lolly le 30 déc. 2026, `_site/sources/devorer-{fr,en,es}.webp` (celui de la Sorcière en français aussi, `sorciere-fr.webp`), avec deux joueurs sans selfie, c'est voulu ; puis le jour), téléphones de travers devant le village, textes **sous** les écrans ; puis le jour se lève. La lune et le soleil ne passent jamais derrière un texte. Accueil validé par Lolly (29 déc. 2026). La lune se couche **derrière** le village. Dans « Comment se passe une partie ? », elle est grosse (environ un quart de la largeur sur ordinateur ; Lolly, 30 déc. 2026). Le soleil a la même taille que la lune (`--astre`, Lolly, 30 déc. 2026) et exactement le même mouvement (Lolly, demandé deux fois) : haut quand le jour arrive, il descend en tournant et se couche derrière les téléphones du jour (`lever`). Jamais de côté, jamais l'inverse. Parallaxe (Lolly, 29 déc. 2026), bien visible (trop discret la première fois) : l'entête est faite des 5 calques donnés par Lolly (`_site/sources/entete-{ciel,lune,loups,taches,village}.webp`), chacun à sa vitesse au défilement (`plans`, `site.js`) et, sur ordinateur, décalé quand la souris bouge (Lolly regardait sans défiler et ne voyait rien), la lune descend derrière le village ; dans la nuit, le village moins vite que les téléphones. Rien ne bouge si le visiteur a demandé moins d'animations. Flèches des étapes à droite du titre (Lolly), sur téléphone et tablette ; rôles de base avant les rôles Alpha. Marges entre les parties : une seule mesure, `--air` (`commun.css`), jamais plus grande (Lolly les a trouvées trop grandes deux fois ; resserrées le 29 déc. 2026 : environ 60 à 90 px de vide réel entre deux parties, à mesurer avec les deux marges additionnées).
- Cartes de rôle = celles de l'app (`vignette`, mesures de `RoleCard`) : petites cartes crème pour les rôles de base et les compositions. Un rôle Alpha se présente avec la **grande carte du carrousel « Les rôles sélectionnés pour ta partie »** (`grande`, `RoleCarouselCard`), sans cadenas ni voile rose (Lolly). Page « Tous les rôles » : les 18 en grande carte avec leur description, rôles de base compris, et un filtre Tous / Loups / Villageois (Lolly, 29 déc. 2026 ; le Loup Blanc est avec les Loups, comme son badge dans l'app). Mora et Nyx = la carte de l'écran « Qui mène la partie ? » (`voix`, `VoiceChoiceCard`, mêmes cadrages) ; sur téléphone, elles sont réduites et côte à côte ; partout, de travers et légèrement superposées, celle qui parle devant (Lolly) ; pas de petite tête dans le visualiseur, seulement les barres, sur environ 60 % de la largeur de la carte (Lolly, 30 déc. 2026 ; plus large, trop gros). Sur l'accueil, même son que cet écran (`night_village_sleep`, demande de Lolly ; l'interdit ne vaut que pour les vidéos). « Composez vos parties » = l'écran « Sélection des rôles » de l'app **en entier**, dans un téléphone, à essayer (`panneau`, modèle : visuel `3_ecran.jpg` du 30 déc. 2026 sur le Drive) : poids et seuils (`POIDS`, `site.js`) à revérifier dans `configs.json` et `appConfig.balance` avant chaque publication ; la jauge arrive avec la version 1.11.4, à voir en ligne dans les stores avant de publier.
- Jamais `decoding="async"` sur les images : Chrome laissait vides les cartes utilisées deux fois dans la page (Villageois, Bouffon Maudit).
- Gouttes de sang en parallaxe sur tout le site (Lolly, 30 déc. 2026) : ses taches (`_site/gouttes.json`, relevées sur son calque), semées au fond de chaque partie par `semer` ; sur les bords et au centre, de tailles très différentes, jamais coupées par l'écran ni par la limite d'une partie (Lolly) ; les pleines restent dans la marge, seules les pâles passent derrière un texte. Pas dans les entêtes ni la fin, dont le dessin en a déjà.
- Toutes les pages finissent par le nom du jeu en très grand, sur toute la largeur (`enseigne`, Lolly, 29 déc. 2026, comme go-electra.com) : il est posé au fond, le bloc noir remonte comme un rideau et le dévoile. Le nom lui-même reste immobile, aucune animation des lettres (Lolly, 30 déc. 2026).
- QR code (Lolly, 30 déc. 2026) : ordinateur seulement, une carte flottante en verre dépoli (crème à 60 %, flou 12 px, comme Electra) en bas à droite qui suit le défilement (`flash`) et remonte avec le rideau pour ne pas cacher le nom du jeu, sur toutes les pages. Il mène à `/nightclaw/`, qui choisit le store.
- Une page terminée s'ajoute à `FINIES` dans `construire.py` : sinon elle reste en noindex et hors de `sitemap.xml`. Après une modification de CSS ou de JS déjà en ligne, augmenter `VERSION`.
- Sous-titres du narrateur : `_site/sous_titres.json`, l'instant de chaque mot dans les prises de l'app (à refaire si une voix change). Même animation que l'app (Lolly, 30 déc. 2026 ; `FadeText` et `NarratorIntroText`) : chaque mot sort du flou juste avant d'être dit, les lignes montent.
- Statistiques : `assets/site/mesure.js`, même PostHog que l'ancien accueil, actif seulement sur tlstudio.app (`store_clicked`, `narrator_played`, `language_selected`).
