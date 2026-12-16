# CRGG Radar – a szótár új fogalmainak oldalai és a /szotar/ lista (ábécérend + kereső).
# Futtatás a tároló gyökeréből:  python3 eszkozok/szotar.py
# A régi, kézzel írt fogalomoldalakat (pl. /szotar/balna/) nem módosítja, csak a listába veszi őket.
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from szotar_fogalmak import FOGALMAK  # noqa: E402

GYOKER = sys.argv[1] if len(sys.argv) > 1 else '.'
SZ = os.path.join(GYOKER, 'szotar')
e = html.escape
MINTA_OLDAL = os.path.join(SZ, 'balna', 'index.html')  # ennek a fejét és stílusát vesszük át


def magyar_kulcs(nev):
    t = nev.lower()
    return (t.translate(str.maketrans('áéíóöőúüű', 'aeiooouuu')), t)


def regi_fogalmak():
    """A lista kézzel írt elemei (slug, név, rövid), az index.html-ből."""
    h = open(os.path.join(SZ, 'index.html'), encoding='utf-8').read()
    uj = {f[0] for f in FOGALMAK}
    ki = []
    for slug, nev, rovid in re.findall(r'<li[^>]*><a href="([^"/]+)/">([^<]+)</a><br><span class="m">([^<]*)</span></li>', h):
        if slug not in uj:
            ki.append((slug, html.unescape(nev), html.unescape(rovid)))
    return ki


def oldal(f, nevek):
    slug, nev, rovid, bekezdesek, kapcs, link = f
    minta = open(MINTA_OLDAL, encoding='utf-8').read()
    fej = minta[:minta.index('<title>')]
    stilus = minta[minta.index('<style>'):minta.index('</head>')]
    test_eleje = minta[minta.index('<body>'):minta.index('<main>')]
    lab = minta[minta.index('<footer>'):]
    cim = f'Mit jelent: {nev}? Kripto szótár | CRGG Radar'
    leiras = f'{nev}: {rovid}'
    url = f'https://crggradar.hu/szotar/{slug}/'
    ld = {'@context': 'https://schema.org', '@type': 'DefinedTerm', 'name': nev, 'description': rovid, 'url': url, 'inLanguage': 'hu-HU',
          'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': 'CRGG Radar kripto szótár', 'url': 'https://crggradar.hu/szotar/'}}
    o = [fej,
         f'<title>{e(cim)}</title>\n<meta name="description" content="{e(leiras)}">\n<meta name="theme-color" content="#07100d">\n'
         f'<link rel="canonical" href="{url}">\n<meta property="og:site_name" content="CRGG Radar">\n<meta property="og:locale" content="hu_HU">\n'
         f'<meta property="og:type" content="article">\n<meta property="og:title" content="{e(cim)}">\n<meta property="og:description" content="{e(leiras)}">\n'
         f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="https://crggradar.hu/og-kep.jpg">\n'
         '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="https://crggradar.hu/og-kep.jpg">\n'
         '<link rel="icon" type="image/svg+xml" href="../../ikon.svg">\n<link rel="icon" type="image/png" sizes="192x192" href="../../ikon-192.png">\n'
         '<link rel="apple-touch-icon" sizes="180x180" href="../../ikon-180.png">\n<link rel="stylesheet" href="../../fonts/fonts.css">\n'
         f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n',
         stilus, '</head>\n', test_eleje,
         f'<main><p class="m"><a href="../">Kripto szótár</a></p><h1>{e(nev)}</h1>'
         f'<div class="p"><p style="margin:0;font-size:17px"><b>{e(rovid)}</b></p></div>']
    o += [f'<p>{b}</p>' for b in bekezdesek]
    if link:
        o.append(f'<p><a href="{link[1]}">{e(link[0])} →</a></p>')
    if kapcs:
        o.append('<h2>Kapcsolódó fogalmak</h2><p>' + ' · '.join(f'<a href="../{k}/">{e(nevek[k])}</a>' for k in kapcs) + '</p>')
    o.append('<p class="m" style="margin-top:28px">Oktatási célú tartalom, nem befektetési tanács.</p></main>')
    o.append(lab)
    return ''.join(o)


