# CRGG Radar – Biztonsági központ (/biztonsag/): csalások, biztonságtechnikai rések, gyorsteszt, teendők.
# Futtatás a tároló gyökeréből:  python3 eszkozok/biztonsag.py
# Kézzel szerkeszthető tartalom, a reggeli frissítés nem írja felül. A közös menüt közzétételkor az utofeldolgozas.py teszi rá.
# A heti Telegram-tippek (eszkozok/telegram_biztonsag.py) a TIPPEK listából jönnek.
import html, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altcoin import fej, minta  # noqa: E402  (ugyanaz a fej és stílus)

GYOKER = sys.argv[1] if __name__ == '__main__' and len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ALAP = 'https://crggradar.hu'
e = html.escape

# (cím, hogyan csinálják, hogyan védekezz)
CSALASOK = [
    ('Hamis admin vagy ügyfélszolgálat', 'Feltettél egy kérdést egy csoportban, és pár percen belül „segítő” ír privátban. Egy „ellenőrző” oldalra küld, vagy elkéri a helyreállító szavaidat.',
     'Valódi ügyfélszolgálat soha nem ír elsőként privátban, és soha nem kéri a seed phrase-t. A CRGG Radar adminjai sem.'),
    ('Ál-befektetési platform', '„Garantált napi 1–3%”, „AI-kereskedőrobot”. A felületen szépen nő a számlád, de amikor ki akarod venni, „adót” vagy „díjat” kérnek előre.',
     'A garantált hozam mindig hazugság. Ha a kivételért előre fizetni kell, a pénzed már nincs meg: ne küldj többet.'),
    ('Hamis hirdetés hírességgel', 'MI-vel készített videó vagy kitalált hírcikk egy ismert politikussal, műsorvezetővel, sportolóval, aki „elárulja” a meggazdagodás titkát.',
     'Ismert emberek nem reklámoznak kriptós meggazdagodást. A hirdetésre ne kattints, és ne add meg a telefonszámod: utána „brókerek” hívnak.'),
    ('Ismerkedős csalás', 'Hetekig tartó kedves beszélgetés (gyakran „véletlenül eltévedt” üzenettel indul), aztán: „mutatok egy jó befektetést, nekem is bejött”.',
     'Akit személyesen nem ismersz, attól ne fogadj el befektetési tanácsot. Ha a beszélgetés pénzre fordul, állj meg.'),
    ('Hamis airdrop és „tárcakiürítő”', 'Ingyen tokent ígérnek, csak „kösd össze a tárcádat” és írj alá. Az aláírással valójában engedélyt adsz, hogy mindent elvigyenek.',
     'Ingyen pénz nincs. Ismeretlen oldalon ne köss össze tárcát, és ne írj alá olyat, amit nem értesz.'),
    ('Címmérgezés', 'Apró összeget kapsz egy olyan címről, amelynek az eleje és a vége megegyezik a tieddel. Arra várnak, hogy legközelebb azt másold ki az előzményekből.',
     'Címet mindig a saját tárcád „Fogadás” gombjából vagy a címjegyzékből másolj, és az egészet nézd végig, ne csak az elejét és a végét.'),
    ('„Pénzvisszaszerző” cég', 'Miután átvertek, „ügyvédi iroda” vagy „blokklánc-nyomozó” keres meg, és díj fejében visszaszerzi a pénzed.',
     'Ez gyakran ugyanaz a banda, második kör. Elveszett kriptót előre fizetős „szakértő” nem hoz vissza: fordulj a rendőrséghez.'),
]

