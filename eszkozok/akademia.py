# CRGG Akadémia – az /akademia/ oldalak építése az akademia_leckek.py tartalmából.
# Futtatás a tároló gyökeréből:  python3 eszkozok/akademia.py
# Kézzel futtatandó, ha a leckék szövege vagy a menü változik; a kimenetet (akademia/) commitolni kell.
# Csak a Python standard könyvtárát használja.
import hashlib, html, json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akademia_abrak  # noqa: E402
import elo_szamok  # noqa: E402
import fejlec  # noqa: E402
from akademia_leckek import ELLENORIZVE, ELLENORIZVE_ALAP, FORRASOK, LECKEK, SZINTEK, ZARO_KERDESEK  # noqa: E402

GYOKER = sys.argv[1] if len(sys.argv) > 1 else '.'
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'none'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests")
e = html.escape


def _v(ut):
    # verziószám a fájl tartalmából, hogy módosítás után a böngésző ne a régi, gyorsítótárazott példányt használja
    try:
        with open(os.path.join(GYOKER, ut.lstrip('/')), 'rb') as f:
            return ut + '?v=' + hashlib.sha256(f.read()).hexdigest()[:10]
    except OSError:
        return ut


def fej(cim, leiras, url, extra=''):
    return f'''<!doctype html>
<html lang="hu">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(cim)}</title>
<meta name="description" content="{e(leiras)}">
<meta name="theme-color" content="#07100d">
<link rel="canonical" href="https://crggradar.hu{url}">
<meta property="og:site_name" content="CRGG Radar">
<meta property="og:locale" content="hu_HU">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(cim)}">
<meta property="og:description" content="{e(leiras)}">
<meta property="og:url" content="https://crggradar.hu{url}">
<meta property="og:image" content="https://crggradar.hu/og-kep.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://crggradar.hu/og-kep.jpg">
<link rel="icon" type="image/svg+xml" href="/ikon.svg">
<link rel="icon" type="image/png" sizes="192x192" href="/ikon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/ikon-180.png">
<link rel="stylesheet" href="/fonts/fonts.css">
<link rel="stylesheet" href="{_v(fejlec.FEJLEC_CSS)}">
<link rel="stylesheet" href="{_v("/akademia/akademia.css")}">
{extra}</head>
<body>
{fejlec.fejlec_html('Akadémia')}
<div class="w">
'''


def lab(szkript=None):
    plusz = f'<script src="{_v(szkript)}" defer></script>\n' if szkript else ''
    return f'''<footer>{fejlec.lablec_html()}<p>Tájékoztató és oktatási tartalom, nem befektetési tanács. A kriptoeszközök árfolyama erősen ingadozik, a befektetett összeg el is veszhet. <a href="/#jogi">Jogi nyilatkozat</a> · <a href="mailto:info@crggradar.hu">info@crggradar.hu</a></p></footer>
</div>
<script src="{_v("/akademia/akademia.js")}" defer></script>
{plusz}</body>
</html>
'''


HONAPOK = ('január', 'február', 'március', 'április', 'május', 'június', 'július', 'augusztus', 'szeptember', 'október', 'november', 'december')


def ellenorizve(slug):
    return ELLENORIZVE.get(slug, ELLENORIZVE_ALAP)


