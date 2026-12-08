# CRGG Radar – crggradar.hu

Magyar nyelvű kriptopiaci elemző és oktató oldal: árfolyamok, BTC-szintek, derivatívák, bálnafigyelés, napi AI-összefoglaló, forintos árfolyamoldalak, szótár, útmutatók és kvíz. Statikus oldal, GitHub Pages szolgálja ki a `crggradar.hu` domainen.

*Nem befektetési tanács.*

## Honnan jönnek az adatok

| Mi | Ki frissíti | Mikor |
|---|---|---|
| Főoldal, `/tanulj/`, napi elemzés (`/napi/ÉÉÉÉ-HH-NN/`), forintos aloldalak, `sitemap.xml` | A „CRGG Radar adatfrissítés” ütemezett Claude-feladat. A projekt `tpl.html` sablonjából és `build_site.py` szkriptjéből generálja őket, majd „Automatikus adatfrissítés” üzenettel commitolja. | Naponta 07:43 (budapesti idő) |
| `adat/extra.json` – forintárak, félelem-kapzsiság index, bitcoin-hálózat, Hyperliquid-bálnák, ETF-áramlás, gazdasági naptár | `.github/workflows/adatok.yml` → `eszkozok/extra_adatok.py` | Naponta négyszer, és minden napi frissítés után |
| Telegram-riasztás kiugró mozgásnál | `.github/workflows/riasztas.yml` → `eszkozok/riasztas.py` (állapot: `adat/riasztas.json`) | Óránként ellenőriz |
| Napi Telegram-poszt | `.github/workflows/telegram.yml` | Új napi elemzés feltöltésekor |
| Közzététel | `.github/workflows/pages.yml` | Minden push és minden sikeres adatfrissítés után |

**Fontos:** a generált oldalakat (főoldal, `/tanulj/`, napi lapok, forintos aloldalak) **ne itt szerkeszd**, mert a következő reggeli frissítés felülírja őket. A kinézetet és a működést a projekt `tpl.html` / `build_site.py` fájljában kell módosítani. A kézzel írt oldalak (`/szotar/`, `/utmutato/`, `/kviz/`, `/szabalyozas/`) itt szerkeszthetők.

## Közzététel előtti utófeldolgozás

A `pages.yml` a kiküldés előtt lefuttatja az `eszkozok/utofeldolgozas.py` szkriptet. Ez csak a kiküldendő másolatot módosítja, a tárolóban lévő fájlokat nem, ezért a reggeli újragenerálás után is működik:

- **Logó:** a sablon által base64-ként többször beágyazott logót egyetlen `/kepek/<hash>.svg` fájlra cseréli. Így a főoldal mérete kb. 394 KB-ról 130 KB-ra csökken.
- **BTC-forgatókönyvek:** a sablonba beégetett, elavult szintek helyett a napi 30 napos árfolyamból számol szinteket. Esés: a 7 napos mélypont és a 30 napos mélypont, vagy ha a kettő egybeesik, kb. 5%-kal lejjebb. Alap: a 7 napos átlag sávja. Pattanás: a 7 napos csúcs. Fordulat: a 30 napos csúcs, vagy ha egybeesik a 7 napossal, kb. 4–5%-kal felette. Ezekre cseréli a kártyákat, a grafikon vonalait és az „ár mutatót”.
- **Élő árfolyam és TOP 20:** a főoldalba beilleszti a kézzel írt `/elo/elo.js`-t, és a CSP `connect-src` részében engedi a `https://api.coingecko.com` címet. A szkript a látogató böngészőjében 90 másodpercenként frissíti a figyelt tokeneket, és a „Figyelt tokenek” alá egy TOP 20 táblát tesz. Ha a CoinGecko nem érhető el, a reggeli pillanatkép marad.
- **Escapelés:** a bálnaradar néhány külső mezőjét (tárcacím, irány, csoport) a sablon szűretlenül tette az oldalba, ezeket szűri.

Ha a sablon szerkezete megváltozik, és egy minta nem illeszkedik, az adott csere egyszerűen elmarad, az oldal az eredeti formájában megy ki.

## Ha egy forrás kiesik

Az `extra_adatok.py` egy ideig a legutóbbi jó értéket tartja meg (forint, bálnák, hálózat: 12 óra; hangulatindex: 2 nap; naptár: 3 nap; ETF: 4 nap). Ennél régebbi adatot inkább elhagy, ilyenkor az oldalon a doboz egyszerűen nem jelenik meg. Az `extra.json` mezői:

- `frissitve`: részenként mutatja, mikor jött utoljára friss adat;
- `regi`: a most régiből megtartott részek;
- `lejart`: a túl régi, ezért elhagyott részek;
- `hibak`: az utolsó futás hibaüzenetei.

## Beállítás

- **Settings → Pages → Build and deployment → Source:** „GitHub Actions”.
- **Settings → Secrets and variables → Actions:** `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` (például `@crggradar`). Ha nincsenek beállítva, a Telegram-feladatok csak naplóznak.

## Mappák

- `adat/` – a workflow-k által írt adatfájlok
- `eszkozok/` – Python-szkriptek, csak a standard könyvtárat használják (az oldalra nem kerülnek ki)
- `fonts/` – saját tárolású betűtípusok
- `napi/` – napi elemzések és archívum (`napi/adat/` a nyers napi adatok)
- `szotar/`, `utmutato/`, `tanulj/`, `kviz/`, `szabalyozas/` – tartalmi oldalak
- `*-arfolyam-forint/` – forintos árfolyamoldalak
