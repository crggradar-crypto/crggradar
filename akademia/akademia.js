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
      var l = sz.querySelectorAll('.leckek li').length, k = sz.querySelectorAll('.leckek li.kesz').length;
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
})();
