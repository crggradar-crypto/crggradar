// CRGG Radar – magyar kripto-adókalkulátor, számítási rész.
// Minden a látogató böngészőjében fut, adat nem megy ki. A Node-os teszt (tests/ado_szamitas.test.js) is ezt tölti be.
//
// A számítás a Szja tv. 67/C. §-a szerinti „éves pénzforgalmi” logikát követi:
//  - bevétel: amit az évben kriptóért kaptál hagyományos pénzben, áruban vagy szolgáltatásban (szokásos piaci érték),
//  - kiadás: amit az évben kriptó megszerzésére fordítottál (vételár), plusz az igazolt díjak, jutalékok,
//  - kripto–kripto csere: nem bevétel és nem kiadás,
//  - ügyleti nyereség = bevétel − kiadás, adója 15%; negatív eredmény = ügyleti veszteség,
//  - adókiegyenlítés: a fel nem használt bevallott veszteség 15%-a, legfeljebb az adóévben és az előző két évben
//    bevallott kriptojövedelem adója, csökkentve az ezekben az években már érvényesített adókiegyenlítéssel.
//    2024-ig csak az adóév és az előző két év vesztesége számított; a 2025. adóévtől bármely korábbi, bevallott
//    és még fel nem használt veszteség (a 2025 őszi adócsomag szerint).
//  - kis értékű ügylet: a bevétel mentes, ha legfeljebb a minimálbér 10%-a, aznap nincs más ilyen bevétel,
//    és az évi ilyen bevételek összege legfeljebb a minimálbér. Ha ez az évi összeg túllépi a minimálbért,
//    óvatosságból egyiket sem vesszük mentesnek.
(function (gyoker) {
  'use strict';

  var ADOKULCS = 0.15;
  var ELSO_EV = 2021; // ügyleti veszteséget először a 2021. évi bevallásban lehetett feltüntetni
  var KORLATLAN_VESZTESEG_EV = 2025; // ettől az adóévtől nincs időkorlát a veszteségre
  // Havi minimálbér (Ft), a kis értékű ügylet határához. Ismeretlen évre a legutóbbi ismert értéket használjuk.
  var MINIMALBER = { 2021: 167400, 2022: 200000, 2023: 232000, 2024: 266800, 2025: 290800, 2026: 322800 };

  var TIPUSOK = {
    vetel: { nev: 'Vétel (pénzért kripto)', irany: 'kiadas' },
    koltseg: { nev: 'Díj, jutalék', irany: 'kiadas' },
    eladas: { nev: 'Eladás (kripto pénzért)', irany: 'bevetel' },
    aru: { nev: 'Fizetés kriptóval (áru, szolgáltatás)', irany: 'bevetel' },
    csere: { nev: 'Kripto–kripto csere', irany: 'semleges' }
  };

  // Szöveges típus (CSV-ből) → belső kód
  var TIPUS_SZINONIMAK = {
    vetel: ['vetel', 'vasarlas', 'buy', 'purchase', 'deposit-buy', 'vesz'],
    koltseg: ['koltseg', 'dij', 'jutalek', 'fee', 'fees', 'commission'],
    eladas: ['eladas', 'elad', 'sell', 'sale', 'penzre valtas', 'withdraw-sell'],
    aru: ['aru', 'szolgaltatas', 'fizetes', 'payment', 'spend', 'vasarlas kriptoval', 'aru/szolgaltatas'],
    csere: ['csere', 'swap', 'convert', 'kripto-kripto', 'kripto csere', 'trade']
  };

  function ekezetNelkul(s) {
    return String(s || '').toLowerCase().trim()
      .replace(/[áàâä]/g, 'a').replace(/[éèêë]/g, 'e').replace(/[íìîï]/g, 'i')
      .replace(/[óòôöő]/g, 'o').replace(/[úùûüű]/g, 'u').replace(/–|—/g, '-');
  }

  function tipusFelismeres(s) {
    var t = ekezetNelkul(s);
    if (TIPUSOK[t]) return t;
    for (var kod in TIPUS_SZINONIMAK) {
      if (TIPUS_SZINONIMAK[kod].indexOf(t) >= 0) return kod;
    }
    // részleges egyezés: „Eladás (EUR)”, „Buy BTC” stb.
    for (kod in TIPUS_SZINONIMAK) {
      var l = TIPUS_SZINONIMAK[kod];
      for (var i = 0; i < l.length; i++) if (l[i].length > 3 && t.indexOf(l[i]) === 0) return kod;
    }
    return null;
  }

  // „1 234 567,89”, „1.234.567,89”, „1,234,567.89”, „1234567.89”, „150 000 Ft” → szám
  function szamErtelmezes(s) {
    if (typeof s === 'number') return isFinite(s) ? s : NaN;
    var t = String(s || '').replace(/ft|huf|eur|usd|€|\$/gi, '').replace(/[\s  ']/g, '');
    if (!t) return NaN;
    var vesszo = t.lastIndexOf(','), pont = t.lastIndexOf('.');
    if (vesszo >= 0 && pont >= 0) {
      if (vesszo > pont) t = t.replace(/\./g, '').replace(',', '.');
      else t = t.replace(/,/g, '');
    } else if (vesszo >= 0) {
      // egyetlen vessző tizedesjel, több vessző ezres elválasztó
      t = (t.split(',').length > 2) ? t.replace(/,/g, '') : t.replace(',', '.');
    } else if (pont >= 0 && t.split('.').length > 2) {
      t = t.replace(/\./g, '');
    }
    if (!/^-?\d+(\.\d+)?$/.test(t)) return NaN;
    return parseFloat(t);
  }

  // ÉÉÉÉ-HH-NN, ÉÉÉÉ.HH.NN., ÉÉÉÉ/HH/NN, NN.HH.ÉÉÉÉ, időponttal is → 'ÉÉÉÉ-HH-NN'
  function datumErtelmezes(s) {
    var t = String(s || '').trim();
    var m = t.match(/^(\d{4})[-.\/ ]\s*(\d{1,2})[-.\/ ]\s*(\d{1,2})/);
    if (!m) {
      var m2 = t.match(/^(\d{1,2})[-.\/](\d{1,2})[-.\/](\d{4})/);
      if (m2) m = [m2[0], m2[3], m2[2], m2[1]];
    }
    if (!m) return null;
    var e = +m[1], h = +m[2], n = +m[3];
    if (h < 1 || h > 12 || n < 1 || n > 31 || e < 2009 || e > 2100) return null;
    return e + '-' + (h < 10 ? '0' : '') + h + '-' + (n < 10 ? '0' : '') + n;
  }

  function minimalber(ev) {
    if (MINIMALBER[ev]) return MINIMALBER[ev];
    var evek = Object.keys(MINIMALBER).map(Number).sort();
    return ev < evek[0] ? MINIMALBER[evek[0]] : MINIMALBER[evek[evek.length - 1]];
  }

  // A 2021 előtti ügyleteket a NAV tájékoztatója szerint összesítve, a 2022. évi eredményben lehet figyelembe venni.
  function adoEv(datum) {
    var ev = +datum.slice(0, 4);
    return ev < ELSO_EV ? 2022 : ev;
  }

  function kerekit(x) { return Math.round(x); }

  /**
   * tetelek: [{datum:'2025-03-01', tipus:'vetel'|'koltseg'|'eladas'|'aru'|'csere', osszeg: Ft}]
   * elozmenyek: [{ev, eredmeny, kiegyenlites}] – a korábban már bevallott évek (eredmeny: + nyereség, − veszteség;
   *   kiegyenlites: abban az évben ténylegesen érvényesített adókiegyenlítés, ha ismert). Ha egy évre előzmény van,
   *   az felülírja az arra az évre beírt tételeket.
   * opciok: {mentesseg: true}
   */
  function szamol(tetelek, elozmenyek, opciok) {
    opciok = opciok || {};
    var mentesseg = opciok.mentesseg !== false;
    var evek = {};
    var figyelmeztetesek = [];

    function ev(e) {
      if (!evek[e]) evek[e] = { ev: e, bevetel: 0, kiadas: 0, mentesBevetel: 0, mentesDb: 0, csereDb: 0, tetelDb: 0, elozmeny: false };
      return evek[e];
    }

    // 1. tételek évekre bontva, a kis értékű ügyletek kiszűrésével
    var bevetelekNaponta = {};
    (tetelek || []).forEach(function (t) {
      if (!t || !t.datum || !TIPUSOK[t.tipus]) return;
      var o = +t.osszeg;
      if (!(o >= 0)) return;
      var e = ev(adoEv(t.datum));
      e.tetelDb++;
      var irany = TIPUSOK[t.tipus].irany;
      if (irany === 'kiadas') e.kiadas += o;
      else if (irany === 'semleges') e.csereDb++;
      else {
        e.bevetel += o;
        (bevetelekNaponta[t.datum] = bevetelekNaponta[t.datum] || []).push(o);
      }
    });

    if (mentesseg) {
      var jeloltek = {};
      Object.keys(bevetelekNaponta).forEach(function (nap) {
        var l = bevetelekNaponta[nap];
        var e = adoEv(nap);
        if (l.length === 1 && l[0] <= minimalber(+nap.slice(0, 4)) * 0.1 && l[0] > 0) {
          (jeloltek[e] = jeloltek[e] || []).push({ nap: nap, osszeg: l[0] });
        }
      });
      Object.keys(jeloltek).forEach(function (e) {
        var osszes = jeloltek[e].reduce(function (a, b) { return a + b.osszeg; }, 0);
        var mb = minimalber(+e);
        if (osszes <= mb) {
          evek[e].mentesBevetel = osszes;
          evek[e].mentesDb = jeloltek[e].length;
          evek[e].bevetel -= osszes;
        } else {
          figyelmeztetesek.push(e + ': a kis értékű ügyletek együtt ' + kerekit(osszes) + ' Ft-ot tesznek ki, ez több a minimálbérnél (' + mb + ' Ft), ezért egyiket sem vettük mentesnek.');
        }
      });
    }

    // 2. előzmények (korábban bevallott évek)
    var kezzelKiegyenlites = {};
    (elozmenyek || []).forEach(function (p) {
      if (!p || !(+p.ev >= ELSO_EV)) return;
      var e = ev(+p.ev);
      if (e.tetelDb) figyelmeztetesek.push(p.ev + ': erre az évre előzményt is megadtál, ezért az évre beírt tételek helyett a bevallott eredményt használtuk.');
      var r = +p.eredmeny || 0;
      e.bevetel = r > 0 ? r : 0;
      e.kiadas = r < 0 ? -r : 0;
      e.mentesBevetel = 0; e.mentesDb = 0;
      e.elozmeny = true;
      if (p.kiegyenlites !== undefined && p.kiegyenlites !== null && p.kiegyenlites !== '' && isFinite(+p.kiegyenlites)) {
        kezzelKiegyenlites[+p.ev] = Math.max(0, +p.kiegyenlites);
      }
    });

    var lista = Object.keys(evek).map(Number).sort(function (a, b) { return a - b; });
    if (!lista.length) return { evek: [], figyelmeztetesek: figyelmeztetesek, veszteseg: [] };
    // a hiányzó közbülső éveket is kitöltjük (nulla eredménnyel), hogy a két éves ablak jó legyen
    for (var y = lista[0]; y <= lista[lista.length - 1]; y++) ev(y);
    lista = Object.keys(evek).map(Number).sort(function (a, b) { return a - b; });

    // 3. évenkénti eredmény, adó, adókiegyenlítés
    var veszteseg = []; // [{ev, osszeg, maradek}]
    var ado = {}, kieg = {};
    lista.forEach(function (y) {
      var e = evek[y];
      e.bevetel = kerekit(e.bevetel);
      e.kiadas = kerekit(e.kiadas);
      e.eredmeny = e.bevetel - e.kiadas;
      e.nyereseg = Math.max(0, e.eredmeny);
      e.vesztesegEv = Math.max(0, -e.eredmeny);
      e.ado = kerekit(e.nyereseg * ADOKULCS);
      ado[y] = e.ado;
      if (e.vesztesegEv > 0) veszteseg.push({ ev: y, osszeg: e.vesztesegEv, maradek: e.vesztesegEv });

      var legkorabbi = y >= KORLATLAN_VESZTESEG_EV ? ELSO_EV : y - 2;
      var felhasznalhato = veszteseg.filter(function (v) { return v.ev >= legkorabbi && v.ev <= y && v.maradek > 0; });
      var vesztesegAdotartalom = Math.floor(felhasznalhato.reduce(function (a, v) { return a + v.maradek; }, 0) * ADOKULCS);
      var plafon = (ado[y] || 0) + (ado[y - 1] || 0) + (ado[y - 2] || 0) - (kieg[y - 1] || 0) - (kieg[y - 2] || 0);
      plafon = Math.max(0, plafon);
      var k = Math.min(vesztesegAdotartalom, plafon);
      if (kezzelKiegyenlites[y] !== undefined) k = Math.min(kezzelKiegyenlites[y], Math.floor(veszteseg.reduce(function (a, v) { return a + (v.ev <= y ? v.maradek : 0); }, 0) * ADOKULCS));
      kieg[y] = k;

      // a felhasznált veszteség levonása, a legrégebbitől kezdve
      var kell = k / ADOKULCS;
      var forrasok = kezzelKiegyenlites[y] !== undefined ? veszteseg.filter(function (v) { return v.ev <= y; }) : felhasznalhato;
      forrasok.forEach(function (v) {
        if (kell <= 0) return;
        var le = Math.min(v.maradek, kell);
        v.maradek = kerekit(v.maradek - le);
        kell -= le;
      });

      e.vesztesegAdotartalom = vesztesegAdotartalom;
      e.plafon = plafon;
      e.kiegyenlites = k;
      e.fizetendo = e.ado - k; // negatív: visszajáró adó (a korábbi években befizetettből)
      var kovLegkorabbi = (y + 1) >= KORLATLAN_VESZTESEG_EV ? ELSO_EV : y - 1;
      e.fennmaradoVeszteseg = veszteseg.reduce(function (a, v) { return a + (v.ev >= kovLegkorabbi ? v.maradek : 0); }, 0);
      e.elveszoVeszteseg = veszteseg.reduce(function (a, v) { return a + (v.ev === y - 2 && y + 1 < KORLATLAN_VESZTESEG_EV ? v.maradek : 0); }, 0);
      e.vesztesegNyilvantartas = veszteseg.filter(function (v) { return v.ev <= y; }).map(function (v) { return { ev: v.ev, osszeg: v.osszeg, maradek: v.maradek }; });
    });

    return {
      evek: lista.map(function (y) { return evek[y]; }),
      figyelmeztetesek: figyelmeztetesek,
      veszteseg: veszteseg
    };
  }

  // CSV → tételek. Elválasztó: ; , vagy tab. Fejléc (nem kötelező): datum, tipus, osszeg, [deviza], [arfolyam], [megjegyzes]
  function csvBeolvas(szoveg) {
    var sorok = String(szoveg || '').replace(/^﻿/, '').split(/\r?\n/).filter(function (s) { return s.trim(); });
    if (!sorok.length) return { tetelek: [], hibak: ['Üres fájl.'] };
    var elso = sorok[0];
    var elv = [';', '\t', ','].sort(function (a, b) { return elso.split(b).length - elso.split(a).length; })[0];
    function bont(sor) {
      var ki = [], akt = '', idezet = false;
      for (var i = 0; i < sor.length; i++) {
        var c = sor[i];
        if (c === '"') { if (idezet && sor[i + 1] === '"') { akt += '"'; i++; } else idezet = !idezet; }
        else if (c === elv && !idezet) { ki.push(akt); akt = ''; }
        else akt += c;
      }
      ki.push(akt);
      return ki.map(function (x) { return x.trim(); });
    }
    var oszlop = { datum: 0, tipus: 1, osszeg: 2, deviza: -1, arfolyam: -1, megjegyzes: -1 };
    var fej = bont(sorok[0]).map(ekezetNelkul);
    var kezdo = 0;
    if (!datumErtelmezes(bont(sorok[0])[0] || '')) {
      kezdo = 1;
      var keres = {
        datum: ['datum', 'date', 'ido', 'time', 'nap'],
        tipus: ['tipus', 'type', 'muvelet', 'side'],
        osszeg: ['osszeg', 'osszeg (ft)', 'ft', 'huf', 'amount', 'ertek', 'forintertek', 'osszeg_ft', 'value'],
        deviza: ['deviza', 'currency', 'penznem'],
        arfolyam: ['arfolyam', 'rate', 'mnb arfolyam'],
        megjegyzes: ['megjegyzes', 'note', 'notes', 'leiras', 'comment']
      };
      Object.keys(keres).forEach(function (k) {
        var idx = fej.findIndex(function (f) { return keres[k].indexOf(f) >= 0; });
        if (idx < 0) idx = fej.findIndex(function (f) { return keres[k].some(function (x) { return x.length > 2 && f.indexOf(x) === 0; }); });
        if (idx >= 0) oszlop[k] = idx;
      });
    }
    var tetelek = [], hibak = [];
    for (var i = kezdo; i < sorok.length; i++) {
      var c = bont(sorok[i]);
      var d = datumErtelmezes(c[oszlop.datum]);
      var t = tipusFelismeres(c[oszlop.tipus]);
      var o = szamErtelmezes(c[oszlop.osszeg]);
      var dev = oszlop.deviza >= 0 ? (c[oszlop.deviza] || '').toUpperCase() : 'HUF';
      if (dev && dev !== 'HUF' && dev !== 'FT') {
        var a = oszlop.arfolyam >= 0 ? szamErtelmezes(c[oszlop.arfolyam]) : NaN;
        if (!(a > 0)) { hibak.push((i + 1) + '. sor: ' + dev + ' összeghez hiányzik az árfolyam (Ft/' + dev + ').'); continue; }
        o = o * a;
      }
      if (!d || !t || !(o >= 0)) {
        hibak.push((i + 1) + '. sor: nem értelmezhető (' + (!d ? 'dátum' : !t ? 'típus' : 'összeg') + ').');
        continue;
      }
      tetelek.push({ datum: d, tipus: t, osszeg: kerekit(Math.abs(o)), megj: oszlop.megjegyzes >= 0 ? (c[oszlop.megjegyzes] || '') : '' });
    }
    return { tetelek: tetelek, hibak: hibak };
  }

  var api = {
    ADOKULCS: ADOKULCS, MINIMALBER: MINIMALBER, TIPUSOK: TIPUSOK,
    szamol: szamol, csvBeolvas: csvBeolvas, szamErtelmezes: szamErtelmezes,
    datumErtelmezes: datumErtelmezes, tipusFelismeres: tipusFelismeres, minimalber: minimalber
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else gyoker.CRGGAdo = api;
})(this);
