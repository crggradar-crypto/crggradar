// CRGG Radar szótár – kereső. Ékezet- és kisbetű-független szűrés a fogalmak nevében és meghatározásában.
(function () {
  'use strict';
  var be = document.getElementById('kereso');
  var lista = document.getElementById('lista');
  var nincs = document.getElementById('nincs');
  if (!be || !lista) return;
  document.getElementById('ker').hidden = false;
  var norm = function (s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
  var elemek = Array.prototype.slice.call(lista.querySelectorAll('li')).map(function (li) {
    return { li: li, t: norm(li.textContent) };
  });
  function szur() {
    var q = norm(be.value.trim());
    var db = 0;
    elemek.forEach(function (x) {
      var ok = !q || x.t.indexOf(q) !== -1;
      x.li.hidden = !ok;
      if (ok) db++;
    });
    nincs.hidden = db > 0;
  }
  be.addEventListener('input', szur);
  var p = new URLSearchParams(location.search).get('q');
  if (p) { be.value = p; szur(); }
})();
