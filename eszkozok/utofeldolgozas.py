# CRGG Radar – közzététel előtti utófeldolgozás (a pages.yml futtatja a _site mappán).
# A generált oldalak (főoldal, /tanulj/) a logót base64-ként többször is beágyazzák (egyenként ~88 KB).
# Ez a szkript a beágyazott SVG-ket külön fájlba (/kepek/<hash>.svg) teszi, és az oldalakban arra hivatkozik,
# így a böngésző egyszer tölti le és eltárolja. A tárolóban lévő fájlokat nem módosítja, csak a kiküldendő másolatot,
# ezért a reggeli újragenerálás után is működik. Csak a Python standard könyvtárát használja.
import base64, hashlib, json, os, re, sys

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


INTELLIGENCE_NAV = '<a href="intelligence/">Intelligence Center</a>'
NAPI_NAV = '<a href="napi/">Napi archívum</a>'


def intelligence_link(h):
    if INTELLIGENCE_NAV in h or NAPI_NAV not in h:
        return h, False
    return h.replace(NAPI_NAV, INTELLIGENCE_NAV + NAPI_NAV, 1), True


def main():
    os.makedirs(os.path.join(GYOKER, 'kepek'), exist_ok=True)
    kiirt = {}
    megtakaritas = 0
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
            if os.path.relpath(ut, GYOKER) == 'index.html':
                uj_h, intel = intelligence_link(uj_h)
                if intel:
                    print('Intelligence Center link beillesztve: index.html')
                uj_h, elo = elo_arfolyam(uj_h)
                if elo:
                    print('élő árfolyam beillesztve: index.html')
            if uj_h != h:
                with open(ut, 'w', encoding='utf-8') as f:
                    f.write(uj_h)
                print('átírva:', os.path.relpath(ut, GYOKER))
    print(f'kiemelt képek: {len(kiirt)}, megtakarítás: {megtakaritas // 1024} KB')


if __name__ == '__main__':
    main()
