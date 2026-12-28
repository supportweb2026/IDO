"""Génère les pages statiques du site IDO dans dist/. Ensuite : cms-build.py puis cms-package.mjs."""
from pathlib import Path
import hashlib, html, json, re, shutil
import visuals

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
A = '/assets/'


def version(nom):
    """Empreinte ajoutée à l'adresse : les navigateurs rechargent le fichier dès qu'il change."""
    return A + nom + '?v=' + hashlib.sha256((OUT / 'assets' / nom).read_bytes()).hexdigest()[:10]


def esc(s): return html.escape(s, quote=True)
def btn(url, text, cls='primary'): return f'<a class="btn {cls}" href="{url}">{text}</a>'
def lien(url, text): return f'<a class="lien" href="{url}">{text}</a>'
def img(name, alt, w, h, cls='', lazy=True): return f'<img class="{cls}" src="{A}{name}" alt="{alt}" width="{w}" height="{h}" loading="{"lazy" if lazy else "eager"}" decoding="async">'
def photo(name, alt, w, h, cls=''): return f'<figure class="photo {cls}">{img(name, alt, w, h)}<figcaption>Photo d’illustration</figcaption></figure>'
def liste(items, cls='liste'): return f'<ul class="{cls}">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def titre(h, p=''): return f'<div class="titre"><h2>{h}</h2>' + (f'<p>{p}</p>' if p else '') + '</div>'
def section(c, cls=''): return f'<section class="section {cls}"><div class="wrap">{c}</div></section>'
def ouverture(h, p, illus='', alt='', dims=(600, 346), suite=''):
    v = img(illus, alt, *dims, lazy=False) if illus else img('ido-debout.svg', '', 313, 564, 'veilleur', False)
    return f'<section class="ouverture"><div class="ouverture-illus">{v}</div><div class="ouverture-sol"><div class="wrap"><h1>{h}</h1><p class="lead">{p}</p>{suite}</div></div></section>'
def colonnes(items, n=4): return f'<div class="colonnes c{n}">' + ''.join(f'<div><h3>{t}</h3><p>{d}</p>{lien(*l) if l else ""}</div>' for t, d, l in items) + '</div>'


original = (OUT / 'assets/logo-original.svg').read_text(encoding='utf-8')
(OUT / 'assets/logo.svg').write_text(original.replace('0 0 700 700', '50 130 610 405').replace('#303031', '#FFFFFF').replace('#3C3C3B', '#FFFFFF'), encoding='utf-8')
(OUT / 'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none"><rect width="64" height="64" rx="12" fill="#e9ecee"/><circle cx="33" cy="19" r="9" stroke="#303031" stroke-width="7"/><path d="M24 57V41a9 9 0 0 1 18 0V57" stroke="#303031" stroke-width="7"/><circle cx="22" cy="54" r="7.5" fill="#3ec0f0" stroke="#e9ecee" stroke-width="2"/></svg>', encoding='utf-8')
visuals.create_all()

NAV = [('/produits/', 'Produits', [('/stakk/', 'STAKK')] + [(f'/produits/#{n.lower()}', n) for n in ('Gestia', 'Auralis', 'ECHO', 'VoiceIQ', 'Skatta')]), ('/snec/', 'SNEC', []),
       ('/solutions/', 'Expertises', [('/solutions/', 'Ingénierie logicielle'), ('/cloud-maintenance/', 'Hébergement et infogérance'), ('/sites-internet/', 'Sites internet et tarifs')]), ('/a-propos/', 'À propos', [])]
MARQUE = '<img src="/assets/{}" alt="IDO" width="28" height="50"><span class="marque-nom">Ingénierie Digitale<br>et Optimisation</span>'
APPEL = section('<div class="appel"><div><h2>Parlons de votre projet.</h2><p>Exposez-nous votre besoin. Nous convenons ensuite d’un rendez-vous, à Libreville ou à distance.</p></div><div class="appel-actions">' + btn('/contact/', 'Présenter un projet') + '<a class="tel" href="tel:+24177970255">+241 77 97 02 55</a></div></div>', 'section-appel')
PAGES = []


