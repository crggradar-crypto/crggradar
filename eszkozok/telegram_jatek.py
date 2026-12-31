"""CRGG Radar – közösségi játékok a Telegram-csatornán (GitHub Actions futtatja: telegram-jatek.yml).

  tipp     – heti BTC-tippverseny: hétfőn 12:15-kor szavazás öt ársávval, hol áll a bitcoin vasárnap 20:00-kor.
  zaras    – szerdán 20:00-kor lezárja a szavazást (hogy ne lehessen az utolsó pillanatban tippelni), és elteszi az állást.
  eredmeny – vasárnap 20:05-től: a 20:00-s árfolyam, a nyertes sáv, és hogy a szavazók hány százaléka találta el.
  kviz     – szerdán 15:15-kor villámkvíz (Telegram-kvíz: azonnal mutatja a helyes választ), linkkel az Akadémia-leckére.

Módok (az első parancssori argumentum): a fentiek egyike (kézi indítás), vagy „auto”: mindent elvégez, ami esedékes.
A pontos időben az időzítő (idozito.py) indítja; ha valami lekésett, a pótidőben pótolja.
Az árfolyam mindig a vasárnap 20:00-s érték, akkor is, ha az eredmény később megy ki. 22 és 7 óra között nem posztol.

Környezeti változók:
  TOKEN, CHAT – a bot tokenje és a csatorna; ha bármelyik üres, csak kiírja, mit küldene (próbafuttatás).
  ALLAPOT     – az állapotfájl (JSON) útja.
  ALLAPOT_AG  – ha meg van adva, minden küldés után erre az ágra menti az állapotot, hogy semmi ne menjen ki kétszer.
Csak a Python standard könyvtárát használja.
"""
import datetime as dt, json, os, random, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allapotag  # noqa: E402
from extra_adatok import get  # noqa: E402
from telegram_extra import ALAP, BP, LECKEK, NEM_TANACS, allapot_betolt, ar, e, elojel, lecke, nap_hu  # noqa: E402

MAX_ELTERES = 35 * 60    # ennyire lehet az árfolyam-adatpont a vasárnap 20:00-tól


class TelegramHiba(Exception):
    pass


def helyi(nap, ora, perc=0):
    return dt.datetime.combine(nap, dt.time(ora, perc), BP)


def hetfo(t):
    return t.date() - dt.timedelta(days=t.weekday())


def titkok():
    return (os.environ.get('TOKEN') or '').strip(), (os.environ.get('CHAT') or '').strip()


