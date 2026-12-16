"""CRGG Radar – további automatikus Telegram-posztok (GitHub Actions futtatja: telegram-extra.yml).

Módok (az első parancssori argumentum):
  makro   – heti makrónaptár hétfő reggel: a hét nagy hatású amerikai (és EKB) eseményei magyar idő szerint,
            röviden elmagyarázva, mit jelentenek a kriptóra.
  unlock  – token-unlock figyelmeztetés: ha egy ismert coinból a következő ~3 napban sok új token szabadul fel
            (DefiLlama nyilvános adatai alapján). Csak akkor posztol, ha van ilyen.
  fng     – félelem és kapzsiság index: csak akkor posztol, ha az index szélsőséges sávba lép (≤ 20 vagy ≥ 80),
            vagy egyéves csúcsra / mélypontra ér. Legfeljebb 3 naponta egyszer.
  etf     – napi ETF-pénzáramlás: az előző kereskedési nap bitcoin- és ether-ETF nettó áramlása (Farside).
  heti    – vasárnap esti heti összefoglaló: BTC/ETH heti mozgása, a top 100 nyertesei és vesztesei, hangulat,
            ETF-hét, a jövő hét fontos eseményei és egy Akadémia-lecke.
  ado     – szezonális adós emlékeztető az /ado/ kalkulátorra (csak a naptárban megadott napokon posztol).
  napi    – a napi ellenőrzés: fng, unlock és ado egymás után (mindegyik csak akkor posztol, ha kell).

Környezeti változók:
  TOKEN, CHAT – a bot tokenje és a csatorna; ha bármelyik üres, csak kiírja, mit küldene (próbafuttatás).
  ALLAPOT     – az állapotfájl (JSON) útja: mit küldtünk már ki, hogy semmi ne menjen ki kétszer.
  MAI         – elhagyható, ÉÉÉÉ-HH-NN: teszteléshez ezt a napot tekinti mainak (az ado módhoz).
Csak a Python standard könyvtárát használja. Minden poszt magyarul, „Nem befektetési tanács” zárással.
"""
import datetime as dt, html, json, os, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra_adatok import NAPTAR_HU, etf_sorok, get, hu_ertek  # noqa: E402
from akademia_leckek import LECKEK  # noqa: E402

BP = ZoneInfo('Europe/Budapest')
ALAP = 'https://crggradar.hu'
NAPOK = ['hétfő', 'kedd', 'szerda', 'csütörtök', 'péntek', 'szombat', 'vasárnap']
HO = ['január', 'február', 'március', 'április', 'május', 'június', 'július', 'augusztus', 'szeptember', 'október',
      'november', 'december']
HO_R = ['jan.', 'febr.', 'márc.', 'ápr.', 'máj.', 'jún.', 'júl.', 'aug.', 'szept.', 'okt.', 'nov.', 'dec.']
NEM_TANACS = '<i>Nem befektetési tanács.</i>'
e = html.escape


# ---------- közös segédek ----------

def szam(x, tiz=0):
    return f'{x:,.{tiz}f}'.replace(',', ' ').replace('.', ',')


def elojel(x, tiz=1):
    return ('+' if x > 0 else '−' if x < 0 else '') + szam(abs(x), tiz)


def dollar(x):
    """Dollárösszeg rövid magyar alakban: 1,2 milliárd / 350 millió / 12 345."""
    a = abs(x)
    if a >= 1e9:
        return f'{szam(x / 1e9, 1)} milliárd dollár'
    if a >= 1e6:
        return f'{szam(x / 1e6, 0 if a >= 1e8 else 1)} millió dollár'
    return f'{szam(x, 0)} dollár'


def ar(x):
    return '$' + szam(x, 0 if x >= 100 else 2 if x >= 1 else 4)


def nap_hu(d, hosszu=True):
    return f'{HO[d.month - 1]} {d.day}.' if hosszu else f'{HO_R[d.month - 1]} {d.day}.'


def idoszak(a, b):
    """december 14–18. / december 28. – január 1."""
    return f'{HO[a.month - 1]} {a.day}–{b.day}.' if a.month == b.month else f'{nap_hu(a)} – {nap_hu(b)}'


def lecke(slug):
    L = next((x for x in LECKEK if x['slug'] == slug), None)
    return f'<a href="{ALAP}/akademia/{slug}/">{e(L["cim"]) if L else "CRGG Akadémia"}</a>'


def most_bp():
    return dt.datetime.now(BP)


def mai_nap():
    m = os.environ.get('MAI')
    return dt.date.fromisoformat(m) if m else most_bp().date()


