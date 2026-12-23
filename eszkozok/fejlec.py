# CRGG Radar – közös fejléc és lábléc-kiegészítés.
# Egy helyen van a menü, hogy minden oldalon ugyanaz jelenjen meg:
#  - az utofeldolgozas.py közzététel előtt ezzel cseréli le a generált és a kézzel írt oldalak régi fejlécét,
#  - az akademia.py ezzel írja az Akadémia oldalait.
# A fejléc JavaScript nélkül is működik (sok oldal CSP-je tiltja a szkriptet): asztali gépen a csoportok
# egérrel vagy billentyűzettel (fókusz) nyílnak, mobilon a „Menü” gomb egy rejtett jelölőnégyzetet kapcsol.
import html

TELEGRAM = 'https://t.me/CRGGRADAR'
FEJLEC_CSS = '/kozos/fejlec.css'

# 5 fő csoport. Az első link a csoport „gazdája”: érintőképernyőn erre visz a csoport neve.
MENU = [
    ('Piac', '/#piac', [
        ('Áttekintés', '/#piac'),
        ('Hangulat és forint', '/#hangulat'),
        ('BTC forgatókönyvek', '/#btc'),
        ('Likvidációk', '/#tokeattetel'),
        ('Bitcoin ETF-ek', '/#etf'),
        ('Bálnaradar', '/#balnak'),
        ('Eseménynaptár', '/#naptar'),
    ]),
    ('Elemzések', '/napi/', [
        ('AI napi összefoglaló', '/#ai'),
        ('Intelligence Center', '/intelligence/'),
        ('Napi archívum', '/napi/'),
    ]),
    ('Akadémia', '/akademia/', [
        ('Tanulási útvonal', '/akademia/'),
        ('Kezdőknek (Tanulj)', '/tanulj/'),
        ('Útmutatók', '/utmutato/'),
        ('Szótár', '/szotar/'),
        ('Altcoin-bemutatók', '/altcoinok/'),
        ('Kvíz', '/kviz/'),
    ]),
    ('Eszközök', '/#eszkozok', [
        ('Kripto-adókalkulátor', '/ado/'),
        ('DCA figyelő', '/dca/'),
        ('BTC forintban', '/bitcoin-arfolyam-forint/'),
        ('ETH forintban', '/ethereum-arfolyam-forint/'),
        ('Saját portfólió', '/#portfolio'),
        ('Gyerekmegtakarítás-kalkulátor', '/tanulj/#gyerek'),
        ('Ajánlott hardvertárcák', '/biztonsag/#hardvertarcak'),
    ]),
    ('Biztonság', '/biztonsag/', []),
    ('Szabályozás', '/szabalyozas/', []),
]

TG_IKON = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" '
           'd="M21.4 4.1 2.9 11.2c-1.3.5-1.3 1.2-.2 1.5l4.7 1.5 1.8 5.6c.2.6.4.8.8.8.4 0 .6-.2.9-.5l2.3-2.2 4.8 3.5c.9.5 1.5.2 1.7-.8'
           'l3.1-14.7c.3-1.3-.5-1.9-1.4-1.5zM9.6 14.2l-.4 4.1-1.4-4.6 10.4-6.6-8.6 7.1z"/></svg>')


def _a(cim, href, aktiv=False):
    jel = ' aria-current="page"' if aktiv else ''
    return f'<a href="{html.escape(href)}"{jel}>{html.escape(cim)}</a>'


def fejlec_html(aktiv_csoport='', status_html=''):
    """A közös fejléc HTML-je. aktiv_csoport: a kiemelendő csoport neve (pl. 'Akadémia')."""
    csoportok = []
    for nev, gazda, elemek in MENU:
        cls = 'cgf-grp on' if nev == aktiv_csoport else 'cgf-grp'
        if not elemek:
            csoportok.append(f'<div class="{cls}"><a class="cgf-gt" href="{gazda}">{html.escape(nev)}</a></div>')
            continue
        lista = ''.join(_a(c, h) for c, h in elemek)
        csoportok.append(
            f'<div class="{cls}"><a class="cgf-gt" href="{gazda}" aria-haspopup="true">{html.escape(nev)}'
            f'<span class="cgf-car" aria-hidden="true"></span></a><div class="cgf-dd">{lista}</div></div>')
    return (
        '<header class="cgf">\n<div class="cgf-in">\n'
        '<a class="cgf-logo" href="/" aria-label="CRGG Radar – főoldal">'
        '<img src="/ikon.svg" alt="" width="34" height="34"><span>CRGG Radar</span></a>\n'
        '<input type="checkbox" id="cgf-t" class="cgf-t" aria-label="Menü megnyitása">'
        '<label for="cgf-t" class="cgf-hb" aria-hidden="true"><span></span>Menü</label>\n'
        f'<nav class="cgf-nav" aria-label="Fő menü">{"".join(csoportok)}'
        f'<a class="cgf-tg cgf-tg-m" href="{TELEGRAM}" target="_blank" rel="noopener" data-goatcounter-click="telegram-header-mobile">{TG_IKON}Telegram-csoport</a></nav>\n'
        f'{status_html}'
        f'<a class="cgf-tg" href="{TELEGRAM}" target="_blank" rel="noopener" title="CRGG Radar Telegram-csoport" data-goatcounter-click="telegram-header-desktop">{TG_IKON}<span>Közösség</span></a>\n'
        '</div>\n</header>')


def lablec_html():
    """A láblécbe tett közösségi sor (Telegram + Akadémia)."""
    return (f'<div class="cgf-ft">Kérdésed van? <a href="{TELEGRAM}" target="_blank" rel="noopener" data-goatcounter-click="telegram-footer">{TG_IKON} '
            'Csatlakozz a CRGG Radar Telegram-csoporthoz</a> · <a href="/akademia/">CRGG Akadémia</a> · <a href="/biztonsag/">Biztonság</a> · '
            '<a href="/adatvedelem/">Adatvédelem</a></div>')


def telegram_doboz_html(cim, szoveg, esemeny):
    """Feltűnő feliratkozó doboz. esemeny: a kattintás neve a GoatCounterben, hogy helyenként mérhető legyen."""
    return (f'<aside class="cgf-tgd" aria-label="Telegram-csatorna"><span class="cgf-tgd-i">{TG_IKON}</span>'
            f'<div class="cgf-tgd-sz"><p class="cgf-tgd-c">{html.escape(cim)}</p><p>{html.escape(szoveg)}</p></div>'
            f'<a class="cgf-tgd-g" href="{TELEGRAM}" target="_blank" rel="noopener" data-goatcounter-click="{esemeny}">'
            'Feliratkozom a Telegramon</a></aside>')


def akademia_csik_html(hol):
    """Vékony sáv az Akadémiához tartozó régi oldalak tetején (Tanulj, Útmutatók, Szótár, Kvíz)."""
    return (f'<div class="cgf-ak"><a href="/akademia/">CRGG Akadémia</a> <span aria-hidden="true">›</span> '
            f'{html.escape(hol)} <a class="cgf-ak-r" href="/akademia/">Tanulási útvonal →</a></div>')
