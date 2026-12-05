// Kaloriju skaititajs - dinamiskie elementi

function readJson(id) {
  const el = document.getElementById(id);
  return el ? JSON.parse(el.textContent) : null;
}

// 1) Skaitļu "skaitišana" no 0 lidz vertibai, kad lapa ieladejas
function countUp(el) {
  const target = parseInt(el.dataset.count, 10) || 0;
  const start = performance.now();
  const duration = 900;
  function step(now) {
    const p = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - p, 3);
    el.textContent = Math.round(target * eased);
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

// 2) Progresa josla un vestures stabiņi izaug no nulles
function growBars() {
  document.querySelectorAll(".bar[data-width]").forEach(bar => {
    setTimeout(() => { bar.style.width = bar.dataset.width + "%"; }, 150);
  });
  document.querySelectorAll(".column[data-height]").forEach((col, i) => {
    setTimeout(() => { col.style.height = col.dataset.height + "%"; }, 150 + i * 90);
  });
}

// 3) Ierakstu rindas paradas pa vienai
function fadeInEntries() {
  document.querySelectorAll(".entry, .card, tbody tr").forEach((el, i) => {
    el.style.animationDelay = (i * 40) + "ms";
    el.classList.add("fade-in");
  });
}

// 4) Paziņojumi pazud pec 4 sekundem
function hideMessages() {
  document.querySelectorAll(".msg").forEach(m => {
    setTimeout(() => m.classList.add("hide"), 4000);
    setTimeout(() => m.remove(), 4600);
  });
}

// 5) Kaloriju priekšskatijums, kamer lietotajs raksta forma
function foodPreview() {
  const produkti = readJson("produkti-data");
  const form = document.getElementById("food-form");
  if (!form || !produkti) return;
  const sel = form.querySelector("select[name=produkts]");
  const grami = form.querySelector("input[name=grami]");
  const out = document.getElementById("food-preview");
  function update() {
    const kcal100 = produkti[sel.value];
    const g = parseInt(grami.value, 10);
    if (kcal100 === undefined || !g) {
      out.textContent = "Izvelies produktu un daudzumu";
      out.classList.remove("on");
      return;
    }
    out.textContent = "= " + Math.round(kcal100 * g / 100) + " kcal";
    out.classList.add("on");
  }
  sel.addEventListener("change", update);
  grami.addEventListener("input", update);
}

function activityPreview() {
  const met = readJson("met-data");
  const svars = readJson("svars-data");
  const form = document.getElementById("act-form");
  if (!form || !met) return;
  const sel = form.querySelector("select[name=veids]");
  const min = form.querySelector("input[name=minutes]");
  const out = document.getElementById("act-preview");
  function update() {
    const m = parseInt(min.value, 10);
    if (!met[sel.value] || !m) {
      out.textContent = "Izvelies aktivitati un laiku";
      out.classList.remove("on");
      return;
    }
    out.textContent = "≈ " + Math.round(met[sel.value] * svars * m / 60) + " kcal sadedzinats";
    out.classList.add("on");
  }
  sel.addEventListener("change", update);
  min.addEventListener("input", update);
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-count]").forEach(countUp);
  growBars();
  fadeInEntries();
  hideMessages();
  foodPreview();
  activityPreview();
});
