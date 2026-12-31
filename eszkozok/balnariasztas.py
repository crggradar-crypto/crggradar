# CRGG Radar – magyar bálnariasztás a Telegram-csoportba (kb. 20 percenként fut, az időzítő indítja).
#
# Mit figyel (csak ingyenes, nyilvános, kulcs nélküli forrásokból):
#   1. Hyperliquid: a legnagyobb tárcák (ranglista szerinti top 40) pozícióit. Riaszt, ha valaki legalább
#      25 millió dolláros pozíciót nyit, bővít, zár, megfordít, vagy ha likvidálják (akkor is, ha ez legfeljebb
#      6 óra alatt, több lépésben történik).
#   2. Bitcoin-lánc (blockchain.info): legalább 150 millió dolláros tranzakció egy új blokkban.
#   3. Ethereum-lánc (nyilvános RPC): legalább 100 millió dolláros ETH-utalás, és legalább 500 millió dolláros
#      USDT/USDC kibocsátás vagy kivonás.
#   4. Likvidációk (OKX nyilvános API): egyetlen legalább 5 millió dolláros likvidáció, vagy egy óra alatt
#      felgyűlő „likvidációs hullám” coinonként.
# Minden tételhez egymondatos, közérthető magyar magyarázat és link a megfelelő Akadémia-leckére jár.
#
# A bálnaposzt szándékosan háttérben marad a csatorna többi tartalma mellett (Guy kérése, 2026-12-31).
# Spamkorlát: 24 óránként legfeljebb MAX_NAPONTA poszt, egy posztban legfeljebb MAX_TETEL tétel (a legnagyobbak),
# ugyanarra az eseményre hűlési idő. Éjjel (0–7 óra, budapesti idő) hang nélkül küld.
# Az első futás csak felveszi a kiinduló állapotot, nem posztol.
# Állapot: az ALLAPOT fájl (a workflow egy külön ágon, a „balnariasztas-allapot”-on őrzi, nem a main-en).
# Ha a TOKEN / CHAT nincs beállítva, csak kiírja a naplóba, mit küldene.
# Ez tájékoztatás, nem befektetési tanács: nem ad vételi vagy eladási jelzést.
import argparse, json, os, sys, time, html, urllib.request, urllib.parse, re
from datetime import datetime, timezone, timedelta

ALLAPOT = os.environ.get('ALLAPOT', 'adat/balnariasztas.json')
UA = {'User-Agent': 'Mozilla/5.0 (compatible; CRGGRadar/1.0; +https://crggradar.hu)', 'Accept': 'application/json'}
OLDAL = 'https://crggradar.hu'
LECKE = {
    'balna': '/akademia/balnafigyeles/',
    'likvid': '/akademia/long-short-tokeattetel/',
    'stable': '/akademia/altcoinok-stablecoinok-rwa/',
    'lanc': '/akademia/blokklanc/',
}

# Küszöbök (dollárban)
HL_POZ = 25_000_000
HL_ALAP_MAX = 6 * 3600     # ennyi ideig gyűjtjük egy pozíció apránkénti változását
HL_TARCAK = 40
LANC_USD = 150_000_000     # bitcoin
ETH_USD = 100_000_000
STABLE_USD = 500_000_000
OKX_EGY = 5_000_000
OKX_HULLAM = {'BTC': 15_000_000, 'ETH': 10_000_000, 'SOL': 5_000_000, 'HYPE': 5_000_000}
OKX_ABLAK = 3600

# Spamkorlát
MAX_NAPONTA = 1
MAX_TETEL = 2
HULES = 24 * 3600         # ugyanaz az esemény-kulcs ennyi ideig nem jön újra
HULLAM_HULES = 12 * 3600  # likvidációs hullám coinonként és oldalanként

