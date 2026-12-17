"""CRGG Radar – heti biztonsági tipp a Telegram-csatornára (szerdánként).

A tippek az eszkozok/biztonsag.py TIPPEK listájából jönnek, a hét sorszáma szerint körbeforogva.
Környezeti változók: TOKEN, CHAT (ha üres, csak kiírja, mit küldene), HET (elhagyható, teszteléshez).
Csak a Python standard könyvtárát használja.
"""
import datetime as dt, html, json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from biztonsag import TIPPEK  # noqa: E402

ALAP = 'https://crggradar.hu'


def uzenet(het):
    cim, szoveg = TIPPEK[het % len(TIPPEK)]
    e = html.escape
    return (f'🛡️ <b>Heti biztonsági tipp: {e(cim)}</b>\n\n{e(szoveg)}\n\n'
            '⚠️ Ne feledd: a kriptoutalást nem lehet visszavonni, és a CRGG Radar adminjai soha nem írnak elsőként privátban.\n\n'
            f'👉 <a href="{ALAP}/biztonsag/">Biztonsági központ és 1 perces gyorsteszt</a>\n'
            f'🌐 <a href="{ALAP}">crggradar.hu</a>')


def main():
    ma = dt.date.today()
    het = int(os.environ.get('HET') or ma.isocalendar()[1] + 53 * (ma.year - 2026))
    szoveg = uzenet(het)
    print(szoveg)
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
