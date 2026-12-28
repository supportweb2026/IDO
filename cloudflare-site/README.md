# Site IDO

Site vitrine français et responsive, avec administration de contenu sur Cloudflare Pages et D1, destiné à ido.ga.

Refonte de décembre 2026 : logo présenté debout, produits et SNEC mis en avant, illustrations vectorielles à la place des photos, ton institutionnel.

Pages : accueil, produits, SNEC, STAKK, expertises (`/solutions/`), sites et tarifs, hébergement et infogérance, à propos, contact et confidentialité. Les références clients sont celles de la plaquette ; aucun résultat de projet, certification ni témoignage n’est affirmé. Les produits sont décrits par ce qu’ils font, sans annoncer de clients ni de date de disponibilité.

`dist/` est le dossier à publier. `build.py` régénère les pages, le sitemap, les en-têtes et les illustrations. Le CSS (`site.css`) et le JavaScript sont dans `dist/assets/`.

Le formulaire public prépare un e-mail vers contact@ido.ga et ne stocke rien. Aucun outil de suivi n’est intégré.

Prévisualisation : lancer un serveur HTTP sur `dist/`, ou `node cms-local.mjs` pour le site avec son administration. Publication : téléverser le contenu de `dist/` dans Cloudflare Pages. Conserver tous les enregistrements DNS de messagerie et services distincts.

### Charte du site

- **Logo debout** (`ido-debout.svg`, `ido-debout-blanc.svg`) : le logo officiel tourné de 90° vers la gauche, sans autre retouche. Le O est la tête, le D le corps, le i l’appui.
- **Scène d’accueil** (`sources/scene/`, three.js) : au défilement, le logo taillé dans la pierre se dresse, puis devient une structure de lumière. Après modification : `cd sources/scene && npm install && npm run build`, qui écrit `dist/assets/scene.js`. Si la 3D n’est pas disponible, l’image fixe `hero.webp` (ou `hero-mobile.webp`) reste affichée ; si le visiteur demande moins de mouvement, les textes se lisent à la suite.
- **Mise en page** : barre de navigation flottante, plages claires et sombres emboîtées par un cran, textes suivis d’un visuel fixe (`.suivi`), vitrine de produits à faire défiler. Direction inspirée de terminal-industries.com ; aucun fichier de ce site n’est repris.
- **Couleurs** : blanc, calcaire `#e9ecee` (cartes), pierre `#303031`, bleu IDO `#3ec0f0` (accent et boutons, jamais du texte sur fond clair), nuit `#0a1a26`.
- **Polices** : Archivo pour les textes, Martian Mono pour les boutons et repères. Hébergées sur le site, licence SIL OFL.
- **Illustrations** (`visuals.py`) : dessinées avec les formes du logo. La carte et les couches SNEC sont intégrées à la page pour être animées. Contour du Gabon : Natural Earth, domaine public.
- **Photos** : uniquement pour illustrer, toujours avec la mention « Photo d’illustration ». Voir `research/sources-images.md`.

## Administration IDO Studio

Le site dispose désormais d’un moteur de contenu Cloudflare Pages (`_worker.js`) et d’un dashboard sous `/admin/`.

- Édition visuelle des dix pages, textes, liens, images, tarifs et métadonnées.
- Ajout, duplication, déplacement et masquage des sections ; création de nouvelles pages.
- Navigation, logo, pied de page, couleurs et coordonnées partagés.
- Médiathèque avec optimisation WebP côté navigateur ; fichiers importés limités à 1 Mo après optimisation.
- Brouillons persistants, publication explicite et restauration des versions précédentes dans le brouillon.
- Stockage D1 lié sous `IDO_DB`, base `ido-site-cms` (`1471ff66-891f-4863-8deb-897ef9aeefcb`).
- Connexion prévue via Cloudflare Access, autorisation limitée à `jimmy.rerambyha@ido.ga`. Vérification serveur de la signature JWT, du domaine émetteur, de l’audience, de l’expiration et de l’e-mail. Les écritures exigent aussi une origine identique et un jeton anti-CSRF.

### Activation de la connexion en attente

Cloudflare Zero Trust n’est pas activé sur le compte. Le formulaire d’activation gratuit demande une carte, une adresse de facturation et l’acceptation de conditions permettant de facturer d’éventuels dépassements. L’agent n’a soumis ni paiement ni acceptation de ces conditions. Le dashboard en production refuse donc tout accès administrateur tant que la configuration de connexion est absente.

Après activation par le propriétaire : créer une application Access auto-hébergée pour `ido.ga/admin` et ses sous-chemins, avec code e-mail à usage unique et une politique autorisant exclusivement `jimmy.rerambyha@ido.ga`. Copier le domaine d’équipe dans `ACCESS_TEAM_DOMAIN` (sans schéma) et l’audience de l’application dans `ACCESS_AUD`, comme variables de production du projet Pages ; redéployer. Protéger tous les chemins `/admin/*`, notamment API, aperçu et fichiers de l’interface. Le serveur refuse les accès par les URL pages.dev en l’absence d’un JWT valide. Ne pas configurer de contournement d’authentification en production.

### Sources et génération

`cms-build.py` extrait le catalogue de contenus à partir des pages statiques déjà générées. `cms-core.mjs` valide et rend les contenus. `cms-worker.mjs` contient le serveur et les contrôles d’accès. `cms-package.mjs` assemble le Worker et copie le moteur partagé du dashboard. `dist/admin/` contient l’interface. `ido-admin-cloudflare.zip` est le paquet de déploiement.

Séquence de génération : `build.py`, puis `cms-build.py`, puis `cms-package.mjs`. Ne pas régénérer le catalogue lors d’un changement purement administratif : les modifications utilisateur vivent en D1. Toute évolution du catalogue doit préserver les identifiants des champs existants. Si la mise en page change au point que ce n’est pas possible, augmenter `version` dans `cms-build.py` : au premier affichage, le brouillon et la version publiée sont archivés dans l’historique (« Avant refonte ») puis remplacés par le nouveau contenu.

`cms-local.mjs` fournit un environnement de test avec SQLite sur `http://127.0.0.1:8792/admin/`. Son accès de développement ne fonctionne qu’avec un environnement local booléen et un hôte loopback ; cet environnement ne fait pas partie des variables Cloudflare. Les données de test locales sont dans `research/cms-local.sqlite` et ne sont pas incluses dans le déploiement.

Tests : `node --test cms.test.mjs`. Ils vérifient l’authentification, les JWT signés, les protections CSRF, la persistance, les conflits de révisions, la séparation brouillon/publication, la restauration et les imports de médias. La sélection de texte, l’enregistrement après rechargement et la publication ont aussi été vérifiés dans le navigateur local.

## Mise en ligne

Le projet Cloudflare Pages `ido-ga` reçoit directement le dossier `dist/` (branche de production `main`) : fusionner sur GitHub ne met pas le site en ligne. Pendant une trentaine de secondes, l’ancienne et la nouvelle version répondent en parallèle. Attendre une minute, purger du cache les adresses `site.css?v=…`, `app.js?v=…` et `plaquette-ido.pdf?v=…`, puis vérifier les pages. Augmenter `version` dans `cms-build.py` quand le contenu par défaut change.