HL_INFO = 'https://api.hyperliquid.xyz/info'
HL_RANGLISTA = 'https://stats-data.hyperliquid.xyz/Mainnet/leaderboard'
ETH_RPC = ['https://ethereum-rpc.publicnode.com', 'https://eth.llamarpc.com', 'https://cloudflare-eth.com']
USDT = '0xdac17f958d2ee523a2206206994597c13d831ec7'
USDC = '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48'
T_TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
T_ISSUE = '0xcb8241adb0c3fdb35b70c24ce35c5eb0c17af7431c99f827d44a445ca624176a'
T_REDEEM = '0x702d5967f45f6513a38ffc42d6ba9bf230bd40e8f53b16363c7eb4fd2deb9a44'
NULLA32 = '0x' + '0' * 64
CIM_MINTA = re.compile(r'^0x[0-9a-fA-F]{40}$')
COIN_MINTA = re.compile(r'^[A-Za-z0-9]{1,12}$')
BUDAPEST = timezone(timedelta(hours=1))  # téli idő; nyáron egy órával eltolódik a csendes sáv, ez elfogadható


def get(url, data=None, timeout=30, probal=2):
    h = dict(UA)
    if data is not None:
        data = json.dumps(data).encode()
        h['Content-Type'] = 'application/json'
    err = None
    for p in range(probal):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa
            err = e
            time.sleep(2 + 3 * p)
    raise err


# ---------- formázás ----------

def szam(x, tiz=0):
    return f'{x:,.{tiz}f}'.replace(',', ' ').replace('.', ',')


def penz(v):
    v = abs(v)
    if v >= 1e9:
        return f'{szam(v / 1e9, 2)} milliárd dollár'
    if v >= 1e6:
        return f'{szam(v / 1e6, 1)} millió dollár'
    return f'{szam(v)} dollár'


def penz_jelzo(v):
    """Jelzőként: „7,9 millió dolláros”."""
    return penz(v) + 'os'


def nevelo(coin):
    """Névelő a coin neve elé: „az ETH”, „az XRP”, „a BTC”."""
    return 'az' if coin[:1].upper() in 'AEIOUX' else 'a'


def ar(px):
    return szam(px, 2 if px < 100 else 0) + ' dollár'


def linkek(*par):
    return ' · '.join(f'<a href="{html.escape(u, quote=True)}">{html.escape(t)}</a>' for t, u in par)


def lecke(nev):
    return ('Mit jelent ez?', OLDAL + LECKE[nev])


def esemeny(kulcs, ertek, cim, mondat, link, hules=HULES):
    return {'kulcs': kulcs, 'ertek': float(ertek), 'hules': hules,
            'szoveg': f'<b>{cim}</b>\n{mondat}\n{link}'}


IRANY_MAGY = {
    'long': 'A long az ár emelkedésére fogad, de lehet fedezeti ügylet is, ezért nem biztos irányjelzés.',
    'short': 'A short az ár esésére fogad, de lehet fedezeti ügylet is (pl. máshol tartott coinok védelme), ezért nem biztos irányjelzés.',
}


# ---------- 1. Hyperliquid bálnák ----------

def hl_arak():
    meta, ctx = get(HL_INFO, {'type': 'metaAndAssetCtxs'})
    return {u['name']: float(c['markPx']) for u, c in zip(meta['universe'], ctx) if c.get('markPx')}


def hl_tarcak(all_, most):
    hl = all_.setdefault('hl', {})
    if hl.get('tarcak') and most - hl.get('tarcak_ido', 0) < 12 * 3600:
        return hl['tarcak']
    try:
        lb = get(HL_RANGLISTA, timeout=90)
        rows = lb if isinstance(lb, list) else (lb.get('leaderboardRows') or [])
        rows = sorted((r for r in rows if isinstance(r, dict)), key=lambda r: float(r.get('accountValue') or 0), reverse=True)
        t = [str(r.get('ethAddress')).lower() for r in rows if CIM_MINTA.match(str(r.get('ethAddress') or ''))][:HL_TARCAK]
        if t:
            hl['tarcak'], hl['tarcak_ido'] = t, most
    except Exception as e:
        print('Hyperliquid ranglista hiba:', type(e).__name__, e, file=sys.stderr)
    return hl.get('tarcak') or []


def hl_pozik(st):
    out = {}
    for p in st.get('assetPositions', []):
        q = p.get('position', {})
        coin = str(q.get('coin') or '')
        szi = float(q.get('szi') or 0)
        if not szi or not COIN_MINTA.match(coin):
            continue
        out[coin] = {'szi': szi, 'ertek': float(q.get('positionValue') or 0), 'belepo': float(q.get('entryPx') or 0),
                     'tokeattetel': (q.get('leverage') or {}).get('value'),
                     'likvid': float(q['liquidationPx']) if q.get('liquidationPx') else None}
    return out


