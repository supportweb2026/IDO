# Site IDO

Site vitrine français et responsive, avec administration de contenu sur Cloudflare Pages et D1, destiné à ido.ga.

Le contenu provient du document « contenu site IDO.docx » et de « PLAQUETTE_IDO_2025.pdf ». Le logo SVG fourni est conservé ; une variante blanche recadrée est utilisée sur le fond sombre.

Pages : accueil, solutions, sites et tarifs, cloud et maintenance, STAKK, SNEC, à propos, contact et confidentialité. Les références clients sont celles de la plaquette ; aucun résultat de projet ni témoignage n’a été inventé.

`dist/` est le dossier à publier. `build.py` régénère les pages, le sitemap, les en-têtes et le logo à partir des assets existants. Le CSS et le JavaScript sont dans `dist/assets/`.

Le formulaire public prépare un message WhatsApp et ne stocke rien. Il n’existe aucun envoi de formulaire par e-mail. L’administration IDO Studio est décrite ci-dessous. Aucun outil de suivi n’est intégré.

Prévisualisation : lancer un serveur HTTP sur `dist/`. Publication : téléverser le contenu de `dist/` dans Cloudflare Pages, puis associer ido.ga au projet. Conserver tous les enregistrements DNS de messagerie et services distincts.

Visuels ajoutés le 21 octobre 2026 : photos Pexels optimisées en WebP, illustrations SVG STAKK/SNEC et maquettes de sites. Le module visuals.py enrichit les pages lors de la génération. Les sources et les crédits sont conservés dans research/sources-images.md. Les styles complémentaires figurent dans dist/assets/images.css. Le paquet initial ido-cloudflare.zip est conservé ; la mise à jour est dans ido-images-cloudflare.zip.

## Administration IDO Studio

Le site dispose désormais d’un moteur de contenu Cloudflare Pages (`_worker.js`) et d’un dashboard sous `/admin/`.

- Édition visuelle des neuf pages, textes, liens, images, tarifs et métadonnées.
- Ajout, duplication, déplacement et masquage des sections ; création de nouvelles pages.
- Navigation, logo, pied de page, couleurs et coordonnées partagés.
- Médiathèque avec optimisation WebP côté navigateur ; fichiers importés limités à 1 Mo après optimisation.
- Brouillons persistants, publication explicite et restauration des versions précédentes dans le brouillon.
- Données du contenu dans une base Cloudflare D1.
- Accès à l'administration réservé ; sa configuration n'est pas décrite dans ce dépôt public.

### Sources et génération

`cms-build.py` extrait le catalogue de contenus à partir des pages statiques déjà générées. `cms-core.mjs` valide et rend les contenus. `cms-worker.mjs` contient le serveur. `cms-package.mjs` assemble le Worker et copie le moteur partagé du dashboard. `dist/admin/` contient l’interface. `ido-admin-cloudflare.zip` est le paquet de déploiement.

Séquence de génération : `build.py`, puis `cms-build.py`, puis `cms-package.mjs`. Ne pas régénérer le catalogue lors d’un changement purement administratif : les modifications utilisateur vivent en D1. Toute évolution du catalogue doit préserver les identifiants des champs existants.

`cms-local.mjs` fournit un environnement de test avec SQLite sur `http://127.0.0.1:8792/admin/`. Les données de test locales sont dans `research/cms-local.sqlite` et ne sont pas incluses dans le déploiement.

Tests : `node --test cms.test.mjs`. Ils vérifient l’accès, la persistance, les conflits de révisions, la séparation brouillon/publication, la restauration et les imports de médias. La sélection de texte, l’enregistrement après rechargement et la publication ont aussi été vérifiés dans le navigateur local.
