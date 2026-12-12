/*
 * Statistikas lapa: perioda pārslēgšana bez pārlādes, animēta stabiņu diagramma
 * ar uznirstošu informāciju un virtuļa diagramma (CSS conic-gradient).
 */
(function () {
  "use strict";
  const { api, pazinot, saskaitit, aizsargat } = window.KS;
  const lapa = document.querySelector("[data-statistikas-lapa]");
  if (!lapa) return;
  const $ = (s) => lapa.querySelector(s);

  const KRASAS = { brokastis: "var(--k-brokastis)", pusdienas: "var(--k-pusdienas)", vakarinas: "var(--k-vakarinas)", uzkodas: "var(--k-uzkodas)" };
  const IS_DIENAS = ["Sv", "P", "O", "T", "C", "Pk", "S"];

  function datums(iso) {
    const d = new Date(iso + "T12:00:00");
    return d.getDate() + "." + (d.getMonth() + 1) + ".";
  }

  async function ieladet(dienas) {
    try {
      atveidot(await api("GET", "/api/statistika/?dienas=" + dienas));
    } catch (e) {
      pazinot(e.message, "error");
    }
  }

  function atveidot(s) {
    $("[data-periods]").textContent = "No " + datums(s.no) + " līdz " + datums(s.lidz);
    saskaitit($('[data-skaitlis="videji"]'), s.videji_uznemts);
    saskaitit($('[data-skaitlis="sadedzinats"]'), s.kopa_sadedzinats);
    const arDatiem = s.dienas.filter((d) => d.uznemts > 0);
    const merki = arDatiem.filter((d) => d.uznemts <= s.merkis + d.sadedzinats).length;
    saskaitit($('[data-skaitlis="merki"]'), merki);
    $("[data-merku-teksts]").textContent = "no " + arDatiem.length + " dienām ar ierakstiem";

    // Kaitīgie ieradumi
    const k = s.kaitigie;
    const uznemtsKopa = s.dienas.reduce((a, d) => a + d.uznemts, 0);
    saskaitit($('[data-k="cigaretes"]'), k.cigaretes);
    $('[data-k-teksts="cigaretes"]').textContent = "vidēji " + (k.cigaretes / s.dienas.length).toLocaleString("lv-LV", { maximumFractionDigits: 1 }) + " dienā";
    $('[data-k="stundas"]').textContent = (k.dzives_minutes / 60).toLocaleString("lv-LV", { maximumFractionDigits: 1 });
    $('[data-k="vienibas"]').textContent = k.alkohola_vienibas.toLocaleString("lv-LV");
    saskaitit($('[data-k="kcal"]'), k.alkohola_kcal);
    $('[data-k-teksts="kcal"]').textContent = (uznemtsKopa ? Math.round((k.alkohola_kcal / uznemtsKopa) * 100) : 0) + " % no uzņemtā · ≈ " + k.tauku_g + " g tauku";

    // Stabiņu diagramma
    const max = Math.max(s.merkis * 1.25, ...s.dienas.map((d) => d.uznemts));
    const stabini = $("[data-stabini]");
    stabini.style.setProperty("--kolonnas", s.dienas.length);
    stabini.innerHTML = s.dienas.map((d) => {
      const nd = IS_DIENAS[new Date(d.datums + "T12:00:00").getDay()];
      const virs = d.uznemts > s.merkis + d.sadedzinats;
      return `<div class="stabins${virs ? " stabins--virs" : ""}" data-info='${JSON.stringify(d)}'>
          <i style="--augstums:${(d.uznemts / max) * 100}%"></i>
          <span>${s.dienas.length <= 14 ? nd + "<br>" : ""}${datums(d.datums)}</span>
        </div>`;
    }).join("");
    $("[data-merka-linija]").style.bottom = `calc(${(s.merkis / max) * 100}% * var(--diagrammas-dala) + var(--etiketes-augstums))`;
    // Stabiņi "izaug" nākamajā kadrā
    requestAnimationFrame(() => requestAnimationFrame(() => stabini.classList.add("izaudzis")));

    // Virtulis
    const kopa = s.edienreizes.reduce((a, e) => a + e.kcal, 0);
    let lenkis = 0;
    const dalas = s.edienreizes.map((e) => {
      const no = lenkis;
      lenkis += kopa ? (e.kcal / kopa) * 360 : 0;
      return `${KRASAS[e.kods]} ${no}deg ${lenkis}deg`;
    });
    const virtulis = $("[data-virtulis]");
    virtulis.style.background = kopa ? `conic-gradient(${dalas.join(",")})` : "var(--fons-2)";
    virtulis.classList.remove("griezas");
    void virtulis.offsetWidth; // animācijas restartēšana
    virtulis.classList.add("griezas");
    $("[data-virtula-centrs]").innerHTML = `<strong>${kopa.toLocaleString("lv-LV")}</strong><small>kcal kopā</small>`;
    $("[data-lejenda]").innerHTML = s.edienreizes.map((e) =>
      `<li><i style="background:${KRASAS[e.kods]}"></i>${aizsargat(e.nosaukums)}<strong>${kopa ? Math.round((e.kcal / kopa) * 100) : 0}%</strong></li>`
    ).join("");

    // Top produkti
    const maxTop = s.top_produkti.length ? s.top_produkti[0].kcal : 1;
    $("[data-top]").innerHTML = s.top_produkti.length
      ? s.top_produkti.map((p) => `
          <li>
            <div class="top-saraksts__rinda"><span>${aizsargat(p.nosaukums)}</span><strong>${p.kcal.toLocaleString("lv-LV")} kcal</strong></div>
            <div class="top-saraksts__josla"><i style="width:${(p.kcal / maxTop) * 100}%"></i></div>
            <small>${p.reizes} reizes</small>
          </li>`).join("")
      : '<li class="tukss">Šajā periodā nav ierakstu</li>';
  }

  // Uznirstošā informācija virs stabiņa
  const padoms = $("[data-padoms]");
  $("[data-stabini]").addEventListener("mouseover", (e) => {
    const st = e.target.closest(".stabins");
    if (!st) return;
    const d = JSON.parse(st.dataset.info);
    padoms.innerHTML = `<strong>${datums(d.datums)}</strong><br>Uzņemts: ${d.uznemts} kcal<br>Sadedzināts: ${d.sadedzinats} kcal<br>Ūdens: ${d.udens} glāzes${d.cigaretes ? "<br>Cigaretes: " + d.cigaretes : ""}${d.alkohola_vienibas ? "<br>Alkohols: " + d.alkohola_vienibas + " vien." : ""}`;
    const r = st.getBoundingClientRect();
    const v = $("[data-diagramma]").getBoundingClientRect();
    padoms.style.left = r.left - v.left + r.width / 2 + "px";
    padoms.hidden = false;
  });
  $("[data-stabini]").addEventListener("mouseleave", () => (padoms.hidden = true));

  // Perioda slēdzis
  lapa.querySelectorAll("[data-perioda-sledzis] button").forEach((poga) =>
    poga.addEventListener("click", () => {
      lapa.querySelectorAll("[data-perioda-sledzis] button").forEach((p) => p.classList.toggle("aktivs", p === poga));
      $("[data-stabini]").classList.remove("izaudzis");
      ieladet(Number(poga.dataset.dienas));
    })
  );

  ieladet(7);
})();