def page(path, title, desc, body, appel=True):
    schema = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'IDO, Ingénierie Digitale et Optimisation', 'url': 'https://ido.ga', 'telephone': '+24177970255', 'logo': 'https://ido.ga/assets/ido-debout.svg', 'address': {'@type': 'PostalAddress', 'streetAddress': 'Quartier Louis', 'addressLocality': 'Libreville', 'addressCountry': 'GA'}}
    ici = lambda u: ' aria-current=page' if u == path else ''
    nav = ''.join(f'<div class="menu"><a href="{u}"{ici(u)}>{t}</a>' + (f'<div class="sous-menu">' + ''.join(f'<a href="{v}">{w}</a>' for v, w in sous) + '</div>' if sous else '') + '</div>' for u, t, sous in NAV)
    doc = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | IDO</title><meta name="description" content="{esc(desc)}"><meta name="theme-color" content="#0a1a26"><link rel="canonical" href="https://ido.ga{path}"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="preload" href="/assets/archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{version('site.css')}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)} | IDO"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="https://ido.ga{path}"><meta property="og:locale" content="fr_GA"><script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script><script src="{version('app.js')}" defer></script></head><body><a class="skip" href="#main">Aller au contenu</a><header><div class="barre"><a class="marque" href="/" aria-label="IDO, accueil">{MARQUE.format('ido-debout-blanc.svg')}</a><button class="menu-toggle" aria-expanded="false" aria-controls="nav">Menu</button><nav id="nav" aria-label="Navigation principale">{nav}{btn('/contact/', 'Nous contacter', 'primary petit')}</nav></div></header><main id="main">{body}{APPEL if appel else ''}</main><footer><div class="wrap pied"><div class="pied-marque"><a class="marque" href="/" aria-label="IDO, accueil"><img src="/assets/ido-debout-blanc.svg" alt="IDO" width="75" height="135"></a><p>IDO, « rocher » en myènè.<br>Ingénierie Digitale et Optimisation.</p></div><div><h3>Produits</h3><a href="/snec/">SNEC</a><a href="/stakk/">STAKK</a><a href="/produits/#gestia">Gestia</a><a href="/produits/#auralis">Auralis</a><a href="/produits/#echo">ECHO</a><a href="/produits/#voiceiq">VoiceIQ</a><a href="/produits/#skatta">Skatta</a></div><div><h3>Expertises</h3><a href="/solutions/">Ingénierie logicielle</a><a href="/cloud-maintenance/">Hébergement et infogérance</a><a href="/sites-internet/">Sites internet et tarifs</a><a href="/a-propos/">À propos d’IDO</a><a href="/assets/plaquette-ido.pdf" target="_blank" rel="noopener">Plaquette (PDF)</a></div><div><h3>Nous joindre</h3><a href="tel:+24177970255">+241 77 97 02 55</a><a href="tel:+24166539698">+241 66 53 96 98</a><p>Quartier Louis, Libreville</p><p>Lundi au vendredi, 08h00 à 17h30</p></div></div><div class="wrap pied-bas"><span>© 2026 IDO. Tous droits réservés.</span><a href="/confidentialite/">Confidentialité</a></div></footer></body></html>'''
    doc = re.sub(r'(\d) 000', '\\1\u00a0000', re.sub(r'(\d) (\d{3}) 000', '\\1\u00a0\\2\u00a0000', doc))  # montants insécables
    doc = doc.replace('« ', '«\u00a0').replace(' »', '\u00a0»')
    f = OUT / path.strip('/') / 'index.html' if path != '/' else OUT / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding='utf-8')
    if path != '/404/': PAGES.append(path)


# --- Produits (id, nom, logo + dimensions, domaine, valeur ajoutée, détails de la page Produits) ---
PRODUITS = [
    ('stakk', 'STAKK', (1486, 512), 'Agents IA pour la direction, la comptabilité et les ressources humaines',
     'STAKK prépare les courriers, les écritures comptables et la paie. Une personne valide toujours avant l’envoi ou l’enregistrement.',
     ['Tri des courriels, agenda et préparation des réunions', 'Comptabilité SYSCOHADA et suivi de caisse', 'Paie gabonaise : CNSS, CNAMGS, impôts sur salaires', 'Chaque agent a une mission, des limites et un responsable']),
    ('gestia', 'Gestia', (5066, 1223), 'Gestion d’entreprise',
     'Facturation, dépenses, comptabilité et suivi de projets dans un seul outil, utilisable même sans connexion.',
     ['Devis, factures et relances', 'Comptabilité SYSCOHADA générée depuis la facturation', 'Projets, tâches, temps passés et rentabilité', 'Saisie hors connexion, puis synchronisation']),
    ('auralis', 'Auralis', (6250, 1920), 'Veille des médias et des réseaux sociaux',
     'Auralis suit ce qui se dit de votre institution, signale les sujets sensibles et en tire des rapports pour décider.',
     ['Suivi des médias en ligne et des réseaux sociaux', 'Analyse des tendances et de la tonalité', 'Alertes sur les sujets à surveiller', 'Rapports de synthèse pour la direction']),
    ('echo', 'ECHO', (1321, 512), 'E-mails et newsletters à grande échelle',
     'ECHO diffuse vos communications officielles à l’ensemble de vos publics et mesure ce qui est réellement lu.',
     ['Gestion des listes et des abonnements', 'Campagnes et modèles à vos couleurs', 'Envois programmés en volume', 'Mesure des ouvertures et des clics']),
    ('voiceiq', 'VoiceIQ', (4574, 1127), 'Écoute des clients et des usagers',
     'VoiceIQ rassemble les avis, les classe par thème et montre où agir en priorité.',
     ['Collecte des avis et des enquêtes de satisfaction', 'Regroupement des réponses ouvertes par thème', 'Tableaux de bord par agence et par profil', 'Rapports pour les équipes et la direction']),
    ('skatta', 'Skatta', (7062, 1396), 'Missions de terrain rémunérées',
     'Skatta mobilise des particuliers pour des enquêtes et des relevés, avec une preuve vérifiée avant chaque paiement.',
     ['Enquêtes, visites mystère et collecte de données', 'Preuve exigée pour chaque mission', 'Validation avant paiement', 'Suivi des missions et des budgets']),
]


def logo_produit(i, nom, d): return f'<img class="logo-produit logo-{i}" src="{A}logo-{i}.svg" alt="{nom}" width="{d[0]}" height="{d[1]}" loading="lazy">'


carrousel = ('<div class="vitrine"><div class="onglets grille">' + ''.join(f'<button type="button" aria-label="Voir {n}">{logo_produit(i, "", d)}</button>' for i, n, d, *_ in PRODUITS)
             + '</div><div class="piste" tabindex="0" role="group" aria-label="Les six produits">' + ''.join(
    f'<a class="fiche" href="{"/stakk/" if i == "stakk" else "/produits/#" + i}"><div>{logo_produit(i, n, d)}<h3>{dom}</h3><p>{val}</p></div>{img(f"illus-{i}.svg", "", 340, 290, "fiche-illus")}</a>'
    for i, n, d, dom, val, _ in PRODUITS) + '</div></div>' + f'<a class="barre-socle" href="/snec/"><img src="{A}icone-snec-blanc.svg" alt="" width="84" height="52" loading="lazy"><span>SNEC, le socle commun</span></a>')

REFERENCES = ['Présidence de la République gabonaise', 'CNAMGS', 'SEEG', 'TotalEnergies', 'BGFIBank', 'Fondation BGFIBank', 'BGFIBourse', 'Ecobank', 'Moov Africa', 'Finatra', 'SOBRAGA']
references = liste(REFERENCES, 'references grille')
ETAPES = [('Cadrer', 'Objectifs, périmètre, données concernées, responsabilités et indicateurs de réussite sont écrits et validés avec vous.'),
          ('Éprouver', 'Un site pilote fonctionne en conditions réelles. Nous corrigeons avant d’étendre.'),
          ('Déployer', 'Le service s’étend par vagues, avec formation des équipes et assistance à chaque ouverture.'),
          ('Transmettre', 'Documentation, supervision et transfert de compétences : votre organisation garde la main.')]
etapes = '<ol class="etapes">' + ''.join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in ETAPES) + '</ol>'
SNEC4 = [('Cybersécurité', 'Audit, protection des serveurs et des applications, pare-feu, contrôle des accès.', None),
         ('Souveraineté', 'Savoir où se trouvent vos données, qui y accède et selon quelles règles.', None),
         ('Continuité', 'Sauvegardes, supervision et plans de reprise après un incident.', None),
         ('Éco-cloud', 'Un hébergement dimensionné au juste besoin, sans stockage ni équipement superflu.', None)]

# --- Accueil ---
def suivi(items, visuel, cls=''):
    """Textes qui défilent à côté d'un visuel fixe ; app.js marque l'étape active."""
    return f'<div class="suivi {cls}"><ol class="suivi-textes">' + ''.join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in items) + f'</ol><div class="suivi-visuel"><div class="ecran">{visuel}</div></div></div>'


home = f'''<section class="hero"><div class="hero-fixe"><picture class="hero-image"><source media="(orientation:portrait)" srcset="{A}hero-mobile.webp"><img src="{A}hero.webp" alt="Le logo IDO, taillé dans la pierre, posé sur le sol à l’aube" width="1600" height="900" fetchpriority="high"></picture><canvas aria-hidden="true"></canvas><div class="hero-textes"><div class="hero-a"><h1>Des fondations solides pour le numérique du Gabon.</h1><div class="actions">{btn('/contact/', 'Présenter un projet')}{btn('/produits/', 'Découvrir nos produits', 'contour')}</div></div><p class="hero-b">IDO signifie « rocher » en myènè.</p><p class="hero-c">Nous concevons, hébergeons et protégeons les systèmes numériques des institutions et des grandes entreprises, avec la rigueur qu’exigent les projets d’envergure nationale.</p></div></div></section>'''
home += f'''<section class="snec"><div class="wrap snec-tete"><div class="snec-logo">{img('logo-snec-blanc.svg', 'SNEC, Souveraineté Numérique et Éco-Cloud', 2052, 1900)}</div><h2>SNEC, le socle de tout l’édifice.</h2><p class="lead">Aucun service numérique ne tient sans confiance. SNEC protège les données, l’hébergement et les accès : c’est sur ce socle que nous développons tous nos autres produits.</p><p>En gardant la maîtrise des données au plus près de ceux qui les produisent, SNEC donne aux administrations et aux entreprises les moyens de faire grandir l’économie numérique, au Gabon et dans la sous-région.</p>{btn('/snec/', 'Découvrir SNEC')}</div><div class="wrap">{suivi([(t, d) for t, d, _ in SNEC4], visuals.couches())}</div></section>'''
home += section(titre('Six produits bâtis sur ce socle.', 'Nous éditons nos propres logiciels, pensés pour les usages, les règles et les connexions d’ici.') + carrousel, 'section-produits')
home += section(titre('Conduire un projet à l’échelle du pays.', 'Un programme national se joue autant sur le terrain que dans le code : neuf provinces, des connexions inégales, des équipes à former, des données sensibles à protéger. Nous avançons par étapes, chacune validée avant la suivante.') + suivi(ETAPES, visuals.carte() + '<p class="ecran-legende">Les neuf chefs-lieux de province.</p>', 'suivi-pays') + '<p class="exigence">Nos exigences sont celles des standards internationaux en matière de sécurité, d’interopérabilité et de qualité logicielle. Nous les appliquons aux réalités du Gabon : le mobile d’abord, des connexions variables, le cadre comptable OHADA.</p>')
home += section(titre('Quatre métiers, une seule équipe.') + colonnes([
    ('Concevoir', 'Portails institutionnels, applications métiers, progiciels et applications mobiles.', ('/solutions/', 'Ingénierie logicielle')),
    ('Héberger', 'Serveurs, messagerie, noms de domaine, supervision et maintenance.', ('/cloud-maintenance/', 'Hébergement et infogérance')),
    ('Protéger', 'Audits, sécurité des réseaux, sauvegardes et gouvernance des données.', ('/snec/', 'Cybersécurité avec SNEC')),
    ('Automatiser', 'Agents IA reliés à vos outils, sous le contrôle de vos responsables.', ('/stakk/', 'Intelligence artificielle avec STAKK'))]))
home += '<section class="bandeau">' + photo('photo-equipe.webp', 'Deux collègues échangent devant un écran, une tablette à la main.', 1400, 932) + '<div class="wrap"><h2>Près de dix ans aux côtés des institutions et des entreprises du Gabon.</h2><p class="lead">Notre équipe est installée à Libreville. Elle réunit développement, design, infrastructure et sécurité.</p>' + btn('/a-propos/', 'Connaître IDO', 'contour') + '</div></section>'
home += section(titre('Ils nous font confiance') + references)
page('/', 'Ingénierie numérique au Gabon', 'IDO, « rocher » en myènè : ingénierie logicielle, hébergement, cybersécurité et intelligence artificielle pour les institutions et les grandes entreprises du Gabon.', home)

# --- Produits ---
body = ouverture('Des produits conçus au Gabon, pour les organisations d’ici.', 'IDO édite ses propres logiciels. Chacun répond à un besoin précis ; tous partagent les mêmes exigences de sécurité et de maîtrise des données, portées par SNEC.', 'illus-mur.svg', 'Un personnage IDO debout sur un mur en construction.')
body += f'''<section class="snec snec-bande"><div class="wrap snec-grille"><div class="snec-logo">{img('logo-snec-blanc.svg', 'SNEC, Souveraineté Numérique et Éco-Cloud', 2052, 1900)}</div><div class="snec-texte"><h2>Le socle : cybersécurité et souveraineté numérique.</h2><p class="lead">SNEC protège les données, l’hébergement et les accès. Il rend possibles tous les autres produits.</p>{btn('/snec/', 'Découvrir SNEC')}</div></div></section>'''
for k, (i, n, d, dom, val, det) in enumerate(PRODUITS):
    suite = lien('/stakk/', 'Découvrir STAKK') if i == 'stakk' else lien('/contact/?offre=' + n, 'Demander une présentation')
    body += f'<section class="section produit{" section-claire" if k % 2 else ""}" id="{i}"><div class="wrap"><div>{logo_produit(i, n, d)}<h2>{dom}</h2><p>{val}</p>{liste(det)}{suite}</div><div class="ecran ecran-clair">{img(f"illus-{i}.svg", "", 340, 290, "produit-illus")}</div></div></section>'
page('/produits/', 'Nos produits', 'SNEC, STAKK, Gestia, Auralis, ECHO, VoiceIQ et Skatta : les logiciels édités par IDO à Libreville.', body)

# --- SNEC ---
body = f'''<section class="snec snec-page"><div class="wrap snec-grille"><div class="snec-texte">{img('logo-snec-blanc.svg', 'SNEC, Souveraineté Numérique et Éco-Cloud', 2052, 1900, 'snec-logo-page', False)}<h1>La souveraineté numérique commence par la maîtrise de ses données.</h1><p class="lead">SNEC protège, sauvegarde et supervise les données critiques des administrations et des entreprises. C’est le projet fondateur d’IDO, celui qui rend tous les autres possibles.</p>{btn('/contact/?offre=SNEC', 'Demander un audit')}</div><div>{img('illus-socle.svg', 'Les quatre couches du socle SNEC : gouvernance des données, hébergement maîtrisé, sauvegarde et continuité, accès et cybersécurité.', 600, 514, '', False)}</div></div></section>'''
body += section(titre('Pourquoi un socle ?', 'Une administration, une banque ou un opérateur ne peut numériser ses services que si ses données restent disponibles, protégées et sous son autorité.') + colonnes([
    ('Pour les institutions', 'Garder l’autorité sur les données publiques : leur lieu d’hébergement, leurs accès, leurs règles de conservation.', None),
    ('Pour les entreprises', 'Protéger l’activité contre l’attaque, la panne ou l’erreur, et savoir reprendre rapidement.', None),
    ('Pour l’économie numérique', 'Offrir un cadre de confiance sur lequel de nouveaux services peuvent naître, au Gabon et dans la sous-région.', None)], 3))
body += section('<div class="equipe">' + photo('photo-serveurs.webp', 'Un technicien contrôle une armoire de serveurs, une tablette à la main.', 1400, 838) + '<div>' + titre('Ce que SNEC prend en charge.') + liste(['Audit de sécurité et cartographie des données', 'Sécurisation des serveurs, des réseaux et des applications web', 'Gestion des accès, pare-feu et VPN', 'Hébergement sécurisé, supervision et sauvegardes', 'Plans de reprise d’activité', 'Sensibilisation des équipes et conseil en souveraineté']) + '</div></div>', 'section-claire')
body += section(titre('Comment nous procédons.') + '<ol class="etapes trois">' + ''.join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in [('Diagnostiquer', 'Nous relevons les vulnérabilités, les dépendances et les données non maîtrisées.'), ('Consolider', 'Nous assainissons les serveurs, organisons les sauvegardes et fermons les accès inutiles.'), ('Protéger', 'Nous supervisons, testons la reprise et rendons compte à votre direction.')]) + '</ol>')
page('/snec/', 'SNEC, cybersécurité et souveraineté numérique', 'SNEC, Souveraineté Numérique et Éco-Cloud : audit, hébergement, sauvegarde et protection des données des institutions et des entreprises au Gabon.', body)

# --- STAKK ---
body = ouverture('Une équipe d’agents IA, sous l’autorité de vos responsables.', 'STAKK assiste la direction, la comptabilité et les ressources humaines. Les agents préparent le travail ; une personne valide toujours ce qui engage l’organisation.', 'illus-stakk.svg', 'Un responsable, représenté par un disque bleu, dirige trois agents.', (340, 290), '<div class="actions">' + btn('/contact/?offre=STAKK', 'Demander une présentation') + '</div>').replace('<h1>', logo_produit('stakk', 'STAKK', (1486, 512)) + '<h1>')
body += section(titre('Ce que les agents préparent.') + colonnes([
    ('Direction', 'Tri des courriels, alertes, agenda, préparation des réunions et suivi des engagements.', None),
    ('Comptabilité', 'Lecture des factures, écritures SYSCOHADA proposées, rapprochement bancaire et caisse.', None),
    ('Ressources humaines', 'Fiches des salariés, contrats, congés et préparation de la paie selon les règles gabonaises.', None),
    ('Rapports', 'Synthèses, tableaux et documents produits à partir de vos données.', None)]))
body += section('<div class="equipe">' + photo('photo-poste.webp', 'Un professionnel travaille devant un écran consacré à l’intelligence artificielle.', 1400, 787) + '<div>' + titre('Une IA que l’on peut contrôler.') + liste(['Chaque agent a une mission, des limites et un responsable humain', 'Les droits de chacun s’appliquent aussi aux agents', 'Un budget mensuel plafonne l’usage de chaque agent', 'Rien ne part sans validation']) + '</div></div>', 'section-claire')
page('/stakk/', 'STAKK, agents IA pour les organisations', 'STAKK : des agents IA pour la direction, la comptabilité SYSCOHADA et les ressources humaines, avec validation humaine systématique.', body)

# --- Expertises ---
body = ouverture('Des systèmes construits pour durer.', 'Portails institutionnels, applications métiers, progiciels, applications mobiles : nous concevons des outils adaptés à votre organisation, et nous en assurons l’exploitation.', 'illus-mur.svg', 'Un personnage IDO debout sur un mur en construction.')
body += section('<div id="build">' + titre('Ce que nous construisons.') + colonnes([
    ('Services publics et portails', 'Portails institutionnels, téléprocédures, souscriptions, gestion documentaire et circuits de validation.', None),
    ('Gestion interne', 'Finances, ressources humaines, stocks, relation client et tableaux de bord de pilotage.', None),
    ('Applications mobiles', 'Applications Android et iOS, conçues pour les connexions variables.', None),
    ('Intégration', 'Reprise de l’existant, échanges entre systèmes, API et paiement mobile.', None)]) + '</div>')
body += section(titre('Conduire un projet d’envergure.', 'La même méthode vaut pour une direction ou pour un programme national.') + etapes, 'section-claire')
body += section(titre('Technologies maîtrisées.', 'Des technologies ouvertes et éprouvées, pour limiter votre dépendance à un seul fournisseur.') + '<dl class="technos">' + ''.join(f'<div><dt>{t}</dt><dd>{d}</dd></div>' for t, d in [('Applications', 'PHP, Laravel, JavaScript, Vue.js, React, Flutter'), ('Infrastructure', 'Linux, Docker, Nginx, virtualisation'), ('Bases de données', 'MySQL, PostgreSQL, Redis'), ('Intelligence artificielle', 'Modèles de langage, agents, recherche documentaire'), ('Sécurité', 'Pare-feu, VPN, supervision, gestion des identités, sauvegardes')]) + '</dl>')
body += section('<div class="offre"><div>' + titre('PME Digital', 'Clients, devis, factures, stocks, congés et documents : un environnement de gestion à la mesure de votre entreprise.') + btn('/contact/?offre=PME%20Digital', 'Demander un devis', 'contour') + '</div><div><p class="prix">1 500 000 <small>FCFA, mise en place à partir de</small></p><p>Accompagnement, hébergement et maintenance à partir de 150 000 FCFA par mois.</p></div></div>', 'section-claire')
page('/solutions/', 'Ingénierie logicielle', 'Portails institutionnels, applications métiers, progiciels et applications mobiles conçus, hébergés et maintenus par IDO à Libreville.', body)


def offre(nom, prix, unite, desc, items, url, note=''): return f'<article class="tarif"><h3>{nom}</h3><p class="prix">{prix} <small>{unite}</small></p><p>{desc}</p>{liste(items)}{btn(url, "Demander un devis", "contour")}' + (f'<p class="note">{note}</p>' if note else '') + '</article>'


# --- Sites internet et tarifs (offres et montants inchangés) ---
OFFRES = [('IDO START', '500 000', 'Une présence professionnelle pour indépendants, TPE, cabinets et associations.', ['Site vitrine jusqu’à 5 pages', 'Design adapté au mobile', 'Présentation et services', 'Formulaire de contact et WhatsApp', 'Google Maps et réseaux sociaux', 'Certificat SSL et référencement de base', 'Formation à l’administration'], 'Délai indicatif : 7 à 15 jours.'),
          ('IDO BUSINESS', '850 000', 'Un outil commercial et institutionnel pour les PME.', ['Jusqu’à 10 pages', 'Design personnalisé', 'Blog et catalogue', 'Formulaires avancés et newsletter', 'WhatsApp et Google Maps', 'Statistiques, référencement et sécurité', 'Interface d’administration et formation'], ''),
          ('IDO PREMIUM', '1 500 000', 'Des fonctions avancées pour les entreprises et les institutions.', ['Espaces clients ou adhérents', 'Gestion documentaire', 'Rendez-vous et réservations', 'Circuits de validation', 'Gestion des utilisateurs', 'API et tableaux de bord', 'Paiements et notifications selon le projet'], ''),
          ('IDO E-COMMERCE', '1 500 000 – 2 500 000', 'Un canal de vente en ligne complet.', ['Catalogue et catégories', 'Stocks, panier et commandes', 'Comptes clients et promotions', 'Livraison et facturation', 'Notifications et tableau de bord', 'Paiements selon les solutions disponibles', 'WhatsApp Commerce'], 'Selon le périmètre du projet.'),
          ('IDO PLATFORM', '2 500 000', 'Une plateforme développée pour vos processus.', ['Place de marché et plateforme de réservation', 'Extranet et portail institutionnel', 'Portail RH ou fournisseurs', 'Gestion documentaire', 'Plateforme de souscription', 'Application métier et interconnexions'], 'Sur devis, sans plafond tarifaire.')]
body = ouverture('Des sites internet fiables, à prix annoncés.', 'Un site institutionnel ou commercial doit être rapide, sécurisé, lisible sur mobile et simple à tenir à jour. Nos tarifs sont publics.', 'illus-sites.svg', 'Un site affiché sur un écran d’ordinateur et sur un téléphone.')
body += section(titre('Cinq points de départ.', 'Prix indicatifs. Le devis précise les fonctions, le calendrier et les conditions.') + '<div class="tarifs">' + ''.join(offre(n, p, 'FCFA' if '–' in p else 'FCFA, à partir de', d, it, f'/contact/?offre={n.replace(" ", "%20")}', note) for n, p, d, it, note in OFFRES) + '</div>')
body += section('<div class="offre"><div>' + titre('Entreprise connectée', 'Un environnement numérique complet pour les PME.') + liste(['Site professionnel, domaine et hébergement', 'Certificat SSL', '5 adresses e-mail professionnelles', 'Signatures électroniques', 'Google Business et outils statistiques', 'Sauvegardes', 'Maintenance pendant 3 mois', 'Formation de votre équipe']) + '</div><div><p class="prix">950 000 <small>FCFA, à partir de</small></p><p>Puis 75 000 FCFA par mois après la période initiale.</p>' + btn('/contact/?offre=Entreprise%20connectée', 'Demander un devis') + '</div></div>', 'section-claire')
body += section(titre('Questions fréquentes') + '<div class="faq"><details><summary>Puis-je faire évoluer mon site après sa mise en ligne ?</summary><p>Oui. Les contenus et les fonctions évoluent selon vos besoins. Le périmètre et le budget sont définis ensemble.</p></details><details><summary>IDO peut-il reprendre un site existant ?</summary><p>Oui. Nous étudions votre site pour préparer sa reprise, son hébergement, sa maintenance et sa sécurisation.</p></details><details><summary>Les tarifs comprennent-ils toutes les fonctions possibles ?</summary><p>Non. Les prix correspondent à des périmètres définis. Les intégrations, fonctions spécifiques et prestations récurrentes sont précisées dans votre devis.</p></details></div>' + lien('/cloud-maintenance/#all-inclusive', 'Voir les formules mensuelles d’hébergement et de maintenance'))
page('/sites-internet/', 'Sites internet et tarifs', 'Sites institutionnels et commerciaux à partir de 500 000 FCFA : IDO START, BUSINESS, PREMIUM, E-COMMERCE et PLATFORM.', body)

# --- Hébergement et infogérance (offres et montants inchangés) ---
body = ouverture('Vos services en ligne, supervisés et maintenus.', 'Hébergement, domaines, messagerie, réseaux : nous exploitons les briques techniques dont dépend votre activité, et nous en rendons compte.', 'illus-cloud.svg', 'Des armoires de serveurs abritées sous une arche.')
body += section(titre('Ce que nous exploitons.') + colonnes([
    ('Hébergement', 'Sites, applications, plateformes métiers, bases de données et serveurs.', ('/contact/?offre=Hébergement', 'Parler d’hébergement')),
    ('Noms de domaine', 'Achat, renouvellement, DNS, certificats SSL et sous-domaines.', ('/contact/?offre=Domaines', 'Parler de domaines')),
    ('Messagerie', 'Création, configuration, migration, sauvegarde et assistance aux utilisateurs.', ('/contact/?offre=Messagerie', 'Parler de messagerie')),
    ('Infrastructure', 'Serveurs, réseaux, VPN, sauvegardes, sécurité et supervision.', ('/contact/?offre=Infrastructure', 'Parler d’infrastructure'))]))
FORMULES = [('ESSENTIAL', '75 000', 'L’essentiel pour exploiter votre site.', ['Hébergement, domaine et SSL', 'Sauvegardes régulières', 'Surveillance et maintenance technique', 'Mises à jour de sécurité', 'Support technique', 'Jusqu’à 2 mises à jour de contenus par mois']),
            ('BUSINESS', '125 000', 'Tout Essential, avec un accompagnement renforcé.', ['Tout le pack Essential', 'Jusqu’à 6 mises à jour de contenus par mois', 'Assistance prioritaire', 'Optimisation des performances', 'Surveillance et sauvegardes renforcées', 'Rapport trimestriel', 'Gestion des e-mails professionnels']),
            ('PREMIUM', '250 000', 'Pour les plateformes stratégiques.', ['Tout le pack Business', 'Maintenance applicative avancée', 'Interventions prioritaires', 'Jusqu’à 15 mises à jour de contenus par mois', 'Supervision et gestion des serveurs', 'Accompagnement des utilisateurs', 'Rapport mensuel et recommandations'])]
body += section('<div id="all-inclusive">' + titre('Formules mensuelles', 'Hébergement, sécurité, maintenance et contenus réunis dans un seul contrat.') + '<div class="tarifs t3">' + ''.join(offre(n, p, 'FCFA par mois', d, it, '/contact/?offre=All%20Inclusive%20' + n) for n, p, d, it in FORMULES) + '</div></div>', 'section-claire')
body += section('<div class="offre"><div>' + titre('Infogérance', 'Sites, applications, serveurs et postes : maintenance, assistance, sauvegardes, supervision, incidents et évolutions.') + '</div><div><p class="prix">150 000 <small>FCFA par mois, à partir de</small></p><p>Devis selon les équipements, les utilisateurs et le niveau de service attendu.</p>' + btn('/contact/?offre=Infogérance', 'Définir un contrat', 'contour') + '</div></div><div class="offre"><div>' + titre('Direction informatique externalisée', 'Stratégie, budget, fournisseurs, sécurité, projets et feuille de route, pour les organisations sans équipe informatique complète.') + '</div><div><p class="prix">350 000 <small>FCFA par mois, à partir de</small></p><p>Un accompagnement ajusté à la taille de votre organisation.</p>' + btn('/contact/?offre=DSI%20externalisée', 'Construire une feuille de route', 'contour') + '</div></div>')
page('/cloud-maintenance/', 'Hébergement et infogérance', 'Hébergement, messagerie, infrastructure, maintenance et direction informatique externalisée par IDO, à Libreville.', body)

# --- À propos ---
body = ouverture('Un rocher, trois lettres, un personnage.', 'En myènè, « ido » veut dire rocher. Redressé, notre logo devient une silhouette debout : la tête, le corps, l’appui. C’est l’idée que nous nous faisons de notre métier, être solides pour que d’autres puissent bâtir.', 'illus-equipe.svg', 'Cinq personnages formés à partir du logo IDO, debout côte à côte.')
body += section('<div class="lettres"><figure><img src="/assets/ido-couche.svg" alt="Le logo IDO à l’horizontale" width="564" height="313" loading="lazy"><figcaption>Couché, on lit IDO.</figcaption></figure><figure><img src="/assets/ido-debout.svg" alt="Le logo IDO debout" width="313" height="564" loading="lazy"><figcaption>Debout, on voit quelqu’un.</figcaption></figure></div>')
body += section(titre('Une société gabonaise d’ingénierie numérique.', 'Depuis près de dix ans, nous concevons, développons, hébergeons et sécurisons les solutions numériques des entreprises et des institutions du Gabon.') + colonnes([
    ('Solidité', 'Des systèmes documentés, sauvegardés et supervisés, faits pour durer au-delà du projet.', None),
    ('Cohérence', 'Une seule équipe, du cadrage à l’exploitation, et des produits qui partagent le même socle.', None),
    ('Capacité', 'Une méthode par étapes, qui permet de passer d’un pilote à un déploiement national.', None),
    ('Proximité', 'Des interlocuteurs à Libreville, qui connaissent vos contraintes et vos règles.', None)]), 'section-claire')
body += section(titre('Notre ambition', 'Construire en Afrique centrale des solutions de premier niveau, au standard international, qui laissent aux États et aux entreprises la maîtrise de leur numérique.'))
body += section(titre('Ils nous font confiance') + references + lien('/assets/plaquette-ido.pdf', 'Consulter notre plaquette (PDF)'), 'section-claire')
page('/a-propos/', 'À propos d’IDO', 'IDO, « rocher » en myènè : société gabonaise d’ingénierie numérique installée à Libreville, près de dix ans d’expérience.', body)

# --- Contact ---
options = ''.join(f'<option>{o}</option>' for o in ['Projet institutionnel', 'SNEC', 'STAKK', 'Gestia', 'Auralis', 'ECHO', 'VoiceIQ', 'Skatta', 'Solution métier', 'Site internet', 'IDO START', 'IDO BUSINESS', 'IDO PREMIUM', 'IDO E-COMMERCE', 'IDO PLATFORM', 'Entreprise connectée', 'PME Digital', 'Hébergement', 'Domaines', 'Messagerie', 'Infrastructure', 'All Inclusive ESSENTIAL', 'All Inclusive BUSINESS', 'All Inclusive PREMIUM', 'Infogérance', 'DSI externalisée', 'Autre projet'])
body = ouverture('Présentez-nous votre projet.', 'Institution, entreprise ou partenaire : dites-nous ce que vous cherchez à accomplir. Nous vous proposons un premier rendez-vous, à Libreville ou à distance.')
body += section(f'''<div class="contact"><div><h2>Nous joindre</h2><h3>Téléphone</h3><p><a class="tel" href="tel:+24177970255">+241 77 97 02 55</a><br><a class="tel" href="tel:+24166539698">+241 66 53 96 98</a></p><h3>Adresse</h3><p>Quartier Louis, Libreville, Gabon</p>{lien('https://www.google.com/maps/search/?api=1&query=Quartier+Louis+Libreville+Gabon', 'Voir le quartier sur la carte')}<h3>Horaires</h3><p>Lundi au vendredi<br>08h00 à 17h30</p></div><form id="contact-form"><h2>Décrire votre projet</h2><p>Votre message est préparé ici, puis envoyé à notre équipe par WhatsApp.</p><label for="name">Votre nom *</label><input id="name" name="name" autocomplete="name" maxlength="100" required><label for="company">Votre organisation</label><input id="company" name="company" autocomplete="organization" maxlength="150"><label for="service">Sujet *</label><select id="service" name="service" required><option value="">Choisir un sujet</option>{options}</select><label for="message">Votre besoin *</label><textarea id="message" name="message" rows="6" required maxlength="3000" placeholder="Votre objectif, les utilisateurs concernés, votre calendrier"></textarea><button class="btn primary" type="submit">Préparer mon message WhatsApp</button><p class="note">WhatsApp s’ouvre avec votre message ; vous décidez de l’envoyer. Ce site ne conserve pas ces informations.</p><p id="form-status" role="status"></p><a id="whatsapp-fallback" class="lien" hidden target="_blank" rel="noopener">Ouvrir mon message dans WhatsApp</a></form></div>''')
page('/contact/', 'Contact', 'Contactez IDO à Libreville : +241 77 97 02 55 ou +241 66 53 96 98. Projets institutionnels, produits, hébergement et sécurité.', body, False)

# --- Confidentialité ---
body = ouverture('Confidentialité', 'Les données utilisées lors de votre visite et de votre prise de contact.')
body += section('<div class="prose"><h2>Responsable du site</h2><p>IDO, Ingénierie Digitale et Optimisation, Quartier Louis, Libreville, Gabon. Pour toute question, contactez-nous au +241 77 97 02 55 ou au +241 66 53 96 98.</p><h2>Navigation</h2><p>Ce site n’intègre pas d’outil publicitaire ni de mesure d’audience. Son hébergement est assuré par Cloudflare, qui peut traiter des données techniques de connexion nécessaires à la livraison et à la sécurité du site.</p><h2>Prise de contact</h2><p>Le formulaire prépare un message WhatsApp à partir du nom, de l’organisation, du sujet et du besoin que vous indiquez. Ces champs ne sont pas enregistrés par le site. En ouvrant WhatsApp, le texte est transmis au service WhatsApp ; vous choisissez ensuite de l’envoyer à IDO. Le traitement par ce service relève également de sa politique de confidentialité.</p><h2>Liens externes</h2><p>Le lien cartographique ouvre Google Maps. Les services externes appliquent leurs propres conditions et politiques.</p><h2>Vos demandes</h2><p>Pour demander des informations sur les données que vous nous avez communiquées ou leur suppression, contactez directement IDO aux numéros ci-dessus.</p></div>')
page('/confidentialite/', 'Confidentialité', 'Informations sur la navigation, les données de contact et les services externes du site IDO.', body, False)
page('/404/', 'Page introuvable', 'Cette adresse ne correspond à aucune page du site IDO.', ouverture('Cette page est introuvable.', 'L’adresse a peut-être changé. Repartez de l’accueil ou consultez nos produits.', suite='<div class="actions">' + btn('/', 'Revenir à l’accueil') + btn('/produits/', 'Voir nos produits', 'contour') + '</div>'), False)

(OUT / 'assets/ido-couche.svg').write_text((ROOT / 'sources/ido-logo.svg').read_text(encoding='utf-8'), encoding='utf-8')
shutil.copyfile(OUT / '404/index.html', OUT / '404.html')
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>https://ido.ga{u}</loc></url>' for u in PAGES) + '</urlset>')
(OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://ido.ga/sitemap.xml\n')
(OUT / '_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/assets/*\n  Cache-Control: public, max-age=86400\n')
print(f'{len(PAGES)} pages publiques + 404, sitemap et en-têtes.')
