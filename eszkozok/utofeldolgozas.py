# CRGG Radar – közzététel előtti utófeldolgozás (a pages.yml futtatja a _site mappán).
# A generált oldalak (főoldal, /tanulj/) a logót base64-ként többször is beágyazzák (egyenként ~88 KB).
# Ez a szkript a beágyazott SVG-ket külön fájlba (/kepek/<hash>.svg) teszi, és az oldalakban arra hivatkozik,
# így a böngésző egyszer tölti le és eltárolja. A tárolóban lévő fájlokat nem módosítja, csak a kiküldendő másolatot,
# ezért a reggeli újragenerálás után is működik. Csak a Python standard könyvtárát használja.
import base64, hashlib, json, os, re, sys

# A python3 -I kapcsoló miatt a szkript mappája nincs az import-útvonalon, ezért kézzel tesszük hozzá.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akademia_leckek  # noqa: E402  (a leckék és kvízkérdések)
import forint_oldalak  # noqa: E402  (forintos árfolyamoldalak számai)
import elo_szamok  # noqa: E402  (friss számok a leckékben)
import fejlec  # noqa: E402  (közös menü, eszkozok/fejlec.py)
import szotar  # noqa: E402  (a szótár listája, eszkozok/szotar.py)

GYOKER = sys.argv[1] if len(sys.argv) > 1 else '_site'
MIN_HOSSZ = 4000  # ennél kisebb beágyazott képet nem érdemes kiemelni
MINTA = re.compile(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]{%d,})' % MIN_HOSSZ)


# ---------- BTC-forgatókönyvek: friss szintek a napi adatokból ----------
# A sablonba fix szintek vannak beírva (70–83,5k), amelyek az ár elmozdulásával elavultak.
# Itt a napi SNAP 30 napos BTC-árfolyamából számolunk szinteket, és ezekre cseréljük a kártyákat,
# a grafikon vonalait és az „ár mutatót”. Ha a sablon szerkezete megváltozik és a minta nem illeszkedik,
# a csere egyszerűen elmarad (az oldal az eredeti formájában megy ki).

def k(v):
    s = f'{v / 1000:.1f}'.replace('.', ',')
    return (s[:-2] if s.endswith(',0') else s) + 'k'


def szintek(prices, px):
    het = prices[-28:] if len(prices) >= 28 else prices  # 6 órás pontok: 28 = 7 nap
    lo7, hi7, lo30, hi30 = min(het), max(het), min(prices), max(prices)
    atl7 = sum(het) / len(het)
    kerek = lambda v: round(v / 100) * 100
    # Esés: két támasz a mostani ár alatt
    s1 = kerek(lo7) if lo7 < px * 0.99 else kerek(px * 0.95)
    s2_mely = lo30 < s1 * 0.985
    s2 = kerek(lo30) if s2_mely else kerek(s1 * 0.95)
    s1_szoveg = 'a 7 napos mélypont közelében van' if lo7 < px * 0.99 else 'kb. 5%-kal a mostani ár alatt van'
    s2_szoveg = f'a 30 napos mélypont, {k(s2)}' if s2_mely else f'kb. 5%-kal lejjebb, {k(s2)}'
    # Alap: a 7 napos átlag sávja
    b = (kerek(atl7 * 0.9925), kerek(atl7 * 1.0075))
    # Pattanás: a 7 napos csúcs, fordulat: a 30 napos csúcs
    u1 = (kerek(hi7), kerek(hi7 * 1.01))
    u2 = (kerek(hi30 * 0.985), kerek(hi30))
    egybe = u1[1] > u2[0]  # a 7 napos csúcs egyben a 30 napos csúcs is
    if egybe:
        u2 = (kerek(hi7 * 1.04), kerek(hi7 * 1.05))
    u_szoveg = (f'a 30 napos csúcs ({k(u2[1])}) visszavétele pedig trendfordulót' if not egybe else
                f'ez egyben a 30 napos csúcs is; az e feletti {k(u2[0])}–{k(u2[1])} sáv tartása pedig trendfordulót')
    # A sorrendnek mindig érvényesnek kell lennie: esés < alap < pattanás < fordulat
    if not (s2 < s1 < b[0] < b[1] < u1[0] < u1[1] <= u2[0] < u2[1]):
        return None
    sc = [
        {'k': 'bear', 'lab': 'Esés', 'lv': f'{k(s1)} → {k(s2)}', 'lines': [s1, s2],
         'p': f'A {k(s1)} {s1_szoveg}; ha ez a támasz elesik, a következő megálló {s2_szoveg}.'},
        {'k': 'base', 'lab': 'Alap', 'lv': f'{k(b[0])}–{k(b[1])} (7 napos átlag)', 'band': list(b),
         'p': 'Visszatesztelés a 7 napos átlag sávjában. Itt dől el, hogy ellenállás vagy támasz lesz belőle.'},
        {'k': 'bull', 'lab': 'Pattanás', 'lv': f'{k(u1[0])}–{k(u1[1])}, majd {k(u2[0])}–{k(u2[1])}', 'band': list(u1), 'band2': list(u2),
         'p': f'A 7 napos csúcs ({k(u1[0])}) feletti zárás pattanást jelez, {u_szoveg}.'},
    ]
    return sc, (s2, s1, b, u1, u2)


