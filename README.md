# CRGG Radar – crggradar.hu

Magyar nyelvű kriptopiaci elemző és oktató oldal: árfolyamok, BTC-szintek, derivatívák, bálnafigyelés, napi AI-összefoglaló, forintos árfolyamoldalak, szótár, útmutatók és kvíz. Statikus oldal, GitHub Pages szolgálja ki a `crggradar.hu` domainen.

*Nem befektetési tanács.*

## Honnan jönnek az adatok

| Mi | Ki frissíti | Mikor |
|---|---|---|
| Főoldal, `/tanulj/`, napi elemzés (`/napi/ÉÉÉÉ-HH-NN/`), forintos aloldalak, `sitemap.xml` | A „CRGG Radar adatfrissítés” ütemezett Claude-feladat. A projekt `tpl.html` sablonjából és `build_site.py` szkriptjéből generálja őket, majd „Automatikus adatfrissítés” üzenettel commitolja. | Naponta 07:43 (budapesti idő) |
| `adat/extra.json` – forintárak, félelem-kapzsiság index, bitcoin-hálózat, Hyperliquid-bálnák, ETF-áramlás, gazdasági naptár | `.github/workflows/adatok.yml` → `eszkozok/extra_adatok.py` | Hatóránként, és minden napi frissítés után |
| `adat/dca.json` – a `/dca/` oldal 12 tokenjének egyéves napi árai | `.github/workflows/adatok.yml` → `eszkozok/dca_adatok.py` | Naponta négyszer |
| Telegram-riasztás kiugró mozgásnál | `.github/workflows/riasztas.yml` → `eszkozok/riasztas.py` (állapot: `adat/riasztas.json`) | Óránként ellenőriz (Időzítő) |
| Napi Telegram-poszt | `.github/workflows/telegram.yml` | Új napi elemzés feltöltésekor |
| Bálnariasztás (Hyperliquid-bálnák, nagy BTC/ETH-utalások, stablecoin-kibocsátás, likvidációs hullámok) | `.github/workflows/balnariasztas.yml` → `eszkozok/balnariasztas.py` (állapot: a `balnariasztas-allapot` ágon) | Kb. 20 percenként, 24 óránként max. 1 poszt |
| Közzététel | `.github/workflows/pages.yml` | Minden push és minden sikeres adatfrissítés után |

**Fontos:** a generált oldalakat (főoldal, `/tanulj/`, napi lapok, forintos aloldalak) **ne itt szerkeszd**, mert a következő reggeli frissítés felülírja őket. A kinézetet és a működést a projekt `tpl.html` / `build_site.py` fájljában kell módosítani. A kézzel írt oldalak (`/szotar/`, `/utmutato/`, `/kviz/`, `/szabalyozas/`) itt szerkeszthetők.

## Közzététel előtti utófeldolgozás

A `pages.yml` a kiküldés előtt lefuttatja az `eszkozok/utofeldolgozas.py` szkriptet. Ez csak a kiküldendő másolatot módosítja, a tárolóban lévő fájlokat nem, ezért a reggeli újragenerálás után is működik:

