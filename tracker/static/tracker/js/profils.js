/*
 * Profils: ieteicamā kaloriju mērķa un ĶMI aprēķins reāllaikā, mainot formas laukus.
 */
(function () {
  "use strict";
  const { api, pazinot, saskaitit } = window.KS;
  const lapa = document.querySelector("[data-profila-lapa]");
  if (!lapa) return;
  const $ = (s) => lapa.querySelector(s);
  const forma = $("[data-profila-forma]");
  const KOEF = { maza: 1.2, viegla: 1.375, videja: 1.55, augsta: 1.725 };

  function vertibas() {
    const f = new FormData(forma);
    return {
      svars: Number(f.get("svars")),
      augums: Number(f.get("augums")),
      vecums: Number(f.get("vecums")),
      dzimums: f.get("dzimums") || "v",
      limenis: f.get("limenis"),
      dienas_merkis: Number(f.get("dienas_merkis")),
      udens_merkis: Number(f.get("udens_merkis")),
    };
  }

  const UDENS_PAPILDUS = { maza: 0, viegla: 250, videja: 500, augsta: 750 };
  function ieteicamaisUdens(v) {
    return Math.max(4, Math.min(16, Math.round((v.svars * 30 + UDENS_PAPILDUS[v.limenis]) / 250)));
  }
  function glazuTeksts(n) {
    return n + (n % 10 === 1 && n % 100 !== 11 ? " glāze" : " glāzes") + " · " + (n * 0.25).toLocaleString("lv-LV") + " l";
  }

  function apalot(x) { return Math.round(x / 50) * 50; }

  function ieteicamais(v) {
    const bmr = 10 * v.svars + 6.25 * v.augums - 5 * v.vecums + (v.dzimums === "v" ? 5 : -161);
    return apalot(bmr * KOEF[v.limenis]);
  }

  function parrekinat() {
    const v = vertibas();
    $("[data-merka-vertiba]").textContent = v.dienas_merkis.toLocaleString("lv-LV") + " kcal";
    $("[data-udens-vertiba]").textContent = glazuTeksts(v.udens_merkis);
    if (!v.svars || !v.augums || !v.vecums) return;
    const t = ieteicamais(v);
    saskaitit($("[data-ieteicamais]"), t, 400);
    saskaitit($("[data-ieteicamais-mazak]"), t - 500, 400);
    saskaitit($("[data-ieteicamais-uzturet]"), t, 400);
    saskaitit($("[data-ieteicamais-vairak]"), t + 300, 400);
    const u = ieteicamaisUdens(v);
    $("[data-ieteicamais-udens]").textContent = u;
    $("[data-ieteicamais-udens-l]").textContent = (u * 0.25).toLocaleString("lv-LV");
    const kmi = v.svars / Math.pow(v.augums / 100, 2);
    $("[data-kmi]").textContent = kmi.toFixed(1).replace(".", ",");
    const birka = $("[data-kmi-birka]");
    const [teksts, klase] = kmi < 18.5 ? ["nepietiekams svars", "bridinajums"] : kmi < 25 ? ["normāls svars", "labi"] : kmi < 30 ? ["virssvars", "bridinajums"] : ["aptaukošanās", "slikti"];
    birka.textContent = teksts;
    birka.className = "birka birka--" + klase;
  }

  forma.addEventListener("input", parrekinat);

  $("[data-izmantot-ieteikto]").addEventListener("click", () => {
    const slidnis = $("[data-merka-slidnis]");
    slidnis.value = ieteicamais(vertibas());
    $("[data-udens-slidnis]").value = ieteicamaisUdens(vertibas());
    parrekinat();
    slidnis.classList.add("pulse");
    setTimeout(() => slidnis.classList.remove("pulse"), 600);
    pazinot("Kaloriju un ūdens mērķi iestatīti - neaizmirsti saglabāt");
  });

  forma.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("PUT", "/api/profils/", vertibas());
      pazinot("Profils saglabāts");
    } catch (err) {
      pazinot(err.message, "error");
    }
  });

  api("GET", "/api/profils/").then((p) => {
    ["svars", "augums", "vecums", "limenis", "dienas_merkis", "udens_merkis"].forEach((k) => (forma.elements[k].value = p[k]));
    forma.querySelector('input[name="dzimums"][value="' + p.dzimums + '"]').checked = true;
    parrekinat();
  }).catch((e) => pazinot(e.message, "error"));
})();
