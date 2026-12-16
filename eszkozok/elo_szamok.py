# CRGG Akadémia – friss számok a leckék „Nézd meg élőben” dobozában.
# Közzétételkor az utofeldolgozas.py hívja: a számok a mentett adatokból (adat/extra.json, a főoldal SNAP-ja) kerülnek a
# kész HTML-be, ezért nem kell hozzá szkript vagy külső kérés. Naponta legalább ötször frissülnek.
# Ha egy adat hiányzik vagy 3 napnál régebbi, a lecke a számok nélkül, a régi formájában megy ki.
import html
import time
from datetime import datetime
from zoneinfo import ZoneInfo

NB = '\u00a0'
BP = ZoneInfo('Europe/Budapest')
HONAP = ('jan.', 'febr.', 'márc.', 'ápr.', 'máj.', 'jún.', 'júl.', 'aug.', 'szept.', 'okt.', 'nov.', 'dec.')
MAX_KOR = 3 * 86400 * 1000
HELY = '<div class="elo-sz" data-elo="{}"></div>'  # ezt a helyőrzőt az akademia.py teszi a leckébe


class Regi(Exception):
    pass


def szam(v, t=0):
    s = f'{abs(v):,.{t}f}'.replace(',', NB).replace('.', ',')
    if t:
        s = s.rstrip('0').rstrip(',')
    return ('−' if v < 0 and s.strip('0,') else '') + s


def elojeles(v, t=2):
    return ('+' if round(v, t) > 0 else '') + szam(round(v, t), t) + '%'


def usd(v, t=0):
    return '$' + szam(v, t)


def nagy(v):
    for h, nev in ((1e12, 'ezer milliárd'), (1e9, 'milliárd'), (1e6, 'millió')):
        if abs(v) >= h:
            return szam(v / h, 2 if h == 1e12 else 1) + NB + nev + NB + '$'
    return szam(v) + NB + '$'


