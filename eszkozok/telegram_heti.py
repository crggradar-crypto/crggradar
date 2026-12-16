"""CRGG Akadémia – heti Telegram-poszt: heti lecke + heti fogalom, utána egy kvízkérdés Telegram-szavazásként.

A tartalom az Akadémia leckéiből (eszkozok/akademia_leckek.py) és a szótár listájából (szotar/index.html) jön,
a hét sorszáma szerint körbeforogva, így minden héten más. Környezeti változók:
  TOKEN  – a bot tokenje (ha üres, csak kiírja, mit küldene)
  CHAT   – a csoport/csatorna azonosítója
  HET    – elhagyható, a használt hét sorszáma (teszteléshez)
Csak a Python standard könyvtárát használja.
"""
import datetime as dt, html, json, os, random, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from akademia_leckek import LECKEK, SZINTEK  # noqa: E402

ALAP = 'https://crggradar.hu'


def fogalmak():
    h = open('szotar/index.html', encoding='utf-8').read()
    return [(s, html.unescape(n), html.unescape(r)) for s, n, r in
            re.findall(r'<li[^>]*><a href="([^"/]+)/">([^<]+)</a><br><span class="m">([^<]*)</span></li>', h)]


def tartalom(het):
    L = LECKEK[het % len(LECKEK)]
    kerdes, valaszok, jo, magyar = L['kviz'][(het // len(LECKEK)) % len(L['kviz'])]
    sorrend = list(range(len(valaszok)))
    random.Random(f'heti-{het}').shuffle(sorrend)
    jo = sorrend.index(jo)
    valaszok = [valaszok[i] for i in sorrend]
    F = fogalmak()
    slug, nev, rovid = F[(het * 7) % len(F)]  # 7 lépésenként, hogy a szomszédos hetek fogalmai eltérjenek
    e = html.escape
    lecke_url = f'{ALAP}/akademia/{L["slug"]}/'
    szoveg = (f'<b>CRGG Akadémia – a hét leckéje</b>\n\n'
              f'<a href="{lecke_url}">{e(L["cim"])}</a>\n{L["szint"]}. szint ({e(SZINTEK[L["szint"]][0])}) · {L["perc"]} perc kvízzel együtt\n\n'
              f'<b>A hét fogalma: {e(nev)}</b>\n{e(rovid)}\n<a href="{ALAP}/szotar/{slug}/">Bővebben a szótárban</a>\n\n'
              f'Alatta a heti kvízkérdés. Kérdésed van a leckéhez? Írd meg itt a csoportban!\n\n'
              f'<i>Oktatási tartalom, nem befektetési tanács.</i>')
    lab = f' Lecke: crggradar.hu/akademia/{L["slug"]}/'
    magyarazat = magyar if len(magyar) + len(lab) <= 200 else magyar[:200 - len(lab) - 1].rstrip() + '…'
    szavazas = {'question': f'Heti kvíz: {kerdes}'[:300], 'options': [{'text': v[:100]} for v in valaszok], 'type': 'quiz',
                'correct_option_id': jo, 'explanation': magyarazat + lab, 'is_anonymous': True}
    return szoveg, lecke_url, szavazas


def kuld(token, modszer, adat):
    req = urllib.request.Request(f'https://api.telegram.org/bot{token}/{modszer}', data=json.dumps(adat).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        v = json.load(r)
    if not v.get('ok'):
        raise SystemExit(f'Telegram hiba ({modszer}): {v.get("description")}')


def main():
    het = int(os.environ.get('HET') or dt.date.today().isocalendar()[1] + 53 * (dt.date.today().year - 2026))
    szoveg, url, szavazas = tartalom(het)
    token = (os.environ.get('TOKEN') or '').strip()
    chat = (os.environ.get('CHAT') or '').strip()
    print(szoveg, '\n---\n', json.dumps(szavazas, ensure_ascii=False, indent=1))
    if not token or not chat:
        print('Nincs beállítva a Telegram titok, nem küldtem el.')
        return
    kuld(token, 'sendMessage', {'chat_id': chat, 'text': szoveg, 'parse_mode': 'HTML',
                                'link_preview_options': {'url': url, 'prefer_large_media': True}})
    kuld(token, 'sendPoll', dict(szavazas, chat_id=chat))
    print('Elküldve.')


if __name__ == '__main__':
    main()
