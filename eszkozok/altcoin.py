# CRGG Radar – altcoin-bemutató oldalak (/altcoinok/ és /altcoinok/<slug>/).
# Futtatás a tároló gyökeréből:  python3 eszkozok/altcoin.py
# A tartalom az eszkozok/altcoin_lista.py-ban van. A fejet, a stílust és a láblécet a szótár egyik oldalától veszi át,
# a közös menüt közzétételkor az utofeldolgozas.py teszi rá. A reggeli frissítés nem írja felül.
import html, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altcoin_lista import ALTCOINOK  # noqa: E402

GYOKER = sys.argv[1] if __name__ == '__main__' and len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MAPPA = 'altcoinok'
ALAP = 'https://crggradar.hu'
LECKE = '/akademia/altcoinok-stablecoinok-rwa/'
e = html.escape
EXTRA_CSS = ('.adat{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:14px 0}.adat dt{color:var(--muted,#9fb3a9)}.adat dd{margin:0}'
             '.lst{padding-left:20px}.lst li{margin:4px 0}\n</style>')


def minta():
    m = open(os.path.join(GYOKER, 'szotar', 'balna', 'index.html'), encoding='utf-8').read()
    return (m[:m.index('<title>')], m[m.index('<style>'):m.index('</head>')].replace('</style>', EXTRA_CSS, 1),
            m[m.index('<body>'):m.index('<main>')], m[m.index('<footer>'):])


def fej(cim, leiras, url, mely, ld):
    up = '../' * mely
    return (f'<title>{e(cim)}</title>\n<meta name="description" content="{e(leiras)}">\n<meta name="theme-color" content="#07100d">\n'
            f'<link rel="canonical" href="{url}">\n<meta property="og:site_name" content="CRGG Radar">\n<meta property="og:locale" content="hu_HU">\n'
            f'<meta property="og:type" content="article">\n<meta property="og:title" content="{e(cim)}">\n<meta property="og:description" content="{e(leiras)}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{ALAP}/og-kep.jpg">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="{ALAP}/og-kep.jpg">\n'
            f'<link rel="icon" type="image/svg+xml" href="{up}ikon.svg">\n<link rel="icon" type="image/png" sizes="192x192" href="{up}ikon-192.png">\n'
            f'<link rel="apple-touch-icon" sizes="180x180" href="{up}ikon-180.png">\n<link rel="stylesheet" href="{up}fonts/fonts.css">\n'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')


def teljes(a):
    return a['nev'] if a['nev'] == a['jel'] else f'{a["nev"]} ({a["jel"]})'


def url_of(a):
    return f'{ALAP}/{MAPPA}/{a["slug"]}/'


def oldal(a, elozo, kovetkezo):
    eleje, stilus, test, lab = minta()
    cim = f'{a["nev"]} ({a["jel"]}) – mi ez, mire jó, mik a kockázatai? | CRGG Radar'
    url = url_of(a)
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': f'{a["nev"]} ({a["jel"]}) bemutató', 'description': a['rovid'],
          'url': url, 'inLanguage': 'hu-HU', 'publisher': {'@type': 'Organization', 'name': 'CRGG Radar', 'url': ALAP + '/'}}
    o = [eleje, fej(cim, f'{a["nev"]} ({a["jel"]}): {a["rovid"]}', url, 2, ld), stilus, '</head>\n', test,
         f'<main><p class="m"><a href="../">Altcoin-bemutatók</a></p><h1>{e(teljes(a))}</h1>',
         f'<div class="p"><p style="margin:0;font-size:17px"><b>{e(a["rovid"])}</b></p>'
         f'<dl class="adat"><dt>Kategória</dt><dd>{e(a["kategoria"])}</dd><dt>Indulás</dt><dd>{e(a["indulas"])}</dd>'
         f'<dt>Alapító</dt><dd>{e(a["alapito"])}</dd></dl></div>',
         f'<h2>Mire jó?</h2><p>{e(a["mire"])}</p>',
         f'<h2>Hogyan működik?</h2><p>{e(a["hogyan"])}</p>',
         '<h2>Erősségek</h2><ul class="lst">' + ''.join(f'<li>{e(x)}</li>' for x in a['erossegek']) + '</ul>',
         '<h2>Kockázatok</h2><ul class="lst">' + ''.join(f'<li>{e(x)}</li>' for x in a['kockazatok']) + '</ul>',
         f'<h2>Érdekesség</h2><p>{e(a["erdekesseg"])}</p>',
         f'<p><a href="{LECKE}">Mi a különbség a bitcoin, az altcoinok és a stablecoinok között? →</a></p>',
         '<p class="m">'
         + (f'<a href="../{elozo["slug"]}/">‹ {e(elozo["nev"])}</a>' if elozo else '')
         + (' · ' if elozo and kovetkezo else '')
         + (f'<a href="../{kovetkezo["slug"]}/">{e(kovetkezo["nev"])} ›</a>' if kovetkezo else '') + '</p>',
         '<p class="m" style="margin-top:28px">Oktatási célú bemutató, nem befektetési tanács és nem vételi ajánlás. '
         'Minden kriptónak lehet teljes értékvesztése; csak olyan összeget tegyél bele, amelynek az elvesztését elbírod.</p></main>',
         lab]
    return ''.join(o)


def lista_oldal():
    eleje, stilus, test, lab = minta()
    cim = 'Altcoin-bemutatók – a legismertebb kriptók érthetően, magyarul | CRGG Radar'
    leiras = 'Mi a Solana, az XRP, a Chainlink vagy a TON? Rövid, érthető bemutatók: mire jó, hogyan működik, mik az erősségei és a kockázatai.'
    url = f'{ALAP}/{MAPPA}/'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Altcoin-bemutatók', 'description': leiras, 'url': url, 'inLanguage': 'hu-HU'}
    lis = ''.join(f'<li><a href="{a["slug"]}/">{e(teljes(a))}</a><br><span class="m">{e(a["rovid"])}</span></li>' for a in ALTCOINOK)
    return ''.join([eleje, fej(cim, leiras, url, 1, ld), stilus, '</head>\n', test,
                    '<main><h1>Altcoin-bemutatók</h1>',
                    f'<p class="m">A legismertebb kriptók röviden és érthetően: mire jók, hogyan működnek, mik az erősségeik és a kockázataik. '
                    f'{len(ALTCOINOK)} bemutató. Az újakat hetente kétszer a <a href="https://t.me/CRGGRADAR" target="_blank" rel="noopener">Telegram-csatornán</a> is bemutatjuk.</p>',
                    f'<ul class="l" id="lista">{lis}</ul>',
                    '<p class="m" style="margin-top:28px">Oktatási célú tartalom, nem befektetési tanács.</p></main>', lab])


def main():
    slugok = [a['slug'] for a in ALTCOINOK]
    assert len(set(slugok)) == len(slugok), 'ismétlődő slug'
    gy = os.path.join(GYOKER, MAPPA)
    for i, a in enumerate(ALTCOINOK):
        os.makedirs(os.path.join(gy, a['slug']), exist_ok=True)
        elozo = ALTCOINOK[i - 1] if i > 0 else None
        kov = ALTCOINOK[i + 1] if i + 1 < len(ALTCOINOK) else None
        open(os.path.join(gy, a['slug'], 'index.html'), 'w', encoding='utf-8').write(oldal(a, elozo, kov))
    open(os.path.join(gy, 'index.html'), 'w', encoding='utf-8').write(lista_oldal())
    print(f'Altcoin-bemutatók: {len(ALTCOINOK)} oldal + lista')


if __name__ == '__main__':
    main()
