# CRGG Akadémia – a leckék tartalma. Az akademia.py ebből építi az /akademia/ oldalakat.
# Egy lecke: slug, szint (1–4), cím, olvasási idő, „mit tanulsz”, törzsszöveg (HTML), élő blokk a főoldalon,
# továbbolvasás (meglévő oldalak), kapcsolódó szótári fogalmak, és egy 3 kérdéses mini kvíz.
# Kvízkérdés: (kérdés, [válaszok], helyes_index, magyarázat). A helyes válasz itt mindig az első, az építés keveri össze.
# A válaszok legyenek hasonló hosszúak és hihetők (a tests/test_oktatas.py ellenőrzi), hogy ne lehessen kitalálni a jót.

SZINTEK = {
    1: ('Alapok', 'kezdő', 'Ha most ismerkedsz a kriptóval: mi a bitcoin, hogyan őrizd biztonságban, hogyan vásárolj szabályosan, és mire figyelj az adózásnál.'),
    2: ('Haladó', 'középhaladó', 'Ha már érted az alapokat: ethereum, altcoinok és stablecoinok, DeFi, piaci ciklusok, ETF-ek, grafikonolvasás és kockázatkezelés.'),
    3: ('Piacolvasás a CRGG adataival', 'haladó', 'A főoldal élő blokkjai lépésről lépésre: tőkeáttétel és likvidációk, open interest és funding, hangulatindex, bálnák, BTC-forgatókönyvek, makronaptár.'),
    4: ('Gyakorlat', 'gyakorlati', 'Próbáld ki tét nélkül, mielőtt élesben csinálod: utalás, megbízások, csalások felismerése és az adóbevallás, mindegyik gyakorlófeladattal.'),
}

