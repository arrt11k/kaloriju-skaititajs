/*
 * Dienas skats. Visi dati tiek ielādēti un mainīti caur REST API bez lapas pārlādes.
 */
(function () {
  "use strict";
  const { api, pazinot, saskaitit, aizsargat, atlikt } = window.KS;

  const lapa = document.querySelector("[data-diena-lapa]");
  if (!lapa) return;

  const SODIEN = lapa.dataset.sodien;
  let udensMerkis = 8;
  const MENESI = ["janvāris", "februāris", "marts", "aprīlis", "maijs", "jūnijs", "jūlijs", "augusts", "septembris", "oktobris", "novembris", "decembris"];
  const NEDELAS_DIENAS = ["svētdiena", "pirmdiena", "otrdiena", "trešdiena", "ceturtdiena", "piektdiena", "sestdiena"];

  let datums = new URLSearchParams(location.search).get("d") || SODIEN;
  let dienasDati = null;
  let izveletaisProdukts = null;
  let vardnicas = null;

  const $ = (s) => lapa.querySelector(s);
  const gredzens = $("[data-gredzens]");
  const APKARTMERS = 2 * Math.PI * 52;
  gredzens.style.strokeDasharray = APKARTMERS;
  gredzens.style.strokeDashoffset = APKARTMERS;

  // ---------- Datums ----------

  function nobidit(iso, dienas) {
    const d = new Date(iso + "T12:00:00");
    d.setDate(d.getDate() + dienas);
    return d.toISOString().slice(0, 10);
  }

  function datumaTeksts(iso) {
    if (iso === SODIEN) return "Šodien";
    if (iso === nobidit(SODIEN, -1)) return "Vakar";
    if (iso === nobidit(SODIEN, 1)) return "Rīt";
    const d = new Date(iso + "T12:00:00");
    const nd = NEDELAS_DIENAS[d.getDay()];
    return nd.charAt(0).toUpperCase() + nd.slice(1) + ", " + d.getDate() + ". " + MENESI[d.getMonth()];
  }

  function iestatitDatumu(jauns, vestureiPievienot) {
    datums = jauns;
    $("[data-datuma-virsraksts]").textContent = datumaTeksts(datums);
    $("[data-datuma-ievade]").value = datums;
    $("[data-uz-sodienu]").hidden = datums === SODIEN;
    if (vestureiPievienot) {
      const url = datums === SODIEN ? location.pathname : "?d=" + datums;
      history.pushState({ datums }, "", url);
    }
    ieladetDienu();
  }

  lapa.querySelectorAll("[data-diena-nobide]").forEach((poga) =>
    poga.addEventListener("click", () => iestatitDatumu(nobidit(datums, Number(poga.dataset.dienaNobide)), true))
  );
  $("[data-uz-sodienu]").addEventListener("click", () => iestatitDatumu(SODIEN, true));
  $("[data-datuma-ievade]").addEventListener("change", (e) => e.target.value && iestatitDatumu(e.target.value, true));
  window.addEventListener("popstate", (e) => iestatitDatumu((e.state && e.state.datums) || SODIEN, false));

  // ---------- Atveidošana ----------

  async function ieladetDienu() {
    try {
      dienasDati = await api("GET", "/api/dienas/" + datums + "/");
      atveidot(dienasDati);
    } catch (e) {
      pazinot(e.message, "error");
    }
  }

  function atveidot(d) {
    saskaitit($('[data-skaitlis="merkis"]'), d.merkis);
    saskaitit($('[data-skaitlis="uznemts"]'), d.uznemts);
    saskaitit($('[data-skaitlis="sadedzinats"]'), d.sadedzinats);
    saskaitit($('[data-skaitlis="atlicis"]'), Math.abs(d.atlicis));
    $("[data-atlicis-teksts]").textContent = d.atlicis >= 0 ? "kcal atlicis" : "kcal virs mērķa";

    // Gredzens: daļa no pieejamā (mērķis + sadedzinātais)
    const pieejams = d.merkis + d.sadedzinats;
    const dala = pieejams > 0 ? Math.min(d.uznemts / pieejams, 1) : 0;
    gredzens.style.strokeDashoffset = APKARTMERS * (1 - dala);
    gredzens.classList.toggle("parsniegts", d.atlicis < 0);

    // Makroelementi (josla pret aptuveno dienas normu)
    const normas = { olbaltumvielas: 120, tauki: 80, oglhidrati: 280 };
    Object.keys(normas).forEach((k) => {
      $('[data-makro="' + k + '"]').style.width = Math.min((d.makro[k] / normas[k]) * 100, 100) + "%";
      $('[data-makro-teksts="' + k + '"]').textContent = d.makro[k].toLocaleString("lv-LV") + " g";
    });

    atveidotEdienreizes(d.edienreizes);
    atveidotAktivitates(d.aktivitates);
    udensMerkis = d.udens_merkis || 8;
    atveidotKaitigos(d.kaitigie);
    atveidotUdeni(d.udens);
  }

  function atveidotEdienreizes(edienreizes) {
    const kopa = $("[data-edienreizes]");
    kopa.innerHTML = Object.entries(edienreizes).map(([kods, er]) => `
      <section class="kartite edienreize edienreize--${kods}">
        <header><h3>${aizsargat(er.nosaukums)}</h3><span class="birka">${er.kcal} kcal</span></header>
        <ul class="ierakstu-saraksts">
          ${er.edieni.length ? er.edieni.map((e) => `
            <li data-ieraksts="${e.id}">
              <span class="ieraksts__nosaukums">${aizsargat(e.nosaukums)}</span>
              <span class="ieraksts__info">${e.grami} ${e.vieniba || "g"}</span>
              <strong>${e.kcal} kcal</strong>
              <button type="button" class="dzest" data-dzest-ediens="${e.id}" aria-label="Dzēst">&times;</button>
            </li>`).join("") : '<li class="tukss">Nav ierakstu</li>'}
        </ul>
      </section>`).join("");
  }

  function atveidotAktivitates(aktivitates) {
    $("[data-aktivitasu-saraksts]").innerHTML = aktivitates.length
      ? aktivitates.map((a) => `
        <li data-ieraksts="${a.id}">
          <span class="ieraksts__nosaukums">${aizsargat(a.nosaukums)}</span>
          <span class="ieraksts__info">${a.minutes} min</span>
          <strong class="sadedzinats">−${a.kcal} kcal</strong>
          <button type="button" class="dzest" data-dzest-aktivitate="${a.id}" aria-label="Dzēst">&times;</button>
        </li>`).join("")
      : '<li class="tukss">Šajā dienā vēl nav aktivitāšu</li>';
  }

  function atveidotUdeni(glazes) {
    const konteiners = $("[data-udens]");
    konteiners.innerHTML = "";
    const skaits = Math.max(udensMerkis, glazes);
    for (let i = 1; i <= skaits; i++) {
      const poga = document.createElement("button");
      poga.type = "button";
      poga.className = "glaze" + (i <= glazes ? " pilna" : "") + (i > udensMerkis ? " virs-merka" : "");
      poga.setAttribute("aria-label", i + ". glāze");
      poga.addEventListener("click", () => mainitUdeni(i === glazes ? i - 1 : i));
      konteiners.appendChild(poga);
    }
    const litri = (glazes * 0.25).toLocaleString("lv-LV");
    $("[data-udens-teksts]").textContent = glazes + " no " + udensMerkis + " glāzēm · " + litri + " l";
    const plus = document.createElement("button");
    plus.type = "button";
    plus.className = "glaze glaze--pievienot";
    plus.textContent = "+";
    plus.setAttribute("aria-label", "Pievienot glāzi virs mērķa");
    plus.addEventListener("click", () => mainitUdeni(Math.min(glazes + 1, 20)));
    if (glazes >= udensMerkis && glazes < 20) konteiners.appendChild(plus);
  }

  function atveidotKaitigos(k) {
    if (!k) return;
    $("[data-cig-skaits]").textContent = k.cigaretes;
    $("[data-cig-info]").textContent = k.cigaretes
      ? "≈ " + k.dzives_minutes + " min dzīves šodien (" + (k.dzives_minutes / 60).toLocaleString("lv-LV", { maximumFractionDigits: 1 }) + " h)"
      : "Šodien nav izsmēķēta neviena cigarete.";
    $("[data-cig-info]").classList.toggle("bridinajums", k.cigaretes > 0);
    $("[data-alk-vienibas]").textContent = k.alkohola_vienibas.toLocaleString("lv-LV");
    $("[data-alk-info]").textContent = k.etanols_g
      ? k.etanols_g.toLocaleString("lv-LV") + " g etanola · " + k.alkohola_kcal + " kcal (≈ " + k.tauku_g + " g tauku ekvivalents)"
      : "Alkoholiskos dzērienus pievieno kā ēdienu (kategorija „Alkohols”, daudzums ml).";
    $("[data-alk-info]").classList.toggle("bridinajums", k.etanols_g > 0);
  }

  lapa.querySelectorAll("[data-cig]").forEach((poga) =>
    poga.addEventListener("click", async () => {
      const skaits = Math.max(0, Math.min(100, (dienasDati?.kaitigie?.cigaretes || 0) + Number(poga.dataset.cig)));
      try {
        dienasDati = await api("PUT", "/api/dienas/" + datums + "/cigaretes/", { skaits });
        atveidotKaitigos(dienasDati.kaitigie);
      } catch (e) {
        pazinot(e.message, "error");
      }
    })
  );

  async function mainitUdeni(glazes) {
    atveidotUdeni(glazes); // optimistiska atjaunošana
    try {
      dienasDati = await api("PUT", "/api/dienas/" + datums + "/udens/", { glazes });
      if (glazes === udensMerkis) pazinot("Lieliski! Šodienas ūdens mērķis sasniegts.");
    } catch (e) {
      pazinot(e.message, "error");
      atveidotUdeni(dienasDati.udens);
    }
  }

  // ---------- Dzēšana ar animāciju ----------

  lapa.addEventListener("click", async (e) => {
    const poga = e.target.closest("[data-dzest-ediens], [data-dzest-aktivitate]");
    if (!poga) return;
    const veids = poga.dataset.dzestEdiens ? "edieni" : "aktivitates";
    const id = poga.dataset.dzestEdiens || poga.dataset.dzestAktivitate;
    const rinda = poga.closest("li");
    rinda.classList.add("izzud");
    try {
      const [dati] = await Promise.all([
        api("DELETE", "/api/dienas/" + datums + "/" + veids + "/" + id + "/"),
        new Promise((r) => setTimeout(r, 300)),
      ]);
      dienasDati = dati;
      atveidot(dati);
      pazinot("Ieraksts dzēsts");
    } catch (err) {
      rinda.classList.remove("izzud");
      pazinot(err.message, "error");
    }
  });

  // ---------- Produktu meklēšana (autocomplete) ----------

  const meklesana = $("[data-produkta-meklesana]");
  const rezultati = $("[data-meklesanas-rezultati]");
  const gramiLauks = $("[data-grami]");
  let aktivais = -1;

  const meklet = atlikt(async () => {
    const q = meklesana.value.trim();
    if (q.length < 2) { rezultati.hidden = true; return; }
    try {
      const produkti = await api("GET", "/api/produkti/?q=" + encodeURIComponent(q));
      aktivais = -1;
      rezultati.innerHTML = produkti.length
        ? produkti.map((p, i) => `<li role="option" data-i="${i}"><span>${iezimet(p.nosaukums, q)}</span><small>${p.kcal_100g} kcal/100 ${p.vieniba}</small></li>`).join("")
        : '<li class="tukss">Nekas nav atrasts</li>';
      rezultati._produkti = produkti;
      rezultati.hidden = false;
    } catch (e) {
      pazinot(e.message, "error");
    }
  }, 250);

  function iezimet(teksts, q) {
    const i = teksts.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return aizsargat(teksts);
    return aizsargat(teksts.slice(0, i)) + "<mark>" + aizsargat(teksts.slice(i, i + q.length)) + "</mark>" + aizsargat(teksts.slice(i + q.length));
  }

  function izveletiesProduktu(p) {
    izveletaisProdukts = p;
    meklesana.value = p.nosaukums;
    rezultati.hidden = true;
    $("[data-daudzuma-vieniba]").textContent = p.vieniba;
    atjaunotEdienaPrieksskatijumu();
    gramiLauks.focus();
    gramiLauks.select();
  }

  meklesana.addEventListener("input", () => { izveletaisProdukts = null; atjaunotEdienaPrieksskatijumu(); meklet(); });
  meklesana.addEventListener("keydown", (e) => {
    const vienumi = rezultati.querySelectorAll("li[data-i]");
    if (rezultati.hidden || !vienumi.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      aktivais = (aktivais + (e.key === "ArrowDown" ? 1 : -1) + vienumi.length) % vienumi.length;
      vienumi.forEach((v, i) => v.classList.toggle("aktivs", i === aktivais));
    } else if (e.key === "Enter" && aktivais >= 0) {
      e.preventDefault();
      izveletiesProduktu(rezultati._produkti[aktivais]);
    } else if (e.key === "Escape") {
      rezultati.hidden = true;
    }
  });
  rezultati.addEventListener("mousedown", (e) => {
    const li = e.target.closest("li[data-i]");
    if (li) izveletiesProduktu(rezultati._produkti[Number(li.dataset.i)]);
  });
  meklesana.addEventListener("blur", () => setTimeout(() => (rezultati.hidden = true), 150));

  // ---------- Priekšskatījumi ----------

  function atjaunotEdienaPrieksskatijumu() {
    const el = $("[data-ediena-prieksskatijums]");
    const g = Number(gramiLauks.value);
    if (!izveletaisProdukts) { el.textContent = "Izvēlies produktu, lai redzētu kalorijas"; el.classList.remove("aktivs"); return; }
    const kcal = Math.round((izveletaisProdukts.kcal_100g * g) / 100);
    el.innerHTML = "<strong>≈ " + kcal + " kcal</strong> · " + aizsargat(izveletaisProdukts.nosaukums) + ", " + g + " " + izveletaisProdukts.vieniba;
    el.classList.add("aktivs");
  }
  gramiLauks.addEventListener("input", atjaunotEdienaPrieksskatijumu);

  const veidsLauks = $("[data-aktivitates-veids]");
  const minutesLauks = $("[data-minutes]");
  let svars = 75;

  function atjaunotAktivitatesPrieksskatijumu() {
    if (!vardnicas) return;
    const a = vardnicas.aktivitates.find((x) => x.kods === veidsLauks.value);
    const kcal = Math.round((a.met * svars * Number(minutesLauks.value)) / 60);
    const el = $("[data-aktivitates-prieksskatijums]");
    el.innerHTML = "<strong>≈ " + kcal + " kcal</strong> tiks sadedzinātas (MET " + a.met.toLocaleString("lv-LV") + ", " + svars + " kg)";
    el.classList.add("aktivs");
  }
  veidsLauks.addEventListener("change", atjaunotAktivitatesPrieksskatijumu);
  minutesLauks.addEventListener("input", atjaunotAktivitatesPrieksskatijumu);

  // ---------- Formu iesniegšana ----------

  $("[data-ediena-forma]").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!izveletaisProdukts) { pazinot("Vispirms izvēlies produktu no saraksta", "error"); meklesana.focus(); return; }
    const forma = e.target;
    forma.classList.add("sutisana");
    try {
      dienasDati = await api("POST", "/api/dienas/" + datums + "/edieni/", {
        produkts_id: izveletaisProdukts.id,
        grami: Number(gramiLauks.value),
        edienreize: $("[data-edienreize]").value,
      });
      atveidot(dienasDati);
      pazinot(izveletaisProdukts.nosaukums + " pievienots");
      izveletaisProdukts = null;
      meklesana.value = "";
      atjaunotEdienaPrieksskatijumu();
      meklesana.focus();
    } catch (err) {
      pazinot(err.message, "error");
    } finally {
      forma.classList.remove("sutisana");
    }
  });

  $("[data-aktivitates-forma]").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      dienasDati = await api("POST", "/api/dienas/" + datums + "/aktivitates/", {
        veids: veidsLauks.value,
        minutes: Number(minutesLauks.value),
      });
      atveidot(dienasDati);
      pazinot("Aktivitāte pievienota");
    } catch (err) {
      pazinot(err.message, "error");
    }
  });

  // Ēdienreizi iepriekš izvēlas pēc diennakts laika
  const stunda = new Date().getHours();
  $("[data-edienreize]").value = stunda < 11 ? "brokastis" : stunda < 16 ? "pusdienas" : stunda < 21 ? "vakarinas" : "uzkodas";

  // ---------- Sākums ----------
  Promise.all([api("GET", "/api/vardnicas/"), api("GET", "/api/profils/")])
    .then(([v, p]) => { vardnicas = v; svars = p.svars; atjaunotAktivitatesPrieksskatijumu(); })
    .catch((e) => pazinot(e.message, "error"));
  iestatitDatumu(datums, false);
})();