def allapot_betolt():
    try:
        return json.load(open(os.environ.get('ALLAPOT') or 'telegram-extra.json'))
    except Exception:
        return {}


def allapot_ment(a):
    json.dump(a, open(os.environ.get('ALLAPOT') or 'telegram-extra.json', 'w'), ensure_ascii=False, separators=(',', ':'))


def kuld(szoveg, elonezet=None):
    """Elküldi az üzenetet. Igaz, ha ténylegesen elment (próbafuttatásnál hamis)."""
    print('-' * 60 + '\n' + szoveg + '\n' + '-' * 60 + f'\n({len(szoveg)} karakter)')
    tok, chat = (os.environ.get('TOKEN') or '').strip(), (os.environ.get('CHAT') or '').strip()
    if not (tok and chat):
        print('Nincs Telegram titok (próbafuttatás), nem küldtem el.')
        return False
    h = most_bp().hour
    lp = {'url': elonezet, 'prefer_small_media': True} if elonezet else {'is_disabled': True}
    adat = urllib.parse.urlencode({'chat_id': chat, 'text': szoveg, 'parse_mode': 'HTML',
                                   'disable_notification': 'true' if h < 7 or h >= 22 else 'false',
                                   'link_preview_options': json.dumps(lp)}).encode()
    with urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{tok}/sendMessage', data=adat),
                                timeout=30) as r:
        v = json.load(r)
    if not v.get('ok'):
        raise SystemExit(f'Telegram hiba: {v.get("description")}')
    print('Elküldve.')
    return True


# ---------- 1. heti makrónaptár ----------

# Melyik eseménytípus magyarázata a legfontosabb (a poszt végén legfeljebb 4 magyarázat szerepel).
MAKRO_SULY = ['Federal Funds Rate', 'FOMC', 'CPI', 'Non-Farm', 'PCE', 'Main Refinancing Rate', 'Unemployment Rate',
              'GDP', 'Retail Sales', 'PPI', 'ISM', 'JOLTS', 'ADP', 'Average Hourly', 'Unemployment Claims']


def makro_esemenyek(nyers):
    out, latott = [], set()
    for x in nyers:
        if x.get('impact') != 'High' or x.get('country') not in ('USD', 'EUR'):
            continue
        cim = x.get('title') or ''
        hit = next((h for h in NAPTAR_HU if h[0] in cim), None)
        if x.get('country') == 'EUR' and not (hit and hit[0] == 'Main Refinancing Rate'):
            continue
        if hit and hit[0] == 'Speaks':  # csak a Fed elnökének beszéde fér be, a többi Fed-vezetőé túl gyakori
            if not ('Powell' in cim or 'Fed Chair' in cim):
                continue
            hit = (hit[0], 'A Fed elnökének beszéde', hit[2])
        if not hit:
            hit = (cim, cim + ' (USA)', 'Fontos amerikai gazdasági adat, nagyobb kilengést hozhat.')
        try:
            ido = dt.datetime.fromisoformat(str(x.get('date')).replace('Z', '+00:00')).astimezone(BP)
        except (TypeError, ValueError):
            continue
        k = (hit[1], ido)
        if k in latott:
            continue
        latott.add(k)
        out.append({'ido': ido, 'kulcs': hit[0], 'cim': hit[1], 'miert': hit[2],
                    'varhato': hu_ertek(x.get('forecast')), 'elozo': hu_ertek(x.get('previous'))})
    out.sort(key=lambda v: v['ido'])
    return out