def hl_kotesek(cim, coin, ota_ms):
    """A tárca kötései egy coinon az előző ellenőrzés óta: (likvidálták-e, realizált eredmény)."""
    try:
        f = get(HL_INFO, {'type': 'userFillsByTime', 'user': cim, 'startTime': int(ota_ms)}, timeout=20)
    except Exception:
        return False, None
    f = [x for x in f if x.get('coin') == coin]
    if not f:
        return False, None
    return any(x.get('liquidation') for x in f), sum(float(x.get('closedPnl') or 0) for x in f)


def hl_valtozas(cim, coin, regi, uj, px, ota_ms, kotesek=hl_kotesek):
    """Egy tárca egy coinjának pozícióváltozásából esemény(eke)t készít."""
    r_szi = regi['szi'] if regi else 0.0
    u_szi = uj['szi'] if uj else 0.0
    if r_szi == u_szi:
        return []
    ki = []
    tarca = ('Tárca', f'https://hypurrscan.io/address/{cim}')
    rovid = cim[:6] + '…' + cim[-4:]
    r_ir = 'long' if r_szi > 0 else 'short'
    u_ir = 'long' if u_szi > 0 else 'short'
    r_ertek = abs(r_szi) * px
    u_ertek = uj['ertek'] if uj else 0.0

    def nyitas():
        tok = f'{uj["tokeattetel"]}x tőkeáttétellel, ' if uj.get('tokeattetel') else ''
        lik = f'likvidációs ár: {ar(uj["likvid"])}' if uj.get('likvid') else 'likvidációs ár: nem elérhető'
        return esemeny(f'hl:{cim}:{coin}:nyit:{u_ir}', u_ertek, f'🐋 Hyperliquid-bálna: új {penz_jelzo(u_ertek)} {coin} {u_ir}',
                       f'A {rovid} tárca {coin} {u_ir} pozíciót nyitott {ar(px)} körül ({tok}{lik}). {IRANY_MAGY[u_ir]}',
                       linkek(tarca, lecke('balna')))

    def zaras():
        likv, pnl = kotesek(cim, coin, ota_ms)
        if likv:
            return esemeny(f'hl:{cim}:{coin}:likv', r_ertek, f'💥 Likvidálták egy Hyperliquid-bálna {penz_jelzo(r_ertek)} {coin} {r_ir} pozícióját',
                           f'A tőzsde kényszerrel zárta a {rovid} tárca pozícióját, mert az ár annyira ellene mozdult, hogy elfogyott a fedezete; '
                           'ez a tőkeáttétel legnagyobb kockázata.', linkek(tarca, lecke('likvid')))
        ered = ''
        if pnl:
            ered = f', {szam(abs(pnl) / 1e6, 1)} millió dollár {"nyereséggel" if pnl > 0 else "veszteséggel"}' if abs(pnl) >= 1e5 else ''
        return esemeny(f'hl:{cim}:{coin}:zar', r_ertek, f'🐋 Hyperliquid-bálna lezárt egy {penz_jelzo(r_ertek)} {coin} {r_ir} pozíciót',
                       f'A {rovid} tárca {ar(px)} körül kiszállt a pozícióból{ered}. Hogy utána merre megy az ár, abból ez nem derül ki: '
                       'a zárás lehet nyereségrealizálás vagy egyszerű kockázatcsökkentés.', linkek(tarca, lecke('balna')))

    if r_szi == 0:
        if u_ertek >= HL_POZ:
            ki.append(nyitas())
    elif u_szi == 0:
        if r_ertek >= HL_POZ:
            ki.append(zaras())
    elif (r_szi > 0) != (u_szi > 0):
        if r_ertek >= HL_POZ and u_ertek >= HL_POZ:
            ki.append(esemeny(f'hl:{cim}:{coin}:fordit:{u_ir}', max(r_ertek, u_ertek),
                              f'🔄 Hyperliquid-bálna megfordult: {coin} {r_ir} → {u_ir}, {penz(u_ertek)}',
                              f'A {rovid} tárca lezárta {penz(r_ertek)} értékű {r_ir} pozícióját, és helyette {penz(u_ertek)} értékű {u_ir} pozíciót nyitott. '
                              f'{IRANY_MAGY[u_ir]}', linkek(tarca, lecke('balna'))))
        elif r_ertek >= HL_POZ:
            ki.append(zaras())
        elif u_ertek >= HL_POZ:
            ki.append(nyitas())
    else:
        valt = (abs(u_szi) - abs(r_szi)) * px
        if valt >= HL_POZ:
            ki.append(esemeny(f'hl:{cim}:{coin}:bovit:{u_ir}', valt, f'🐋 Hyperliquid-bálna bővítette {nevelo(coin)} {coin} {u_ir} pozícióját: +{penz(valt)}',
                              f'A {rovid} tárca {coin} {u_ir} pozíciója {penz(r_ertek)} értékről {penz(u_ertek)} értékre nőtt. {IRANY_MAGY[u_ir]}',
                              linkek(tarca, lecke('balna'))))
        elif -valt >= HL_POZ:
            ki.append(esemeny(f'hl:{cim}:{coin}:csokkent:{u_ir}', -valt, f'🐋 Hyperliquid-bálna csökkentette {nevelo(coin)} {coin} {u_ir} pozícióját: −{penz(-valt)}',
                              f'A {rovid} tárca {coin} {u_ir} pozíciója {penz(r_ertek)} értékről {penz(u_ertek)} értékre csökkent, ami részleges kiszállás vagy kockázatcsökkentés.',
                              linkek(tarca, lecke('balna'))))
    return ki


