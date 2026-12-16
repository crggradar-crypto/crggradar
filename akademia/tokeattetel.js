// CRGG Akadémia – tőkeáttétel-csúszka a „Long, short, tőkeáttétel, likvidáció” leckében.
// Egyszerűsített számítás: díj, funding és fenntartási letét nélkül, ezért a valódi likvidáció valamivel hamarabb jön.
// Nem küld és nem tárol adatot.
(function () {
  'use strict';
  var d = document.getElementById('ta');
  if (!d) return;
  var LETET = 100000; // Ft
  var ATTETEL = [1, 2, 3, 4, 5, 7, 10, 15, 20, 25, 50, 100];
  var MAX = 60; // a rajz függőleges tartománya: ±60%
  var $ = function (id) { return document.getElementById(id); };
  var elt = $('ta-att'), mozg = $('ta-mozg'), rajz = $('ta-rajz');
  var irany = 1; // 1: long, -1: short
  var NB = '\u00a0';

  function szam(v, tized) {
    var s = Math.abs(v).toFixed(tized || 0).split('.');
    s[0] = s[0].replace(/\B(?=(\d{3})+(?!\d))/g, NB);
    return s.join(',').replace(/,0+$/, '');
  }
  function elojel(v) { return v > 0 ? '+' : v < 0 ? '−' : ''; }
  function ft(v) { return szam(Math.round(v)) + NB + 'Ft'; }

  function rajzol(x, m, hatar, kiutve) {
    var W = 320, H = 200, X0 = 8, X1 = 312;
    var y = function (p) { return H / 2 - p / MAX * (H / 2 - 8); };
    var liq = -irany * hatar;
    var latszik = hatar <= MAX;
    var pont = [], vege = null, N = 90, i, t, p;
    for (i = 0; i <= N; i++) {
      t = i / N;
      // hullámzó út a végső mozgásig; sosem megy túl rajta, és nem lép át az ellenkező oldalra
      p = m * Math.max(0, Math.min(1, t + t * (1 - t) * (0.4 * Math.sin(t * 17) + 0.3 * Math.sin(t * 41))));
      if (kiutve && p * irany <= -hatar) { p = liq; vege = [X0 + (X1 - X0) * t, y(p)]; pont.push(vege); break; }
      pont.push([X0 + (X1 - X0) * t, y(p)]);
    }
    var utolso = pont[pont.length - 1];
    var szin = kiutve ? 'var(--down)' : m * irany < 0 ? 'var(--gold)' : 'var(--neon)';
    var s = '';
    if (latszik) {
      var yl = y(liq);
      s += '<rect x="0" width="' + W + '" y="' + (irany > 0 ? yl : 0) + '" height="' + (irany > 0 ? H - yl : yl) + '" fill="rgba(255,107,107,.13)"/>' +
        '<line x1="0" x2="' + W + '" y1="' + yl + '" y2="' + yl + '" stroke="var(--down)" stroke-width="1.5" stroke-dasharray="6 4"/>' +
        '<text x="8" y="' + (irany > 0 ? Math.min(yl + 15, H - 5) : Math.max(yl - 6, 13)) + '" fill="var(--down)" font-size="12">Likvidáció: ' + elojel(liq) + szam(hatar, 1) + '%</text>';
    }
    s += '<line x1="0" x2="' + W + '" y1="' + H / 2 + '" y2="' + H / 2 + '" stroke="var(--muted)" stroke-opacity=".6"/>' +
      '<text x="' + (W - 8) + '" y="' + (m > 0 ? H / 2 + 15 : H / 2 - 6) + '" text-anchor="end" fill="var(--muted)" font-size="12" stroke="var(--panel2)" stroke-width="4" paint-order="stroke">Belépési ár</text>' +
      '<polyline fill="none" stroke="' + szin + '" stroke-width="2.5" stroke-linejoin="round" points="' +
      pont.map(function (q) { return q[0].toFixed(1) + ',' + q[1].toFixed(1); }).join(' ') + '"/>';
    if (kiutve) {
      s += '<g stroke="var(--down)" stroke-width="3.5" stroke-linecap="round"><path d="M' + (utolso[0] - 6) + ' ' + (utolso[1] - 6) + 'l12 12m0-12l-12 12"/></g>';
    } else {
      s += '<circle cx="' + utolso[0] + '" cy="' + utolso[1] + '" r="4.5" fill="' + szin + '"/>';
    }
    rajz.innerHTML = s;
    rajz.setAttribute('aria-label', 'Az ár útja a belépési ártól: ' + elojel(m) + szam(m, 1) + '%. ' +
      (kiutve ? 'Elérte a likvidációs szintet.' : 'Nem érte el a likvidációs szintet.'));
  }

  function frissit() {
    var x = ATTETEL[+elt.value], m = +mozg.value;
    var hatar = 100 / x; // ennyi ellenirányú mozgás viszi el a letétet
    var eredm = irany * m * x / 100; // a letét arányában
    var kiutve = eredm <= -1 + 1e-9;
    var marad = kiutve ? 0 : LETET * (1 + eredm);
    var szo = irany > 0 ? 'esés' : 'emelkedés';

    $('ta-att-ki').textContent = x + 'x';
    $('ta-mozg-ki').textContent = elojel(m) + szam(m, 1) + '%';
    elt.setAttribute('aria-valuetext', x + '-szeres');
    mozg.setAttribute('aria-valuetext', (m < 0 ? 'mínusz ' : m > 0 ? 'plusz ' : '') + szam(m, 1) + ' százalék');

    $('ta-poz').textContent = ft(LETET * x);
    $('ta-hatar').textContent = 'kb. ' + szam(hatar, 1) + '% ' + szo;
    $('ta-marad').textContent = ft(marad);
    $('ta-marad').className = kiutve || eredm < 0 ? 'rossz' : eredm > 0 ? 'jo' : '';

    var u;
    if (kiutve) {
      u = 'Likvidálva: a tőzsde lezárta a pozíciót, a letéted elveszett. Ha az ár később visszafordul, az már nem segít rajtad.';
    } else if (m === 0) {
      u = x === 1 ? 'Tőkeáttétel nélkül az ár 1%-os mozgása a pénzednek is 1%-a.' : 'Az ár minden 1%-os mozgása ' + x + '%-ot jelent a letéteden.';
    } else {
      u = 'Az ár ' + szam(m, 1) + '%-ot ' + (m > 0 ? 'emelkedett' : 'esett') + ', a letéted ' + szam(eredm * 100, 1) + '%-ot ' + (eredm > 0 ? 'nőtt.' : 'csökkent.');
    }
    if (eredm > 0 && x >= 5) u += ' De csak ha közben sosem mozdult ellened ' + szam(hatar, 1) + '%-ot.';
    else if (!kiutve && x >= 20) u += ' Ennél az áttételnél egy átlagos napi ármozgás is elviheti az egészet.';
    $('ta-uzenet').textContent = u;
    d.classList.toggle('kiutve', kiutve);
    rajzol(x, m, hatar, kiutve);
  }

  Array.prototype.slice.call(d.querySelectorAll('[data-irany]')).forEach(function (b) {
    b.addEventListener('click', function () {
      irany = +b.getAttribute('data-irany');
      Array.prototype.slice.call(d.querySelectorAll('[data-irany]')).forEach(function (z) { z.setAttribute('aria-pressed', String(z === b)); });
      frissit();
    });
  });
  elt.addEventListener('input', frissit);
  mozg.addEventListener('input', frissit);
  d.hidden = false;
  frissit();
})();
