// CRGG Radar – kripto-adókalkulátor felülete. Az adatok csak a böngésző helyi tárolójában (localStorage) maradnak.
(function () {
  'use strict';
  var A = window.CRGGAdo;
  if (!A) return;
  var KULCS = 'crgg-ado-v1';
  var $ = function (id) { return document.getElementById(id); };
  var ft = function (x) { return Math.round(x).toLocaleString('hu-HU').replace(/ /g, ' ') + ' Ft'; };
  var allapot = { tetelek: [], elozmenyek: [], mentesseg: true, ev: null };

  function ment() { try { localStorage.setItem(KULCS, JSON.stringify(allapot)); } catch (e) { /* privát mód */ } }
  function betolt() {
    try {
      var s = JSON.parse(localStorage.getItem(KULCS) || 'null');
      if (s && Array.isArray(s.tetelek)) allapot = Object.assign(allapot, s);
    } catch (e) { /* sérült adat: üres kezdés */ }
  }

  function el(tag, attr, gyerekek) {
    var e = document.createElement(tag);
    Object.keys(attr || {}).forEach(function (k) {
      if (k === 'text') e.textContent = attr[k];
      else if (k === 'value') e.value = attr[k];
      else if (k === 'checked') e.checked = attr[k];
      else e.setAttribute(k, attr[k]);
    });
    (gyerekek || []).forEach(function (g) { e.appendChild(g); });
    return e;
  }

  function osszegMezo(ertek, cimke, onChange) {
    var i = el('input', { type: 'text', inputmode: 'decimal', class: 'osszeg', 'aria-label': cimke, value: ertek === '' || ertek === undefined || ertek === null ? '' : String(ertek), placeholder: '0' });
    i.addEventListener('change', function () {
      var v = A.szamErtelmezes(i.value);
      onChange(i.value.trim() === '' ? '' : (isNaN(v) ? '' : v));
      i.value = i.value.trim() === '' || isNaN(v) ? '' : Math.round(v).toLocaleString('hu-HU').replace(/ /g, ' ');
      frissit();
    });
    if (ertek !== '' && ertek !== undefined && ertek !== null && !isNaN(+ertek)) i.value = Math.round(+ertek).toLocaleString('hu-HU').replace(/ /g, ' ');
    return i;
  }

  function tetelTabla() {
    var tb = $('tetelek').tBodies[0];
    tb.textContent = '';
    allapot.tetelek.forEach(function (t, idx) {
      var d = el('input', { type: 'date', value: t.datum || '', 'aria-label': 'Dátum' });
      d.addEventListener('change', function () { t.datum = d.value; frissit(); });
      var s = el('select', { 'aria-label': 'Típus' });
      Object.keys(A.TIPUSOK).forEach(function (k) {
        var o = el('option', { value: k, text: A.TIPUSOK[k].nev });
        if (k === t.tipus) o.selected = true;
        s.appendChild(o);
      });
      s.addEventListener('change', function () { t.tipus = s.value; frissit(); });
      var o = osszegMezo(t.osszeg, 'Összeg forintban', function (v) { t.osszeg = v; });
      var m = el('input', { type: 'text', value: t.megj || '', 'aria-label': 'Megjegyzés', placeholder: 'pl. BTC, Revolut' });
      m.addEventListener('change', function () { t.megj = m.value; ment(); });
      var x = el('button', { type: 'button', class: 'x', 'aria-label': 'Sor törlése', title: 'Sor törlése', text: '×' });
      x.addEventListener('click', function () { allapot.tetelek.splice(idx, 1); tetelTabla(); frissit(); });
      tb.appendChild(el('tr', {}, [el('td', {}, [d]), el('td', {}, [s]), el('td', {}, [o]), el('td', {}, [m]), el('td', {}, [x])]));
    });
  }

  function elozmenyTabla() {
    var tb = $('elozmenyek').tBodies[0];
    tb.textContent = '';
    allapot.elozmenyek.forEach(function (p, idx) {
      var e = el('select', { 'aria-label': 'Adóév' });
      for (var y = new Date().getFullYear(); y >= 2021; y--) {
        var o = el('option', { value: String(y), text: String(y) });
        if (+p.ev === y) o.selected = true;
        e.appendChild(o);
      }
      e.addEventListener('change', function () { p.ev = +e.value; frissit(); });
      var r = osszegMezo(p.eredmeny, 'Bevallott eredmény', function (v) { p.eredmeny = v; });
      var k = osszegMezo(p.kiegyenlites, 'Érvényesített adókiegyenlítés', function (v) { p.kiegyenlites = v; });
      k.placeholder = 'ha nem tudod, hagyd üresen';
      var x = el('button', { type: 'button', class: 'x', 'aria-label': 'Év törlése', title: 'Törlés', text: '×' });
      x.addEventListener('click', function () { allapot.elozmenyek.splice(idx, 1); elozmenyTabla(); frissit(); });
      tb.appendChild(el('tr', {}, [el('td', {}, [e]), el('td', {}, [r]), el('td', {}, [k]), el('td', {}, [x])]));
    });
  }

  function kartya(cim, ertek, osztaly, magyarazat) {
    var k = el('div', { class: 'kartya' + (osztaly ? ' ' + osztaly : '') }, [
      el('div', { class: 'c', text: cim }), el('div', { class: 'v', text: ertek })]);
    if (magyarazat) k.appendChild(el('div', { class: 'm', text: magyarazat }));
    return k;
  }

  var utolso = null;
  function frissit() {
    ment();
    var r = A.szamol(allapot.tetelek, allapot.elozmenyek, { mentesseg: allapot.mentesseg });
    utolso = r;
    var hely = $('eredmeny'), valaszto = $('evvalaszto');
    hely.textContent = ''; valaszto.textContent = '';
    var evek = r.evek.filter(function (e) { return e.tetelDb || e.elozmeny; }).map(function (e) { return e.ev; });
    $('export-gombok').hidden = !evek.length;
    if (!evek.length) {
      hely.appendChild(el('p', { class: 'm', text: 'Adj meg legalább egy ügyletet, és itt megjelenik az eredmény.' }));
      return;
    }
    var osszesEv = r.evek.map(function (e) { return e.ev; });
    if (osszesEv.indexOf(allapot.ev) < 0) allapot.ev = osszesEv[osszesEv.length - 1];
    osszesEv.forEach(function (y) {
      var b = el('button', { type: 'button', class: 'btn kis' + (y === allapot.ev ? ' on' : ''), text: y + '. adóév' });
      b.addEventListener('click', function () { allapot.ev = y; frissit(); });
      valaszto.appendChild(b);
    });
    var e = r.evek.filter(function (x) { return x.ev === allapot.ev; })[0];

    hely.appendChild(el('h3', { text: e.ev + '. adóév' + (e.elozmeny ? ' (bevallott előzmény)' : '') }));
    var g = el('div', { class: 'eredm' });
    g.appendChild(kartya('Bevétel', ft(e.bevetel), '', e.mentesDb ? 'mentes kis értékű ügyletek nélkül (' + e.mentesDb + ' db, ' + ft(e.mentesBevetel) + ')' : 'eladás és kriptós fizetés'));
    g.appendChild(kartya('Kiadás', ft(e.kiadas), '', 'vétel és igazolt díjak'));
    g.appendChild(kartya(e.eredmeny >= 0 ? 'Ügyleti nyereség (jövedelem)' : 'Ügyleti veszteség', ft(Math.abs(e.eredmeny)), e.eredmeny >= 0 ? 'up' : 'dn'));
    g.appendChild(kartya('Számított adó (15%)', ft(e.ado)));
    g.appendChild(kartya('Adókiegyenlítés', ft(e.kiegyenlites), '', 'korábbi veszteségből, ' + ft(e.plafon) + ' plafonig'));
    g.appendChild(kartya(e.fizetendo >= 0 ? 'Fizetendő kriptoadó' : 'Visszajáró adó', ft(Math.abs(e.fizetendo)), 'fo'));
    hely.appendChild(g);

    var szoveg = [];
    if (e.fizetendo > 0) szoveg.push('A ' + e.ev + '. évről szóló szja-bevallásban (határidő: ' + (e.ev + 1) + '. május 20.) a becsült fizetendő kriptoadó ' + ft(e.fizetendo) + '.');
    else if (e.fizetendo < 0) szoveg.push('A veszteséged miatt a korábbi két évben befizetett kriptoadóból becslés szerint ' + ft(-e.fizetendo) + ' adókiegyenlítésként visszaigényelhető.');
    else if (e.eredmeny < 0) szoveg.push('Az évben nincs fizetendő kriptoadó. A ' + ft(-e.eredmeny) + ' ügyleti veszteséget mindenképp vallsd be, mert csak így használhatod fel később.');
    else szoveg.push('Az évben nincs fizetendő kriptoadó.');
    if (e.fennmaradoVeszteseg > 0) szoveg.push('Az év végén még fel nem használt, későbbi években beszámítható veszteség: ' + ft(e.fennmaradoVeszteseg) + ' (adótartalma ' + ft(Math.floor(e.fennmaradoVeszteseg * 0.15)) + '). Ezt tájékoztató adatként a bevallásban is fel kell tüntetni, és érdemes nyilvántartani.');
    if (e.elveszoVeszteseg > 0) szoveg.push('A régi (2024-ig érvényes) szabály szerint ' + ft(e.elveszoVeszteseg) + ' veszteség ebben az évben kiesett volna a két éves ablakból; a 2025. adóévtől azonban a korábbi, bevallott veszteség is felhasználható, ezt a kalkulátor figyelembe veszi.');
    if (e.csereDb) szoveg.push(e.csereDb + ' kripto–kripto csere nem számít bele (nem adóköteles).');
    szoveg.forEach(function (s) { hely.appendChild(el('p', { text: s })); });

    // bevallási segéd
    var bev = el('div', { class: 'p' });
    bev.appendChild(el('h3', { text: 'A bevalláshoz (' + String(e.ev).slice(2) + 'SZJA)', style: 'margin-top:0' }));
    var sorok = [
      ['Kriptoeszközzel végrehajtott ügyletből származó jövedelem', e.nyereseg],
      ['Kriptoeszköz-ügyleti veszteség (ha az év eredménye negatív)', e.vesztesegEv],
      ['A jövedelem adója (15%)', e.ado],
      ['Érvényesített adókiegyenlítés', e.kiegyenlites],
      ['Még fel nem használt veszteség az év végén (tájékoztató adat)', e.fennmaradoVeszteseg]
    ];
    var t = el('table');
    sorok.forEach(function (s) { t.appendChild(el('tr', {}, [el('td', { text: s[0] }), el('td', { class: 'n', text: ft(s[1]) })])); });
    bev.appendChild(el('div', { class: 'tw' }, [t]));
    bev.appendChild(el('p', { class: 'm', text: 'A kriptojövedelem a bevallás 164. sorában szerepel (veszteség, jövedelem és adó külön oszlopban); a 2025. évi bevallástól a részletezés és a fel nem használt veszteség külön lapra kerül. A pontos sor- és oszlopszámot az adott évi NAV kitöltési útmutatóban ellenőrizd. A NAV bevallási tervezete ezeket az adatokat nem tartalmazza.' }));
    hely.appendChild(bev);

    // veszteség-nyilvántartás
    if (e.vesztesegNyilvantartas.length) {
      var ny = el('div', { class: 'p' });
      ny.appendChild(el('h3', { text: 'Veszteség-nyilvántartás ' + e.ev + ' végén', style: 'margin-top:0' }));
      var tt = el('table', {}, [el('thead', {}, [el('tr', {}, [el('th', { text: 'Keletkezés éve' }), el('th', { class: 'n', text: 'Bevallott veszteség' }), el('th', { class: 'n', text: 'Még fel nem használt' })])])]);
      e.vesztesegNyilvantartas.forEach(function (v) {
        tt.appendChild(el('tr', {}, [el('td', { text: String(v.ev) }), el('td', { class: 'n', text: ft(v.osszeg) }), el('td', { class: 'n', text: ft(v.maradek) })]));
      });
      ny.appendChild(el('div', { class: 'tw' }, [tt]));
      hely.appendChild(ny);
    }

    // évek áttekintése
    if (r.evek.length > 1) {
      var at = el('div', { class: 'tw' });
      var ta = el('table', {}, [el('thead', {}, [el('tr', {}, ['Év', 'Eredmény', 'Adó', 'Kiegyenlítés', 'Fizetendő / visszajár'].map(function (c, i) { return el('th', { class: i ? 'n' : '', text: c }); }))])]);
      r.evek.forEach(function (x) {
        ta.appendChild(el('tr', {}, [el('td', { text: String(x.ev) }), el('td', { class: 'n ' + (x.eredmeny >= 0 ? 'up' : 'dn'), text: ft(x.eredmeny) }), el('td', { class: 'n', text: ft(x.ado) }), el('td', { class: 'n', text: ft(x.kiegyenlites) }), el('td', { class: 'n', text: ft(x.fizetendo) })]));
      });
      at.appendChild(ta);
      hely.appendChild(el('h3', { text: 'Évek áttekintése' }));
      hely.appendChild(at);
    }
    r.figyelmeztetesek.forEach(function (f) { hely.appendChild(el('p', { class: 'figy', text: '⚠ ' + f })); });
    var hianyos = allapot.tetelek.filter(function (t) { return !t.datum || t.osszeg === '' || t.osszeg === undefined; }).length;
    if (hianyos) hely.appendChild(el('p', { class: 'figy', text: '⚠ ' + hianyos + ' sor hiányos (dátum vagy összeg nélkül), ezeket kihagytuk.' }));
    hely.appendChild(el('p', { class: 'm', text: 'Becslés, nem adótanácsadás. A bevallás előtt ellenőrizd a NAV útmutatójával vagy könyvelővel.' }));
  }

  function letolt(nev, szoveg) {
    var b = new Blob(['﻿' + szoveg], { type: 'text/csv;charset=utf-8' });
    var a = el('a', { href: URL.createObjectURL(b), download: nev });
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }

  function uzenet(szoveg, hibak) {
    var h = $('import-uzenet'); h.textContent = '';
    if (szoveg) h.appendChild(el('p', { class: 'figy', text: szoveg }));
    (hibak || []).slice(0, 8).forEach(function (x) { h.appendChild(el('p', { class: 'hiba', text: x })); });
    if (hibak && hibak.length > 8) h.appendChild(el('p', { class: 'hiba', text: '… és még ' + (hibak.length - 8) + ' hibás sor.' }));
  }

  // események
  $('uj-sor').addEventListener('click', function () {
    var ma = new Date().toISOString().slice(0, 10);
    allapot.tetelek.push({ datum: ma, tipus: 'vetel', osszeg: '', megj: '' });
    tetelTabla(); frissit();
    var sorok = $('tetelek').tBodies[0].rows;
    sorok[sorok.length - 1].querySelector('input.osszeg').focus();
  });
  $('uj-elozmeny').addEventListener('click', function () {
    var foglalt = allapot.elozmenyek.map(function (p) { return +p.ev; });
    var y = new Date().getFullYear() - 1;
    while (foglalt.indexOf(y) >= 0 && y > 2021) y--;
    allapot.elozmenyek.push({ ev: y, eredmeny: '', kiegyenlites: '' });
    elozmenyTabla(); frissit();
  });
  $('mentesseg').addEventListener('change', function () { allapot.mentesseg = $('mentesseg').checked; frissit(); });
  $('csv-fajl').addEventListener('change', function () {
    var f = this.files && this.files[0];
    if (!f) return;
    var r = new FileReader();
    r.onload = function () {
      var res = A.csvBeolvas(r.result);
      allapot.tetelek = allapot.tetelek.concat(res.tetelek);
      allapot.tetelek.sort(function (a, b) { return (a.datum || '').localeCompare(b.datum || ''); });
      uzenet(res.tetelek.length + ' ügylet betöltve' + (res.hibak.length ? ', ' + res.hibak.length + ' sort nem tudtunk értelmezni:' : '.'), res.hibak);
      tetelTabla(); frissit();
    };
    r.readAsText(f, 'utf-8');
    this.value = '';
  });
  document.querySelector('label[for="csv-fajl"]').addEventListener('keydown', function (e) {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $('csv-fajl').click(); }
  });
  $('minta').addEventListener('click', function () {
    allapot.tetelek = [
      { datum: '2024-03-12', tipus: 'vetel', osszeg: 800000, megj: 'BTC' },
      { datum: '2024-11-20', tipus: 'eladas', osszeg: 450000, megj: 'BTC részben' },
      { datum: '2025-02-03', tipus: 'vetel', osszeg: 300000, megj: 'ETH' },
      { datum: '2025-05-15', tipus: 'csere', osszeg: 200000, megj: 'ETH → USDT' },
      { datum: '2025-12-01', tipus: 'eladas', osszeg: 1250000, megj: 'BTC' },
      { datum: '2025-12-01', tipus: 'koltseg', osszeg: 6000, megj: 'tőzsdei díj' },
      { datum: '2026-04-08', tipus: 'aru', osszeg: 25000, megj: 'ajándékkártya kriptóval' },
      { datum: '2026-09-22', tipus: 'eladas', osszeg: 600000, megj: 'USDT → EUR' }
    ];
    allapot.elozmenyek = [];
    uzenet('Mintaadatok betöltve. Írd át őket a sajátjaidra, vagy töröld őket.');
    tetelTabla(); elozmenyTabla(); frissit();
  });
  $('csv-sablon').addEventListener('click', function () {
    letolt('kripto-ado-sablon.csv', 'datum;tipus;osszeg;deviza;arfolyam;megjegyzes\n2026-01-15;vétel;500000;HUF;;BTC vásárlás\n2026-01-15;díj;2500;HUF;;tőzsdei díj\n2026-03-02;csere;200000;HUF;;BTC → ETH\n2026-06-30;eladás;1500;EUR;395,12;ETH eladás euróért\n');
  });
  $('torles').addEventListener('click', function () {
    if (!window.confirm('Biztosan törlöd az összes beírt ügyletet és előzményt ebből a böngészőből?')) return;
    allapot = { tetelek: [], elozmenyek: [], mentesseg: true, ev: null };
    try { localStorage.removeItem(KULCS); } catch (e) { /* nincs teendő */ }
    $('mentesseg').checked = true;
    uzenet('');
    tetelTabla(); elozmenyTabla(); frissit();
  });
  $('export').addEventListener('click', function () {
    if (!utolso) return;
    var s = 'ev;bevetel;kiadas;mentes_bevetel;eredmeny;ado_15;adokiegyenlites;fizetendo;fel_nem_hasznalt_veszteseg\n';
    utolso.evek.forEach(function (e) {
      s += [e.ev, e.bevetel, e.kiadas, e.mentesBevetel, e.eredmeny, e.ado, e.kiegyenlites, e.fizetendo, e.fennmaradoVeszteseg].join(';') + '\n';
    });
    s += '\n# Becslés a CRGG Radar kripto-adókalkulátorával (crggradar.hu/ado/), nem adótanácsadás.\n';
    letolt('kripto-ado-osszesito.csv', s);
  });
  $('nyomtat').addEventListener('click', function () { window.print(); });

  betolt();
  $('mentesseg').checked = allapot.mentesseg !== false;
  if (!allapot.tetelek.length) allapot.tetelek.push({ datum: new Date().toISOString().slice(0, 10), tipus: 'vetel', osszeg: '', megj: '' });
  tetelTabla(); elozmenyTabla(); frissit();
})();