def f_hyperliquid(all_, most, arak):
    hl = all_.setdefault('hl', {})
    tarcak = hl_tarcak(all_, most)
    elozo = hl.setdefault('poz', {})
    ki, uj_allapot = [], {}
    for cim in tarcak:
        try:
            st = get(HL_INFO, {'type': 'clearinghouseState', 'user': cim}, timeout=20)
        except Exception:
            if cim in elozo:
                uj_allapot[cim] = elozo[cim]
            continue
        most_poz = hl_pozik(st)
        # A viszonyítási alap addig marad, amíg riasztás nem lesz belőle, vagy HL_ALAP_MAX ideig: így az apránként
        # felépített nagy pozíció is látszik, pedig két ellenőrzés között mindig csak keveset változik.
        uj = uj_allapot[cim] = {}
        regi = elozo.get(cim)
        if regi is None:  # új tárca: csak kiinduló állapot
            uj.update({c: {'szi': p['szi'], 'ido': most} for c, p in most_poz.items()})
            continue
        for coin in set(regi) | set(most_poz):
            alap = dict(regi.get(coin) or {'szi': 0.0})
            alap.setdefault('ido', hl.get('ido') or most)
            px = arak.get(coin)
            e = hl_valtozas(cim, coin, alap, most_poz.get(coin), px, alap['ido'] * 1000) if px else []
            ki += e
            if e or most - alap['ido'] >= HL_ALAP_MAX:
                alap = {'szi': most_poz[coin]['szi'] if coin in most_poz else 0.0, 'ido': most}
            if alap['szi'] or coin in most_poz:
                uj[coin] = alap
        time.sleep(0.2)
    hl['poz'], hl['ido'] = uj_allapot, most
    return ki


# ---------- 2. Bitcoin-lánc ----------

def btc_tx_esemeny(tx, btc_px):
    """Mennyi BTC került olyan címre, amely nem szerepelt a bemenetek között (a visszajáró nélkül)."""
    be = {i.get('prev_out', {}).get('addr') for i in tx.get('inputs', [])}
    if None in be and len(be) == 1:
        return None  # coinbase (bányászjutalom)
    sat = sum(o.get('value', 0) for o in tx.get('out', []) if o.get('addr') and o.get('addr') not in be)
    btc = sat / 1e8
    usd = btc * btc_px
    if usd < LANC_USD:
        return None
    h = tx.get('hash', '')
    return esemeny(f'btc:{h}', usd, f'🔗 {szam(btc)} BTC ({penz(usd)}) mozdult meg a bitcoin-láncon',
                   'Egyetlen tranzakcióban került új címre: ez gyakran tőzsde vagy letétkezelő belső átrendezése, '
                   'de a piac figyeli, mert egy nagy tulajdonos vételére vagy eladására is utalhat.',
                   linkek(('Tranzakció', f'https://mempool.space/tx/{h}'), lecke('lanc')))


