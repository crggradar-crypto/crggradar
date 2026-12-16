// CRGG Akadémia – mini kvíz és haladáskövetés. A haladás csak a látogató böngészőjében (localStorage) tárolódik,
// nincs regisztráció, süti vagy adatküldés. Ha a tárolás nem elérhető (pl. privát mód), a kvíz akkor is működik.
(function () {
  'use strict';
  var KULCS = 'crgg-akademia-v1';
  document.documentElement.classList.add('js');

  function olvas() {
    try { return JSON.parse(localStorage.getItem(KULCS)) || {}; } catch (e) { return {}; }
  }
  function ir(adat) {
    try { localStorage.setItem(KULCS, JSON.stringify(adat)); } catch (e) { /* nem baj */ }
  }
  function kesz(slug) {
    var a = olvas();
    a[slug] = Date.now();
    ir(a);
  }

  // ---------- lecke ----------
  var lecke = document.querySelector('main.lecke');
  if (lecke) {
    var slug = lecke.getAttribute('data-lecke');
    var jel = lecke.querySelector('.kesz-jel');
    var gomb = lecke.querySelector('.lepes .kesz');
    var eredmeny = lecke.querySelector('.kviz-eredmeny');
    var kerdesek = Array.prototype.slice.call(lecke.querySelectorAll('.kq'));
    var joValasz = 0, megvalaszolt = 0;

    function frissit() {
      var el = !!olvas()[slug];
      if (jel) jel.hidden = !el;
      if (gomb) gomb.hidden = el;
    }

    kerdesek.forEach(function (q) {
      var jo = +q.getAttribute('data-jo');
      var vissza = q.querySelector('.vissza');
      var magyar = q.querySelector('details .mg');
      var gombok = Array.prototype.slice.call(q.querySelectorAll('.v'));
      gombok.forEach(function (b) {
        b.addEventListener('click', function () {
          var i = +b.getAttribute('data-i');
          gombok.forEach(function (x) { x.disabled = true; });
          gombok[jo].classList.add('jo');
          megvalaszolt++;
          if (i === jo) {
            joValasz++;
            vissza.className = 'vissza jo';
            vissza.textContent = 'Helyes! ' + (magyar ? magyar.textContent : '');
          } else {
            b.classList.add('rossz');
            vissza.className = 'vissza rossz';
            vissza.textContent = 'Nem egészen. A helyes válasz kiemelve. ' + (magyar ? magyar.textContent : '');
          }
          if (megvalaszolt === kerdesek.length) {
            if (joValasz === kerdesek.length) {
              kesz(slug);
              frissit();
              eredmeny.textContent = 'Szép munka, mindhárom válasz helyes! A leckét elvégzettnek jelöltük.';
            } else {
              eredmeny.innerHTML = '';
              eredmeny.appendChild(document.createTextNode(joValasz + '/' + kerdesek.length + ' helyes válasz. Olvasd át még egyszer a leckét, aztán '));
              var ujra = document.createElement('button');
              ujra.type = 'button';
              ujra.className = 'gomb';
              ujra.textContent = 'próbáld újra';
              ujra.addEventListener('click', function () { location.reload(); });
              eredmeny.appendChild(ujra);
            }
          }
        });
      });
    });

    if (gomb) {
      gomb.addEventListener('click', function () { kesz(slug); frissit(); });
    }
    frissit();
  }

  // ---------- központi oldal ----------
  var kp = document.querySelector('main.kp');
  if (kp) {
    var adat = olvas();
    var elemek = Array.prototype.slice.call(kp.querySelectorAll('.leckek li[data-lecke]'));
    var n = elemek.length, db = 0, elso = null;
    elemek.forEach(function (li) {
      var s = li.getAttribute('data-lecke');
      if (adat[s]) { li.classList.add('kesz'); db++; } else if (!elso) { elso = li; }
    });
    Array.prototype.slice.call(kp.querySelectorAll('.szint-k')).forEach(function (sz) {
      var l = sz.querySelectorAll('.leckek li[data-lecke]').length, k = sz.querySelectorAll('.leckek li[data-lecke].kesz').length;
      var c = sz.querySelector('.szint-db');
      if (c && k) c.textContent = k + '/' + l + ' lecke kész' + (k === l ? ' ✓' : '');
    });
    var h = kp.querySelector('.halad');
    if (h && db) {
      h.hidden = false;
      h.querySelector('.halad-t').textContent = db + '/' + n + ' lecke elvégezve';
      var sav = h.querySelector('.sav');
      sav.setAttribute('aria-valuenow', db);
      sav.querySelector('i').style.width = Math.round(db / n * 100) + '%';
      var tov = h.querySelector('.halad-tov');
      if (elso) {
        tov.href = elso.querySelector('a').getAttribute('href');
        tov.textContent = 'Folytatás: ' + elso.querySelector('.lc').textContent + ' →';
      } else {
        tov.hidden = true;
      }
    }
  }
  // ---------- szintzáró kvíz ----------
  var zaro = document.querySelector('main.zaro');
  if (zaro) {
    var szint = zaro.getAttribute('data-szint');
    var atmeno = +zaro.getAttribute('data-atmeno');
    var osszes = [];
    try { osszes = JSON.parse(document.getElementById('kerdesek').textContent); } catch (e) { osszes = []; }
    var doboz = document.getElementById('zk');
    var ered = document.getElementById('ze');
    var keveres = function (t) {
      t = t.slice();
      for (var i = t.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var x = t[i]; t[i] = t[j]; t[j] = x; }
      return t;
    };
    var el = function (tag, cls, szoveg) {
      var x = document.createElement(tag);
      if (cls) x.className = cls;
      if (szoveg != null) x.textContent = szoveg;
      return x;
    };
    var indit = function () {
      // 5 új kérdés és 3 a leckék mini kvízeiből, hogy ne lehessen csupán emlékezetből kitölteni
      var uj = keveres(osszes.filter(function (k) { return k.u; })).slice(0, 5);
      var regi = keveres(osszes.filter(function (k) { return !k.u; })).slice(0, 8 - uj.length);
      var kerdesek = keveres(uj.concat(regi));
      var jo = 0, kesz = 0;
      doboz.innerHTML = '';
      doboz.hidden = false;
      ered.hidden = true;
      kerdesek.forEach(function (k, n) {
        var q = el('div', 'kq');
        var p = el('p', 'kk');
        p.appendChild(el('b', null, (n + 1) + '. '));
        p.appendChild(document.createTextNode(k.q));
        q.appendChild(p);
        var vv = el('div', 'vv');
        var sorrend = keveres(k.a.map(function (_, i) { return i; }));
        var gombok = [];
        var vissza = el('p', 'vissza');
        sorrend.forEach(function (i) {
          var b = el('button', 'v', k.a[i]);
          b.type = 'button';
          b.addEventListener('click', function () {
            gombok.forEach(function (x) { x.b.disabled = true; if (x.i === k.j) x.b.classList.add('jo'); });
            kesz++;
            if (i === k.j) { jo++; vissza.className = 'vissza jo'; vissza.textContent = 'Helyes! ' + k.m; }
            else {
              b.classList.add('rossz');
              vissza.className = 'vissza rossz';
              vissza.textContent = 'Nem egészen. ' + k.m + ' ';
              var a = el('a', null, 'Ismétlés: ' + k.c + ' →');
              a.href = '/akademia/' + k.l + '/';
              vissza.appendChild(a);
            }
            if (kesz === kerdesek.length) vege(jo, kerdesek.length);
          });
          gombok.push({ b: b, i: i });
          vv.appendChild(b);
        });
        q.appendChild(vv);
        q.appendChild(vissza);
        doboz.appendChild(q);
      });
    };
    var vege = function (jo, n) {
      ered.hidden = false;
      var siker = jo >= atmeno;
      ered.querySelector('.eredm-c').textContent = siker
        ? jo + '/' + n + ' helyes válasz. Gratulálunk, megszerezted ' + (szint === '1' ? 'az ' : 'a ') + szint + '. szint jelvényét!'
        : jo + '/' + n + ' helyes válasz. A jelvényhez legalább ' + atmeno + ' kell. Nézd át a pirossal jelölt leckéket, és próbáld újra!';
      ered.querySelector('.siker').hidden = !siker;
      if (siker) {
        var a = olvas();
        a['szint-' + szint] = Date.now();
        ir(a);
      }
      ered.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
    ered.querySelector('.ujra').addEventListener('click', function () { indit(); doboz.scrollIntoView({ behavior: 'smooth' }); });
    var megoszt = ered.querySelector('.megoszt');
    if (navigator.share && megoszt) {
      megoszt.hidden = false;
      megoszt.addEventListener('click', function () {
        navigator.share({
          title: 'CRGG Akadémia ' + szint + '. szint',
          text: 'Teljesítettem a CRGG Akadémia ' + szint + '. szintjét! Te mennyit tudsz a kriptóról?',
          url: 'https://crggradar.hu/akademia/jelveny/' + szint + '/'
        }).catch(function () {});
      });
    }
    if (osszes.length) indit();
  }

  // ---------- központi oldal: jelvények és szintzárók ----------
  if (kp) {
    var mentes = olvas();
    Array.prototype.slice.call(kp.querySelectorAll('.jv')).forEach(function (j) {
      if (mentes['szint-' + j.getAttribute('data-szint')]) {
        j.classList.add('megvan');
        j.querySelector('em').textContent = 'Megszerezve ✓';
      }
    });
    Array.prototype.slice.call(kp.querySelectorAll('li[data-zaro]')).forEach(function (li) {
      if (mentes['szint-' + li.getAttribute('data-zaro')]) li.classList.add('kesz');
    });
  }
})();