def makro(a):
    ma = mai_nap()
    het = ma.isocalendar()[:2]
    if a.get('makro') == f'{het[0]}-{het[1]}':
        print('Ezt a hetet már kiküldtük.'); return
    ev = [v for v in makro_esemenyek(get('https://nfs.faireconomy.media/ff_calendar_thisweek.json'))
          if v['ido'].date() >= ma]
    hetfo = ma - dt.timedelta(days=ma.weekday())
    pentek = hetfo + dt.timedelta(days=4)
    cim = f'📅 <b>Heti makrónaptár – {idoszak(hetfo, pentek)}</b>'
    if not ev:
        szoveg = (cim + '\n\nEzen a héten nincs kiemelt amerikai gazdasági adat vagy kamatdöntés a naptárban. '
                  'Ilyenkor a kriptopiacot inkább a saját hírei (ETF-áramlás, szabályozás, nagy szereplők) mozgatják.\n\n'
                  f'📚 {lecke("makronaptar")}\n\n{NEM_TANACS}')
    else:
        sorok, nap = [], None
        for v in ev[:16]:
            if v['ido'].date() != nap:
                nap = v['ido'].date()
                sorok.append(f'\n<b>{NAPOK[nap.weekday()].capitalize()}, {nap_hu(nap, False)}</b>')
            reszlet = ', '.join(x for x in (f'várható: {v["varhato"]}' if v['varhato'] else '',
                                            f'előző: {v["elozo"]}' if v['elozo'] else '') if x)
            sorok.append(f'• {v["ido"]:%H:%M} – {e(v["cim"])}' + (f' <i>({e(reszlet)})</i>' if reszlet else ''))
        magy, latott = [], set()
        for minta in MAKRO_SULY:
            for v in ev:
                if minta in v['kulcs'] and v['miert'] not in latott and len(magy) < 4:
                    latott.add(v['miert'])
                    magy.append(f'• <b>{e(v["cim"])}:</b> {e(v["miert"])}')
        szoveg = (cim + '\n\nA hét fontos gazdasági eseményei magyar idő szerint. Ezek körül a kriptopiacon is '
                  'nagyobb kilengések szoktak lenni.\n' + '\n'.join(sorok) +
                  '\n\n<b>Mit jelentenek ezek a kriptóra?</b>\n' + '\n'.join(magy) +
                  f'\n\n📚 Részletesen: {lecke("makronaptar")}\n\n{NEM_TANACS}')
    if kuld(szoveg):
        a['makro'] = f'{het[0]}-{het[1]}'


# ---------- 2. token-unlockok ----------

# DefiLlama emissions azonosító -> (ticker, CoinGecko azonosító). Csak ismert, nagyobb coinok.
UNLOCK_COINOK = {
    'aptos': ('APT', 'aptos'), 'arbitrum': ('ARB', 'arbitrum'), 'avalanche': ('AVAX', 'avalanche-2'),
    'celestia': ('TIA', 'celestia'), 'ethena': ('ENA', 'ethena'), 'jupiter': ('JUP', 'jupiter-exchange-solana'),
    'hyperliquid': ('HYPE', 'hyperliquid'), 'layerzero': ('ZRO', 'layerzero'), 'optimism-foundation': ('OP', 'optimism'),
    'ondo-finance': ('ONDO', 'ondo-finance'), 'eigencloud': ('EIGEN', 'eigenlayer'), 'berachain': ('BERA', 'berachain-bera'),
    'monad': ('MON', 'monad'), 'near-protocol': ('NEAR', 'near'), 'kaito': ('KAITO', 'kaito'), 'pendle': ('PENDLE', 'pendle'),
    'official-trump': ('TRUMP', 'official-trump'), 'movement': ('MOVE', 'movement'), 'immutablex': ('IMX', 'immutable-x'),
    'dydx': ('DYDX', 'dydx-chain'), 'aethir': ('ATH', 'aethir'), 'grass': ('GRASS', 'grass'), 'plasma': ('XPL', 'plasma'),
    'sui': ('SUI', 'sui'), 'sei': ('SEI', 'sei-network'), 'starknet': ('STRK', 'starknet'), 'worldcoin': ('WLD', 'worldcoin-wld'),
    'wormhole': ('W', 'wormhole'), 'zksync': ('ZK', 'zksync'), 'pyth-network': ('PYTH', 'pyth-network'),
    'polkadot': ('DOT', 'polkadot'), 'chainlink': ('LINK', 'chainlink'), 'injective-orderbook': ('INJ', 'injective-protocol'),
    'jito': ('JTO', 'jito-governance-token'), 'axie-infinity': ('AXS', 'axie-infinity'), 'apecoin': ('APE', 'apecoin'),
    'filecoin': ('FIL', 'filecoin'), 'internet-computer': ('ICP', 'internet-computer'), 'lighter': ('LIT', 'lighter'),
    'aster': ('ASTER', 'aster-2'), 'mantra-dao': ('OM', 'mantra-dao'), 'manta-pacific': ('MANTA', 'manta-network'),
    'blast-l2': ('BLAST', 'blast'), 'altlayer': ('ALT', 'altlayer'), 'dymension': ('DYM', 'dymension'),
    'bittensor': ('TAO', 'bittensor'), 'ether.fi': ('ETHFI', 'ether-fi'), 'lido': ('LDO', 'lido-dao'),
    'morpho': ('MORPHO', 'morpho'), 'kamino': ('KMNO', 'kamino'), 'drift': ('DRIFT', 'drift-protocol'),
}
UNLOCK_KAT = {'insiders': 'csapat és alapítók', 'privateSale': 'korai befektetők', 'publicSale': 'nyilvános értékesítés',
              'airdrop': 'airdrop', 'farming': 'jutalmak', 'noncirculating': 'kincstár/alapítvány',
              'liquidity': 'likviditás'}