def f_bitcoin(all_, arak):
    btc_px = arak.get('BTC')
    if not btc_px:
        return []
    csucs = int(get('https://blockchain.info/latestblock')['height'])
    utolso = all_.get('btc_magassag')
    if not utolso or csucs - utolso > 6:
        all_['btc_magassag'] = csucs
        return []
    ki = []
    for m in range(utolso + 1, csucs + 1):
        d = get(f'https://blockchain.info/block-height/{m}?format=json', timeout=60)
        for b in d.get('blocks', []):
            if b.get('main_chain') is False:
                continue
            esk = [e for e in (btc_tx_esemeny(t, btc_px) for t in b.get('tx', [])[1:]) if e]
            ki += sorted(esk, key=lambda e: -e['ertek'])[:3]
        all_['btc_magassag'] = m
    return ki


# ---------- 3. Ethereum-lánc ----------

def rpc(metodus, param):
    err = None
    for url in ETH_RPC:
        try:
            r = get(url, {'jsonrpc': '2.0', 'id': 1, 'method': metodus, 'params': param}, timeout=25, probal=1)
            if 'result' in r:
                return r['result']
            err = RuntimeError(str(r.get('error'))[:200])
        except Exception as e:
            err = e
    raise err


def stable_esemeny(log):
    cim = log.get('address', '').lower()
    t = log.get('topics') or []
    ertek = int(log.get('data') or '0x0', 16) / 1e6
    if ertek < STABLE_USD or not t:
        return None
    if cim == USDT and t[0] == T_ISSUE:
        tok, uj = 'USDT', True
    elif cim == USDT and t[0] == T_REDEEM:
        tok, uj = 'USDT', False
    elif cim == USDC and t[0] == T_TRANSFER and len(t) >= 3 and t[1] == NULLA32:
        tok, uj = 'USDC', True
    elif cim == USDC and t[0] == T_TRANSFER and len(t) >= 3 and t[2] == NULLA32:
        tok, uj = 'USDC', False
    else:
        return None
    kiado = 'A Tether' if tok == 'USDT' else 'A Circle'
    if uj:
        cim_s, mondat = f'💵 {penz(ertek)} új {tok} jött létre', (
            f'{kiado} új stablecoint bocsátott ki, ami gyakran annak a jele, hogy friss pénz áramlik a kriptopiacra '
            '(bár egy része csak tartalékba kerül).')
    else:
        cim_s, mondat = f'🔥 {penz(ertek)} {tok} kivonva a forgalomból', (
            f'{kiado} beváltotta és megsemmisítette ezeket a tokeneket, ami gyakran azt jelzi, hogy pénz távozik a kriptopiacról.')
    h = log.get('transactionHash', '')
    return esemeny(f'stable:{h}:{log.get("logIndex")}', ertek, cim_s, mondat,
                   linkek(('Tranzakció', f'https://etherscan.io/tx/{h}'), lecke('stable')))


def eth_tx_esemeny(tx, eth_px):
    eth = int(tx.get('value') or '0x0', 16) / 1e18
    usd = eth * eth_px
    if usd < ETH_USD:
        return None
    h = tx.get('hash', '')
    return esemeny(f'eth:{h}', usd, f'🔗 {szam(eth)} ETH ({penz(usd)}) mozdult meg az Ethereum-láncon',
                   'Egyetlen utalásban ment át egyik címről a másikra: ez gyakran tőzsdei vagy letétkezelői átrendezés, '
                   'de egy nagy tulajdonos mozgására is utalhat.',
                   linkek(('Tranzakció', f'https://etherscan.io/tx/{h}'), lecke('lanc')))


def f_ethereum(all_, arak):
    csucs = int(rpc('eth_blockNumber', []), 16)
    utolso = all_.get('eth_blokk')
    if not utolso or csucs - utolso > 150:
        all_['eth_blokk'] = csucs
        return []
    if csucs <= utolso:
        return []
    ki = []
    tol, ig = hex(utolso + 1), hex(csucs)
    for cim, topics in ((USDC, [T_TRANSFER, NULLA32]), (USDC, [T_TRANSFER, None, NULLA32]), (USDT, [[T_ISSUE, T_REDEEM]])):
        for log in rpc('eth_getLogs', [{'fromBlock': tol, 'toBlock': ig, 'address': cim, 'topics': topics}]):
            e = stable_esemeny(log)
            if e:
                ki.append(e)
    eth_px = arak.get('ETH')
    if eth_px:
        for m in range(utolso + 1, csucs + 1):
            b = rpc('eth_getBlockByNumber', [hex(m), True]) or {}
            ki += [e for e in (eth_tx_esemeny(t, eth_px) for t in b.get('transactions', [])) if e]
            all_['eth_blokk'] = m
    all_['eth_blokk'] = csucs
    return ki


