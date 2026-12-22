from pathlib import Path

ASSETS=Path(__file__).resolve().parent/'dist'/'assets'

def picture(name,alt,cls='',eager=False):
    return f'<img class="{cls}" src="/assets/{name}" alt="{alt}" width="1200" height="800" loading="{"eager" if eager else "lazy"}" decoding="async"'+(' fetchpriority="high"' if eager else '')+'>'

def photo(name,alt,cls='',eager=False):
    return '<figure class="editorial-photo '+cls+'">'+picture(name,alt,eager=eager)+'<figcaption>Photo d’illustration</figcaption></figure>'

def enrich(path,body):
    if path=='/':
        start=body.index('<div class="ecosystem"')
        end=body.index('</section>',start)
        hero='<div class="hero-photography">'+photo('collaboration.webp','Des professionnels échangent autour d’un ordinateur dans un espace de travail lumineux.',eager=True)+'<div class="photo-title"><span class="eyebrow">DE L’IDÉE À LA SOLUTION</span><strong>Le digital se construit<br>avec les bonnes personnes.</strong></div><div class="photo-pillars"><span>BUILD</span><span>RUN</span><span>PROTECT</span><span>INNOVATE</span></div></div>'
        body=body[:start]+hero+body[end:]
        marker='<section class="section wrap "><div class="split"><div><div class="section-head"><p class="eyebrow">02 / NOS TECHNOLOGIES'
        visual='<section class="section wrap image-story"><div class="split">'+photo('developpement.webp','Un développeur africain travaille sur un ordinateur et un portable affichant du code.')+'<div><p class="eyebrow">DE LA STRATÉGIE À L’EXÉCUTION</p><h2>Vos ambitions.<br>Notre terrain de travail.</h2><p>Sites, applications, infrastructures : nous relions les expertises pour transformer votre besoin en une solution qui fonctionne au quotidien.</p><a href="/solutions/" class="btn outline">Explorer notre savoir-faire <span aria-hidden="true">↗</span></a></div></div></section>'
        body=body.replace(marker,visual+marker)
        body=body.replace('<span class="product-symbol" aria-hidden="true">✳</span>',picture('stakk-agents.svg','',cls='product-image'))
        body=body.replace('<span class="product-symbol" aria-hidden="true">◇</span>',picture('snec-infrastructure.svg','',cls='product-image'))
    elif path=='/sites-internet/':
        pos=body.index('</section>')+len('</section>')
        showcase='<section class="wrap website-showcase"><figure>'+picture('sites-responsive.svg','Exemples illustratifs d’un site institutionnel sur ordinateur et d’une boutique sur téléphone.')+'<figcaption>Exemples de design · Maquettes illustratives</figcaption></figure><div><p class="eyebrow">UNE EXPÉRIENCE SUR TOUS LES ÉCRANS</p><h2>Votre activité.<br>Une présence qui lui ressemble.</h2><p>Du site vitrine à la boutique en ligne, nous concevons une expérience adaptée à votre marque et aux usages de vos visiteurs.</p></div></section>'
        body=body[:pos]+showcase+body[pos:]
    elif path=='/stakk/':
        body=body.replace('<div class="ai-core"><span>✳</span><strong>STAKK</strong><small>by IDO</small></div>','<div class="tech-visual">'+picture('stakk-agents.svg','Illustration STAKK : un noyau IA connecté aux documents, aux équipes, aux outils et aux clients.')+'</div>')
    elif path=='/snec/':
        body=body.replace('<span class="shield" aria-hidden="true">◇</span>','<div class="tech-visual">'+picture('snec-infrastructure.svg','Illustration SNEC : des serveurs et flux de données protégés par un bouclier central.')+'</div>')
    elif path=='/a-propos/':
        pos=body.index('</section>')+len('</section>')
        body=body[:pos]+'<section class="wrap about-photography">'+photo('developpement.webp','Un professionnel du développement logiciel travaille devant ses écrans.')+'<div><span class="eyebrow">INGÉNIERIE DIGITALE & OPTIMISATION</span><h2>La technologie prend tout son sens<br>quand elle sert vos usages.</h2></div></section>'+body[pos:]
    return body

