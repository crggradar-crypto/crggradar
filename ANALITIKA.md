# CRGG Radar – látogatottságmérés

## Mi mérődik automatikusan?

A közzététel előtti `eszkozok/utofeldolgozas.py` minden HTML-oldalba beilleszti a GoatCounter mérőkódot. Emiatt az oldalak URL-jei külön látszanak a GoatCounter **Pages** nézetében: főoldal, napi cikkek, Akadémia, Intelligence Center és eszközoldalak.

A közös fejléc és lábléc Telegram-hivatkozásai külön eseményként mérődnek:
- `telegram-header-mobile`
- `telegram-header-desktop`
- `telegram-footer`

A Telegram-feliratkozó dobozok kattintásai:
- `telegram-box-fooldal` (a főoldalon, a felső piaci számok alatt)
- `telegram-box-napi` (a napi elemzések végén)

Az események a GoatCounter **Events** nézetében jelennek meg.

## Közösségi kampánylinkek

A GoatCounter a `utm_campaign` és `utm_source` URL-paraméterek alapján automatikusan kampányt mér. Minden platformhoz külön `utm_source` értéket kell használni; ugyanahhoz az akcióhoz azonos `utm_campaign` érték tartozzon.

### 2026. decemberi induló kampány – főoldal

- Facebook: https://crggradar.hu/?utm_source=facebook&utm_medium=social&utm_campaign=crgg-radar-inditas-2026-12
- Instagram: https://crggradar.hu/?utm_source=instagram&utm_medium=social&utm_campaign=crgg-radar-inditas-2026-12
- Telegram: https://crggradar.hu/?utm_source=telegram&utm_medium=social&utm_campaign=crgg-radar-inditas-2026-12

### Cikkmegosztás

Cikk megosztásakor a főoldal helyett a cikk teljes URL-jét használd, és ugyanazokat a paramétereket fűzd hozzá. Példa:

`https://crggradar.hu/napi/CIKK-URL/?utm_source=facebook&utm_medium=social&utm_campaign=crgg-radar-inditas-2026-12`

A `CIKK-URL` helyére a tényleges cikk útvonala kerül.

## GoatCounter ellenőrzése

1. Nyisd meg: https://crggradar.goatcounter.com
2. **Pages**: mely oldalakat olvassák.
3. **Campaigns**: Facebook, Instagram és Telegram kampányforgalom.
4. **Events**: a Telegram-csatlakozási hivatkozások kattintásai.
5. **Top referrers**: egyéb külső hivatkozók.

A kampányok csak attól kezdve gyűjtenek adatot, hogy a paraméterezett linkeket ténylegesen közzétetted és valaki megnyitotta őket.

## Mit jelent a visszatérő látogató?

A GoatCounter sütimentes munkamenet-azonosítást használ. A dokumentáció szerint a munkamenet legfeljebb 8 órán át él a szolgáltató memóriájában. Ez alkalmas az ismételt oldalmegnyitások és az adott munkameneten belüli látogatások elkülönítésére, de nem ad tartós, több napos vagy több eszközön átívelő személyazonosítást. Ezért a CRGG Radar nem állít be sütit vagy tartós látogatóazonosítót csak a visszatérők méréséért.

## Adatvédelmi elv

A jelenlegi sütimentes GoatCounter-mérés marad. Nem vezetünk be hirdetési pixelt, sütit vagy tartós felhasználói azonosítót. A mérőkód minden HTML-oldalra a közzétételi utófeldolgozás során kerül be, ezért a változtatásokat az `eszkozok/utofeldolgozas.py` és a közös fejléc forrásában kell elvégezni, nem a generált HTML-oldalakon.