# ---------- 4. Likvidációk (OKX) ----------

def okx_ctval(all_, coin):
    cv = all_.setdefault('okx_ctval', {})
    if coin not in cv:
        d = get(f'https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={coin}-USDT-SWAP')
        cv[coin] = float(d['data'][0]['ctVal'])
    return cv[coin]


def okx_tetelek(valasz, coin, ctval):
    """(ts ms, likvidált oldal 'long'/'short', dollárérték) listát ad az OKX válaszából."""
    ki = []
    for d in valasz.get('data', []):
        if d.get('instId') != f'{coin}-USDT-SWAP':
            continue
        for x in d.get('details', []):
            oldal = x.get('posSide') or ('long' if x.get('side') == 'sell' else 'short')
            if oldal not in ('long', 'short'):
                continue
            ki.append((int(x['ts']), oldal, float(x['sz']) * ctval * float(x['bkPx'])))
    return ki


LIKV_MAGY = {
    'long': 'akik tőkeáttétellel az emelkedésre fogadtak, azoknak a tőzsde kényszerrel zárta a pozícióját, mert az ár ellenük mozdult; '
            'ezek a kényszereladások gyakran tovább gyorsítják az esést.',
    'short': 'akik tőkeáttétellel az esésre fogadtak, azoknak a tőzsde kényszerrel zárta a pozícióját, mert az ár ellenük mozdult; '
             'ezek a kényszervételek gyakran tovább gyorsítják az emelkedést.',
}


def okx_feldolgoz(all_, coin, tetelek, most):
    ok = all_.setdefault('okx', {})
    ablak = [w for w in all_.setdefault('okx_ablak', []) if w[0] >= (most - OKX_ABLAK) * 1000]
    utolso = ok.get(coin)
    ujak = [t for t in tetelek if utolso is None or t[0] > utolso]
    if tetelek:
        ok[coin] = max([t[0] for t in tetelek] + ([utolso] if utolso else []))
    ki = []
    if utolso is None:
        all_['okx_ablak'] = ablak
        return ki  # első futás: csak kiinduló állapot
    for ts, oldal, usd in ujak:
        ablak.append([ts, coin, oldal, usd])
        if usd >= OKX_EGY:
            ki.append(esemeny(f'okx:{coin}:{ts}:{oldal}', usd, f'💥 {penz(usd)} értékű {coin} {oldal} pozíciót likvidáltak',
                              f'Egyetlen tőzsdei pozíció (OKX) kényszerrel zárult: {LIKV_MAGY[oldal]}',
                              linkek(lecke('likvid'))))
    all_['okx_ablak'] = ablak
    for oldal in ('long', 'short'):
        ossz = sum(w[3] for w in ablak if w[1] == coin and w[2] == oldal)
        if ossz >= OKX_HULLAM.get(coin, 1e18):
            ki.append(esemeny(f'hullam:{coin}:{oldal}', ossz, f'🌊 Likvidációs hullám: {penz(ossz)} {coin} {oldal} egy óra alatt',
                              f'Az OKX-en az elmúlt órában ennyi {coin} {oldal} pozíció zárult kényszerrel: {LIKV_MAGY[oldal]} '
                              '(Ez csak egy tőzsde, a teljes piacon jóval több lehet.)',
                              linkek(lecke('likvid')), hules=HULLAM_HULES))
    return ki


def f_likvidaciok(all_, most):
    ki = []
    for coin in OKX_HULLAM:
        try:
            cv = okx_ctval(all_, coin)
            v = get(f'https://www.okx.com/api/v5/public/liquidation-orders?instType=SWAP&instFamily={coin}-USDT&state=filled&limit=100')
            ki += okx_feldolgoz(all_, coin, okx_tetelek(v, coin, cv), most)
        except Exception as e:
            print(f'OKX {coin} hiba:', type(e).__name__, e, file=sys.stderr)
    return ki