- **Logó:** a sablon által base64-ként többször beágyazott logót egyetlen `/kepek/<hash>.svg` fájlra cseréli. Így a főoldal mérete kb. 394 KB-ról 130 KB-ra csökken.
- **BTC-forgatókönyvek:** a sablonba beégetett, elavult szintek helyett a napi 30 napos árfolyamból számol szinteket. Esés: a 7 napos mélypont és a 30 napos mélypont, vagy ha a kettő egybeesik, kb. 5%-kal lejjebb. Alap: a 7 napos átlag sávja. Pattanás: a 7 napos csúcs. Fordulat: a 30 napos csúcs, vagy ha egybeesik a 7 napossal, kb. 4–5%-kal felette. Ezekre cseréli a kártyákat, a grafikon vonalait és az „ár mutatót”.
- **Forintos árfolyamoldalak:** az `eszkozok/forint_oldalak.py` közzétételkor az `adat/extra.json`-ból írja be az árat, az átváltó táblázatokat, a gyakori kérdés számát és a 7 napos grafikont, így egy oldalon belül minden szám egyezik.
- **Élő árfolyam és TOP 20:** a főoldalba beilleszti a kézzel írt `/elo/elo.js`-t, és a CSP `connect-src` részében engedi a `https://api.coingecko.com` címet. A szkript a látogató böngészőjében 2 percenként, egyetlen kéréssel frissíti a figyelt tokeneket, és a „Figyelt tokenek” alá egy TOP 20 táblát tesz. Ha a CoinGecko korlátoz vagy nem érhető el, ritkábban próbálkozik, és addig a legfrissebb mentett adat látszik (a böngészőé vagy az `adat/extra.json` „piac” része), időponttal, „Pillanatkép” jelzéssel.
- **Egységes fejléc és menü:** minden oldal régi fejlécét a közös, 5 csoportos menüre cseréli (Piac, Elemzések, Akadémia, Eszközök, Szabályozás), Telegram-gombbal. A menü egy helyen van: `eszkozok/fejlec.py`, a stílusa `kozos/fejlec.css`. JavaScript nélkül is működik, mobilon „Menü” gombbal nyílik. A láblécbe Telegram-csoport és Akadémia sor kerül, a Tanulj/Útmutatók/Szótár/Kvíz oldalak tetejére „CRGG Akadémia ›” sáv.
- **„Mit jelent ez?” linkek:** a főoldal Hangulat, BTC, Likvidációk, ETF, Bálnaradar és Naptár blokkjából a megfelelő Akadémia-leckére.
- **Szakszavak magyarázata:** a főoldal néhány címkéjében (open interest, funding, dominancia, hashrate…) a szakszó pontozott aláhúzást kap; fölé víve a szótár rövid meghatározása jelenik meg, kattintásra a szótár oldala nyílik. A szöveg a `/szotar/` listájából jön.
- **Eseménynaptár:** a blokk akkor is látszik, ha nincs közelgő esemény (ilyenkor ezt írja ki), így a menüpont nem mutat a semmibe.
- **Bitcoin-ártörténet:** a sablonba égetett hosszú BTC-idősor végére a napi pillanatkép mai árát fűzi, így a Tanulj oldal „Ma” értéke és a gyerek-kalkulátor friss árral számol.
- **Escapelés:** a bálnaradar néhány külső mezőjét (tárcacím, irány, csoport) a sablon szűretlenül tette az oldalba, ezeket szűri.

Ha a sablon szerkezete megváltozik, és egy minta nem illeszkedik, az adott csere egyszerűen elmarad, az oldal az eredeti formájában megy ki.

## CRGG Akadémia (`/akademia/`)

Kézzel szerkeszthető, nem írja felül a reggeli frissítés. A leckék szövege az `eszkozok/akademia_leckek.py` fájlban van (szint, cím, törzsszöveg, élő blokk, mini kvíz). Módosítás után futtasd a tároló gyökeréből: `python3 eszkozok/akademia.py`, és commitold az `akademia/` mappát. A haladás és a kvíz eredménye csak a látogató böngészőjében (localStorage) tárolódik. A sitemapbe az utófeldolgozás teszi be az Akadémia oldalait.

- **Szintzáró kvízek:** `/akademia/szintzaro-1/` … `-3/`, 8 véletlen kérdés a szint leckéiből, legalább 6 jó kell a jelvényhez. A kérdéseket az `akademia.py` a leckékből veszi.
- **Jelvények:** a képeket (`akademia/jelveny/szint-N.png`) a `node eszkozok/jelvenyek.js` készíti Playwright-tal; a megosztható oldalak `/akademia/jelveny/N/`.

## DCA figyelő (`/dca/`)

Kézzel írt oldal (`dca/index.html`), a reggeli frissítés nem írja felül. A 200 napos átlagtól mért eltérés alapján mutatja, mekkora szorzót ad a szabály (−30% alatt 2×, −10%-ig 1,5×, ±10% 1×, +40%-ig 0,5×, felette 0). Az árakat az `adat/dca.json`-ból veszi, az utolsó árat a látogató böngészője 2 percenként frissíti a CoinGeckóról. A látogató kerete és arányai csak a saját böngészőjében tárolódnak. Új token: a `dca/index.html` `T` listájába és az `eszkozok/dca_adatok.py` `COINOK` listájába is be kell írni.

