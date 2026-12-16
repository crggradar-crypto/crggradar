// A kripto-adókalkulátor számítási részének tesztjei. Futtatás: node tests/ado_szamitas.test.js
'use strict';
const assert = require('assert');
const path = require('path');
const A = require(path.join(__dirname, '..', 'ado', 'ado-szamitas.js'));

let db = 0;
function teszt(nev, fn) { fn(); db++; console.log('ok -', nev); }
const ev = (r, y) => r.evek.find(e => e.ev === y);

teszt('egyszerű éves nyereség: bevétel − kiadás, 15%', () => {
  const r = A.szamol([
    { datum: '2026-02-01', tipus: 'vetel', osszeg: 2000000 },
    { datum: '2026-09-01', tipus: 'eladas', osszeg: 3000000 },
  ]);
  const e = ev(r, 2026);
  assert.strictEqual(e.eredmeny, 1000000);
  assert.strictEqual(e.ado, 150000);
  assert.strictEqual(e.fizetendo, 150000);
});

teszt('a díj kiadás, a kripto–kripto csere semleges', () => {
  const r = A.szamol([
    { datum: '2026-02-01', tipus: 'vetel', osszeg: 1000000 },
    { datum: '2026-02-01', tipus: 'koltseg', osszeg: 10000 },
    { datum: '2026-03-01', tipus: 'csere', osszeg: 999999 },
    { datum: '2026-09-01', tipus: 'eladas', osszeg: 1500000 },
  ]);
  const e = ev(r, 2026);
  assert.strictEqual(e.eredmeny, 490000);
  assert.strictEqual(e.csereDb, 1);
});

teszt('a vétel abban az évben kiadás, amikor történt (nem párosítjuk az eladással)', () => {
  const r = A.szamol([
    { datum: '2024-05-01', tipus: 'vetel', osszeg: 1000000 },
    { datum: '2025-05-01', tipus: 'eladas', osszeg: 1200000 },
  ]);
  assert.strictEqual(ev(r, 2024).vesztesegEv, 1000000);
  assert.strictEqual(ev(r, 2025).nyereseg, 1200000);
  assert.strictEqual(ev(r, 2025).ado, 180000);
  // 2025-ben a 2024-es veszteség 15%-a (150 000) levonható, plafon a 2023–2025 adója (180 000)
  assert.strictEqual(ev(r, 2025).kiegyenlites, 150000);
  assert.strictEqual(ev(r, 2025).fizetendo, 30000);
  assert.strictEqual(ev(r, 2025).fennmaradoVeszteseg, 0);
});

teszt('régi szabály (2024-ig): csak az előző két év vesztesége', () => {
  const r = A.szamol([], [
    { ev: 2021, eredmeny: -1000000 },
    { ev: 2022, eredmeny: 0 },
    { ev: 2023, eredmeny: 0 },
    { ev: 2024, eredmeny: 500000 },
  ]);
  // 2024-ben a 2021-es veszteség már nem használható
  assert.strictEqual(ev(r, 2024).kiegyenlites, 0);
  assert.strictEqual(ev(r, 2024).fizetendo, 75000);
});

teszt('új szabály (2025-től): régebbi, fel nem használt veszteség is beszámít', () => {
  const r = A.szamol([], [
    { ev: 2021, eredmeny: -1000000 },
    { ev: 2022, eredmeny: 0 },
    { ev: 2023, eredmeny: 0 },
    { ev: 2024, eredmeny: 0 },
    { ev: 2025, eredmeny: 2000000 },
  ]);
  const e = ev(r, 2025);
  assert.strictEqual(e.ado, 300000);
  assert.strictEqual(e.kiegyenlites, 150000);
  assert.strictEqual(e.fizetendo, 150000);
  assert.strictEqual(e.fennmaradoVeszteseg, 0);
});