def hiv(modszer, adat):
    """Telegram-hívás. A válasz „result” része, próbafuttatásnál None."""
    tok, chat = titkok()
    print(f'--- {modszer}\n{json.dumps(adat, ensure_ascii=False, indent=1)}')
    if not (tok and chat):
        print('Próbafuttatás, nem küldtem el.')
        return None
    req = urllib.request.Request(f'https://api.telegram.org/bot{tok}/{modszer}',
                                 data=json.dumps(dict(adat, chat_id=chat)).encode(),
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            v = json.load(r)
    except urllib.error.HTTPError as ex:
        v = json.load(ex)
    if not v.get('ok'):
        raise TelegramHiba(f'{modszer}: {v.get("description")}')
    print('Elküldve.')
    return v['result']


def ment(a):
    """Az állapot mentése fájlba, és (ha kell) azonnal az állapotágra."""
    ut = os.environ.get('ALLAPOT') or 'telegram-jatek.json'
    with open(ut, 'w') as f:
        json.dump(a, f, ensure_ascii=False, separators=(',', ':'))
    if os.environ.get('ALLAPOT_AG'):
        allapotag.ment(ut, os.environ['ALLAPOT_AG'], 'telegram-jatek.json', 'Telegram-játékok állapota')


# ---------- tippverseny ----------

def hatarok(most_ar):
    """A négy sávhatár: kb. −6%, −2%, +2%, +6%, kerek számra igazítva."""
    lepes = 500 if most_ar >= 20000 else 100 if most_ar >= 5000 else 10
    return [round(most_ar * x / lepes) * lepes for x in (0.94, 0.98, 1.02, 1.06)]


def savok(h):
    return [f'{ar(h[0])} alatt'] + [f'{ar(x)} – {ar(y)}' for x, y in zip(h, h[1:])] + [f'{ar(h[-1])} vagy több']


def nyertes_sav(h, ertek):
    """A sáv sorszáma; pontosan a határon lévő ár a felső sávba tartozik."""
    return sum(ertek >= x for x in h)


def tipp_szavazas(most_ar, het):
    vas = het + dt.timedelta(days=6)
    jelek = ['📉', '↘️', '➡️', '↗️', '📈']
    return {
        'question': f'🎯 Heti BTC-tippverseny: hol áll a bitcoin vasárnap ({nap_hu(vas)}) este 8-kor?',
        'description': (f'A bitcoin most: <b>{ar(most_ar)}</b>\n\n'
                        '🗳 Szavazni szerda este 8-ig lehet.\n'
                        '🏁 Vasárnap este kiderül, a közösség hány százaléka találta el.\n\n'
                        f'📚 Segítség: {lecke("grafikonolvasas")}\n\n'
                        f'<i>Csak játék, nyeremény nélkül.</i> {NEM_TANACS}'),
        'description_parse_mode': 'HTML',
        'options': [{'text': f'{j} {s}'} for j, s in zip(jelek, savok(hatarok(most_ar)))],
        'type': 'regular', 'is_anonymous': True, 'allows_multiple_answers': False}


def tipp(a, most):
    if a.get('tipp'):
        print('Az előző tippverseny még fut.'); return
    if a.get('tipp_het') == hetfo(most).isoformat():
        print('Ezen a héten már volt tippverseny.'); return
    if most >= helyi(hetfo(most) + dt.timedelta(days=2), 20):
        print('Szerda este 8 után már nem indul tippverseny erre a hétre.'); return
    most_ar = get('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd')['bitcoin']['usd']
    v = hiv('sendPoll', tipp_szavazas(most_ar, hetfo(most)))
    if v:
        a['tipp_het'] = hetfo(most).isoformat()
        a['tipp'] = {'uzenet': v['message_id'], 'het': a['tipp_het'], 'ar': most_ar, 'hatarok': hatarok(most_ar)}


def zaras(a, most):
    t = a.get('tipp')
    if not t or 'szavazatok' in t:
        print('Nincs lezárandó szavazás.'); return
    try:
        v = hiv('stopPoll', {'message_id': t['uzenet']})
    except TelegramHiba as ex:
        if 'poll' not in str(ex).lower().replace('stoppoll', ''):
            raise
        # A posztot törölték vagy kézzel lezárták: a szavazatok már nem kérdezhetők le, ez a forduló elmarad.
        print('A szavazás nem zárható le, a forduló eredmény nélkül ér véget:', ex)
        del a['tipp']
        return
    if v:
        t['szavazatok'] = [o['voter_count'] for o in v['options']]


def ar_ekkor(ts):
    """A bitcoin dollárára az adott időpontban (CoinGecko; ha nincs adata, Coinbase)."""
    try:
        d = get('https://api.coingecko.com/api/v3/coins/bitcoin/market_chart/range?vs_currency=usd'
                f'&from={ts - 7200}&to={ts + 7200}')['prices']
        ido, ertek = min(d, key=lambda p: abs(p[0] / 1000 - ts))
        if abs(ido / 1000 - ts) <= MAX_ELTERES:
            return ertek
        print('A CoinGecko legközelebbi adata túl messze van.')
    except Exception as ex:
        print(f'CoinGecko hiba: {type(ex).__name__}: {ex}')
    iso = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')  # noqa: E731
    d = get('https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=300'
            f'&start={iso(ts - 1800)}&end={iso(ts + 1800)}')
    ido, _, _, nyito, *_ = min(d, key=lambda g: abs(g[0] - ts))  # [idő, min, max, nyitó, záró, forgalom]
    if abs(ido - ts) > MAX_ELTERES:
        raise ValueError('nincs árfolyam a vasárnap 20:00-s időponthoz')
    return nyito


def eredmeny_szoveg(t, vegso):
    nevek, sz = savok(t['hatarok']), t['szavazatok']
    ny, ossz = nyertes_sav(t['hatarok'], vegso), sum(sz)
    vas = dt.date.fromisoformat(t['het']) + dt.timedelta(days=6)
    reszek = [f'🏁 <b>Tippverseny-eredmény: {ar(vegso)}</b>',
              f'Ennyi volt a bitcoin vasárnap ({nap_hu(vas)}) este 8-kor. A szavazás indulásakor {ar(t["ar"])} volt '
              f'({elojel(100 * (vegso / t["ar"] - 1))}%).\n\n✅ A nyertes sáv: <b>{nevek[ny]}</b>']
    if not ossz:
        reszek.append('Ezen a héten nem érkezett tipp.')
    else:
        pct = round(100 * sz[ny] / ossz)
        if not sz[ny]:
            reszek.append(f'😅 Ezt most senki sem találta el ({ossz} tippből).')
        else:
            reszek.append(f'🎯 A közösség <b>{pct}%-a</b> eltalálta ({ossz} tippből {sz[ny]}).')
        kedvenc = [i for i, x in enumerate(sz) if x == max(sz)]
        if kedvenc == [ny]:
            reszek.append('👏 A legtöbben a jó sávra szavaztak!')
        elif len(kedvenc) == 1:
            reszek.append(f'A legtöbben erre tippeltek: {nevek[kedvenc[0]]} ({round(100 * max(sz) / ossz)}%).')
    reszek.append('Hétfőn jön az új forduló, tippelj te is!')
    reszek.append(f'📚 {lecke("piaci-ciklusok")}\n🌐 <a href="{ALAP}">crggradar.hu</a>\n\n{NEM_TANACS}')
    return '\n\n'.join(reszek)


def eredmeny(a, most):
    t = a.get('tipp')
    if not t:
        print('Nincs futó tippverseny.'); return
    cel = helyi(dt.date.fromisoformat(t['het']) + dt.timedelta(days=6), 20)
    if most < cel:
        print('A forduló még tart.'); return
    if 'szavazatok' not in t:
        zaras(a, most)
        if 'szavazatok' not in t:
            return
        ment(a)
    v = hiv('sendMessage', {'text': eredmeny_szoveg(t, ar_ekkor(int(cel.timestamp()))), 'parse_mode': 'HTML',
                            'link_preview_options': {'is_disabled': True},
                            'reply_parameters': {'message_id': t['uzenet'], 'allow_sending_without_reply': True}})
    if v:
        del a['tipp']


# ---------- villámkvíz ----------

def kviz_szavazas(het):
    """A hét kérdése. Az eltolás miatt nem esik egybe a hétfői és a vasárnapi poszt leckéjével."""
    n = (het - dt.date(2025, 12, 29)).days // 7 + 1   # 2026 1. hete az 1-es
    L = LECKEK[(n + 5) % len(LECKEK)]
    kerdes, valaszok, jo, magyar = L['kviz'][(n // len(LECKEK) + 2) % len(L['kviz'])]
    sorrend = list(range(len(valaszok)))
    random.Random(f'villam-{n}').shuffle(sorrend)
    link = lecke(L['slug'])
    return {
        'question': f'⚡ Heti villámkvíz: {kerdes}',
        'description': f'Koppints a válaszra, és azonnal kiderül, eltaláltad-e.\n\n📚 A hozzá tartozó lecke: {link}',
        'description_parse_mode': 'HTML',
        'options': [{'text': valaszok[i]} for i in sorrend],
        'type': 'quiz', 'correct_option_ids': [sorrend.index(jo)], 'is_anonymous': True,
        'explanation': f'{e(magyar)} <a href="{ALAP}/akademia/{L["slug"]}/">Tovább a leckére</a>',
        'explanation_parse_mode': 'HTML'}


def kviz(a, most):
    het = hetfo(most)
    if a.get('kviz_het') == het.isoformat():
        print('Ezen a héten már volt villámkvíz.'); return
    if hiv('sendPoll', kviz_szavazas(het)):
        a['kviz_het'] = het.isoformat()


# ---------- ütemezés ----------

MODOK = {'tipp': tipp, 'zaras': zaras, 'eredmeny': eredmeny, 'kviz': kviz}


def esedekes(a, most):
    """Mi a teendő a megadott (magyar idejű) pillanatban? Az eredmény mindig megelőzi az új fordulót."""
    ki, het, t = [], hetfo(most), a.get('tipp')
    nappal = 7 <= most.hour < 22
    ablakban = lambda *ab: any(helyi(het + dt.timedelta(days=n), o, p) <= most < helyi(het + dt.timedelta(days=n), 22)  # noqa: E731
                               for n, o, p in ab)
    if t:
        kezd = dt.date.fromisoformat(t['het'])
        if most >= helyi(kezd + dt.timedelta(days=6), 20, 5):
            if nappal:
                ki.append('eredmeny')
        elif most >= helyi(kezd + dt.timedelta(days=2), 20) and 'szavazatok' not in t:
            ki.append('zaras')
    if (not t or 'eredmeny' in ki) and a.get('tipp_het') != het.isoformat() and ablakban((0, 12, 15), (1, 8, 0)):
        ki.append('tipp')
    if a.get('kviz_het') != het.isoformat() and ablakban((2, 15, 15), (3, 8, 0)):
        ki.append('kviz')
    return ki


def auto(a):
    most = dt.datetime.now(BP)
    teendok = esedekes(a, most)
    if not teendok:
        print('Most nincs teendő.')
    for m in teendok:
        print(f'== {m} ({most:%Y-%m-%d %H:%M})', flush=True)
        elotte = json.dumps(a)
        try:
            MODOK[m](a, most)
        finally:
            if json.dumps(a) != elotte:
                ment(a)


def main():
    mod = sys.argv[1] if len(sys.argv) > 1 else 'auto'
    a = allapot_betolt()
    if mod == 'auto':
        auto(a)
    elif mod in MODOK:
        elotte = json.dumps(a)
        MODOK[mod](a, dt.datetime.now(BP))
        if json.dumps(a) != elotte:
            ment(a)
    else:
        raise SystemExit(f'Ismeretlen mód: {mod!r}. Lehetséges: auto, {", ".join(MODOK)}')


if __name__ == '__main__':
    main()
