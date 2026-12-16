# CRGG Akadémia – a leckék tartalma. Az akademia.py ebből építi az /akademia/ oldalakat.
# Egy lecke: slug, szint (1–3), cím, olvasási idő, „mit tanulsz”, törzsszöveg (HTML), élő blokk a főoldalon,
# továbbolvasás (meglévő oldalak), kapcsolódó szótári fogalmak, és egy 3 kérdéses mini kvíz.
# Kvízkérdés: (kérdés, [válaszok], helyes_index, magyarázat).

SZINTEK = {
    1: ('Alapok', 'kezdő', 'Ha most ismerkedsz a kriptóval: mi a bitcoin, hogyan őrizd biztonságban, hogyan vásárolj szabályosan, és mire figyelj az adózásnál.'),
    2: ('Haladó', 'középhaladó', 'Ha már érted az alapokat: ethereum, altcoinok és stablecoinok, DeFi, piaci ciklusok, ETF-ek, grafikonolvasás és kockázatkezelés.'),
    3: ('Piacolvasás a CRGG adataival', 'haladó', 'A főoldal élő blokkjai lépésről lépésre: tőkeáttétel és likvidációk, open interest és funding, hangulatindex, bálnák, BTC-forgatókönyvek, makronaptár.'),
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
            ('Legfeljebb hány bitcoin létezhet?', ['21 millió', '100 millió', 'Korlátlan, a kereslettől függ'], 0, 'A bitcoin szabályai 21 millióban rögzítik a maximális mennyiséget.'),
            ('Ki bocsátja ki az új bitcoint?', ['Egy központi bank', 'A hálózat, a bányászaton keresztül, előre rögzített szabályok szerint', 'Egy amerikai technológiai cég'], 1, 'Nincs központi kibocsátó: az új bitcoin bányászattal, a szabályok szerint keletkezik.'),
            ('Kell egy egész bitcoint venni, ha bitcoinod akarsz?', ['Igen, csak egészben lehet venni', 'Nem, a bitcoin 100 millió satoshira osztható'], 1, 'A bitcoin osztható, kis összegért is lehet a töredékét venni.'),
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
            ('Miért nehéz meghamisítani egy régi bitcoin-utalást?', ['Mert minden blokk az előzőre hivatkozik, és sok ezer gép őrzi a másolatot', 'Mert egy bank ellenőrzi', 'Mert jelszó védi'], 0, 'A blokkok láncba fűzése és a sok független másolat teszi szinte lehetetlenné a hamisítást.'),
            ('Mit lát bárki a bitcoin-blokkláncon?', ['A címeket és az összegeket, nevek nélkül', 'A tulajdonosok nevét és lakcímét', 'Semmit, minden titkos'], 0, 'A blokklánc nyilvános, de álneves: címeket látsz, neveket nem.'),
            ('Mi a bitcoin-bányászat?', ['Számítási verseny, amelynek győztese a következő blokkot írja, és jutalmat kap', 'Egy bitcoin-tőzsde neve', 'Az utalások visszavonása'], 0, 'A bányászok számítási teljesítménnyel versenyeznek a következő blokk jogáért.'),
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
<p>Saját tárca létrehozásakor kapsz egy 12 vagy 24 szóból álló listát. Ebből bármikor, bármelyik kompatibilis tárcában visszaállítható az összes kulcsod. Vagyis <b>aki ismeri ezt a 12–24 szót, az elviheti a pénzedet</b>.</p>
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
            ('Mi a seed phrase?', ['12–24 szavas helyreállító kód, amellyel a tárca visszaállítható', 'A tőzsdei bejelentkezési jelszó', 'A bitcoin-címed'], 0, 'A seed phrase-ből minden kulcs visszaállítható, ezért aki ismeri, hozzáfér a pénzedhez.'),
            ('Egy „ügyfélszolgálatos” Telegramon elkéri a seed phrase-edet, hogy „feloldja a tárcát”. Mit teszel?', ['Megadom, hiszen segíteni akar', 'Nem adom meg, ez csalás', 'Csak a felét adom meg'], 1, 'Valódi ügyfélszolgálat soha nem kéri el a helyreállító kódot. Aki elkéri, csaló.'),
            ('Mi a fő különbség a tőzsdei és a saját tárca között?', ['Az, hogy ki kezeli a privát kulcsot', 'A tárca színe', 'Nincs különbség'], 0, 'Tőzsdei tárcánál a szolgáltató, saját tárcánál csak te ismered a kulcsot.'),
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
            ('Mit érdemes elsőként ellenőrizni egy kriptoszolgáltatónál?', ['Van-e MiCA-engedélye', 'Hány követője van a közösségi médiában', 'Milyen színű a logója'], 0, 'Az EU-ban csak MiCA-engedélyes szolgáltató működhet jogszerűen.'),
            ('Mit kapcsolj be regisztráció után elsőként?', ['A kétlépcsős azonosítást (2FA)', 'A tőkeáttételes kereskedést', 'A marketing-e-maileket'], 0, 'A 2FA megnehezíti, hogy egy ellopott jelszóval belépjenek a fiókodba.'),
            ('Miért érdemes feljegyezni minden vételt?', ['Mert az adóbevalláshoz kell a beszerzési költség', 'Nem kell, felesleges', 'Mert a tőzsde máskülönben letiltja a fiókot'], 0, 'Az adó a nyereség után jár, ehhez igazolni kell, mennyiért vettél.'),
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
            ('Melyik a csalás egyik jele?', ['Garantált napi 2% hozam', 'MiCA-engedély', 'Nyilvános díjtáblázat'], 0, 'Garantált hozam a kriptóban nem létezik, ez szinte mindig csalás.'),
            ('Valaki azt kéri, telepíts egy távoli elérést adó programot, hogy „segítsen” a kiutalásban. Mit teszel?', ['Telepítem', 'Elutasítom, és megszakítom a kapcsolatot'], 1, 'Távoli eléréssel a csaló a te gépeden, a te nevedben utalhat.'),
            ('Már átvertek. Mi a helyes lépés?', ['Utalok még egy „díjat”, hogy visszakapjam', 'Leállok, szólok a banknak és feljelentést teszek', 'Egy pénzvisszaszerző cégnek fizetek előre'], 1, 'A további utalás csak növeli a kárt. A „pénzvisszaszerzők” között is sok a csaló.'),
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
<li>Az adóalap egy naptári év összesített eredménye. A veszteséget is érdemes bevallani, mert bizonyos feltételekkel a későbbi évek nyereségéből levonható.</li>
<li>A NAV által készített bevallási tervezet a kriptót <b>nem tartalmazza</b>, magadnak kell kiegészítened.</li>
</ul>
<h2>Nyilvántartás</h2>
<p>Minden vételről, eladásról és díjról jegyezd fel a dátumot, az összeget és a forintértéket. A szolgáltatók letölthető kimutatásai jó alapot adnak. Ezekből a <a href="/ado/">CRGG kripto-adókalkulátor</a> ki is számolja az éves adót és a veszteség beszámítását. 2026-tól az uniós DAC8 szabály miatt a szolgáltatók gyűjtik az ügyféladatokat, és jelentik az adóhatóságnak.</p>
<p class="m">Ez a lecke általános tájékoztatás, nem jogi vagy adótanácsadás. A szabályok változhatnak, egyedi helyzetben kérdezd könyvelődet vagy a NAV-ot.</p>''',
        elo=None,
        tovabb=[('Kripto-adókalkulátor', '/ado/'), ('Kripto szabályozás Magyarországon', '/szabalyozas/'), ('Útmutató: kripto adózás Magyarországon', '/utmutato/kripto-adozas-magyarorszagon/')],
        szotar=[('Stablecoin', 'stablecoin'), ('MiCA', 'mica'), ('KYC', 'kyc')],
        kviz=[
            ('Mennyi a személyi jövedelemadó a kriptós nyereségre?', ['15%', '0%', '27%'], 0, 'A kriptóból származó jövedelem után 15% szja jár, szocho nincs.'),
            ('Adóköteles önmagában, ha bitcoint ethereumra cserélsz?', ['Igen', 'Nem'], 1, 'A kripto–kripto csere önmagában nem adóköteles, csak a pénzre váltás vagy a vásárlás.'),
            ('Benne van a kriptojövedelem a NAV bevallási tervezetében?', ['Igen, automatikusan', 'Nem, magadnak kell kiegészítened'], 1, 'A tervezet nem tartalmazza, az éves eredményt neked kell bevallanod.'),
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
            ('Mi az okosszerződés?', ['A blokkláncon futó program, amely feltételek teljesülésekor automatikusan végrehajt valamit', 'Ügyvéd által hitelesített papír', 'A tőzsdei felhasználási feltételek'], 0, 'Az okosszerződés kód a blokkláncon, közvetítő nélkül fut.'),
            ('Mire használják az ethert a hálózaton?', ['Díjfizetésre (gas) és letétként a validátoroknál', 'Semmire, csak gyűjtői érték', 'Csak bányászatra'], 0, 'Az ETH a hálózati díjak fizetőeszköze és a letétes működés alapja.'),
            ('Mikor váltott az ethereum letétes (proof of stake) működésre?', ['2022-ben (The Merge)', '2009-ben', 'Soha'], 0, '2022 szeptemberében, a The Merge nevű frissítéssel.'),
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
            ('Mi a stablecoin?', ['Olyan token, amelynek árfolyama egy hagyományos pénzhez, általában a dollárhoz van kötve', 'Garantáltan emelkedő token', 'A bitcoin régi neve'], 0, 'A stablecoin célja az állandó, jellemzően 1 dolláros árfolyam.'),
            ('Mi történt 2022-ben a TerraUSD stablecoinnal?', ['Elvesztette a dollárkötést, és összeomlott', 'Bitcoinná alakult', 'Az EU betiltotta, de az ára nem változott'], 0, 'A fedezet nélküli, algoritmikus stablecoin napok alatt elvesztette az értéke szinte egészét.'),
            ('Mit jelent az RWA?', ['Valós eszközök (pl. állampapír, arany) tokenizálását', 'Egy bitcoin-tárcatípust', 'Egy tőkeáttételes terméket'], 0, 'Real-world assets: hagyományos eszközök blokkláncon.'),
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
            ('Ki működteti a DeFi-szolgáltatásokat?', ['Okosszerződések a blokkláncon', 'Egy központi bank', 'A Magyar Posta'], 0, 'A DeFi lényege, hogy kód működteti, nem egy intézmény.'),
            ('Miért kell a kriptós kölcsönhöz a kölcsönnél nagyobb értékű fedezet?', ['Mert a fedezet ára ingadozik, és a rendszer így védi a hitelezőket', 'Mert így szép', 'Nem kell'], 0, 'A túlfedezettség véd a fedezet árának esése ellen.'),
            ('Melyik valódi DeFi-kockázat?', ['Hiba az okosszerződés kódjában', 'Az állami betétbiztosítás', 'A túl alacsony díjak'], 0, 'Programhiba vagy feltörés miatt a pénz elveszhet, és nincs betétbiztosítás.'),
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
            ('Mi történik a felezéskor?', ['Feleződik a bányászok blokkonkénti jutalma', 'Feleződik a bitcoin ára', 'Feleződik a tranzakciós díj'], 0, 'A felezés az új bitcoin keletkezésének ütemét csökkenti.'),
            ('Mikor volt a legutóbbi felezés?', ['2024-ben', '2020-ban', '2026-ban'], 0, '2024 áprilisában, azóta 3,125 BTC a blokkjutalom.'),
            ('Mit jelent, ha nő a bitcoin-dominancia?', ['A bitcoin aránya nő a teljes kriptopiacon belül', 'Biztosan emelkedni fog a bitcoin ára', 'Csökken a bitcoin kínálata'], 0, 'A dominancia arány, nem árirány: esés közben is nőhet.'),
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
            ('Mit jelent a nettó beáramlás egy bitcoin ETF-nél?', ['Több pénz érkezett az alapokba, mint amennyi távozott', 'Az ETF-ek bitcoint adtak el', 'Csökkent a bitcoin ára'], 0, 'A beáramlás jellemzően bitcoin-vásárlással jár, vagyis keresletet jelent.'),
            ('Mikor indultak a spot bitcoin ETF-ek az Egyesült Államokban?', ['2024 januárjában', '2017-ben', '2026-ban'], 0, '2024 januárjában engedélyezték őket.'),
            ('Egy nagy beáramlási nap után biztosan emelkedik az ár?', ['Igen, mindig', 'Nem, az árra sok más is hat'], 1, 'Egy nap nem trend, és az árat sok más tényező is mozgatja.'),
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
            ('Mi a támasz?', ['Árszint, ahol korábban a vevők megállították az esést', 'A tőzsde ügyfélszolgálata', 'A legmagasabb valaha mért ár'], 0, 'A támasz az a sáv, ahol eddig megjelent a vételi érdeklődés.'),
            ('Mit mutat a 7 napos mozgóátlag?', ['Az elmúlt 7 nap átlagárát, naponta újraszámolva', 'A 7 nap múlva várható árat', 'A 7 legnagyobb vásárlót'], 0, 'A mozgóátlag a múltbeli árak átlaga, nem előrejelzés.'),
            ('Mit jelent a logaritmikus skála?', ['Az azonos százalékos változás ugyanakkora távolság', 'Csak az emelkedéseket mutatja', 'Az árat forintban mutatja'], 0, 'Log skálán a tízszeres növekedés mindig ugyanakkora lépés.'),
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
        elo=None,
        tovabb=[('Mennyit tudsz? Kvíz', '/kviz/')],
        szotar=[('FOMO', 'fomo'), ('HODL', 'hodl'), ('Tőkeáttétel', 'tokeattetel'), ('DCA', 'dca'), ('Volatilitás', 'volatilitas')],
        kviz=[
            ('Mi a DCA?', ['Rendszeres, fix összegű vásárlás az aktuális ártól függetlenül', 'Tőkeáttételes kereskedés', 'Egy stablecoin neve'], 0, 'Fix összeg, rendszeres időközönként.'),
            ('Véd a DCA a veszteség ellen?', ['Igen, teljesen', 'Nem, tartós esésnél ezzel is lehet veszíteni'], 1, 'A DCA a belépési árat simítja, a kockázatot nem szünteti meg.'),
            ('Mi legyen meg, mielőtt kriptót veszel?', ['Vésztartalék', 'Tőkeáttételes számla', 'Legalább 10 különböző altcoin'], 0, 'Vésztartalék nélkül esés közben kényszerülhetsz eladni.'),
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
            ('10-szeres tőkeáttétellel long pozíciód van, az ár 5%-ot esik. Mi történik a letéteddel?', ['Kb. 50%-ot veszít', 'Kb. 5%-ot veszít', 'Nem változik'], 0, 'A tőkeáttétel megszorozza a mozgást: 5% × 10 = 50% a letéten.'),
            ('Mi a likvidáció?', ['Amikor a tőzsde kényszerrel lezárja a vesztes, áttételes pozíciót', 'Amikor pénzt teszel a tőzsdére', 'Egy stablecoin kibocsátása'], 0, 'A letét elfogyásakor a tőzsde zárja a pozíciót, a letét elvész.'),
            ('Egy órán belül nagyon sok long likvidálódott. Mire utal ez?', ['Az esést kényszereladások gyorsították', 'Az árfolyam biztosan emelkedni fog', 'A shortosok veszítettek'], 0, 'A kiütött longok kényszereladásai tovább lökik lefelé az árat.'),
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
<li><b>Pozitív funding:</b> a longok fizetnek a shortoknak. A long oldal túlsúlyban van, a vevők hajlandók felárat fizetni.</li>
<li><b>Negatív funding:</b> a shortok fizetnek a longoknak. Az esésre fogadók vannak többen.</li>
</ul>
<p>A tőzsdék jellemzően néhány óránként (a Hyperliquid óránként) számolják el. A kis pozitív funding nyugodt piacon megszokott. A <b>szélsőséges</b> érték azt jelzi, hogy az egyik oldal túlzsúfolt, és ha az ár ellenük fordul, a kényszerzárások felerősíthetik a mozgást.</p>
<p>Egyik szám sem jóslat. Azt mutatják meg, mennyire „feszült” a piac, nem azt, hogy merre pattan.</p>''',
        elo=('A főoldal Tőkeáttétel blokkjában látod a mostani open interestet és a finanszírozási rátát.', '/#tokeattetel', 'Open interest és funding'),
        tovabb=[('Útmutató: tőkeáttétel és likvidáció', '/utmutato/tokeattetel-es-likvidacio/')],
        szotar=[('Long és short', 'long-short'), ('Likvidáció', 'likvidacio'), ('Open interest', 'open-interest'), ('Funding', 'funding-rata'), ('Perpetual', 'perpetual')],
        kviz=[
            ('Pozitív a funding. Ki fizet kinek?', ['A longok fizetnek a shortoknak', 'A shortok fizetnek a longoknak', 'A tőzsde fizet mindenkinek'], 0, 'Pozitív fundingnál a long oldal fizet, mert túlsúlyban van.'),
            ('Az open interest nő, miközben az ár esik. Mire utal ez leggyakrabban?', ['Új pozíciók, gyakran shortok nyílnak az esés közben', 'Mindenki zárja a pozícióját', 'Csökken a tőkeáttétel'], 0, 'Növekvő OI új pozíciókat jelent; esés közben ez gyakran új shortokat.'),
            ('Mit mér az open interest?', ['A nyitott határidős pozíciók összértékét', 'A bitcoin kínálatát', 'Az ETF-ek beáramlását'], 0, 'Az OI a piacon lévő nyitott pozíciók összértéke.'),
        ]),
    dict(
        slug='felelem-es-kapzsisag-index', szint=3, cim='Félelem és kapzsiság index: mit mutat, és mit nem', perc=2,
        tanulsz=['miből áll össze a hangulatindex', 'hogyan olvasd a 0–100-as skálát', 'miért nem időzítő eszköz'],
        torzs='''
<p>A félelem és kapzsiság index egyetlen számba sűríti a kriptopiac hangulatát egy 0-tól 100-ig terjedő skálán. A CRGG főoldala az alternative.me naponta frissülő indexét mutatja.</p>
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
            ('Mit jelent a 10-es érték a félelem és kapzsiság indexen?', ['Rendkívüli félelmet', 'Rendkívüli kapzsiságot', 'Semleges hangulatot'], 0, 'A skála alja a félelem, a teteje a kapzsiság.'),
            ('Ha az index rendkívüli félelmet mutat, biztosan emelkedni fog az ár?', ['Igen', 'Nem, a hangulat hetekig is szélsőséges maradhat'], 1, 'Az index a hangulatot méri, nem jelzi előre a fordulót.'),
            ('Melyik szerepel az index összetevői között?', ['Az árfolyam-ingadozás', 'A forint–euró árfolyam', 'A bányászok száma'], 0, 'Az ingadozás, a forgalom, a közösségi média, a dominancia és a keresések adják.'),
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
            ('Miért láthatók a bálnák pozíciói a Hyperliquiden?', ['Mert láncon futó tőzsde, a pozíciók nyilvánosak a blokkláncon', 'Mert a bálnák bejelentik őket', 'Mert a CRGG becsli őket'], 0, 'A Hyperliquid adatai a blokkláncon bárki számára elérhetők.'),
            ('Egy bálna nagy short pozíciót tart a Hyperliquiden. Mit jelent ez biztosan?', ['Esésre számít, és máshol nincs bitcoinja', 'Semmit biztosan: lehet fedezeti ügylet is', 'Az ár biztosan esni fog'], 1, 'A short lehet fedezet egy máshol tartott állományra.'),
            ('Mit mutat az „Okos pénz vs. tömeg” grafikon?', ['A tárcacsoportok nettó long vagy short irányát pozícióméret szerint', 'A bitcoin jövőbeli árát', 'A tőzsdék díjait'], 0, 'A csoportok pozícióméret szerinti nettó irányát.'),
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
            ('Mire épülnek a CRGG BTC-forgatókönyvek szintjei?', ['A bitcoin elmúlt 30 napos árára (mélypontok, átlag, csúcsok)', 'Egy titkos jóslatra', 'A bálnák bejelentéseire'], 0, 'Naponta a 30 napos árfolyamból számoljuk őket.'),
            ('Az ár egy pillanatra a támasz alá szúr, de felette zár. Mit mutat ez?', ['A támasz egyelőre tartott, a zárás számít', 'A támasz biztosan elesett', 'Semmit, a záróár nem számít'], 0, 'Egy szint áttörését a záróár erősíti meg, nem egy pillanatnyi kilengés.'),
            ('Vételi jelzés-e, ha az ár a „Pattanás” tartományba ér?', ['Igen', 'Nem, a szintek ellenőrzőpontok, nem jelzések'], 1, 'A forgatókönyvek figyelési pontok, nem kereskedési jelek.'),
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
            ('Évente hányszor dönt a Fed a kamatról?', ['Nyolcszor', 'Egyszer', 'Minden héten'], 0, 'A Fed kamatdöntő bizottsága évente nyolc ülést tart.'),
            ('Mire reagál leginkább a piac egy adatközlésnél?', ['A várttól való eltérésre (meglepetésre)', 'Az előző havi számra', 'Az adat közlésének helyére'], 0, 'A várt érték már be van árazva, a meglepetés mozgat.'),
            ('A vártnál magasabb infláció általában mit jelent a kamatokra?', ['Nő az esély a magasabb kamatra', 'Biztosan csökken a kamat', 'Semmit'], 0, 'Magas inflációnál a jegybank hajlamosabb magasan tartani a kamatot.'),
        ]),
]