# (cím, mi a rés, mit tegyél)
RESEK = [
    ('A helyreállító szavak (seed phrase) digitálisan', 'Fotó a telefonon, jegyzet a felhőben, e-mailben elküldve: ha egy vírus vagy egy feltört fiók hozzáfér, a pénzed már nem a tiéd.',
     'Csak papíron vagy fémlapon, offline tárold. Senkinek, semmilyen oldalra ne írd be, kivéve, ha te magad állítod vissza a tárcádat.'),
    ('Korlátlan token-engedélyek', 'Egy alkalmazás használatakor gyakran „korlátlan költési jogot” adsz. Ha az alkalmazást később feltörik, a jogot a támadó is használhatja.',
     'A régi, nem használt engedélyeket rendszeresen vond vissza (pl. a revoke.cash oldalon), és ahol lehet, csak a szükséges összeget engedélyezd.'),
    ('Vakon aláírt üzenetek', 'Egy aláírás nem mindig fizetés: lehet egy olyan engedély (permit) is, amellyel díj nélkül, egyetlen kattintással elvihetik a tokenjeidet.',
     'Olvasd el, mit kér a tárca. Ha nem érted, vagy sürgetnek, ne írd alá. Nagyobb összeghez használj hardvertárcát.'),
    ('SMS-es kétlépcsős azonosítás', 'SIM-cserével (a csaló a szolgáltatónál a te nevedben új SIM-et kér) a csaló megkaphatja az SMS-kódjaidat, és belép a tőzsdei fiókodba.',
     'A tőzsdén SMS helyett hitelesítő alkalmazást (pl. Google Authenticator) vagy biztonsági kulcsot használj, és kapcsold be a kiutalási címek fehérlistáját.'),
    ('Ugyanaz a jelszó mindenhol', 'Ha egy webshop adatai kiszivárognak, a csalók ugyanazzal az e-mail-jelszó párossal a tőzsdén is megpróbálkoznak.',
     'Minden helyen más, hosszú jelszót használj, jelszókezelővel. Az e-mail-fiókodat védd a legjobban: azzal minden más visszaállítható.'),
    ('Vágólap-cserélő vírus', 'A gépen lévő kártevő a kimásolt kriptocímet beillesztéskor a csaló címére cseréli. Ránézésre semmi nem tűnik fel.',
     'Beillesztés után ellenőrizd a teljes címet, hardvertárcánál a tárca saját kijelzőjén. Nagy összeg előtt küldj kis próbaösszeget.'),
    ('Szponzorált keresési találat, hamis alkalmazás', 'A keresőben a legfelső, „Szponzorált” találat sokszor hamis tárca- vagy tőzsdeoldal. Az alkalmazásboltban is vannak hamis tárcák.',
     'A tőzsde vagy a tárca címét gépeld be, vagy könyvjelzőből nyisd. Alkalmazást csak a hivatalos oldalról mutatott linkről tölts le.'),
    ('Távoli hozzáférés', 'A „segítő” azt kéri, telepítsd az AnyDesk vagy a TeamViewer programot, „hogy megmutassa”. Ezzel a gépedet adod a kezébe.',
     'Idegennek soha ne adj távoli hozzáférést. Ha már megtörtént, kapcsold le a gépet a netről, és egy másik eszközről cserélj jelszavakat.'),
    ('Nyilvános dicsekvés', 'Aki közösségi oldalon mutogatja a nyereségét vagy a portfólióját, célponttá válik: online csalásnak és akár fizikai fenyegetésnek is.',
     'Ne beszélj nyilvánosan arról, mennyi kriptód van és hol tartod.'),
]

# Ajánlott hardvertárcák. Jutalékos program esetén a „link” mezőbe a saját partnerlinked kerül, és a „jutalekos” True:
# ilyenkor a gomb mellé „Partnerlink” jelölés kerül, a link pedig rel="sponsored" lesz.
TARCAK = [
    dict(nev='Trezor', honnan='Csehország, 2014 óta (SatoshiLabs)', link='https://trezor.io/', jutalekos=False,
         miert='Az első hardvertárca-gyártó. A szoftvere nyílt forráskódú, így bárki ellenőrizheti. Egyszerű, kezdőknek is jó.',
         figyelj='A régebbi, olcsóbb típusokat fizikai hozzáféréssel könnyebb támadni: tartsd biztonságos helyen.'),
    dict(nev='Ledger', honnan='Franciaország, 2014 óta', link='https://www.ledger.com/', jutalekos=False,
         miert='A legelterjedtebb hardvertárca, nagyon sok coint és hálózatot támogat, jó telefonos alkalmazással.',
         figyelj='2020-ban kiszivárgott a vásárlók címlistája, azóta rengeteg hamis „Ledger” levél és csomag kering. '
                 'A cég soha nem kéri a 24 szavadat.'),
    dict(nev='BitBox', honnan='Svájc (Shift Crypto)', link='https://bitbox.swiss/', jutalekos=False,
         miert='Kis méretű, nyílt forráskódú tárca, letisztult alkalmazással. Van csak bitcoint kezelő változata is.',
         figyelj='Kevesebb coint támogat, mint a két nagy versenytárs.'),
]

