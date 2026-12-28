"""Illustrations vectorielles du site.

Tout est dessiné avec les formes du logo IDO debout : l'anneau (tête, le O),
l'arche (corps, le D), la barre (le i) et le disque bleu. Aucune photo ici.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'dist' / 'assets'
PIERRE, BLEU, NUIT, VERT, CLAIR, GRIS = '#303031', '#3ec0f0', '#102f4a', '#1cc6a9', '#ffffff', '#c3cbd0'


def svg(name, w, h, body):
    (ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none">{body}</svg>', encoding='utf-8')


def disc(x, y, r, c): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def ring(x, y, r, s, c): return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width="{s}"/>'
def bar(x, y, w, h, c, o=1): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"' + (f' opacity="{o}"' if o != 1 else '') + '/>'
def path(d, c, s=8, cap='butt'): return f'<path d="{d}" stroke="{c}" stroke-width="{s}" stroke-linecap="{cap}" stroke-linejoin="round"/>'


def figure(x, y, k, c, trou=None):
    """Petit personnage du logo : anneau + arche. (x, y) = pied, au centre. k = échelle (1 = 100 de haut)."""
    r, s = 18 * k, 13 * k
    head = ring(x, y - 76 * k, r, s, c)
    top = y - 52 * k
    w = 18 * k
    body = path(f'M{x - w} {y}V{top + w}A{w} {w} 0 0 1 {x + w} {top + w}V{y}', c, s)
    return head + body


def stakk():
    v, p = '#5b2db9', '#a99be6'
    b = path('M170 92V128M70 160V128H270V160M170 128V160', GRIS, 5)
    b += disc(170, 58, 34, BLEU)
    for x, c in [(70, v), (170, '#4a5ad6'), (270, '#2f95cb')]:
        b += figure(x, 268, 1.05, c)
    b += bar(22, 268, 296, 12, PIERRE)
    svg('illus-stakk.svg', 340, 290, b)


def gestia():
    c, d = '#005fde', '#033990'
    b = ''
    for x, h, col in [(28, 70, GRIS), (84, 112, GRIS), (140, 92, c), (196, 160, c), (252, 204, d)]:
        b += bar(x, 268 - h, 48, h, col)
    b += disc(52, 156, 24, BLEU)
    b += bar(16, 268, 300, 12, PIERRE)
    svg('illus-gestia.svg', 340, 290, b)


def auralis():
    c = '#00ba77'
    b = ''
    for r, col in [(126, GRIS), (88, '#7fdcb9'), (50, c)]:
        b += path(f'M{170 - r} 268A{r} {r} 0 0 1 {170 + r} 268', col, 20)
    b += disc(170, 262, 18, PIERRE)
    b += disc(81, 179, 17, BLEU) + disc(214, 190, 12, PIERRE) + disc(268, 188, 12, c)
    b += bar(16, 268, 308, 12, PIERRE)
    svg('illus-auralis.svg', 340, 290, b)


def echo():
    c = '#f2711c'
    b = bar(14, 118, 92, 66, c) + path('M18 122L60 156L102 122', CLAIR, 8)
    for r, o in [(44, 1), (76, .6), (108, .3)]:
        b += f'<path d="M{112 + r * .34:.1f} {151 - r * .94:.1f}A{r} {r} 0 0 1 {112 + r * .34:.1f} {151 + r * .94:.1f}" stroke="{c}" stroke-width="13" opacity="{o}"/>'
    for i in range(3):
        for j in range(6):
            x, y = 252 + i * 34, 48 + j * 41
            b += disc(x, y, 11, BLEU if (i, j) in [(0, 2), (1, 4), (2, 1), (1, 0), (0, 5)] else GRIS)
    svg('illus-echo.svg', 340, 290, b)


def voiceiq():
    c, o = '#0257d4', '#fe6d06'
    b = path('M84 206A78 78 0 1 1 128 214L74 246Z', c, 20)
    for x, h, col in [(80, 34, o), (112, 62, c), (144, 92, c)]:
        b += bar(x, 180 - h, 18, h, col)
    b += path('M288 236A44 44 0 1 0 252 243L298 262Z', GRIS, 15)
    b += disc(260, 200, 13, BLEU)
    svg('illus-voiceiq.svg', 340, 290, b)


def skatta():
    c, n = '#5cae0f', '#05132a'
    b = path('M44 236H130V150H222V72H288', GRIS, 14)
    b += disc(44, 236, 22, n)
    b += disc(130, 150, 22, c) + disc(222, 150, 22, c)
    b += ring(288, 72, 24, 14, c) + disc(288, 72, 9, BLEU)
    b += path('M120 150L128 158L142 142M212 150L220 158L234 142', CLAIR, 6)
    b += figure(288, 268, 1.05, n) + bar(230, 268, 100, 12, PIERRE)
    svg('illus-skatta.svg', 340, 290, b)


def socle():
    """SNEC : les couches du socle, portant les personnages."""
    b = ''
    for x, k, c in [(150, 1.5, CLAIR), (290, 2.1, CLAIR), (430, 1.5, CLAIR)]:
        b += figure(x, 250, k, c)
    b += disc(212, 226, 24, BLEU)
    for i, (x, w, c, t, tc) in enumerate([(70, 460, VERT, 'Accès et cybersécurité', NUIT), (45, 510, '#17a58e', 'Sauvegarde et continuité', NUIT),
                                          (20, 560, '#1f4d73', 'Hébergement maîtrisé', CLAIR), (0, 600, '#284f70', 'Gouvernance des données', CLAIR)]):
        y = 250 + i * 66
        b += bar(x, y, w, 60, c)
        b += f'<text x="300" y="{y + 38}" text-anchor="middle" font-family="Archivo,Arial,sans-serif" font-size="21" font-weight="600" fill="{tc}">{t}</text>'
    svg('illus-socle.svg', 600, 514, b)


def equipe():
    b = ''
    for x, k, c in [(70, 1.7, GRIS), (178, 2.3, PIERRE), (300, 2.0, NUIT), (420, 2.5, PIERRE), (536, 1.8, GRIS)]:
        b += figure(x, 330, k, c)
    b += disc(239, 306, 24, BLEU)
    b += bar(0, 330, 600, 16, PIERRE)
    svg('illus-equipe.svg', 600, 346, b)


def mur():
    """Expertises : un mur en cours de construction."""
    b = ''
    rows = [[(0, 180), (188, 150), (346, 254)], [(0, 120), (128, 230), (366, 234)], [(0, 220), (228, 160)], [(60, 160)]]
    cols = {(0, 0): PIERRE, (0, 1): NUIT, (0, 2): PIERRE, (1, 0): GRIS, (1, 1): PIERRE, (1, 2): GRIS, (2, 0): NUIT, (2, 1): GRIS, (3, 0): PIERRE}
    for i, r in enumerate(rows):
        for j, (x, w) in enumerate(r):
            b += bar(x, 332 - (i + 1) * 68, w, 60, cols[(i, j)])
    b += figure(480, 196, 1.75, PIERRE) + disc(432, 172, 24, BLEU)
    b += bar(0, 332, 600, 14, PIERRE)
    svg('illus-mur.svg', 600, 346, b)


def serveurs():
    b = path('M60 330V204A240 184 0 0 1 540 204V330', GRIS, 26)
    for x in (128, 246, 364):
        b += bar(x, 120, 108, 210, PIERRE)
        for j in range(5):
            b += bar(x + 12, 136 + j * 38, 84, 26, '#4a4b4d')
            b += disc(x + 82, 149 + j * 38, 5, BLEU if (x + j) % 3 else VERT)
    b += bar(0, 330, 600, 16, PIERRE)
    svg('illus-cloud.svg', 600, 346, b)


def ecrans():
    b = bar(40, 40, 400, 270, PIERRE) + bar(52, 70, 376, 228, CLAIR)
    b += disc(62, 55, 5, BLEU) + disc(78, 55, 5, GRIS) + disc(94, 55, 5, GRIS)
    b += bar(72, 92, 150, 20, PIERRE) + bar(72, 122, 120, 9, GRIS) + bar(72, 138, 134, 9, GRIS) + bar(72, 164, 74, 24, BLEU)
    b += figure(330, 206, 1.1, NUIT) + bar(52, 206, 376, 8, PIERRE)
    for x in (72, 192, 312):
        b += bar(x, 232, 96, 48, '#e4e8ea')
    b += bar(430, 130, 124, 216, PIERRE) + bar(440, 146, 104, 182, CLAIR)
    b += disc(492, 190, 26, BLEU) + bar(454, 232, 76, 10, PIERRE) + bar(454, 250, 60, 8, GRIS) + bar(454, 280, 76, 24, NUIT)
    b += bar(0, 330, 430, 16, PIERRE) + bar(554, 330, 46, 16, PIERRE)
    svg('illus-sites.svg', 600, 346, b)


def carte():
    """Contour réel du Gabon (Natural Earth 1:10 000 000) et les neuf chefs-lieux. SVG en ligne, animé par .suivi (site.css)."""
    contour = (ROOT / 'sources' / 'gabon.path').read_text().strip()
    villes = [('Libreville', 9.45, .39), ('Port-Gentil', 8.78, -.72), ('Oyem', 11.58, 1.6), ('Makokou', 12.86, .57), ('Lambaréné', 10.24, -.70),
              ('Koulamoutou', 12.47, -1.13), ('Franceville', 13.58, -1.63), ('Mouila', 11.06, -1.87), ('Tchibanga', 11.02, -2.85)]
    lx, ly = 85, 206
    b = f'<defs><pattern id="pts" width="13" height="13" patternUnits="userSpaceOnUse"><circle cx="6.5" cy="6.5" r="1.7" fill="#5d87a0"/></pattern></defs><path class="pays-fond" d="{contour}" fill="url(#pts)" stroke="{BLEU}" stroke-width="1.6"/>'
    routes = noms = ''
    for n, lo, la in villes:
        x, y = (lo - 8.6) * 100, (2.45 - la) * 100
        if n == 'Libreville':
            noms += f'<g class="capitale"><circle class="onde" cx="{lx}" cy="{ly}" r="34" stroke="{BLEU}" stroke-width="2"/>{disc(lx, ly, 13, BLEU)}<text x="{lx - 24}" y="{ly + 7}" text-anchor="end" font-size="25">{n}</text></g>'
            continue
        routes += f'<path class="route" pathLength="1" d="M{lx} {ly}Q{(lx + x) / 2 + 18:.0f} {(ly + y) / 2 - 40:.0f} {x:.0f} {y:.0f}" stroke="{BLEU}" stroke-width="2"/>'
        tx, ty, a = {'Port-Gentil': (x - 16, y + 6, 'end'), 'Franceville': (x - 2, y + 30, 'middle'), 'Koulamoutou': (x, y + 30, 'middle'), 'Tchibanga': (x + 6, y + 34, 'middle')}.get(n, (x + 15, y + 7, 'start'))
        noms += f'<g class="ville">{disc(f"{x:.0f}", f"{y:.0f}", 7.5, "currentColor")}<text x="{tx:.0f}" y="{ty:.0f}" text-anchor="{a}" font-size="20">{n}</text></g>'
    return f'<svg class="carte-gabon" viewBox="-130 0 740 660" fill="none" role="img" aria-label="Carte du Gabon situant les neuf chefs-lieux de province, reliés à Libreville.">{b}{routes}{noms}</svg>'


def couches():
    """SNEC : quatre couches empilées, portant six volumes (les six produits). SVG en ligne."""
    def dalle(cx, cy, w, e, cls):
        h = w / 2
        return (f'<g class="{cls}"><path class="cote" d="M{cx - w} {cy}L{cx} {cy + h}V{cy + h + e}L{cx - w} {cy + e}Z"/><path class="cote fonce" d="M{cx + w} {cy}L{cx} {cy + h}V{cy + h + e}L{cx + w} {cy + e}Z"/>'
                f'<path class="dessus" d="M{cx} {cy - h}L{cx + w} {cy}L{cx} {cy + h}L{cx - w} {cy}Z"/></g>')
    b = ''.join(dalle(300, 470 - i * 84, 250, 30, f'couche c{3 - i}') for i in range(4))
    for i, (u, v, h) in enumerate([(-1, -1, 74), (0, -1, 104), (1, -1, 58), (-1, 1, 44), (0, 1, 66), (1, 1, 40)]):
        x, y = 300 + (u * 70 - v * 48), 218 + (u * 35 + v * 24)
        b += dalle(f'{x:.0f}' and round(x), round(y) - h, 34, h, 'volume')
    return f'<svg class="couches" viewBox="30 40 540 600" fill="none" aria-hidden="true">{b}</svg>'


def _d(x, y, r): return f'<circle class="d" cx="{x}" cy="{y}" r="{r}"/>'
def _o(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}"/>'
def _r(x, y, w, h, r=3): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
def _p(d): return f'<path d="{d}"/>'


# Pictogrammes des pages Expertises : trait de même épaisseur et disque bleu du logo (grille de 48).
PICTOS = {
    'portail': _p('M7 41h34M12 41V24M24 41V24M36 41V24M7 20 24 8l17 12z') + _d(24, 15.8, 2.8),
    'gestion': _p('M7 41h34M13 41V29M24 41V20M35 41V25') + _d(35, 13, 5),
    'mobile': _r(13, 5, 22, 38, 5) + _p('M21 12h6') + _d(24, 34.5, 3.6),
    'integration': _r(6, 6, 16, 16) + _r(26, 26, 16, 16) + _p('M30 14h4v4M18 34h-4v-4') + _d(34, 14, 5) + _d(14, 34, 5),
    'cadrer': _p('M7 16V7h9M32 7h9v9M41 32v9h-9M16 41H7v-9') + _d(24, 24, 6.5),
    'eprouver': _p('M39 21a16 16 0 1 1-10-12M16 24l7 7 12-14') + _d(38, 10, 4.5),
    'deployer': _p('M15 21 31 12M16 24h15M15 27l16 9') + _o(36, 10, 4.5) + _o(36, 24, 4.5) + _o(36, 38, 4.5) + _d(11, 24, 6),
    'transmettre': _p('M24 18c-4-3-10-4-17-3v24c7-1 13 0 17 3 4-3 10-4 17-3V15c-7-1-13 0-17 3zM24 18v24') + _d(24, 8, 4.5),
    'code': _p('M15 13 5 24l10 11M33 13l10 11-10 11') + _d(24, 24, 5),
    'infrastructure': _r(7, 7, 34, 14) + _r(7, 27, 34, 14) + _p('M25 14h9M25 34h9') + _d(15, 14, 3) + _d(15, 34, 3),
    'donnees': '<ellipse cx="24" cy="12" rx="15" ry="6"/>' + _p('M9 12v24c0 3.3 6.7 6 15 6s15-2.7 15-6V12M9 24c0 3.3 6.7 6 15 6s15-2.7 15-6') + _d(32, 34.5, 2.6),
    'ia': _p('M24 16v-5M24 32v5M16 24h-5M32 24h5') + _o(24, 7.5, 3.5) + _o(24, 40.5, 3.5) + _o(7.5, 24, 3.5) + _o(40.5, 24, 3.5) + _d(24, 24, 7),
    'securite': _p('M24 5l16 6v12c0 9-6 16-16 20C14 39 8 32 8 23V11zM24 25v7') + _d(24, 20.5, 5),
    'hebergement': _p('M14 38a9 9 0 0 1-1.5-17.9A12.5 12.5 0 0 1 36.6 18 10 10 0 0 1 35 38z') + _d(24, 28, 4.6),
    'domaine': _o(24, 24, 18) + '<ellipse cx="24" cy="24" rx="7.5" ry="18"/>' + _p('M6 24h36') + _d(37, 11, 5.5),
    'messagerie': _r(5, 12, 36, 27, 4) + _p('M7 16l16 13 16-13') + _d(40, 11, 5.5),
    'assistance': _p('M9 27v-4a15 15 0 0 1 30 0v4M39 36c0 4-4 6-9 6') + _r(5, 25, 8, 12) + _r(35, 25, 8, 12) + _d(26, 42, 4),
    'direction': _o(24, 24, 18) + _p('M33 15l-5.5 12.500L15 33l5.500-12.500z') + _d(24, 24, 3.2),
    'pme': _r(5, 15, 38, 26, 4) + _p('M16 15v-3a5 5 0 0 1 5-5h6a5 5 0 0 1 5 5v3M5 27h38') + _d(24, 27, 4.5),
    'connectee': _r(9, 9, 30, 22) + _p('M4 40h40') + _d(24, 20, 5),
    'start': _r(5, 8, 38, 32, 4) + _p('M5 18h38M13 26h13M13 32h21') + _d(12, 13, 2.6),
    'business': _p('M6 38 18 25l8 7 9-11') + _p('M6 8v34h36') + _d(38, 14, 5.5),
    'premium': _o(22, 16, 8) + _p('M6 41v-1a16 16 0 0 1 32 0v1') + _d(39, 11, 5),
    'e-commerce': _p('M4 8h6l6 23h20l6-16H12') + _d(19, 40, 4) + _d(33, 40, 4),
    'platform': _r(7, 7, 14, 14) + _r(27, 7, 14, 14) + _r(7, 27, 14, 14) + _d(34, 34, 8),
}


def picto(nom): return f'<svg class="picto" viewBox="0 0 48 48" aria-hidden="true">{PICTOS[nom]}</svg>'


def create_all():
    for f in (stakk, gestia, auralis, echo, voiceiq, skatta, socle, equipe, mur, serveurs, ecrans):
        f()