LECKEK = [
    # ---------------- 1. szint ----------------
    dict(
        slug='mi-a-bitcoin', szint=1, cim='Mi a pénz, és mi a bitcoin?', perc=3,
        tanulsz=['mire való a pénz, és ki bocsátja ki a forintot', 'mi a bitcoin, és miért nincs mögötte központi kibocsátó', 'miért ingadozik ennyire az ára'],
        torzs='''
<p>A pénznek három fő feladata van: <b>csereeszköz</b> (fizetsz vele), <b>értékmérő</b> (forintban mondjuk meg, mennyibe kerül valami) és <b>értéktároló</b> (félre lehet tenni). A forintot a Magyar Nemzeti Bank bocsátja ki, a számládat a bankod vezeti, és ha utalsz, a bankok rendszere tartja nyilván, kinek mennyi pénze van.</p>
<h2>Mi a bitcoin?</h2>
<p>A bitcoin 2009-ben indult internetes pénz. A kitalálója Satoshi Nakamoto álnéven publikált, a valódi kilétét ma sem tudjuk. A lényeg: <b>nincs központi kibocsátója</b>. Nincs bank vagy cég, amely eldöntené, mennyi bitcoin legyen, vagy ki utalhat. A szabályokat a hálózatban részt vevő számítógépek közösen tartatják be.</p>
<ul>
<li><b>Korlátos mennyiség:</b> legfeljebb 21 millió bitcoin lesz. Ezt a szabályt egyetlen szereplő sem írhatja át.</li>
<li><b>Új bitcoin a bányászattal keletkezik</b>, nagyjából tízpercenként, és ez a mennyiség kb. négyévente feleződik (ez a <a href="/szotar/halving/">felezés</a>).</li>
<li><b>Osztható:</b> 1 bitcoin 100 millió „satoshi”, ezért nem kell egészet venni, néhány ezer forintért is lehet.</li>
</ul>
<h2>Miért ingadozik ennyire az ára?</h2>
<p>A kínálat szabályokhoz kötött, a kereslet viszont naponta változik: hírek, a befektetők hangulata, a kamatok és a nagy szereplők vételei vagy eladásai is mozgatják. A kriptopiac a részvény- vagy kötvénypiachoz képest kicsi, ezért egy-egy nagyobb vétel vagy eladás is erősebben látszik az árban. Egy nap alatt 5–10%-os mozgás sem ritka, és a történelme során többször esett 70–80%-ot a csúcsáról.</p>
<p>Az emberek több okból tartanak bitcoint: van, aki „digitális aranyként” értéktárolásra, van, aki határokon átnyúló utalásra, és sokan rövid távú spekulációra. Hogy melyik cél ésszerű, az a te helyzetedtől függ, ezt ez az oldal nem döntheti el helyetted.</p>''',
        elo=('Nézd meg a főoldalon, mennyit ér most a bitcoin dollárban és forintban, és mennyit mozdult az elmúlt 24 órában.', '/#piac', 'Piaci összkép'),
        tovabb=[('Tanulj: kezdőknek, ártörténettel', '/tanulj/#kezdo'), ('Bitcoin árfolyam forintban', '/bitcoin-arfolyam-forint/')],
        szotar=[('Felezés (halving)', 'halving'), ('Bika- és medvepiac', 'bika-medve'), ('Bitcoin (BTC)', 'bitcoin'), ('Satoshi', 'satoshi')],
        kviz=[
            ('Legfeljebb hány bitcoin létezhet?', ['21 millió', '100 millió', 'Nincs felső határ'], 0, 'A bitcoin szabályai 21 millióban rögzítik a maximális mennyiséget.'),
            ('Ki bocsátja ki az új bitcoint?', ['A hálózat, bányászattal, rögzített szabályok szerint', 'Satoshi Nakamoto alapítványa, éves terv szerint', 'A nagy tőzsdék közösen, a kereslet alapján'], 0, 'Nincs központi kibocsátó: az új bitcoin bányászattal, a szabályok szerint keletkezik.'),
            ('Kell egy egész bitcoint venni, ha bitcoinod akarsz?', ['Nem, a töredékét is meg lehet venni', 'Igen, csak egész bitcoint lehet venni', 'Nem, de legalább egy tizedet kell venni'], 0, 'A bitcoin osztható, kis összegért is lehet a töredékét venni.'),
        ]),
    dict(
        slug='blokklanc', szint=1, cim='A blokklánc egyszerűen', perc=3,
        tanulsz=['mi az a blokklánc', 'miért nehéz meghamisítani', 'mi a bányászat és a tranzakciós díj'],
        torzs='''
<p>Képzelj el egy füzetet, amelybe minden utalást beírnak, és ebből a füzetből több tízezer pontos másolat van szerte a világon. Ha valaki a saját példányában átírna egy sort, a többi példány azonnal elárulná. Nagyjából ez a <b>blokklánc</b>: nyilvános, közösen vezetett főkönyv.</p>
<h2>Miért „lánc”?</h2>
<p>Az utalásokat csomagokba, úgynevezett <b>blokkokba</b> gyűjtik. Minden blokk tartalmazza az előző blokk digitális ujjlenyomatát (hash). Ha egy régi blokkban egyetlen számjegy megváltozna, megváltozna az ujjlenyomata is, és ezzel minden utána következő blokk érvénytelenné válna. A hamisítónak az összes későbbi blokkot újra kellene számolnia, gyorsabban, mint a hálózat többi része együttvéve. A bitcoinnál ez gyakorlatilag lehetetlen.</p>
<h2>Ki írja a következő blokkot?</h2>
<ul>
<li><b>Bányászat (proof of work):</b> a bitcoinnál a bányászok számítási versenyt futnak. Aki elsőként talál érvényes megoldást, az írhatja a következő blokkot, és jutalmat kap: új bitcoint és az utalások díjait. A hálózat összes számítási teljesítménye a <i>hashrate</i>.</li>
<li><b>Letét (proof of stake):</b> az ethereum és sok más lánc ehhez a módszerhez tartozik. Itt nem számítási teljesítménnyel, hanem lekötött coinokkal (letéttel) lehet részt venni, és a csalót a letétje elvesztésével büntetik.</li>
</ul>
<h2>Nyilvános, de nem név szerinti</h2>
<p>A bitcoin-blokkláncon bárki láthatja a címeket és az összegeket, a neveket viszont nem. Ez <b>álnév</b>, nem teljes névtelenség: ha egy címet egyszer összekötnek a személyeddel (például egy azonosított tőzsdei kiutalásnál), a mozgásai visszakövethetők.</p>
<h2>Tranzakciós díj</h2>
<p>Egy blokkba korlátozott számú utalás fér. Ha sokan akarnak egyszerre utalni, a magasabb díjat ajánlók kerülnek be előbb, ezért torlódáskor nő a díj. Az ethereumnál ezt <a href="/szotar/gas-dij/">gas díjnak</a> hívják.</p>''',
        elo=('A főoldal Bitcoin-hálózat doboza mutatja a mostani díjakat, a hashrate-et és a felezésig hátralévő időt.', '/#hangulat', 'Bitcoin-hálózat'),
        tovabb=[('Tanulj: kezdőknek', '/tanulj/#kezdo')],
        szotar=[('Gas díj', 'gas-dij'), ('Felezés (halving)', 'halving'), ('Blokklánc', 'blokklanc'), ('Bányászat', 'banyaszat'), ('Hashrate', 'hashrate')],
        kviz=[
            ('Miért nehéz meghamisítani egy régi bitcoin-utalást?', ['Mert az összes későbbi blokkot is újra kellene számolni', 'Mert a bányászok jelszóval zárják le a régi blokkokat', 'Mert a régi blokkokat egy jól védett központi szerver őrzi'], 0, 'A blokkok láncba fűzése és a sok független másolat teszi szinte lehetetlenné a hamisítást.'),
            ('Mit lát bárki a bitcoin-blokkláncon?', ['A címeket és az összegeket', 'A tulajdonosok nevét és címét', 'Csak a saját utalásait'], 0, 'A blokklánc nyilvános, de álneves: címeket látsz, neveket nem.'),
            ('Mi a bitcoin-bányászat?', ['Számítási verseny a következő blokk jogáért', 'Elveszett bitcoinok felkutatása a hálózaton', 'Bitcoin vásárlása közvetlenül a hálózattól'], 0, 'A bányászok számítási teljesítménnyel versenyeznek a következő blokk jogáért.'),
        ]),
    dict(
        slug='tarcak-es-seed-phrase', szint=1, cim='Tárcák és a helyreállító kód (seed phrase)', perc=3,
        tanulsz=['mit tárol valójában egy kriptotárca', 'mi a különbség a tőzsdei és a saját tárca között', 'hogyan őrizd a helyreállító kódot'],
        torzs='''
<p>A kriptotárca nem a coinokat tárolja, hiszen azok a blokkláncon „vannak”. A tárca a <b>privát kulcsot</b> őrzi, amellyel igazolod, hogy egy cím a tiéd, és aláírod az utalásokat. Aki a kulcsot ismeri, az rendelkezik a pénz felett.</p>
<h2>Tőzsdei vagy saját tárca?</h2>
<ul>
<li><b>Tőzsdei (letétkezelt) tárca:</b> a szolgáltató kezeli a kulcsot. Kényelmes, és elfelejtett jelszónál van segítség, de ha a szolgáltató csődbe megy, zárolja a számládat vagy feltörik, a pénzed is veszélyben van. Innen a mondás: <i>„not your keys, not your coins”</i>.</li>
<li><b>Saját (önálló) tárca:</b> a kulcs csak nálad van. Lehet telefonos vagy számítógépes alkalmazás (<i>hot wallet</i>, mindig online), vagy <b>hardvertárca</b> (<i>cold wallet</i>), egy kis eszköz, amelyből a kulcs sosem kerül ki az internetre. Itt viszont te felelsz mindenért: nincs „elfelejtett jelszó” gomb.</li>
</ul>
<h2>A helyreállító kód (seed phrase)</h2>
<p>Saját tárca létrehozásakor kapsz egy 12–24 szóból álló listát. Ebből bármikor, bármelyik kompatibilis tárcában visszaállítható az összes kulcsod. Vagyis <b>aki ismeri ezt a 12–24 szót, az elviheti a pénzedet</b>.</p>
<ul>
<li>Papírra vagy fémlapra írd le, és tartsd biztonságos helyen, akár két példányban, két helyen.</li>
<li>Soha ne fotózd le, ne tedd felhőbe, e-mailbe vagy jegyzetalkalmazásba.</li>
<li>Soha ne írd be weboldalra, és ne mondd meg senkinek. <b>Ügyfélszolgálat, admin vagy „technikus” soha nem kéri el.</b> Aki elkéri, csaló.</li>
<li>Kis összeggel próbáld ki a visszaállítást, mielőtt nagyobb összeget tartasz a tárcában.</li>
</ul>
<h2>Utalás előtt</h2>
<p>Mindig ellenőrizd a címet (legalább az elejét és a végét), és azt is, hogy jó hálózatot választottál-e. Ami rossz címre vagy rossz hálózatra ment, azt jellemzően nem lehet visszahozni. Nagyobb összegnél előbb küldj egy kis próbautalást.</p>''',
        elo=('A főoldal Ajánlott eszközök blokkjában találod a hardvertárcákat és a MiCA-listát.', '/#eszkozok', 'Ajánlott eszközök'),
        tovabb=[('Útmutató: Ledger vagy Trezor?', '/utmutato/ledger-vagy-trezor/')],
        szotar=[('Seed phrase (helyreállító kód)', 'seed-phrase'), ('HODL', 'hodl'), ('Privát kulcs', 'privat-kulcs'), ('Kriptotárca', 'kriptotarca'), ('Hardvertárca', 'hardvertarca')],
        kviz=[
            ('Mi a seed phrase?', ['A tárca helyreállító kódja, 12–24 szóból', 'A tőzsdei fiók jelszava, 12–24 karakterből', 'A nyilvános cím, amelyre kriptót kérhetsz'], 0, 'A seed phrase-ből minden kulcs visszaállítható, ezért aki ismeri, hozzáfér a pénzedhez.'),
            ('Egy „ügyfélszolgálatos” Telegramon elkéri a seed phrase-edet, hogy „feloldja a tárcát”. Mit teszel?', ['Nem adom meg, és megszakítom a beszélgetést', 'Megadom, ha előbb igazolja, hogy ott dolgozik', 'Csak az első hat szót adom meg ellenőrzésre'], 0, 'Valódi ügyfélszolgálat soha nem kéri el a helyreállító kódot. Aki elkéri, csaló.'),
            ('Mi a fő különbség a tőzsdei és a saját tárca között?', ['Az, hogy ki kezeli a privát kulcsot', 'Az, hogy melyik coin tartható benne', 'Az, hogy mennyi adót kell fizetni'], 0, 'Tőzsdei tárcánál a szolgáltató, saját tárcánál csak te ismered a kulcsot.'),
        ]),
    dict(
        slug='elso-vasarlas', szint=1, cim='Tőzsdék, MiCA-engedély és az első vásárlás lépései', perc=3,
        tanulsz=['milyen szolgáltatóknál lehet kriptót venni', 'miért számít a MiCA-engedély', 'mik az első vásárlás lépései'],
        torzs='''
<p>Kriptót jellemzően egy <b>kriptoszolgáltatónál</b> veszel: ez lehet kriptotőzsde, bróker vagy egy pénzügyi alkalmazás kriptós funkciója. Léteznek <b>decentralizált tőzsdék</b> (DEX) is, ezeket viszont saját tárcával használod, és kezdőként több a hibalehetőség.</p>
<h2>Miért fontos a MiCA-engedély?</h2>
<p>A MiCA az Európai Unió kriptoeszköz-rendelete. 2026. július 1. óta, az átmeneti időszak végével, az EU-ban csak engedéllyel rendelkező szolgáltató nyújthat kriptoszolgáltatást. Az engedély előírja például az ügyfélpénzek elkülönítését, a tájékoztatást és a panaszkezelést. Az engedélyes szolgáltatók listáját az európai felügyelet (ESMA) nyilvános nyilvántartásában, a magyarokat az MNB oldalán ellenőrizheted. Hogy most mely szolgáltatók érhetők el Magyarországon, azt a <a href="/szabalyozas/">Szabályozás</a> oldalon követjük.</p>
<h2>Az első vásárlás lépései</h2>
<ol>
<li><b>Válassz engedélyes szolgáltatót</b>, és a nevét a hivatalos oldalán keresztül nyisd meg, ne hirdetésből.</li>
<li><b>Regisztrálj és azonosítsd magad (KYC):</b> személyi igazolvány, néha lakcímigazolás. Ez kötelező a pénzmosás elleni szabályok miatt.</li>
<li><b>Kapcsold be a kétlépcsős azonosítást (2FA)</b>, lehetőleg hitelesítő alkalmazással, ne SMS-sel.</li>
<li><b>Fizess be</b> forintot vagy eurót banki utalással vagy kártyával.</li>
<li><b>Kezdj kis összeggel</b>, és nézd meg a díjakat: kereskedési díj, a vételi és eladási ár közti különbség (spread) és a kiutalási díj.</li>
<li><b>Jegyezd fel a vételt</b> (dátum, összeg, forintérték). Az adóbevalláshoz kell majd.</li>
<li>Döntsd el, a szolgáltatónál hagyod, vagy <a href="/akademia/tarcak-es-seed-phrase/">saját tárcába</a> utalod.</li>
</ol>
<h2>Ettől tarts távol magad</h2>
<p>„Garantált hozam”, hírességekkel reklámozott platformok, ismeretlen alkalmazások, és bárki, aki privát üzenetben ajánl befektetést. Ez a lecke szándékosan nem ajánl konkrét szolgáltatót: azt neked kell eldöntened, az engedély, a díjak és a saját igényeid alapján.</p>''',
        elo=('A főoldal Ajánlott eszközök blokkja a MiCA-listára mutat.', '/#eszkozok', 'Ajánlott eszközök'),
        tovabb=[('Kripto szabályozás Magyarországon', '/szabalyozas/')],
        szotar=[('Stablecoin', 'stablecoin'), ('FOMO', 'fomo'), ('Kriptotőzsde', 'kriptotozsde'), ('KYC', 'kyc'), ('MiCA', 'mica'), ('Spread', 'spread')],
        kviz=[
            ('Mit érdemes elsőként ellenőrizni egy kriptoszolgáltatónál?', ['Van-e MiCA-engedélye', 'Mekkora a napi forgalma', 'Hányféle coint árul'], 0, 'Az EU-ban csak MiCA-engedélyes szolgáltató működhet jogszerűen.'),
            ('Mit kapcsolj be regisztráció után elsőként?', ['A kétlépcsős azonosítást (2FA)', 'Az automatikus havi vásárlást', 'A tőkeáttételes kereskedést'], 0, 'A 2FA megnehezíti, hogy egy ellopott jelszóval belépjenek a fiókodba.'),
            ('Miért érdemes feljegyezni minden vételt?', ['Az adóbevalláshoz kell a beszerzési költség', 'A kiutaláshoz mindig bekéri a szolgáltató', 'A MiCA ezt minden vevőnek kötelezővé teszi'], 0, 'Az adó a nyereség után jár, ehhez igazolni kell, mennyiért vettél.'),
        ]),
    dict(
        slug='biztonsag-es-csalasok', szint=1, cim='Biztonság, csalások felismerése, tévhitek', perc=3,
        tanulsz=['a leggyakoribb kriptós csalásokat', 'a figyelmeztető jeleket', 'mit tegyél, ha baj történt'],
        torzs='''
<p>A kriptós veszteségek nagy része nem az árfolyam miatt, hanem csalás miatt keletkezik. A csalók a sürgetésre, a mohóságra és a segítőkészségre építenek.</p>
<h2>A leggyakoribb csalások</h2>
<ul>
<li><b>Hamis admin vagy ügyfélszolgálat:</b> egy csoportban feltett kérdés után privát üzenetben „segítenek”, és elkérik a seed phrase-t, vagy egy hamis oldalra küldenek.</li>
<li><b>Befektetési csalás:</b> „garantált napi 1–3% hozam”, „AI-kereskedőrobot”, ál-tőzsde, ahol a számlád szépen nő, de kivenni nem tudsz belőle.</li>
<li><b>Hamis hirdetés hírességgel:</b> mesterséges intelligenciával készített videó vagy kitalált cikk egy ismert emberrel.</li>
<li><b>Ismerkedős csalás:</b> hetekig tartó kedves beszélgetés, majd „mutatok egy jó befektetést”.</li>
<li><b>Hamis weboldal vagy alkalmazás:</b> egy betűben eltérő cím, hamis tárcaalkalmazás.</li>
<li><b>„Küldj 1-et, visszakapsz 2-t” akciók</b>, és a <b>„pénzvisszaszerző” cégek</b>, amelyek az áldozatoktól kérnek előre pénzt.</li>
</ul>
<h2>Figyelmeztető jelek</h2>
<p>Sürgetés („csak ma”), garantált hozam, titoktartás kérése, a seed phrase vagy távoli hozzáférés kérése (például AnyDesk telepítése), és ha valaki elsőként ír rád privátban. <b>A CRGG Radar Telegram-csoportjában az adminok soha nem írnak elsőként privátban, nem kérnek pénzt, és nem adnak „jelzéseket”.</b></p>
<h2>Ha baj történt</h2>
<p>Ne utalj több pénzt, akkor sem, ha „díjat” kérnek a kiutaláshoz. Szólj a bankodnak és a szolgáltatónak, tegyél feljelentést a rendőrségen, és mentsd el a beszélgetéseket, címeket, tranzakció-azonosítókat.</p>
<h2>Három gyakori tévhit</h2>
<ul>
<li><i>„A kriptót csak bűnözők használják.”</i> A blokklánc nyilvános és visszakövethető, a szabályozott szolgáltatók azonosítják az ügyfeleiket.</li>
<li><i>„Magyarországon tilos a kripto.”</i> Nem az: venni, tartani és eladni legális, a részleteket a <a href="/szabalyozas/">Szabályozás</a> oldalon követjük.</li>
<li><i>„Ez biztosan megtérül.”</i> Senki nem tudja, merre megy az ár. Aki biztosat ígér, az gyanús.</li>
</ul>''',
        elo=None,
        tovabb=[('Tanulj: tévhitek és tények', '/tanulj/#teny')],
        szotar=[('FOMO', 'fomo'), ('Seed phrase (helyreállító kód)', 'seed-phrase'), ('Adathalászat', 'adathalaszat'), ('Rug pull', 'rug-pull'), ('Airdrop', 'airdrop')],
        kviz=[
            ('Melyik a csalás egyik jele?', ['Garantált napi 2% hozam', 'Kötelező személyazonosítás', 'Változó hálózati díjak'], 0, 'Garantált hozam a kriptóban nem létezik, ez szinte mindig csalás.'),
            ('Valaki azt kéri, telepíts egy távoli elérést adó programot, hogy „segítsen” a kiutalásban. Mit teszel?', ['Elutasítom, és megszakítom a kapcsolatot', 'Telepítem, de végig figyelem, mit csinál', 'Telepítem, ha ismert program, például AnyDesk'], 0, 'Távoli eléréssel a csaló a te gépeden, a te nevedben utalhat.'),
            ('Már átvertek. Mi a helyes lépés?', ['Nem utalok többet, szólok a banknak, és feljelentést teszek', 'Kifizetem a kért kiutalási díjat, hátha visszajön a pénzem', 'Felkérek egy pénzvisszaszerző céget, és fizetek előleget'], 0, 'A további utalás csak növeli a kárt. A „pénzvisszaszerzők” között is sok a csaló.'),
        ]),
    dict(
        slug='szabalyozas-es-adozas', szint=1, cim='Szabályozás és adózás Magyarországon', perc=3,
        tanulsz=['legális-e ma a kripto Magyarországon', 'mikor és mennyi adót kell fizetni', 'mit érdemes nyilvántartani'],
        torzs='''
<p>Röviden: <b>Magyarországon ma legális kriptót venni, tartani és eladni.</b> A 2025-ben bevezetett külön magyar „validálási” kötelezettséget az Országgyűlés eltörölte, a változás 2026. augusztus 7-én lépett hatályba. Uniós szinten a MiCA rendelet szabályozza a szolgáltatókat. Az aktuális helyzetet, a dátumokat és a forrásokat a <a href="/szabalyozas/">Szabályozás</a> oldalon frissen tartjuk.</p>
<h2>Adó dióhéjban</h2>
<ul>
<li>Magánszemélyként a kriptóból származó nyereség után <b>15% személyi jövedelemadót</b> fizetsz, szociális hozzájárulási adót nem.</li>
<li>Adó akkor keletkezik, amikor a kriptót <b>hagyományos pénzre váltod</b>, vagy <b>árut, szolgáltatást veszel</b> vele.</li>
<li>Kripto–kripto csere (például BTC → ETH) önmagában <b>nem adóköteles</b>, ahogy a tartás és az értéknövekedés sem, amíg nem váltod pénzre.</li>
<li>Az adóalap egy naptári év összesített eredménye. A veszteséget is érdemes bevallani: a 2025-ös adóévtől bármely korábbi, bevallott és még fel nem használt veszteség csökkentheti a kriptoadódat. Egy évben legfeljebb annyival, amennyi az adott és az előző két év kriptoadója.</li>
<li>Nagyon kicsi, alkalmi bevétel (ügyletenként a minimálbér 10%-áig) mentes lehet, de szigorú feltételekkel.</li>
<li>A NAV által készített bevallási tervezet a kriptót <b>nem tartalmazza</b>, magadnak kell kiegészítened.</li>
</ul>
<h2>Nyilvántartás</h2>
<p>Minden vételről, eladásról és díjról jegyezd fel a dátumot, az összeget és a forintértéket. A szolgáltatók letölthető kimutatásai jó alapot adnak. Ezekből a <a href="/ado/">CRGG kripto-adókalkulátor</a> ki is számolja az éves adót és a veszteség beszámítását. 2026-tól az uniós DAC8 szabály miatt a szolgáltatók gyűjtik az ügyféladatokat, és jelentik az adóhatóságnak.</p>
<p class="m">Ez a lecke általános tájékoztatás, nem jogi vagy adótanácsadás. A szabályok változhatnak, egyedi helyzetben kérdezd könyvelődet vagy a NAV-ot.</p>''',
        elo=None,
        tovabb=[('Kripto-adókalkulátor', '/ado/'), ('Kripto szabályozás Magyarországon', '/szabalyozas/'), ('Útmutató: kripto adózás Magyarországon', '/utmutato/kripto-adozas-magyarorszagon/')],
        szotar=[('Stablecoin', 'stablecoin'), ('MiCA', 'mica'), ('KYC', 'kyc')],
        kviz=[
            ('Mennyi a személyi jövedelemadó a kriptós nyereségre?', ['15% szja', '15% szja és szocho', '27% áfa'], 0, 'A kriptóból származó jövedelem után 15% szja jár, szocho nincs.'),
            ('Adóköteles önmagában, ha bitcoint ethereumra cserélsz?', ['Nem, csak a pénzre váltás vagy az elköltés', 'Igen, minden csere után 15%-ot kell fizetni', 'Csak akkor, ha a csere nyereséges volt'], 0, 'A kripto–kripto csere önmagában nem adóköteles, csak a pénzre váltás vagy a vásárlás.'),
            ('Benne van a kriptojövedelem a NAV bevallási tervezetében?', ['Nem, magadnak kell kiegészítened', 'Igen, a tőzsdék jelentései alapján', 'Csak a forintos eladások vannak benne'], 0, 'A tervezet nem tartalmazza, az éves eredményt neked kell bevallanod.'),
        ]),
    # ---------------- 2. szint ----------------
    dict(
        slug='ethereum', szint=2, cim='Ethereum és az okosszerződések', perc=3,
        tanulsz=['miben más az ethereum, mint a bitcoin', 'mi az okosszerződés', 'mire használják az ethert (ETH)'],
        torzs='''
<p>Az ethereum 2015-ben indult. Ha a bitcoin elsősorban digitális pénz, akkor az ethereum inkább egy <b>közös, nyilvános számítógép</b>: a blokkláncán programokat lehet futtatni.</p>
<h2>Mi az okosszerződés?</h2>
<p>Olyan program a blokkláncon, amely automatikusan végrehajt valamit, ha teljesülnek a feltételei. Például: „ha valaki ide küld 100 USDC-t, kapjon érte ennyi tokent”. Nincs közvetítő, aki jóváhagyná, és a kód mindenki számára látható. Erre épülnek a <b>tokenek</b> (a legtöbb stablecoin is), a <a href="/akademia/defi/">DeFi</a>-alkalmazások és az NFT-k.</p>
<h2>Mire jó az ether?</h2>
<p>Az ethereum saját pénze az ether (ETH). Ezzel fizeted a hálózat használati díját, a <a href="/szotar/gas-dij/">gas díjat</a>, és ezt kötik le letétként a hálózatot üzemeltető validátorok. 2022 szeptemberében az ethereum bányászatról letétes (proof of stake) működésre váltott („The Merge”), ezzel az energiafelhasználása töredékére csökkent.</p>
<h2>Második réteg (layer 2)</h2>
<p>Mivel az ethereum fő láncán drága lehet a tranzakció, sok forgalom úgynevezett második rétegű hálózatokon zajlik. Ezek a fő láncra támaszkodnak, de olcsóbban és gyorsabban dolgoznak. Ha utalsz, mindig nézd meg, melyik hálózatot választod.</p>
<h2>Kockázatok</h2>
<p>Egy okosszerződés csak annyira biztonságos, amennyire a kódja. Programhibák és feltörések miatt már sok pénz veszett el, és ilyenkor nincs bank, amelyik visszafordítaná a tranzakciót.</p>''',
        elo=('Az ethereum mostani árát forintban is megnézheted.', '/ethereum-arfolyam-forint/', 'Ethereum forintban'),
        tovabb=[],
        szotar=[('Gas díj', 'gas-dij'), ('DeFi', 'defi'), ('Altcoin', 'altcoin'), ('Okosszerződés', 'okosszerzodes'), ('Layer 2', 'layer-2'), ('Staking', 'staking')],
        kviz=[
            ('Mi az okosszerződés?', ['Program a blokkláncon, amely magától végrehajtódik', 'Digitálisan aláírt szerződés két cég között a neten', 'A tőzsde és az ügyfél közti online megállapodás'], 0, 'Az okosszerződés kód a blokkláncon, közvetítő nélkül fut.'),
            ('Mire használják az ethert a hálózaton?', ['Hálózati díjra és letétként a validátoroknál', 'Csak értéktárolásra, ahogyan az aranyat is', 'A bányászok gépeinek és áramának kifizetésére'], 0, 'Az ETH a hálózati díjak fizetőeszköze és a letétes működés alapja.'),
            ('Mikor váltott az ethereum letétes (proof of stake) működésre?', ['2022-ben', '2015-ben', '2024-ben'], 0, '2022 szeptemberében, a The Merge nevű frissítéssel.'),
        ]),
    dict(
        slug='altcoinok-stablecoinok-rwa', szint=2, cim='Altcoinok, stablecoinok, RWA és tokenizáció', perc=3,
        tanulsz=['mit érdemes megnézni egy altcoinnál', 'hogyan működik egy stablecoin, és mi a kockázata', 'mi a valós eszközök tokenizálása (RWA)'],
        torzs='''
<h2>Altcoinok</h2>
<p><a href="/szotar/altcoin/">Altcoin</a> minden kriptó, ami nem bitcoin. Több ezer van belőlük, és a nagy részük néhány év alatt elveszíti az értéke szinte egészét. Mielőtt egy altcoinról bármit gondolnál, nézd meg: mire jó valójában, ki fejleszti, mennyi token van forgalomban, és mennyi jön még (a nagy <i>token-feloldások</i> eladói nyomást hozhatnak), és mekkora a forgalma. Kisebb altcoinoknál egy-egy nagyobb eladás is nagyot mozdíthat az áron.</p>
<h2>Stablecoinok</h2>
<p>A <a href="/szotar/stablecoin/">stablecoin</a> ára egy hagyományos pénzhez, legtöbbször az amerikai dollárhoz van kötve: 1 token ≈ 1 dollár. A legismertebbeket (USDT, USDC) a kibocsátó készpénzzel és rövid lejáratú állampapírokkal fedezi. Erre használják őket: kriptók közti „parkolópálya”, utalás és a DeFi alapja.</p>
<p><b>Kockázat:</b> a stablecoin csak annyira stabil, amennyire a fedezete és a kibocsátója megbízható. 2022-ben a fedezet nélküli, algoritmikus TerraUSD elvesztette a dollárkötését, és napok alatt összeomlott. Az EU-ban a MiCA külön szabályokat ír elő a stablecoin-kibocsátóknak.</p>
<h2>RWA és tokenizáció</h2>
<p>Az RWA (<i>real-world assets</i>) a valós eszközök, például állampapír, arany vagy ingatlan blokkláncra vitelét jelenti: egy token egy kis részt testesít meg az eszközből. Előny: kis összegben, a hét minden napján kereskedhető. Kérdés mindig: ki őrzi a valódi eszközt, és mi történik, ha a kibocsátó bajba kerül.</p>''',
        elo=('A főoldal Figyelt tokenek és TOP 20 táblája mutatja, hogyan mozognak most az altcoinok a bitcoinhoz képest.', '/#piac', 'Piaci összkép'),
        tovabb=[('Tanulj: RWA és tokenizáció', '/tanulj/#rwa')],
        szotar=[('Altcoin', 'altcoin'), ('Stablecoin', 'stablecoin'), ('Bitcoin-dominancia', 'dominancia'), ('Token', 'token'), ('RWA', 'rwa'), ('Piaci kapitalizáció', 'piaci-kapitalizacio')],
        kviz=[
            ('Mi a stablecoin?', ['Egy hagyományos pénz árfolyamához kötött token', 'Olyan coin, amelynek az ára sosem csökkenhet', 'Egy jegybank által kiadott digitális készpénz'], 0, 'A stablecoin célja az állandó, jellemzően 1 dolláros árfolyam.'),
            ('Mi történt 2022-ben a TerraUSD stablecoinnal?', ['Elvesztette a dollárkötését, és összeomlott', 'Feltörték, de a kibocsátó mindenkit kártalanított', 'Az EU betiltotta, ezért kivonták a forgalomból'], 0, 'A fedezet nélküli, algoritmikus stablecoin napok alatt elvesztette az értéke szinte egészét.'),
            ('Mit jelent az RWA?', ['Valós eszközök, például arany tokenizálását', 'Új coinok kiosztását a korai felhasználóknak', 'Kriptó lekötését rendszeres jutalomért'], 0, 'Real-world assets: hagyományos eszközök blokkláncon.'),
        ]),
    dict(
        slug='defi', szint=2, cim='DeFi: mit tud, és mik a kockázatai', perc=2,
        tanulsz=['mi a decentralizált pénzügy', 'hogyan működik a DEX és a kriptós kölcsön', 'milyen kockázatai vannak'],
        torzs='''
<p>A <a href="/szotar/defi/">DeFi</a> (decentralizált pénzügyek) olyan pénzügyi szolgáltatásokat jelent, amelyeket nem bank vagy cég, hanem <a href="/akademia/ethereum/">okosszerződések</a> működtetnek. Saját tárcával csatlakozol, regisztráció nélkül.</p>
<h2>Mire jó?</h2>
<ul>
<li><b>Decentralizált tőzsde (DEX):</b> tokeneket cserélhetsz közvetlenül a tárcádból. A cseréhez a pénzt likviditási „medencékbe” (pool) betevő felhasználók adják, akik ezért díjat kapnak.</li>
<li><b>Kölcsön és betét:</b> kriptót helyezhetsz el kamatért, vagy kölcsönt vehetsz fel kriptófedezet mellett. A fedezetnek mindig többet kell érnie, mint a kölcsön; ha az ára túl mélyre esik, a rendszer automatikusan eladja (<a href="/szotar/likvidacio/">likvidáció</a>).</li>
<li><b>Láncon futó határidős tőzsdék:</b> például a Hyperliquid, amelynek nyilvános adataiból a CRGG <a href="/akademia/balnafigyeles/">Bálnaradar</a> is dolgozik.</li>
</ul>
<h2>Kockázatok</h2>
<ul>
<li><b>Programhiba és feltörés:</b> ha az okosszerződésben hiba van, a benne lévő pénz elveszhet.</li>
<li><b>Hamis tokenek és „rug pull”:</b> a fejlesztők kivonják a pénzt, és eltűnnek.</li>
<li><b>Jóváhagyások:</b> amikor egy alkalmazásnak engedélyt adsz a tokened mozgatására, az engedély megmarad. A régi, nem használt engedélyeket érdemes visszavonni.</li>
<li><b>Ha a hozam túl szép, hogy igaz legyen</b>, akkor általában valaki más kockázatát viseled, vagy csalás.</li>
</ul>
<p>Nincs betétbiztosítás és nincs ügyfélszolgálat, amelyik visszafordítana egy rossz tranzakciót.</p>''',
        elo=None,
        tovabb=[],
        szotar=[('DeFi', 'defi'), ('Gas díj', 'gas-dij'), ('Likvidáció', 'likvidacio'), ('Rug pull', 'rug-pull'), ('Okosszerződés', 'okosszerzodes')],
        kviz=[
            ('Ki működteti a DeFi-szolgáltatásokat?', ['Okosszerződések a blokkláncon', 'Engedélyes bankok a háttérben', 'A tőzsdék ügyfélszolgálatai'], 0, 'A DeFi lényege, hogy kód működteti, nem egy intézmény.'),
            ('Miért kell a kriptós kölcsönhöz a kölcsönnél nagyobb értékű fedezet?', ['Mert a fedezet ára eshet, és így védik a hitelezőt', 'Mert a különbözetet a rendszer díjként levonja', 'Mert a MiCA ezt írja elő minden kriptokölcsönnél'], 0, 'A túlfedezettség véd a fedezet árának esése ellen.'),
            ('Melyik valódi DeFi-kockázat?', ['Hiba az okosszerződés kódjában', 'Ügyintézői hiba a bankfiókban', 'A banki nyitvatartás miatti késés'], 0, 'Programhiba vagy feltörés miatt a pénz elveszhet, és nincs betétbiztosítás.'),
        ]),
    dict(
        slug='piaci-ciklusok', szint=2, cim='Piaci ciklusok, felezés, bitcoin-dominancia', perc=2,
        tanulsz=['mi a bika- és a medvepiac', 'hogyan kapcsolódik a felezés a ciklusokhoz', 'mit mutat a bitcoin-dominancia'],
        torzs='''
<h2>Bika és medve</h2>
<p><a href="/szotar/bika-medve/">Bikapiacnak</a> a tartósan emelkedő, medvepiacnak a tartósan eső időszakot hívják. A kriptopiac eddig erős ciklusokban mozgott: nagy emelkedéseket gyakran 70–80%-os esések követtek.</p>
<h2>A felezés és a „négyéves ciklus”</h2>
<p>Nagyjából négyévente (210 000 blokkonként) felére csökken a bányászok blokkonkénti jutalma. Ez a <a href="/szotar/halving/">felezés</a>: 2012-ben, 2016-ban, 2020-ban és 2024 áprilisában volt, azóta 3,125 BTC a jutalom, a következő 2028 körül várható. A korábbi felezések után 12–18 hónappal jellemzően új csúcs jött, de ez <b>nem törvényszerű</b>. Ma már az ETF-ek, a kamatok és a nagy intézmények is erősen hatnak az árra, ezért a régi minta nem biztos, hogy ismétlődik.</p>
<h2>Bitcoin-dominancia</h2>
<p>A <a href="/szotar/dominancia/">dominancia</a> megmutatja, hogy a teljes kriptopiac értékének hány százaléka bitcoin. Ha nő, a pénz inkább a bitcoinba áramlik (bizonytalan időszakban gyakori). Ha tartósan csökken, az altcoinok erősebbek, ezt hívják néha „altcoin-szezonnak”. A dominancia egyetlen szám, ezért mindig a piaci összképpel együtt érdemes nézni.</p>
<h2>Mire jó mindez?</h2>
<p>A ciklusok ismerete segít, hogy egy nagy esésnél ne ess pánikba, és egy nagy emelkedésnél ne higgy abban, hogy „ez most már örökké így marad”. Előrejelzésre nem alkalmas.</p>''',
        elo=('A főoldal piaci összképe mutatja a bitcoin-dominanciát, a Bitcoin-hálózat doboz pedig a következő felezésig hátralévő időt.', '/#piac', 'Piaci összkép'),
        tovabb=[('Tanulj: a bitcoin ártörténete', '/tanulj/#kezdo')],
        szotar=[('Felezés (halving)', 'halving'), ('Bitcoin-dominancia', 'dominancia'), ('Bika- és medvepiac', 'bika-medve'), ('HODL', 'hodl'), ('ATH', 'ath'), ('Piaci kapitalizáció', 'piaci-kapitalizacio')],
        kviz=[
            ('Mi csökken a felére a felezéskor?', ['A bányászok blokkonkénti jutalma', 'A forgalomban lévő bitcoinok száma', 'Az utalások tranzakciós díja'], 0, 'A felezés az új bitcoin keletkezésének ütemét csökkenti.'),
            ('Mikor volt a legutóbbi felezés?', ['2024-ben', '2022-ben', '2025-ben'], 0, '2024 áprilisában, azóta 3,125 BTC a blokkjutalom.'),
            ('Mit jelent, ha nő a bitcoin-dominancia?', ['A bitcoin aránya nő a teljes piacon belül', 'A bitcoin ára biztosan emelkedni fog', 'Több bitcoin kerül forgalomba, mint eddig'], 0, 'A dominancia arány, nem árirány: esés közben is nőhet.'),
        ]),
    dict(
        slug='etf-intezmenyi-penz', szint=2, cim='ETF-ek és az intézményi pénz', perc=2,
        tanulsz=['mi a bitcoin ETF', 'mit jelent a napi be- és kiáramlás', 'hogyan olvasd a főoldal ETF-grafikonját'],
        torzs='''
<p>Az ETF (tőzsdén kereskedett alap) olyan befektetési alap, amelynek jegyeit a részvényekhez hasonlóan lehet venni a tőzsdén. Az Egyesült Államokban 2024 januárjában indultak a <b>spot bitcoin ETF-ek</b>, amelyek valódi bitcoint tartanak a befektetők pénzéért. Így nyugdíjalapok, vagyonkezelők és magánbefektetők is egyszerűen, brókerszámláról kerülhetnek bitcoin-kitettségbe. 2024 júliusától ethereum ETF-ek is vannak.</p>
<h2>Be- és kiáramlás</h2>
<ul>
<li><b>Nettó beáramlás:</b> egy nap alatt több pénz érkezett az alapokba, mint amennyi távozott. Ezt az alapok jellemzően bitcoin vásárlásával fedezik, vagyis ez <b>keresletet</b> jelent.</li>
<li><b>Nettó kiáramlás:</b> a befektetők több jegyet váltottak vissza, az alapok bitcoint adhatnak el, ez <b>eladói nyomást</b> jelent.</li>
</ul>
<h2>Hogyan olvasd?</h2>
<ul>
<li><b>Egy nap nem trend.</b> Nézd meg, hány napja tart egy irány, és mekkorák az összegek az előző hetekhez képest.</li>
<li>Az adatok <b>munkanapokra</b> vonatkoznak, millió dollárban, és némi késéssel jelennek meg.</li>
<li>A beáramlás nem garantál emelkedést: az árra a tőzsdei kereskedés, a derivatívák és a makrohírek is hatnak.</li>
<li>Az intézményi pénz jelenléte a piacot jobban összeköti a hagyományos tőzsdékkel és a kamatdöntésekkel (lásd: <a href="/akademia/makronaptar/">Makronaptár</a>).</li>
</ul>''',
        elo=('A főoldal „Intézményi pénz: bitcoin ETF-ek” blokkja az elmúlt 30 kereskedési nap nettó áramlását mutatja.', '/#etf', 'Bitcoin ETF-ek'),
        tovabb=[],
        szotar=[('Bálna', 'balna'), ('Bika- és medvepiac', 'bika-medve'), ('ETF', 'etf')],
        kviz=[
            ('Mit jelent a nettó beáramlás egy bitcoin ETF-nél?', ['Több pénz érkezett, mint amennyi távozott', 'Több bitcoint adtak el, mint amennyit vettek', 'Nőtt az alapok díja az előző naphoz képest'], 0, 'A beáramlás jellemzően bitcoin-vásárlással jár, vagyis keresletet jelent.'),
            ('Mikor indultak a spot bitcoin ETF-ek az Egyesült Államokban?', ['2024 januárjában', '2021 novemberében', '2025 júliusában'], 0, '2024 januárjában engedélyezték őket.'),
            ('Egy nagy beáramlási nap után biztosan emelkedik az ár?', ['Nem, az árra sok más is hat', 'Igen, mert az alapok bitcoint vesznek', 'Igen, de csak a következő munkanapon'], 0, 'Egy nap nem trend, és az árat sok más tényező is mozgatja.'),
        ]),
    dict(
        slug='grafikonolvasas', szint=2, cim='Grafikonolvasás: támasz, ellenállás, mozgóátlagok', perc=3,
        tanulsz=['mi a támasz és az ellenállás', 'mit mutat a mozgóátlag', 'mi a különbség a lineáris és a logaritmikus skála között'],
        torzs='''
<h2>Támasz és ellenállás</h2>
<p><b>Támasz</b> az az árszint, ahol korábban a vevők megállították az esést. <b>Ellenállás</b> az, ahol az eladók megfogták az emelkedést. Ezek nem kőbe vésett vonalak, inkább sávok, és azért működnek egy ideig, mert sokan figyelik őket. Ha az ár egy támasz alá zár (nem csak egy pillanatra szúr le), az gyakran további esést jelez; egy ellenállás feletti zárás pedig erőt.</p>
<p>Gyakori jelenség, hogy egy áttört szint szerepet vált: a letört támasz később ellenállásként viselkedik, és fordítva.</p>
<h2>Mozgóátlag</h2>
<p>A mozgóátlag az elmúlt N nap átlagára, minden nap újraszámolva. Kisimítja a napi zajt. A rövid (7 vagy 20 napos) átlag a friss irányt, a hosszú (50, 200 napos) a nagy trendet mutatja. Ha az ár az átlag felett van, és az átlag emelkedik, az emelkedő trendre utal, fordítva csökkenőre.</p>
<h2>Gyertyák és időtáv</h2>
<p>A gyertyás grafikonon minden gyertya egy időszak nyitó-, záró-, legmagasabb és legalacsonyabb árát mutatja. Ugyanaz a mozgás egészen máshogy néz ki órás és napos nézetben, ezért mindig nézd meg, milyen időtávot látsz.</p>
<h2>Lineáris és logaritmikus skála</h2>
<p>Lineáris skálán a 10 000 dolláros emelkedés mindig ugyanakkora távolság. Logaritmikus skálán az <b>azonos százalékos</b> változás ugyanakkora: 100-ról 1000-re ugyanolyan magas, mint 10 000-ről 100 000-re. Hosszú ártörténetet ezért log skálán érdemes nézni.</p>
<p>Egyetlen jel sosem elég. A grafikon a múltat mutatja, és csak valószínűségekről mesél, nem bizonyosságról.</p>''',
        elo=('A főoldal BTC-grafikonján az arany vonalak a forgatókönyvek szintjei: ezek a fenti támaszok és ellenállások.', '/#btc', 'BTC forgatókönyvek'),
        tovabb=[('Tanulj: ártörténet logaritmikus skálán', '/tanulj/#kezdo')],
        szotar=[('Bika- és medvepiac', 'bika-medve'), ('Támasz és ellenállás', 'tamasz-ellenallas'), ('Mozgóátlag', 'mozgoatlag')],
        kviz=[
            ('Mi a támasz?', ['Árszint, ahol eddig a vevők megfogták az esést', 'Árszint, ahol eddig az eladók megfogták az emelkedést', 'Az elmúlt 30 nap legmagasabb záróára'], 0, 'A támasz az a sáv, ahol eddig megjelent a vételi érdeklődés.'),
            ('Mit mutat a 7 napos mozgóátlag?', ['Az elmúlt 7 nap átlagárát', 'A következő 7 nap várható árát', 'A 7 nappal ezelőtti záróárat'], 0, 'A mozgóátlag a múltbeli árak átlaga, nem előrejelzés.'),
            ('Mit jelent a logaritmikus skála?', ['Az azonos százalékos változás ugyanakkora távolság', 'Az azonos dolláros változás ugyanakkora távolság', 'Az áron kívül a napi forgalom is látszik rajta'], 0, 'Log skálán a tízszeres növekedés mindig ugyanakkora lépés.'),
        ]),
    dict(
        slug='kockazatkezeles-dca', szint=2, cim='Kockázatkezelés és rendszeres vásárlás (DCA)', perc=3,
        tanulsz=['mekkora összeget érdemes kockáztatni', 'hogyan működik a rendszeres vásárlás (DCA)', 'mi ellen véd, és mi ellen nem'],
        torzs='''
<p>Ez a lecke oktatási célú: bemutatja a módszereket, de nem mondja meg, mit vegyél. A saját döntésed a saját helyzetedtől függ.</p>
<h2>Az alapszabályok</h2>
<ul>
<li><b>Előbb vésztartalék, aztán kripto.</b> Ha váratlan kiadás miatt esés közben kell eladnod, a veszteség végleges lesz.</li>
<li><b>Csak annyit, amennyinek az elvesztését elbírod.</b> A kriptó története során többször esett 70–80%-ot.</li>
<li><b>Ne egy lapra.</b> Egyetlen kisebb altcoin a teljes összeget elviheti.</li>
<li><b>Írd le előre a tervedet:</b> mennyit, milyen időtávra, és mit teszel nagy esésnél vagy emelkedésnél. A legtöbb hibát a <a href="/szotar/fomo/">FOMO</a> és a pánik okozza.</li>
<li><b>Tőkeáttétel kezdőknek nem való</b> (lásd <a href="/akademia/long-short-tokeattetel/">a 3. szint első leckéjét</a>).</li>
</ul>
<h2>Rendszeres vásárlás (DCA)</h2>
<p>A DCA (<i>dollar-cost averaging</i>) azt jelenti, hogy nem egyszerre veszel, hanem <b>rendszeresen, fix összegért</b>, például havonta 10 000 forintért, az aktuális ártól függetlenül. Drága hónapban kevesebbet, olcsóban többet kapsz.</p>
<div class="p"><b>Példa:</b> három hónapon át havi 10 000 Ft, a bitcoin ára 20, 16, majd 25 millió Ft.<br>
Vásárolt mennyiség: 0,000500 + 0,000625 + 0,000400 = <b>0,001525 BTC</b> 30 000 Ft-ért.<br>
Átlagos vételár: kb. <b>19,67 millió Ft/BTC</b>, ami alacsonyabb a három ár egyszerű átlagánál (20,33 millió).</div>
<h2>Mit nem tud a DCA?</h2>
<p>Nem véd a veszteség ellen: ha az ár tartósan esik, a DCA-val is veszítesz. Nem garantál jobb eredményt, mint az egyszeri vétel. Amit ad: fegyelmet, és megszabadít attól, hogy a „tökéletes pillanatot” kelljen kitalálnod. Figyelj a díjakra is: nagyon kis, sűrű vásárlásoknál a díj aránya magas lehet.</p>''',
        elo=('A DCA figyelő valódi árakkal mutatja meg, mi lett volna egy rendszeres vásárlás eredménye.', '/dca/', 'DCA figyelő'),
        tovabb=[('Mennyit tudsz? Kvíz', '/kviz/')],
        szotar=[('FOMO', 'fomo'), ('HODL', 'hodl'), ('Tőkeáttétel', 'tokeattetel'), ('DCA', 'dca'), ('Volatilitás', 'volatilitas')],
        kviz=[
            ('Mi a DCA?', ['Rendszeres vásárlás fix összegért', 'Vásárlás csak nagy esések után', 'Egyszeri vásárlás a teljes összegért'], 0, 'Fix összeg, rendszeres időközönként.'),
            ('Véd a DCA a veszteség ellen?', ['Nem, tartós esésnél ezzel is veszíthetsz', 'Igen, az átlagár mindig a piaci ár alatt marad', 'Igen, ha legalább egy évig folytatod'], 0, 'A DCA a belépési árat simítja, a kockázatot nem szünteti meg.'),
            ('Mi legyen meg, mielőtt kriptót veszel?', ['Vésztartalék', 'Tőkeáttételes számla', 'Tíz különböző altcoin listája'], 0, 'Vésztartalék nélkül esés közben kényszerülhetsz eladni.'),
        ]),
    # ---------------- 3. szint ----------------
    dict(
        slug='long-short-tokeattetel', szint=3, szkript='/akademia/tokeattetel.js', cim='Long, short, tőkeáttétel, likvidáció', perc=4,
        tanulsz=['mi a long és a short pozíció', 'hogyan sokszorozza a tőkeáttétel a nyereséget és a veszteséget', 'hogyan olvasd a főoldal Likvidációk blokkját'],
        torzs='''
<p>A határidős (derivatív) piacon nemcsak emelkedésre, hanem esésre is lehet pozíciót nyitni. Itt zajlik a kriptós kereskedés jelentős része, és innen jönnek a hirtelen, nagy mozgások is.</p>
<h2>Long és short</h2>
<p><b>Long:</b> arra számítasz, hogy az ár emelkedik. <b>Short:</b> arra, hogy esik. A shortnál a „kölcsönkért” eszközt eladod, és később olcsóbban szeretnéd visszavenni.</p>
<h2>Tőkeáttétel</h2>
<p>A <a href="/szotar/tokeattetel/">tőkeáttétel</a> azt jelenti, hogy a letétednél nagyobb pozíciót nyitsz. 10-szeres áttételnél 100 000 Ft letéttel 1 millió Ft-os pozíciód van, így <b>az ár 1%-os mozgása 10%-ot jelent a letéteden</b>, mindkét irányban.</p>
<h2>Likvidáció</h2>
<p>Ha az ár ellened mozdul, és a veszteséged megközelíti a letétedet, a tőzsde kényszerrel lezárja a pozíciót: ez a <a href="/szotar/likvidacio/">likvidáció</a>. 10-szeres áttételnél ehhez nagyjából 10%-os ellenmozgás is elég, a díjak és a fenntartási letét miatt valamivel kevesebb is. A letét ilyenkor elvész.</p>
<div class="ta" id="ta" hidden>
<h3>Próbáld ki: mekkora mozgás viszi el a pénzed?</h3>
<p class="m">Képzeld el, hogy 100 000 Ft letéttel nyitsz pozíciót. Húzd a csúszkákat!</p>
<div class="ta-ir" role="group" aria-label="A pozíció iránya"><button type="button" data-irany="1" aria-pressed="true">Long<small>emelkedésre</small></button><button type="button" data-irany="-1" aria-pressed="false">Short<small>esésre</small></button></div>
<svg id="ta-rajz" viewBox="0 0 320 200" role="img" aria-label="Az ár útja és a likvidációs szint"></svg>
<div class="ta-cs"><label for="ta-att">Tőkeáttétel</label><output id="ta-att-ki" for="ta-att">10x</output></div>
<input type="range" id="ta-att" min="0" max="11" step="1" value="6">
<div class="ta-cs"><label for="ta-mozg">Ennyit mozdul az ár</label><output id="ta-mozg-ki" for="ta-mozg">−5%</output></div>
<input type="range" id="ta-mozg" min="-50" max="50" step="0.5" value="-5">
<dl class="ta-er"><div><dt>A pozíciód mérete</dt><dd id="ta-poz"></dd></div><div><dt>Ennyi viszi el az egészet</dt><dd id="ta-hatar"></dd></div><div><dt>Ennyi marad a letétedből</dt><dd id="ta-marad"></dd></div></dl>
<p id="ta-uzenet" aria-live="polite"></p>
<p class="m">Egyszerűsített számítás. A valóságban a díjak és a fenntartási letét miatt a likvidáció még hamarabb jön.</p>
</div>
<noscript><p class="p">Ennyi ellenirányú mozgás viszi el a letétet: 2x: kb. 50%, 5x: 20%, 10x: 10%, 20x: 5%, 50x: 2%, 100x: 1%.</p></noscript>
<h2>Likvidációs láncreakció</h2>
<p>A kényszerzárás piaci eladás (long esetén) vagy vétel (short esetén). Ha sok pozíció likvidálódik egyszerre, ez tovább löki az árat, ami újabb likvidációkat vált ki. Ezért eshet vagy emelkedhet a kripto percek alatt meglepően nagyot.</p>
<h2>Így olvasd a CRGG Likvidációk blokkját</h2>
<ul>
<li><b>Sok kiütött long:</b> az esést kényszereladások gyorsították; a túl optimista, áttételes vevők kiszorultak.</li>
<li><b>Sok kiütött short:</b> az emelkedést kényszervételek gyorsították (<i>short squeeze</i>).</li>
<li>Egy nagy likvidációs hullám után a túlzsúfolt oldal „kitisztul”, de hogy ezután merre megy az ár, azt ez sem mondja meg.</li>
</ul>''',
        elo=('A főoldal „Tőkeáttétel és likvidációk” blokkja mutatja, mennyi long és short pozíciót ütöttek ki, és mekkora a nyitott pozíciók értéke.', '/#tokeattetel', 'Likvidációk'),
        tovabb=[('Útmutató: tőkeáttétel és likvidáció részletesen', '/utmutato/tokeattetel-es-likvidacio/')],
        szotar=[('Long és short', 'long-short'), ('Tőkeáttétel', 'tokeattetel'), ('Likvidáció', 'likvidacio'), ('Perpetual', 'perpetual'), ('Short squeeze', 'short-squeeze')],
        kviz=[
            ('10-szeres tőkeáttétellel long pozíciód van, az ár 5%-ot esik. Mi történik a letéteddel?', ['Kb. 50%-ot veszít', 'Kb. 5%-ot veszít', 'Teljesen elvész'], 0, 'A tőkeáttétel megszorozza a mozgást: 5% × 10 = 50% a letéten.'),
            ('Mi a likvidáció?', ['A vesztes, áttételes pozíció kényszerű lezárása', 'A nyereséges pozíció automatikus lezárása a csúcson', 'A kriptó átváltása forintra vagy euróra'], 0, 'A letét elfogyásakor a tőzsde zárja a pozíciót, a letét elvész.'),
            ('Egy órán belül nagyon sok long likvidálódott. Mire utal ez?', ['Az esést kényszereladások gyorsították', 'Az emelkedést kényszervételek gyorsították', 'A shortosok nagy része sokat veszített'], 0, 'A kiütött longok kényszereladásai tovább lökik lefelé az árat.'),
        ]),
    dict(
        slug='open-interest-es-funding', szint=3, cim='Open interest és finanszírozási ráta (funding)', perc=3,
        tanulsz=['mit mér az open interest (OI)', 'mi a funding, és ki fizet kinek', 'mit jelez, ha valamelyik szélsőséges'],
        torzs='''
<h2>Open interest (nyitott pozíciók)</h2>
<p>Az open interest a határidős piacon <b>éppen nyitva lévő pozíciók összértéke</b>. Minden longnak van egy short párja, ezért az OI nem azt mutatja, merre fogadnak a többiek, hanem azt, <b>mennyi pénz és tőkeáttétel van a piacon</b>.</p>
<ul>
<li><b>Ár nő, OI nő:</b> új pozíciók nyílnak az emelkedés mögött, friss pénz jön.</li>
<li><b>Ár esik, OI nő:</b> új pozíciók nyílnak az esés közben, gyakran új shortok.</li>
<li><b>OI hirtelen esik:</b> pozíciók zárulnak, sokszor likvidációk miatt.</li>
<li><b>Nagyon magas OI:</b> sok áttételes pozíció van nyitva, így egy nagyobb mozgás könnyebben indít <a href="/akademia/long-short-tokeattetel/">likvidációs láncreakciót</a>.</li>
</ul>
<h2>Finanszírozási ráta (funding)</h2>
<p>A kriptós határidős piac nagy része lejárat nélküli (<i>perpetual</i>) szerződés. Hogy az ára ne szakadjon el a valódi (spot) ártól, a long és a short oldal rendszeresen fizet egymásnak:</p>
<ul>
<li><b>Pozitív funding:</b> a longok fizetnek a shortoknak. Ha jóval a szokásos szint felett van, erős a long oldal kereslete.</li>
<li><b>Negatív funding:</b> a shortok fizetnek a longoknak. Az esésre fogadók kereslete az erősebb.</li>
</ul>
<p>A tőzsdék jellemzően néhány óránként (a Hyperliquid óránként) számolják el. A kis pozitív funding nyugodt piacon megszokott: a Hyperliquiden óránként 0,00125% a beépített alapérték, ez önmagában még nem jelez long túlsúlyt. A <b>szélsőséges</b> érték azt jelzi, hogy az egyik oldal túlzsúfolt, és ha az ár ellenük fordul, a kényszerzárások felerősíthetik a mozgást.</p>
<p>Egyik szám sem jóslat. Azt mutatják meg, mennyire „feszült” a piac, nem azt, hogy merre pattan.</p>''',
        elo=('A főoldal Tőkeáttétel blokkjában látod a mostani open interestet és a finanszírozási rátát.', '/#tokeattetel', 'Open interest és funding'),
        tovabb=[('Útmutató: tőkeáttétel és likvidáció', '/utmutato/tokeattetel-es-likvidacio/')],
        szotar=[('Long és short', 'long-short'), ('Likvidáció', 'likvidacio'), ('Open interest', 'open-interest'), ('Funding', 'funding-rata'), ('Perpetual', 'perpetual')],
        kviz=[
            ('Pozitív a funding. Ki fizet kinek?', ['A longok a shortoknak', 'A shortok a longoknak', 'A tőzsde mindkét oldalnak'], 0, 'Pozitív fundingnál a long oldal fizet a shortnak, negatívnál fordítva.'),
            ('Az open interest nő, miközben az ár esik. Mire utal ez leggyakrabban?', ['Új pozíciók, gyakran shortok nyílnak', 'A legtöbben zárják a pozíciójukat', 'Sok pozíciót likvidáltak egyszerre'], 0, 'Növekvő OI új pozíciókat jelent; esés közben ez gyakran új shortokat.'),
            ('Mit mér az open interest?', ['A nyitott határidős pozíciók összértékét', 'Az elmúlt 24 óra teljes tőzsdei forgalmát', 'A longok és a shortok számának arányát'], 0, 'Az OI a piacon lévő nyitott pozíciók összértéke.'),
        ]),
    dict(
        slug='felelem-es-kapzsisag-index', szint=3, cim='Félelem és kapzsiság index: mit mutat, és mit nem', perc=2,
        tanulsz=['miből áll össze a hangulatindex', 'hogyan olvasd a 0–100-as skálát', 'miért nem időzítő eszköz'],
        torzs='''
<p>A félelem és kapzsiság index egyetlen számba sűríti a piac hangulatát egy 0-tól 100-ig terjedő skálán. A CRGG főoldala az alternative.me naponta frissülő indexét mutatja, amely <b>a bitcoin adataiból</b> készül, az altcoinokat külön nem méri.</p>
<h2>Miből áll?</h2>
<p>Több jelet súlyoz össze: az árfolyam-ingadozást, a forgalmat és az ár lendületét, a közösségi média aktivitását, a bitcoin-dominanciát és a keresési trendeket. Nagy esés, nagy ingadozás és menekülés a bitcoinba félelmet jelez; gyors emelkedés és nagy lelkesedés kapzsiságot.</p>
<h2>Hogyan olvasd?</h2>
<ul>
<li><b>0 közelében:</b> rendkívüli félelem, pánikhangulat.</li>
<li><b>50 körül:</b> semleges.</li>
<li><b>100 közelében:</b> rendkívüli kapzsiság, mohóság.</li>
</ul>
<p>Érdemes az aznapi értéket a múlt heti és a múlt havi értékkel összevetni: a változás iránya sokszor többet mond, mint maga a szám.</p>
<h2>Mit nem mutat?</h2>
<p>Az index <b>a hangulatot méri, nem a jövőt</b>. Sokan „ellentétes” jelzésként használják (amikor mindenki fél, az lehet túlzás, és fordítva), de a piac hetekig is maradhat rendkívüli félelemben vagy kapzsiságban, miközben az ár tovább megy ugyanabba az irányba. Önmagában nem vételi vagy eladási jel. Arra viszont jó, hogy észrevedd: a saját érzéseid mennyire követik a tömeget.</p>''',
        elo=('A főoldal Hangulat blokkjában látod a mai indexet, a tegnapi, a múlt heti és a múlt havi értékkel együtt.', '/#hangulat', 'Hangulatindex'),
        tovabb=[],
        szotar=[('FOMO', 'fomo'), ('Bika- és medvepiac', 'bika-medve'), ('Félelem és kapzsiság index', 'felelem-kapzsisag-index'), ('Volatilitás', 'volatilitas'), ('FUD', 'fud')],
        kviz=[
            ('Mit jelent a 10-es érték a félelem és kapzsiság indexen?', ['Rendkívüli félelmet', 'Rendkívüli kapzsiságot', 'Kiegyensúlyozott piacot'], 0, 'A skála alja a félelem, a teteje a kapzsiság.'),
            ('Ha az index rendkívüli félelmet mutat, biztosan emelkedni fog az ár?', ['Nem, hetekig is szélsőséges maradhat', 'Igen, ez megbízható vételi jelzés', 'Igen, de csak a bitcoin esetében'], 0, 'Az index a hangulatot méri, nem jelzi előre a fordulót.'),
            ('Melyik szerepel az index összetevői között?', ['Az árfolyam-ingadozás', 'Az amerikai alapkamat', 'A bányászok száma'], 0, 'Az ingadozás, a forgalom, a közösségi média, a dominancia és a keresések adják.'),
        ]),
    dict(
        slug='balnafigyeles', szint=3, cim='Bálnafigyelés: hogyan olvasd a Hyperliquid-adatokat', perc=3,
        tanulsz=['miért látható a bálnák pozíciója a Hyperliquiden', 'mit mutatnak a Bálnaradar blokkjai', 'mik a bálnafigyelés korlátai'],
        torzs='''
<p><a href="/szotar/balna/">Bálnának</a> azt hívják, akinek akkora pozíciója van, hogy egy-egy vétele vagy eladása megmozdíthatja az árat. A legtöbb tőzsdén nem látszik, ki mit tart. A <b>Hyperliquid</b> viszont láncon futó határidős tőzsde: minden pozíció és kötés nyilvános a blokkláncon, ezért bárki láthatja, mit csinálnak a nagy tárcák.</p>
<h2>A CRGG Bálnaradar részei</h2>
<ul>
<li><b>Okos pénz vs. tömeg:</b> a tárcákat a Coinversa Pulse sorolja csoportokba a méretük és az eddigi eredményük alapján, a „Csúcsragadozóktól” és az „Élesektől” a „Tömegen” át a „Kiégettekig”. A grafikon azt mutatja, hogy az egyes csoportok pozícióméret szerint nettó longok vagy shortok.</li>
<li><b>Tömeg hangulata:</b> melyik oldal van most nyerésben, és mennyire zsúfolt.</li>
<li><b>Friss bálnakötések:</b> az elmúlt hat óra legalább 1 millió dolláros kötései.</li>
<li><b>Legnagyobb nyitott pozíciók:</b> a legnagyobb tárcák 1 millió dollár feletti pozíciói, nem realizált eredménnyel.</li>
</ul>
<h2>Hogyan érdemes olvasni?</h2>
<p>Akkor érdekes, ha a tartósan nyerő csoportok és a tömeg <b>ellentétes</b> irányba állnak, vagy ha a bálnák pozíciója hirtelen megfordul. Ilyenkor érdemes figyelni, hogyan reagál az ár a fontos szintekre (lásd: <a href="/akademia/btc-forgatokonyvek/">BTC-forgatókönyvek</a>).</p>
<h2>A korlátai</h2>
<ul>
<li>A cím mögött nem tudjuk, ki áll. Lehet egy alap, egy tőzsde vagy egy magánszemély.</li>
<li>Egy short a Hyperliquiden lehet <b>fedezeti ügylet</b>: a tárca tulajdonosa máshol akár nagy bitcoin-állományt is tarthat.</li>
<li>A bálnák is tévednek, és a múltbeli eredmény nem garancia.</li>
<li>Csak egy tőzsdét látunk, a teljes piac ennél jóval nagyobb.</li>
</ul>
<p>A bálnaadat kontextus, nem utánozható „jelzés”.</p>''',
        elo=('A főoldal Bálnaradar blokkjában válthatsz BTC, HYPE, ETH, SOL és arany között.', '/#balnak', 'Bálnaradar'),
        tovabb=[],
        szotar=[('Bálna', 'balna'), ('Long és short', 'long-short'), ('Likvidáció', 'likvidacio'), ('Open interest', 'open-interest')],
        kviz=[
            ('Miért láthatók a bálnák pozíciói a Hyperliquiden?', ['Mert láncon fut, és minden pozíció nyilvános', 'Mert a nagy tárcáknak kötelező bejelenteniük', 'Mert a tőzsde naponta jelentést küld róluk'], 0, 'A Hyperliquid adatai a blokkláncon bárki számára elérhetők.'),
            ('Egy bálna nagy short pozíciót tart a Hyperliquiden. Mit jelent ez biztosan?', ['Semmit, mert fedezeti ügylet is lehet', 'Azt, hogy a tulajdonosa esésre számít', 'Azt, hogy máshol nincs bitcoinja'], 0, 'A short lehet fedezet egy máshol tartott állományra.'),
            ('Mit mutat az „Okos pénz vs. tömeg” grafikon?', ['A tárcacsoportok nettó long vagy short irányát', 'A csoportok által megvett bitcoin mennyiségét', 'A legnagyobb bálnák várható következő lépését'], 0, 'A csoportok pozícióméret szerinti nettó irányát.'),
        ]),
    dict(
        slug='btc-forgatokonyvek', szint=3, cim='A CRGG BTC-forgatókönyvek értelmezése', perc=3,
        tanulsz=['hogyan számoljuk a forgatókönyvek szintjeit', 'mit mutat a „Hol tart most az ár?” sáv', 'hogyan ne használd'],
        torzs='''
<p>A főoldal BTC-blokkja három forgatókönyvet mutat: <b>esés</b>, <b>alap</b> és <b>pattanás</b>. Ezek nem jóslatok, hanem a közelmúlt árából számolt <b>ellenőrzőpontok</b>: olyan szintek, ahol érdemes figyelni, mi történik.</p>
<h2>Honnan jönnek a szintek?</h2>
<p>Minden nap a bitcoin elmúlt 30 napos árából számoljuk újra őket:</p>
<ul>
<li><b>Esés:</b> az első támasz a 7 napos mélypont, a következő a 30 napos mélypont. Ha a kettő egybeesik, a második kb. 5%-kal lejjebb van.</li>
<li><b>Alap:</b> a 7 napos átlag körüli sáv. Itt dől el, hogy az átlag támasz vagy ellenállás lesz.</li>
<li><b>Pattanás:</b> a 7 napos csúcs feletti zárás. A <b>fordulat</b> szintje a 30 napos csúcs, vagy ha az egybeesik a 7 napossal, kb. 4–5%-kal felette.</li>
</ul>
<p>A grafikonon ezek az arany és színes vonalak. A <a href="/akademia/grafikonolvasas/">grafikonolvasás leckében</a> leírt támasz–ellenállás logikát követik.</p>
<h2>„Hol tart most az ár?”</h2>
<p>A sáv a mostani árat helyezi el a szintek között, és kiírja, melyik forgatókönyv tartományában vagyunk: például „Döntési sáv: a támasz felett, de a 7 napos átlag alatt”. A főoldalon az ár 90 másodpercenként frissül, a szintek naponta.</p>
<h2>Hogyan ne használd?</h2>
<ul>
<li>Ne vételi vagy eladási jelként: a szintek csak azt mutatják, hol volt eddig fontos az ár.</li>
<li>Ne egyetlen érintés alapján: egy szint áttörését a <b>záróár</b> és az utána következő napok erősítik meg.</li>
<li>Nézd együtt a <a href="/akademia/long-short-tokeattetel/">likvidációkkal</a> és a <a href="/akademia/balnafigyeles/">bálnaadatokkal</a>: ha egy szintnél sok likvidáció van, ott nagyobb mozgás jöhet.</li>
</ul>''',
        elo=('A főoldal BTC-blokkjában látod a három forgatókönyvet, a grafikont a szintekkel és a „Hol tart most az ár?” sávot.', '/#btc', 'BTC forgatókönyvek'),
        tovabb=[('Napi elemzések archívuma', '/napi/')],
        szotar=[('Bika- és medvepiac', 'bika-medve'), ('Támasz és ellenállás', 'tamasz-ellenallas'), ('Mozgóátlag', 'mozgoatlag')],
        kviz=[
            ('Mire épülnek a CRGG BTC-forgatókönyvek szintjei?', ['A bitcoin elmúlt 30 napos árára', 'A bálnák most nyitott pozícióira', 'Az elemzők heti előrejelzéseire'], 0, 'Naponta a 30 napos árfolyamból számoljuk őket.'),
            ('Az ár egy pillanatra a támasz alá szúr, de felette zár. Mit mutat ez?', ['A támasz egyelőre tartott', 'A támasz elesett, jön az esés', 'A támaszból ellenállás lett'], 0, 'Egy szint áttörését a záróár erősíti meg, nem egy pillanatnyi kilengés.'),
            ('Vételi jelzés-e, ha az ár a „Pattanás” tartományba ér?', ['Nem, ez figyelési pont, nem jelzés', 'Igen, ha a zárás is a sávban van', 'Igen, ha a funding is pozitív'], 0, 'A forgatókönyvek figyelési pontok, nem kereskedési jelek.'),
        ]),
    dict(
        slug='makronaptar', szint=3, cim='Makronaptár: miért mozgatják a piacot a kamatdöntések', perc=3,
        tanulsz=['mely gazdasági események mozgatják a kriptót', 'miért számít a dollár kamata', 'hogyan olvasd a „várható” és „előző” értéket'],
        torzs='''
<p>Mióta a kriptopiacon nagy intézmények és ETF-ek is jelen vannak, a bitcoin sokszor a hagyományos tőzsdékkel együtt reagál a nagy gazdasági hírekre. Ezért figyeljük a főoldalon az eseménynaptárt.</p>
<h2>A legfontosabb események</h2>
<ul>
<li><b>Fed kamatdöntés:</b> az amerikai jegybank évente nyolcszer dönt a dollár kamatáról. A döntés mellett a közlemény és az elnöki sajtótájékoztató hangneme is mozgathatja a piacot. Magyar idő szerint jellemzően este 8 körül jön.</li>
<li><b>Inflációs adat (CPI):</b> havonta. Ha a vártnál magasabb, nő az esély a magasabb kamatra.</li>
<li><b>Munkaerőpiaci adatok:</b> az amerikai foglalkoztatási jelentés jellemzően a hónap első péntekén jön, magyar idő szerint fél háromkor.</li>
<li><b>EKB kamatdöntés:</b> az euró kamata, a forintos befektetőnek az árfolyamon keresztül is számít.</li>
</ul>
<h2>Miért számít a kamat?</h2>
<p>Ha a dollár kamata magas, a biztonságos állampapír is jól fizet, ezért kevesebb pénz keres kockázatosabb eszközöket, köztük kriptót. Ha a kamat csökken vagy csökkenni látszik, nő a kockázatvállalási kedv. Ez hajlam, nem szabály.</p>
<h2>„Várható” és „előző”</h2>
<p>A naptárban a <b>várható</b> érték az elemzők előrejelzése, az <b>előző</b> a legutóbbi adat. A piac a <b>meglepetésre</b> reagál: ha a tény eltér a várttól, akkor jön a nagy mozgás. Ha pontosan a várt szám jön, gyakran nem történik semmi különös. Az esemény körüli percekben nagy kilengés és sok <a href="/akademia/long-short-tokeattetel/">likvidáció</a> lehet, ezért tőkeáttétellel ilyenkor különösen kockázatos kereskedni.</p>''',
        elo=('A főoldal Eseménynaptára a következő két hét kiemelt gazdasági eseményeit mutatja, magyar idő szerint.', '/#naptar', 'Eseménynaptár'),
        tovabb=[('AI napi összefoglaló', '/#ai')],
        szotar=[('Bika- és medvepiac', 'bika-medve'), ('Likvidáció', 'likvidacio'), ('Volatilitás', 'volatilitas')],
        kviz=[
            ('Évente hányszor dönt a Fed a kamatról?', ['Nyolcszor', 'Tizenkétszer', 'Négyszer'], 0, 'A Fed kamatdöntő bizottsága évente nyolc ülést tart.'),
            ('Mire reagál leginkább a piac egy adatközlésnél?', ['A várttól való eltérésre', 'Az előző havi értékre', 'Az adat kerekített értékére'], 0, 'A várt érték már be van árazva, a meglepetés mozgat.'),
            ('A vártnál magasabb infláció általában mit jelent a kamatokra?', ['Nő az esély a magasabb kamatra', 'Nő az esély a kamatcsökkentésre', 'Nincs hatása a kamatdöntésekre'], 0, 'Magas inflációnál a jegybank hajlamosabb magasan tartani a kamatot.'),
        ]),
    # ---------------- 4. szint ----------------
    dict(
        slug='elso-utalas', szint=4, szkript='/akademia/gyakorlat.js', cim='Az első utalás lépésről lépésre', perc=5,
        tanulsz=['hogyan küldj kriptót a tőzsdéről a saját tárcádba', 'miért számít a hálózat és a teljes cím', 'mit tegyél, ha nem érkezik meg'],
        torzs='''
<p>A kriptoutalást <b>nem lehet visszavonni</b>. Nincs bank, amelyik visszahívná. Cserébe öt lépéssel szinte minden hiba megelőzhető.</p>
<ol class="lepesek">
<li><b>Nyisd meg a saját tárcádat</b>, és válaszd a „Fogadás” gombot. Innen másold ki a címet, ne a korábbi utalásaid közül.</li>
<li><b>Jegyezd meg a hálózatot</b>, amelyet a tárca kiír. A tőzsdén ugyanezt kell választanod, akkor is, ha egy másik olcsóbb.</li>
<li><b>Illeszd be a címet, és nézd végig az egészet.</b> Van olyan vírus, amely beillesztéskor kicseréli. Ha hardvertárcád van, annak a képernyőjén ellenőrizd.</li>
<li><b>Küldj egy kis próbaösszeget</b>, és várd meg, amíg megérkezik.</li>
<li><b>Csak ezután küldd a többit</b>, pontosan ugyanarra a címre és ugyanazon a hálózaton.</li>
</ol>
<p>Egyes coinoknál (például XRP, XLM) a tőzsdére küldéshez <b>memo vagy tag</b> is kell. Ha a tőzsde kiír ilyet, ne hagyd ki, különben nem tudják, kinek a pénze érkezett.</p>
<div class="gy" id="gy-utalas" hidden>
<h3>Utalás-próba</h3>
<p class="m">Öt döntés, valódi pénz nélkül. A címek és az összegek kitaláltak.</p>
<div class="gy-b"></div>
</div>
<noscript><p class="p">A gyakorlófeladathoz JavaScript szükséges.</p></noscript>
<h2>Vigyázz a hasonló címekre</h2>
<p>A csalók néha apró összeget küldenek neked egy olyan címről, amelynek az eleje és a vége megegyezik a tiéddel. Arra várnak, hogy legközelebb azt másold ki az előzményekből. Ezért ne csak az első és az utolsó pár karaktert nézd.</p>
<h2>Ha nem érkezik meg</h2>
<p>Keresd meg a tőzsdén a tranzakció azonosítóját (TxID), és nézd meg egy blokklánc-böngészőben. Ha ott sikeres, de a tárcádban nem látszik, lehet, hogy csak a hálózat vagy a token nincs bekapcsolva. Ha rossz hálózatra ment, írj a fogadó szolgáltatónak, de számíts rá, hogy nem mindig tudnak segíteni.</p>''',
        elo=None,
        tovabb=[('Lecke: tárcák és a helyreállító kód', '/akademia/tarcak-es-seed-phrase/'), ('Útmutató: Ledger vagy Trezor?', '/utmutato/ledger-vagy-trezor/')],
        szotar=[('Kriptotárca', 'kriptotarca'), ('Hardvertárca', 'hardvertarca'), ('Gas díj', 'gas-dij'), ('Blokklánc', 'blokklanc')],
        kviz=[
            ('Honnan másold ki a saját tárcád címét?', ['A tárca „Fogadás” képernyőjéről', 'A korábbi utalások listájából', 'Egy régi e-mailből vagy jegyzetből'], 0, 'A tárca „Fogadás” képernyője mindig a valódi címedet mutatja.'),
            ('A tőzsde olcsóbb hálózatot kínál, mint amit a tárcád kiír. Mit teszel?', ['A tárcában kiírt hálózatot választom', 'Az olcsóbbat, mert a cím ugyanaz', 'Mindegy, a tőzsde úgyis átváltja'], 0, 'A küldő és a fogadó hálózatnak egyeznie kell, különben a pénz elakadhat.'),
            ('Miért nem elég a cím elejét és végét ellenőrizni?', ['Mert a csalók címe ott egyezhet a tiéddel', 'Mert a cím közepe naponta megváltozik', 'Mert a tárca csak a közepét ellenőrzi'], 0, 'A hasonló című csalás erre épít: az eleje és a vége azonos, a közepe más.'),
        ]),
    dict(
        slug='megbizastipusok', szint=4, szkript='/akademia/gyakorlat.js', cim='Piaci, limit és stop megbízás', perc=5,
        tanulsz=['mi a különbség a három megbízás között', 'mit jelent a csúszás', 'mikor nem teljesül egy megbízás'],
        torzs='''
<p>Amikor veszel vagy eladsz, nem csak azt döntöd el, mennyit, hanem azt is, <b>milyen feltétellel</b>. A három alaptípus:</p>
<ul>
<li><b>Piaci (market):</b> azonnal teljesül, azon az áron, amit a piac éppen ad. Gyors, de az árat nem te szabod meg.</li>
<li><b>Limit:</b> megadod a legrosszabb árat, amit elfogadsz. Vételnél ennél drágábban nem veszel, de lehet, hogy nem teljesül.</li>
<li><b>Stop:</b> alszik, amíg az ár el nem éri a megadott szintet, utána jellemzően piaci megbízás lesz belőle. Eladásnál ezt hívják stop-lossnak.</li>
</ul>
<div class="gy" id="gy-megb" hidden>
<h3>Próbáld ki ugyanazon az ármozgáson</h3>
<p class="m">Kitalált árfolyam, $40 000-ról indul. Válassz megbízást, és állítsd be az árat!</p>
<div class="gy-har" role="group" aria-label="Megbízás típusa"><button type="button" class="v" data-f="piaci" aria-pressed="true">Piaci vétel</button><button type="button" class="v" data-f="limit" aria-pressed="false">Limit vétel</button><button type="button" class="v" data-f="stop" aria-pressed="false">Stop eladás</button></div>
<p id="mb-leir" class="m"></p>
<svg id="mb-rajz" viewBox="0 0 320 190" role="img" aria-label="Ármozgás és a megbízás"></svg>
<div id="mb-cs"><div class="ta-cs"><label for="mb-ar" id="mb-cimke">Limit ár</label><output id="mb-ki" for="mb-ar"></output></div>
<input type="range" id="mb-ar" min="36000" max="42000" step="100" value="38500"></div>
<p id="mb-uz" aria-live="polite"></p>
</div>
<noscript><p class="p">A gyakorlófeladathoz JavaScript szükséges.</p></noscript>
<h2>A csúszás</h2>
<p>Ha gyorsan mozog az ár, vagy kevés az eladó és a vevő, a piaci és a stop megbízás <b>rosszabb áron teljesülhet</b>, mint amit láttál. Ez a csúszás. Kis forgalmú tokeneknél különösen nagy lehet.</p>
<h2>Amit a stop nem tud</h2>
<p>A stop nem garantál árat. Zuhanáskor átugorhatja a szintedet az ár, és jóval lejjebb adsz el. A <b>stop-limit</b> megadott árnál rosszabbat nem fogad el, cserébe előfordulhat, hogy egyáltalán nem teljesül. Egy pillanatnyi kilengés is elindíthatja a stopot, akkor is, ha az ár utána visszafordul.</p>
<p>Mielőtt élesben használod, nézd meg a tőzsdéd leírását: a nevek és a részletszabályok szolgáltatónként eltérnek.</p>''',
        elo=None,
        tovabb=[('Lecke: kockázatkezelés és DCA', '/akademia/kockazatkezeles-dca/'), ('Lecke: grafikonolvasás', '/akademia/grafikonolvasas/')],
        szotar=[('Limit és piaci megbízás', 'limit-megbizas'), ('Spread', 'spread'), ('Volatilitás', 'volatilitas'), ('Kriptotőzsde', 'kriptotozsde')],
        kviz=[
            ('Melyik megbízás teljesül azonnal, de bizonytalan áron?', ['A piaci megbízás', 'A limit megbízás', 'A stop-limit megbízás'], 0, 'A piaci megbízás a gyorsaságot garantálja, nem az árat.'),
            ('Limit vételt adsz $38 000-ra, de az ár csak $38 400-ig esik. Mi történik?', ['Nem teljesül, a pénzed megmarad', 'Teljesül $38 400-on, mert az van közel', 'Teljesül a nap végén, a záróáron'], 0, 'A limit vétel csak a megadott áron vagy olcsóbban teljesül.'),
            ('Stop eladásod van $38 000-nál, és az ár egy pillanat alatt $37 300-ra zuhan. Mi várható?', ['$38 000 alatt, csúszással adsz el', 'Pontosan $38 000-on adsz el', 'A stop ilyenkor törlődik'], 0, 'A stop elindul, de piaci áron teljesül, ami zuhanáskor jóval rosszabb lehet.'),
        ]),
    dict(
        slug='csalasfelismero', szint=4, szkript='/akademia/gyakorlat.js', cim='Csalásfelismerő játék', perc=4,
        tanulsz=['melyik öt jelre figyelj', 'mi az, ami gyanús, de rendben van', 'mit tegyél, ha kételkedsz'],
        torzs='''
<p>A legtöbb kriptocsalás nem a technikát töri fel, hanem az embert veszi rá, hogy maga küldje el a pénzét. Ezért a legjobb védelem, ha felismered a mintát.</p>
<h2>Öt jel, amelynél állj meg</h2>
<ul>
<li><b>Ők kerestek meg téged</b>, privát üzenetben, telefonon vagy hirdetésben.</li>
<li><b>Sürgetnek:</b> ma lejár, utolsó hely, azonnal lépj.</li>
<li><b>Garantált hozamot</b> vagy visszaküldött dupla pénzt ígérnek.</li>
<li><b>Kódot, jelszót vagy távoli hozzáférést</b> kérnek.</li>
<li><b>Fizetned kell azért, hogy megkapd a saját pénzed.</b></li>
</ul>
<div class="gy" id="gy-csalas" hidden>
<h3>Csalás vagy rendben van?</h3>
<p class="m">Tíz helyzet. Az üzenetek kitaláltak, de a valóságból vett mintákra épülnek.</p>
<div class="gy-b"></div>
</div>
<noscript><p class="p">A gyakorlófeladathoz JavaScript szükséges.</p></noscript>
<h2>Ha kételkedsz</h2>
<p>Ne válaszolj, és ne az üzenetben lévő linkre vagy számra támaszkodj. Nyisd meg magad a szolgáltató oldalát vagy alkalmazását, és ott kérdezz rá. Egy nap várakozásba semmi valódi lehetőség nem hal bele.</p>
<h2>Ha már utaltál</h2>
<p>Ne küldj többet, mentsd el az üzeneteket és a tranzakciók adatait, szólj azonnal a bankodnak és a tőzsdédnek, és tegyél feljelentést a rendőrségen. Cseréld le a jelszavaidat. Ha a helyreállító kódodat is megadtad, a megmaradt kriptódat vidd át egy teljesen új tárcába. Ne szégyelld: ezek profi bűnözők, és a gyors jelzés másokat is védhet.</p>''',
        elo=None,
        tovabb=[('Lecke: biztonság és csalások', '/akademia/biztonsag-es-csalasok/'), ('Tévhitek és tények', '/tanulj/#teny')],
        szotar=[('Adathalászat', 'adathalaszat'), ('Rug pull', 'rug-pull'), ('Seed phrase', 'seed-phrase'), ('FOMO', 'fomo')],
        kviz=[
            ('Egy oldal szerint 840 000 Ft a nyereséged, de a kiutaláshoz előbb adót kell befizetned nekik. Mi ez?', ['Csalás, a befizetés is elveszne', 'Szabályos, a tőzsde vonja le az adót', 'Szabályos, ha számlát is adnak róla'], 0, 'A kriptoadót te vallod be a NAV-nak. Kiutalás előtt befizetést kérni tipikus csalás.'),
            ('Gyanús e-mailt kaptál a tőzsdéd nevében. Mi a legbiztosabb ellenőrzés?', ['Magam nyitom meg a tőzsde alkalmazását', 'Rákattintok a linkre, és megnézem az oldalt', 'Válaszolok, és megkérdezem, valódi-e'], 0, 'Így biztosan a valódi szolgáltatónál kötsz ki, nem egy hamis oldalon.'),
            ('Melyik NEM gyanús önmagában?', ['Engedélyes tőzsde igazolványt kér az appjában', 'Egy admin elsőként ír rád, hogy segítsen', 'Egy oldal napi fix hozamot garantál neked'], 0, 'Az ügyfél-azonosítás az engedélyes szolgáltatóknál kötelező lépés.'),
        ]),
    dict(
        slug='adobevallas-lepesrol-lepesre', szint=4, szkript='/akademia/gyakorlat.js', cim='Adóbevallás lépésről lépésre, a kalkulátorral', perc=4,
        tanulsz=['mi számít bevételnek és mi kiadásnak', 'hogyan jön ki az éves adó', 'mit írj be a bevallásba és mit őrizz meg'],
        torzs='''
<p>Magánszemélyként a kriptónál nem ügyletenként, hanem <b>egész évre összesítve</b> számolsz: az év bevételeiből levonod az év kiadásait. Ami marad, annak 15%-a az adó.</p>
<div class="gy" id="gy-ado" hidden>
<h3>Sorold be: mi számít?</h3>
<p class="m">Egy kitalált év hat tétele. Ha mind megvan, kiszámoljuk az adót.</p>
<ol id="ado-l" class="gy-lista"></ol>
<div id="ado-ki" class="gy-ki" aria-live="polite" hidden></div>
</div>
<noscript><p class="p">A gyakorlófeladathoz JavaScript szükséges.</p></noscript>
<h2>Így csináld a sajátoddal</h2>
<ol class="lepesek">
<li><b>Töltsd le a kimutatásokat</b> minden tőzsdéről, amelyet az évben használtál.</li>
<li><b>Váltsd forintra a devizás tételeket</b> az ügylet napjának MNB-árfolyamán.</li>
<li><b>Írd be őket a <a href="/ado/">CRGG adókalkulátorba</a></b>, vagy töltsd fel CSV-ből. Minden a böngésződben marad.</li>
<li><b>Add meg a korábbi évek bevallott veszteségét</b>, ha volt, mert csökkentheti az adódat.</li>
<li><b>Vidd át az eredményt a bevallásba.</b> A NAV tervezete a kriptót nem tartalmazza. A sorok száma évente változhat, a friss kitöltési útmutatót nézd. A 2025. évi bevallásban a 164. sor volt.</li>
<li><b>Őrizd meg a kimutatásokat</b> és a számítást, és vezesd, mennyi veszteséged maradt felhasználatlanul.</li>
</ol>
<p>A határidő általában a következő év <b>május 20.</b> Veszteséges évet is érdemes bevallani: később csak akkor használhatod fel, ha a keletkezése évében szerepelt a bevallásodban.</p>
<p class="p">Ez általános tájékoztatás, nem adótanácsadás. Vállalkozásban tartott kriptónál, bányászatnál, stakingnél vagy nagy összegnél kérdezz könyvelőt.</p>''',
        elo=('Próbáld ki a mintaadatokkal: egy gombnyomással betöltheted, és látod, hogyan jön ki az adó.', '/ado/', 'Kripto-adókalkulátor'),
        tovabb=[('Lecke: szabályozás és adózás', '/akademia/szabalyozas-es-adozas/'), ('Útmutató: kripto adózás Magyarországon', '/utmutato/kripto-adozas-magyarorszagon/')],
        szotar=[('Stablecoin', 'stablecoin'), ('Kriptotőzsde', 'kriptotozsde'), ('KYC', 'kyc')],
        kviz=[
            ('Egy évben 400 000 Ft-ért vettél, és 500 000 Ft-ért adtál el kriptót. Mennyi az adó díjak nélkül?', ['15 000 Ft', '75 000 Ft', '100 000 Ft'], 0, 'A nyereség 100 000 Ft, ennek a 15%-a 15 000 Ft.'),
            ('Kriptóval fizettél egy telefont. Hogyan számít az adózásnál?', ['Bevételként, a telefon piaci értékén', 'Kiadásként, mert pénzt költöttél', 'Sehogy, mert nem váltottál forintra'], 0, 'Az áruért adott kripto is bevétel, a kapott termék szokásos piaci értékén.'),
            ('Decemberben vettél, januárban adtad el. Hová kerül a vételár?', ['Az előző év kiadásai közé', 'A januári eladás mellé', 'Egyik évhez sem számít'], 0, 'A kiadást és a bevételt abban az évben számolod el, amelyikben felmerült.'),
        ]),
]

