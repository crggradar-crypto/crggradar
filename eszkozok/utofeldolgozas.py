# CRGG Radar – közzététel előtti utófeldolgozás (a pages.yml futtatja a _site mappán).
# A generált oldalak (főoldal, /tanulj/) a logót base64-ként többször is beágyazzák (egyenként ~88 KB).
# Ez a szkript a beágyazott SVG-ket külön fájlba (/kepek/<hash>.svg) teszi, és az oldalakban arra hivatkozik,
# így a böngésző egyszer tölti le és eltárolja. A tárolóban lévő fájlokat nem módosítja, csak a kiküldendő másolatot,
# ezért a reggeli újragenerálás után is működik. Csak a Python standard könyvtárát használja.
import base64, hashlib, os, re, sys

GYOKER = sys.argv[1] if len(sys.argv) > 1 else '_site'
MIN_HOSSZ = 4000  # ennél kisebb beágyazott képet nem érdemes kiemelni
MINTA = re.compile(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]{%d,})' % MIN_HOSSZ)


def main():
    os.makedirs(os.path.join(GYOKER, 'kepek'), exist_ok=True)
    kiirt = {}
    megtakaritas = 0
    for mappa, _, fajlok in os.walk(GYOKER):
        for nev in fajlok:
            if not nev.endswith('.html'):
                continue
            ut = os.path.join(mappa, nev)
            with open(ut, encoding='utf-8') as f:
                h = f.read()

            def csere(m):
                nonlocal megtakaritas
                b64 = m.group(1)
                try:
                    svg = base64.b64decode(b64, validate=True)
                except Exception:
                    return m.group(0)
                azon = hashlib.sha256(svg).hexdigest()[:12]
                if azon not in kiirt:
                    with open(os.path.join(GYOKER, 'kepek', azon + '.svg'), 'wb') as f:
                        f.write(svg)
                    kiirt[azon] = len(svg)
                uj = '/kepek/' + azon + '.svg'
                megtakaritas += len(m.group(0)) - len(uj)
                return uj

            uj_h = MINTA.sub(csere, h)
            if uj_h != h:
                with open(ut, 'w', encoding='utf-8') as f:
                    f.write(uj_h)
                print('átírva:', os.path.relpath(ut, GYOKER))
    print(f'kiemelt képek: {len(kiirt)}, megtakarítás: {megtakaritas // 1024} KB')


if __name__ == '__main__':
    main()