UNLOCK_ELORE = 3.5 * 86400   # ennyivel előre figyelmeztetünk
UNLOCK_MIN_USD = 20e6        # legalább ekkora érték, vagy
UNLOCK_MIN_PCT = 1.0         # a forgalomban lévő mennyiség legalább ennyi %-a (és legalább 5 millió dollár)


def unlock(a):
    most = time.time()
    jeloltek, hianyzo = [], []
    for slug, (tic, cg) in UNLOCK_COINOK.items():
        try:
            d = get(f'https://defillama-datasets.llama.fi/emissions/{slug}', timeout=60)
        except Exception as ex:
            hianyzo.append(f'{slug} ({type(ex).__name__})'); continue
        napok = {}
        for ev in (d.get('metadata') or {}).get('events') or []:
            ts = ev.get('timestamp') or 0
            if ev.get('unlockType') != 'cliff' or not (most < ts <= most + UNLOCK_ELORE):
                continue
            db = sum(x for x in ev.get('noOfTokens') or [] if isinstance(x, (int, float)))
            if db <= 0:
                continue
            nap = dt.datetime.fromtimestamp(ts, BP).date()
            n = napok.setdefault(nap, {'db': 0, 'kat': set(), 'ts': ts})
            n['db'] += db
            n['kat'].add(UNLOCK_KAT.get(ev.get('category'), 'egyéb'))
        for nap, n in napok.items():
            kulcs = f'{slug}:{nap}'
            if kulcs not in a.get('unlock', {}):
                jeloltek.append(dict(n, slug=slug, tic=tic, cg=cg, nap=nap, kulcs=kulcs))
    if hianyzo:
        print('Nincs DefiLlama-adat:', ', '.join(hianyzo))
    if not jeloltek:
        print('Nincs közelgő unlock a figyelt coinoknál.'); return
    arak = {c['id']: c for c in get('https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=' +
                                    ','.join(sorted({j['cg'] for j in jeloltek})))}
    jo = []
    for j in jeloltek:
        c = arak.get(j['cg'])
        if not c or not c.get('current_price'):
            print(j['tic'], 'nincs ár, kihagyva'); continue
        usd = j['db'] * c['current_price']
        pct = 100 * j['db'] / c['circulating_supply'] if c.get('circulating_supply') else 0
        print(f"{j['tic']} {j['nap']}: {j['db']:.0f} token, {usd / 1e6:.1f} M$, {pct:.2f}%")
        if usd >= UNLOCK_MIN_USD or (pct >= UNLOCK_MIN_PCT and usd >= 5e6):
            jo.append(dict(j, usd=usd, pct=pct))
    if not jo:
        print('Van unlock, de egyik sem elég nagy a posztoláshoz.'); return
    jo.sort(key=lambda j: -j['usd'])
    tetelek = []
    for j in jo[:6]:
        db = szam(j['db'] / 1e6, 1) + ' millió' if j['db'] >= 1e6 else szam(j['db'], 0)
        tetelek.append(f'<b>{e(j["tic"])}</b> – {nap_hu(j["nap"])} ({NAPOK[j["nap"].weekday()]}): {db} token, '
                       f'kb. {dollar(j["usd"])}' + (f', a forgalomban lévő mennyiség {szam(j["pct"], 1)}%-a' if j['pct'] >= 0.1 else '') +
                       f'.\nKinek szabadul fel: {e(", ".join(sorted(j["kat"])))}.')
    szoveg = ('🔓 <b>Token-unlock figyelmeztetés</b>\n\nA következő napokban nagyobb mennyiségű új token szabadul fel:\n\n' +
              '\n\n'.join(tetelek) +
              '\n\n<b>Miért fontos?</b> Amikor a csapat vagy a korai befektetők zárolt tokenjei felszabadulnak, egy részüket '
              'eladhatják, és a megnövő kínálat nyomhatja az árat. Ez nem törvényszerű: sok unlock már be van árazva, '
              'de érdemes tudni róla.\n\n'
              f'📚 {lecke("altcoinok-stablecoinok-rwa")}\n\n<i>Forrás: DefiLlama. Nem befektetési tanács.</i>')
    if kuld(szoveg):
        u = a.setdefault('unlock', {})
        for j in jo:
            u[j['kulcs']] = int(most)
        for j in jeloltek:  # a kicsiket is megjegyezzük, hogy holnap ne számoljuk újra feleslegesen
            u.setdefault(j['kulcs'], int(most))
        a['unlock'] = {k: v for k, v in u.items() if most - v < 30 * 86400}


