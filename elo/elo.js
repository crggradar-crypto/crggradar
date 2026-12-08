// CRGG Radar – élő árfolyamok és TOP 20 (kézzel írt fájl, a reggeli újragenerálás nem írja felül).
// A közzétételkor az eszkozok/utofeldolgozas.py illeszti be a főoldalba, és engedélyezi a CSP-ben a CoinGecko API-t.
// Ha az API nem érhető el, az oldal a reggeli pillanatképpel marad, a TOP 20 doboz nem jelenik meg.
(() => {
  "use strict";
  const API = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&sparkline=true&price_change_percentage=24h";
  const FIGYELT = ["bitcoin", "hyperliquid", "ethereum", "solana", "stellar", "tether-gold"];
  const IDOKOZ = 90 * 1000; // ingyenes API: látogatónként 2 kérés másfél percenként bőven belefér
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
      sparkline7d: sp.filter((_, i) => i % 4 === 0 || i === sp.length - 1),
      _sym: c.symbol, _nev: c.name,
    };
  };

  const lekér = async url => {
    const v = await fetch(url, { cache: "no-store" });
    if (!v.ok) throw new Error("HTTP " + v.status);
    const d = await v.json();
    if (!Array.isArray(d) || !d.length) throw new Error("üres válasz");
    return d.map(atalakit);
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

  const top20 = (lista, ido) => {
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
    document.getElementById("top20-sub").textContent = "piaci kapitalizáció szerint, stabilcoinok és tokenizált eszközök nélkül · élő, " +
      new Date(ido).toLocaleTimeString("hu-HU", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Budapest" });
  };

  // ---- frissítés ----
  let fut = false;
  const frissit = async () => {
    if (fut || document.hidden) return;
    fut = true;
    try {
      const [top, figy] = await Promise.allSettled([
        lekér(API + "&order=market_cap_desc&per_page=60&page=1"),
        lekér(API + "&ids=" + FIGYELT.join(",")),
      ]);
      const most = Date.now();
      if (top.status === "fulfilled") top20(top.value, most);
      if (figy.status === "fulfilled" && typeof renderMarkets === "function") {
        renderMarkets(figy.value);
        if (typeof stamp === "function") stamp(most, true);
      }
    } catch (e) { /* marad a pillanatkép */ }
    fut = false;
  };

  const indit = () => {
    frissit();
    setInterval(frissit, IDOKOZ);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) frissit(); });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", indit); else indit();
})();