TARCA_SZABALYOK = [
    'Csak a gyártó saját webshopjából vagy hivatalos viszonteladótól vegyél, soha ne használtat vagy Marketplace-ről.',
    'Ha a dobozban előre kitöltött 24 szavas kártya van, az csalás: a tárcát te állítod be, a szavakat a készülék adja.',
    'A szoftvert csak a gyártó hivatalos alkalmazásából frissítsd.',
    'A helyreállító szavakat papírra írd, és soha ne írd be telefonba vagy számítógépbe.',
]

GYORSTESZT = [
    'A helyreállító szavaimat csak papíron (vagy fémlapon) tárolom, fotó és felhő nélkül.',
    'A tőzsdén nem SMS-t, hanem hitelesítő alkalmazást vagy biztonsági kulcsot használok.',
    'Minden kriptós fiókomnak külön, egyedi jelszava van.',
    'A tőzsdét könyvjelzőből vagy begépelt címről nyitom, nem keresőhirdetésből.',
    'Nagyobb utalás előtt mindig küldök kis próbaösszeget.',
    'Kriptocímet sosem az előzményekből másolok ki.',
    'Az elmúlt fél évben átnéztem és visszavontam a régi token-engedélyeimet.',
    'Ha valaki elsőként ír nekem privátban „segítségként”, nem válaszolok.',
    'Nagyobb összeget hardvertárcán tartok.',
    'Nyilvánosan nem beszélek arról, mennyi kriptóm van.',
]

# Heti Telegram-tippek (a heti posztoló körbeforogva küldi): (cím, szöveg)
TIPPEK = [(c, m + ' ' + v) for c, m, v in RESEK] + [(c, m + ' ' + v) for c, m, v in CSALASOK]

CSS = ('.figy{border-color:#ff6b6b66;background:linear-gradient(180deg,#2a0f0f,#0c1814)}.figy h2{margin-top:0;color:#ff8a8a}'
       '.kart{display:grid;gap:12px;margin:14px 0}.kart .p h3{margin:0 0 6px;font-size:17px}.kart .p p{margin:6px 0}'
       '.ved{color:var(--neon)}.ido{list-style:none;padding:0;margin:10px 0}.ido li{padding:8px 0 8px 74px;position:relative;border-bottom:1px solid var(--line)}'
       '.ido b.t{position:absolute;left:0;top:8px;color:var(--gold);font-variant-numeric:tabular-nums}'
       '.gyt label{display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-bottom:1px solid var(--line);cursor:pointer}'
       '.gyt input{width:20px;height:20px;margin-top:2px;accent-color:#3dffa8;flex:none}#gyt-e{font-size:18px;font-weight:700;margin:14px 0 4px}'
       '.lepes{padding-left:22px}.lepes li{margin:6px 0}\n</style>')


def kartyak(lista, vedes_cimke):
    return '<div class="kart">' + ''.join(
        f'<div class="p"><h3>{e(c)}</h3><p>{e(m)}</p><p class="ved"><b>{vedes_cimke}</b> {e(v)}</p></div>' for c, m, v in lista) + '</div>'


def tarcak_html():
    def gomb(t):
        rel = 'sponsored noopener' if t['jutalekos'] else 'noopener'
        jel = ' <span class="m">(partnerlink)</span>' if t['jutalekos'] else ''
        return f'<a href="{e(t["link"], quote=True)}" target="_blank" rel="{rel}">Hivatalos oldal →</a>{jel}'
    k = ''.join(f'<div class="p"><h3>{e(t["nev"])}</h3><p class="m">{e(t["honnan"])}</p><p>{e(t["miert"])}</p>'
                f'<p><b>Figyelj:</b> {e(t["figyelj"])}</p><p>{gomb(t)}</p></div>' for t in TARCAK)
    sz = ''.join(f'<li>{e(x)}</li>' for x in TARCA_SZABALYOK)
    return ('<h2 id="hardvertarcak">Ajánlott hardvertárcák</h2>'
            '<p>A hardvertárca egy kis eszköz, amelyen a kriptód kulcsa offline marad: a vírus és a hamis oldal sem fér hozzá, '
            'minden utalást a készüléken kell jóváhagynod. Ha a kezdő összegnél többet tartasz kriptóban, ez a legjobb védelem.</p>'
            f'<div class="kart">{k}</div><h3>Vásárláskor</h3><ul class="lst">{sz}</ul>'
            '<p class="m">A sorrend nem rangsor. Ha valamelyik gyártóhoz partnerlinket teszünk, azt jelöljük; '
            'ez neked nem kerül többe, és az oldal fenntartását segíti.</p>')


