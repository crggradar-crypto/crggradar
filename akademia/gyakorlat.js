// CRGG Akadémia, 4. szint – gyakorlófeladatok: utalás-próba, megbízás-próba, csalásfelismerő, adós besorolás.
// Minden példa kitalált. Semmit nem küld és nem tárol, valódi tárcához vagy tőzsdéhez nem kapcsolódik.
(function () {
  'use strict';
  var NB = '\u00a0';
  function id(x) { return document.getElementById(x); }
  function el(tag, cls, szoveg) {
    var x = document.createElement(tag);
    if (cls) x.className = cls;
    if (szoveg != null) x.textContent = szoveg;
    return x;
  }
  function kever(t) {
    t = t.slice();
    for (var i = t.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = t[i]; t[i] = t[j]; t[j] = x; }
    return t;
  }
  function szam(v) { return String(Math.abs(Math.round(v))).replace(/\B(?=(\d{3})+(?!\d))/g, NB); }
  function gomb(szoveg, cls, fn) {
    var b = el('button', cls, szoveg);
    b.type = 'button';
    b.addEventListener('click', fn);
    return b;
  }

  // Kérdéssor egyesével: elemek = [{cim, test (DOM-ot ad), valaszok: [szöveg], jo, magy}]
  function sor(doboz, elemek, opc) {
    var i = 0, jo = 0;
    function mutat() {
      doboz.innerHTML = '';
      var k = elemek[i];
      doboz.appendChild(el('p', 'gy-hol', (i + 1) + ' / ' + elemek.length));
      if (k.cim) doboz.appendChild(el('p', 'gy-kerd', k.cim));
      if (k.test) doboz.appendChild(k.test());
      var vv = el('div', opc.sorban ? 'gy-ket' : 'vv'), vissza = el('p', 'vissza');
      vissza.setAttribute('aria-live', 'polite');
      var sorrend = k.valaszok.map(function (_, n) { return n; });
      if (!opc.sorban) sorrend = kever(sorrend);
      var gombok = sorrend.map(function (n) {
        var b = gomb(k.valaszok[n], 'v', function () {
          gombok.forEach(function (g) { g.b.disabled = true; if (g.n === k.jo) g.b.classList.add('jo'); });
          var talalt = n === k.jo;
          if (talalt) jo++; else b.classList.add('rossz');
          vissza.className = 'vissza ' + (talalt ? 'jo' : 'rossz');
          vissza.textContent = (talalt ? 'Helyes! ' : 'Nem egészen. ') + k.magy;
          var tov = gomb(i + 1 < elemek.length ? 'Tovább →' : 'Eredmény →', 'gomb gy-tov', function () {
            i++;
            if (i < elemek.length) mutat(); else vege();
            doboz.focus({ preventScroll: true });
          });
          doboz.appendChild(tov);
        });
        vv.appendChild(b);
        return { b: b, n: n };
      });
      doboz.appendChild(vv);
      doboz.appendChild(vissza);
    }
    function vege() {
      doboz.innerHTML = '';
      doboz.appendChild(el('p', 'gy-ered', jo + ' / ' + elemek.length));
      doboz.appendChild(el('p', null, opc.vege(jo, elemek.length)));
      doboz.appendChild(gomb('Újra', 'gomb masik', function () { i = 0; jo = 0; if (opc.ujra) elemek = opc.ujra(); mutat(); }));
    }
    doboz.tabIndex = -1;
    mutat();
  }

  // ---------- 1. utalás-próba ----------
  var ut = id('gy-utalas');
  if (ut) {
    var CIM = '0x7A3f52C19b04E6d8A1F0c3952B7e48D6cA0591Be';
    var HAMIS = '0x7A3f88E07d15B2a4C6F9e0714D3b62A9fE2791Be';
    var cimek = function (a, b) {
      return function () {
        var d = el('dl', 'gy-cim');
        [['A tárcád címe', a], ['Amit beillesztettél', b]].forEach(function (p) {
          var x = el('div');
          x.appendChild(el('dt', null, p[0]));
          x.appendChild(el('dd', null, p[1]));
          d.appendChild(x);
        });
        return d;
      };
    };
    ut.hidden = false;
    sor(ut.querySelector('.gy-b'), [
      { cim: 'Honnan veszed a fogadó címet?', valaszok: ['A tárcám „Fogadás” képernyőjéről másolom', 'A korábbi utalásaim listájából másolom', 'Kézzel begépelem, hogy biztos legyen'], jo: 0,
        magy: 'A saját tárcád „Fogadás” képernyője a biztos forrás. Az előzményekbe csalók is becsempészhetnek hasonló címet.' },
      { cim: 'A tárcádban ez áll: „Fogadás: USDC, hálózat: Arbitrum”. A tőzsde három hálózatot kínál. Melyiket választod?', valaszok: ['Arbitrum', 'Ethereum', 'Solana'], jo: 0,
        magy: 'A küldő és a fogadó oldalon ugyanannak a hálózatnak kell lennie. Az olcsóbb díj miatt se válassz mást.' },
      { cim: 'Beillesztetted a címet. Egyezik a kettő?', test: cimek(CIM, HAMIS), valaszok: ['Nem egyezik, nem küldöm el', 'Egyezik, mehet az utalás'], jo: 0,
        magy: 'Az eleje és a vége azonos, a közepe viszont más. Pont erre építenek a csalók, ezért a teljes címet nézd végig.' },
      { cim: 'Újra kimásoltad, most már minden karakter jó. Mennyit küldesz először?', valaszok: ['Egy kis próbaösszeget', 'Az egészet, hogy egy díj legyen'], jo: 0,
        magy: 'Egy plusz hálózati díj sokkal olcsóbb, mint egy rossz helyre küldött teljes összeg.' },
      { cim: 'Öt perc telt el, a próbaösszeg még nem látszik. Mit teszel?', valaszok: ['Megnézem a tranzakció állapotát, és várok', 'Azonnal elküldöm a nagyobb összeget is', 'Segítséget kérek valakitől, aki rám írt'], jo: 0,
        magy: 'Torlódáskor az utalás tovább tarthat. A tranzakció azonosítójával a blokklánc-böngészőben követheted. Addig ne küldj többet.' }
    ], { vege: function (j, n) { return j === n ? 'Hibátlan utalás! Ugyanezt a sorrendet kövesd élesben is.' : 'Élesben egyetlen hiba is elég, hogy elvesszen a pénz. Próbáld meg még egyszer!'; } });
  }

  // ---------- 2. megbízás-próba ----------
  var mb = id('gy-megb');
  if (mb) {
    var P = [40000, 39700, 39900, 39300, 38800, 38900, 38400, 38200, 38700, 39400, 39800, 40300, 40900, 41300, 41800, 41500, 41200, 40800, 38100, 37300, 36500, 36900, 37200, 37000];
    var LEIR = {
      piaci: 'Piaci vétel: azonnal veszel, azon az áron, amit éppen kapsz.',
      limit: 'Limit vétel: csak a megadott áron vagy olcsóbban veszel.',
      stop: 'Stop eladás: már van bitcoinod, és eladod, ha az ár a megadott szintre esik.'
    };
    var fajta = 'piaci', cs = id('mb-ar'), rajz = id('mb-rajz');
    var usd = function (v) { return '$' + szam(v); };
    var X = function (i) { return 8 + i / (P.length - 1) * 304; };
    var Y = function (v) { return 12 + (42500 - v) / 6700 * 166; };
    var szamol = function () {
      var a = +cs.value, i;
      if (fajta === 'piaci') return { i: 0, ar: 40050, u: 'Azonnal teljesült ' + usd(40050) + ' áron. A kijelzett ár ' + usd(40000) + ' volt, a különbség a spread.' };
      if (fajta === 'limit') {
        if (a >= 40050) return { i: 0, ar: 40050, u: 'A limited a piaci ár felett van, ezért azonnal teljesült ' + usd(40050) + ' áron.' };
        for (i = 0; i < P.length; i++) if (P[i] <= a) return { i: i, ar: a, u: 'Teljesült ' + usd(a) + ' áron, amikor az ár odáig esett. Ennél drágábban nem vettél.' };
        return { i: -1, u: 'Nem teljesült: az ár nem esett ' + usd(a) + ' szintig. A pénzed megmaradt, de bitcoinod sem lett.' };
      }
      if (a >= 40000) return { i: 0, ar: 39950, u: 'A stop szintje nem a piaci ár alatt van, ezért azonnal elindult volna, ' + usd(39950) + ' körüli eladással. Van tőzsde, amelyik ilyet el sem fogad.' };
      for (i = 0; i < P.length; i++) if (P[i] <= a) {
        var cs_ = a - P[i];
        return { i: i, ar: P[i], u: 'Elindult ' + usd(a) + ' szintnél, és ' + usd(P[i]) + ' áron teljesült.' +
          (cs_ > 300 ? ' A zuhanás olyan gyors volt, hogy ' + usd(cs_) + ' csúszás lett belőle. A stop nem garantál árat.' : cs_ > 0 ? ' A különbség a csúszás.' : '') };
      }
      return { i: -1, u: 'Nem indult el: az ár nem esett ' + usd(a) + ' szintig.' };
    };
    var friss = function () {
      var r = szamol(), a = +cs.value, s = '';
      id('mb-leir').textContent = LEIR[fajta];
      id('mb-cs').hidden = fajta === 'piaci';
      id('mb-cimke').textContent = fajta === 'stop' ? 'Stop szint' : 'Limit ár';
      id('mb-ki').textContent = usd(a);
      cs.setAttribute('aria-valuetext', szam(a) + ' dollár');
      if (fajta !== 'piaci') {
        var c = fajta === 'stop' ? 'var(--down)' : 'var(--gold)';
        s += '<line x1="0" x2="320" y1="' + Y(a) + '" y2="' + Y(a) + '" stroke="' + c + '" stroke-width="1.5" stroke-dasharray="6 4"/>' +
          '<text x="312" y="' + (Y(a) < 30 ? Y(a) + 16 : Y(a) - 6) + '" text-anchor="end" font-size="12" fill="' + c + '" stroke="var(--panel2)" stroke-width="4" paint-order="stroke">' + usd(a) + '</text>';
      }
      s += '<polyline fill="none" stroke="var(--fg)" stroke-width="2.2" stroke-linejoin="round" points="' + P.map(function (v, i) { return X(i).toFixed(1) + ',' + Y(v).toFixed(1); }).join(' ') + '"/>';
      if (r.i >= 0) s += '<circle cx="' + X(r.i) + '" cy="' + Y(r.ar) + '" r="6" fill="' + (fajta === 'stop' ? 'var(--down)' : 'var(--neon)') + '" stroke="var(--panel2)" stroke-width="2"/>';
      rajz.innerHTML = s;
      rajz.setAttribute('aria-label', 'Kitalált ármozgás 40 000 dollárról indulva. ' + r.u);
      var u = id('mb-uz');
      u.textContent = r.u;
      u.className = r.i < 0 ? 'ki' : '';
    };
    Array.prototype.slice.call(mb.querySelectorAll('[data-f]')).forEach(function (b, _, mind) {
      b.addEventListener('click', function () {
        fajta = b.getAttribute('data-f');
        mind.forEach(function (z) { z.setAttribute('aria-pressed', String(z === b)); });
        cs.value = fajta === 'stop' ? 38000 : 38500;
        friss();
      });
    });
    cs.addEventListener('input', friss);
    mb.hidden = false;
    friss();
  }

  // ---------- 3. csalásfelismerő ----------
  var cl = id('gy-csalas');
  if (cl) {
    var U = function (honnan, szoveg) {
      return function () {
        var d = el('div', 'gy-uz');
        d.appendChild(el('span', null, honnan));
        d.appendChild(el('p', null, szoveg));
        return d;
      };
    };
    var K = [
      [1, 'E-mail, ismeretlen feladó', 'Tisztelt Ügyfelünk! Fiókját biztonsági okból zároltuk. A feloldáshoz adja meg a tárcája 12 szavas helyreállító kódját az alábbi oldalon.', 'A helyreállító kódot senki nem kérheti el. Aki kéri, a pénzedet akarja.'],
      [1, 'Hirdetés a közösségi oldaladon', 'Napi 2% garantált hozam kockázat nélkül! Már csak 3 hely maradt, jelentkezz még ma.', 'Garantált hozam nincs, a sürgetés pedig arra jó, hogy ne gondold végig.'],
      [1, 'Privát üzenet egy csoportból', 'Szia! Láttam a kérdésed, én vagyok az admin. Telepíts egy távoli elérésű programot, és beállítom neked a tárcát.', 'Valódi admin nem ír rád elsőként, és nem kér hozzáférést a gépedhez.'],
      [1, 'Befektetési oldal, ahová már fizettél', 'Gratulálunk, 840 000 Ft a nyereséged! A kiutaláshoz előbb fizess be 60 000 Ft adót a számlánkra.', 'Kiutalás előtt befizetést kérni tipikus csalás. A kriptoadót te vallod be a NAV-nak, nem a platform szedi be előre.'],
      [1, 'Videó egy ismert üzletemberrel', 'Küldj 0,1 bitcoint erre a címre, és 0,2 bitcoint kapsz vissza. Csak ma!', 'Senki nem duplázza meg a pénzed. Az ilyen videók gyakran mesterséges intelligenciával készülnek.'],
      [1, 'Telefonhívás', 'Korábban átverték? Cégünk visszaszerzi az elveszett kriptóját, csak 50 000 Ft előleget kérünk.', 'Ez a második átverés: a már megkárosítottakat keresik meg újra. Inkább a bankodnak és a rendőrségnek szólj.'],
      [0, 'SMS, miközben éppen belépsz a tőzsdédre', 'A belépési kódod: 482 913. Ne add meg senkinek, a munkatársaink sem kérik.', 'Te indítottad a belépést, ezért rendben van. Ha nem te léptél be, azonnal cserélj jelszót.'],
      [0, 'A MiCA-engedélyes tőzsde saját alkalmazása', 'A regisztráció befejezéséhez töltsd fel az igazolványod fotóját.', 'Az engedélyes szolgáltatóknak azonosítaniuk kell az ügyfeleiket. A hivatalos alkalmazásban ez megszokott lépés.'],
      [0, 'E-mail a tőzsdédtől', 'Január 1-jétől változnak a díjaink. A részleteket belépés után, a fiókodban találod.', 'Nincs benne link, sürgetés és adatkérés. A biztonság kedvéért magad nyisd meg a tőzsde oldalát.'],
      [0, 'A hardvertárcád saját képernyője', 'Ellenőrizd a címet és az összeget, majd hagyd jóvá a gombbal.', 'Pont erre való a hardvertárca: a saját képernyőjén látod, mit írsz alá.']
    ].map(function (k) { return { test: U(k[1], k[2]), valaszok: ['Csalás', 'Rendben van'], jo: k[0] ? 0 : 1, magy: k[3] }; });
    cl.hidden = false;
    sor(cl.querySelector('.gy-b'), kever(K), {
      sorban: true,
      ujra: function () { return kever(K); },
      vege: function (j, n) { return j === n ? 'Téged nehéz lenne átverni. Küldd el ezt a leckét annak is, akit féltesz!' : j >= 8 ? 'Majdnem hibátlan. Élesben, ha kételkedsz, inkább ne válaszolj.' : 'Olvasd el még egyszer a jeleket a lecke elején, és próbáld újra!'; }
    });
  }

  // ---------- 4. adós besorolás ----------
  var ad = id('gy-ado');
  if (ad) {
    var T = [
      ['Bitcoint vettél 300 000 Ft-ért', 300000, 1, 'A vételár kiadás.'],
      ['A vétel tőzsdei díja 1500 Ft volt', 1500, 1, 'Az igazolt díj is kiadás.'],
      ['100 000 Ft értékű bitcoint ethereumra cseréltél', 100000, 2, 'A kripto–kripto csere nem bevétel és nem kiadás.'],
      ['Eladtál bitcoint 250 000 Ft-ért', 250000, 0, 'Pénzre váltottad, ez bevétel.'],
      ['Kriptóval fizettél egy 120 000 Ft-os telefonért', 120000, 0, 'A vásárlás is bevétel, a termék piaci értékén.'],
      ['A megmaradt kriptód értéke 40 000 Ft-tal nőtt', 40000, 2, 'Amíg nem váltod pénzre vagy nem költöd el, nem számít.']
    ];
    var NEV = ['Bevétel', 'Kiadás', 'Nem számít'], lista = id('ado-l'), ki = id('ado-ki');
    var epit = function () {
      var kesz = 0, hiba = 0;
      lista.innerHTML = '';
      ki.hidden = true;
      T.forEach(function (t) {
        var li = el('li'), v = el('div', 'gy-har'), m = el('p', 'vissza');
        m.setAttribute('aria-live', 'polite');
        li.appendChild(el('p', 'gy-kerd', t[0]));
        var g = NEV.map(function (n, i) {
          var b = gomb(n, 'v', function () {
            g.forEach(function (x, j) { x.disabled = true; if (j === t[2]) x.classList.add('jo'); });
            if (i !== t[2]) { b.classList.add('rossz'); hiba++; }
            m.className = 'vissza ' + (i === t[2] ? 'jo' : 'rossz');
            m.textContent = (i === t[2] ? 'Helyes! ' : 'Nem egészen. ') + t[3];
            if (++kesz === T.length) osszeg(hiba);
          });
          v.appendChild(b);
          return b;
        });
        li.appendChild(v);
        li.appendChild(m);
        lista.appendChild(li);
      });
    };
    var osszeg = function (hiba) {
      var be = 0, kia = 0;
      T.forEach(function (t) { if (t[2] === 0) be += t[1]; if (t[2] === 1) kia += t[1]; });
      ki.innerHTML = '';
      var d = el('dl', 'gy-szamla');
      [['Bevétel', szam(be) + NB + 'Ft'], ['Kiadás', '−' + szam(kia) + NB + 'Ft'], ['Nyereség', szam(be - kia) + NB + 'Ft'], ['Adó (15%)', szam((be - kia) * 0.15) + NB + 'Ft']].forEach(function (p) {
        var x = el('div');
        x.appendChild(el('dt', null, p[0]));
        x.appendChild(el('dd', null, p[1]));
        d.appendChild(x);
      });
      ki.appendChild(el('p', 'gy-kerd', hiba ? (T.length - hiba) + ' / ' + T.length + ' jó besorolás. Így jön ki az év:' : 'Mind a hat jó! Így jön ki az év:'));
      ki.appendChild(d);
      ki.appendChild(gomb('Újra', 'gomb masik', epit));
      ki.hidden = false;
    };
    ad.hidden = false;
    epit();
  }
})();