# A szintzáró kvízek saját kérdései (a leckékben nem szerepelnek): (lecke, kérdés, [válaszok, a helyes az első], magyarázat).
ZARO_KERDESEK = [
    ('mi-a-bitcoin', 'Hány satoshi egy bitcoin?', ['100 millió', '1 millió', '21 millió'], '1 bitcoin = 100 000 000 satoshi, ezért kis összegért is lehet venni belőle.'),
    ('mi-a-bitcoin', 'Miért ingadozik a bitcoin jobban, mint a nagy részvénypiacok?', ['Kisebb a piaca, így egy nagy vétel jobban látszik', 'Naponta változik a bitcoin maximális mennyisége', 'A bányászok naponta új hivatalos árat állapítanak meg'], 'Kisebb piacon ugyanakkora vétel vagy eladás nagyobbat mozdít az áron.'),
    ('blokklanc', 'Torlódik a bitcoin-hálózat. Mi történik a díjakkal?', ['Nőnek, mert többen versenyeznek a helyért', 'Csökkennek, mert többen osztoznak rajtuk', 'Nem változnak, mert a díj rögzített'], 'Egy blokkba korlátozott számú utalás fér, a magasabb díjat ajánlók kerülnek be előbb.'),
    ('blokklanc', 'Névtelen a bitcoin?', ['Nem, álneves: egy cím összeköthető veled', 'Igen, a mozgásokat rajtad kívül senki sem látja', 'Nem, minden cím mellett ott a tulajdonos neve'], 'A címek nyilvánosak. Ha egyszer összekötik veled, a mozgásaid visszakövethetők.'),
    ('tarcak-es-seed-phrase', 'Hol van valójában a kriptód, ha hardvertárcát használsz?', ['A blokkláncon, a tárca csak a kulcsot őrzi', 'A hardvertárca saját, titkosított memóriájában', 'A gyártó biztonságos, offline szerverén'], 'A tárca a privát kulcsot őrzi, a coinok a blokkláncon vannak nyilvántartva.'),
    ('tarcak-es-seed-phrase', 'Elveszett a hardvertárcád, de megvan a helyreállító kódod. Mi a helyzet?', ['Egy új, kompatibilis tárcában visszaállítható', 'A kriptó elveszett, mert az eszközön volt', 'A gyártó feloldja a sorozatszám alapján'], 'A helyreállító kódból minden kulcs visszaállítható, az eszköz pótolható.'),
    ('tarcak-es-seed-phrase', 'Nagyobb összeget utalnál egy új címre. Mi a jó első lépés?', ['Egy kis próbautalás és a cím ellenőrzése', 'Az egész elküldése, hogy csak egy díj legyen', 'A cím begépelése kézzel, másolás helyett'], 'A rossz címre küldött kriptót jellemzően nem lehet visszahozni.'),
    ('elso-vasarlas', 'Mi a spread?', ['A vételi és az eladási ár különbsége', 'A szolgáltató havi számlavezetési díja', 'A tegnapi és a mai záróár különbsége'], 'A spread rejtett díjként is működhet, ezért vásárlás előtt érdemes megnézni.'),
    ('biztonsag-es-csalasok', 'Egy videóban egy híresség kriptobefektetést ajánl. Mi a legvalószínűbb?', ['A videó hamis, és csalás áll mögötte', 'Az ajánlat valódi, de hamarosan lejár', 'Az ajánlat valódi, csak kevesebbet hoz'], 'A csalók gyakran mesterséges intelligenciával készített videókat használnak ismert emberekkel.'),
    ('szabalyozas-es-adozas', 'Melyik esetben keletkezhet adó?', ['Kriptóval fizetsz, és nyereségben vagy', 'Bitcoint ethereumra cserélsz a tőzsdén', 'Megduplázódik a bitcoinod ára, de tartod'], 'Adó pénzre váltáskor vagy vásárláskor keletkezik, a csere és a tartás önmagában nem adóköteles.'),
    ('szabalyozas-es-adozas', 'Veszteséggel zártad az évet. Miért érdemes bevallani?', ['Később csökkentheti a kriptoadódat', 'A NAV azonnal visszatéríti a 15%-át', 'Így a következő évben nem kell adóznod'], 'A bevallott veszteség bizonyos feltételekkel csökkentheti a későbbi évek kriptoadóját.'),
    ('ethereum', 'Hibás egy okosszerződés kódja, és elviszik belőle a pénzt. Ki fordítja ezt vissza?', ['Jellemzően senki, a tranzakció végleges', 'A tárca gyártója, ha időben szólsz neki', 'A validátorok, kérésre 24 órán belül'], 'Nincs bank vagy ügyfélszolgálat, amelyik visszafordítaná a tranzakciót.'),
    ('ethereum', 'Mire figyelj, ha második rétegű (layer 2) hálózaton utalsz?', ['Arra, hogy a jó hálózatot válaszd ki', 'Arra, hogy csak munkanapon indítsd el', 'Arra, hogy előbb bitcoinra válts át'], 'Ami rossz hálózatra megy, azt sokszor nem lehet visszahozni.'),
    ('altcoinok-stablecoinok-rwa', 'Mit okozhat egy nagy token-feloldás?', ['Eladói nyomást, mert több token kerül piacra', 'Vételi nyomást, mert kevesebb token marad', 'Semmit, mert a feloldott token nem adható el'], 'A frissen felszabadult tokenek egy részét a tulajdonosaik eladhatják.'),
    ('altcoinok-stablecoinok-rwa', 'Mitől függ leginkább egy fedezett stablecoin stabilitása?', ['A fedezetétől és a kibocsátójától', 'A bitcoin aznapi árfolyamától', 'A bányászok számítási erejétől'], 'Egy stablecoin csak annyira stabil, amennyire a fedezete és a kibocsátója megbízható.'),
    ('defi', 'Egy DeFi-alkalmazást már nem használsz. Mit érdemes megtenned?', ['Visszavonni a neki adott jóváhagyást', 'Törölni a böngésző előzményeit', 'Semmit, az engedély magától lejár'], 'A token mozgatására adott engedély megmarad, amíg vissza nem vonod.'),
    ('defi', 'Honnan jön a decentralizált tőzsdén a cseréhez szükséges token?', ['A felhasználók által feltöltött poolokból', 'A tőzsdét működtető cég saját készletéből', 'A bányászok frissen megkapott jutalmából'], 'A likviditási poolokba a felhasználók tesznek tokent, és ezért díjat kapnak.'),
    ('piaci-ciklusok', 'Esik a bitcoin ára, közben nő a dominanciája. Hogyan lehet ez?', ['Az altcoinok még nagyobbat estek', 'A dominancia mindig az árral ellentétes', 'A bányászok több bitcoint adtak el'], 'A dominancia arány: ha minden más jobban esik, a bitcoin aránya nő.'),
    ('piaci-ciklusok', 'Biztos, hogy a felezés után új csúcs jön?', ['Nem, az árra sok más tényező is hat', 'Igen, mindig pontosan 12 hónappal később', 'Igen, mert a kínálat a felére csökken'], 'A korábbi felezések után jellemzően új csúcs jött, de ez nem törvényszerű.'),
    ('etf-intezmenyi-penz', 'Második napja áramlik ki a pénz az ETF-ekből. Mit érdemes megnézni?', ['Mekkora ez az előző hetekhez képest', 'Hány alap van összesen a piacon', 'Semmit, két nap már biztos trend'], 'Egy-két nap nem trend: az irány tartóssága és az összegek nagysága számít.'),
    ('grafikonolvasas', 'Hogyan viselkedik gyakran egy letört támasz?', ['Később ellenállásként működik', 'Később még erősebb támasz lesz', 'Többé nincs szerepe az árban'], 'Az áttört szintek gyakran szerepet váltanak.'),
    ('grafikonolvasas', 'Logaritmikus skálán melyik emelkedés nagyobb: 100-ról 1000-re vagy 10 000-ről 100 000-re?', ['Egyforma, mert mindkettő tízszeres', 'A második, mert 90 000 a különbség', 'Az első, mert alacsonyabbról indul'], 'Logaritmikus skálán az azonos szorzó ugyanakkora távolság.'),
    ('kockazatkezeles-dca', 'Havonta 10 000 Ft-ért veszel bitcoint. Mikor kapsz belőle többet?', ['Amikor alacsonyabb az ára', 'Amikor magasabb az ára', 'Mindig ugyanannyit kapsz'], 'Fix összegért olcsóbb áron több, drágább áron kevesebb jut.'),
    ('long-short-tokeattetel', '20-szoros tőkeáttételű longod van. Nagyjából mekkora esés viszi el a letétedet?', ['Kb. 5%', 'Kb. 20%', 'Kb. 50%'], '100% / 20 = 5%. A díjak és a fenntartási letét miatt a valóságban még kevesebb is elég.'),
    ('long-short-tokeattetel', '100 000 Ft letéttel, 5-szörös longgal 10%-ot emelkedik az ár. Mennyi a nyereség díjak nélkül?', ['50 000 Ft', '10 000 Ft', '500 000 Ft'], 'A pozíció 500 000 Ft, ennek a 10%-a 50 000 Ft. Esésnél ugyanennyi lenne a veszteség.'),
    ('long-short-tokeattetel', 'Mi történik egy short squeeze során?', ['A shortok kényszerű zárása tovább hajtja felfelé az árat', 'A longok kényszerű zárása tovább nyomja lefelé az árat', 'A tőzsde leállítja a shortolást, amíg az ár megnyugszik'], 'A short zárása vétel, ezért a tömeges kényszerzárás gyorsítja az emelkedést.'),
    ('open-interest-es-funding', 'Az open interest hirtelen nagyot esik. Mire utal ez?', ['Pozíciók zárultak, gyakran likvidáció miatt', 'Sok új pozíció nyílt, főleg a long oldalon', 'A tőzsdék egyszerre csökkentették a díjaikat'], 'A csökkenő open interest azt jelenti, hogy nyitott pozíciók szűntek meg.'),
    ('open-interest-es-funding', 'Mit jelez a szélsőségesen magas, pozitív funding?', ['Túlzsúfolt a long oldal', 'Túlzsúfolt a short oldal', 'Biztosan tovább nő az ár'], 'Ha az ár a túlzsúfolt oldal ellen fordul, a kényszerzárások felerősíthetik a mozgást.'),
    ('felelem-es-kapzsisag-index', 'Mit érdemes a félelem és kapzsiság index mai értéke mellett megnézni?', ['A múlt heti és a múlt havi értékét', 'Az ethereum aznapi gas díját', 'A legnagyobb bálna nyereségét'], 'A változás iránya sokszor többet mond, mint maga a szám.'),
    ('balnafigyeles', 'Miért csak részkép a Hyperliquid bálnaadata?', ['Mert csak egyetlen tőzsdét mutat', 'Mert csak a nyertes pozíciók látszanak', 'Mert egy hét késéssel jelenik meg'], 'A teljes piac jóval nagyobb, és a bálnák máshol is tarthatnak kriptót.'),
    ('balnafigyeles', 'Mikor a legérdekesebb az „Okos pénz vs. tömeg” grafikon?', ['Ha a két csoport ellentétes irányban áll', 'Ha a két csoport ugyanabban az irányban áll', 'Ha mindkét csoport zárta a pozícióit'], 'Az eltérés figyelmet érdemel, de önmagában ez sem jelzés.'),
    ('btc-forgatokonyvek', 'Milyen gyakran számoljuk újra a BTC-forgatókönyvek szintjeit?', ['Naponta', 'Hetente', '90 másodpercenként'], 'A szintek naponta, az ár viszont 90 másodpercenként frissül a főoldalon.'),
    ('btc-forgatokonyvek', 'Mi az „Alap” forgatókönyv sávja?', ['A 7 napos átlag körüli sáv', 'A 30 napos mélypont alatti sáv', 'A 7 napos csúcs feletti sáv'], 'Itt dől el, hogy az átlag támasz vagy ellenállás lesz.'),
    ('makronaptar', 'Az inflációs adat pontosan a várt értéket hozta. Mi a legvalószínűbb?', ['Nincs nagy mozgás, mert már be volt árazva', 'Nagy emelkedés, mert a várt szám jó hír', 'Nagy esés, mert elmaradt a meglepetés'], 'A piac leginkább a meglepetésre reagál, a várt érték már benne van az árban.'),
    ('makronaptar', 'Miért különösen kockázatos tőkeáttétellel kereskedni egy Fed-döntés perceiben?', ['Nagy kilengések és likvidációk jöhetnek', 'A kriptotőzsdék ilyenkor zárva tartanak', 'A letétet ilyenkor kötelező megduplázni'], 'Egy pillanatnyi kilengés is elég a likvidációhoz, akkor is, ha az irányt eltaláltad.'),
    ('elso-utalas', 'Melyik állítás igaz egy megerősített kriptoutalásra?', ['Nem lehet visszavonni', '24 órán belül visszavonható', 'A tőzsde bármikor visszahívja'], 'A blokkláncon megerősített utalás végleges, ezért kell küldés előtt ellenőrizni.'),
    ('elso-utalas', 'A tőzsde a cím mellé memót is kiír a befizetéshez. Mit teszel?', ['Pontosan beírom a memót is', 'Kihagyom, mert a cím elég', 'A saját nevemet írom oda'], 'A memo vagy tag azonosítja, melyik ügyfélé a beérkező összeg.'),
    ('elso-utalas', 'Ismeretlen címről pár filléres utalás érkezett a tárcádba. Mi a jó lépés?', ['Nem foglalkozom vele, és nem másolom a címét', 'Visszaküldöm, hátha tévedésből érkezett hozzám', 'Elmentem a címet, mert biztosan ismerősé'], 'Lehet, hogy egy hasonló című csaló várja, hogy az előzményekből az ő címét másold ki.'),
    ('elso-utalas', 'Hol nézed meg, hol tart az utalásod?', ['Blokklánc-böngészőben, a TxID alapján', 'A bankom mobilalkalmazásában', 'A coin hivatalos közösségi oldalán'], 'A tranzakció azonosítójával (TxID) bárki megnézheti az állapotát.'),
    ('megbizastipusok', 'Mi a csúszás?', ['Eltérés a várt és a teljesült ár között', 'A tőzsde havi számlavezetési díja', 'Késés a banki utalás érkezésében'], 'Gyors piacon vagy kis forgalomnál a megbízás rosszabb áron teljesülhet a vártnál.'),
    ('megbizastipusok', 'Melyik megbízással biztos, hogy nem veszel a megadott árnál drágábban?', ['Limit vétellel', 'Piaci vétellel', 'Stop vétellel'], 'A limit vétel csak a megadott áron vagy olcsóbban teljesülhet.'),
    ('megbizastipusok', 'Mi a stop-limit hátránya a sima stophoz képest?', ['Lehet, hogy egyáltalán nem teljesül', 'Mindig a nap legrosszabb árán teljesül', 'Csak munkanapokon lehet használni'], 'A stop-limit árhatárt szab, ezért zuhanáskor átugorhatja az ár, és nem teljesül.'),
    ('csalasfelismero', 'Belépési kódot kapsz SMS-ben, pedig nem léptél be sehova. Mit teszel?', ['Jelszót cserélek, a kódot nem adom meg', 'Beírom a kódot, hogy leállítsam a belépést', 'Visszaírom a kódot, hogy ne zavarjanak'], 'Valaki a jelszavaddal próbálkozhat. A kód nélkül nem jut be, a jelszót viszont cseréld le.'),
    ('csalasfelismero', 'Egy cég előlegért ígéri, hogy visszaszerzi az ellopott kriptódat. Mi ez?', ['Jellemzően újabb csalás', 'A rendőrség hivatalos partnere', 'A tőzsdék kötelező szolgáltatása'], 'A károsultakat gyakran másodszor is megkeresik. Előlegért cserébe semmit nem kapsz.'),
    ('csalasfelismero', 'Melyik jel utal legerősebben csalásra?', ['Garantált hozam és sürgetés együtt', 'Hosszú, unalmas üzletszabályzat', 'Kétlépcsős azonosítás belépéskor'], 'A garantált hozam és a sürgetés a befektetési csalások két legjellemzőbb jele.'),
    ('adobevallas-lepesrol-lepesre', 'Mi NEM bevétel a kriptoadó szempontjából?', ['Bitcoin cseréje ethereumra', 'Bitcoin eladása forintért', 'Laptop vásárlása kriptóval'], 'A kripto–kripto csere önmagában nem bevétel.'),
    ('adobevallas-lepesrol-lepesre', 'Milyen árfolyamon váltod forintra az eurós vételt?', ['Az ügylet napjának MNB-árfolyamán', 'A bevallás napjának MNB-árfolyamán', 'Az év legkedvezőbb árfolyamán'], 'A devizás tételt a teljesítés napjának árfolyamán számolod át.'),
    ('adobevallas-lepesrol-lepesre', 'Veszteséges éved volt. Mikor használhatod fel később a veszteséget?', ['Ha abban az évben bevallottad', 'Ha szóban jelezted a tőzsdének', 'Ha öt éven belül nem adtál el'], 'Csak a keletkezése évében bevallott veszteség csökkentheti később az adódat.'),
]

