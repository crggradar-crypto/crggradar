# CRGG Radar – kiegészítő adatok ingyenes, nyilvános forrásokból (GitHub Actions futtatja).
# Kimenet: adat/extra.json. Csak a Python standard könyvtárát használja.
# Források: CoinGecko (forint árak), Frankfurter/EKB (USD/HUF), alternative.me (félelem-kapzsiság),
# mempool.space (bitcoin-hálózat), Hyperliquid nyilvános API (bálnapozíciók), Farside (ETF-áramlás),
# ForexFactory heti naptár (gazdasági események).
# Ha egy forrás hibázik, a korábbi értékét egy ideig megtartjuk (MAX_KOR), utána kimarad.
# A 'frissitve' mező részenként mutatja, mikor jött utoljára friss adat; a 'regi' lista a most régiből
# megtartott, a 'lejart' lista a túl régi és ezért elhagyott részeket sorolja fel.
import json, os, re, sys, time, html, urllib.request, urllib.error

KI = sys.argv[1] if len(sys.argv) > 1 else 'adat/extra.json'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; CRGGRadar/1.0; +https://crggradar.hu)', 'Accept': 'application/json,text/html'}
COINOK = ['bitcoin', 'ethereum', 'solana', 'hyperliquid', 'stellar', 'tether-gold']
HL_COINOK = ['BTC', 'ETH', 'SOL', 'HYPE']
hibak = []
ORA = 3600 * 1000
# Meddig maradhat kint egy rész régi értéke, ha a forrása hibázik (ezredmásodperc).
MAX_KOR = {'huf': 12 * ORA, 'fng': 48 * ORA, 'btcnet': 12 * ORA, 'hl': 12 * ORA, 'etf': 4 * 24 * ORA, 'naptar': 3 * 24 * ORA}


def get(url, data=None, timeout=40, raw=False):
    h = dict(UA)
    if data is not None:
        data = json.dumps(data).encode()
        h['Content-Type'] = 'application/json'
    for p in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
                b = r.read()
                return b.decode('utf-8', 'replace') if raw else json.loads(b)
        except Exception as e:  # noqa
            err = e
            time.sleep(2 + p * 3)
    raise err


def resz(nev, fn, out):
    try:
        v = fn()
        if v is not None:
            out[nev] = v
            print('ok', nev)
    except Exception as e:
        hibak.append(f'{nev}: {type(e).__name__}: {e}'[:200])
        print('HIBA', nev, e, file=sys.stderr)


def f_huf():
    fx = get('https://api.frankfurter.app/latest?from=USD&to=HUF,EUR')
    usdhuf = fx['rates']['HUF']
    cg = get('https://api.coingecko.com/api/v3/simple/price?ids=' + ','.join(COINOK) +
             '&vs_currencies=usd,huf,eur&include_24hr_change=true')
    arak = {}
    for c in COINOK:
        if c in cg:
            arak[c] = {'usd': cg[c].get('usd'), 'huf': cg[c].get('huf'), 'eur': cg[c].get('eur'),
                       'chg24': round(cg[c].get('usd_24h_change') or 0, 2)}
    if not arak:
        raise ValueError('A CoinGecko nem adott vissza használható coinárakat')
    return {'usdhuf': round(usdhuf, 2), 'eurhuf': round(usdhuf / fx['rates']['EUR'], 2), 'fxDatum': fx.get('date'), 'arak': arak}


FNG_HU = {'Extreme Fear': 'Rendkívüli félelem', 'Fear': 'Félelem', 'Neutral': 'Semleges', 'Greed': 'Kapzsiság', 'Extreme Greed': 'Rendkívüli kapzsiság'}


def f_fng():
    d = get('https://api.alternative.me/fng/?limit=31')['data']
    sor = [{'v': int(x['value']), 't': int(x['timestamp']), 'c': FNG_HU.get(x['value_classification'], x['value_classification'])} for x in d]
    return {'most': sor[0], 'tegnap': sor[1] if len(sor) > 1 else None, 'het': sor[7] if len(sor) > 7 else None,
            'honap': sor[30] if len(sor) > 30 else None, 'sor': [x['v'] for x in reversed(sor)]}


