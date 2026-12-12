/*
 * Kopīgās funkcijas visām lapām:
 *  - API pieprasījumi ar CSRF aizsardzību
 *  - uznirstošie paziņojumi (toast)
 *  - skaitļu "saskaitīšanās" animācija
 *  - gaišās/tumšās tēmas pārslēgšana
 *  - mobilā izvēlne
 */
(function () {
  "use strict";

  function sikdatne(nosaukums) {
    const atrasta = document.cookie.split("; ").find((r) => r.startsWith(nosaukums + "="));
    return atrasta ? decodeURIComponent(atrasta.split("=")[1]) : "";
  }

  async function api(metode, url, dati) {
    const opcijas = {
      method: metode,
      headers: { Accept: "application/json" },
      credentials: "same-origin",
    };
    if (dati !== undefined) {
      opcijas.headers["Content-Type"] = "application/json";
      opcijas.body = JSON.stringify(dati);
    }
    if (metode !== "GET") opcijas.headers["X-CSRFToken"] = sikdatne("csrftoken");
    const atbilde = await fetch(url, opcijas);
    const saturs = atbilde.status === 204 ? null : await atbilde.json().catch(() => null);
    if (!atbilde.ok) {
      const kluda = new Error(kludasTeksts(saturs) || "Servera kļūda (" + atbilde.status + ")");
      kluda.status = atbilde.status;
      throw kluda;
    }
    return saturs;
  }

  function kludasTeksts(saturs) {
    if (!saturs) return "";
    if (typeof saturs === "string") return saturs;
    if (saturs.kluda) return saturs.kluda;
    if (saturs.detail) return saturs.detail;
    const pirma = Object.values(saturs)[0];
    return Array.isArray(pirma) ? pirma[0] : String(pirma);
  }

  function pazinot(teksts, veids) {
    const konteiners = document.querySelector("[data-pazinojumi]");
    const el = document.createElement("div");
    el.className = "pazinojums pazinojums--" + (veids || "success");
    el.textContent = teksts;
    konteiners.appendChild(el);
    noslept(el);
  }

  function noslept(el) {
    setTimeout(() => {
      el.classList.add("pazinojums--pazud");
      el.addEventListener("animationend", () => el.remove(), { once: true });
    }, 3500);
  }

  const pedejas = new WeakMap();
  function saskaitit(el, merkis, ilgums) {
    const sakums = pedejas.has(el) ? pedejas.get(el) : 0;
    pedejas.set(el, merkis);
    const t0 = performance.now();
    const laiks = ilgums || 700;
    function solis(t) {
      const p = Math.min((t - t0) / laiks, 1);
      const izlidzinats = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(sakums + (merkis - sakums) * izlidzinats).toLocaleString("lv-LV");
      if (p < 1) requestAnimationFrame(solis);
    }
    requestAnimationFrame(solis);
  }

  function aizsargat(teksts) {
    const d = document.createElement("div");
    d.textContent = teksts == null ? "" : String(teksts);
    return d.innerHTML;
  }

  function atlikt(fn, ms) {
    let taimeris;
    return function (...arg) {
      clearTimeout(taimeris);
      taimeris = setTimeout(() => fn.apply(this, arg), ms);
    };
  }

  // Tēma
  document.querySelectorAll("[data-tema-poga]").forEach((poga) => {
    poga.addEventListener("click", () => {
      const html = document.documentElement;
      html.dataset.tema = html.dataset.tema === "tumsa" ? "gaisa" : "tumsa";
      try { localStorage.setItem("tema", html.dataset.tema); } catch (e) { /* privātais režīms */ }
    });
  });

  // Mobilā izvēlne
  const izvelnesPoga = document.querySelector("[data-izvelne-poga]");
  if (izvelnesPoga) {
    izvelnesPoga.addEventListener("click", () => {
      const atverta = document.querySelector("[data-izvelne]").classList.toggle("atverta");
      izvelnesPoga.setAttribute("aria-expanded", String(atverta));
      izvelnesPoga.classList.toggle("atverta", atverta);
    });
  }

  // Servera ziņojumi arī pazūd paši
  document.querySelectorAll("[data-servera-pazinojums]").forEach(noslept);

  // Paroles stipruma indikators reģistrācijas formā
  const paroleLauks = document.querySelector("[data-registracija] input[name=password1]");
  if (paroleLauks) {
    const josla = document.querySelector("[data-paroles-stiprums]");
    paroleLauks.addEventListener("input", () => {
      const v = paroleLauks.value;
      let punkti = 0;
      if (v.length >= 8) punkti++;
      if (v.length >= 12) punkti++;
      if (/[A-ZĀČĒĢĪĶĻŅŠŪŽ]/.test(v) && /[a-zāčēģīķļņšūž]/.test(v)) punkti++;
      if (/\d/.test(v)) punkti++;
      if (/[^\wāčēģīķļņšūžĀČĒĢĪĶĻŅŠŪŽ]/.test(v)) punkti++;
      josla.dataset.limenis = String(Math.min(punkti, 4));
    });
  }

  // Reģistrācijā ieteicamais ūdens daudzums mainās līdzi svaram (~30 ml uz kg, glāze = 250 ml),
  // kamēr lietotājs pats nav mainījis glāžu skaitu
  const svaraLauks = document.querySelector("[data-registracija] input[name=svars]");
  const udensLauks = document.querySelector("[data-registracija] input[name=udens_merkis]");
  if (svaraLauks && udensLauks) {
    const padoms = udensLauks.parentElement.querySelector("small:not(.kluda)");
    let mainitsRokas = false;
    udensLauks.addEventListener("input", () => (mainitsRokas = true));
    const atjaunot = () => {
      const svars = Number(svaraLauks.value);
      if (!svars) return;
      const glazes = Math.max(4, Math.min(16, Math.round((svars * 30 + 250) / 250)));
      if (padoms) padoms.textContent = "Ieteicams: " + glazes + " glāzes (" + (glazes * 0.25).toLocaleString("lv-LV") + " l) dienā.";
      if (!mainitsRokas) udensLauks.value = glazes;
    };
    svaraLauks.addEventListener("input", atjaunot);
    atjaunot();
  }

  window.KS = { api, pazinot, saskaitit, aizsargat, atlikt };
})();