# Források és az utolsó ellenőrzés napja. A dátumot csak akkor írd át, ha a lecke állításait tényleg összevetetted a forrásokkal.
ELLENORIZVE = {}  # lecke -> 'ÉÉÉÉ-HH-NN', ha eltér az alábbitól
ELLENORIZVE_ALAP = '2026-12-17'
FORRASOK = {
    'mi-a-bitcoin': [('Blockstream: miért korlátos a bitcoin mennyisége (angol)', 'https://help.blockstream.com/education/economics/bitcoin-economics/why-is-the-bitcoin-supply-limited')],
    'blokklanc': [('Bitcoin fejlesztői útmutató: Block Chain (angol)', 'https://developer.bitcoin.org/devguide/block_chain.html')],
    'tarcak-es-seed-phrase': [('Ledger Academy: helyreállító kód (angol)', 'https://www.ledger.com/academy/crypto/whats-a-secret-recovery-phrase'), ('Trezor: tárcamentés (angol)', 'https://trezor.io/guides/backups-recovery/general-standards/how-to-use-a-wallet-backup')],
    'elso-vasarlas': [('ESMA: a MiCA átmeneti időszakának vége (angol)', 'https://www.esma.europa.eu/sites/default/files/2026-04/ESMA75-113276571-1679_Statement_on_the_end_of_transitional_periods_under_MiCA.pdf')],
    'biztonsag-es-csalasok': [('Európai felügyeletek: kriptocsalások és átverések (magyar)', 'https://www.esma.europa.eu/sites/default/files/2026-01/Factsheet_on_crypto_fraud_and_scams_HU.pdf'), ('KiberPajzs', 'https://kiberpajzs.hu/')],
    'szabalyozas-es-adozas': [('Nemzeti Jogszabálytár: 2026. évi XXXVIII. törvény', 'https://njt.jog.gov.hu/jogszabaly/2026-38-00-00'), ('Adóvilág: a 25SZJA bevallás változásai', 'https://adovilag.hu/2026/04/16/a-25szja-bevallas-fobb-valtozasai/'), ('NAV-tájékoztató (2022-es, a veszteség szabálya azóta változott)', 'https://nav.gov.hu/ado/szja/a-kriptougyletek-jovedelmenek-adozasa')],
    'ethereum': [('ethereum.org: The Merge (angol)', 'https://ethereum.org/roadmap/merge/')],
    'altcoinok-stablecoinok-rwa': [('Richmond Fed: miért omlott össze a Terra (angol)', 'https://richmondfed.org/publications/research/economic_brief/2022/eb_22-24')],
    'defi': [('ethereum.org: DeFi (angol)', 'https://ethereum.org/defi/'), ('ethereum.org: engedélyek visszavonása (angol)', 'https://ethereum.org/guides/how-to-revoke-token-access/')],
    'piaci-ciklusok': [('Blockstream: kibocsátás és felezés (angol)', 'https://help.blockstream.com/education/economics/bitcoin-economics/why-is-the-bitcoin-supply-limited')],
    'etf-intezmenyi-penz': [('SEC: a spot bitcoin ETF-ek engedélyezése (angol)', 'https://www.sec.gov/news/statement/gensler-statement-spot-bitcoin-011023'), ('Nasdaq: az ethereum ETF-ek indulása (angol)', 'https://www.nasdaq.com/articles/spot-ether-etfs-make-us-debut')],
    'grafikonolvasas': [('StockCharts: támasz és ellenállás (angol)', 'https://chartschool.stockcharts.com/table-of-contents/chart-analysis/support-and-resistance')],
    'kockazatkezeles-dca': [('Fidelity: rendszeres vásárlás (angol)', 'https://fidelity.com/learning-center/trading-investing/dollar-cost-averaging')],
    'long-short-tokeattetel': [('Investor.gov: a tőkeáttétel kockázatai (angol)', 'https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/leveraged-investing-strategies-know-risks-using-these-advanced-investment-tools')],
    'open-interest-es-funding': [('Hyperliquid dokumentáció: funding (angol)', 'https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding')],
    'felelem-es-kapzsisag-index': [('alternative.me: az index összetevői (angol)', 'https://alternative.me/crypto/fear-and-greed-index/')],
    'balnafigyeles': [('Hyperliquid dokumentáció (angol)', 'https://hyperliquid.gitbook.io/hyperliquid-docs')],
    'btc-forgatokonyvek': [('A CRGG Radar saját számítása a CoinGecko áraiból', 'https://www.coingecko.com/hu')],
    'makronaptar': [('Federal Reserve: az ülések naptára (angol)', 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm')],
    'elso-utalas': [('Kraken: rossz hálózat, hiányzó memo (angol)', 'https://support.kraken.com/articles/crypto-assets-deposit-recovery'), ('MetaMask: hasonló című csalás (angol)', 'https://support.metamask.io/stay-safe/protect-yourself/wallet-and-hardware/address-poisoning-scams')],
    'megbizastipusok': [('Investor.gov: megbízástípusok (angol)', 'https://www.investor.gov/additional-resources/news-alerts/alerts-bulletins/investor-bulletin-understanding-order-types')],
    'csalasfelismero': [('Európai felügyeletek: kriptocsalások és átverések (magyar)', 'https://www.esma.europa.eu/sites/default/files/2026-01/Factsheet_on_crypto_fraud_and_scams_HU.pdf'), ('KiberPajzs', 'https://kiberpajzs.hu/')],
    'adobevallas-lepesrol-lepesre': [('Adóvilág: a 25SZJA bevallás változásai', 'https://adovilag.hu/2026/04/16/a-25szja-bevallas-fobb-valtozasai/'), ('CRGG adókalkulátor: részletes szabályok', 'https://crggradar.hu/ado/')],
}