def btc_forgatokonyv(h):
    m = re.search(r'const SNAP = (\{.*?\});\n', h)
    if not m:
        return h, False
    try:
        snap = json.loads(m.group(1))
        prices = [float(x) for x in snap['btc']['prices'] if x]
        px = next(float(c['currentPrice']) for c in snap['markets'] if c.get('id') == 'bitcoin')
    except Exception:
        return h, False
    if len(prices) < 20:
        return h, False
    r = szintek(prices, px)
    if not r:
        return h, False
    sc, (s2, s1, b, u1, u2) = r
    ki = h
    # 1) A forgatókönyv-kártyák
    ki = re.sub(r'const SCEN = \[.*?\n\];', 'const SCEN = ' + json.dumps(sc, ensure_ascii=False) + ';', ki, count=1, flags=re.S)
    # 2) A grafikon szintvonalai
    lv = json.dumps([
        {'v': u2[0], 'v2': u2[1], 'c': '@up', 't': f'{k(u2[0])}–{k(u2[1])}'},
        {'v': u1[0], 'v2': u1[1], 'c': '@up', 't': f'{k(u1[0])}–{k(u1[1])}'},
        {'v': b[0], 'v2': b[1], 'c': '@warn', 't': f'{k(b[0])}–{k(b[1])}'},
        {'v': s1, 'c': '@down', 't': k(s1)},
        {'v': s2, 'c': '@down', 't': k(s2)},
    ], ensure_ascii=False)
    lv = re.sub(r'"@(up|warn|down)"', r'\1', lv)
    ki = re.sub(r'levels:\[\s*\{v:82500.*?\{v:70000,c:down,t:"70k"\}\]', 'levels:' + lv, ki, count=1, flags=re.S)
    # 3) Az „ár mutató”: állapotszöveg és skála a mostani szintekből
    meter = ('function renderMeter(px){\n'
             f'  const L={json.dumps({"s2": s2, "s1": s1, "b0": b[0], "b1": b[1], "u0": u1[0], "u2": u2[0]})};\n'
             '  const lo=L.s2*0.98,hi=L.u2*1.02,pos=v=>Math.max(0,Math.min(100,(v-lo)/(hi-lo)*100));\n'
             '  const f=v=>{const s=(v/1000).toFixed(1).replace(".",",");return (s.endsWith(",0")?s.slice(0,-2):s)+"k"};\n'
             '  let st,c;\n'
             '  if(px<L.s2){st="Esés: a "+f(L.s2)+" alatt is";c="var(--down)"}\n'
             '  else if(px<L.s1){st="Esés aktív: a "+f(L.s1)+" támasz elesett";c="var(--down)"}\n'
             '  else if(px<L.b0){st="Döntési sáv: a támasz felett, de a 7 napos átlag alatt";c="var(--warn)"}\n'
             '  else if(px<=L.b1){st="Alap forgatókönyv: az ár a 7 napos átlagot teszteli";c="var(--warn)"}\n'
             '  else if(px<L.u0){st="Az átlag felett, a 7 napos csúcs előtt";c="var(--up)"}\n'
             '  else if(px<L.u2){st="Pattanás: a 7 napos csúcs ("+f(L.u0)+") felett";c="var(--up)"}\n'
             '  else {st="Fordulat: a "+f(L.u2)+" feletti tartomány";c="var(--up)"}\n'
             '  const ticks=[L.s2,L.s1,(L.b0+L.b1)/2,L.u0,L.u2].filter((v,i,a)=>i===a.length-1||pos(a[i+1])-pos(v)>=8);\n'
             '  $("meter").innerHTML=`<div class="row"><span style="color:var(--dim)">Hol tart most az ár?</span><b style="color:${c}">${st}</b></div>\n'
             '   <div class="track" aria-label="BTC ár a forgatókönyv-szintek között"><span class="mk" style="left:${pos(px)}%"></span>${ticks.map(v=>`<span class="tk" style="left:${pos(v)}%">${f(v)}</span>`).join("")}</div>`;\n'
             '}\n')
    ki = re.sub(r'function renderMeter\(px\)\{\n.*?\n\}\n', lambda _: meter, ki, count=1, flags=re.S)
    return ki, ki != h


# ---------- Külső szövegek escapelése ott, ahol a sablon kihagyta ----------
ESC_CSERE = [
    ('const alink=a=>`<a href="https://hypurrscan.io/address/${a}" target="_blank" rel="noopener">${short(a)}</a>`;',
     'const alink=a=>`<a href="https://hypurrscan.io/address/${encodeURIComponent(a||"")}" target="_blank" rel="noopener">${esc(short(a))}</a>`;'),
    ('const tierHu=t=>(TIER_HU[t]||[t])[0];', 'const tierHu=t=>esc((TIER_HU[t]||[t])[0]);'),
    ('${DIR_HU[b.direction]||b.direction||"–"}', '${esc(DIR_HU[b.direction]||b.direction||"–")}'),
    ('${DIR_HU[s.direction]||s.direction||"–"}', '${esc(DIR_HU[s.direction]||s.direction||"–")}'),
    ('${DIR_HU[x.direction]||x.direction||""}', '${esc(DIR_HU[x.direction]||x.direction||"")}'),
]


def escapeles(h):
    if 'function esc(' not in h:
        return h
    for a, b in ESC_CSERE:
        h = h.replace(a, b)
    return h


# ---------- Élő árfolyamok és TOP 20 ----------
# Csak a főoldalba: beilleszti az /elo/elo.js-t, és a CSP-ben engedi a CoinGecko API-t.
ELO_SCRIPT = '<script src="/elo/elo.js" defer></script>'
CSP_REGI = "connect-src 'self'"
CSP_UJ = "connect-src 'self' https://api.coingecko.com"


def elo_arfolyam(h):
    if 'const SNAP = ' not in h or 'id="tok-body"' not in h or ELO_SCRIPT in h:
        return h, False
    if CSP_REGI + ';' not in h or h.count('</body>') != 1:
        return h, False
    h = h.replace(CSP_REGI + ';', CSP_UJ + ';', 1)
    # verziószám a fájl tartalmából, hogy módosítás után a böngésző ne a régi, gyorsítótárazott példányt használja
    try:
        with open(os.path.join(GYOKER, 'elo', 'elo.js'), 'rb') as f:
            verzio = hashlib.sha256(f.read()).hexdigest()[:10]
    except OSError:
        return h, False
    return h.replace('</body>', ELO_SCRIPT.replace('elo.js"', 'elo.js?v=' + verzio + '"') + '\n</body>', 1), True