def f_btcnet():
    fee = get('https://mempool.space/api/v1/fees/recommended')
    tip = int(get('https://mempool.space/api/blocks/tip/height', raw=True).strip())
    diff = get('https://mempool.space/api/v1/difficulty-adjustment')
    hr = get('https://mempool.space/api/v1/mining/hashrate/1m')
    kov = (tip // 210000 + 1) * 210000
    hatra = kov - tip
    return {'dij': {'gyors': fee.get('fastestFee'), 'fel': fee.get('halfHourFee'), 'ora': fee.get('hourFee'), 'min': fee.get('minimumFee')},
            'blokk': tip, 'halving': {'blokk': kov, 'hatra': hatra, 'becsles': int(time.time() + hatra * 600)},
            'nehezseg': {'valtozas': round(diff.get('difficultyChange') or 0, 2), 'hatraBlokk': diff.get('remainingBlocks'),
                         'ido': int((diff.get('estimatedRetargetDate') or 0) / 1000)},
            'hashrate': hr.get('currentHashrate'), 'nehezsegErtek': hr.get('currentDifficulty')}


CIM_MINTA = re.compile(r'^0x[0-9a-fA-F]{40}$')
COIN_MINTA = re.compile(r'^[A-Za-z0-9:_.-]{1,24}$')


def maszk(a):
    return a[:6] + '…' + a[-4:]


def tiszta_nev(n):
    # A ranglista megjelenítési neve bárki által beállítható szöveg: csak egyszerű karakterek maradnak.
    if not n:
        return None
    n = re.sub(r'[^0-9A-Za-zÀ-ž _.\-]', '', str(n))[:32].strip()
    return n or None


def f_hl():
    meta, ctx = get('https://api.hyperliquid.xyz/info', {'type': 'metaAndAssetCtxs'})
    piac = {}
    for u, c in zip(meta['universe'], ctx):
        if u['name'] in HL_COINOK:
            px = float(c['markPx'])
            piac[u['name']] = {'ar': px, 'oi': round(float(c['openInterest']) * px), 'funding': float(c['funding']),
                               'volumen': round(float(c['dayNtlVlm'])), 'elozo': float(c['prevDayPx'])}
    lb = get('https://stats-data.hyperliquid.xyz/Mainnet/leaderboard', timeout=90)
    if isinstance(lb, list):
        rows = lb
    elif isinstance(lb, dict):
        rows = lb.get('leaderboardRows') or []
    else:
        rows = []
    if not isinstance(rows, list):
        raise ValueError('A Hyperliquid leaderboard formátuma hibás')
    rows = [r for r in rows if isinstance(r, dict)]
    rows = sorted(rows, key=lambda r: float(r.get('accountValue') or 0), reverse=True)[:40]
    poz = []
    lekert_tarcak = 0
    for r in rows:
        a = str(r.get('ethAddress') or '')
        if not CIM_MINTA.match(a):
            continue  # csak érvényes tárcacím kerülhet az oldalra
        try:
            st = get('https://api.hyperliquid.xyz/info', {'type': 'clearinghouseState', 'user': a}, timeout=20)
            lekert_tarcak += 1
        except Exception:
            continue
        for p in st.get('assetPositions', []):
            q = p.get('position', {})
            sz = float(q.get('szi') or 0)
            if not sz:
                continue
            ertek = float(q.get('positionValue') or 0)
            if ertek < 1_000_000 or not COIN_MINTA.match(str(q.get('coin') or '')):
                continue
            poz.append({'cim': maszk(a), 'link': 'https://hypurrscan.io/address/' + a, 'coin': q.get('coin'),
                        'irany': 'long' if sz > 0 else 'short', 'ertek': round(ertek), 'belepo': float(q.get('entryPx') or 0),
                        'pnl': round(float(q.get('unrealizedPnl') or 0)), 'tokeattetel': (q.get('leverage') or {}).get('value'),
                        'likvid': float(q['liquidationPx']) if q.get('liquidationPx') else None,
                        'nev': tiszta_nev(r.get('displayName'))})
        time.sleep(0.3)
    poz.sort(key=lambda p: p['ertek'], reverse=True)
    osszL = sum(p['ertek'] for p in poz if p['irany'] == 'long')
    osszS = sum(p['ertek'] for p in poz if p['irany'] == 'short')
    return {'piac': piac, 'poziciok': poz[:12], 'osszLong': osszL, 'osszShort': osszS,
            'tarcak': len(rows), 'lekertTarca': lekert_tarcak}


def f_etf():
    h = get('https://farside.co.uk/bitcoin-etf-flow-all-data/', raw=True, timeout=60)
    sorok = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S):
        cs = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
        cs = [html.unescape(c).replace('\xa0', ' ').strip() for c in cs]
        if len(cs) < 5 or not re.match(r'^\d{1,2} \w{3} \d{4}$', cs[0]):
            continue
        tot = html.unescape(cs[-1]).replace(',', '').replace('\u00a0', ' ').strip()
        if not tot or tot in ('-', '—', '–'):
            continue
        neg = tot.startswith('(') and tot.endswith(')')
        tot = tot.strip().strip('()').replace('£', '').replace('€', '').strip()
        try:
            v = float(tot)
            if neg:
                v = -abs(v)
        except ValueError:
            continue
        sorok.append({'nap': time.strftime('%Y-%m-%d', time.strptime(cs[0], '%d %b %Y')), 'millio': v})
    if not sorok:
        raise ValueError('nincs ETF sor')
    sorok = sorok[-30:]
    return {'napok': sorok, 'het': round(sum(s['millio'] for s in sorok[-5:]), 1), 'forras': 'Farside Investors'}