# ---------- spamkorlát és küldés ----------

def valogat(all_, esemenyek, most):
    """Kiszűri a hűlési időben lévőket, és a napi keret szerint kiválasztja, mi menjen ki."""
    kuldott = {k: v for k, v in all_.get('kuldott', {}).items() if most - v[0] < v[1]}
    posztok = [t for t in all_.get('posztok', []) if most - t < 24 * 3600]
    jo, latott = [], set()
    for e in sorted(esemenyek, key=lambda e: -e['ertek']):
        if e['kulcs'] in kuldott or e['kulcs'] in latott:
            continue
        latott.add(e['kulcs'])
        jo.append(e)
    for e in jo:
        kuldott[e['kulcs']] = [most, e['hules']]  # amit most kihagyunk, az később sem jön (elavulna)
    all_['kuldott'], all_['posztok'] = kuldott, posztok
    if not jo:
        return []
    if len(posztok) >= MAX_NAPONTA:
        print(f'A napi keret elfogyott, {len(jo)} tétel kimarad:', [e['kulcs'] for e in jo])
        return []
    if len(jo) > MAX_TETEL:
        print('Túl sok tétel, kimarad:', [e['kulcs'] for e in jo[MAX_TETEL:]])
    posztok.append(most)
    return jo[:MAX_TETEL]


def uzenet(tetelek):
    return ('🐋 <b>CRGG bálnariasztás</b>\n\n' + '\n\n'.join(e['szoveg'] for e in tetelek) +
            '\n\n🌐 <a href="' + OLDAL + '">crggradar.hu</a> – élő árfolyamok, bálnaradar, Akadémia'
            '\n\n<i>Tájékoztató adat, nem befektetési tanács és nem vételi vagy eladási jelzés.</i>')


def csendes(most):
    return datetime.fromtimestamp(most, BUDAPEST).hour < 7


def kuld(szoveg, most):
    tok, chat = os.environ.get('TOKEN'), os.environ.get('CHAT')
    if not (tok and chat):
        print('Nincs Telegram titok, nem küldtem el.')
        return
    adat = urllib.parse.urlencode({'chat_id': chat, 'text': szoveg, 'parse_mode': 'HTML',
                                   'disable_notification': 'true' if csendes(most) else 'false',
                                   'link_preview_options': json.dumps({'is_disabled': True})}).encode()
    urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{tok}/sendMessage', data=adat), timeout=30).read()
    print('Elküldve.')


def mentes(all_):
    d = os.path.dirname(ALLAPOT)
    if d:
        os.makedirs(d, exist_ok=True)
    json.dump(all_, open(ALLAPOT, 'w'), separators=(',', ':'))


def kor(all_):
    most = int(time.time())
    esemenyek = []
    try:
        arak = hl_arak()
    except Exception as e:
        print('Hyperliquid árak hiba:', type(e).__name__, e, file=sys.stderr)
        arak = {}
    for nev, fn in (('Hyperliquid', lambda: f_hyperliquid(all_, most, arak) if arak else []),
                    ('Bitcoin', lambda: f_bitcoin(all_, arak)),
                    ('Ethereum', lambda: f_ethereum(all_, arak)),
                    ('Likvidációk', lambda: f_likvidaciok(all_, most))):
        try:
            e = fn()
            print(f'{nev}: {len(e)} esemény')
            esemenyek += e
        except Exception as e:
            print(f'{nev} hiba:', type(e).__name__, e, file=sys.stderr)
    tetelek = valogat(all_, esemenyek, most)
    if tetelek:
        szoveg = uzenet(tetelek)
        print(szoveg)
        try:
            kuld(szoveg, most)
        except Exception as e:
            print('Telegram hiba:', type(e).__name__, e, file=sys.stderr)
    mentes(all_)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--korok', type=int, default=1, help='hány ellenőrzést futtasson egymás után')
    p.add_argument('--szunet', type=int, default=120, help='másodperc két ellenőrzés között')
    a = p.parse_args()
    try:
        all_ = json.load(open(ALLAPOT))
    except Exception:
        all_ = {}
    for i in range(a.korok):
        if i:
            time.sleep(a.szunet)
        kor(all_)


if __name__ == '__main__':
    main()