# ---------- Egységes fejléc minden oldalon ----------
# A főoldal és a /tanulj/ 17–20 pontos menüt, a többi oldal egy egyszerű 5 pontosat használ. Itt mindet
# a közös, 5 csoportos fejlécre cseréljük (eszkozok/fejlec.py), és betöltjük a /kozos/fejlec.css-t.
# A főoldal élő/pillanatkép jelzőjét (id="status") átvisszük az új fejlécbe, mert a szkript írja.
STATUS_MINTA = re.compile(r'<span class="status"[^>]*>(?:\s*<span[^>]*>[^<]*</span>)*\s*</span>')
AKTIV = [('akademia/', 'Akadémia'), ('altcoinok/', 'Akadémia'), ('biztonsag/', 'Biztonság'), ('tanulj/', 'Akadémia'), ('utmutato/', 'Akadémia'), ('szotar/', 'Akadémia'),
         ('kviz/', 'Akadémia'), ('napi/', 'Elemzések'), ('intelligence/', 'Elemzések'), ('szabalyozas/', 'Szabályozás'), ('-arfolyam-forint/', 'Eszközök'), ('/ado/', 'Eszközök'), ('/dca/', 'Eszközök')]
AKADEMIA_CSIK = [('tanulj/', 'Kezdőknek'), ('utmutato/', 'Útmutatók'), ('szotar/', 'Szótár'), ('kviz/', 'Kvíz')]


def _css_verzio():
    try:
        with open(os.path.join(GYOKER, 'kozos', 'fejlec.css'), 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()[:10]
    except OSError:
        return None


def egyseges_fejlec(h, rel):
    if 'class="cgf"' in h:  # már az új fejléc van rajta (pl. az Akadémia oldalai)
        return h, False
    if h.count('<header') != 1 or h.count('</header>') != 1 or '</head>' not in h or not re.search(r'<body[^>]*>', h):
        return h, False
    verzio = _css_verzio()
    if not verzio:
        return h, False
    url = '/' + rel.replace(os.sep, '/')
    aktiv = next((nev for minta, nev in AKTIV if minta in url), '')
    regi = re.search(r'<header\b.*?</header>', h, re.S)
    st = STATUS_MINTA.search(regi.group(0))
    uj = fejlec.fejlec_html(aktiv, st.group(0) if st else '')
    csik = next((fejlec.akademia_csik_html(nev) for minta, nev in AKADEMIA_CSIK if url.startswith('/' + minta)), '')
    h = h[:regi.start()] + h[regi.end():]
    h = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + '\n' + uj + csik, h, count=1)
    h = h.replace('</head>', f'<link rel="stylesheet" href="{fejlec.FEJLEC_CSS}?v={verzio}">\n</head>', 1)
    # lábléc: Telegram-csoport és Akadémia
    if h.count('<footer') >= 1 and 'class="cgf-ft"' not in h:
        h = re.sub(r'(<footer\b[^>]*>)', lambda m: m.group(1) + fejlec.lablec_html(), h, count=1)
    # mobilon a menü bezárása, ha a főoldalon belüli horgonyra kattintanak (csak ahol a CSP engedi a beágyazott szkriptet)
    if "script-src 'self' 'unsafe-inline'" in h and h.count('</body>') == 1:
        h = h.replace('</body>', '<script>document.querySelectorAll(".cgf-nav a").forEach(a=>a.addEventListener("click",()=>{const t=document.getElementById("cgf-t");if(t)t.checked=false}))</script>\n</body>', 1)
    return h, True


# ---------- „Mit jelent ez?” linkek a főoldal blokkjaiból az Akadémia leckéihez ----------
MIT_JELENT = {
    'hangulat': '/akademia/felelem-es-kapzsisag-index/',
    'tokeattetel': '/akademia/long-short-tokeattetel/',
    'etf': '/akademia/etf-intezmenyi-penz/',
    'balnak': '/akademia/balnafigyeles/',
    'naptar': '/akademia/makronaptar/',
    'btc': '/akademia/btc-forgatokonyvek/',
}


def _mj(href):
    return f'<a class="cgf-mj" href="{href}">Mit jelent ez? →</a>'


def mit_jelent(h):
    if 'class="cgf-mj"' in h:
        return h
    for azon, href in MIT_JELENT.items():
        i = h.find(f'id="{azon}"')
        if i < 0:
            continue
        if azon == 'btc':  # a BTC-panelnek nincs sec-h fejléce: a „pair” sor mögé tesszük
            m = re.compile(r'(<div class="pair">.*?</div>)', re.S).search(h, i, i + 600)
        else:
            m = re.compile(r'(<div class="sec-h"><h2>(?:(?!</div>).)*?</h2>)', re.S).search(h, i, i + 800)
        if not m:
            continue
        h = h[:m.end()] + _mj(href) + h[m.end():]
    # az „Új vagy itt?” blokk első gombja az Akadémiára vigyen
    h = h.replace('<a class="btn" href="tanulj/#kezdo">Kezdjük az alapokkal</a>',
                  '<a class="btn" href="akademia/">Kezdjük az alapokkal</a>', 1)
    return h



# ---------- Szakszavak magyarázata a főoldalon ----------
# A blokkok címkéiben szereplő szakszavak (open interest, funding, dominancia…) pontozott aláhúzást kapnak:
# egérrel fölé víve vagy billentyűzettel rájuk lépve megjelenik a szótár rövid meghatározása, kattintásra a szótár oldala nyílik.
# Olyan címke nem kerülhet ide, amely maga is linken belül van (pl. a felső „Open interest” sor): az egymásba tett link szétszedi az elrendezést.
# A meghatározásokat a /szotar/ listájából vesszük, így egy helyen kell karbantartani őket.
SZAKSZAVAK = [
    ('Félelem és kapzsiság index', 'Félelem és kapzsiság index', 'felelem-kapzsisag-index'),
    ('Nyitott pozíciók (open interest)', 'open interest', 'open-interest'),
    ('Finanszírozási ráta (funding)', 'funding', 'funding-rata'),
    ('BTC likvidációk · long vs. short', 'likvidációk', 'likvidacio'),
    ('Hashrate', 'Hashrate', 'hashrate'),
    ('BTC dominancia', 'dominancia', 'dominancia'),
    ('Teljes piaci kapitalizáció', 'piaci kapitalizáció', 'piaci-kapitalizacio'),
    ('Átl. tőkeáttétel', 'tőkeáttétel', 'tokeattetel'),
]