def forras_sor(slug):
    ev, ho, nap = ellenorizve(slug).split('-')
    f = FORRASOK[slug]
    return (f'<p class="forr"><b>Utoljára ellenőrizve: {ev}. {HONAPOK[int(ho) - 1]} {int(nap)}.</b><br>{"Források" if len(f) > 1 else "Forrás"}: '
            + ' · '.join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a>' for n, u in f) + '</p>\n')


def szint_nev(n):
    return f'{n}. szint: {SZINTEK[n][0]}'


def morzsa(L):
    elemek = [('CRGG Akadémia', '/akademia/'), (szint_nev(L['szint']), f'/akademia/#szint-{L["szint"]}'), (L['cim'], f'/akademia/{L["slug"]}/')]
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': 'https://crggradar.hu' + u} for i, (n, u) in enumerate(elemek)]}


def lecke_oldal(i, L):
    n = len(LECKEK)
    elozo = LECKEK[i - 1] if i > 0 else None
    kov = LECKEK[i + 1] if i + 1 < n else None
    url = f'/akademia/{L["slug"]}/'
    leiras = f'CRGG Akadémia, {szint_nev(L["szint"])}. ' + L['tanulsz'][0][0].upper() + L['tanulsz'][0][1:] + ', ' + ', '.join(L['tanulsz'][1:]) + '.'
    ld = {'@context': 'https://schema.org', '@type': 'LearningResource', 'name': L['cim'], 'inLanguage': 'hu',
          'educationalLevel': SZINTEK[L['szint']][1], 'timeRequired': f'PT{L["perc"]}M', 'isAccessibleForFree': True, 'dateModified': ellenorizve(L['slug']),
          'url': 'https://crggradar.hu' + url,
          'isPartOf': {'@type': 'Course', 'name': 'CRGG Akadémia', 'url': 'https://crggradar.hu/akademia/'}}
    o = [fej(f'{L["cim"]} | CRGG Akadémia', leiras, url,
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
             f'<script type="application/ld+json">{json.dumps(morzsa(L), ensure_ascii=False)}</script>\n')]
    o.append(f'<nav class="bc" aria-label="Morzsamenü"><a href="/akademia/">Akadémia</a> › '
             f'<a href="/akademia/#szint-{L["szint"]}">{e(szint_nev(L["szint"]))}</a> › <span>{e(L["cim"])}</span></nav>\n')
    o.append(f'<main class="lecke" data-lecke="{L["slug"]}">\n<p class="meta"><span class="szint s{L["szint"]}">{L["szint"]}. szint</span> '
             f'{L["perc"]} perc kvízzel együtt · {i + 1}/{n}. lecke <span class="kesz-jel" hidden>✓ Elvégezve</span></p>\n'
             f'<h1>{e(L["cim"])}</h1>\n')
    o.append('<div class="tanulsz"><b>Ebben a leckében megtanulod:</b><ul>' + ''.join(f'<li>{e(t)}</li>' for t in L['tanulsz']) + '</ul></div>\n')
    o.append(akademia_abrak.beszur(L['slug'], L['torzs'].strip()) + '\n')
    if L.get('elo'):
        szoveg, href, cim = L['elo']
        o.append(f'<div class="elo"><div class="elo-c"><span class="pont" aria-hidden="true"></span>Nézd meg élőben</div>'
                 + (elo_szamok.HELY.format(L['slug']) if L['slug'] in elo_szamok.LECKE else '') +
                 f'<p>{e(szoveg)}</p><a class="gomb" href="{href}">{e(cim)}{" a főoldalon" if href.startswith("/#") else ""} →</a></div>\n')
    if L.get('tovabb'):
        o.append('<h2>Olvass tovább</h2><ul class="tovabb">' + ''.join(f'<li><a href="{h}">{e(c)}</a></li>' for c, h in L['tovabb']) + '</ul>\n')
    # mini kvíz: JavaScript nélkül a „Megoldás” lenyitható, szkripttel a válaszok kattinthatók
    o.append('<section class="kviz" aria-labelledby="kviz-c"><h2 id="kviz-c">Mini kvíz</h2><p class="m">Három kérdés, hogy lásd, mi maradt meg. Ha mindre jól válaszolsz, a lecke elvégzettnek számít.</p>\n')
    for k, (kerdes, valaszok, jo, magyar) in enumerate(L['kviz']):
        # a válaszok sorrendje leckénként és kérdésenként rögzítetten összekeverve, hogy a helyes ne mindig az első legyen
        sorrend = list(range(len(valaszok)))
        random.Random(f'{L["slug"]}-{k}').shuffle(sorrend)
        jo = sorrend.index(jo)
        valaszok = [valaszok[j] for j in sorrend]
        gombok = ''.join(f'<button type="button" class="v" data-i="{j}">{e(v)}</button>' for j, v in enumerate(valaszok))
        o.append(f'<div class="kq" data-jo="{jo}"><p class="kk"><b>{k + 1}.</b> {e(kerdes)}</p><div class="vv">{gombok}</div>'
                 f'<p class="vissza" aria-live="polite"></p>'
                 f'<details><summary>Megoldás</summary><p><b>{e(valaszok[jo])}</b>. <span class="mg">{e(magyar)}</span></p></details></div>\n')
    o.append('<p class="kviz-eredmeny" aria-live="polite"></p></section>\n')
    if L.get('szotar'):
        o.append('<h2>Kapcsolódó fogalmak a Szótárból</h2><p class="cimkek">' +
                 ''.join(f'<a href="/szotar/{s}/">{e(c)}</a>' for c, s in L['szotar']) + '</p>\n')
    o.append(f'<div class="kerdezz"><div><b>Kérdésed van a leckéhez?</b><br>Tedd fel a CRGG Radar Telegram-csoportjában, ott mások is segítenek. '
             f'Az adminok soha nem írnak elsőként privátban, és nem kérnek pénzt vagy helyreállító kódot.</div>'
             f'<a class="gomb tg" href="{fejlec.TELEGRAM}" target="_blank" rel="noopener">{fejlec.TG_IKON} Kérdezz a csoportban</a></div>\n')
    o.append('<div class="lepes">')
    o.append(f'<a class="elozo" href="/akademia/{elozo["slug"]}/">← {e(elozo["cim"])}</a>' if elozo else '<a class="elozo" href="/akademia/">← Akadémia</a>')
    o.append('<button type="button" class="gomb kesz" hidden>Késznek jelölöm</button>')
    if not kov or kov['szint'] != L['szint']:
        o.append(f'<a class="kov gomb" href="/akademia/szintzaro-{L["szint"]}/">Következő: {"az" if L["szint"] == 1 else "a"} {L["szint"]}. szint záró kvíze →</a>')
    else:
        o.append(f'<a class="kov gomb" href="/akademia/{kov["slug"]}/">Következő lecke: {e(kov["cim"])} →</a>')
    o.append('</div>\n')
    o.append(forras_sor(L['slug']))
    o.append('<p class="figy">Ez a lecke oktatási célú, nem befektetési tanács. A kriptoeszközök kockázatosak, csak olyan pénzt tegyél beléjük, amelynek az elvesztését is elbírod.</p>\n</main>\n')
    o.append(lab(L.get('szkript')))
    return ''.join(o)


def kozpont():
    n = len(LECKEK)
    ld = {'@context': 'https://schema.org', '@type': 'Course', 'name': 'CRGG Akadémia', 'inLanguage': 'hu',
          'description': 'Ingyenes, magyar nyelvű kriptós tananyag négy szinten, a CRGG Radar élő piaci adataival.',
          'provider': {'@type': 'Organization', 'name': 'CRGG Radar', 'url': 'https://crggradar.hu/'},
          'isAccessibleForFree': True, 'url': 'https://crggradar.hu/akademia/',
          'hasPart': [{'@type': 'LearningResource', 'name': L['cim'], 'url': f'https://crggradar.hu/akademia/{L["slug"]}/'} for L in LECKEK]}
    o = [fej('CRGG Akadémia – ingyenes kripto tananyag magyarul, 4 szinten | CRGG Radar',
             'Tanulj az élő piacból: ingyenes, magyar nyelvű kripto tananyag négy szinten, kezdőtől a piacolvasásig, mini kvízekkel és haladáskövetéssel, regisztráció nélkül.',
             '/akademia/', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')]
    o.append(f'''<main class="kp">
<p class="eyebrow">CRGG Akadémia</p>
<h1>Tanulj az élő piacból</h1>
<p class="lead">Ingyenes, magyar nyelvű kriptós tananyag négy szinten. A leckék 2–5 percesek, a végükön rövid kvíz van, és ahol lehet, a CRGG Radar főoldalának friss adatai. Nem kell regisztrálnod: a haladásodat csak a saját böngésződ jegyzi meg.</p>
<div class="halad" hidden><div class="halad-s"><span class="halad-t">0/{n} lecke elvégezve</span><a class="halad-tov gomb" href="/akademia/{LECKEK[0]["slug"]}/">Kezdés →</a></div><div class="sav" role="progressbar" aria-label="Haladás az Akadémián" aria-valuemin="0" aria-valuemax="{n}" aria-valuenow="0"><i></i></div></div>
<div class="jelvenyek" aria-label="Jelvényeid">{''.join(f'<a class="jv" data-szint="{sz}" href="/akademia/szintzaro-{sz}/"><img src="/akademia/jelveny/szint-{sz}.png" alt="" width="120" height="63" loading="lazy"><span>{sz}. szint: {e(SZINTEK[sz][0])}</span><em>Még nincs meg</em></a>' for sz in SZINTEK)}</div>
<section class="honnan" aria-labelledby="honnan-c">
<h2 id="honnan-c">Hol kezdjem?</h2>
<div class="valaszt">
<a href="#szint-1"><b>Most ismerkedem a kriptóval</b><span>Kezdd az 1. szinttel: Alapok</span></a>
<a href="#szint-2"><b>Van már kriptóm, értem az alapokat</b><span>Ugorj a 2. szintre: Haladó</span></a>
<a href="#szint-3"><b>A főoldal grafikonjait és adatait akarom érteni</b><span>Irány a 3. szint: Piacolvasás</span></a>
<a href="#szint-4"><b>Ki akarom próbálni, mielőtt pénzt kockáztatok</b><span>Gyakorolj a 4. szinten: Gyakorlat</span></a>
</div>
<p class="m">Nem vagy biztos benne? Töltsd ki a <a href="/kviz/">10 kérdéses kvízt</a>: ha 7 alatt teljesítesz, az 1. szinttel érdemes kezdeni.</p>
</section>
''')
    for sz in SZINTEK:
        nev, _, leiras = SZINTEK[sz]
        lista = [L for L in LECKEK if L['szint'] == sz]
        o.append(f'<section class="szint-k s{sz}" id="szint-{sz}" data-szint="{sz}"><div class="szint-f"><span class="szint s{sz}">{sz}. szint</span>'
                 f'<h2>{e(nev)}</h2><span class="szint-db" data-db="{len(lista)}">{len(lista)} lecke</span></div><p class="m">{e(leiras)}</p><ol class="leckek">')
        for L in lista:
            o.append(f'<li data-lecke="{L["slug"]}"><a href="/akademia/{L["slug"]}/"><span class="pipa" aria-hidden="true"></span>'
                     f'<span class="lc">{e(L["cim"])}</span><span class="perc">{L["perc"]} perc</span></a></li>')
        o.append(f'<li class="zaro" data-zaro="{sz}"><a href="/akademia/szintzaro-{sz}/"><span class="pipa" aria-hidden="true"></span>'
                 f'<span class="lc"><b>Szintzáró kvíz</b>, jelvénnyel</span><span class="perc">8 kérdés</span></a></li>')
        o.append('</ol></section>\n')
    o.append('''<section class="gyak" aria-labelledby="gyak-c">
<h2 id="gyak-c">Gyakorolj és olvass tovább</h2>
<div class="racs">
<a href="/tanulj/"><b>Tanulj</b><span>Kezdőknek, tévhitek és tények, RWA, gyereknek: interaktív oldal ártörténettel és kalkulátorral.</span></a>
<a href="/utmutato/"><b>Útmutatók</b><span>Gyakorlati leírások: hardvertárca, adózás, tőkeáttétel és likvidáció.</span></a>
<a href="/szotar/"><b>Szótár</b><span>A fontos kriptós fogalmak röviden, érthetően.</span></a>
<a href="/kviz/"><b>Kvíz</b><span>10 véletlen kérdés: mennyit tudsz a kriptóról?</span></a>
</div>
</section>
''')
    o.append(f'''<section class="kozosseg">
<div><h2>Csatlakozz a közösséghez</h2><p>A CRGG Radar Telegram-csoportjában kérdezhetsz a leckékről, és értesülsz az új tartalmakról. A csoportban nincs „jelzés” és nincs befektetési tanács. <b>Az adminok soha nem írnak elsőként privátban, és soha nem kérnek pénzt vagy helyreállító kódot.</b> Aki mégis ezt teszi, az csaló.</p></div>
<a class="gomb tg" href="{fejlec.TELEGRAM}" target="_blank" rel="noopener">{fejlec.TG_IKON} Csatlakozom a Telegram-csoporthoz</a>
</section>
<p class="figy">Az Akadémia oktatási tartalom, nem befektetési tanács. A kriptoeszközök kockázatosak, a befektetett összeg el is veszhet.</p>
</main>
''')
    o.append(lab())
    return ''.join(o)


ATMENO = 6  # ennyi helyes válasz kell a 8-ból


def tg_megosztas(sz):
    from urllib.parse import urlencode
    return 'https://t.me/share/url?' + urlencode({'url': f'https://crggradar.hu/akademia/jelveny/{sz}/',
                                                  'text': f'Teljesítettem a CRGG Akadémia {sz}. szintjét! Te mennyit tudsz a kriptóról?'})


def szintzaro_oldal(sz):
    nev = SZINTEK[sz][0]
    lista = [L for L in LECKEK if L['szint'] == sz]
    kovetkezo = next((L for L in LECKEK if L['szint'] == sz + 1), None)
    kerdesek = [{'q': q, 'a': v, 'j': j, 'm': m, 'l': L['slug'], 'c': L['cim']} for L in lista for (q, v, j, m) in L['kviz']]
    cimek = {L['slug']: L['cim'] for L in lista}
    kerdesek += [{'q': q, 'a': v, 'j': 0, 'm': m, 'l': s, 'c': cimek[s], 'u': 1} for (s, q, v, m) in ZARO_KERDESEK if s in cimek]  # u: új, a leckékben nem szerepel
    url = f'/akademia/szintzaro-{sz}/'
    o = [fej(f'{sz}. szint záró kvíze: {nev} | CRGG Akadémia',
             f'Teszteld a tudásod: a CRGG Akadémia {sz}. szintjének ({nev}) záró kvíze. 8 kérdés, sikeres kitöltés után megosztható jelvénnyel.', url)]
    o.append(f'<nav class="bc" aria-label="Morzsamenü"><a href="/akademia/">Akadémia</a> › <a href="/akademia/#szint-{sz}">{e(szint_nev(sz))}</a> › <span>Szintzáró kvíz</span></nav>\n')
    o.append(f"""<main class="zaro" data-szint="{sz}" data-atmeno="{ATMENO}">
<p class="meta"><span class="szint s{sz}">{sz}. szint</span> 8 kérdés · kb. 3 perc</p>
<h1>{e(nev)}: szintzáró kvíz</h1>
<p class="lead">8 véletlen kérdés a szint {len(lista)} leckéjéből, a többségük a leckékben nem szerepelt. Ha legalább {ATMENO} jó, megkapod {"az" if sz == 1 else "a"} {sz}. szint jelvényét, amit letölthetsz és megoszthatsz.</p>
<noscript><p class="p">A kvízhez JavaScript szükséges. Gyakorló kérdéseket a leckék alján is találsz.</p></noscript>
<div id="zk" class="kviz" hidden></div>
<div id="ze" class="eredm" hidden>
<p class="eredm-c" aria-live="polite"></p>
<div class="siker" hidden>
<img class="jv-kep" src="/akademia/jelveny/szint-{sz}.png" alt="CRGG Akadémia {sz}. szint jelvény" width="1200" height="630">
<div class="gombok">
<a class="gomb" href="/akademia/jelveny/szint-{sz}.png" download="crgg-akademia-{sz}-szint.png">Kép letöltése</a>
<a class="gomb tg" href="{e(tg_megosztas(sz))}" target="_blank" rel="noopener">{fejlec.TG_IKON} Megosztom Telegramon</a>
<button type="button" class="gomb masik megoszt" hidden>Megosztás máshol</button>
</div>
<p class="m">A jelvényt csak a saját böngésződ jegyzi meg, nem gyűjtünk adatot.</p>
</div>
<div class="gombok">
<button type="button" class="gomb masik ujra">Új kérdésekkel újra</button>
{f'<a class="gomb kovsz" href="/akademia/{kovetkezo["slug"]}/">Tovább a {sz + 1}. szintre →</a>' if kovetkezo else '<a class="gomb kovsz" href="/akademia/">Vissza az Akadémiára →</a>'}
</div>
</div>
<script type="application/json" id="kerdesek">{json.dumps(kerdesek, ensure_ascii=False).replace('</', '<\\/')}</script>
<div class="kerdezz"><div><b>Elakadtál egy kérdésnél?</b><br>Kérdezd meg a CRGG Radar Telegram-csoportjában.</div><a class="gomb tg" href="{fejlec.TELEGRAM}" target="_blank" rel="noopener">{fejlec.TG_IKON} Kérdezz a csoportban</a></div>
<p class="figy">Oktatási célú kvíz, nem befektetési tanács.</p>
</main>
""")
    o.append(lab())
    return ''.join(o)


def jelveny_oldal(sz):
    nev = SZINTEK[sz][0]
    url = f'/akademia/jelveny/{sz}/'
    cim = f'Teljesítettem a CRGG Akadémia {sz}. szintjét: {nev}'
    kep = f'https://crggradar.hu/akademia/jelveny/szint-{sz}.png'
    o = [fej(cim, f'Ingyenes, magyar nyelvű kripto tananyag négy szinten. Próbáld ki te is {"az" if sz == 1 else "a"} {sz}. szint záró kvízét!', url,
             f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n')
         .replace('content="https://crggradar.hu/og-kep.jpg"', f'content="{kep}"')]
    o.append(f"""<main class="kp">
<p class="eyebrow">CRGG Akadémia jelvény</p>
<h1>{sz}. szint: {e(nev)}</h1>
<img class="jv-kep" src="/akademia/jelveny/szint-{sz}.png" alt="CRGG Akadémia {sz}. szint jelvény" width="1200" height="630">
<p class="lead">Ezt a jelvényt az kapja, aki a CRGG Akadémia {sz}. szintjének záró kvízén legalább {ATMENO} kérdésre jól válaszol a 8-ból. A tananyag ingyenes, magyar nyelvű, és nem kell hozzá regisztrálni.</p>
<div class="gombok"><a class="gomb" href="/akademia/szintzaro-{sz}/">Kipróbálom a kvízt →</a><a class="gomb masik" href="/akademia/">Az Akadémia leckéi</a></div>
</main>
""")
    o.append(lab())
    return ''.join(o)


def main():
    ki = os.path.join(GYOKER, 'akademia')
    os.makedirs(ki, exist_ok=True)
    sluggok = [L['slug'] for L in LECKEK]
    assert len(set(sluggok)) == len(sluggok), 'ismétlődő lecke-azonosító'
    for L in LECKEK:
        assert len(L['kviz']) == 3 and all(0 <= q[2] < len(q[1]) for q in L['kviz']), L['slug']
    with open(os.path.join(ki, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(kozpont())
    for i, L in enumerate(LECKEK):
        d = os.path.join(ki, L['slug'])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(lecke_oldal(i, L))
    for sz in SZINTEK:
        for ut, tart in ((f'szintzaro-{sz}', szintzaro_oldal(sz)), (os.path.join('jelveny', str(sz)), jelveny_oldal(sz))):
            os.makedirs(os.path.join(ki, ut), exist_ok=True)
            with open(os.path.join(ki, ut, 'index.html'), 'w', encoding='utf-8') as f:
                f.write(tart)
    print(f'Akadémia: 1 központi oldal + {len(LECKEK)} lecke + {len(SZINTEK)} szintzáró + {len(SZINTEK)} jelvényoldal elkészült')


if __name__ == '__main__':
    main()