# Gazdasági naptár: ForexFactory nyilvános heti JSON (ingyenes). Csak a nagy hatású amerikai adatok és a Fed/EKB.
NAPTAR_HU = [
    ('FOMC Press Conference', 'Fed sajtótájékoztató', 'A Fed elnökének szavai gyakran nagyobbat mozdítanak, mint maga a kamatdöntés.'),
    ('FOMC Statement', 'Fed közlemény', 'A Fed üzenete a kamatok jövőjéről a kockázatos eszközök, így a kripto árát is mozgatja.'),
    ('FOMC Economic Projections', 'Fed gazdasági előrejelzés', 'Megmutatja, hány kamatcsökkentést vár a Fed, ez erősen hat a piacra.'),
    ('FOMC Meeting Minutes', 'Fed ülés jegyzőkönyve', 'Részletek a Fed legutóbbi üléséről, utalhat a következő lépésekre.'),
    ('Federal Funds Rate', 'Fed kamatdöntés', 'A legfontosabb esemény: a dollár kamata a kripto árát is erősen befolyásolja.'),
    ('Main Refinancing Rate', 'EKB kamatdöntés', 'Az euró kamata az európai piacokra és a dollár árfolyamára is hat.'),
    ('Core CPI m/m', 'Amerikai maginfláció (havi)', 'Ha az infláció magasabb a vártnál, később jöhet kamatcsökkentés, ez nyomhatja az árakat.'),
    ('CPI m/m', 'Amerikai infláció (havi)', 'Az inflációs adat a kamatvárakozásokon keresztül hat a kriptopiacra.'),
    ('CPI y/y', 'Amerikai infláció (éves)', 'Az inflációs adat a kamatvárakozásokon keresztül hat a kriptopiacra.'),
    ('Core PCE Price Index m/m', 'PCE maginfláció (a Fed kedvenc mutatója)', 'A Fed ezt az inflációs mutatót figyeli a legjobban.'),
    ('ADP Non-Farm Employment Change', 'ADP foglalkoztatási jelentés', 'Előzetes jelzés a munkaerőpiacról, a kamatvárakozásokat mozgathatja.'),
    ('Non-Farm Employment Change', 'Amerikai munkaerőpiaci jelentés (NFP)', 'Havonta az egyik legnagyobb piacmozgató adat, nagy kilengést hozhat.'),
    ('Unemployment Rate', 'Amerikai munkanélküliségi ráta', 'A munkaerőpiac állapota a Fed kamatdöntéseit befolyásolja.'),
    ('Unemployment Claims', 'Heti munkanélküli segélykérelmek', 'Heti jelzés a munkaerőpiacról.'),
    ('JOLTS Job Openings', 'Amerikai álláshelyek (JOLTS)', 'A munkaerő-kereslet mutatója, a kamatvárakozásokra hat.'),
    ('Advance GDP q/q', 'Amerikai GDP (első becslés)', 'A gazdasági növekedés üteme a teljes piac hangulatát befolyásolja.'),
    ('Prelim GDP q/q', 'Amerikai GDP (második becslés)', 'A gazdasági növekedés üteme a teljes piac hangulatát befolyásolja.'),
    ('Final GDP q/q', 'Amerikai GDP (végleges)', 'A gazdasági növekedés üteme a teljes piac hangulatát befolyásolja.'),
    ('ISM Manufacturing PMI', 'ISM feldolgozóipari index', 'Az ipar állapotát mutatja, a gazdasági várakozásokra hat.'),
    ('ISM Services PMI', 'ISM szolgáltatóipari index', 'A szolgáltató szektor állapotát mutatja, a gazdasági várakozásokra hat.'),
    ('Retail Sales m/m', 'Amerikai kiskereskedelmi forgalom', 'A fogyasztás ereje a gazdaság egyik fő mutatója.'),
    ('PPI m/m', 'Amerikai termelői árak (PPI)', 'Előre jelezheti az infláció alakulását.'),
    ('Average Hourly Earnings', 'Amerikai órabérek változása (havi)', 'A bérek növekedése az inflációra és a kamatvárakozásokra hat.'),
    ('Speaks', 'Fed-vezető beszéde', 'A Fed vezetőinek nyilatkozatai a kamatvárakozásokat mozgathatják.'),
]


