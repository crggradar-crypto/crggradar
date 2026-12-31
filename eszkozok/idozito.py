"""CRGG Radar – időzítő: pontosan elindítja az automatikus Telegram-posztokat (GitHub Actions: idozito.yml).

Miért kell: a GitHub a saját ütemezőjével (cron) ebben a repóban csak 4–9 óránként indít futást, ezért a posztok
órákat késtek. Az időzítő ezért láncban fut: kb. 10 percenként megnézi a MENETREND-et, elindítja, ami esedékes,
majd újraindítja önmagát. A 10 perc várakozást az „idozito” nevű GitHub-környezet várakozási ideje adja
(Settings → Environments → idozito → Wait timer: 10), ez alatt nem foglal gépet.
Ha a várakozási idő nincs beállítva, tartalék módban működik: a cron indítja, és a következő posztig (legfeljebb
VARAKOZAS ideig) megvárja a pontos időt.

Amit lekésett, aznap 21:50-ig pótolja; éjjel nem indít posztot. Az állapotot (mi indult már el ma) az
„idozito-allapot” ágon tartja. Környezeti változók: GH_TOKEN, REPO, ALLAPOT, ALLAPOT_AG (részletek: idozito.yml).
"""
import datetime as dt, json, os, sys, time, urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allapotag  # noqa: E402

BP = ZoneInfo('Europe/Budapest')
KORNYEZET = 'idozito'
VARAKOZAS = 5.3 * 3600
MINDEN = range(7)
H, K, SZE, CS, P, SZO, V = MINDEN

# (kulcs, napok, óra, perc, workflow-fájl, bemenetek) – magyar idő szerint, télen-nyáron.
MENETREND = [
    ('makro', [H], 7, 15, 'telegram-extra.yml', {'mod': 'makro', 'proba': 'false'}),
    ('akademia', [H], 9, 0, 'telegram-heti.yml', {}),
    ('napi', MINDEN, 10, 0, 'telegram-extra.yml', {'mod': 'napi', 'proba': 'false'}),
    ('etf', [K, SZE, CS, P, SZO], 12, 0, 'telegram-extra.yml', {'mod': 'etf', 'proba': 'false'}),
    ('etf-potlas', [K, SZE, CS, P, SZO], 16, 0, 'telegram-extra.yml', {'mod': 'etf', 'proba': 'false'}),  # ha délben még nem volt adat
    ('jatek-del', [H, K], 12, 15, 'telegram-jatek.yml', {'mod': 'auto', 'proba': 'false'}),
    ('jatek-kviz', [SZE, CS], 15, 15, 'telegram-jatek.yml', {'mod': 'auto', 'proba': 'false'}),
    ('altcoin', [K, P], 18, 15, 'telegram-altcoin.yml', {}),
    ('biztonsag', [SZE], 18, 15, 'telegram-biztonsag.yml', {}),
    ('heti', [V], 19, 0, 'telegram-extra.yml', {'mod': 'heti', 'proba': 'false'}),
    ('jatek-zaras', [SZE], 20, 0, 'telegram-jatek.yml', {'mod': 'auto', 'proba': 'false'}),
    ('jatek-eredmeny', [V], 20, 5, 'telegram-jatek.yml', {'mod': 'auto', 'proba': 'false'}),
    ('jatek-potlas', [H], 8, 0, 'telegram-jatek.yml', {'mod': 'auto', 'proba': 'false'}),
]
UTOLSO = (21, 50)
# (kulcs, legalább ennyi másodpercenként, workflow-fájl) – ezek csak akkor posztolnak, ha történt valami.
GYAKORI = [
    ('balna', 19 * 60, 'balnariasztas.yml'),
    ('riasztas', 55 * 60, 'riasztas.yml'),
    ('adatok', 6 * 3600 - 300, 'adatok.yml'),
]
# Ezek a feladatok közös sorban futnak, ahol egyszerre csak egy várakozhat: egy körben csak egyet indítunk közülük.
SOR = {'telegram-heti.yml': 'telegram', 'telegram-altcoin.yml': 'telegram', 'telegram-biztonsag.yml': 'telegram'}


def ablak(nap, ora, perc):
    return (dt.datetime.combine(nap, dt.time(ora, perc), BP), dt.datetime.combine(nap, dt.time(*UTOLSO), BP))