# ---------- 3. félelem és kapzsiság index ----------

FNG_FELELEM, FNG_KAPZSI = 20, 80


def fng(a):
    most = time.time()
    d = get('https://api.alternative.me/fng/?limit=365')['data']
    sor = [int(x['value']) for x in d]  # a legfrissebb elöl
    v, tegnap, het = sor[0], sor[1], sor[min(7, len(sor) - 1)]
    nap = dt.datetime.fromtimestamp(int(d[0]['timestamp']), dt.timezone.utc).date().isoformat()
    if a.get('fng_nap') == nap:
        print('Erre a napra már döntöttünk.'); return
    ok = None
    if v <= FNG_FELELEM < tegnap:
        ok = 'belep_f'
    elif v >= FNG_KAPZSI > tegnap:
        ok = 'belep_k'
    elif v < min(sor[1:]):
        ok = 'mely'
    elif v > max(sor[1:]):
        ok = 'csucs'
    print(f'FNG ma {v}, tegnap {tegnap}, egy hete {het}, ok: {ok}')
    if not ok or most - a.get('fng_utolso', 0) < 3 * 86400:
        a['fng_nap'] = nap
        print('Nincs posztolni való.' if not ok else 'Három napon belül már posztoltunk, kimarad.'); return
    felelem = ok in ('belep_f', 'mely')
    if ok == 'belep_f':
        fej = f'😱 <b>Rendkívüli félelem a piacon: {v}</b>'
        mi = f'A félelem és kapzsiság index tegnap még {tegnap} volt, ma {v}: ezzel a „rendkívüli félelem” sávba lépett.'
    elif ok == 'belep_k':
        fej = f'🤑 <b>Rendkívüli kapzsiság a piacon: {v}</b>'
        mi = f'A félelem és kapzsiság index tegnap még {tegnap} volt, ma {v}: ezzel a „rendkívüli kapzsiság” sávba lépett.'
    elif ok == 'mely':
        fej = f'😱 <b>Egyéves mélyponton a hangulat: {v}</b>'
        mi = f'A félelem és kapzsiság index {v}, ennyire alacsony az elmúlt egy évben nem volt.'
    else:
        fej = f'🤑 <b>Egyéves csúcson a hangulat: {v}</b>'
        mi = f'A félelem és kapzsiság index {v}, ennyire magas az elmúlt egy évben nem volt.'
    if felelem:
        mit = ('Ilyenkor sokan pánikban adnak el. Történelmileg a rendkívüli félelem időszakai gyakran közel voltak '
               'a helyi mélypontokhoz, ezért egyesek ilyenkor fokozatosan vásárolnak, de ez nem garancia: '
               'a piac még tovább is eshet.')
    else:
        mit = ('Ilyenkor sokan attól tartanak, hogy lemaradnak, és drágán vásárolnak. Történelmileg a rendkívüli '
               'kapzsiság gyakran előzött meg visszaeséseket, de ez nem garancia: a lendület még tarthat.')
    szoveg = (f'{fej}\n\n{mi}\nTegnap: {tegnap} · egy hete: {het}\n\n{mit}\n\n'
              f'📚 {lecke("felelem-es-kapzsisag-index")}\n\n<i>Forrás: alternative.me. Nem befektetési tanács.</i>')
    if kuld(szoveg):
        a['fng_utolso'] = int(most)
        a['fng_nap'] = nap


# ---------- 4. napi ETF-pénzáramlás ----------

def sorozat(sorok):
    """Hány egymást követő kereskedési napja azonos irányú az áramlás (a legutóbbitól visszafelé)."""
    if not sorok or sorok[-1]['millio'] == 0:
        return 0
    jel = sorok[-1]['millio'] > 0
    n = 0
    for s in reversed(sorok):
        if s['millio'] == 0 or (s['millio'] > 0) != jel:
            break
        n += 1
    return n


def etf_sor(nev, sorok, nap):
    s = next((x for x in sorok if x['nap'] == nap), None)
    if not s:
        return f'<b>{nev}:</b> erre a napra még nincs adat.'
    idx = sorok.index(s)
    het = sum(x['millio'] for x in sorok[max(0, idx - 4):idx + 1])
    v = s['millio']
    irany = 'nettó beáramlás' if v > 0 else 'nettó kiáramlás' if v < 0 else 'nem volt nettó áramlás'
    n = sorozat(sorok[:idx + 1])
    sor = f'{"🟢" if v > 0 else "🔴" if v < 0 else "⚪"} <b>{nev}:</b> {elojel(v)} millió dollár ({irany})'
    if n >= 3:
        sor += f', {n}. napja egymás után {"be" if v > 0 else "ki"}'
    return sor + f'\nAz utolsó 5 kereskedési nap összesen: {elojel(het)} millió dollár.'


