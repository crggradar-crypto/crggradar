# CRGG Radar – a /dca/ oldal árfolyamadatai (az adatok.yml futtatja, naponta négyszer).
# Kimenet: adat/dca.json. Egyéves napi USD-árak a CoinGecko ingyenes API-jából. Csak a standard könyvtárat használja.
# Ha egy token lekérése nem sikerül vagy hibás, a korábbi sora marad, így az oldal nem ürül ki.
import json, math, os, sys, time, urllib.error, urllib.request

KI = sys.argv[1] if len(sys.argv) > 1 else 'adat/dca.json'
COINOK = ['bitcoin', 'ethereum', 'solana', 'hyperliquid', 'chainlink', 'bittensor', 'ondo-finance', 'sui', 'render-token',
          'venice-token', 'zcash', 'near']
URL = 'https://api.coingecko.com/api/v3/coins/{}/market_chart?vs_currency=usd&days=365&interval=daily'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; CRGGRadar/1.0; +https://crggradar.hu)', 'Accept': 'application/json'}
SZUNET = 13  # mp két kérés között: az ingyenes API percenként csak néhány kérést enged
MAX_KOR = 10 * 3600 * 1000  # ennél frissebb sort nem kér le újra (ezredmásodperc)


def atalakit(valasz):
    """CoinGecko market_chart válasz -> {'s': első időpont, 'e': utolsó időpont, 'p': árak}. Hibás adatnál ValueError."""
    sor = valasz.get('prices')
    if not isinstance(sor, list) or len(sor) < 210:
        raise ValueError('kevés árpont')
    p = [float(x[1]) for x in sor]
    if not all(math.isfinite(v) and v > 0 for v in p):
        raise ValueError('hibás ár')
    s, e = int(sor[0][0]), int(sor[-1][0])
    if e <= s:
        raise ValueError('hibás időpont')
    return {'s': s, 'e': e, 'p': [float(f'{v:.5g}') for v in p]}


def get(url):
    for p in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if p == 2 or e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError):
            if p == 2:
                raise
        time.sleep(30 * (p + 1))


def main():
    try:
        with open(KI, encoding='utf-8') as f:
            tokenek = json.load(f)['tokenek']
    except (OSError, ValueError, KeyError):
        tokenek = {}
    most, jo, elso = int(time.time() * 1000), 0, True
    for c in COINOK:
        regi = tokenek.get(c)
        if regi and len(regi['p']) > 300 and most - regi['e'] < MAX_KOR:
            continue
        if not elso:
            time.sleep(SZUNET)
        elso = False
        try:
            tokenek[c] = atalakit(get(URL.format(c)))
            jo += 1
        except Exception as e:
            print(f'{c}: nem sikerült, a korábbi adat marad ({e})')
    print(f'DCA-adatok: {jo} token frissült')
    if jo:
        tmp = KI + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'tokenek': {c: tokenek[c] for c in COINOK if c in tokenek}}, f, separators=(',', ':'))
        os.replace(tmp, KI)


if __name__ == '__main__':
    main()