teszt('plafon: az adóév és az előző két év adója, csökkentve a már érvényesített kiegyenlítéssel', () => {
  // Deloitte/cointaxreporting példájához hasonló: 225 000 Ft adóérték a 405 000 Ft-os plafonon belül
  const r = A.szamol([], [
    { ev: 2023, eredmeny: 900000 },   // adó 135 000
    { ev: 2024, eredmeny: -1500000 }, // veszteség, adótartalom 225 000; 2024-ben plafon 135 000
    { ev: 2025, eredmeny: 1800000 },  // adó 270 000
  ]);
  assert.strictEqual(ev(r, 2024).kiegyenlites, 135000); // visszajár a 2023-ban befizetett adó
  assert.strictEqual(ev(r, 2024).fizetendo, -135000);
  assert.strictEqual(ev(r, 2024).fennmaradoVeszteseg, 600000);
  // 2025: maradék veszteség 600 000 → 90 000; plafon 135 000 + 0 + 270 000 − 135 000 = 270 000
  assert.strictEqual(ev(r, 2025).kiegyenlites, 90000);
  assert.strictEqual(ev(r, 2025).fizetendo, 180000);
});

teszt('kis értékű ügylet mentes, ha aznap egyedül van és az évi összeg a minimálbéren belül', () => {
  const r = A.szamol([
    { datum: '2026-01-10', tipus: 'eladas', osszeg: 30000 },
    { datum: '2026-01-11', tipus: 'eladas', osszeg: 30000 },
    { datum: '2026-01-11', tipus: 'eladas', osszeg: 10000 }, // aznap két bevétel: nem mentes
    { datum: '2026-01-12', tipus: 'eladas', osszeg: 40000 }, // 32 280 Ft fölött: nem mentes
  ]);
  const e = ev(r, 2026);
  assert.strictEqual(e.mentesBevetel, 30000);
  assert.strictEqual(e.bevetel, 80000);
  const ki = A.szamol([{ datum: '2026-01-10', tipus: 'eladas', osszeg: 30000 }], [], { mentesseg: false });
  assert.strictEqual(ev(ki, 2026).bevetel, 30000);
});

teszt('kis értékű ügyletek: ha együtt túllépik a minimálbért, egyik sem mentes', () => {
  const t = [];
  for (let n = 1; n <= 11; n++) t.push({ datum: '2026-02-' + String(n).padStart(2, '0'), tipus: 'eladas', osszeg: 30000 });
  const r = A.szamol(t);
  assert.strictEqual(ev(r, 2026).mentesBevetel, 0);
  assert.strictEqual(ev(r, 2026).bevetel, 330000);
  assert.strictEqual(r.figyelmeztetesek.length, 1);
});

teszt('számok és dátumok magyar formátumban', () => {
  assert.strictEqual(A.szamErtelmezes('1 234 567,89'), 1234567.89);
  assert.strictEqual(A.szamErtelmezes('1.234.567'), 1234567);
  assert.strictEqual(A.szamErtelmezes('1,234,567.5'), 1234567.5);
  assert.strictEqual(A.szamErtelmezes('150 000 Ft'), 150000);
  assert.ok(isNaN(A.szamErtelmezes('abc')));
  assert.strictEqual(A.datumErtelmezes('2026.03.05.'), '2026-03-05');
  assert.strictEqual(A.datumErtelmezes('05.03.2026'), '2026-03-05');
  assert.strictEqual(A.datumErtelmezes('2026-03-05 14:22:01'), '2026-03-05');
  assert.strictEqual(A.datumErtelmezes('2026-13-05'), null);
});

teszt('CSV-import fejléccel, devizával és hibás sorral', () => {
  const csv = 'Dátum;Típus;Összeg;Deviza;Árfolyam;Megjegyzés\n' +
    '2026.01.05.;Vétel;"1 000 000";HUF;;BTC\n' +
    '2026-06-01;eladás;2000;EUR;390,5;ETH\n' +
    '2026-06-02;sell;100;USD;;hiányzó árfolyam\n' +
    '2026-06-03;valami;100;HUF;;\n';
  const r = A.csvBeolvas(csv);
  assert.strictEqual(r.tetelek.length, 2);
  assert.deepStrictEqual(r.tetelek[0], { datum: '2026-01-05', tipus: 'vetel', osszeg: 1000000, megj: 'BTC' });
  assert.strictEqual(r.tetelek[1].osszeg, 781000);
  assert.strictEqual(r.tetelek[1].tipus, 'eladas');
  assert.strictEqual(r.hibak.length, 2);
});

teszt('CSV fejléc nélkül, vesszővel', () => {
  const r = A.csvBeolvas('2025-01-01,buy,500000\n2025-12-01,sell,400000');
  assert.strictEqual(r.tetelek.length, 2);
  const s = A.szamol(r.tetelek);
  assert.strictEqual(ev(s, 2025).vesztesegEv, 100000);
});

console.log(db + ' teszt rendben');