def etf(a):
    btc = etf_sorok('https://farside.co.uk/bitcoin-etf-flow-all-data/')
    try:
        eth = etf_sorok('https://farside.co.uk/ethereum-etf-flow-all-data/')
    except Exception as ex:
        print('ETH ETF hiba:', ex); eth = []
    # A Farside a folyó napot már előre, nullákkal kiírja: csak a mainál korábbi, nem nulla napot posztoljuk.
    btc = [x for x in btc if dt.date.fromisoformat(x['nap']) < mai_nap()]
    eth = [x for x in eth if dt.date.fromisoformat(x['nap']) < mai_nap()]
    if not btc or btc[-1]['millio'] == 0:
        print('Az előző kereskedési napra még nincs teljes adat.'); return
    nap = btc[-1]['nap']
    if a.get('etf_nap') and a['etf_nap'] >= nap:
        print('Ezt a napot már kiküldtük:', nap); return
    d = dt.date.fromisoformat(nap)
    if (mai_nap() - d).days > 4:
        print('Az utolsó adat túl régi:', nap); return
    v = btc[-1]['millio']
    if abs(v) >= 500:
        ertelmez = ('Ez kiemelkedően nagy összeg: ' + ('az intézményi befektetők erősen vásároltak.' if v > 0 else
                                                       'az intézményi befektetők jelentős összeget vontak ki.'))
    elif v > 0:
        ertelmez = 'A pozitív szám azt jelenti, hogy az ETF-eken keresztül több pénz jött a bitcoinba, mint amennyi kiment.'
    else:
        ertelmez = 'A negatív szám azt jelenti, hogy az ETF-ekből több pénz ment ki, mint amennyi bejött.'
    szoveg = (f'🏦 <b>ETF-pénzáramlás – {nap_hu(d)} ({NAPOK[d.weekday()]})</b>\n\n' + etf_sor('Bitcoin-ETF-ek', btc, nap) +
              ('\n\n' + etf_sor('Ether-ETF-ek', eth, nap) if eth else '') +
              f'\n\n{ertelmez} Az ETF-áramlás az intézményi (nagybefektetői) kereslet egyik legjobb mutatója.\n\n'
              f'📚 {lecke("etf-intezmenyi-penz")}\n\n<i>Forrás: Farside Investors. Nem befektetési tanács.</i>')
    if kuld(szoveg):
        a['etf_nap'] = nap


# ---------- 5. heti összefoglaló ----------

NEM_COIN = {'usdt', 'usdc', 'dai', 'usde', 'usds', 'fdusd', 'pyusd', 'tusd', 'usd1', 'rlusd', 'usdd', 'usdtb', 'usdg',
            'usyc', 'buidl', 'susde', 'susds', 'syrupusdc', 'usdf', 'usdai', 'gho', 'frax', 'lusd', 'eurc', 'xaut', 'paxg',
            'wbtc', 'weth', 'steth', 'wsteth', 'weeth', 'reth', 'cbbtc', 'cbeth', 'wbeth', 'lbtc', 'solvbtc', 'jitosol',
            'bnsol', 'msol', 'tbtc', 'clbtc', 'meth', 'rseth', 'ezeth', 'oseth', 'lseth', 'ethx', 'bsc-usd', 'bfusd',
            'figr_heloc', 'wbt', 'leo', 'okb', 'gt', 'bgb', 'whype', 'khype', 'sthype', 'usdtb', 'usd0'}


def valodi_coin(c):
    n = (c.get('name') or '').lower()
    return (c.get('symbol') or '').lower() not in NEM_COIN and not any(
        k in n for k in ('wrapped', 'staked', 'bridged', 'usd', 'stablecoin', 'restaked', 'liquid staking'))