def oldal():
    eleje, stilus, test, lab = minta()
    stilus = stilus.replace('</style>', CSS, 1)
    eleje = eleje.replace("script-src 'none'", "script-src 'self'", 1)
    cim = 'Kriptobiztonság és csalások – így ne válj áldozattá | CRGG Radar'
    leiras = 'A leggyakoribb kriptós csalások, a biztonsági rések, amelyeken át percek alatt kiürítik a tárcádat, egy 1 perces biztonsági gyorsteszt, és mit tegyél, ha baj történt.'
    url = f'{ALAP}/biztonsag/'
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': 'Kriptobiztonság és csalások', 'description': leiras,
          'url': url, 'inLanguage': 'hu-HU', 'publisher': {'@type': 'Organization', 'name': 'CRGG Radar', 'url': ALAP + '/'}}
    teszt = ''.join(f'<label><input type="checkbox" value="1"><span>{e(k)}</span></label>' for k in GYORSTESZT)
    o = [eleje, fej(cim, leiras, url, 1, ld), stilus, '</head>\n', test, '<main>',
         '<h1>🛡️ Biztonsági központ</h1>',
         '<div class="p figy"><h2>Egy kattintás, és vége lehet</h2>'
         '<p style="margin:0">A kriptós veszteségek nagy része nem az árfolyam miatt keletkezik, hanem csalás és figyelmetlenség miatt. '
         'Egy kriptoutalást <b>nem lehet visszavonni</b>: nincs bank, amely visszahívná. A csalók automata programjai '
         '<b>másodperceken belül</b> kiürítik a tárcát, ha egyszer hozzáférnek. Bárki áldozattá válhat, a tapasztalt felhasználók is, '
         'mert a csalók profik, és arra építenek, hogy siettetnek, megijesztenek vagy kapzsivá tesznek.</p></div>',
         '<h2>Így megy el a pénzed alig több mint egy perc alatt</h2>',
         '<p class="m">Egy kitalált, de a valóságban naponta előforduló eset:</p><ol class="ido">'
         '<li><b class="t">0:00</b>Rákeresel a tárcád nevére, és a legfelső, szponzorált találatra kattintasz.</li>'
         '<li><b class="t">0:30</b>Az oldal pont úgy néz ki, mint az igazi. „Biztonsági frissítés: add meg a 12 szavadat.”</li>'
         '<li><b class="t">1:00</b>Beírod a szavakat. Semmi nem történik, csak egy „Sikeres” felirat.</li>'
         '<li><b class="t">1:05</b>Egy automata program a szavaiddal visszaállítja a tárcádat, és mindent átküld a csaló címére.</li>'
         '<li><b class="t">1:10</b>A tárcád üres. Nincs ügyfélszolgálat, nincs visszavonás.</li></ol>',
         '<h2>A leggyakoribb csalások</h2>', kartyak(CSALASOK, 'Védekezés:'),
         '<h2>Biztonságtechnikai rések</h2>',
         '<p class="m">Ezeken a gyenge pontokon át jutnak be a legtöbbször, gyakran úgy, hogy észre sem veszed.</p>',
         kartyak(RESEK, 'Mit tegyél:'),
         tarcak_html(),
         '<h2>Biztonsági gyorsteszt (1 perc)</h2>',
         '<div class="p gyt" id="gyt"><p class="m" style="margin-top:0">Pipáld ki, ami igaz rád. Az eredményt csak a te böngésződ látja, nem mentjük el.</p>'
         f'{teszt}<p id="gyt-e" aria-live="polite"></p><p id="gyt-m" class="m"></p></div>',
         '<h2>Ha már megtörtént</h2><ol class="lepes">'
         '<li><b>Ne küldj több pénzt</b>, akkor sem, ha „díjat” vagy „adót” kérnek a kiutaláshoz.</li>'
         '<li>Ha a helyreállító szavaidat megadtad, a <b>megmaradt kriptót azonnal vidd át egy teljesen új tárcába</b>.</li>'
         '<li><b>Szólj a bankodnak és a tőzsdének</b> a hivatalos alkalmazásukon vagy a kártyád hátoldalán lévő számon.</li>'
         '<li><b>Mentsd el a bizonyítékokat:</b> üzenetek, oldalcímek, tranzakcióazonosítók, képernyőképek.</li>'
         '<li><b>Tegyél feljelentést a rendőrségen.</b> A gyors jelzés másokat is megvédhet.</li>'
         '<li>Cseréld le a jelszavaidat, kezdve az e-mail-fiókoddal.</li>'
         '<li><b>Ne dőlj be a „pénzvisszaszerzőknek”</b>, akik előre kérnek pénzt.</li></ol>'
         '<p>Ne szégyelld: ezek szervezett bűnözők, és bárkit becsaphatnak. Kérdezz bátran a '
         '<a href="https://t.me/CRGGRADAR" target="_blank" rel="noopener">CRGG Radar Telegram-csoportban</a>.</p>',
         '<div class="p"><h3 style="margin-top:0">A CRGG Radar ígérete</h3><p style="margin:0">Az adminjaink <b>soha nem írnak elsőként privátban</b>, '
         'nem kérnek pénzt, jelszót vagy helyreállító szavakat, nem kezelnek senki helyett pénzt, és nem adnak vételi vagy eladási „jelzést”. '
         'Ha valaki a nevünkben ilyet kér, az csaló.</p></div>',
         '<h2>Tanulj tovább</h2><p>'
         '<a href="/akademia/csalasfelismero/">Csalásfelismerő játék: csalás vagy rendben van? →</a><br>'
         '<a href="/akademia/biztonsag-es-csalasok/">Lecke: biztonság, csalások felismerése, tévhitek →</a><br>'
         '<a href="/akademia/elso-utalas/">Az első utalás lépésről lépésre →</a><br>'
         '<a href="/szotar/seed-phrase/">Mi a seed phrase?</a> · <a href="/szotar/hardvertarca/">Mi a hardvertárca?</a> · '
         '<a href="/szotar/adathalaszat/">Mi az adathalászat?</a> · <a href="/szotar/rug-pull/">Mi a rug pull?</a></p>',
         '<p class="m" style="margin-top:28px">Oktatási célú tartalom. A felsorolt minták a leggyakoribbak, de a csalók folyamatosan újakat találnak ki: '
         'ha valami túl szép, sürget vagy titkolózó, állj meg.</p></main>',
         lab.replace('</body>', '<script src="gyorsteszt.js" defer></script>\n</body>', 1)]
    return ''.join(o)