def _szotar_rovid():
    try:
        with open(os.path.join(GYOKER, 'szotar', 'index.html'), encoding='utf-8') as f:
            h = f.read()
    except OSError:
        return {}
    import html as _h
    return {s: _h.escape(_h.unescape(r)) for s, r in re.findall(r'<li[^>]*><a href="([^"/]+)/">[^<]+</a><br><span class="m">([^<]*)</span></li>', h)}


def szakszavak(h):
    if 'class="cgf-sz"' in h:
        return h
    rovid = _szotar_rovid()
    for cimke, szo, slug in SZAKSZAVAK:
        minta = '>' + cimke + '<'
        if h.count(minta) != 1 or slug not in rovid or szo not in cimke:
            continue
        link = (f'<a class="cgf-sz" href="/szotar/{slug}/" data-tip="{rovid[slug]}" '
                f'aria-label="{szo}: {rovid[slug]} (szótár)">{szo}</a>')
        h = h.replace(minta, '>' + cimke.replace(szo, link, 1) + '<', 1)
    return h

# ---------- Eseménynaptár: ne legyen üres horgony ----------
# A „Naptár” blokk rejtve marad, ha nincs közelgő esemény, így a menüpont a semmibe mutatott.
# Mostantól mindig látszik; ha nincs esemény, ezt írja ki.
NAPTAR_URES = ('<p class="note" style="margin:0">A következő napokra most nincs kiemelt gazdasági esemény a listán. '
               'Az ütemezett adatfrissítés után itt jelennek meg a fontos kamatdöntések és makroadatok.</p>')


def naptar_javitas(h):
    regi = '<section class="section" id="naptar" hidden>'
    if regi not in h or '<div class="ev" id="ev-list"></div>' not in h:
        return h
    h = h.replace(regi, '<section class="section" id="naptar">', 1)
    return h.replace('<div class="ev" id="ev-list"></div>', '<div class="ev" id="ev-list">' + NAPTAR_URES + '</div>', 1)


# ---------- Bitcoin-ártörténet: a „Ma” érték legyen a mai ár ----------
# A BTCMAX hosszú idősor a sablonba van égetve, utolsó pontja hetekkel lemaradhat (pl. 76 892 $ a mai
# 47 ezer helyett). A napi SNAP mai BTC-árát és időbélyegét fűzzük a végére, hogy a „Ma” és a
# gyerek-kalkulátor is a friss árral számoljon. A pontok közti lépésköz nem változik.
def btcmax_frissites(h):
    mb = re.search(r'const BTCMAX = (\{.*?\});', h)
    ms = re.search(r'const SNAP = (\{.*?\});\n', h)
    if not mb or not ms:
        return h, False
    try:
        b = json.loads(mb.group(1))
        snap = json.loads(ms.group(1))
        px = next(float(c['currentPrice']) for c in snap['markets'] if c.get('id') == 'bitcoin')
        ts = int(snap['ts'])
        P = [float(x) for x in b['prices']]
        n = len(P)
        dt = (b['endTs'] - b['startTs']) / (n - 1)
    except Exception:
        return h, False
    if px <= 0 or ts <= b['endTs'] + dt / 2:
        return h, False
    lepes = round((ts - b['endTs']) / dt)
    sor = snap.get('btc') or {}
    for j in range(1, lepes):  # ha több lépés is kimaradt, a köztes pontok a 30 napos sorból jönnek
        T = b['endTs'] + j * dt
        try:
            sp = [float(x) for x in sor['prices']]
            sdt = (sor['endTs'] - sor['startTs']) / (len(sp) - 1)
            k = round((T - sor['startTs']) / sdt)
            if not 0 <= k < len(sp):
                return h, False
            P.append(sp[k])
        except Exception:
            return h, False
    P.append(round(px, 2))
    b['prices'] = P
    b['endTs'] = int(b['endTs'] + lepes * dt)
    uj = 'const BTCMAX = ' + json.dumps(b, separators=(',', ':')) + ';'
    return h[:mb.start()] + uj + h[mb.end():], True


# ---------- Tanulj oldal: elavult vagy pontatlan állítások javítása ----------
# A /tanulj/ oldalt a reggeli frissítés a sablonból írja újra, ezért a javítás itt történik, a kiküldött másolaton.
BTC_CSUCS = 126080  # a bitcoin napon belüli csúcsa dollárban (2025. október 6., CoinGecko); a BTCMAX ritkább mintavétele ezt kihagyja
TANULJ_CSERE = [
    ('Soha nem késő beszállni, de aki korán érti meg, előnyben van. Először tanulj, csak utána fektess be, és csak annyit, amennyit nyugodtan elveszíthetsz.',
     'Hidd el: ha először tanulsz, és csak utána cselekszel, rengeteg energiát és pénzt spórolsz meg magadnak. '
     'Csak annyit kockáztass, amennyit nyugodtan elveszíthetsz.'),
    ('A kriptopiac 17 éve él, többször esett 70–80%-ot, és minden alkalommal új csúcsra jött vissza.',
     'A kriptopiac 17 éve él. Többször esett 70–80%-ot, és a korábbi nagy eséseket eddig új csúcs követte, de ez nem garancia a jövőre.'),
    ('megjelenik a nagy intézményi pénz.</span>',
     'megjelenik a nagy intézményi pénz. Az év végétől teljes körűen érvényes az EU kriptoszabályozása, a MiCA.</span>'),
    ('A BTC 100 000 dollár fölött, az EU-ban életbe lép a MiCA kriptoszabályozás.',
     'A BTC 100 000 dollár fölött, októberben 126 000 dolláros csúccsal.'),
    ('$("hs-b").textContent=f(mx);', f'$("hs-b").textContent=f(Math.max(mx,{BTC_CSUCS}));'),
]
PIAC_MINTA = re.compile(r'A teljes piac értéke ma kb\. [\d\s\u00a0]+ milliárd dollár\.')