def posztok(a, most):
    """A most esedékes, ma még el nem indított tételek (soronként legfeljebb egy)."""
    ki, sorok = [], set()
    for kulcs, napok, ora, perc, fajl, be in MENETREND:
        tol, ig = ablak(most.date(), ora, perc)
        if most.weekday() in napok and tol <= most < ig and a.get(kulcs) != most.date().isoformat():
            sor = SOR.get(fajl, fajl)
            if sor not in sorok:
                sorok.add(sor)
                ki.append((kulcs, fajl, be))
    return ki


def gyakoriak(a, ts):
    return [(kulcs, fajl) for kulcs, koz, fajl in GYAKORI if ts - a.get(kulcs, 0) >= koz]


def kezdoallapot(most):
    """Az első futásnál a mai, már elmúlt tételeket késznek vesszük, hogy ami ma kiment, ne menjen ki kétszer."""
    a = {}
    for kulcs, napok, ora, perc, fajl, _ in MENETREND:
        # a játékok maguk is tudják, mi ment már ki, azokat nyugodtan pótolhatjuk
        if fajl != 'telegram-jatek.yml' and most.weekday() in napok and ablak(most.date(), ora, perc)[0] <= most:
            a[kulcs] = most.date().isoformat()
    return a


def kovetkezo(a, ts, hatar):
    """A legközelebbi időpont a hatar előtt, amikor poszt esedékes, vagy None."""
    ts = (int(ts) // 60 + 1) * 60
    while ts <= hatar:
        if posztok(a, dt.datetime.fromtimestamp(ts, BP)):
            return ts
        ts += 60
    return None


def api(ut, adat=None):
    req = urllib.request.Request(f'https://api.github.com/repos/{os.environ["REPO"]}/{ut}',
                                 data=None if adat is None else json.dumps(adat).encode(),
                                 headers={'Authorization': f'Bearer {os.environ["GH_TOKEN"]}',
                                          'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
    return json.loads(b) if b else {}


def indit(fajl, be=None):
    api(f'actions/workflows/{fajl}/dispatches', {'ref': 'main', 'inputs': be or {}})
    print('Elindítva:', fajl, be or '', flush=True)


def varakozasi_perc():
    """A GitHub-környezetben beállított várakozási idő percben (0, ha nincs)."""
    try:
        szabalyok = api(f'environments/{KORNYEZET}').get('protection_rules') or []
    except Exception as ex:
        print('A környezet nem kérdezhető le:', ex)
        return 0
    return max([x.get('wait_timer') or 0 for x in szabalyok if x.get('type') == 'wait_timer'] + [0])


def ment(a):
    ut = os.environ['ALLAPOT']
    with open(ut, 'w') as f:
        json.dump(a, f, separators=(',', ':'))
    allapotag.ment(ut, os.environ['ALLAPOT_AG'], 'idozito.json', 'Időzítő állapota')


def kor(a):
    most = dt.datetime.now(BP)
    teendok = [(k, f, be, most.date().isoformat()) for k, f, be in posztok(a, most)]
    teendok += [(k, f, None, int(most.timestamp())) for k, f in gyakoriak(a, most.timestamp())]
    valtozott = False
    for kulcs, fajl, be, jel in teendok:
        try:
            indit(fajl, be)
        except Exception as ex:  # a következő kör újra megpróbálja
            print(f'::error::Nem sikerült elindítani: {fajl}: {ex}', flush=True)
            continue
        a[kulcs], valtozott = jel, True
    if valtozott:
        ment(a)


def main():
    try:
        with open(os.environ['ALLAPOT']) as f:
            a = json.load(f)
    except FileNotFoundError:
        a = kezdoallapot(dt.datetime.now(BP))
        ment(a)
    if varakozasi_perc() >= 5:
        try:
            kor(a)
        finally:
            indit('idozito.yml')
        return
    print('Tartalék mód: az „idozito” környezetben nincs beállítva a várakozási idő.')
    hatar = time.time() + VARAKOZAS
    while True:
        kor(a)
        kov = kovetkezo(a, time.time(), hatar)
        if not kov:
            print('Nincs több teendő ebben a futásban.')
            return
        print(f'Várakozás eddig: {dt.datetime.fromtimestamp(kov, BP):%Y-%m-%d %H:%M}', flush=True)
        time.sleep(max(1, kov - time.time()))


if __name__ == '__main__':
    main()
