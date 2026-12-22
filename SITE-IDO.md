# IDO — ido.ga

Les sources du site publié sur **https://ido.ga/** sont dans [`cloudflare-site/`](./cloudflare-site/).

- [`cloudflare-site/dist/`](./cloudflare-site/dist/) : pages, visuels, interface d’administration et Worker Cloudflare Pages.
- [`cloudflare-site/build.py`](./cloudflare-site/build.py) et [`visuals.py`](./cloudflare-site/visuals.py) : génération des pages.
- [`cloudflare-site/README.md`](./cloudflare-site/README.md) : fonctionnement, génération et tests.

## Administration

Le dashboard est installé. Son accès en production reste verrouillé en attente de finalisation de la connexion. Les fichiers `cms-auth.mjs` et `cms-bootstrap-server.mjs` contiennent le travail en cours pour une connexion sans carte bancaire ; ils ne sont pas encore intégrés au Worker publié.

Les modifications du dashboard sont stockées dans Cloudflare D1. Ce dépôt contient les sources et le catalogue initial, pas une sauvegarde de la base de production. Configurations privées, bases locales, jetons de configuration et archives de travail sont exclus du dépôt.

L’ajout des sources à GitHub ne reconfigure pas l’hébergement Cloudflare. Le dossier à publier est `cloudflare-site/dist/`.

## Historique

Le dépôt contenait déjà une application « Jarvis AI Company ». Ses fichiers et son historique sont conservés à la racine ; sa documentation d’origine est dans [`LEGACY-README.md`](./LEGACY-README.md). Cette application est distincte du site ido.ga.