def tanulj_javitas(h):
    """Visszaadja a javított oldalt és azoknak a javításoknak a listáját, amelyek mintája nem található."""
    hiany = []
    for regi, uj in TANULJ_CSERE:
        if regi in h:
            h = h.replace(regi, uj, 1)
        elif uj not in h:
            hiany.append(regi[:50])
    try:
        snap = json.loads(re.search(r'const SNAP = (\{.*?\});\n', h).group(1))
        mrd = round(float(snap['global']['totalMarketCapUsd']) / 1e10) * 10
        if not mrd > 0:
            raise ValueError
        szoveg = f'A teljes piac értéke ma kb. {mrd:,} milliárd dollár.'.replace(',', '\u00a0')
    except Exception:
        # friss adat nélkül inkább ne álljon ott elavult szám
        szoveg = 'A teljes piac mai értékét a főoldal mutatja.'
    h, n = PIAC_MINTA.subn(szoveg, h, count=1)
    if not n and szoveg not in h:
        hiany.append('teljes piac értéke')
    return h, hiany


# ---------- Tanulj oldal: az 5 kérdéses mini kvíz ----------
# A sablonban a jó válasz kitalálható volt a hosszából és a helyéből (négyszer a második, egyszer az első).
# Itt kiegyensúlyozott válaszok vannak, a helyes mindig az első, és a böngésző minden megjelenítéskor megkeveri őket.
TANULJ_KVIZ = [
    ('Hány bitcoin létezhet összesen?', ['Legfeljebb 21 millió', 'Legfeljebb 1 milliárd', 'Nincs felső határa'],
     'A bitcoin kínálata 21 millió darabban van rögzítve, ezt a program szabálya garantálja.'),
    ('Mi a seed phrase (helyreállító kód)?', ['A tárcád mesterkulcsa, titokban kell tartani', 'A tőzsdei jelszavad, amit évente cserélni kell', 'A tárcád címe, amit a küldőnek megadhatsz'],
     'Aki ismeri a 12–24 szót, az hozzáfér a pénzedhez. Az ügyfélszolgálat sem kéri el soha.'),
    ('Valaki havi 20% garantált hozamot ígér kriptóval. Mi ez?', ['Szinte biztosan csalás', 'Átlagos kriptós kamat', 'Kockázatos, de szabályos'],
     'Garantált hozam nem létezik. A sürgetés és a nagy ígéret a csalók két fő eszköze.'),
    ('Mit csinál a tőkeáttétel?', ['A nyereséget és a veszteséget is megsokszorozza', 'Csak a nyereséget növeli, a veszteséget nem', 'Megvédi a fedezetedet a hirtelen áresésektől'],
     'Tőkeáttétellel egy kis ármozgás is elviheti a teljes fedezeted (likvidáció).'),
    ('Mi a stablecoin?', ['Olyan kriptó, amelynek ára jellemzően a dollárt követi', 'Olyan kriptó, amelynek ára sosem eshet a vételár alá', 'Olyan kriptó, amelyet egy ország jegybankja bocsát ki'],
     'A stablecoin (például USDT, USDC) ára általában stabil, de a dollárhoz kötöttség ritkán meg is inoghat.'),
]
TANULJ_KVIZ_MINTA = re.compile(r'  const Q=\[\n.*?\n  \];', re.S)
TANULJ_KVIZ_SOR = 'const it=Q[i];'
TANULJ_KVIZ_KEVERT = ('const sor=Q[i].o.map((_,k)=>k);for(let k=sor.length-1;k>0;k--){const j=Math.floor(Math.random()*(k+1));[sor[k],sor[j]]=[sor[j],sor[k]]}'
                      'const it={q:Q[i].q,e:Q[i].e,o:sor.map(k=>Q[i].o[k]),a:sor.indexOf(Q[i].a)};')


def tanulj_kviz(h):
    """Visszaadja az oldalt az új kérdésekkel, és hogy megvolt-e a minta; ha nem, az oldal változatlan marad."""
    if TANULJ_KVIZ_KEVERT in h:
        return h, True
    if not (TANULJ_KVIZ_MINTA.search(h) and h.count(TANULJ_KVIZ_SOR) == 1):
        return h, False
    adat = json.dumps([{'q': q, 'o': v, 'a': 0, 'e': m} for q, v, m in TANULJ_KVIZ], ensure_ascii=False).replace('</', '<\\/')
    h = TANULJ_KVIZ_MINTA.sub(lambda _: '  const Q=' + adat + ';', h, count=1)
    return h.replace(TANULJ_KVIZ_SOR, TANULJ_KVIZ_KEVERT, 1), True


# ---------- Adózási útmutató: a NAV régi oldalának jelzése ----------
# A hivatkozott NAV-oldal 2022-es, és még a kétéves veszteségkorlátot írja, ezért ezt a link mellett jelezzük.
NAV_LINK = 'rel="noopener">NAV: A kriptoügyletek jövedelmének adózása</a>'
NAV_MEGJ = ' (2022-es oldal: a veszteség kétéves korlátja azóta megszűnt)'


def nav_megjegyzes(h):
    return h.replace(NAV_LINK, NAV_LINK + NAV_MEGJ, 1) if NAV_LINK in h and NAV_MEGJ not in h else h


