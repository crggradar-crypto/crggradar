// Biztonsági gyorsteszt: csak a böngészőben számol, nem ment és nem küld semmit.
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