JS = '''// Biztonsági gyorsteszt: csak a böngészőben számol, nem ment és nem küld semmit.
(function () {
  var doboz = document.getElementById('gyt'); if (!doboz) return;
  var pipak = doboz.querySelectorAll('input[type=checkbox]');
  var ered = document.getElementById('gyt-e'), magy = document.getElementById('gyt-m');
  function frissit() {
    var db = 0; pipak.forEach(function (p) { if (p.checked) db++; });
    var n = pipak.length;
    ered.textContent = db + ' / ' + n + ' pont';
    if (db === n) { ered.style.color = '#3dffa8'; magy.textContent = 'Kiváló! Így is maradj éber: a csalók folyamatosan új trükköket találnak ki.'; }
    else if (db >= 7) { ered.style.color = '#e2b84b'; magy.textContent = 'Jó alap, de van még rés. Nézd meg a fenti kártyákon a kipipálatlan pontokat.'; }
    else { ered.style.color = '#ff6b6b'; magy.textContent = 'Komoly kockázat: a pénzed most könnyű célpont. Kezdd a helyreállító szavakkal és a kétlépcsős azonosítással.'; }
  }
  pipak.forEach(function (p) { p.addEventListener('change', frissit); });
  frissit();
})();
'''


def main():
    gy = os.path.join(GYOKER, 'biztonsag')
    os.makedirs(gy, exist_ok=True)
    open(os.path.join(gy, 'index.html'), 'w', encoding='utf-8').write(oldal())
    open(os.path.join(gy, 'gyorsteszt.js'), 'w', encoding='utf-8').write(JS)
    print(f'Biztonsági központ: {len(CSALASOK)} csalás, {len(RESEK)} rés, {len(GYORSTESZT)} tesztkérdés')


if __name__ == '__main__':
    main()
