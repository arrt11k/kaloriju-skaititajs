from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AktivitateForm, EdiensForm, ProduktsForm, ProfilsForm
from .models import Aktivitate, Ediens, Produkts, Profils


def izveleta_diena(request):
    """Datums no ?d=GGGG-MM-DD, ja nav - šodiena."""
    try:
        return date.fromisoformat(request.GET.get("d", ""))
    except ValueError:
        return timezone.localdate()


def dienas_kopsavilkums(diena, profils):
    edieni = Ediens.objects.filter(datums=diena).select_related("produkts")
    aktivitates = Aktivitate.objects.filter(datums=diena)
    uznemts = sum(e.kcal for e in edieni)
    sadedzinats = sum(a.kcal for a in aktivitates)
    atlicis = profils.dienas_merkis - uznemts + sadedzinats
    return {
        "edieni": edieni,
        "aktivitates": aktivitates,
        "uznemts": uznemts,
        "sadedzinats": sadedzinats,
        "atlicis": atlicis,
        "procenti": min(round(uznemts * 100 / (profils.dienas_merkis + sadedzinats or 1)), 100),
    }


def index(request):
    diena = izveleta_diena(request)
    profils = Profils.get()
    konteksts = dienas_kopsavilkums(diena, profils)

    # edienreizes ar savu summu (lai saraksts butu sadalits pa grupam)
    grupas = []
    for kods, nosaukums in Ediens.EDIENREIZES:
        ieraksti = [e for e in konteksts["edieni"] if e.edienreize == kods]
        grupas.append({"nosaukums": nosaukums, "ieraksti": ieraksti, "kcal": sum(e.kcal for e in ieraksti)})

    konteksts.update({
        "diena": diena,
        "vakar": diena - timedelta(days=1),
        "rit": diena + timedelta(days=1),
        "ir_sodiena": diena == timezone.localdate(),
        "profils": profils,
        "grupas": grupas,
        "ediens_form": EdiensForm(),
        "aktivitate_form": AktivitateForm(),
        "produkts_form": ProduktsForm(),
        "profils_form": ProfilsForm(instance=profils),
        # dati JavaScript priekšskatijumam (kcal uz 100 g katram produktam)
        "produkti_kcal": {str(p.pk): p.kcal_100g for p in Produkts.objects.all()},
        "met": Aktivitate.MET,
    })
    return render(request, "tracker/index.html", konteksts)


def atpakal(diena):
    return redirect(f"/?d={diena.isoformat()}")


@require_POST
def pievienot_ediens(request):
    diena = izveleta_diena(request)
    form = EdiensForm(request.POST)
    if form.is_valid():
        ediens = form.save(commit=False)
        ediens.datums = diena
        ediens.save()
        messages.success(request, f"Pievienots: {ediens.produkts.nosaukums}, {ediens.kcal} kcal")
    else:
        messages.error(request, "Ievadi produktu un daudzumu gramos.")
    return atpakal(diena)


@require_POST
def pievienot_aktivitate(request):
    diena = izveleta_diena(request)
    form = AktivitateForm(request.POST)
    if form.is_valid():
        akt = form.save(commit=False)
        akt.datums = diena
        akt.kcal = akt.aprekinat_kcal(Profils.get().svars)
        akt.save()
        messages.success(request, f"Pievienota aktivitate: {akt}, sadedzinats {akt.kcal} kcal")
    else:
        messages.error(request, "Izvelies aktivitati un ievadi minutes.")
    return atpakal(diena)


@require_POST
def pievienot_produkts(request):
    diena = izveleta_diena(request)
    form = ProduktsForm(request.POST)
    if form.is_valid():
        produkts = form.save()
        messages.success(request, f"Jauns produkts pievienots: {produkts.nosaukums}")
    else:
        messages.error(request, "Produkts ar tadu nosaukumu jau ir vai dati nav pareizi.")
    return atpakal(diena)


@require_POST
def saglabat_profils(request):
    diena = izveleta_diena(request)
    form = ProfilsForm(request.POST, instance=Profils.get())
    if form.is_valid():
        form.save()
        messages.success(request, "Iestatijumi saglabati.")
    return atpakal(diena)


@require_POST
def dzest_ediens(request, pk):
    ediens = get_object_or_404(Ediens, pk=pk)
    diena = ediens.datums
    ediens.delete()
    messages.info(request, "Ieraksts izdzests.")
    return atpakal(diena)


@require_POST
def dzest_aktivitate(request, pk):
    akt = get_object_or_404(Aktivitate, pk=pk)
    diena = akt.datums
    akt.delete()
    messages.info(request, "Aktivitate izdzesta.")
    return atpakal(diena)


def vesture(request):
    """Pedejo 7 dienu parskats."""
    profils = Profils.get()
    sodiena = timezone.localdate()
    dienas = []
    for i in range(6, -1, -1):
        diena = sodiena - timedelta(days=i)
        k = dienas_kopsavilkums(diena, profils)
        dienas.append({
            "diena": diena,
            "uznemts": k["uznemts"],
            "sadedzinats": k["sadedzinats"],
            "bilance": k["uznemts"] - k["sadedzinats"],
        })
    maks = max([d["uznemts"] for d in dienas] + [profils.dienas_merkis])
    for d in dienas:
        d["augstums"] = round(d["uznemts"] * 100 / maks)
        d["virs_merka"] = d["bilance"] > profils.dienas_merkis
    merka_linija = round(profils.dienas_merkis * 100 / maks)
    videji = round(sum(d["uznemts"] for d in dienas) / 7)
    return render(request, "tracker/vesture.html", {
        "dienas": dienas, "profils": profils, "merka_linija": merka_linija, "videji": videji,
    })
