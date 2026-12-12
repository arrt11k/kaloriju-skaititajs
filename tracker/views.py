"""Lapu skati. Lapas tiek atveidotas ar Django veidnēm, bet dati tiek ielādēti caur REST API."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from . import kalorijas as k
from . import repository as repo
from .forms import RegistracijasForma


@login_required
def diena(request):
    return render(request, "tracker/diena.html", {
        "sodien": timezone.localdate().isoformat(),
        "edienreizes": k.EDIENREIZES,
        "aktivitates": {kods: n for kods, (n, _met) in k.AKTIVITATES.items()},
        "aktiva": "diena",
    })


@login_required
def statistika(request):
    return render(request, "tracker/statistika.html", {"aktiva": "statistika"})


@login_required
def produkti(request):
    return render(request, "tracker/produkti.html", {"aktiva": "produkti"})


@login_required
def profils(request):
    limeni = {kods: n for kods, (n, _koef) in k.AKTIVITATES_LIMENI.items()}
    return render(request, "tracker/profils.html", {"aktiva": "profils", "limeni": limeni})


def registreties(request):
    if request.user.is_authenticated:
        return redirect("diena")
    forma = RegistracijasForma(request.POST or None)
    if request.method == "POST" and forma.is_valid():
        lietotajs = forma.save()
        repo.saglabat_profilu(lietotajs.id, {
            "svars": forma.cleaned_data["svars"],
            "udens_merkis": forma.cleaned_data["udens_merkis"],
        })
        login(request, lietotajs)
        messages.success(request, "Konts izveidots. Laipni lūgti!")
        return redirect("profils")
    return render(request, "tracker/registreties.html", {"forma": forma})
