// CRGG Radar – élő árfolyamok és TOP 20 (kézzel írt fájl, a reggeli újragenerálás nem írja felül).
// A közzétételkor az eszkozok/utofeldolgozas.py illeszti be a főoldalba, és engedélyezi a CSP-ben a CoinGecko API-t.
// Körönként egyetlen kérés megy ki: a figyelt tokenek is a TOP 60-as listából jönnek. A választ a böngésző
// két percig megjegyzi (localStorage), így az újratöltés és a több megnyitott lap nem kér újra.
// Ha a CoinGecko korlátoz (HTTP 429) vagy nem érhető el, egyre ritkábban próbálkozunk (2, 4, 8, majd 15 perc),
// és addig a legfrissebb mentett adat látszik: a böngészőé vagy az adat/extra.json „piac” része (naponta négyszer frissül).
// Öt percnél régebbi adatnál az állapotsáv (#crgg-live-status) és a fejléc is jelzi, hogy az adat nem élő.
(() => {
  "use strict";
  const API = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&sparkline=true&price_change_percentage=24h";
  const FIGYELT = ["bitcoin", "hyperliquid", "ethereum", "solana", "stellar", "tether-gold"];
  const PERC = 60 * 1000;
  const IDOKOZ = 2 * PERC;   // mobilneten sok látogató osztozik egy IP-címen, ezért takarékoskodunk a kérésekkel
  const ELO_HATAR = 5 * PERC; // ennél régebbi adatot már nem nevezünk élőnek
  // A TOP 20-ból kimarad: stabilcoin, tokenizált valós eszköz (arany, hitel, részvény), csomagolt/stakelt másolat.
  const KIZART_JEL = new Set(["usdt", "usdc", "dai", "usde", "usds", "fdusd", "pyusd", "tusd", "usd1", "bsc-usd", "busd", "usdtb", "rlusd", "usdd", "usd0", "gho", "frax", "lusd", "eurc", "xaut", "paxg", "buidl", "ousg", "usyc"]);
  const KIZART_NEV = /wrapped|staked|bridged|heloc|tokeni[sz]ed|treasury|\bgold\b|\busd\b|dollar|\beuro?\b/i;
  const rendes = c => {
    const jel = String(c._sym || "").toLowerCase(), nev = String(c._nev || "");
    if (KIZART_JEL.has(jel) || KIZART_NEV.test(nev) || /usd/.test(jel) || /^(w|st|cb|ws|we)(btc|eth|steth|sol)$/.test(jel)) return false;
    if (Math.abs(c.currentPrice - 1) < 0.03 && Math.abs(c.priceChangePercentage24h) < 1) return false; // dollárhoz kötött
    return true;
  };

  const hu = new Intl.NumberFormat("hu-HU");
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fUsd = v => "$" + new Intl.NumberFormat("hu-HU", { minimumFractionDigits: v < 1 ? 4 : v < 10 ? 3 : v < 1000 ? 2 : 0, maximumFractionDigits: v < 1 ? 4 : v < 10 ? 3 : v < 1000 ? 2 : 0 }).format(v);
  const fFt = v => new Intl.NumberFormat("hu-HU", { maximumFractionDigits: v < 10 ? 2 : 0 }).format(v) + " Ft";
  const fPct = v => (v >= 0 ? "+" : "") + v.toFixed(2).replace(".", ",") + "%";
  const fBig = v => v >= 1e12 ? "$" + hu.format(+(v / 1e12).toFixed(2)) + " billió" : v >= 1e9 ? "$" + hu.format(+(v / 1e9).toFixed(1)) + " Mrd" : "$" + hu.format(+(v / 1e6).toFixed(0)) + " M";
  const usdHuf = () => { try { return (typeof EXTRA !== "undefined" && EXTRA && EXTRA.huf && EXTRA.huf.usdhuf) || null; } catch (e) { return null; } };

  // CoinGecko mezők → a főoldal saját formátuma (renderMarkets ezt várja)
  const atalakit = c => {
    const sp = (c.sparkline_in_7d && c.sparkline_in_7d.price) || [];
    return {
      id: c.id, currentPrice: c.current_price, marketCap: c.market_cap, marketCapRank: c.market_cap_rank,
      totalVolume: c.total_volume, priceChangePercentage24h: c.price_change_percentage_24h ?? 0,
      sparkline7d: sp.length > 60 ? sp.filter((_, i) => i % 4 === 0 || i === sp.length - 1) : sp,
      _sym: c.symbol, _nev: c.name,
    };
  };

  const lekér = async url => {
    const v = await fetch(url, { cache: "no-store" });
    if (!v.ok) throw new Error("HTTP " + v.status);
    const d = await v.json();
    if (!Array.isArray(d) || !d.length) throw new Error("üres válasz");
    const jo = d.filter(c => c && typeof c.id === "string" && c.id && typeof c.name === "string" && c.name &&
      typeof c.current_price === "number" && isFinite(c.current_price) && c.current_price > 0);
    if (!jo.length) throw new Error("érvénytelen adatok a válaszban");
    return jo.map(atalakit);
  };

  // ---- élő állapotsáv ----
  const SZIN = { ok: "#39d99a", regi: "#e5b95c" };
  const ido = t => {
    const z = { timeZone: "Europe/Budapest" }, d = new Date(t), ora = d.toLocaleTimeString("hu-HU", { hour: "2-digit", minute: "2-digit", ...z });
    return d.toLocaleDateString("hu-HU", z) === new Date().toLocaleDateString("hu-HU", z) ? ora : d.toLocaleDateString("hu-HU", { month: "short", day: "numeric", ...z }) + " " + ora;
  };
  const statusLetrehoz = () => {
    let el = document.getElementById("crgg-live-status");
    if (el) return el;
    const tb = document.getElementById("tok-body");
    const szekcio = tb && tb.closest("section");
    if (!szekcio) return null;
    el = document.createElement("div");
    el.id = "crgg-live-status";
    el.setAttribute("role", "status");
    el.setAttribute("aria-live", "polite");
    el.style.cssText = "margin:10px 0;padding:10px 12px;border-radius:8px;font-size:13px;line-height:1.6;background:var(--panel,#14231e);border:1px solid var(--line,#294238)";
    el.textContent = "Élő árfolyamok betöltése…";
    szekcio.prepend(el);
    return el;
  };
  const allapot = (tipus, uzenet) => {
    const el = statusLetrehoz();
    if (!el) return;
    const c = SZIN[tipus] || SZIN.regi;
    el.style.color = c;
    el.style.borderColor = c;
    if (el.textContent !== uzenet) el.textContent = uzenet; // a képernyőolvasó ne ismételje
  };
  // ---- TOP 20 doboz ----
  let doboz = null;
  const dobozt = () => {
    if (doboz) return doboz;
    const elozo = document.getElementById("tok-body");
    const hely = elozo && elozo.closest("section");
    if (!hely) return null;
    const st = document.createElement("style");
    st.textContent = "#top20 .rk{color:var(--dim);width:28px}" +
      "@media (max-width:560px){table:has(#top20-body){min-width:0}table:has(#top20-body) th:nth-child(n+5),#top20-body td:nth-child(n+5){display:none}}";
    document.head.appendChild(st);
    doboz = document.createElement("section");
    doboz.className = "section";
    doboz.id = "top20";
    doboz.innerHTML = '<div class="sec-h"><h2>TOP 20 kripto</h2><span class="sub" id="top20-sub">piaci kapitalizáció szerint, stabilcoinok és tokenizált eszközök nélkül</span></div>' +
      '<div class="table-box"><table><thead><tr><th>#</th><th>Token</th><th>Ár</th><th>24 óra</th><th>Piaci kap.</th><th>24 órás forgalom</th></tr></thead><tbody id="top20-body"></tbody></table></div>';
    hely.after(doboz);
    return doboz;
  };

  const top20 = (lista, mikor, elo) => {
    if (!dobozt()) return;
    const r = usdHuf();
    document.getElementById("top20-body").innerHTML = lista.filter(rendes).slice(0, 20).map((c, i) => {
      const ch = c.priceChangePercentage24h;
      return `<tr><td class="rk">${i + 1}</td>` +
        `<td><div class="tok"><span class="badge">${esc(String(c._sym).toUpperCase())}</span><div>${esc(c._nev)}</div></div></td>` +
        `<td class="num">${fUsd(c.currentPrice)}${r ? `<span class="huf">${fFt(c.currentPrice * r)}</span>` : ""}</td>` +
        `<td class="chg ${ch >= 0 ? "up" : "down"}">${fPct(ch)}</td>` +
        `<td class="num">${fBig(c.marketCap)}</td><td class="num">${fBig(c.totalVolume)}</td></tr>`;
    }).join("");
    document.getElementById("top20-sub").textContent = "piaci kapitalizáció szerint, stabilcoinok és tokenizált eszközök nélkül · " + (elo ? "élő, " : "mentett adat, ") + ido(mikor);
  };

  // ---- mentett adatok ----
  const KULCS = "crgg-elo", SZUNET_KULCS = "crgg-elo-szunet";
  const olvas = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
  const ir = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* tele van vagy tiltott: anélkül is megy */ } };
  const ervenyes = a => !!a && typeof a.ido === "number" && a.ido <= Date.now() + PERC && Array.isArray(a.lista) && a.lista.length > 0 &&
    a.lista.every(c => c && typeof c.id === "string" && typeof c.currentPrice === "number" && isFinite(c.currentPrice));

  // a böngészőben tárolt és a szerveren lévő mentés közül a frissebb
  const mentett = async () => {
    const helyi = olvas(KULCS);
    let szerver = null;
    try {
      const v = await fetch("/adat/extra.json", { cache: "no-cache" }), x = v.ok ? await v.json() : null;
      if (x && Array.isArray(x.piac)) szerver = { ido: (x.frissitve && x.frissitve.piac) || 0, lista: x.piac.map(atalakit) };
    } catch (e) { /* marad a helyi */ }
    return [helyi, szerver].filter(ervenyes).sort((a, b) => b.ido - a.ido)[0] || null;
  };

  // ---- kirajzolás ----
  let kint = 0; // a képernyőn lévő adat időpontja
  const pillanatkep = () => { try { return SNAP.ts || 0; } catch (e) { return 0; } };
  const rajzol = adat => {
    if (adat.ido > kint) {
      const elo = Date.now() - adat.ido < ELO_HATAR;
      top20(adat.lista, adat.ido, elo);
      if (adat.ido > pillanatkep() && typeof renderMarkets === "function") {
        const regi = window.__coins || {}, uj = {};
        adat.lista.forEach(c => { uj[c.id] = c; });
        // ha a mentésben nincs 7 napos görbe, a meglévő marad
        renderMarkets(FIGYELT.map(id => uj[id] ? { ...uj[id], sparkline7d: uj[id].sparkline7d.length ? uj[id].sparkline7d : (regi[id] && regi[id].sparkline7d) || [] } : regi[id]).filter(Boolean));
      }
      kint = adat.ido;
    }
  };
  const jelez = () => {
    // a „Bitcoin forintban” doboz is a kint lévő árral egyezzen (a főoldal csak betöltéskor írja ki)
    const hufBtc = document.getElementById("huf-btc"), btc = window.__coins && window.__coins.bitcoin, r = usdHuf();
    if (hufBtc && btc && r) hufBtc.textContent = fFt(btc.currentPrice * r);
    const t = Math.max(kint, pillanatkep()), elo = kint > 0 && Date.now() - kint < ELO_HATAR;
    if (typeof stamp === "function" && t) stamp(t, elo);
    const sub = document.getElementById("top20-sub");
    if (sub && !elo) sub.textContent = sub.textContent.replace("· élő, ", "· mentett adat, ");
    if (elo) allapot("ok", "● Élő árfolyamok · frissítve: " + ido(kint) + " · forrás: CoinGecko");
    else allapot("regi", "Az árak most nem élőben frissülnek." + (t ? " Utolsó adat: " + ido(t) + "." : "") + " Automatikusan újrapróbáljuk.");
  };

  // ---- frissítés ----
  const letolt = async () => {
    const lista = await lekér(API + "&order=market_cap_desc&per_page=60&page=1");
    const van = new Set(lista.map(c => c.id)), hianyzo = FIGYELT.filter(id => !van.has(id));
    if (hianyzo.length) lista.push(...await lekér(API + "&ids=" + hianyzo.join(","))); // csak ha kiesett a TOP 60-ból
    return { ido: Date.now(), lista: lista.map(c => FIGYELT.includes(c.id) ? c : { ...c, sparkline7d: [] }) };
  };

  let fut = false, idozito = 0;
  const frissit = async () => {
    if (fut || document.hidden) return;
    fut = true;
    clearTimeout(idozito);
    let varj = IDOKOZ;
    try {
      const tarolt = olvas(KULCS), sz = olvas(SZUNET_KULCS) || {}, most = Date.now();
      const kor = ervenyes(tarolt) ? most - tarolt.ido : Infinity;
      const szunetig = Math.min(Number(sz.ig) || 0, most + 15 * PERC); // elállított óra se némítsa el tartósan
      if (kor < IDOKOZ) {
        rajzol(tarolt);
        varj = IDOKOZ - kor;
      } else if (szunetig > most) {
        const m = await mentett();
        if (m) rajzol(m);
        varj = szunetig - most;
      } else {
        try {
          const uj = await letolt();
          ir(KULCS, uj);
          ir(SZUNET_KULCS, null);
          rajzol(uj);
        } catch (e) {
          const n = Math.min((Number(sz.n) || 0) + 1, 4);
          varj = Math.min(2 ** n, 15) * PERC;
          ir(SZUNET_KULCS, { n, ig: Date.now() + varj });
          console.warn("CoinGecko:", (e && e.message) || e);
          const m = await mentett();
          if (m) rajzol(m);
        }
      }
      jelez();
    } catch (e) {
      console.warn("Élő árfolyam:", e);
    } finally {
      fut = false;
      idozito = setTimeout(frissit, Math.max(varj, 5000));
    }
  };

  const indit = () => {
    statusLetrehoz();
    frissit().then(() => setTimeout(jelez, 1500)); // az extra.json (forintárfolyam) később is megérkezhet
    setInterval(() => { if (!document.hidden && !fut) jelez(); }, PERC); // ha közben elöregszik az adat, a felirat is váltson
    document.addEventListener("visibilitychange", () => { if (!document.hidden) frissit(); });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", indit); else indit();
})();