def hu_ertek(s):
    if not s:
        return None
    s = str(s).replace('.', ',')
    for a, b in (('K', ' ezer'), ('M', ' millió'), ('B', ' milliárd')):
        if s.endswith(a):
            s = s[:-1] + b
    return s


def f_naptar():
    ev = []
    for hét in ('thisweek', 'nextweek'):
        try:
            ev += get(f'https://nfs.faireconomy.media/ff_calendar_{hét}.json')
        except Exception as e:
            if hét == 'thisweek':
                raise
    out = []
    for x in ev:
        if x.get('impact') != 'High' or x.get('country') not in ('USD', 'EUR'):
            continue
        cim = x.get('title') or ''
        hit = next((h for h in NAPTAR_HU if h[0] in cim), None)
        if x.get('country') == 'EUR' and not (hit and hit[0] == 'Main Refinancing Rate'):
            continue
        if not hit:
            hit = (cim, cim + ' (USA)', 'Fontos amerikai gazdasági adat, nagyobb kilengést hozhat.')
        if hit[0] == 'Speaks':
            hit = (cim, ('Powell, a Fed elnökének beszéde' if 'Powell' in cim or 'Fed Chair' in cim else 'Fed-vezető beszéde'), hit[2])
        out.append({'ido': x.get('date'), 'cim': hit[1], 'miert': hit[2],
                    'varhato': hu_ertek(x.get('forecast')), 'elozo': hu_ertek(x.get('previous'))})
    out.sort(key=lambda e: e['ido'] or '')
    return out[:14]


def main():
    try:
        regi = json.load(open(KI))
    except Exception:
        regi = {}
    out = {}
    resz('huf', f_huf, out)
    resz('fng', f_fng, out)
    resz('btcnet', f_btcnet, out)
    resz('hl', f_hl, out)
    resz('etf', f_etf, out)
    resz('naptar', f_naptar, out)
    most = int(time.time() * 1000)
    frissitve = {}
    regi_ido = regi.get('frissitve') or {}
    for k in ('huf', 'fng', 'btcnet', 'hl', 'etf', 'naptar'):
        if k in out:
            frissitve[k] = most
        elif k in regi:
            # Régi érték csak addig marad kint, amíg nem túl régi; utána inkább eltűnik a doboz,
            # mint hogy elavult adat látsszon friss időbélyeggel. (Régi fájlnál, ahol nincs mező, a fájl ts-e számít.)
            ido = regi_ido.get(k) or regi.get('ts') or 0
            if 0 <= most - ido <= MAX_KOR[k]:
                out[k] = regi[k]
                frissitve[k] = ido
                out.setdefault('regi', []).append(k)
            else:
                out.setdefault('lejart', []).append(k)
    out['frissitve'] = frissitve
    out['ts'] = most
    out['hibak'] = hibak
    os.makedirs(os.path.dirname(KI) or '.', exist_ok=True)
    with open(KI, 'w') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    print('kész', KI, 'hibák:', hibak)


