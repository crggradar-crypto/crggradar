# CRGG Radar – altcoin-bemutatók tartalma.
# Ebből készülnek a /altcoinok/ oldalak (python3 eszkozok/altcoin.py), és ebből posztol a Telegram-csatornára
# hetente kétszer (kedden és pénteken) az eszkozok/telegram_altcoin.py, ebben a sorrendben, körbeforogva.
# Új coin: a lista végére írd be, futtasd a generátort, és commitold az altcoinok/ mappát.
# Csak tartósan igaz tényeket írj ide; az árat, a helyezést és a változást a poszt mindig frissen kéri le.
#
# mezők: slug, cg (CoinGecko-azonosító), nev, jel, indulas, alapito, kategoria, rovid (1 mondat),
#        mire, hogyan (bekezdések), erossegek, kockazatok (listák), erdekesseg

ALTCOINOK = [
    dict(slug='solana', cg='solana', nev='Solana', jel='SOL', indulas='2020', alapito='Anatoly Yakovenko (Solana Labs)',
         kategoria='Okosszerződés-platform (1. rétegű blokklánc)',
         rovid='Nagyon gyors és olcsó blokklánc, amelyen tőzsdék, játékok, NFT-k és mémcoinok futnak.',
         mire='A Solana az Ethereum egyik fő vetélytársa: alkalmazásokat (decentralizált tőzsdéket, kölcsönzést, játékokat) lehet rá építeni. '
              'Egy tranzakció általában a másodperc töredéke alatt lefut, és jellemzően egy centnél is kevesebbe kerül, ezért kedvelt a sok apró ügyletnél.',
         hogyan='A hálózatot a SOL-t lekötő (stakelő) validátorok működtetik (proof of stake). Egy saját „óra”, a proof of history segít sorba rakni a tranzakciókat, '
                'így nem kell minden lépésnél egyeztetni, és a gépek párhuzamosan dolgozhatnak.',
         erossegek=['Gyors és olcsó, ezért sok felhasználót vonz', 'Nagy, élénk ökoszisztéma (tőzsdék, tárcák, mémcoinok)', 'Erős fejlesztői közösség és befektetői háttér'],
         kockazatok=['2021–2022-ben többször leállt a hálózat', 'A validátorokhoz erős, drága gép kell, ami a decentralizáltság rovására mehet',
                     'A mémcoin-őrület miatt sok a csalás és a gyors bukás az ökoszisztémában'],
         erdekesseg='A Solana nevét egy kaliforniai tengerparti kisváros, Solana Beach adta, ahol az alapítók szörföztek.'),
    dict(slug='xrp', cg='ripple', nev='XRP', jel='XRP', indulas='2012', alapito='Chris Larsen, Jed McCaleb, David Schwartz (Ripple)',
         kategoria='Fizetési és átutalási hálózat',
         rovid='Nemzetközi pénzátutalásra tervezett token, amely néhány másodperc alatt, filléres díjjal ér célba.',
         mire='Az XRP célja, hogy bankok és pénzküldő cégek gyorsan és olcsón tudjanak pénzt mozgatni országok között, a több napig tartó hagyományos banki utalás helyett. '
              'A mögötte álló Ripple cég fizetési szolgáltatásokat épít rá.',
         hogyan='Az XRP Ledger nem bányászattal és nem lekötéssel működik: megbízható szerverek listája (validátorok) néhány másodpercenként megállapodik a tranzakciók sorrendjéről. '
                'Mind a 100 milliárd XRP az induláskor jött létre, új nem keletkezik.',
         erossegek=['3–5 másodperces utalás, nagyon alacsony díj', 'Régóta működő, kiforrott hálózat', 'Ismert név, nagy és lelkes közösség'],
         kockazatok=['A Ripple cég nagy mennyiségű XRP-t tart, és rendszeresen értékesít belőle', 'Kevesebb alkalmazás épül rá, mint az okosszerződés-platformokra',
                     'Évekig tartó jogvita volt az amerikai felügyelettel (SEC), ami jól mutatja a szabályozási kockázatot'],
         erdekesseg='A Ripple céget 2012-ben még OpenCoin néven alapították, csak később kapta mai nevét.'),
    dict(slug='chainlink', cg='chainlink', nev='Chainlink', jel='LINK', indulas='2017 (főhálózat: 2019)', alapito='Sergey Nazarov',
         kategoria='Orákulum-hálózat (adatszolgáltatás blokkláncoknak)',
         rovid='Valós világbeli adatokat (például árfolyamokat) juttat el megbízhatóan a blokkláncokra.',
         mire='Egy okosszerződés magától nem tudja, mennyi most a bitcoin ára vagy ki nyert egy meccsen. A Chainlink ezt a hiányt pótolja: sok független adatszolgáltató '
              'gyűjti és ellenőrzi az adatot, majd beírja a blokkláncra. A legtöbb nagy kölcsönző- és tőzsdealkalmazás ebből veszi az árakat.',
         hogyan='A csomópontok (node-ok) üzemeltetői LINK-ben kapnak díjat a munkájukért. Mivel sok forrásból dolgoznak, egy hibás vagy csaló forrás nem tudja elrontani a végeredményt. '
                'A CCIP nevű szolgáltatással különböző blokkláncok közötti üzenetküldést és átutalást is kínál.',
         erossegek=['Gyakorlatilag iparági szabvány az árfolyamadatoknál', 'Sok blokkláncon jelen van', 'Pénzügyi intézmények is tesztelik'],
         kockazatok=['A LINK árfolyama nem mindig követi a hálózat valódi használatát', 'A tokenek jelentős része a csapatnál és a cégnél van',
                     'Erősödnek a versenytársak (pl. Pyth)'],
         erdekesseg='Az „orákulum” szó itt nem jóslást jelent, hanem adatforrást, amelyben a blokklánc megbízhat.'),
    dict(slug='toncoin', cg='the-open-network', nev='Toncoin', jel='TON', indulas='2018 (Telegram), 2020 óta közösségi', alapito='Nyikolaj és Pavel Durov (Telegram), majd a TON közösség',
         kategoria='Okosszerződés-platform, Telegrambe építve',
         rovid='A Telegram köré épült blokklánc: tárca, fizetés és miniappok közvetlenül a csevegőalkalmazásban.',
         mire='A TON-nal a Telegram felhasználói az alkalmazáson belül küldhetnek pénzt, fizethetnek, és használhatnak miniappokat (játékokat, boltokat). '
              'A Telegram beépített tárcája és a hirdetési rendszere is a TON-t használja.',
         hogyan='Lekötéses (proof of stake) blokklánc, amely sok kisebb láncra (shardra) tudja szétosztani a forgalmat, így nagy terhelést is elbír.',
         erossegek=['Közvetlen hozzáférés a Telegram százmilliós felhasználói köréhez', 'Gyors, olcsó tranzakciók', 'Egyszerű belépés kezdőknek a Telegram tárcán keresztül'],
         kockazatok=['Erősen függ a Telegramtól és annak jogi helyzetétől', 'A tokenek jelentős része kevés tárcában van',
                     'A miniapp-játékok körül sok a rövid életű hype és a csalás'],
         erdekesseg='A Telegram 2020-ban az amerikai felügyelet nyomására kiszállt a projektből, de a nyílt forráskódot a közösség továbbvitte, és később a Telegram is visszatért mellé.'),
    dict(slug='hyperliquid', cg='hyperliquid', nev='Hyperliquid', jel='HYPE', indulas='2024 (token)', alapito='Jeff Yan',
         kategoria='Decentralizált határidős tőzsde saját blokklánccal',
         rovid='Saját blokkláncon futó decentralizált tőzsde, ahol tőkeáttétellel lehet longolni és shortolni.',
         mire='A Hyperliquid olyan, mint egy nagy kriptotőzsde határidős része, csak nincs mögötte egy cég, amelyre rá kell bízni a pénzt: a felhasználó a saját tárcájából kereskedik. '
              'A CRGG Radar bálnariasztásai is innen figyelik a nagy pozíciókat, mert itt minden pozíció nyilvános.',
         hogyan='Saját, erre optimalizált blokklánca van (HyperBFT konszenzus), így a megbízások gyorsan teljesülnek. A tőzsde díjbevételének nagy részéből HYPE-ot vásárol vissza a piacról.',
         erossegek=['Hatalmas forgalom, a decentralizált határidős tőzsdék között piacvezető', 'Kockázati tőke nélkül indult, a tokenek nagy részét a felhasználók kapták',
                    'Átlátható: minden pozíció és likvidáció nyilvános'],
         kockazatok=['Kevés validátor, és a csapat egy vitás esetben (2025, JELLY) beavatkozott, ami a decentralizáltságot kérdőjelezi meg',
                     'A tőkeáttétel miatt a felhasználók gyorsan elveszíthetik a pénzüket', 'Szabályozási kockázat a határidős kereskedés miatt'],
         erdekesseg='A HYPE 2024 novemberi indulásakor a tokenek közel harmadát ingyen kapták meg a korábbi felhasználók, ez az egyik legnagyobb airdrop volt.'),
    dict(slug='cardano', cg='cardano', nev='Cardano', jel='ADA', indulas='2017', alapito='Charles Hoskinson (az Ethereum egyik társalapítója)',
         kategoria='Okosszerződés-platform (1. rétegű blokklánc)',
         rovid='Tudományos alapokon, lassan és alaposan fejlesztett blokklánc.',
         mire='A Cardano is alkalmazásokat futtat, mint az Ethereum, de a fejlesztésnél a lektorált kutatásokra és a matematikai ellenőrizhetőségre helyezi a hangsúlyt. '
              'Fejlődő országokban digitális azonosítási és oktatási projektekben is kipróbálták.',
         hogyan='Lekötéses (proof of stake) blokklánc, az Ouroboros nevű protokollal. Az ADA-tulajdonosok a saját tárcájukból, zárolás nélkül delegálhatnak egy validátorhoz, és hozamot kapnak.',
         erossegek=['Alapos, kutatásalapú fejlesztés', 'Egyszerű és biztonságos lekötés, zárolás nélkül', 'Nagy, hűséges közösség, közösségi irányítás'],
         kockazatok=['Lassan fejlődik, kevesebb alkalmazás és kevesebb pénz van rajta, mint a versenytársakon', 'Sok ígéret, amelynek a megvalósulása évekig csúszott',
                     'Erős függés az alapító személyétől'],
         erdekesseg='A legkisebb egysége a lovelace, Ada Lovelace-ről, a világ első programozójának tartott matematikusról. Maximum 45 milliárd ADA lehet.'),
    dict(slug='stellar', cg='stellar', nev='Stellar', jel='XLM', indulas='2014', alapito='Jed McCaleb és Joyce Kim (Stellar Development Foundation)',
         kategoria='Fizetési hálózat, stablecoinok és tokenizált eszközök',
         rovid='Olcsó, gyors pénzküldő hálózat, amelyen dollár-stablecoinok és tokenizált eszközök is mozognak.',
         mire='A Stellar célja, hogy bárki olcsón küldhessen pénzt bárhova, akár bankszámla nélkül is. Rajta fut például a USDC stablecoin egy változata, '
              'és pénzküldő cégekkel (pl. MoneyGram) is együttműködött, hogy a kripto és a készpénz között át lehessen váltani.',
         hogyan='A Stellar Consensus Protocol nem bányászik és nem köt le: a csomópontok maguk választják meg, kiben bíznak, és ezekből a „bizalmi körökből” születik meg a megegyezés. '
                'Egy tranzakció pár másodperc, a díja a cent töredéke.',
         erossegek=['Nagyon olcsó és gyors utalás', 'Valódi pénzügyi szereplők használják', 'Nonprofit alapítvány fejleszti'],
         kockazatok=['Az alapítvány nagy mennyiségű XLM-et tart', 'Erős verseny a fizetési piacon (XRP, stablecoinok más láncokon)',
                     'Kevés hétköznapi alkalmazás épül rá'],
         erdekesseg='Az egyik alapító, Jed McCaleb korábban az XRP-t is társalapította, és az egykor legnagyobb bitcointőzsdét, a Mt. Goxot is ő hozta létre.'),
    dict(slug='avalanche', cg='avalanche-2', nev='Avalanche', jel='AVAX', indulas='2020', alapito='Emin Gün Sirer (Ava Labs)',
         kategoria='Okosszerződés-platform, saját láncokkal',
         rovid='Gyors blokklánc, amelyen cégek és projektek saját, testre szabott láncot is indíthatnak.',
         mire='Az Avalanche-on az Ethereumhoz hasonló alkalmazások futnak (a fő lánca Ethereum-kompatibilis), de a különlegessége, hogy bárki indíthat rajta saját blokkláncot. '
              'Ezt játékcégek és pénzintézetek is kihasználják, például tokenizált befektetési alapokhoz.',
         hogyan='Lekötéses (proof of stake) hálózat, ahol a validátorok véletlenszerűen kérdezgetik egymást, amíg meg nem egyeznek; így a tranzakció általában 1–2 másodperc alatt végleges. '
                'Legfeljebb 720 millió AVAX létezhet, a díjak egy részét elégetik.',
         erossegek=['Gyors véglegesség', 'Saját láncok indíthatók (intézményeknek vonzó)', 'Ethereum-kompatibilis, könnyű rá átköltözni'],
         kockazatok=['Erős verseny a többi gyors lánccal', 'A saját láncok szétaprózhatják a forgalmat és a figyelmet', 'Nagy tokenfeloldások voltak a múltban'],
         erdekesseg='A konszenzusa egy pletyka terjedéséhez hasonlít: mindenki megkérdez néhány véletlen társat, és a többség véleménye „lavinaszerűen” elterjed. Innen a név.'),
    dict(slug='dogecoin', cg='dogecoin', nev='Dogecoin', jel='DOGE', indulas='2013', alapito='Billy Markus és Jackson Palmer',
         kategoria='Mémcoin, fizetési kriptovaluta',
         rovid='Viccnek indult kutyás mémcoin, amelyből az egyik legismertebb kriptovaluta lett.',
         mire='A Dogecoint két programozó viccből készítette a népszerű shiba inu kutyás mém alapján. Ma borravalóra, apró fizetésekre és főleg spekulációra használják; '
              'az árfolyamát erősen mozgatja a közösségi média és egy-egy híresség, például Elon Musk megszólalása.',
         hogyan='Bányászattal (proof of work) működik, mint a bitcoin, de más algoritmussal (Scrypt), és a Litecoinnal közösen bányásszák. '
                'Nincs felső határa: minden évben nagyjából 5 milliárd új DOGE keletkezik.',
         erossegek=['Hatalmas ismertség és közösség', 'Régóta, megbízhatóan működő hálózat', 'Olcsó, gyors utalás'],
         kockazatok=['Nincs mögötte komoly fejlesztés vagy alkalmazás, az ára főleg hangulatfüggő', 'Végtelen kínálat, folyamatos infláció',
                     'Egy-egy híresség szavára nagyot eshet vagy nőhet'],
         erdekesseg='A Dogecoin-közösség 2014-ben a jamaicai bobcsapat téli olimpiai kiutazását is finanszírozta.'),
    dict(slug='litecoin', cg='litecoin', nev='Litecoin', jel='LTC', indulas='2011', alapito='Charlie Lee (volt Google-mérnök)',
         kategoria='Fizetési kriptovaluta',
         rovid='A bitcoin egyik legrégebbi „kistestvére”: gyorsabb blokkokkal, olcsóbb utalással.',
         mire='A Litecoint a bitcoin kódjából készítették, hogy gyorsabb és olcsóbb legyen a mindennapi fizetéshez. Gyakran nevezik a bitcoin „ezüstjének”, ha a bitcoin az arany. '
              'Új funkciókat (pl. SegWit, Lightning) gyakran itt próbáltak ki először.',
         hogyan='Bányászattal (proof of work) működik, 2,5 percenként jön egy új blokk (a bitcoinnál 10 perc). Legfeljebb 84 millió LTC lehet, és négyévente feleződik a bányászjutalom. '
                '2022 óta van egy választható, a tranzakciókat elrejtő funkciója (MWEB).',
         erossegek=['Több mint egy évtizede megbízhatóan működik', 'Fix kínálat, mint a bitcoinnál', 'Sok tőzsdén és fizetési szolgáltatónál elérhető'],
         kockazatok=['Kevés új fejlesztés, gyenge „történet” a piacon', 'A bitcoin és a stablecoinok elveszik a fizetési szerepét',
                     'A rejtett tranzakciós funkció miatt egyes tőzsdék korlátozták'],
         erdekesseg='Az alapító, Charlie Lee 2017 decemberében, közel a csúcson eladta szinte az összes litecoinját, hogy elkerülje az összeférhetetlenséget.'),
    dict(slug='bnb', cg='binancecoin', nev='BNB', jel='BNB', indulas='2017', alapito='Binance (Changpeng Zhao)',
         kategoria='Tőzsdei token és okosszerződés-platform',
         rovid='A Binance tőzsde tokenje, amely egy olcsó, népszerű blokklánc (BNB Chain) üzemanyaga is.',
         mire='A BNB-vel kedvezményesen lehet díjat fizetni a Binance-en, és ezzel lehet részt venni új tokenek indulásában. Emellett a BNB Smart Chain üzemanyaga: '
              'ezen a láncon fut sok decentralizált tőzsde és játék, mert olcsóbb, mint az Ethereum.',
         hogyan='A BNB Chain lekötéses (proof of stake) hálózat, viszonylag kevés validátorral. Negyedévente egy előre rögzített szabály szerint BNB-t égetnek el, '
                'így a kínálat fokozatosan csökken.',
         erossegek=['A világ legnagyobb kriptotőzsdéje áll mögötte', 'Olcsó, sokat használt blokklánc', 'Rendszeres tokenégetés'],
         kockazatok=['Erősen függ a Binance-től és annak szabályozási ügyeitől', 'Kevés validátor, ezért centralizáltabb',
                     'A láncon sok a gyenge minőségű vagy csaló token'],
         erdekesseg='A BNB eredetileg „Binance Coin” volt, és az Ethereumon indult ERC-20 tokenként, csak később költözött saját láncra.'),
    dict(slug='sui', cg='sui', nev='Sui', jel='SUI', indulas='2023', alapito='Mysten Labs (a Meta egykori Diem-csapatának tagjai)',
         kategoria='Okosszerződés-platform (1. rétegű blokklánc)',
         rovid='Új generációs, gyors blokklánc, amelyet a Facebook egykori kriptoprojektjének fejlesztői építettek.',
         mire='A Sui játékokhoz, kereskedéshez és fogyasztói alkalmazásokhoz készült, ahol sok felhasználó egyszerre, gyorsan akar tranzakciót indítani. '
              'Egyszerűbb belépést is kínál, például Google-fiókkal létrehozható tárcát.',
         hogyan='A Move nevű programozási nyelvet használja, és minden eszközt külön „objektumként” kezel. Az egymástól független tranzakciók így párhuzamosan, '
                'egyeztetés nélkül futhatnak, ami nagyon gyorssá teszi.',
         erossegek=['Nagyon gyors, alacsony díjak', 'Erős technikai csapat és tőke', 'Könnyű belépés kezdőknek'],
         kockazatok=['Fiatal hálózat, rövid múlttal', 'Folyamatos tokenfeloldások növelik a kínálatot',
                     '2025-ben egy rajta futó tőzsde (Cetus) feltörése után a validátorok befagyasztották a lopott pénzt, ami vitát indított a decentralizáltságról'],
         erdekesseg='A Move nyelvet eredetileg a Facebook (Meta) Libra/Diem nevű, végül leállított digitálispénz-projektjéhez fejlesztették.'),
    dict(slug='polkadot', cg='polkadot', nev='Polkadot', jel='DOT', indulas='2020', alapito='Gavin Wood (az Ethereum egyik társalapítója)',
         kategoria='Több blokkláncot összekötő hálózat',
         rovid='Olyan hálózat, amely sok különálló blokkláncot köt össze, és közös biztonságot ad nekik.',
         mire='A Polkadot ötlete, hogy ne egyetlen lánc csináljon mindent, hanem sok, egy-egy feladatra szabott lánc (parachain) működjön együtt, és üzenhessenek egymásnak. '
              'A DOT-tal lehet részt venni a hálózat irányításában és biztonságában.',
         hogyan='Van egy központi lánc (relay chain), amelyet a DOT-ot lekötő validátorok védenek, és ez a biztonság az összes hozzá kapcsolódó láncra kiterjed. '
                'A változtatásokról a tokentulajdonosok szavaznak a láncon.',
         erossegek=['Elismert alapító és erős technológia', 'Közös biztonság a kapcsolódó láncoknak', 'Fejlett, láncon belüli közösségi irányítás'],
         kockazatok=['Bonyolult, nehezen érthető felépítés', 'Kevesebb felhasználó és alkalmazás, mint amire számítottak',
                     'Az Ethereum második rétegű hálózatai sok hasonló igényt kiszolgálnak'],
         erdekesseg='Gavin Wood írta az Ethereum műszaki leírását (yellow paper) és ő javasolta a Solidity programozási nyelvet, mielőtt a Polkadotot elindította.'),
    dict(slug='near', cg='near', nev='NEAR Protocol', jel='NEAR', indulas='2020', alapito='Illia Polosukhin és Alexander Skidanov',
         kategoria='Okosszerződés-platform, mesterséges intelligenciára fókuszálva',
         rovid='Felhasználóbarát blokklánc, amely egyre inkább az MI-alkalmazásokra és MI-ügynökökre szakosodik.',
         mire='A NEAR célja, hogy a blokkláncot a hétköznapi felhasználók is könnyen használják: hosszú kódok helyett olvasható fióknevek vannak (pl. gabor.near). '
              'Az utóbbi években főleg a mesterséges intelligencia és a blokklánc összekapcsolására épít.',
         hogyan='Lekötéses (proof of stake) hálózat, amely a forgalmat sok részre (shardra) osztja, így a kapacitása a használattal együtt növelhető.',
         erossegek=['Kényelmes fióknevek, kezdőbarát használat', 'Jól skálázható felépítés', 'Erős MI-háttérrel rendelkező alapítók'],
         kockazatok=['Erős verseny a gyors láncok között', 'Az MI-téma körül sok a túlzott várakozás', 'Kisebb ökoszisztéma, mint a legnagyobbaké'],
         erdekesseg='Az egyik alapító, Illia Polosukhin társszerzője annak a 2017-es tudományos cikknek („Attention Is All You Need”), amelyre a mai MI-modellek, köztük a nagy nyelvi modellek épülnek.'),
    dict(slug='tron', cg='tron', nev='TRON', jel='TRX', indulas='2017', alapito='Justin Sun',
         kategoria='Okosszerződés-platform, stablecoin-utalások',
         rovid='Olcsó blokklánc, amelyen a világ USDT-utalásainak nagy része zajlik.',
         mire='A TRON-t ma leginkább a Tether (USDT) stablecoin mozgatására használják: sokan ezen küldenek dollárt olcsón és gyorsan, főleg Ázsiában, Afrikában és Latin-Amerikában. '
              'A TRX a hálózat díjainak és erőforrásainak fizetésére szolgál.',
         hogyan='Delegált lekötéses (DPoS) rendszer: a TRX-tulajdonosok szavazatai alapján 27 „szuper képviselő” állítja elő a blokkokat. '
                'TRX lekötésével „energiát” lehet szerezni, amellyel díj nélkül is lehet utalni.',
         erossegek=['Óriási valós stablecoin-forgalom', 'Nagyon olcsó utalás', 'Sok tőzsdén támogatott'],
         kockazatok=['Kevés blokkelőállító, ezért erősen centralizált', 'Erősen kötődik az alapító személyéhez és ügyeihez',
                     'A csalók is gyakran használják, ezért a hatóságok kiemelten figyelik'],
         erdekesseg='A TRON 2018-ban megvásárolta a BitTorrentet, a népszerű fájlmegosztó program cégét.'),
    dict(slug='aave', cg='aave', nev='Aave', jel='AAVE', indulas='2017 (ETHLend), 2020 (AAVE token)', alapito='Stani Kulechov',
         kategoria='Decentralizált kölcsönzés (DeFi)',
         rovid='A legnagyobb decentralizált „bank”: kriptót lehet benne betétbe tenni hozamért, vagy fedezet mellett kölcsönt felvenni.',
         mire='Az Aave-ben bank nélkül lehet kamatot kapni a betett kriptóra, vagy kölcsönt felvenni úgy, hogy fedezetként kriptót teszünk le. '
              'Az AAVE token a protokoll irányítására szolgál, a tulajdonosai szavaznak a szabályokról.',
         hogyan='Okosszerződések kezelik a pénzt több blokkláncon. Ha a fedezet értéke túl alacsonyra esik, a rendszer automatikusan eladja (likvidálja), hogy a kölcsön megtérüljön. '
                'Itt találták fel a „flash loant”: fedezet nélküli kölcsönt, amelyet ugyanabban a tranzakcióban vissza is kell fizetni.',
         erossegek=['A legnagyobb és egyik legrégebbi kölcsönző protokoll', 'Sok blokkláncon működik', 'Évek óta komolyabb feltörés nélkül fut'],
         kockazatok=['Okosszerződés-kockázat: egy hiba nagy veszteséget okozhat', 'Nagy piaci eséskor tömeges likvidációk jöhetnek',
                     'Szabályozási kockázat a hitelezés miatt'],
         erdekesseg='Az „aave” finnül szellemet jelent: arra utal, hogy a protokoll átlátható, és a háttérben, láthatatlanul dolgozik.'),
]
