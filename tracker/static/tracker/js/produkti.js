/*
 * Produktu katalogs: tūlītēja filtrēšana pēc teksta un kategorijas,
 * kārtošana pēc kolonnām, administratoram - pievienošana un dzēšana caur API.
 */
(function () {
  "use strict";
  const { api, pazinot, aizsargat } = window.KS;
  const lapa = document.querySelector("[data-produktu-lapa]");
  if (!lapa) return;
  const $ = (s) => lapa.querySelector(s);
  const ADMINS = lapa.dataset.admins === "1";

  let produkti = [];
  let kategorija = "";
  let kartosana = { lauks: "nosaukums", virziens: 1 };

  function normalizet(t) {
    return t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }

  function atveidot() {
    const q = normalizet($("[data-katalogs-meklet]").value.trim());
    const atlasiti = produkti
      .filter((p) => (!kategorija || p.kategorija === kategorija) && (!q || normalizet(p.nosaukums).includes(q)))
      .sort((a, b) => {
        const x = a[kartosana.lauks], y = b[kartosana.lauks];
        return (typeof x === "string" ? x.localeCompare(y, "lv") : x - y) * kartosana.virziens;
      });
    $("[data-produktu-tabula]").innerHTML = atlasiti.map((p) => `
      <tr data-id="${p.id}">
        <td>${aizsargat(p.nosaukums)}</td>
        <td><span class="birka">${aizsargat(p.kategorija)}</span></td>
        <td class="skaitlis"><strong>${p.kcal_100g}</strong> <small>/100 ${p.vieniba}</small></td>
        <td class="skaitlis">${p.olbaltumvielas}</td>
        <td class="skaitlis">${p.tauki}</td>
        <td class="skaitlis">${p.oglhidrati}</td>
        ${ADMINS ? `<td><button type="button" class="dzest" data-dzest="${p.id}" aria-label="Dzēst">&times;</button></td>` : ""}
      </tr>`).join("");
    $("[data-produktu-skaits]").textContent = atlasiti.length;
    $("[data-nav-rezultatu]").hidden = atlasiti.length > 0;
    lapa.querySelectorAll("[data-kartot]").forEach((b) => {
      b.dataset.virziens = b.dataset.kartot === kartosana.lauks ? (kartosana.virziens > 0 ? "aug" : "dilst") : "";
    });
  }

  function atveidotKategorijas() {
    const kat = [...new Set(produkti.map((p) => p.kategorija))].sort((a, b) => a.localeCompare(b, "lv"));
    $("[data-kategorijas]").innerHTML = ['<button type="button" class="cips aktivs" data-kat="">Visi</button>']
      .concat(kat.map((k) => `<button type="button" class="cips" data-kat="${aizsargat(k)}">${aizsargat(k)}</button>`)).join("");
    const dl = $("[data-kategoriju-datalist]");
    if (dl) dl.innerHTML = kat.map((k) => `<option value="${aizsargat(k)}">`).join("");
  }

  $("[data-kategorijas]").addEventListener("click", (e) => {
    const c = e.target.closest("[data-kat]");
    if (!c) return;
    kategorija = c.dataset.kat;
    lapa.querySelectorAll("[data-kat]").forEach((b) => b.classList.toggle("aktivs", b === c));
    atveidot();
  });

  $("[data-katalogs-meklet]").addEventListener("input", atveidot);

  lapa.querySelectorAll("[data-kartot]").forEach((b) =>
    b.addEventListener("click", () => {
      const lauks = b.dataset.kartot;
      kartosana = { lauks, virziens: kartosana.lauks === lauks ? -kartosana.virziens : lauks === "nosaukums" ? 1 : -1 };
      atveidot();
    })
  );

  if (ADMINS) {
    $("[data-produkta-forma]").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = new FormData(e.target);
      const dati = Object.fromEntries(f.entries());
      ["kcal_100g", "olbaltumvielas", "tauki", "oglhidrati"].forEach((k) => (dati[k] = Number(dati[k])));
      try {
        const jauns = await api("POST", "/api/produkti/", dati);
        produkti.push(jauns);
        atveidotKategorijas();
        atveidot();
        e.target.reset();
        pazinot("Produkts „" + jauns.nosaukums + "” pievienots");
        const rinda = $('tr[data-id="' + jauns.id + '"]');
        if (rinda) { rinda.classList.add("izcelts"); rinda.scrollIntoView({ behavior: "smooth", block: "center" }); }
      } catch (err) {
        pazinot(err.message, "error");
      }
    });

    $("[data-produktu-tabula]").addEventListener("click", async (e) => {
      const poga = e.target.closest("[data-dzest]");
      if (!poga) return;
      const p = produkti.find((x) => x.id === poga.dataset.dzest);
      const rinda = poga.closest("tr");
      rinda.classList.add("izzud");
      try {
        await api("DELETE", "/api/produkti/" + p.id + "/");
        produkti = produkti.filter((x) => x.id !== p.id);
        setTimeout(atveidot, 300);
        pazinot("Produkts „" + p.nosaukums + "” dzēsts");
      } catch (err) {
        rinda.classList.remove("izzud");
        pazinot(err.message, "error");
      }
    });
  }

  api("GET", "/api/produkti/")
    .then((dati) => { produkti = dati; atveidotKategorijas(); atveidot(); })
    .catch((e) => pazinot(e.message, "error"));
})();
