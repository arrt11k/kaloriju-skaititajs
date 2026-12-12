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
  let kopa = 0;
  let lapaNr = 1;
  let kategorija = "";
  let kartosana = { lauks: "nosaukums", virziens: 1 };
  let pieprasijums = 0;
  const { atlikt } = window.KS;

  // Katalogā var būt tūkstošiem produktu (imports no Open Food Facts), tāpēc meklēšana,
  // filtrēšana un kārtošana notiek serverī (MongoDB), un dati tiek ielādēti pa 50.
  async function ieladet(papildinat = false) {
    lapaNr = papildinat ? lapaNr + 1 : 1;
    const nr = ++pieprasijums;
    const params = new URLSearchParams({
      q: $("[data-katalogs-meklet]").value.trim(), kategorija, kartot: kartosana.lauks,
      virziens: kartosana.virziens, lapa: lapaNr,
    });
    try {
      const dati = await api("GET", "/api/katalogs/?" + params);
      if (nr !== pieprasijums) return; // novecojusi atbilde
      kopa = dati.kopa;
      produkti = papildinat ? produkti.concat(dati.produkti) : dati.produkti;
      atveidot();
    } catch (e) {
      pazinot(e.message, "error");
    }
  }

  function rinda(p) {
    const zimols = p.svitrkods ? ` <small class="svitrkods" title="Svītrkods">${aizsargat(p.svitrkods)}</small>` : "";
    return `
      <tr data-id="${p.id}">
        <td>${aizsargat(p.nosaukums)}${zimols}</td>
        <td><span class="birka">${aizsargat(p.kategorija)}</span></td>
        <td class="skaitlis"><strong>${p.kcal_100g}</strong> <small>/100 ${p.vieniba}</small></td>
        <td class="skaitlis">${p.olbaltumvielas}</td>
        <td class="skaitlis">${p.tauki}</td>
        <td class="skaitlis">${p.oglhidrati}</td>
        ${ADMINS ? `<td><button type="button" class="dzest" data-dzest="${p.id}" aria-label="Dzēst">&times;</button></td>` : ""}
      </tr>`;
  }

  function atveidot() {
    $("[data-produktu-tabula]").innerHTML = produkti.map(rinda).join("");
    $("[data-produktu-skaits]").textContent = kopa.toLocaleString("lv-LV");
    $("[data-nav-rezultatu]").hidden = produkti.length > 0;
    const vairak = $("[data-radit-vairak]");
    vairak.hidden = produkti.length >= kopa;
    vairak.textContent = "Rādīt vairāk (" + produkti.length + " no " + kopa.toLocaleString("lv-LV") + ")";
    lapa.querySelectorAll("[data-kartot]").forEach((b) => {
      b.dataset.virziens = b.dataset.kartot === kartosana.lauks ? (kartosana.virziens > 0 ? "aug" : "dilst") : "";
    });
  }

  function atveidotKategorijas(kat) {
    kat = kat.slice().sort((a, b) => a.localeCompare(b, "lv"));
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
    ieladet();
  });

  $("[data-katalogs-meklet]").addEventListener("input", atlikt(() => ieladet(), 300));
  $("[data-radit-vairak]").addEventListener("click", () => ieladet(true));

  lapa.querySelectorAll("[data-kartot]").forEach((b) =>
    b.addEventListener("click", () => {
      const lauks = b.dataset.kartot;
      kartosana = { lauks, virziens: kartosana.lauks === lauks ? -kartosana.virziens : lauks === "nosaukums" ? 1 : -1 };
      ieladet();
    })
  );

  if (ADMINS) {
    $("[data-produkta-forma]").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = new FormData(e.target);
      const dati = Object.fromEntries(f.entries());
      ["kcal_100g", "olbaltumvielas", "tauki", "oglhidrati", "alkohols_proc"].forEach((k) => (dati[k] = Number(dati[k])));
      try {
        const jauns = await api("POST", "/api/produkti/", dati);
        produkti.unshift(jauns);
        kopa += 1;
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
        kopa -= 1;
        setTimeout(atveidot, 300);
        pazinot("Produkts „" + p.nosaukums + "” dzēsts");
      } catch (err) {
        rinda.classList.remove("izzud");
        pazinot(err.message, "error");
      }
    });
  }

  api("GET", "/api/vardnicas/").then((v) => atveidotKategorijas(v.kategorijas)).catch(() => {});
  ieladet();
})();