# ---------- Friss számok a leckékben ----------
def lecke_adatok():
    """(extra.json, SNAP, BTC-szintek); ami nem olvasható, üres, és a hozzá tartozó leckékből kimarad a szám."""
    extra, snap, szint = {}, {}, None
    try:
        with open(os.path.join(GYOKER, 'adat', 'extra.json'), encoding='utf-8') as f:
            extra = json.load(f)
    except Exception as ex:
        print('::warning::leckék számai: az extra.json nem olvasható:', ex)
    try:
        with open(os.path.join(GYOKER, 'index.html'), encoding='utf-8') as f:
            snap = json.loads(re.search(r'const SNAP = (\{.*?\});\n', f.read()).group(1))
        szint = szintek([float(x) for x in snap['btc']['prices'] if x],
                        next(float(c['currentPrice']) for c in snap['markets'] if c.get('id') == 'bitcoin'))
    except Exception as ex:
        print('::warning::leckék számai: a SNAP nem olvasható:', ex)
    return extra, snap, szint


# ---------- Kvíz: kiegyensúlyozott kérdések ----------
# A sablonba írt 26 kérdésnél a jó válasz szinte mindig a leghosszabb volt, és sosem az utolsó, így tudás nélkül is ki lehetett
# találni. Helyettük az Akadémia leckéinek kérdéseit adjuk, szintenként 4 + 3 + 3 darabot, kevert válaszsorrenddel.
KVIZ_KERDESEK_MINTA = re.compile(r'var ALL=\[.*?\](?=,LV=)', re.S)
KVIZ_VALASZTAS_MINTA = re.compile(r'var Q=ALL\.slice\(\);.*?Q=Q\.slice\(0,N\);', re.S)
KVIZ_VALASZTAS = (
    'function kev(t){t=t.slice();for(var k=t.length-1;k>0;k--){var j=Math.floor(Math.random()*(k+1)),x=t[k];t[k]=t[j];t[j]=x}return t}\n'
    'function sz(n,db){return kev(ALL.filter(function(q){return q[4]===n})).slice(0,db)}\n'
    'var Q=kev(sz(1,4).concat(sz(2,3),sz(3,3))).map(function(q){var s=kev(q[1].map(function(_,k){return k}));'
    'return [q[0],s.map(function(k){return q[1][k]}),s.indexOf(q[2]),q[3]]});')


def kviz_kerdesek(h):
    if not (KVIZ_KERDESEK_MINTA.search(h) and KVIZ_VALASZTAS_MINTA.search(h)):
        return h, False
    mind = [[q, v, j, m, L['szint']] for L in akademia_leckek.LECKEK if L['szint'] <= 3 for (q, v, j, m) in L['kviz']]
    adat = 'var ALL=' + json.dumps(mind, ensure_ascii=False).replace('</', '<\\/')
    h = KVIZ_KERDESEK_MINTA.sub(lambda _: adat, h, count=1)
    return KVIZ_VALASZTAS_MINTA.sub(lambda _: KVIZ_VALASZTAS, h, count=1), True


# ---------- Kvíz: az eredmény után a megfelelő leckékhez küldjön ----------
def kviz_akademia(h, rel):
    """A /kviz/ oldalak az útmutatók helyett az Akadémia pontszámhoz illő szintjére mutatnak."""
    rel = rel.replace(os.sep, '/')
    if rel == 'kviz/index.html':
        return h.replace('<a href="../utmutato/">Olvasd el az útmutatóinkat →</a>', '<a href="/akademia/">Nézd meg az Akadémia rövid leckéit →</a>', 1)
    m = re.fullmatch(r'kviz/eredmeny/(\d+)/index\.html', rel)
    if not m:
        return h
    pont = int(m.group(1))
    sz = 1 if pont < 7 else 2 if pont < 9 else 3  # 7 alatt az 1. szint: ugyanaz a határ, mint az Akadémia nyitóoldalán
    h = h.replace('<a class="btn ghost" href="../../../utmutato/">Útmutatók</a>', f'<a class="btn ghost" href="/akademia/#szint-{sz}">Neked való leckék: {sz}. szint</a>', 1)
    h = h.replace('Olvasd el az útmutatóinkat, és próbáld újra.', 'Nézd át az Akadémia 1. szintjének rövid leckéit, és próbáld újra.', 1)
    return h.replace('Az útmutatóinkkal hamar profi leszel.', f'Az Akadémia {sz}. szintjével hamar profi leszel.', 1)


# ---------- sitemap: az Akadémia és a szótár oldalai, a DCA figyelő ----------
def sitemap_akademia():
    ut = os.path.join(GYOKER, 'sitemap.xml')
    ak = os.path.join(GYOKER, 'akademia')
    if not os.path.isfile(ut) or not os.path.isdir(ak):
        return
    with open(ut, encoding='utf-8') as f:
        s = f.read()
    if '</urlset>' not in s:
        return
    # a kézzel írt kripto-adókalkulátor is (a reggeli generált sitemap nem ismeri)
    urls = ['https://crggradar.hu/ado/', 'https://crggradar.hu/akademia/'] + sorted(
        f'https://crggradar.hu/akademia/{d}/' for d in os.listdir(ak)
        if os.path.isfile(os.path.join(ak, d, 'index.html')))
    sz = os.path.join(GYOKER, 'szotar')
    if os.path.isdir(sz):
        urls += sorted(f'https://crggradar.hu/szotar/{d}/' for d in os.listdir(sz)
                       if os.path.isfile(os.path.join(sz, d, 'index.html')))
    if os.path.isfile(os.path.join(GYOKER, 'dca', 'index.html')):
        urls.append('https://crggradar.hu/dca/')
    if os.path.isfile(os.path.join(GYOKER, 'biztonsag', 'index.html')):
        urls.append('https://crggradar.hu/biztonsag/')
    alt = os.path.join(GYOKER, 'altcoinok')
    if os.path.isdir(alt):
        urls += ['https://crggradar.hu/altcoinok/'] + sorted(f'https://crggradar.hu/altcoinok/{d}/' for d in os.listdir(alt)
                                                             if os.path.isfile(os.path.join(alt, d, 'index.html')))
    plusz = ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls if f'<loc>{u}</loc>' not in s)
    if plusz:
        with open(ut, 'w', encoding='utf-8') as f:
            f.write(s.replace('</urlset>', plusz + '</urlset>', 1))
        print('sitemap: adókalkulátor, Akadémia, szótár és DCA oldalak hozzáadva')


