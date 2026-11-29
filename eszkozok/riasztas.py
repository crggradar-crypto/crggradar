# CRGG Radar – Telegram-riasztás kiugró piaci eseménynél (GitHub Actions futtatja óránként).
# Csak akkor posztol, ha valami tényleg kiugró: nagy 24 órás ármozgás, vagy szélsőséges hangulat.
# Ugyanarra az eseményre 12 órán belül nem küld újra (állapot: adat/riasztas.json).
# Ha a TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID nincs beállítva, csak kiírja, mit küldene.
import json, os, sys, time, html, urllib.request, urllib.parse

ALLAPOT = 'adat/riasztas.json'
KUSZOB = {'bitcoin': ('BTC', 5.0), 'ethereum': ('ETH', 7.0), 'solana': ('SOL', 9.0), 'hyperliquid': ('HYPE', 10.0)}
SZUNET = 12 * 3600
UA = {'User-Agent': 'Mozilla/5.0 (compatible; CRGGRadar/1.0; +https://crggradar.hu)'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read())


def szam(x, tiz=0):
    s = f'{x:,.{tiz}f}'.replace(',', ' ').replace('.', ',')
    return s


def main():
    try:
        all_ = json.load(open(ALLAPOT))
    except Exception:
        all_ = {}
    most = int(time.time())
    uzenetek = []
    cg = get('https://api.coingecko.com/api/v3/simple/price?ids=' + ','.join(KUSZOB) + '&vs_currencies=usd&include_24hr_change=true')
    for cid, (tic, k) in KUSZOB.items():
        c = cg.get(cid) or {}
        ch = c.get('usd_24h_change')
        if ch is None or abs(ch) < k:
            continue
        kulcs = f'{tic}:{"fel" if ch > 0 else "le"}'
        if most - all_.get(kulcs, 0) < SZUNET:
            continue
        all_[kulcs] = most
        irany = 'emelkedett' if ch > 0 else 'esett'
        uzenetek.append(f'<b>{"🟢" if ch > 0 else "🔴"} {tic}: {"+" if ch > 0 else ""}{szam(ch, 1)}% 24 óra alatt</b>\n'
                        f'A {tic} ára {szam(abs(ch), 1)} százalékot {irany} az elmúlt egy napban, most ${szam(c["usd"], 2 if c["usd"] < 100 else 0)}.')
    try:
        f = get('https://api.alternative.me/fng/?limit=1')['data'][0]
        v = int(f['value'])
        if v <= 15 or v >= 85:
            kulcs = 'FNG:' + ('felelem' if v <= 15 else 'kapzsisag')
            if most - all_.get(kulcs, 0) >= 24 * 3600:
                all_[kulcs] = most
                nev = 'rendkívüli félelem' if v <= 15 else 'rendkívüli kapzsiság'
                uzenetek.append(f'<b>{"😱" if v <= 15 else "🤑"} Félelem és kapzsiság index: {v}</b>\nA piaci hangulat most: {nev}. '
                                'Ilyenkor a legnagyobb a kísértés a kapkodó döntésekre.')
    except Exception as e:
        print('fng hiba', e, file=sys.stderr)
    if not uzenetek:
        print('Nincs kiugró esemény.')
        return
    szoveg = '\n\n'.join(uzenetek) + '\n\n<a href="https://crggradar.hu/">Részletek a CRGG Radaron</a>\n<i>Nem befektetési tanács.</i>'
    print(szoveg)
    tok, chat = os.environ.get('TOKEN'), os.environ.get('CHAT')
    if tok and chat:
        adat = urllib.parse.urlencode({'chat_id': chat, 'text': szoveg, 'parse_mode': 'HTML',
                                       'link_preview_options': json.dumps({'is_disabled': True})}).encode()
        urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{tok}/sendMessage', data=adat), timeout=30).read()
        print('Elküldve.')
    else:
        print('Nincs Telegram titok, nem küldtem el.')
    os.makedirs('adat', exist_ok=True)
    json.dump(all_, open(ALLAPOT, 'w'))


if __name__ == '__main__':
    main()