## Szótár

A 14 régi fogalom oldala kézzel írt. Az újak az `eszkozok/szotar_fogalmak.py`-ban vannak; `python3 eszkozok/szotar.py` megírja az oldalaikat, és ábécérendben, keresővel újraírja a `/szotar/` listát.

## Altcoin-bemutatók (`/altcoinok/`)

Kézzel szerkeszthető, a reggeli frissítés nem írja felül. A tartalom az `eszkozok/altcoin_lista.py`-ban van; módosítás után `python3 eszkozok/altcoin.py`, és commitold az `altcoinok/` mappát. A menüben az Akadémia alatt van.

A Telegram-csatornára a `.github/workflows/telegram-altcoin.yml` → `eszkozok/telegram_altcoin.py` posztol kedden és pénteken, a lista sorrendjében, körbeforogva (a dátumból számolja, melyik jön). Az árat, a helyezést és a 7 napos változást a CoinGeckóról kéri le. Kézzel is indítható, a `sorszam` mezővel egy adott coin küldhető ki.

## Biztonsági központ (`/biztonsag/`)

Kézzel szerkeszthető, a reggeli frissítés nem írja felül; a menüben külön „Biztonság” pont, a láblécben is van link. A tartalom (csalások, biztonságtechnikai rések, gyorsteszt) az `eszkozok/biztonsag.py`-ban van; módosítás után `python3 eszkozok/biztonsag.py`, és commitold a `biztonsag/` mappát. A gyorsteszt (`biztonsag/gyorsteszt.js`) csak a böngészőben számol, semmit nem ment. Az „Ajánlott hardvertárcák” rész a `TARCAK` listából épül: partnerlinkhez írd át a `link` mezőt, és állítsd `jutalekos=True`-ra (ekkor jelölést és `rel="sponsored"`-et kap).

Szerdánként heti biztonsági tipp megy a Telegram-csatornára: `.github/workflows/telegram-biztonsag.yml` → `eszkozok/telegram_biztonsag.py`, a rések és csalások listájából körbeforogva.

## Heti Telegram-poszt

`.github/workflows/telegram-heti.yml` → `eszkozok/telegram_heti.py`: hétfőnként a hét leckéje és fogalma, utána egy kvízkérdés Telegram-szavazásként (quiz típus). Ugyanazokat a titkokat használja, mint a napi poszt. Kézzel is indítható (Actions → Run workflow); helyben `HET=12 python3 eszkozok/telegram_heti.py` csak kiírja, mit küldene.

## Telegram-játékok

`.github/workflows/telegram-jatek.yml` → `eszkozok/telegram_jatek.py`: hétfőn 12:15-kor heti BTC-tippverseny (szavazás öt ársávval, szerda 20:00-ig), vasárnap 20:05-kor az eredmény a találati aránnyal, szerdán 15:15-kor villámkvíz az Akadémia kérdéseiből. Az állapot a `telegram-jatek-allapot` ágon van. Kézzel is indítható; a `proba` bepipálásával csak a naplóba ír.

## Időzítő

A GitHub saját ütemezője ebben a repóban csak 4–9 óránként indít futást, ezért a posztokat a `.github/workflows/idozito.yml` → `eszkozok/idozito.py` indítja. Láncban fut: kb. 10 percenként megnézi a `MENETREND` listát (magyar idő, télen-nyáron), elindítja az esedékes feladatot, majd újraindítja önmagát. Időpontot módosítani ott kell.

- **Egyszeri beállítás:** Settings → Environments → `idozito` → Wait timer: 10 → Save protection rules. Enélkül tartalék módban megy: a cron indítja, és a következő posztig legfeljebb 5,3 órát vár.
- **Leállítás:** Actions → Időzítő → Disable workflow.
- **Állapot:** az `idozito-allapot` ágon (mi indult már el ma).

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
- `akademia/` – CRGG Akadémia (az `eszkozok/akademia.py` generálja)
- `kozos/` – minden oldal közös stílusa (fejléc, menü)
- `*-arfolyam-forint/` – forintos árfolyamoldalak
