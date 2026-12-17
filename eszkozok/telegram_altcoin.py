"""CRGG Radar – altcoin-bemutató a Telegram-csatornára, hetente kétszer (kedden és pénteken).

A coinok sorrendje az eszkozok/altcoin_lista.py szerinti, körbeforogva. Hogy melyik jön, azt a dátum dönti el
(hányadik keddi/pénteki alkalom ez ELSO_NAP óta), így nem kell állapotot menteni. Az árat, a helyezést és a
7 napos változást a CoinGeckóról kéri le; ha az nem érhető el, a poszt számok nélkül megy ki.
Környezeti változók:
  TOKEN, CHAT – a bot tokenje és a csatorna azonosítója (ha üres, csak kiírja, mit küldene)
  SORSZAM     – elhagyható, a bemutatandó coin sorszáma (kézi indításhoz, teszteléshez)
Csak a Python standard könyvtárát használja.
"""
import datetime as dt, html, json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altcoin_lista import ALTCOINOK  # noqa: E402

ALAP = 'https://crggradar.hu'
ELSO_NAP = dt.date(2026, 12, 18)  # péntek: az első bemutató napja
NAPOK = (1, 4)  # kedd, péntek (date.weekday())


def sorszam(nap):
    """Hányadik keddi/pénteki alkalom a nap ELSO_NAP óta (0-tól), a legutóbbi alkalomig visszaszámolva."""
    db = sum(1 for i in range((nap - ELSO_NAP).days + 1) if (ELSO_NAP + dt.timedelta(i)).weekday() in NAPOK)
    return max(db - 1, 0)


def szam(x, tiz=0):
    return f'{x:,.{tiz}f}'.replace(',', ' ').replace('.', ',')


def dollar(x):
    if x >= 1e9:
        return f'{szam(x / 1e9, 1)} milliárd dollár'
    if x >= 1e6:
        return f'{szam(x / 1e6, 1)} millió dollár'
    return f'{szam(x, 4 if x < 1 else 2)} dollár'


def piaci_adat(cg):
    url = f'https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids={cg}&price_change_percentage=7d'
    req = urllib.request.Request(url, headers={'User-Agent': 'CRGGRadar/1.0 (+https://crggradar.hu)', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        return d[0] if d else None
    except Exception as hiba:  # noqa: BLE001 – számok nélkül is kimehet a poszt
        print('CoinGecko nem érhető el:', hiba)
        return None


def uzenet(a, adat):
    e = html.escape
    url = f'{ALAP}/altcoinok/{a["slug"]}/'
    sorok = [f'🪙 <b>CRGG altcoin-bemutató: {e(a["nev"] if a["nev"] == a["jel"] else a["nev"] + " (" + a["jel"] + ")")}</b>', '', e(a['rovid']), '',
             f'<b>Mire jó?</b> {e(a["mire"].split(". ")[0].rstrip("."))}.']
    if adat and adat.get('current_price'):
        szamok = [f'ár: {dollar(adat["current_price"])}']
        if adat.get('market_cap_rank'):
            szamok.append(f'{adat["market_cap_rank"]}. a piaci érték szerint')
        v = adat.get('price_change_percentage_7d_in_currency')
        if v is not None:
            szamok.append(f'7 nap: {"+" if v >= 0 else "−"}{szam(abs(v), 1)}%')
        sorok += ['', '📊 ' + ' · '.join(szamok)]
    sorok += ['', f'✅ <b>Erőssége:</b> {e(a["erossegek"][0])}', f'⚠️ <b>Kockázata:</b> {e(a["kockazatok"][0])}',
              '', f'💡 {e(a["erdekesseg"])}',
              '', f'👉 <a href="{url}">Teljes bemutató a crggradar.hu-n</a>',
              '', '<i>Oktatási tartalom, nem befektetési tanács és nem vételi ajánlás.</i>']
    return '\n'.join(sorok), url


def main():
    n = int(os.environ['SORSZAM']) if (os.environ.get('SORSZAM') or '').strip() else sorszam(dt.date.today())
    a = ALTCOINOK[n % len(ALTCOINOK)]
    szoveg, url = uzenet(a, piaci_adat(a['cg']))
    print(f'#{n}: {a["nev"]}\n{szoveg}')
    token = (os.environ.get('TOKEN') or '').strip()
    chat = (os.environ.get('CHAT') or '').strip()
    if not token or not chat:
        print('Nincs beállítva a Telegram titok, nem küldtem el.')
        return
    adat = {'chat_id': chat, 'text': szoveg, 'parse_mode': 'HTML', 'link_preview_options': {'is_disabled': True}}
    req = urllib.request.Request(f'https://api.telegram.org/bot{token}/sendMessage', data=json.dumps(adat).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        v = json.load(r)
    if not v.get('ok'):
        raise SystemExit(f'Telegram hiba: {v.get("description")}')
    print('Elküldve.')


if __name__ == '__main__':
    main()