if __name__ == '__main__':
    main()
, '').replace('£', '').replace('€', '').strip()
        try:
            v = float(tot)
            if neg:
                v = -abs(v)
        except ValueError:
            continue
        sorok.append({'nap': time.strftime('%Y-%m-%d', time.strptime(cs[0], '%d %b %Y')), 'millio': v})
    if not sorok:
        raise ValueError('nincs ETF sor')
    sorok = sorok[-30:]
    return {'napok': sorok, 'het': round(sum(s['millio'] for s in sorok[-5:]), 1), 'forras': 'Farside Investors'}


# Gazdasági naptár: ForexFactory nyilvános heti JSON (ingyenes). Csak a nagy hatású amerikai adatok és a Fed/EKB.
NAPTAR_HU = [
    ('FOMC Press Conference', 'Fed sajtótájékoztató', 'A Fed elnökének szavai gyakran nagyobbat mozdítanak, mint maga a kamatdöntés.'),
    ('FOMC Statement', 'Fed közlemény', 'A Fed üzenete a kamatok jövőjéről a kockázatos eszközök, így a kripto árát is mozgatja.'),
    ('FOMC Economic Projections', 'Fed gazdasági előrejelzés', 'Megmutatja, hány kamatcsökkentést vár a Fed, ez erősen hat a piacra.'),
    ('FOMC Meeting Minutes', 'Fed ülés jegyzőkönyve', 'Részletek a Fed legutóbbi üléséről, utalhat a következő lépésekre.'),
    ('Federal Funds Rate', 'Fed kamatdöntés', 'A legfontosabb esemény: a dollár kamata a kripto árát is erősen befolyásolja.'),
    ('Main Refinancing Rate', 'EKB kamatdöntés', 'Az euró kamata az európai piacokra és a dollár árfolyamára is hat.'),
    ('Core CPI m/m', 'Amerikai maginfláció (havi)', 'Ha az infláció magasabb a vártnál, később jöhet kamatcsökkentés, ez nyomhatja az árakat.'),
    ('CPI m/m', 'Amerikai infláció (havi)', 'Az inflációs adat a kamatvárakozásokon keresztül hat a kriptopiacra.'),
    ('CPI y/y', 'Amerikai infláció (éves)', 'Az inflációs adat a kamatvárakozásokon keresztül hat a kriptopiacra.'),
    ('Core PCE Price Index m/m', 'PCE maginfláció (a Fed kedvenc mutatója)', 'A Fed ezt az inflációs mutatót figyeli a legjobban.'),
    ('ADP Non-Farm Employment Change', 'ADP foglalkoztatási jelentés', 'Előzetes jelzés a munkaerőpiacról, a kamatvárakozásokat mozgathatja.'),
    ('Non-Farm Employment Change', 'Amerikai munkaerőpiaci jelentés (NFP)', 'Havonta az egyik legnagyobb piacmozgató adat, nagy kilengést hozhat.'),
    ('Unemployment Rate', 'Amerikai munkanélküliségi ráta', 'A munkaerőpiac állapota a Fed kamatdöntéseit befolyásolja.'),
    ('Unemployment Claims', 'Heti munkanélküli segélykérelmek', 'Heti jelzés a munkaerőpiacról.'),
    ('JOLTS Job Openings', 'Amerikai álláshelyek (JOLTS)', 'A munkaerő-kereslet mutatója, a kamatvárakozásokra hat.'),
    ('Advance GDP q/q', 'Amerikai GDP (első becslés)', 'A gazdasági növekedés üteme a teljes piac hangulatát befolyásolja.'),
    ('Prelim GDP q/q', 'Amerikai GDP (második becslés)', 'A gazdasági növekedés üteme a teljes piac hangulatát befolyásolja.'),
    ('Final GDP q/q', 'Amerikai GDP (végleges)', 'A gazdasági növekedés üteme a teljes piac hangulatát befolyásolja.'),
    ('ISM Manufacturing PMI', 'ISM feldolgozóipari index', 'Az ipar állapotát mutatja, a gazdasági várakozásokra hat.'),
    ('ISM Services PMI', 'ISM szolgáltatóipari index', 'A szolgáltató szektor állapotát mutatja, a gazdasági várakozásokra hat.'),
    ('Retail Sales m/m', 'Amerikai kiskereskedelmi forgalom', 'A fogyasztás ereje a gazdaság egyik fő mutatója.'),
    ('PPI m/m', 'Amerikai termelői árak (PPI)', 'Előre jelezheti az infláció alakulását.'),
    ('Average Hourly Earnings', 'Amerikai órabérek változása (havi)', 'A bérek növekedése az inflációra és a kamatvárakozásokra hat.'),
    ('Speaks', 'Fed-vezető beszéde', 'A Fed vezetőinek nyilatkozatai a kamatvárakozásokat mozgathatják.'),
]