INTELLIGENCE_NAV = '<a href="intelligence/">Intelligence Center</a>'
NAPI_NAV = '<a href="napi/">Napi archívum</a>'


def intelligence_link(h):
    if INTELLIGENCE_NAV in h or NAPI_NAV not in h:
        return h, False
    return h.replace(NAPI_NAV, INTELLIGENCE_NAV + NAPI_NAV, 1), True


# ---------- Látogatottság-mérés (GoatCounter) ----------
# Minden kiküldött oldalba beszúrja a GoatCounter számlálót (statisztika: https://crggradar.goatcounter.com).
# Sütit nem használ, személyes adatot nem tárol. Mivel az oldalak CSP-je csak a saját domaint engedi,
# a szkript (gc.zgo.at) és a számláló végpont (crggradar.goatcounter.com) engedélyezését is hozzáadjuk.
# A count.js sendBeacon-nel küld (connect-src), régebbi böngészőben képpel (img-src).
GC_SZKRIPT = '<script data-goatcounter="https://crggradar.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
GC_SZKRIPT_FORRAS = 'https://gc.zgo.at'
GC_VEGPONT = 'https://crggradar.goatcounter.com'
# Az adatkezelési szöveg eddig azt írta, hogy nincs analitikai kód: ezt a valóságnak megfelelően átírjuk.
GC_SZOVEG_CSERE = [
    ('Nem gyűjtünk személyes adatot, nincs süti és nincs követőkód.',
     'Nincs regisztráció, süti vagy hirdetési követés; a látogatottságot sütimentes statisztikával (GoatCounter) mérjük.'),
    ('Az oldal nem kér regisztrációt, nem gyűjt személyes adatot, nem használ sütiket, '
     'hirdetési vagy látogatáskövető (analitikai) kódot.',
     'Az oldal nem kér regisztrációt, nem használ sütiket és hirdetési kódot. A látogatottságot a GoatCounter sütimentes '
     'statisztikájával mérjük, az élő árfolyamokat a böngésződ a CoinGeckótól kéri le. '
     'A részleteket az <a href="/adatvedelem/">adatvédelmi tájékoztató</a> tartalmazza.'),
    ('technikai naplót vezethet (például IP-cím, időpont)', 'technikai naplót vezet (például IP-cím, időpont)'),
]
CSP_MINTA = re.compile(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")')


def _csp_bovites(csp):
    reszek = [r.strip() for r in csp.split(';') if r.strip()]
    kell = {'script-src': GC_SZKRIPT_FORRAS, 'connect-src': GC_VEGPONT, 'img-src': GC_VEGPONT}
    ki = []
    for r in reszek:
        nev, _, ertek = r.partition(' ')
        if nev in kell:
            forrasok = [f for f in ertek.split() if f != "'none'"]  # a 'none' mellé nem tehető más forrás
            if kell[nev] not in forrasok:
                forrasok.append(kell[nev])
            r = nev + ' ' + ' '.join(forrasok)
            kell.pop(nev)
        ki.append(r)
    for nev, forras in kell.items():  # ha valamelyik irányelv hiányzott, a default-src 'self' mellé felvesszük
        ki.append(f"{nev} 'self' {forras}")
    return '; '.join(ki)


def goatcounter(h):
    if 'data-goatcounter=' in h or h.count('</body>') != 1:
        return h, False
    for regi, uj in GC_SZOVEG_CSERE:
        h = h.replace(regi, uj)
    m = CSP_MINTA.search(h)
    if m:
        h = h[:m.start()] + m.group(1) + _csp_bovites(m.group(2)) + m.group(3) + h[m.end():]
    return h.replace('</body>', GC_SZKRIPT + '\n</body>', 1), True


# ---------- Oktatási központ a főoldal címében ----------
# A hero feletti sorba és a lap címébe (title, leírások) bekerül az oktatási központ, linkkel az Akadémiára.
def oktatasi_kozpont(h):
    if 'class="cgf-ok"' in h:
        return h
    h = h.replace('<div class="eyebrow">Kripto elemzés · bálnafigyelés</div>',
                  '<div class="eyebrow">Kripto elemzés · bálnafigyelés · '
                  '<a class="cgf-ok" href="akademia/">oktatási központ</a></div>', 1)
    h = h.replace('<title>CRGG Radar – kripto elemzés, bitcoin árfolyam és bálnafigyelő magyarul</title>',
                  '<title>CRGG Radar – kripto elemzés, bálnafigyelő és oktatási központ magyarul</title>', 1)
    h = h.replace('"name":"CRGG Radar – kripto elemzés, bitcoin árfolyam és bálnafigyelő magyarul"',
                  '"name":"CRGG Radar – kripto elemzés, bálnafigyelő és oktatási központ magyarul"', 1)
    h = h.replace('content="Magyar kripto elemzés és bálnafigyelés, naponta frissülő adatokkal."',
                  'content="Magyar kripto elemzés, bálnafigyelés és oktatási központ, naponta frissülő adatokkal."')
    h = h.replace('<meta name="description" content="CRGG Radar – magyar kripto elemzés és bálnafigyelés:',
                  '<meta name="description" content="CRGG Radar – magyar kripto elemzés, bálnafigyelés és oktatási központ:', 1)
    return h


# ---------- Telegram-feliratkozó doboz ----------
# A főoldalon a felső piaci számok után, a napi elemzések végén a lapozó előtt jelenik meg.
TG_FOOLDAL_HELY = '<section class="section" id="hangulat"'
TG_NAPI_HELY = '<div class="pn">'
NAPI_OLDAL = re.compile(r'napi/\d{4}-\d{2}-\d{2}/index\.html')


def telegram_doboz(h, rel):
    """Visszaadja az oldalt a dobozzal, és hogy rendben van-e (hamis, ha a beillesztés helye nem található)."""
    rel = rel.replace(os.sep, '/')
    if rel == 'index.html':
        hely = TG_FOOLDAL_HELY
        doboz = fejlec.telegram_doboz_html(
            'Kripto hírek és elemzés a telefonodra',
            'Reggelente napi elemzés, napközben bálnariasztások, hetente összefoglaló. Ingyenes, magyarul.',
            'telegram-box-fooldal')
    elif NAPI_OLDAL.fullmatch(rel):
        hely = TG_NAPI_HELY
        doboz = fejlec.telegram_doboz_html(
            'Kérd a holnapi elemzést a telefonodra',
            'Minden reggel elküldjük a friss elemzést a Telegram-csatornánkon, napközben pedig a bálnariasztásokat. Ingyenes.',
            'telegram-box-napi')
    else:
        return h, True
    if 'class="cgf-tgd"' in h:
        return h, True
    if h.count(hely) != 1:
        return h, False
    return h.replace(hely, doboz + '\n' + hely, 1), True


def main():
    os.makedirs(os.path.join(GYOKER, 'kepek'), exist_ok=True)
    kiirt = {}
    megtakaritas = 0
    # A bejárás előtt, mert a főoldal szómagyarázatai ebből a listából dolgoznak
    try:
        print('szótárlista:', szotar.csak_lista(GYOKER), 'fogalom')
    except Exception as ex:  # a közzététel emiatt ne álljon le
        print('::warning::a szótárlista nem épült újra:', ex)
    adatok = lecke_adatok()
    for mappa, _, fajlok in os.walk(GYOKER):
        for nev in fajlok:
            if not nev.endswith('.html'):
                continue
            ut = os.path.join(mappa, nev)
            with open(ut, encoding='utf-8') as f:
                h = f.read()

            def csere(m):
                nonlocal megtakaritas
                b64 = m.group(1)
                try:
                    svg = base64.b64decode(b64, validate=True)
                except Exception:
                    return m.group(0)
                azon = hashlib.sha256(svg).hexdigest()[:12]
                if azon not in kiirt:
                    with open(os.path.join(GYOKER, 'kepek', azon + '.svg'), 'wb') as f:
                        f.write(svg)
                    kiirt[azon] = len(svg)
                uj = '/kepek/' + azon + '.svg'
                megtakaritas += len(m.group(0)) - len(uj)
                return uj

            uj_h = MINTA.sub(csere, h)
            uj_h = escapeles(uj_h)
            uj_h, valtozott = btc_forgatokonyv(uj_h)
            if valtozott:
                print('BTC-szintek frissítve:', os.path.relpath(ut, GYOKER))
            uj_h, bm = btcmax_frissites(uj_h)
            if bm:
                print('BTC-ártörténet mai árral kiegészítve:', os.path.relpath(ut, GYOKER))
            if os.path.relpath(ut, GYOKER) == 'index.html':
                uj_h, intel = intelligence_link(uj_h)
                if intel:
                    print('Intelligence Center link beillesztve: index.html')
                uj_h, elo = elo_arfolyam(uj_h)
                if elo:
                    print('élő árfolyam beillesztve: index.html')
                uj_h = mit_jelent(uj_h)
                uj_h = naptar_javitas(uj_h)
                uj_h = szakszavak(uj_h)
                uj_h = oktatasi_kozpont(uj_h)
            if os.path.relpath(ut, GYOKER) == os.path.join('tanulj', 'index.html'):
                uj_h, hiany = tanulj_javitas(uj_h)
                for x in hiany:
                    print('::warning::tanulj: nem található a javítandó szöveg:', x)
                uj_h, van = tanulj_kviz(uj_h)
                if not van:
                    print('::warning::tanulj: a mini kvíz mintája nem található')
            forint = os.path.relpath(ut, GYOKER).replace(os.sep, '/').removesuffix('/index.html')
            if forint in forint_oldalak.OLDAL:
                uj_h, van = forint_oldalak.frissit(uj_h, forint, adatok[0])
                print('forintos oldal frissítve:' if van else '::warning::forintos oldal friss adat nélkül:', forint)
            m_lecke = re.fullmatch(r'akademia/([a-z0-9-]+)/index\.html', os.path.relpath(ut, GYOKER).replace(os.sep, '/'))
            if m_lecke and m_lecke.group(1) in elo_szamok.LECKE:
                uj_h, van = elo_szamok.beilleszt(uj_h, m_lecke.group(1), *adatok)
                if not van:
                    print('friss szám nélkül:', m_lecke.group(1))
            if os.path.relpath(ut, GYOKER) == os.path.join('kviz', 'index.html'):
                uj_h, kv = kviz_kerdesek(uj_h)
                if not kv:
                    print('::warning::kviz: a kérdések helye nem található')
            uj_h = nav_megjegyzes(uj_h)
            uj_h = kviz_akademia(uj_h, os.path.relpath(ut, GYOKER))
            uj_h, van = telegram_doboz(uj_h, os.path.relpath(ut, GYOKER))
            if not van:
                print('::warning::Telegram-doboz: nem található a helye:', os.path.relpath(ut, GYOKER))
            uj_h, _ = egyseges_fejlec(uj_h, os.path.relpath(ut, GYOKER))
            uj_h, _ = goatcounter(uj_h)
            if uj_h != h:
                with open(ut, 'w', encoding='utf-8') as f:
                    f.write(uj_h)
                print('átírva:', os.path.relpath(ut, GYOKER))
    sitemap_akademia()
    print(f'kiemelt képek: {len(kiirt)}, megtakarítás: {megtakaritas // 1024} KB')


if __name__ == '__main__':
    main()