def lista(elemek):
    p = os.path.join(SZ, 'index.html')
    h = open(p, encoding='utf-8').read()
    lis = ''.join(f'<li><a href="{s}/">{e(n)}</a><br><span class="m">{e(r)}</span></li>' for s, n, r in elemek)
    h = re.sub(r'<ul class="l"[^>]*>.*?</ul>', lambda _: '<ul class="l" id="lista">' + lis + '</ul>', h, count=1, flags=re.S)
    if 'id="kereso"' not in h:
        h = h.replace('<ul class="l" id="lista">',
                      '<div class="ker" id="ker" hidden><label for="kereso" class="m">Keresés a szótárban</label>'
                      '<input id="kereso" type="search" placeholder="pl. likvidáció, tárca, ETF…" autocomplete="off">'
                      '<p class="m" id="nincs" hidden>Nincs ilyen fogalom. Kérdezd meg a <a href="https://t.me/CRGGRADAR" target="_blank" rel="noopener">Telegram-csoportban</a>!</p></div>'
                      '<ul class="l" id="lista">', 1)
        h = h.replace('</style>', '.ker{margin:18px 0 6px}.ker label{display:block;margin-bottom:6px}'
                      '#kereso{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:11px 14px;border-radius:12px;'
                      'border:1px solid var(--line);background:var(--panel);color:var(--fg)}#kereso:focus{outline:2px solid var(--neon);outline-offset:1px}\n</style>', 1)
        h = h.replace("script-src 'none'", "script-src 'self'", 1)
        h = h.replace('</body>', '<script src="kereso.js" defer></script>\n</body>', 1)
    # leírás és számláló a fogalmak számával
    h = re.sub(r'<p class="m">A legfontosabb kriptós fogalmak[^<]*</p>',
               f'<p class="m">A legfontosabb kriptós fogalmak érthetően, magyarul. {len(elemek)} fogalom, ábécérendben.</p>', h, count=1)
    open(p, 'w', encoding='utf-8').write(h)


def csak_lista(gyoker):
    """Csak a /szotar/ listát építi újra (közzétételkor, az utofeldolgozas.py hívja).
    A reggeli adatfrissítés a régi, 14 fogalmas listát írja vissza a tárolóba, ezért a kiküldött másolatban mindig
    visszatesszük az összes olyan fogalmat, amelynek van oldala, a keresővel együtt. Visszaadja a fogalmak számát."""
    global SZ
    SZ = os.path.join(gyoker, 'szotar')
    regi = regi_fogalmak()
    uj = [(f[0], f[1], f[2]) for f in FOGALMAK if os.path.isfile(os.path.join(SZ, f[0], 'index.html'))]
    elemek = sorted(regi + uj, key=lambda x: magyar_kulcs(x[1]))
    if not regi or not uj:
        raise ValueError('a szótárlista szerkezete megváltozott')
    lista(elemek)
    return len(elemek)


def main():
    regi = regi_fogalmak()
    nevek = {s: n for s, n, _ in regi}
    nevek.update({f[0]: f[1] for f in FOGALMAK})
    for f in FOGALMAK:
        for k in f[4]:
            assert k in nevek, f'{f[0]}: ismeretlen kapcsolódó fogalom: {k}'
        assert not os.path.exists(os.path.join(SZ, f[0], 'index.html')) or 'Mit jelent' in open(os.path.join(SZ, f[0], 'index.html'), encoding='utf-8').read()
        os.makedirs(os.path.join(SZ, f[0]), exist_ok=True)
        open(os.path.join(SZ, f[0], 'index.html'), 'w', encoding='utf-8').write(oldal(f, nevek))
    elemek = sorted(regi + [(f[0], f[1], f[2]) for f in FOGALMAK], key=lambda x: magyar_kulcs(x[1]))
    lista(elemek)
    print(f'Szótár: {len(FOGALMAK)} új oldal, összesen {len(elemek)} fogalom a listában')


if __name__ == '__main__':
    main()