def heti(a):
    ma = mai_nap()
    het = ma.isocalendar()[:2]
    if a.get('heti') == f'{het[0]}-{het[1]}':
        print('Ezt a hetet már kiküldtük.'); return
    piac = get('https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=100'
               '&price_change_percentage=7d')
    ch = lambda c: c.get('price_change_percentage_7d_in_currency')  # noqa: E731
    by = {c['id']: c for c in piac}
    sorok = []
    for cid, tic in (('bitcoin', 'BTC'), ('ethereum', 'ETH'), ('solana', 'SOL')):
        c = by.get(cid)
        if c and ch(c) is not None:
            sorok.append(f'<b>{tic}:</b> {ar(c["current_price"])} ({elojel(ch(c))}% a héten)')
    coinok = sorted((c for c in piac if valodi_coin(c) and ch(c) is not None), key=ch)
    nyer = [f'🟢 {e(c["symbol"].upper())} {elojel(ch(c))}%' for c in reversed(coinok[-3:]) if ch(c) > 0]
    veszt = [f'🔴 {e(c["symbol"].upper())} {elojel(ch(c))}%' for c in coinok[:3] if ch(c) < 0]
    hetfo = ma - dt.timedelta(days=ma.weekday())
    cim = f'📊 <b>Heti összefoglaló – {idoszak(hetfo, ma)}</b>'
    reszek = [cim, '\n'.join(sorok)]
    if nyer:
        reszek.append('<b>A hét nyertesei</b> (top 100):\n' + '\n'.join(nyer))
    if veszt:
        reszek.append('<b>A hét vesztesei</b> (top 100):\n' + '\n'.join(veszt))
    egyeb = []
    try:
        f = get('https://api.alternative.me/fng/?limit=8')['data']
        egyeb.append(f'😶 <b>Hangulat:</b> félelem és kapzsiság index {f[0]["value"]} '
                     f'({FNG_HU.get(f[0]["value_classification"], f[0]["value_classification"])}), egy hete {f[7]["value"]}.')
    except Exception as ex:
        print('fng hiba', ex)
    try:
        b = etf_sorok('https://farside.co.uk/bitcoin-etf-flow-all-data/')
        hs = [x for x in b if dt.date.fromisoformat(x['nap']) >= hetfo]
        if hs:
            ossz = sum(x['millio'] for x in hs)
            egyeb.append(f'🏦 <b>Bitcoin-ETF-ek a héten:</b> {elojel(ossz)} millió dollár '
                         f'({"nettó beáramlás" if ossz > 0 else "nettó kiáramlás"}).')
    except Exception as ex:
        print('etf hiba', ex)
    if egyeb:
        reszek.append('\n'.join(egyeb))
    try:
        jovo = makro_esemenyek(get('https://nfs.faireconomy.media/ff_calendar_nextweek.json'))
        fontos = []
        for minta in MAKRO_SULY[:9]:
            for v in jovo:
                if minta in v['kulcs'] and v['cim'] not in [x['cim'] for x in fontos] and len(fontos) < 3:
                    fontos.append(v)
        fontos.sort(key=lambda v: v['ido'])
        if fontos:
            reszek.append('📅 <b>Jövő héten figyeld:</b>\n' + '\n'.join(
                f'• {NAPOK[v["ido"].weekday()]} {v["ido"]:%H:%M} – {e(v["cim"])}' for v in fontos))
    except Exception as ex:
        print('naptár hiba', ex)
    # Akadémia-lecke: nagy esésnél a kockázatkezelés, nagy emelkedésnél a ciklusok, egyébként körbeforgó
    # (más, mint a hétfői heti lecke, ami a hét sorszáma szerint megy).
    btc7 = ch(by.get('bitcoin', {})) or 0
    if btc7 <= -10:
        slug = 'kockazatkezeles-dca'
    elif btc7 >= 10:
        slug = 'piaci-ciklusok'
    else:
        slug = LECKEK[(het[1] + 53 * (het[0] - 2026) + len(LECKEK) // 2) % len(LECKEK)]['slug']
    reszek.append(f'📚 <b>Vasárnapi olvasnivaló:</b> {lecke(slug)}')
    reszek.append(f'<a href="{ALAP}/">Friss adatok a CRGG Radaron</a>\n{NEM_TANACS}')
    if kuld('\n\n'.join(reszek)):
        a['heti'] = f'{het[0]}-{het[1]}'


FNG_HU = {'Extreme Fear': 'rendkívüli félelem', 'Fear': 'félelem', 'Neutral': 'semleges', 'Greed': 'kapzsiság',
          'Extreme Greed': 'rendkívüli kapzsiság'}


# ---------- 6. szezonális adós emlékeztetők ----------

def bevallasi_hatarido(ev):
    """Az szja-bevallás határideje: május 20., ha hétvégére esik, a következő munkanap (hétfő)."""
    d = dt.date(ev, 5, 20)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def ado_emlekezteto(ma):
    """A mai napra eső emlékeztető szövege, vagy None. Az év = a bevallás éve (a tavalyi adóévről)."""
    hat = bevallasi_hatarido(ma.year)
    adoev = ma.year - 1
    kalk = f'<a href="{ALAP}/ado/">Ingyenes kripto-adókalkulátor</a>'
    zaro = f'🧮 {kalk}\n📚 {lecke("szabalyozas-es-adozas")}\n\n<i>Általános tájékoztatás, nem adótanács. Egyedi esetben kérdezz adószakértőt.</i>'
    if (ma.month, ma.day) == (12, 20):
        return ('🧾 <b>Közeleg az év vége: mi tartozik az idei kriptoadóba?</b>\n\n'
                f'Ami {ma.year}. december 31-ig realizálódik (eladás forintra, vásárlás kriptóval), az a {ma.year}-es '
                'adóévbe tartozik, amit jövő tavasszal kell bevallani. Amíg csak tartod a kriptót, vagy egyik kriptót '
                'a másikra váltod, nem keletkezik adófizetési kötelezettség.\n\n'
                'Ha az idén veszteséged volt, azt is érdemes bevallani: a 15%-a később adókiegyenlítésként '
                'beszámítható.\n\n' + zaro)
    if (ma.month, ma.day) == (1, 10):
        return (f'🧾 <b>Új év, új adóév: most töltsd le a {adoev}-es kimutatásaidat</b>\n\n'
                f'A {adoev}-es kriptoügyleteidet idén {HO[hat.month - 1]} {hat.day}-ig kell bevallanod. Most érdemes letölteni '
                'a tőzsdéid éves tranzakciós kimutatását (CSV), amíg minden elérhető, és összegyűjteni a forintos '
                'utalásaidat.\n\nA kalkulátorba a CSV-t be is töltheted, és kiszámolja a 15%-os szja-t.\n\n' + zaro)
    if (ma.month, ma.day) == (3, 16):
        return ('🧾 <b>Elérhető a NAV szja-bevallási tervezete, de a kriptó nincs benne</b>\n\n'
                f'Március 15-től megnézheted az eSZJA oldalon a {adoev}-es bevallási tervezetedet. A kriptoügyletek '
                'eredményét a NAV nem tölti ki: ha volt nyereséged vagy veszteséged, ezt neked kell kiegészítened.\n\n'
                f'A határidő: {ma.year}. {HO[hat.month - 1]} {hat.day}.\n\n' + zaro)
    for elotte, fej in ((14, 'Két hét múlva bevallási határidő'), (2, 'Két nap múlva lejár a bevallási határidő')):
        if ma == hat - dt.timedelta(days=elotte):
            return (f'🧾 <b>{fej} ({HO[hat.month - 1]} {hat.day}.)</b>\n\n'
                    f'Ha {adoev}-ben kriptót adtál el forintért vagy kriptóval fizettél, az eredményét az szja-bevallásban '
                    'kell feltüntetned. A NAV tervezete ezt nem tartalmazza, neked kell kiegészítened.\n\n'
                    'A kalkulátor kiszámolja a nyereséget vagy veszteséget, a 15%-os adót és a beírandó összegeket.\n\n' + zaro)
    return None


def ado(a):
    ma = mai_nap()
    if a.get('ado_nap') == ma.isoformat():
        print('Ma már küldtünk adós emlékeztetőt.'); return
    szoveg = ado_emlekezteto(ma)
    if not szoveg:
        print('Ma nincs adós emlékeztető.'); return
    if kuld(szoveg, f'{ALAP}/ado/'):
        a['ado_nap'] = ma.isoformat()


# ---------- indítás ----------

MODOK = {'makro': makro, 'unlock': unlock, 'fng': fng, 'etf': etf, 'heti': heti, 'ado': ado}


def main():
    mod = sys.argv[1] if len(sys.argv) > 1 else ''
    if mod not in MODOK and mod != 'napi':
        raise SystemExit(f'Ismeretlen mód: {mod!r}. Lehetséges: {", ".join(MODOK)}, napi')
    a = allapot_betolt()
    hibak = 0
    for m in (['fng', 'unlock', 'ado'] if mod == 'napi' else [mod]):
        print(f'== {m}')
        try:
            MODOK[m](a)
        except Exception as ex:  # egy forrás hibája ne akassza meg a többit
            hibak += 1
            print(f'{m} hiba: {type(ex).__name__}: {ex}')
        allapot_ment(a)
    if hibak:
        sys.exit(1)


if __name__ == '__main__':
    main()