def hu_ertek(s):
    if not s:
        return None
    s = str(s).replace('.', ',')
    for a, b in (('K', ' ezer'), ('M', ' millió'), ('B', ' milliárd')):
        if s.endswith(a):
            s = s[:-1] + b
    return s


def f_naptar():
    ev = []
    for hét in ('thisweek', 'nextweek'):
        try:
            ev += get(f'https://nfs.faireconomy.media/ff_calendar_{hét}.json')
        except Exception as e:
            if hét == 'thisweek':
                raise
    out = []
    for x in ev:
        if x.get('impact') != 'High' or x.get('country') not in ('USD', 'EUR'):
            continue
        cim = x.get('title') or ''
        hit = next((h for h in NAPTAR_HU if h[0] in cim), None)
        if x.get('country') == 'EUR' and not (hit and hit[0] == 'Main Refinancing Rate'):
            continue
        if not hit:
            hit = (cim, cim + ' (USA)', 'Fontos amerikai gazdasági adat, nagyobb kilengést hozhat.')
        if hit[0] == 'Speaks':
            hit = (cim, ('Powell, a Fed elnökének beszéde' if 'Powell' in cim or 'Fed Chair' in cim else 'Fed-vezető beszéde'), hit[2])
        out.append({'ido': x.get('date'), 'cim': hit[1], 'miert': hit[2],
                    'varhato': hu_ertek(x.get('forecast')), 'elozo': hu_ertek(x.get('previous'))})
    out.sort(key=lambda e: e['ido'] or '')
    return out[:14]


def main():
    try:
        regi = json.load(open(KI))
    except Exception:
        regi = {}
    out = {}
    resz('huf', f_huf, out)
    resz('fng', f_fng, out)
    resz('btcnet', f_btcnet, out)
    resz('hl', f_hl, out)
    resz('etf', f_etf, out)
    resz('naptar', f_naptar, out)
    most = int(time.time() * 1000)
    frissitve = {}
    regi_ido = regi.get('frissitve') or {}
    for k in ('huf', 'fng', 'btcnet', 'hl', 'etf', 'naptar'):
        if k in out:
            frissitve[k] = most
        elif k in regi:
            # Régi érték csak addig marad kint, amíg nem túl régi; utána inkább eltűnik a doboz,
            # mint hogy elavult adat látsszon friss időbélyeggel. (Régi fájlnál, ahol nincs mező, a fájl ts-e számít.)
            ido = regi_ido.get(k) or regi.get('ts') or 0
            if 0 <= most - ido <= MAX_KOR[k]:
                out[k] = regi[k]
                frissitve[k] = ido
                out.setdefault('regi', []).append(k)
            else:
                out.setdefault('lejart', []).append(k)
    out['frissitve'] = frissitve
    out['ts'] = most
    out['hibak'] = hibak
    os.makedirs(os.path.dirname(KI) or '.', exist_ok=True)
    with open(KI, 'w') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    print('kész', KI, 'hibák:', hibak)


if __name__ == '__main__':
    main()