def svg(content,defs=''):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" fill="none"><defs><radialGradient id="bg"><stop stop-color="#1c3655"/><stop offset="1" stop-color="#0b1222"/></radialGradient><linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#23445f"/><stop offset="1" stop-color="#101b30"/></linearGradient><linearGradient id="violet"><stop stop-color="#b49aff"/><stop offset="1" stop-color="#49c8ed"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="14"/></filter>'+defs+'</defs><rect width="1200" height="800" rx="24" fill="url(#bg)"/>'+content+'</svg>'

def text(x,y,label,size=18,color='#a9c1dc',weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}">{label}</text>'

def create_diagrams():
    lines=''
    for x,y in [(200,185),(975,190),(200,575),(970,580)]:
        lines+=f'<path d="M600 400L{x} {y}" stroke="#8294de" stroke-width="2" stroke-dasharray="8 10" opacity=".7"/><circle cx="{(600+x)/2}" cy="{(400+y)/2}" r="6" fill="#5ad3ef"/>'
    rings=''.join(f'<ellipse cx="600" cy="400" rx="{r}" ry="{r*.75}" stroke="#7b84c3" opacity=".15"/>' for r in [185,250,330])
    nucleus='<circle cx="600" cy="400" r="125" fill="#7959df" opacity=".2" filter="url(#glow)"/><rect x="480" y="280" width="240" height="240" rx="48" fill="url(#glass)" stroke="#af9cf4" stroke-width="2"/>'
    nucleus+=''.join(f'<path d="M600 325L600 395" stroke="#a79af1" stroke-width="9" stroke-linecap="round" transform="rotate({a} 600 395)"/>' for a in range(0,360,45))
    nucleus+=text(531,460,'STAKK',34,'#ffffff',700)+text(574,490,'by IDO',16)
    cards=''
    for x,y,label,icon in [(80,105,'DOCUMENTS','documents'),(880,105,'VOS OUTILS','tools'),(80,535,'ÉQUIPES','teams'),(880,535,'CLIENTS','clients')]:
        cards+=f'<rect x="{x}" y="{y}" width="235" height="160" rx="20" fill="#13233a" stroke="#50618e"/>'
        if icon=='documents':
            cards+=f'<rect x="{x+85}" y="{y+28}" width="60" height="65" rx="7" stroke="#a596ec" stroke-width="3"/>'+''.join(f'<path d="M{x+98} {y+43+k*14}h34" stroke="#80c6e8" stroke-width="3"/>' for k in range(3))
        elif icon=='tools':
            cards+=''.join(f'<rect x="{x+76+k*27}" y="{y+30+j*27}" width="18" height="18" rx="4" fill="#5b8fb8"/>' for k in range(3) for j in range(2))
        else:
            cards+=f'<circle cx="{x+117}" cy="{y+48}" r="17" stroke="#70c8e5" stroke-width="3"/><path d="M{x+83} {y+96}q0-36 34-36t34 36" stroke="#a596ec" stroke-width="3"/>'
        cards+=text(x+38,y+134,label,18,'#d8e5fc',600)
    (ASSETS/'stakk-agents.svg').write_text(svg(rings+lines+cards+nucleus+text(60,750,'ILLUSTRATION CONCEPTUELLE · AGENTS IA CONNECTÉS',13,'#7186a7')),encoding='utf-8')
    network=''
    for x,y in [(140,170),(850,170),(160,530),(860,535)]:
        network+=f'<path d="M{x+90} {y+80}L600 400" stroke="#3ec0f0" stroke-width="2" opacity=".45"/>'
        network+=f'<rect x="{x}" y="{y}" width="180" height="125" rx="16" fill="url(#glass)" stroke="#365b77"/>'
        for j in range(3):
            network+=f'<rect x="{x+19}" y="{y+17+j*31}" width="142" height="23" rx="5" fill="#132537" stroke="#34536c"/><circle cx="{x+36}" cy="{y+29+j*31}" r="3" fill="#6ddfd0"/><path d="M{x+66} {y+29+j*31}h63" stroke="#486b88" stroke-width="3"/>'
    shield='<ellipse cx="600" cy="690" rx="220" ry="28" fill="#000" opacity=".3"/><circle cx="600" cy="395" r="170" fill="#03b4e0" opacity=".1" filter="url(#glow)"/><path d="M600 190L765 255V405Q765 540 600 620Q435 540 435 405V255Z" fill="url(#glass)" stroke="#40c6ef" stroke-width="4"/><path d="M600 222L735 275V405Q735 513 600 585Q465 513 465 405V275Z" stroke="#65d5ee" opacity=".25" stroke-width="2"/><rect x="545" y="354" width="110" height="90" rx="15" fill="#2f7290" stroke="#6bdded" stroke-width="3"/><path d="M566 354V325a34 34 0 0 1 68 0v29" stroke="#9be6f3" stroke-width="7"/><circle cx="600" cy="388" r="9" fill="#b3eff9"/><path d="M600 391v19" stroke="#b3eff9" stroke-width="6"/>'
    (ASSETS/'snec-infrastructure.svg').write_text(svg(network+shield+text(529,503,'SNEC',40,'#f2fbff',700)+text(574,536,'by IDO',16)+text(60,750,'ILLUSTRATION CONCEPTUELLE · INFRASTRUCTURE PROTÉGÉE',13,'#7186a7')),encoding='utf-8')
    screen='<ellipse cx="600" cy="716" rx="480" ry="32" fill="#000" opacity=".3"/><path d="M410 620v70h210v-70" fill="#192e44"/><path d="M335 704h360" stroke="#3d5872" stroke-width="16" stroke-linecap="round"/><rect x="90" y="95" width="830" height="535" rx="20" fill="#172537" stroke="#455e77" stroke-width="3"/><rect x="109" y="115" width="792" height="480" rx="5" fill="#eeeae2"/>'
    screen+=text(145,160,'ATELIER.',25,'#1f453e',700)+text(600,158,'L’entreprise     Expertises     Contact',12,'#435b56')+'<path d="M145 180h720" stroke="#c9d1c7"/>'
    screen+=text(150,250,'Des idées qui',40,'#173c35',700)+text(150,300,'prennent vie.',40,'#173c35',700)+text(150,343,'Conseil &amp; projets pour les entreprises.',15,'#52665e')+'<rect x="150" y="377" width="150" height="37" rx="4" fill="#184a3d"/>'+text(168,401,'Découvrir nos services',12,'#fff')
    screen+='<rect x="530" y="210" width="320" height="230" rx="7" fill="#c5d0bf"/><path d="M560 440V300l90-55 90 55v140" fill="#79947f"/><path d="M680 440V270l90-40 70 50v160" fill="#45695a"/><circle cx="797" cy="250" r="22" fill="#e7dcad"/>'
    for x,label in [(150,'Comprendre'),(390,'Concevoir'),(630,'Accompagner')]:
        screen+=f'<rect x="{x}" y="475" width="210" height="85" rx="5" fill="#e2e4d9"/>'+text(x+15,509,label,16,'#34574a',600)+f'<path d="M{x+15} 532h150" stroke="#a6b7a7" stroke-width="4"/>'
    phone='<rect x="840" y="285" width="230" height="430" rx="32" fill="#0b1420" stroke="#546d85" stroke-width="4"/><rect x="854" y="300" width="202" height="398" rx="23" fill="#f6eee7"/><rect x="905" y="302" width="100" height="18" rx="9" fill="#0b1420"/>'+text(874,356,'MAISON.',20,'#593c31',700)+text(874,390,'Une autre façon',17,'#593c31')+text(874,412,'de se sentir bien.',17,'#593c31')+'<rect x="874" y="435" width="160" height="145" rx="6" fill="#d6bca0"/><path d="M900 550h110v-40h-110z" fill="#9c735b"/><path d="M916 510v-30h76v30" fill="#ad856b"/><path d="M908 550v10m94-10v10" stroke="#755441" stroke-width="5"/>'+text(875,611,'Collection essentiel',14,'#593c31',600)+'<rect x="874" y="634" width="160" height="35" rx="4" fill="#784c3a"/>'+text(908,657,'Découvrir',13,'#fff')
    (ASSETS/'sites-responsive.svg').write_text(svg(screen+phone+text(60,58,'SITES VITRINES · E-COMMERCE · RESPONSIVE',14,'#7bbfda')),encoding='utf-8')

create_diagrams()