def rovid(s):
    """A CoinMarketCap rövid alakja: „286.69 B”, „627,722.8” -> szám."""
    r = str(s).replace(',', '').split()
    return float(r[0]) * {'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12}.get(r[1] if len(r) > 1 else '', 1)


def szazalek(s):
    return float(str(s).replace('%', ''))


def mikor(ms):
    d = datetime.fromtimestamp(ms / 1000, BP)
    return f'{HONAP[d.month - 1]} {d.day}. {d:%H:%M}'


def nap(iso):
    _, h, n = iso.split('-')
    return f'{HONAP[int(h) - 1]} {int(n)}.'


# Minden függvény ezt adja vissza: ([(címke, érték, szín)], egymondatos olvasat, az adat ideje ms-ban, forrás)
def _ar(x, kulcs):
    return x['huf']['arak'][kulcs], x['frissitve']['huf']


def bitcoin(x, s, sz):
    a, t = _ar(x, 'bitcoin')
    return ([('1 bitcoin', usd(a['usd']), ''), ('forintban', szam(a['huf'] / 1e6, 2) + f'{NB}millió Ft', ''), ('24 óra', elojeles(a['chg24']), a['chg24'])],
            f'10{NB}000 Ft-ért most kb. {szam(10000 / a["huf"] * 1e8)} satoshit kapnál, díjak nélkül.', t, 'CoinGecko')


def halozat(x, s, sz):
    b = x['btcnet']
    sat = b['dij']['gyors'] * 140  # egy bemenet, két kimenet: kb. 140 vB
    return ([('utalási díj', f'{szam(b["dij"]["gyors"])} sat/vB', ''), ('hashrate', f'{szam(b["hashrate"] / 1e18)} EH/s', ''), ('blokkok száma', szam(b['blokk']), '')],
            f'Egy egyszerű, gyors utalás ekkora díjjal kb. {szam(sat)} satoshiba, vagyis {szam(sat * x["huf"]["arak"]["bitcoin"]["huf"] / 1e8)} Ft-ba kerül.', x['frissitve']['btcnet'], 'mempool.space')


def ether(x, s, sz):
    a, t = _ar(x, 'ethereum')
    return ([('1 ether', usd(a['usd']), ''), ('forintban', szam(a['huf']) + f'{NB}Ft', ''), ('24 óra', elojeles(a['chg24']), a['chg24'])], '', t, 'CoinGecko')


def altok(x, s, sz):
    a = {k: _ar(x, k)[0]['chg24'] for k in ('bitcoin', 'ethereum', 'solana')}
    db = sum(a[k] > a['bitcoin'] for k in ('ethereum', 'solana'))
    sz_ = ('A bitcoin mindkét altcoinnál jobban teljesített', 'Az egyik altcoin jobban, a másik gyengébben teljesített a bitcoinnál', 'Mindkét altcoin jobban teljesített a bitcoinnál')[db]
    return [(n, elojeles(a[k]), a[k]) for n, k in (('bitcoin', 'bitcoin'), ('ethereum', 'ethereum'), ('solana', 'solana'))], sz_ + ' az elmúlt 24 órában.', x['frissitve']['huf'], 'CoinGecko'


def ciklus(x, s, sz):
    h = x['btcnet']['halving']
    napok = max(0, round((h['becsles'] - time.time()) / 86400))
    dom = s['global']['btcDominancePct']
    return ([('dominancia', szam(dom, 1) + '%', ''), ('felezésig', f'kb. {szam(napok)} nap', ''), ('hátralévő blokk', szam(h['hatra']), '')],
            f'100 dollárnyi kriptóból kb. {szam(dom)} dollár bitcoin.', min(s['ts'], x['frissitve']['btcnet']), 'CoinGecko, mempool.space')


def etf(x, s, sz):
    n = list(x['etf']['napok'])
    while n and not n[-1]['millio']:  # a még le nem zárt nap 0-val szerepel a forrásban
        n.pop()
    u, o = n[-1], sum(d['millio'] for d in n[-5:])
    sor = 0
    for d in reversed(n):
        if (d['millio'] > 0) != (u['millio'] > 0):
            break
        sor += 1
    f = lambda v: ('+' if v > 0 else '') + szam(v, 1) + f'{NB}M{NB}$'
    ir = 'beáramlás' if u['millio'] > 0 else 'kiáramlás'
    return ([(nap(u['nap']), f(u['millio']), u['millio']), ('5 nap összesen', f(o), o)],
            f'Ez már {"az" if sor == 5 else "a"} {sor}. egymást követő kereskedési nap nettó {ir}sal.' if sor > 1 else f'Az utolsó napon nettó {ir} volt, előtte az ellenkezője.', x['frissitve']['etf'], 'Farside Investors')


def grafikon(x, s, sz):
    p = [float(v) for v in s['btc']['prices'] if v][-28:]
    px = next(float(c['currentPrice']) for c in s['markets'] if c['id'] == 'bitcoin')
    atl = sum(p) / len(p)
    k = (px / atl - 1) * 100
    return ([('bitcoin', usd(px), ''), ('7 napos átlag', usd(atl), ''), ('eltérés', elojeles(k, 1), k)],
            f'Az ár a 7 napos átlag {"felett" if k > 0 else "alatt"} volt az adat idején.', s['ts'], 'CoinGecko')


def dca(x, s, sz):
    a, t = _ar(x, 'bitcoin')
    return ([('1 bitcoin', szam(a['huf'] / 1e6, 2) + f'{NB}millió Ft', ''), (f'10{NB}000 Ft-ért', f'{10000 / a["huf"]:.6f}'.replace('.', ',') + f'{NB}BTC', '')],
            'Ha havonta ennyiért vennél, minden hónapban más mennyiséget kapnál. Ez példa, nem javaslat.', t, 'CoinGecko')


def likvidacio(x, s, sz):
    r = s['deriv']['btc_liquidations']['total_usd_24h']
    l, h = rovid(r['long']), rovid(r['short'])
    sok = 'long' if l > h else 'short'
    return ([('kiütött long', nagy(l), -1), ('kiütött short', nagy(h), 1)],
            f'Az elmúlt 24 óra bitcoin-likvidációinak {szam(max(l, h) / (l + h) * 100)}%-a {sok} volt: inkább az {"emelkedésre" if l > h else "esésre"} fogadókat érte a kényszerzárás.', s['ts'], 'CoinMarketCap')


def oi(x, s, sz):
    o = s['deriv']['totalOpenInterest']
    v = szazalek(o['percentage_change_24h'])
    f = x['hl']['piac']['BTC']['funding'] * 100
    alap = 0.00125  # a Hyperliquid beépített óránkénti alapértéke százalékban: ennyi nyugodt piacon is van
    if abs(f - alap) < 1e-6:
        ki = 'A funding most az alapérték: a longok fizetnek, de ez nem jelez túlsúlyt.'
    elif f > alap:
        ki = 'A funding az alapérték felett van: a longok fizetnek, erősebb a long oldal kereslete.'
    elif f > 0:
        ki = 'A funding pozitív, de az alapérték alatt van: a longok a szokásosnál kevesebbet fizetnek.'
    elif f < 0:
        ki = 'Negatív a funding: a shortok fizetnek a longoknak.'
    else:
        ki = 'A funding most nulla.'
    return ([('open interest', nagy(rovid(o['current'])), ''), ('24 óra', elojeles(v), ''), ('BTC funding óránként', szam(f, 5) + '%', '')],
            ki + ' (A funding a Hyperliquid adata.)', min(s['ts'], x['frissitve']['hl']), 'CoinMarketCap, Hyperliquid')


def hangulat(x, s, sz):
    f = x['fng']
    m, h = f['most']['v'], f['honap']['v']
    return ([('ma', szam(m), ''), ('egy hete', szam(f['het']['v']), ''), ('egy hónapja', szam(h), '')],
            f'{f["most"]["c"]}. Egy hónap alatt {"nőtt" if m > h else "csökkent" if m < h else "nem változott"} az index.', x['frissitve']['fng'], 'alternative.me')


def balna(x, s, sz):
    w = s['whale']['BTC']['ls']
    l, h = w['longAccounts'], w['shortAccounts']
    return ([('long tárca', szam(l), 1), ('short tárca', szam(h), -1), ('arány', szam(l / h, 2), '')],
            f'Bitcoinban most {"a longok" if l > h else "a shortok"} vannak többen, de ez a tárcák száma, nem a pénz nagysága.', s['ts'], 'Coinversa Pulse, Hyperliquid')


def forgatokonyv(x, s, sz):
    if not sz:
        raise Regi
    _, (s2, s1, b, u1, u2) = sz
    px = next(float(c['currentPrice']) for c in s['markets'] if c['id'] == 'bitcoin')
    hol = ('a 2. támasz alatt' if px < s2 else 'a két támasz között' if px < s1 else 'az 1. támasz és az átlag sávja között' if px < b[0] else
           'az átlag sávjában' if px <= b[1] else 'az átlag felett, a 7 napos csúcs alatt' if px < u1[0] else 'a 7 napos csúcs felett')
    return ([('1. támasz', usd(s1), -1), ('átlag sávja', f'{usd(b[0])}–{szam(b[1])}', ''), ('7 napos csúcs', usd(u1[0]), 1)],
            f'A bitcoin {usd(px)} volt az adat idején, {hol}.', s['ts'], 'CoinGecko, CRGG-számítás')


def makro(x, s, sz):
    most = time.time()
    jovo = sorted((datetime.fromisoformat(n['ido']).timestamp(), n) for n in x['naptar'] if datetime.fromisoformat(n['ido']).timestamp() > most)
    if not jovo:
        raise Regi
    t, n = jovo[0]
    return ([('várható', n.get('varhato') or '–', ''), ('előző', n.get('elozo') or '–', '')],
            f'A következő esemény: {n["cim"]}, {mikor(t * 1000)} (magyar idő).', x['frissitve']['naptar'], 'ForexFactory')


LECKE = {'mi-a-bitcoin': bitcoin, 'blokklanc': halozat, 'ethereum': ether, 'altcoinok-stablecoinok-rwa': altok, 'piaci-ciklusok': ciklus,
         'etf-intezmenyi-penz': etf, 'grafikonolvasas': grafikon, 'kockazatkezeles-dca': dca, 'long-short-tokeattetel': likvidacio,
         'open-interest-es-funding': oi, 'felelem-es-kapzsisag-index': hangulat, 'balnafigyeles': balna, 'btc-forgatokonyvek': forgatokonyv,
         'makronaptar': makro}


def doboz(slug, extra, snap, szint):
    """A számok HTML-je, vagy üres szöveg, ha nincs friss adat."""
    try:
        elemek, olvasat, t, forras = LECKE[slug](extra, snap, szint)
        if not 0 <= time.time() * 1000 - t + 3600e3 <= MAX_KOR:
            raise Regi
    except Exception:
        return ''
    e = html.escape
    cs = ''.join(f'<div><dt>{e(c)}</dt><dd{"" if v == "" or v == 0 else " class=jo" if v > 0 else " class=rossz"}>{e(s)}</dd></div>' for c, s, v in elemek)
    return (f'<dl>{cs}</dl>' + (f'<p class="elo-o">{e(olvasat)}</p>' if olvasat else '') + f'<p class="elo-i">Legutóbbi adat: {mikor(t)} · {e(forras)}</p>')


def beilleszt(h, slug, extra, snap, szint):
    hely = HELY.format(slug)
    if hely not in h:
        return h, False
    d = doboz(slug, extra, snap, szint)
    return h.replace(hely, f'<div class="elo-sz">{d}</div>' if d else '', 1), bool(d)
